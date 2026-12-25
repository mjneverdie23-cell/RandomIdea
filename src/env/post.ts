/** High and ultra only: HDR scene target, ambient occlusion, bloom, light shafts, tone map with colour grade, FXAA. Keeps the last frame for water reflections. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';

const VS = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }';
const LIN = 'uniform vec2 uNF; float lin(float d){ return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x)); }';
const LEVELS = 5;

const AO = /* glsl */`uniform sampler2D tD; uniform vec2 uPx,uTan; varying vec2 vUv; ${LIN}
vec3 pos(vec2 u){ float z=lin(texture2D(tD,u).r); return vec3((u*2.-1.)*uTan*z,-z); }
void main(){ vec3 p=pos(vUv); float z=-p.z; if(z>220.){ gl_FragColor=vec4(1.,1.,0.,1.); return; }
  vec3 r=pos(vUv+vec2(uPx.x,0.))-p,l=p-pos(vUv-vec2(uPx.x,0.)),t=pos(vUv+vec2(0.,uPx.y))-p,b=p-pos(vUv-vec2(0.,uPx.y)); vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
  float R=clamp(z*.05,.55,2.6), px=R/(z*uTan.y*2.), ph=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832, o=0.; px=min(px,.22);
  for(int i=0;i<10;i++){ float a=ph+float(i)*2.39996, d=sqrt((float(i)+.6)/10.); vec3 q=pos(vUv+vec2(cos(a)*uPx.y/uPx.x*-1.,sin(a))*vec2(uPx.x/uPx.y*-1.,1.)*d*px)-p; float L=length(q); o+=max(0.,dot(q,n)/max(L,1e-3)-.12-.0012*z)*smoothstep(R*1.7,R*.4,L); }
  gl_FragColor=vec4(clamp(1.-o*.2*1.5,0.,1.),z/220.,0.,1.); }`;
/** Wet streets mirror shop windows and lamps: level ground traced through this frame's depth, half resolution. */
const WET = /* glsl */`uniform sampler2D tD,tC; uniform vec2 uPx,uTan; uniform mat4 uCamW; uniform float uK; varying vec2 vUv; ${LIN}
vec3 pos(vec2 u){ float z=lin(texture2D(tD,u).r); return vec3((u*2.-1.)*uTan*z,-z); }
float H(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float N(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(H(i),H(i+vec2(1,0)),f.x),mix(H(i+vec2(0,1)),H(i+vec2(1,1)),f.x),f.y); }
void main(){ gl_FragColor=vec4(0.); vec3 p=pos(vUv); if(-p.z>130.) return; vec3 r=pos(vUv+vec2(uPx.x,0.))-p,l=p-pos(vUv-vec2(uPx.x,0.)),t=pos(vUv+vec2(0.,uPx.y))-p,b=p-pos(vUv-vec2(0.,uPx.y)); vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b)); mat3 W=mat3(uCamW); vec3 wn=W*n,wp=(uCamW*vec4(p,1.)).xyz; if(wn.y<.955||wp.y<.45) return;
  float pd=smoothstep(.5,.68,N(wp.xz*.23)*.6+N(wp.xz*.71)*.4); vec2 j=(vec2(N(wp.xz*19.),N(wp.zx*19.+7.))-.5)*mix(.10,.018,pd); vec3 up=transpose(W)*normalize(vec3(j.x,1.,j.y)),V=normalize(p),R=reflect(V,up); float F=.03+.97*pow(1.-clamp(dot(-V,up),0.,1.),5.); float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=.35+ig*.3,s0=0.;
  for(int i=0;i<18;i++){ vec3 q=p+R*s; if(q.z>-.2) break; vec2 u=q.xy/(-q.z*uTan)*.5+.5; if(u.x<0.||u.x>1.||u.y<0.||u.y>1.) break; float d=-q.z-lin(texture2D(tD,u).r); if(d>.02&&d<.5+s*.25){ float lo=s0,hi=s; for(int k=0;k<4;k++){ float m=(lo+hi)*.5; vec3 a=p+R*m; if(-a.z-lin(texture2D(tD,a.xy/(-a.z*uTan)*.5+.5).r)>0.) hi=m; else lo=m; } vec3 a=p+R*hi; u=a.xy/(-a.z*uTan)*.5+.5; if(abs(-a.z-lin(texture2D(tD,u).r))>.4+hi*.05) break; vec2 e=smoothstep(vec2(0.),vec2(.06),u)*smoothstep(vec2(0.),vec2(.06),1.-u); float w=e.x*e.y*uK*clamp(F*mix(1.1,1.9,pd)+.05,0.,.8)*(1.-smoothstep(80.,130.,-p.z)); gl_FragColor=vec4(min(texture2D(tC,u).rgb,vec3(8.))*w,w); break; } s0=s; s*=1.36; } }`;
