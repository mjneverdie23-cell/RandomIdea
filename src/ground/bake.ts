/** Draws one square of Bergen's ground from vector data into textures: colour + lamp light (mip-mapped), and optionally material layer + kerb distance. */
import * as THREE from 'three';
import { HALF } from '../core/world.ts';
import { TYPES, typeColor, type Detail, type Maps } from './textures.ts';
import type { Streets, TileData } from './streets.ts';

/** Border around each tile, as a share of the texture size, so filtering does not show tile edges. */
export const PAD = 8 / 512;
const NOISE = `
uint h_(uvec2 q){ q=1103515245u*((q>>1u)^(q.yx)); return 1103515245u*((q.x)^(q.y>>3u)); }
float hash(vec2 p){ return float(h_(uvec2(ivec2(floor(p))+100000))&0xffffffu)/16777215.; }
float noise(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return noise(p)*.5+noise(p*2.03+17.)*.27+noise(p*4.1+31.)*.15+noise(p*8.3+5.)*.08; }`;
export const NOISE_GLSL = NOISE;
const HEAD = 'precision highp float; precision highp int; precision highp sampler2D;\nuniform vec4 uRect;\n';
const NDC = 'gl_Position=vec4((p-uRect.xy)/uRect.z*2.-1.,0.,1.);';
const PRIM_VS = HEAD + `in vec2 position; in vec4 a0,a1,a2,a3; out vec2 vP; flat out vec4 v0,v1,v2,v3;
void main(){ v0=a0; v1=a1; v2=a2; v3=a3; vec2 p; vec2 c=position; // c in 0..1
  if(a3.w>.5) p = c.y<.5 ? (c.x<.5?a0.xy:a0.zw) : (c.x<.5?a1.xy:a1.zw);
  else { vec2 d=a0.zw-a0.xy; float l=length(d); d=l>1e-4?d/l:vec2(1,0); float m=a2.x+uMargin(a2.w); p=mix(a0.xy-d*m,a0.zw+d*m,c.x)+vec2(-d.y,d.x)*m*(c.y*2.-1.); }
  vP=p; ${NDC} }`;
const PRIM_DIST = `float sd(){ if(v3.w>.5) return v2.x-distance(vP,v1.zw); vec2 e=v0.zw-v0.xy,q=vP-v0.xy; float t=clamp(dot(q,e)/max(dot(e,e),1e-6),0.,1.); return length(q-e*t)-v2.x; }`;

const mat = (vs: string, fs: string, u: Record<string, THREE.IUniform>, o: THREE.ShaderMaterialParameters = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.NoBlending, ...o });
/** Instanced quads whose attributes are refilled for every tile. */
class Quads {
  geo = new THREE.InstancedBufferGeometry(); mesh: THREE.Mesh; private bufs: THREE.InstancedBufferAttribute[] = []; private cap = 0; n = 0; private per: number;
  constructor(per: number, m: THREE.Material) { this.per = per; this.geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), 2)); this.geo.setIndex([0, 1, 2, 2, 1, 3]); this.mesh = new THREE.Mesh(this.geo, m); this.mesh.frustumCulled = false; this.geo.boundingSphere = new THREE.Sphere(); this.grow(1024); }
  private grow(n: number) { this.cap = n; this.geo.dispose(); this.bufs = []; for (let i = 0; i < this.per; i++) { const b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); b.setUsage(THREE.DynamicDrawUsage); this.bufs.push(b); this.geo.setAttribute('a' + i, b); } }
  fill(n: number, set: (i: number, b: Float32Array[]) => void) {
    if (n > this.cap) this.grow(Math.ceil(n * 1.5)); const a = this.bufs.map(b => b.array as Float32Array); for (let i = 0; i < n; i++) set(i, a);
    for (const b of this.bufs) { b.clearUpdateRanges(); b.addUpdateRange(0, n * 4); b.needsUpdate = true; } this.geo.instanceCount = this.n = n;
  }
}

