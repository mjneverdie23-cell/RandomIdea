/** 73k scanned trees plus undergrowth trees between them: full models near the camera, lit billboards (baked from the same models) beyond. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { decodeTrees, SURF, type Collider } from '../core/world.ts';
import { loadBin } from '../core/data.ts';
import { applyEnv } from '../core/shading.ts';
import { rng } from './noise.ts';
import { atmUniform } from './atmosphere.ts';
import { buildTrees, type TreeModel } from './treegen.ts';

const CELL = 64, GN = 128, CHUNK = 1024, CN = 8, ELO = .14, EHI = .87;      // baked view elevations in radians
/** Shared by every leafy material. uWave: wind x, z, strength; uEye: camera even during the shadow pass. */
export const leafUniforms = { uEye: { value: new THREE.Vector3() }, uNearR: { value: new THREE.Vector2(60, 75) }, uTuftR: { value: new THREE.Vector2(20, 30) }, uWave: { value: new THREE.Vector3() }, uTexW: { value: 2048 } };
export const WIND = /* glsl */`
vec3 leafWind(vec3 base,vec3 p,float top,float flut,float t){ float g=uWave.z, ph=dot(base.xz,vec2(.071,.053)); float gust=.55+.45*sin(t*.55+ph)*sin(t*.23+ph*2.3+1.); float bend=top*top*g*(.35+.65*gust+.25*sin(t*1.7+base.x)); vec3 o=vec3(uWave.x,0.,uWave.y)*bend; o+=vec3(sin(t*3.1+p.x*1.7+p.y),sin(t*2.7+p.z*1.9)*.6,cos(t*3.4+p.z*1.3+p.y*1.1))*flut*(.012+.05*g*gust); return o; }
`;
const DITHER = 'float ign_=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));';
/** Keeps thin foliage from dissolving in the distance: raises alpha with the mip level. */
const COVER = 'vec2 tc_=vMapUv*vec2(uTexW,uTexW*.5); float mip_=max(0.,.5*log2(max(dot(dFdx(tc_),dFdx(tc_)),dot(dFdy(tc_),dFdy(tc_))))); diffuseColor.a*=1.+mip_*.28;';
const NO_FLIP = '#include <normal_fragment_begin>\n normal=normalize(vNormal); nonPerturbedNormal=normal;';