const BLUR = /* glsl */`uniform sampler2D tA; uniform vec2 uPx; varying vec2 vUv; void main(){ vec2 c=texture2D(tA,vUv).rg; float s=c.r,w=1.; for(int j=-1;j<=2;j++) for(int i=-1;i<=2;i++){ vec2 q=texture2D(tA,vUv+(vec2(float(i),float(j))-.5)*uPx).rg; float k=exp(-abs(q.g-c.g)*220./(.15+c.g*8.)); s+=q.r*k; w+=k; } gl_FragColor=vec4(s/w,c.g,0.,1.); }`;
const DOWN = /* glsl */`uniform sampler2D tA; uniform vec2 uPx; uniform float uFirst; varying vec2 vUv; vec3 S(vec2 o){ vec3 c=min(texture2D(tA,vUv+o*uPx).rgb,vec3(60.)); if(uFirst>0.){ float l=max(c.r,max(c.g,c.b))*uFirst; c*=smoothstep(.95,2.2,l)*(1./(1.+l*.12)); } return c; }
void main(){ gl_FragColor=vec4((S(vec2(-1.,-1.))+S(vec2(1.,-1.))+S(vec2(-1.,1.))+S(vec2(1.,1.)))*.25,1.); }`;
const UP = /* glsl */`uniform sampler2D tA; uniform vec2 uPx; varying vec2 vUv; void main(){ vec3 c=texture2D(tA,vUv).rgb*4.; c+=(texture2D(tA,vUv+vec2(uPx.x,0.)).rgb+texture2D(tA,vUv-vec2(uPx.x,0.)).rgb+texture2D(tA,vUv+vec2(0.,uPx.y)).rgb+texture2D(tA,vUv-vec2(0.,uPx.y)).rgb)*2.; c+=texture2D(tA,vUv+uPx).rgb+texture2D(tA,vUv-uPx).rgb+texture2D(tA,vUv+uPx*vec2(1.,-1.)).rgb+texture2D(tA,vUv+uPx*vec2(-1.,1.)).rgb; gl_FragColor=vec4(c/16.*.85,1.); }`;
const FINAL = /* glsl */`uniform sampler2D tC,tA,tB,tR,tW; uniform vec3 uSun; uniform float uStreet; uniform vec3 uShaft; uniform float uNightK,uWetK,uVig; varying vec2 vUv;
#include <tonemapping_pars_fragment>
void main(){ vec3 c=texture2D(tC,vUv).rgb; vec2 a=texture2D(tA,vUv).rg; if(uStreet>.01){ vec2 q=2./vec2(textureSize(tC,0)); vec4 r=(texture2D(tW,vUv)*2.+texture2D(tW,vUv+vec2(q.x*.7,q.y*2.2))+texture2D(tW,vUv+vec2(-q.x*.7,-q.y*2.2))+texture2D(tW,vUv+vec2(-q.x*1.1,q.y*.8))+texture2D(tW,vUv+vec2(q.x*1.1,-q.y*.8)))/6.; c=c*(1.-r.a)+r.rgb; } float ao=mix(1.,a.r,(1.-smoothstep(.3,1.,a.g))*.8); c*=mix(vec3(ao),vec3(1.),vec3(.10,.04,0.)*(1.-ao)); c+=texture2D(tB,vUv).rgb*mix(.10,.17,uNightK);
  if(uSun.z>.01){ vec2 d=(uSun.xy-vUv)/14.; float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); vec2 u=vUv+d*j; float s=0.; for(int i=0;i<14;i++){ s+=dot(min(texture2D(tR,u).rgb,vec3(4.)),vec3(.33)); u+=d; } c+=uShaft*s/14.*uSun.z*exp(-length((uSun.xy-vUv)*vec2(1.7,1.))*1.6); }
  c=ACESFilmicToneMapping(c);
  float l=dot(c,vec3(.2126,.7152,.0722)); vec3 g=c; g=mix(vec3(l),g,1.10-.10*uWetK); g=mix(g,g*g*(3.-2.*g),.20); g+=(1.-smoothstep(0.,.45,l))*vec3(-.004,.0015,.006)*(1.+uNightK); g*=mix(vec3(1.),vec3(1.02,1.003,.97),smoothstep(.35,.95,l)*(1.-uNightK));
  vec2 v=(vUv-.5)*vec2(1.05,.95); g*=1.-dot(v,v)*uVig; g=clamp(g,0.,1.); g=mix(g*12.92,1.055*pow(max(g,1e-5),vec3(1./2.4))-.055,step(.0031308,g)); gl_FragColor=vec4(g,dot(g,vec3(.299,.587,.114))); }`;