export class Baker {
  private rect = { value: new THREE.Vector4() }; private cam = new THREE.Camera(); private S: number;
  private id: THREE.WebGLRenderTarget; private sdf: THREE.WebGLRenderTarget; private mk: THREE.WebGLRenderTarget; private lamp: THREE.WebGLRenderTarget;
  private prim: Quads; private sdfMat: THREE.RawShaderMaterial; private idMat: THREE.RawShaderMaterial; private marks: Quads; private lamps: Quads; private walls: Quads;
  private area: THREE.Mesh; private comp: THREE.Mesh; private compA: THREE.RawShaderMaterial; private compB: THREE.RawShaderMaterial;
  private fillMat = mat('in vec3 position; void main(){ gl_Position=vec4(position.xy,0.,1.); }', 'precision highp float; out vec4 o; void main(){ o=vec4(99.); }', {});
  baked = 0;
  private r: THREE.WebGLRenderer; private streets: Streets;
  constructor(r: THREE.WebGLRenderer, streets: Streets, detail: Detail, maps: Maps, maxRes: number) {
    this.r = r; this.streets = streets;
    this.S = maxRes; const rt = (s: number, o: THREE.RenderTargetOptions) => new THREE.WebGLRenderTarget(s, s, { depthBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, ...o });
    this.id = rt(maxRes, {}); this.mk = rt(maxRes, {}); this.sdf = rt(maxRes / 2, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.lamp = rt(maxRes / 4, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    const u = { uRect: this.rect }, min: THREE.ShaderMaterialParameters = { blending: THREE.CustomBlending, blendEquation: THREE.MinEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor }, add: THREE.ShaderMaterialParameters = { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor };
    const vs = (m: string) => PRIM_VS.replace('in vec2 position;', `float uMargin(float walk){ return ${m}; }\nin vec2 position;`);
    // a2 = (half width or fillet radius, type, class, sidewalk), a3 = (channel, -, -, fillet)
    this.sdfMat = mat(vs('4.+walk'), HEAD + `in vec2 vP; flat in vec4 v0,v1,v2,v3; out vec4 o; ${PRIM_DIST} void main(){ float d=sd(); o=vec4(v3.x<.5?d:99.,v3.x>.5&&v3.x<1.5?d:99.,99.,v3.x<.5&&v2.w>0.?d-v2.w-.16:99.); }`, u, min);
    this.idMat = mat(vs('.3'), HEAD + `in vec2 vP; flat in vec4 v0,v1,v2,v3; out vec4 o; ${PRIM_DIST} void main(){ if(sd()>uRect.w*.7) discard; o=vec4(v2.y/255.,(v2.z+1.)/255.,(v3.x+1.)/255.,1.); }`, u);
    this.prim = new Quads(4, this.sdfMat);
    this.walls = new Quads(1, mat(HEAD + `in vec2 position; in vec4 a0; out vec2 vP; flat out vec4 v0; void main(){ v0=a0; vec2 d=a0.zw-a0.xy; float l=length(d); d=l>1e-4?d/l:vec2(1,0); vec2 p=mix(a0.xy-d*3.,a0.zw+d*3.,position.x)+vec2(-d.y,d.x)*3.*(position.y*2.-1.); vP=p; ${NDC} }`,
      HEAD + `in vec2 vP; flat in vec4 v0; out vec4 o; void main(){ vec2 e=v0.zw-v0.xy,q=vP-v0.xy; float t=clamp(dot(q,e)/max(dot(e,e),1e-6),0.,1.); o=vec4(99.,99.,length(q-e*t),99.); }`, u, min));
    this.marks = new Quads(2, mat(HEAD + `in vec2 position; in vec4 a0,a1; out vec2 vP; flat out vec4 v0,v1; void main(){ v0=a0; v1=a1; vec2 d=a0.zw-a0.xy; float l=length(d); d=l>1e-4?d/l:vec2(1,0); float m=uRect.w*1.5,h=a1.x+m; if(a1.y>3.5){ h=a1.z+a1.x+m; m=h; } vec2 p=mix(a0.xy-d*m,a0.zw+d*m,position.x)+vec2(-d.y,d.x)*h*(position.y*2.-1.); vP=p; ${NDC} }`,
      HEAD + `in vec2 vP; flat in vec4 v0,v1; out vec4 o;
      float band(float d,float w){ return clamp(.5+(w-abs(d))/uRect.w,0.,1.)*min(1.,2.*w/uRect.w); }
      void main(){ vec2 e=v0.zw-v0.xy,q=vP-v0.xy; float l=length(e); e/=max(l,1e-4); float t=dot(q,e),s=dot(q,vec2(-e.y,e.x)),pat=v1.y,c;
        if(pat>3.5) c=band(length(vP-v0.xy)-v1.z,v1.x);
        else { c=band(s,v1.x)*band(t-l*.5,l*.5);
          if(pat>2.5){ float per=v1.z+v1.w,u=mod(t,per)/v1.z; c*=u<1.?clamp(.5+((v1.x*2.)*(1.-abs(u*2.-1.))-(s+v1.x))/uRect.w,0.,1.):0.; }
          else if(pat>1.5){ float per=v1.z+v1.w,n=max(1.,floor(l/per+.5)),u=mod(t,l/n); c*=band(u-l/n*.5,v1.z*.5); } }
        int col=int(floor(v1.w>=10.?v1.w/10.:0.)); vec3 k=col==1?vec3(.86,.58,.09):vec3(.82); o=vec4(k*c,c); }`, u, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation }));
    this.lamps = new Quads(1, mat(HEAD + `in vec2 position; in vec4 a0; out vec2 vP; flat out vec4 v0; void main(){ v0=a0; vec2 p=a0.xy+(position*2.-1.)*14.; vP=p; ${NDC} }`,
      HEAD + `in vec2 vP; flat in vec4 v0; out vec4 o; void main(){ vec2 d=vP-v0.xy; float h=v0.z,r2=dot(d,d),c=h/sqrt(r2+h*h); float e=c*c*c*c*36./(h*h+18.)*smoothstep(14.,8.,sqrt(r2)); o=vec4(e*v0.w); }`, u, add));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3000 * 3), 3).setUsage(THREE.DynamicDrawUsage)); this.area = new THREE.Mesh(g, mat(HEAD + `in vec3 position; flat out float vT; void main(){ vec2 p=position.xy; vT=position.z; ${NDC} }`, HEAD + 'flat in float vT; out vec4 o; void main(){ o=vec4(vT/255.,0.,0.,1.); }', u)); this.area.frustumCulled = false; g.boundingSphere = new THREE.Sphere();
    const types = TYPES.map((t, i) => { const c = typeColor(detail, i); return new THREE.Vector4(c[0], c[1], c[2], t.layer); }); while (types.length < 24) types.push(new THREE.Vector4());
    const cu = { uRect: this.rect, uId: { value: this.id.texture }, uSdf: { value: this.sdf.texture }, uMark: { value: this.mk.texture }, uLamp: { value: this.lamp.texture }, uBase: { value: maps.base }, uShore: { value: maps.sdf }, uSlope: { value: maps.slope }, uType: { value: types }, uUse: { value: new THREE.Vector2() } };
    const cv = 'in vec3 position; out vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
    this.compA = mat(cv, COMPOSE, cu); this.compB = mat(cv, '#define DET\n' + COMPOSE, cu); this.uUse = cu.uUse;
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.comp = new THREE.Mesh(q, this.compA); this.comp.frustumCulled = false;
  }
  private uUse: { value: THREE.Vector2 };
  makeTarget(res: number, det: boolean, aniso: number): THREE.WebGLRenderTarget {
    const t = new THREE.WebGLRenderTarget(res, res, { count: det ? 2 : 1, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
    t.textures[0].colorSpace = THREE.SRGBColorSpace; t.textures[0].anisotropy = aniso; if (det) { const d = t.textures[1]; d.generateMipmaps = false; d.minFilter = d.magFilter = THREE.NearestFilter; d.colorSpace = THREE.NoColorSpace; } return t;
  }
  private draw(t: THREE.WebGLRenderTarget, res: number, m: THREE.Mesh, clear: number | null, alpha = 0) { const r = this.r; t.viewport.set(0, 0, res, res); t.scissor.set(0, 0, res, res); t.scissorTest = true; r.setRenderTarget(t); if (clear !== null) { r.setClearColor(clear, alpha); r.clear(true, false, false); } r.render(m, this.cam); }
  bake(x0: number, z0: number, size: number, target: THREE.WebGLRenderTarget) {
    const r = this.r, res = target.width, pad = size * PAD, X = x0 - pad, Z = z0 - pad, L = size + 2 * pad, d: TileData = this.streets.tile(X, Z, L, size <= 128);
    const old = r.getRenderTarget(), ac = r.autoClear, cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(), sh = r.shadowMap.autoUpdate; r.autoClear = false; r.shadowMap.autoUpdate = false;
    this.rect.value.set(X, Z, L, L / res);
    // land-use polygons, then streets on top in order of rank
    let n = 0; for (const a of d.areas) n += a.tri.length / 2; const g = this.area.geometry; let at = g.attributes.position as THREE.BufferAttribute; if (n > at.count) { g.dispose(); at = new THREE.BufferAttribute(new Float32Array(Math.ceil(n * 1.4) * 3), 3).setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', at); }
    const f = at.array as Float32Array; let k = 0; for (const a of d.areas) for (let i = 0; i < a.tri.length; i += 2) { f[k++] = a.tri[i]; f[k++] = a.tri[i + 1]; f[k++] = a.type; } at.clearUpdateRanges(); at.addUpdateRange(0, k); at.needsUpdate = true; g.setDrawRange(0, n);
    this.draw(this.id, res, this.area, 0);
    this.prim.fill(d.prims.length, (i, b) => { const p = d.prims[i], o = i * 4, q = p.p; for (let j = 0; j < 4; j++) { b[0][o + j] = q[j] ?? 0; b[1][o + j] = q[j + 4] ?? 0; } b[2][o] = p.w; b[2][o + 1] = p.type; b[2][o + 2] = p.cls; b[2][o + 3] = p.walk; b[3][o] = p.chan; b[3][o + 3] = p.fillet ? 1 : 0; });
    this.prim.mesh.material = this.idMat; this.draw(this.id, res, this.prim.mesh, null);
    this.comp.material = this.fillMat; this.draw(this.sdf, res / 2, this.comp, null); this.prim.mesh.material = this.sdfMat; this.draw(this.sdf, res / 2, this.prim.mesh, null);
    if (d.walls.length) { this.walls.fill(d.walls.length / 4, (i, b) => { for (let j = 0; j < 4; j++) b[0][i * 4 + j] = d.walls[i * 4 + j]; }); this.draw(this.sdf, res / 2, this.walls.mesh, null); }
    this.marks.fill(d.marks.length, (i, b) => { const m = d.marks[i], o = i * 4; b[0][o] = m.ax; b[0][o + 1] = m.az; b[0][o + 2] = m.bx; b[0][o + 3] = m.bz; b[1][o] = m.w; b[1][o + 1] = m.pat; b[1][o + 2] = m.on; b[1][o + 3] = m.off + m.col * 10; }); this.draw(this.mk, res, this.marks.mesh, 0);
    this.lamps.fill(d.lamps.length, (i, b) => { const l = d.lamps[i], o = i * 4; b[0][o] = l.x + l.dx * (l.style ? 1.2 : 0); b[0][o + 1] = l.z + l.dz * (l.style ? 1.2 : 0); b[0][o + 2] = l.h; b[0][o + 3] = 1; }); this.draw(this.lamp, res / 4, this.lamps.mesh, 0);
    this.uUse.value.set(res / this.S, res); this.comp.material = target.textures.length > 1 ? this.compB : this.compA; this.draw(target, res, this.comp, null);
    r.setRenderTarget(old); r.autoClear = ac; r.setClearColor(cc, ca); r.shadowMap.autoUpdate = sh; this.baked++;
  }
  dispose() { for (const t of [this.id, this.mk, this.sdf, this.lamp]) t.dispose(); }
}

const COMPOSE = `precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D uId,uSdf,uMark,uLamp,uBase,uShore,uSlope; uniform vec4 uRect; uniform vec4 uType[24]; uniform vec2 uUse; in vec2 vUv; layout(location=0) out vec4 o0;
#ifdef DET
layout(location=1) out vec4 o1;
#endif
${NOISE}
vec2 rot(vec2 p,float a){ float c=cos(a),s=sin(a); return vec2(c*p.x-s*p.y,s*p.x+c*p.y); }
void main(){
  vec2 p=uRect.xy+vUv*uRect.z; ivec2 px=ivec2(gl_FragCoord.xy); float n1=fbm(p*.05),n2=fbm(p*.4+7.),n3=noise(p*2.7),n4=noise(p*.013+3.);
  // natural land cover, softly warped
  vec4 b=texture(uBase,(p+(vec2(noise(p*.19),noise(p*.19+31.))-.5)*9.+${HALF.toFixed(1)})/${(2 * HALF).toFixed(1)})+vec4(n2,1.-n2,noise(p*.27+9.),noise(p*.15+50.)*.6)*.22;
  int ty=7; if(b.r>b.g&&b.r>b.b&&b.r>b.a) ty=100; else if(b.b>b.g&&b.b>b.a) ty=11; else if(b.a>b.g) ty=12; else if(n1>.6) ty=19;
  vec4 S=texture(uSdf,vUv*uUse.x); float road=S.r,path=S.g,wall=S.b,walk=S.a,shore=(texture(uShore,(p+${HALF.toFixed(1)})/${(2 * HALF).toFixed(1)}).r*255.-128.)/4.;
  vec4 id=texelFetch(uId,px,0); int it=int(id.r*255.+.5),cls=int(id.g*255.+.5)-1; bool area=cls<0&&it>0;
  bool old=length(p)<900.; float moss=0.,puddle=.12,kerb=0.;
  if(ty==100){ float g=n1*.7+n2*.3; float hill=smoothstep(.18,.34,texture(uSlope,(p+${HALF.toFixed(1)})/${(2 * HALF).toFixed(1)}).r+(n3-.5)*.05);
    ty = hill<.5&&(shore<14.||old&&length(p)<520.) ? 2 : g<.44+hill*.13 ? 8 : g<.5+hill*.13 ? 5 : hill>.5&&(old||wall<2.2) ? 3 : 2; if(ty==2) puddle=.45; }
  if(area){ ty=it; puddle=ty<=5||ty==10||ty==15||ty==16?.35:.1; }
  if(road>=0.&&path>=-.02&&cls>=0&&id.b*255.<2.5) { cls=-1; }                    // painted fringe outside the exact edge
  if(path<0.&&road>0.&&cls>8){ ty=it; puddle=ty==6?.6:.4; }
  if(cls==16||cls==15){ ty=it; }
  vec3 col; float edge=1.;
  bool onRoad=road<0.&&!(cls==15);
  if(onRoad){ ty=cls>=0&&cls<=8?it:1; if(ty==1&&(noise(p*.021+80.)>.62||cls==8)) ty=2; }
  bool hasWalk=walk<0.&&road>=0.;
  if(hasWalk&&!(path<0.&&cls>8)){ if(road<.16){ ty=16; kerb=1.; } else { ty=old?4:2; puddle=.35; } }
  else if(!onRoad&&road<.9&&path>0.&&!(ty==2||ty==4||ty==3||ty==16||ty==15)&&cls<0){ if(road+n3*.5+n2*.3<.75) ty=5; }          // gravel verge
  if(!onRoad&&path>0.&&path<.35&&cls<0&&(ty==7||ty==11||ty==8)&&n3>.5) ty=6;
  col=uType[ty].rgb; float layer=uType[ty].a; bool soft=ty>=6&&ty<=9||ty==11||ty>=17&&ty!=100;
  col*=soft ? .72+.38*n1+.22*n2 : .84+.2*n1+.12*n2;
  if(ty==7||ty==8||ty==19) col*=mix(vec3(1),vec3(1.18,1.02,.72),smoothstep(.45,.75,n4*.6+n2*.4));
  if(ty==11) col=mix(col,uType[7].rgb*.7,smoothstep(.5,.62,n2)*.5);
  if(ty==12) col=mix(col,uType[7].rgb*.9,smoothstep(.45,.6,n2*.6+n1*.4)*.75);
  if(onRoad){
    float d=-road; puddle=.42;
    if(ty<=2){
      float tr=exp(-pow((d-.95)/.32,2.))+exp(-pow((d-2.5)/.32,2.)); col*=1.-.1*tr; puddle+=.16*tr;
      vec2 c=floor(p/9.); float h=hash(c+7.); if(h<.2){ vec2 q=rot(p-(c+.5+.3*(vec2(hash(c+1.),hash(c+2.))-.5))*9.,h*40.); vec2 e=vec2(.6+2.2*hash(c+3.),.4+.8*hash(c+4.)); float s=max(abs(q.x)-e.x,abs(q.y)-e.y); if(s<0.) col*=.8+.12*n3; col*=1.-.35*smoothstep(.06,.0,abs(s)); }       // repair patches with tar seams
      float cr=abs(noise(p*.55+20.)-.5); if(ty==2) col*=1.-.3*smoothstep(.02,.0,cr)*step(.45,n2);
    }
    float gut=smoothstep(.5,.02,d); if(walk<0.||old) { col*=1.-.32*gut; puddle+=.3*gut; } else col=mix(col,uType[5].rgb*.8,smoothstep(.35,0.,d-n3*.25)*.6);
    if(cls>=0&&cls<=2&&d>.18&&d<.3+uRect.w*.3&&cls<9) col=mix(col,vec3(.72),.75*step(.25,n3));      // edge line
    vec2 mc=floor(p/23.); if(hash(mc+91.)<.6&&d>.7){ vec2 q=p-(mc+.2+.6*vec2(hash(mc+5.),hash(mc+6.)))*23.; float r=length(q); if(r<.36){ float ri=smoothstep(.05,.0,abs(r-.31)); col=vec3(.075,.07,.066)*(1.+.8*step(.5,fract((q.x+q.y)*9.))*step(.5,fract((q.x-q.y)*9.))*step(r,.27))*(1.-.6*ri); layer=11.; } else if(r<.45) col*=.75; }
  }
  if(kerb>.5) col=vec3(.31,.31,.315)*(.8+.45*hash(floor(p*1.1)))*(.8+.3*n3);
  if(hasWalk&&road<.4) col*=.82+.45*road;
  if(!onRoad&&(ty==2||ty==4||ty==3||ty==5)) moss=smoothstep(.8,.0,wall-n2*.5)*.6;
  col=mix(col,vec3(.05,.065,.025),moss*.75); col*=1.-.42*exp(-max(wall,0.)*1.7);                    // grime and shade along house walls
  if(cls==8) col=mix(col,vec3(dot(col,vec3(.33))),.3);
  vec4 m=texelFetch(uMark,px,0); if(m.a>.01&&(onRoad||area||path<0.||ty<=5)) col=mix(col,m.rgb/m.a,m.a*(.35+.6*smoothstep(.2,.55,n3*.5+n2*.6)));
  float li=texture(uLamp,vUv*uUse.x).r; o0=vec4(clamp(col,0.,1.),1.-exp(-li*1.4));
  #ifdef DET
  o1=vec4((layer*8.+.5)/255.,clamp(road/2.54+.5,0.,1.),(kerb>.5||hasWalk?1.:0.),clamp(puddle,0.,1.));
  #endif
}`;