export function leafMaterial(ctx: Ctx, map: THREE.Texture, key: string, fade: 'tree' | 'tuft', snow = .8): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ map, alphaTest: .45, side: THREE.DoubleSide, roughness: .78 });
  applyEnv(m, ctx, { wet: .6, snow, key, patch: s => {
    Object.assign(s.uniforms, leafUniforms); const tuft = fade === 'tuft';
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec2 aux; varying float vAo,vFd,vTone; uniform vec3 uEye,uWave; uniform vec2 uNearR,uTuftR; uniform float uTime;${WIND}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        { vec3 b_=instanceMatrix[3].xyz; float s2_=max(1e-4,dot(instanceMatrix[1].xyz,instanceMatrix[1].xyz)); vec3 w_=(instanceMatrix*vec4(transformed,1.)).xyz; vec3 o_=leafWind(b_,w_,${tuft ? 'max(w_.y-b_.y,0.)*.9' : 'max(w_.y-b_.y,0.)*.055'},aux.y,uTime); ${tuft ? 'vec3 l2_=vec3(dot(instanceMatrix[0].xyz,instanceMatrix[0].xyz)); l2_.y=s2_; transformed+=(vec4(o_*step(1e-6,l2_.x),0.)*instanceMatrix).xyz/max(l2_,1e-4);' : 'transformed+=(vec4(o_,0.)*instanceMatrix).xyz/s2_;'}
        vAo=aux.x; vTone=fract(sin(dot(floor(b_.xz*4.),vec2(12.98,78.23)))*43758.5); float d_=distance(b_.xz,uEye.xz); vFd=${tuft ? '1.-smoothstep(uTuftR.x,uTuftR.y,d_)' : '1.-smoothstep(uNearR.x,uNearR.y,d_)'}; ${tuft ? 'transformed*=mix(.2,1.,vFd);' : ''} }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAo,vFd,vTone; uniform float uTexW; uniform vec3 uSunDir,uSunColor;')
      .replace('#include <map_fragment>', `#include <map_fragment>\n ${COVER} { ${DITHER} if(ign_>=vFd) discard; } diffuseColor.rgb*=vAo*${tuft ? '1.25*mix(vec3(.74,.84,.80),vec3(1.08,1.02,.90),vTone)' : '1.9*mix(vec3(.80,.86,.84),vec3(1.18,1.1,.92),vTone)'};`)
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularColor*=.3; material.specularColorBlended*=.3; material.specularF90=.08;')
      .replace('#include <normal_fragment_begin>', NO_FLIP)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n { float b_=pow(max(dot(normalize(cameraPosition-vEnvP),-uSunDir),0.),3.); reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.1,1.25,.5)*uSunColor*b_*.16*vAo*vAo; }');
  } });
  return m;
}
function depthMaterial(ctx: Ctx, map: THREE.Texture) {
  const m = new THREE.MeshDepthMaterial({ map, alphaTest: .4, side: THREE.DoubleSide }); m.onBeforeCompile = s => { Object.assign(s.uniforms, leafUniforms, { uTime: ctx.env.uniforms.uTime }); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec2 aux; uniform vec3 uWave; uniform float uTime;${WIND}`).replace('#include <begin_vertex>', `#include <begin_vertex>
    #ifdef USE_INSTANCING
    { vec3 b_=instanceMatrix[3].xyz; float s2_=dot(instanceMatrix[1].xyz,instanceMatrix[1].xyz); vec3 w_=(instanceMatrix*vec4(transformed,1.)).xyz; transformed+=(vec4(leafWind(b_,w_,max(w_.y-b_.y,0.)*.055,aux.y,uTime),0.)*instanceMatrix).xyz/s2_; }
    #endif`); }; m.customProgramCacheKey = () => 'leafdepth'; return m;
}

/** Photographs every model from two sides and two heights into a colour and a normal atlas (8 x 6 cells). */
function bake(renderer: THREE.WebGLRenderer, models: TreeModel[], map: THREE.Texture, cw: number, ch: number) {
  const mk = () => new THREE.WebGLRenderTarget(cw * 8, ch * 6, { samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, colorSpace: THREE.NoColorSpace }), color = mk(), normal = mk();
  const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { map: { value: map }, uMode: { value: 0 }, uTexW: leafUniforms.uTexW }, vertexShader: 'attribute vec2 aux; varying vec2 vMapUv; varying float vAo; varying vec3 vN; void main(){ vMapUv=uv; vAo=aux.x; vN=mat3(modelMatrix)*normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform sampler2D map; uniform float uMode,uTexW; varying vec2 vMapUv; varying float vAo; varying vec3 vN; void main(){ vec4 diffuseColor=texture2D(map,vMapUv); ${COVER} if(diffuseColor.a<.45) discard; gl_FragColor=uMode<.5?vec4(sqrt(diffuseColor.rgb*vAo),1.):vec4(normalize(vN)*.5+.5,1.); }`, alphaToCoverage: false });
  const scene = new THREE.Scene(), mesh = new THREE.Mesh(new THREE.BufferGeometry(), mat); scene.add(mesh); mesh.frustumCulled = false; const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 400), old = renderer.getRenderTarget(), cc = new THREE.Color(), ca = renderer.getClearAlpha(); renderer.getClearColor(cc); const auto = renderer.autoClear, tm = renderer.toneMapping; renderer.autoClear = false; renderer.toneMapping = THREE.NoToneMapping;
  [color, normal].forEach((rt, mode) => {
    mat.uniforms.uMode.value = mode; renderer.setClearColor(mode ? 0x80c080 : 0x38402a, 0); rt.scissorTest = false; rt.viewport.set(0, 0, cw * 8, ch * 6); renderer.setRenderTarget(rt); renderer.clear();
    for (let c = 0; c < models.length * 4; c++) { const t = models[c >> 2], el = c & 2 ? EHI : ELO; mesh.geometry = t.geo; mesh.rotation.y = c & 1 ? 1.7 : 0; mesh.updateMatrixWorld(); const hv = (t.h * Math.cos(el) + 2 * t.r * Math.sin(el)) / 2 * 1.03, hw = t.r * 1.03; cam.left = -hw; cam.right = hw; cam.top = hv; cam.bottom = -hv; cam.updateProjectionMatrix(); cam.position.set(0, t.h / 2 + Math.sin(el) * 100, Math.cos(el) * 100); cam.lookAt(0, t.h / 2, 0); rt.viewport.set(c % 8 * cw + 2, (c >> 3) * ch + 2, cw - 4, ch - 4); renderer.setRenderTarget(rt); renderer.render(scene, cam); }
  });
  renderer.setRenderTarget(old); renderer.setClearColor(cc, ca); renderer.autoClear = auto; renderer.toneMapping = tm; mat.dispose(); return { color: color.texture, normal: normal.texture };
}