const FXAA = /* glsl */`uniform sampler2D tA; uniform vec2 uPx; uniform float uT; varying vec2 vUv;
void main(){ vec4 M=texture2D(tA,vUv); float m=M.a,nw=texture2D(tA,vUv+vec2(-1.,-1.)*uPx).a,ne=texture2D(tA,vUv+vec2(1.,-1.)*uPx).a,sw=texture2D(tA,vUv+vec2(-1.,1.)*uPx).a,se=texture2D(tA,vUv+vec2(1.,1.)*uPx).a; float lo=min(m,min(min(nw,ne),min(sw,se))),hi=max(m,max(max(nw,ne),max(sw,se))); vec3 c=M.rgb;
  if(hi-lo>max(.035,hi*.11)){ vec2 d=vec2(-((nw+ne)-(sw+se)),(nw+sw)-(ne+se)); float k=max((nw+ne+sw+se)*.03125,.0078); d=clamp(d/(min(abs(d.x),abs(d.y))+k),-8.,8.)*uPx; vec3 A=.5*(texture2D(tA,vUv+d*(1./3.-.5)).rgb+texture2D(tA,vUv+d*(2./3.-.5)).rgb); vec4 B1=texture2D(tA,vUv-d*.5),B2=texture2D(tA,vUv+d*.5); vec3 B=A*.5+.25*(B1.rgb+B2.rgb); float lb=dot(B,vec3(.299,.587,.114)); c=lb<lo||lb>hi?A:B; }
  else c+=(c*4.-texture2D(tA,vUv+vec2(uPx.x,0.)).rgb-texture2D(tA,vUv-vec2(uPx.x,0.)).rgb-texture2D(tA,vUv+vec2(0.,uPx.y)).rgb-texture2D(tA,vUv-vec2(0.,uPx.y)).rgb)*.09;
  float n=fract(sin(dot(gl_FragCoord.xy+fract(uT)*61.,vec2(12.9898,78.233)))*43758.5453)-.5; gl_FragColor=vec4(c+n*.013,1.); }`;

/** Screen-space reflection for the water shader: marches through last frame's depth. */
export const SSR_PARS = /* glsl */`uniform sampler2D uPrevC,uPrevD; uniform mat4 uPrevVP; uniform vec3 uPrevNF; float prevLin(vec2 u){ float d=textureLod(uPrevD,u,0.).r; return d>=.99999?1e6:uPrevNF.x*uPrevNF.y/(uPrevNF.y-d*(uPrevNF.y-uPrevNF.x)); }\n`;
export const SSR_BODY = /* glsl */`if(uPrevNF.z>.5){ vec3 S=normalize(reflect(V,normalize(mix(wN,vec3(0.,1.,0.),.55)))); S.y=max(S.y,.01); float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), t=1.2+ig*.9+distance(vW,cameraPosition)*.012, t0=0.; vec3 hit=vec3(0.); float ok=0.;
  for(int i=0;i<22;i++){ vec4 c=uPrevVP*vec4(vW+S*t,1.); vec2 u=c.xy/c.w*.5+.5; if(c.w<.1||u.x<0.||u.x>1.||u.y<0.||u.y>1.) break; float df=c.w-prevLin(u);
    if(df>.02+c.w*c.w*1.2e-6){ if(df<1.5+t*.3){ float lo=t0,hi=t; for(int k=0;k<4;k++){ float m=(lo+hi)*.5; vec4 q=uPrevVP*vec4(vW+S*m,1.); if(q.w-prevLin(q.xy/q.w*.5+.5)>0.) hi=m; else lo=m; } vec4 q=uPrevVP*vec4(vW+S*hi,1.); u=q.xy/q.w*.5+.5; hit=min(textureLod(uPrevC,u,0.).rgb,vec3(12.)); vec2 e=smoothstep(vec2(0.),vec2(.07,.05),u)*smoothstep(vec2(0.),vec2(.07,.05),1.-u); ok=e.x*e.y*(1.-smoothstep(230.,400.,hi))*step(abs(q.w-prevLin(u)),1.+hi*.06+q.w*.004)*(1.-smoothstep(700.,1600.,distance(vW,cameraPosition))); break; } }
    t0=t; t*=1.3; } radiance=mix(radiance,hit,ok*.92); }`;