export class Forest {
  group = new THREE.Group(); n = 0; x!: Float32Array; y!: Float32Array; z!: Float32Array; h!: Float32Array; v!: Uint8Array; start = new Uint32Array(GN * GN + 1);
  models: TreeModel[] = []; bill = { uAmbUp: { value: new THREE.Color() }, uAmbDn: { value: new THREE.Color() }, uFillD: { value: new THREE.Vector2(1800, 2600) } };
  private near: THREE.InstancedMesh[] = []; private chunks: { m: THREE.Mesh; g: THREE.InstancedBufferGeometry; x: number; z: number; main: number; all: number }[] = []; private last = new THREE.Vector3(1e9, 0, 0); private cols = new Map<number, Collider>(); private R: number; private dMain: number; private dFill: number; private cap = 700;
  constructor(ctx: Ctx) { const q = ctx.settings.quality; this.R = { low: 34, medium: 55, high: 78, ultra: 115 }[q]; this.dMain = { low: 1800, medium: 3600, high: 7500, ultra: 12000 }[q]; this.dFill = { low: 0, medium: 1500, high: 3000, ultra: 4500 }[q]; this.group.name = 'trees'; ctx.scene.add(this.group); }
  async load(ctx: Ctx, map: THREE.Texture) {
    const w = ctx.world, T = decodeTrees(await loadBin('trees')), r = rng(99), fill = { low: 0, medium: 2, high: 4, ultra: 5 }[ctx.settings.quality], max = T.n * (1 + fill), X = new Float32Array(max), Z = new Float32Array(max), H = new Float32Array(max), K = new Uint8Array(max), F = new Uint8Array(max); let n = 0;
    for (let i = 0; i < T.n; i++) { if (w.buildingAt(T.x[i], T.z[i]) >= 0 || w.shore(T.x[i], T.z[i]) < .8) continue; X[n] = T.x[i]; Z[n] = T.z[i]; H[n] = T.h[i]; K[n++] = T.kind[i]; }
    const m0 = n, wild = (x: number, z: number) => { const s = w.surfaceAt(x, z); return s === SURF.forest || s === SURF.scrub || s === SURF.wetland; };
    for (let i = 0; i < m0 && fill; i++) { if (!wild(X[i], Z[i])) continue; for (let k = 0; k < fill; k++) { const a = r() * 6.283, d = 3.6 + r() * 8.5, x = X[i] + Math.cos(a) * d, z = Z[i] + Math.sin(a) * d; if (Math.abs(x) > 4090 || Math.abs(z) > 4090 || !wild(x, z) || !wild(x + 2, z) || !wild(x - 2, z) || !wild(x, z + 2) || !wild(x, z - 2)) continue; X[n] = x; Z[n] = z; H[n] = Math.max(3.5, H[i] * (.5 + r() * .45)); K[n] = r() < .12 ? 3 : K[i]; F[n++] = 1; } }
    // sort by 64 m cell so a radius query touches few entries
    const key = new Uint16Array(n), S = this.start; for (let i = 0; i < n; i++) { key[i] = Math.min(GN - 1, (Z[i] + 4096) / CELL | 0) * GN + Math.min(GN - 1, (X[i] + 4096) / CELL | 0); S[key[i] + 1]++; } for (let i = 0; i < GN * GN; i++) S[i + 1] += S[i];
    const at = S.slice(), x = this.x = new Float32Array(n), y = this.y = new Float32Array(n), z = this.z = new Float32Array(n), h = this.h = new Float32Array(n), v = this.v = new Uint8Array(n), f = new Uint8Array(n); this.n = n;
    for (let i = 0; i < n; i++) { const j = at[key[i]]++; x[j] = X[i]; z[j] = Z[i]; h[j] = H[i]; f[j] = F[i]; y[j] = w.heightAt(X[i], Z[i]) - .15; v[j] = (K[i] - 1) * 3 + (H[i] < 9.8 ? 0 : H[i] < 18.5 ? 1 : 2); }
    this.models = buildTrees(); leafUniforms.uTexW.value = (map.image as any).width; leafUniforms.uNearR.value.set(this.R - 14, this.R);
    const mat = leafMaterial(ctx, map, 'tree', 'tree'), dm = depthMaterial(ctx, map); for (const t of this.models) { const m = new THREE.InstancedMesh(t.geo, mat, this.cap); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.count = 0; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.customDepthMaterial = dm; this.near.push(m); this.group.add(m); }
    this.billboards(ctx, bake(ctx.renderer, this.models, map, ctx.settings.quality === 'low' ? 64 : 128, ctx.settings.quality === 'low' ? 128 : 256), f);
  }
  private billboards(ctx: Ctx, atlas: { color: THREE.Texture; normal: THREE.Texture }, f: Uint8Array) {
    const e = ctx.env.uniforms, mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, fog: true, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...atmUniform, ...leafUniforms, ...this.bill, uCol: { value: atlas.color }, uNrm: { value: atlas.normal }, uDim: { value: this.models.map(m => new THREE.Vector2(m.h, m.r)) }, uTime: e.uTime, uSunDir: e.uSunDir, uSunColor: e.uSunColor, uSnow: e.uSnow, uWet: e.uWet },
      vertexShader: `#include <common>
        attribute vec4 iPos; attribute vec2 iVar; uniform vec2 uDim[12],uNearR,uFillD; uniform vec3 uEye,uWave; uniform float uTime; varying vec2 vUv; varying float vFd,vTone,vHt; varying vec4 vRot; varying vec3 vWp;
        #include <fog_pars_vertex>
        void main(){ vec3 c=iPos.xyz; float h=iPos.w; vec3 to=cameraPosition-c-vec3(0.,h*.5,0.); float dn=distance(c.xz,uEye.xz); vFd=smoothstep(uNearR.x,uNearR.y,dn);
          int v=int(mod(iVar.x,16.)+.5); float fil=step(15.5,iVar.x); if(fil>.5) vFd*=1.-smoothstep(uFillD.x,uFillD.y,dn);
          vec2 dim=uDim[v]; float s=h/dim.x, el=atan(to.y,length(to.xz)), hi=step(.47,el), E=hi>.5?${EHI}:${ELO}, W=dim.y*s*1.03*(1.+.35*smoothstep(1300.,3200.,dn)); vec2 q=position.xy; vec3 f=normalize(vec3(to.x,0.,to.z)+1e-5), r=vec3(f.z,0.,-f.x), u=vec3(0.,1.,0.)*cos(E)-f*sin(E);
          float hv=(h*cos(E)+2.*dim.y*s*sin(E))*.5*1.03; float sw=uWave.z*.03*h*(q.y*.5+.5)*sin(uTime*.9+c.x*.071+c.z*.053)*step(dn,500.); vec3 p=c+vec3(0.,h*.5,0.)+r*(q.x*W+sw)+u*q.y*hv; float mir=iVar.y<.5?-1.:1., cell=float(v)*4.+hi*2.+step(.5,fract(iVar.y*7.)); vec2 cl=vec2(mod(cell,8.),floor(cell/8.));
          vUv=(cl+vec2(q.x*mir*.5+.5,q.y*.5+.5)*vec2(.965,.982)+vec2(.0175,.009))/vec2(8.,6.); vRot=vec4(f.z,f.x,mir,0.); vTone=fract(iVar.y*13.7); vHt=q.y*.5+.5; vWp=p; vec4 mvPosition=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mvPosition; if(vFd<.004) gl_Position=vec4(2.,2.,2.,1.);
          #include <fog_vertex>
        }`,
      fragmentShader: `#include <common>
        uniform sampler2D uCol,uNrm; uniform vec3 uSunDir,uSunColor,uAmbUp,uAmbDn; uniform float uSnow,uWet; varying vec2 vUv; varying float vFd,vTone,vHt; varying vec4 vRot; varying vec3 vWp;
        #include <fog_pars_fragment>
        void main(){ vec4 t=texture2D(uCol,vUv); vec2 tc=vUv*vec2(1024.,1536.); float mip=max(0.,.5*log2(max(dot(dFdx(tc),dFdx(tc)),dot(dFdy(tc),dFdy(tc))))); if(t.a*(1.+mip*.34)<.42) discard; ${DITHER} if(ign_<1.-vFd) discard;
          vec3 a=t.rgb/max(t.a,.3); a*=a*1.9; a*=mix(vec3(.80,.86,.84),vec3(1.18,1.1,.92),vTone); vec3 n=texture2D(uNrm,vUv).rgb/max(t.a,.3)*2.-1.; n.x*=vRot.z; n=normalize(vec3(n.x*vRot.x+n.z*vRot.y,n.y,-n.x*vRot.y+n.z*vRot.x)); float shade=mix(.42,1.,smoothstep(0.,.55,vHt));
          a*=1.-.28*uWet; a=mix(a,vec3(.8,.84,.9),smoothstep(.25,.75,n.y)*clamp(uSnow*1.5-vTone*.5,0.,1.)*.75);
          float nl=dot(n,uSunDir); vec3 sun=uSunColor*atmCloudShadow(vWp)*.3183*(max(nl*.85+.15,0.)+pow(max(dot(normalize(cameraPosition-vWp),-uSunDir),0.),3.)*.45); vec3 c=a*(sun*shade+mix(uAmbDn,uAmbUp,n.y*.5+.5)*shade); gl_FragColor=vec4(c,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }` });
    const base = new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3), lists: number[][] = Array.from({ length: CN * CN * 2 }, () => []); for (let i = 0; i < this.n; i++) lists[((Math.min(CN - 1, (this.z[i] + 4096) / CHUNK | 0) * CN + Math.min(CN - 1, (this.x[i] + 4096) / CHUNK | 0)) * 2) + f[i]].push(i);
    const r = rng(4); for (let c = 0; c < CN * CN; c++) {
      const L = lists[c * 2].concat(lists[c * 2 + 1]); if (!L.length) continue; const p = new Float32Array(L.length * 4), q = new Float32Array(L.length * 2); let y0 = 1e9, y1 = -1e9; L.forEach((i, k) => { p[k * 4] = this.x[i]; p[k * 4 + 1] = this.y[i]; p[k * 4 + 2] = this.z[i]; p[k * 4 + 3] = this.h[i]; q[k * 2] = this.v[i] + (f[i] ? 16 : 0); q[k * 2 + 1] = r(); y0 = Math.min(y0, this.y[i]); y1 = Math.max(y1, this.y[i] + this.h[i]); });
      const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', base); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('iPos', new THREE.InstancedBufferAttribute(p, 4)); g.setAttribute('iVar', new THREE.InstancedBufferAttribute(q, 2)); g.instanceCount = L.length; const x = (c % CN + .5) * CHUNK - 4096, z = ((c / CN | 0) + .5) * CHUNK - 4096; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(x, (y0 + y1) / 2, z), Math.hypot(CHUNK * .72, (y1 - y0) / 2 + 20));
      const m = new THREE.Mesh(g, mat); m.name = 'forest'; this.group.add(m); this.chunks.push({ m, g, x, z, main: lists[c * 2].length, all: L.length });
    }
  }
  update(ctx: Ctx) {
    const c = ctx.camera.position, e = leafUniforms; e.uEye.value.copy(c); this.bill.uFillD.value.set(this.dFill * .7, this.dFill); if (!this.n) return;
    for (const k of this.chunks) { const d = Math.hypot(Math.max(0, Math.abs(c.x - k.x) - CHUNK / 2), Math.max(0, Math.abs(c.z - k.z) - CHUNK / 2)); k.m.visible = d < this.dMain; k.g.instanceCount = d < this.dFill ? k.all : k.main; }
    if (Math.hypot(c.x - this.last.x, c.z - this.last.z) < 5) return; this.last.copy(c); const R = this.R + 6, cnt = new Array(12).fill(0), keep = new Set<number>(), pp = ctx.player.pos;
    const i0 = Math.max(0, (c.x - R + 4096) / CELL | 0), i1 = Math.min(GN - 1, (c.x + R + 4096) / CELL | 0), j0 = Math.max(0, (c.z - R + 4096) / CELL | 0), j1 = Math.min(GN - 1, (c.z + R + 4096) / CELL | 0);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) for (let k = this.start[j * GN + i]; k < this.start[j * GN + i + 1]; k++) {
      const dx = this.x[k] - c.x, dz = this.z[k] - c.z; if (dx * dx + dz * dz > R * R) continue; const v = this.v[k]; if (Math.abs(this.x[k] - pp.x) < 45 && Math.abs(this.z[k] - pp.z) < 45 && this.h[k] > 4.5) keep.add(k); if (cnt[v] >= this.cap) continue;
      const s = this.h[k] / this.models[v].h, a = (this.x[k] * 13.7 + this.z[k] * 7.3) % 6.283, co = Math.cos(a) * s, si = Math.sin(a) * s, M = this.near[v].instanceMatrix.array as Float32Array, o = cnt[v]++ * 16; M[o] = co; M[o + 1] = 0; M[o + 2] = -si; M[o + 3] = 0; M[o + 4] = 0; M[o + 5] = s; M[o + 6] = 0; M[o + 7] = 0; M[o + 8] = si; M[o + 9] = 0; M[o + 10] = co; M[o + 11] = 0; M[o + 12] = this.x[k]; M[o + 13] = this.y[k]; M[o + 14] = this.z[k]; M[o + 15] = 1;
    }
    this.near.forEach((m, v) => { m.count = cnt[v]; m.visible = cnt[v] > 0; m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, cnt[v] * 16); m.instanceMatrix.needsUpdate = true; });
    for (const [k, col] of this.cols) if (!keep.has(k)) { ctx.world.removeCollider(col); this.cols.delete(k); } for (const k of keep) if (!this.cols.has(k)) this.cols.set(k, ctx.world.addCollider({ x: this.x[k], z: this.z[k], r: .1 + this.h[k] * .012, y0: this.y[k] - 1, y1: this.y[k] + this.h[k], tag: 'tree' }));
  }
}