export class Post {
  prev: Record<string, { value: any }> = { uPrevC: { value: null }, uPrevD: { value: null }, uPrevVP: { value: new THREE.Matrix4() }, uPrevNF: { value: new THREE.Vector3(.15, 1000, 0) } };
  private rt: THREE.WebGLRenderTarget[] = []; private ao!: THREE.WebGLRenderTarget; private ao2!: THREE.WebGLRenderTarget; private wet!: THREE.WebGLRenderTarget; private mips: THREE.WebGLRenderTarget[] = []; private ldr!: THREE.WebGLRenderTarget; private flip = 0; private w = 0; private h = 0; private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); private scene = new THREE.Scene(); private quad: THREE.Mesh; private m: Record<string, THREE.ShaderMaterial>; private v = new THREE.Vector3();
  constructor() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); this.quad = new THREE.Mesh(g); this.quad.frustumCulled = false; this.scene.add(this.quad);
    const mk = (fragmentShader: string, u: string[], blending: THREE.Blending = THREE.NoBlending) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms: Object.fromEntries(u.map(k => [k, { value: k[0] === 't' && k.length < 3 ? null : k === 'uCamW' ? new THREE.Matrix4() : ['uPx', 'uTan', 'uNF'].includes(k) ? new THREE.Vector2() : ['uSun', 'uShaft'].includes(k) ? new THREE.Vector3() : 0 }])), blending, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
    this.m = { ao: mk(AO, ['tD', 'uPx', 'uTan', 'uNF']), wet: mk(WET, ['tD', 'tC', 'uPx', 'uTan', 'uNF', 'uCamW', 'uK']), blur: mk(BLUR, ['tA', 'uPx']), down: mk(DOWN, ['tA', 'uPx', 'uFirst']), up: mk(UP, ['tA', 'uPx'], THREE.AdditiveBlending), final: mk(FINAL, ['tC', 'tA', 'tB', 'tR', 'uSun', 'uShaft', 'uNightK', 'uWetK', 'uVig', 'tW', 'uStreet', 'toneMappingExposure']), fxaa: mk(FXAA, ['tA', 'uPx', 'uT']) };
  }
  private size(w: number, h: number, samples: number) {
    if (w === this.w && h === this.h) return; this.w = w; this.h = h; for (const t of [...this.rt, ...this.mips, this.ao, this.ao2, this.wet, this.ldr]) { t?.depthTexture?.dispose(); t?.dispose(); }
    const hdr = (a: number, b: number, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, a | 0), Math.max(1, b | 0), { type: THREE.HalfFloatType, depthBuffer: false, ...o });
    this.rt = [0, 1].map(() => { const t = hdr(w, h, { depthBuffer: true, samples }); t.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); return t; }); this.mips = Array.from({ length: LEVELS }, (_, i) => hdr(w >> i + 1, h >> i + 1)); this.ao = hdr(w >> 1, h >> 1); this.ao2 = hdr(w >> 1, h >> 1); this.wet = hdr(w >> 1, h >> 1); this.ldr = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false }); this.prev.uPrevNF.value.z = 0;
  }
  private pass(r: THREE.WebGLRenderer, m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) { this.quad.material = m; r.setRenderTarget(to); r.render(this.scene, this.cam); }
  render(ctx: Ctx, o: { sun: THREE.Vector3; sunCol: THREE.Color; shaft: number; night: number; wet: number; streets: number }) {
    const r = ctx.renderer, c = ctx.camera, s = r.getDrawingBufferSize(new THREE.Vector2()); this.size(s.x, s.y, ctx.settings.quality === 'ultra' ? 4 : 0); const A = this.rt[this.flip], M = this.m, w = s.x, h = s.y;
    r.setRenderTarget(A); r.render(ctx.scene, c); const auto = r.autoClear; r.autoClear = false; const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    const ty = Math.tan(c.fov * Math.PI / 360) / c.zoom; M.ao.uniforms.tD.value = A.depthTexture; M.ao.uniforms.uPx.value.set(2 / w, 2 / h); M.ao.uniforms.uTan.value.set(ty * c.aspect, ty); M.ao.uniforms.uNF.value.set(c.near, c.far); this.pass(r, M.ao, this.ao); M.blur.uniforms.tA.value = this.ao.texture; M.blur.uniforms.uPx.value.set(2 / w, 2 / h); this.pass(r, M.blur, this.ao2);
    if (o.streets > .01) { const U = M.wet.uniforms; U.tD.value = A.depthTexture; U.tC.value = A.texture; U.uPx.value.copy(M.ao.uniforms.uPx.value); U.uTan.value.copy(M.ao.uniforms.uTan.value); U.uNF.value.copy(M.ao.uniforms.uNF.value); U.uCamW.value.copy(c.matrixWorld); U.uK.value = o.streets; this.pass(r, M.wet, this.wet); }
    M.final.uniforms.tW.value = this.wet.texture; M.final.uniforms.uStreet.value = o.streets;
    let src: THREE.Texture = A.texture; this.mips.forEach((t, i) => { M.down.uniforms.tA.value = src; M.down.uniforms.uPx.value.set(.5 / (w >> i), .5 / (h >> i)); M.down.uniforms.uFirst.value = i ? 0 : r.toneMappingExposure; this.pass(r, M.down, t); src = t.texture; });
    for (let i = LEVELS - 1; i > 0; i--) { M.up.uniforms.tA.value = this.mips[i].texture; M.up.uniforms.uPx.value.set(1 / this.mips[i].width, 1 / this.mips[i].height); this.pass(r, M.up, this.mips[i - 1]); }
    const F = M.final.uniforms, p = this.v.copy(c.position).addScaledVector(o.sun, 1000).project(c), front = this.v.z < 1 && Math.abs(p.x) < 1.6 && Math.abs(p.y) < 1.6; F.tC.value = A.texture; F.tA.value = this.ao2.texture; F.tB.value = this.mips[0].texture; F.tR.value = this.mips[1].texture; F.uSun.value.set(p.x * .5 + .5, p.y * .5 + .5, front ? o.shaft : 0); F.uShaft.value.set(o.sunCol.r, o.sunCol.g, o.sunCol.b); F.uNightK.value = o.night; F.uWetK.value = o.wet; F.uVig.value = .34; F.toneMappingExposure.value = r.toneMappingExposure; this.pass(r, M.final, this.ldr);
    M.fxaa.uniforms.tA.value = this.ldr.texture; M.fxaa.uniforms.uPx.value.set(1 / w, 1 / h); M.fxaa.uniforms.uT.value = ctx.time; this.pass(r, M.fxaa, null); r.autoClear = auto; r.shadowMap.autoUpdate = sh;
    const P = this.prev; P.uPrevC.value = A.texture; P.uPrevD.value = A.depthTexture; P.uPrevVP.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); P.uPrevNF.value.set(c.near, c.far, 1); this.flip ^= 1;
  }
}
