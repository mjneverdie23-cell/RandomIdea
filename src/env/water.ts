/** The sea out to the horizon and the lakes. Wave shape is shared by the shader and waveHeight(). */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { RAIN_RINGS } from '../core/shading.ts';
import { pointInRing } from '../core/world.ts';
import { rippleTexture } from './noise.ts';
import { smoothstep } from './atmosphere.ts';

/** direction x, z, wavelength m, relative height */
const WAVES = [[.86, .51, 34, .3], [.98, -.2, 21, .24], [.64, .77, 13.5, .19], [.3, .95, 8.7, .13], [1, .1, 5.6, .08], [.5, -.86, 3.7, .05]].map(([x, z, l, a]) => { const n = Math.hypot(x, z), k = 2 * Math.PI / l; return { kx: x / n * k, kz: z / n * k, w: Math.sqrt(9.81 * k), a }; });
const ON = 256, OC = 32;      // openness grid: 256 cells of 32 m

/** How exposed each spot is: 0 in a narrow harbour, 1 out on the fjord. */
function openness(ctx: Ctx): Uint8Array {
  const d = new Float32Array(ON * ON), S = ctx.world.sdf, at = (i: number, j: number) => i < 0 || j < 0 || i >= ON || j >= ON ? 60 : d[j * ON + i];
  for (let j = 0; j < ON; j++) for (let i = 0; i < ON; i++) { let land = 0; for (let b = 2; b < 16; b += 4) for (let a = 2; a < 16; a += 4) if (S[(j * 16 + b) * 4096 + i * 16 + a] >= 128) land++; d[j * ON + i] = land > 3 ? 0 : 1e4; }
  for (let j = 0; j < ON; j++) for (let i = 0; i < ON; i++) d[j * ON + i] = Math.min(d[j * ON + i], at(i - 1, j) + 1, at(i, j - 1) + 1, at(i - 1, j - 1) + 1.41, at(i + 1, j - 1) + 1.41);
  for (let j = ON - 1; j >= 0; j--) for (let i = ON - 1; i >= 0; i--) d[j * ON + i] = Math.min(d[j * ON + i], at(i + 1, j) + 1, at(i, j + 1) + 1, at(i + 1, j + 1) + 1.41, at(i - 1, j + 1) + 1.41);
  return Uint8Array.from(d, v => 255 * (.07 + .93 * smoothstep(1.5, 26, v)));
}

/** Highest thing (hill, wood or house) in each 32 m cell, 3 m steps: what the water can mirror. */
function skyline(ctx: Ctx): Uint8Array {
  const o = new Uint8Array(ON * ON), H = ctx.world.heights, S = ctx.world.surface;
  for (let j = 0; j < ON; j++) for (let i = 0; i < ON; i++) { let m = 0, wood = 0; for (let b = 0; b <= 8; b += 2) for (let a = 0; a <= 8; a += 2) m = Math.max(m, H[(j * 8 + b) * 2049 + i * 8 + a]); for (let b = 4; b < 16; b += 8) for (let a = 4; a < 16; a += 8) if (S[(j * 16 + b) * 4096 + i * 16 + a] === 9) wood = 12; o[j * ON + i] = ctx.world.isWater((i + .5) * OC - 4096, (j + .5) * OC - 4096) && m < 6 ? 0 : Math.min(255, (m + wood) / 3); }
  for (const b of ctx.world.buildings) { const i = Math.max(0, Math.min(ON - 1, ((b.minX + b.maxX) / 2 + 4096) / OC | 0)), j = Math.max(0, Math.min(ON - 1, ((b.minZ + b.maxZ) / 2 + 4096) / OC | 0)), k = j * ON + i; o[k] = Math.max(o[k], Math.min(255, (b.base + b.height * .85) / 3)); }
  return o;
}

const VS_PARS = /* glsl */`
varying vec3 vW; varying float vOpen; uniform sampler2D uOpen; uniform vec4 uWave[${WAVES.length}]; uniform float uAmp;
`;
const VS = /* glsl */`
vec3 transformed=position;
#ifdef LAKE
vW=(modelMatrix*vec4(position,1.)).xyz; vOpen=.08;
#else
vW=(modelMatrix*vec4(position,1.)).xyz; vOpen=textureLod(uOpen,(vW.xz+4096.)/8192.,0.).r; float d_=length(vW.xz-cameraPosition.xz), f_=1.-smoothstep(250.,900.,d_), h_=0.;
for(int i=0;i<${WAVES.length};i++){ float t_=dot(vW.xz,uWave[i].xy)+uWave[i].z; h_+=uWave[i].w*(sin(t_)-.18*cos(2.*t_)); }
transformed.y+=h_*uAmp*vOpen*f_-smoothstep(1500.,9000.,d_)*1.2; vW.y+=h_*uAmp*vOpen*f_;
#endif
`;
const FS_PARS = /* glsl */`
varying vec3 vW; varying float vOpen; uniform sampler2D uRip,uSdf,uHills; uniform vec4 uWave[${WAVES.length}]; uniform float uAmp,uTime,uRain,uWindS,uHillsOn,uNightW; uniform vec3 uHillCol; uniform vec2 uFlow; uniform sampler2D uNoiseW;
float wShore; float wFoam; vec3 wN;
float shoreAt(vec2 p){ return (texture2D(uSdf,(p+4096.)/8192.).r*255.-128.)/4.; }
${RAIN_RINGS}`;
/** Runs where three would read the colour map: shore distance, foam, water colour. */
const FS_COLOR = /* glsl */`
{
  vec3 toC=cameraPosition-vW; float dist=length(toC); bool inside=abs(vW.x)<4094.&&abs(vW.z)<4094.;
  wShore=inside?-shoreAt(vW.xz):32.;
#ifndef LAKE
  if(wShore<-2.2) discard;
#endif
  float rough=clamp(uWindS/14.,0.,1.), op=mix(.35,1.,vOpen);
  vec2 p=vW.xz; vec2 r1=texture2D(uRip,p*.031+uFlow*.010).rg-.5, r2=texture2D(uRip,p.yx*.0113-uFlow.yx*.0041).rg-.5, r3=texture2D(uRip,p*.127+uFlow*.029).rg-.5, r4=texture2D(uRip,p.yx*.43-uFlow.yx*.07).rg-.5;
  float near=exp(-dist*.02), mid=exp(-dist*.0035); float calm=(.28+.9*rough)*op;
#ifdef LAKE
  calm=.12+.3*rough;
#endif
  vec2 sl=(r2.yx*.7*mix(.35,1.,mid)+r1*.75*mix(.12,1.,mid)+r3*.8*near+r4.yx*.7*exp(-dist*.05))*calm;
#ifndef LAKE
  float f_=1.-smoothstep(250.,900.,dist); for(int i=0;i<${WAVES.length};i++){ float t_=dot(p,uWave[i].xy)+uWave[i].z; sl+=uWave[i].xy*uWave[i].w*(cos(t_)+.36*sin(2.*t_))*uAmp*vOpen*f_; }
#endif
  if(uRain>.02&&dist<45.) sl+=envRings(p,uTime)*.35*uRain*(1.-dist/45.);
  wN=normalize(vec3(-sl.x,1.,-sl.y));
  float n1=texture2D(uNoiseW,p*.043+uFlow*.006).b, n2=texture2D(uNoiseW,p*.0071+uFlow*.0012).g, n3=texture2D(uNoiseW,p*.19-uFlow*.02).r;
  float surge=.5+.5*sin(uTime*.7+n2*14.+wShore*1.1); float edge=1.-smoothstep(.1,.35+2.*op*(.2+rough)+surge*.8*op,wShore); edge*=1.-smoothstep(250.,900.,dist); wFoam=edge*smoothstep(.42,.66,n1*.6+n3*.5)*(.1+.75*op);
#ifndef LAKE
  float cap=smoothstep(.62-.1*rough,.78,n2*.55+n3*.38+r2.x*.35)*smoothstep(.42,1.,rough)*vOpen*(1.-smoothstep(500.,2600.,dist)); wFoam=max(wFoam,cap*smoothstep(.4,.6,n1)*.85);
#else
  wFoam*=.35;
#endif
  float deep=smoothstep(.5,18.,wShore); vec3 wc=mix(vec3(.05,.092,.066),vec3(.010,.036,.044),deep); wc*=1.+.35*(n2-.5);
  diffuseColor.rgb=mix(wc,vec3(.72,.77,.78),wFoam); diffuseColor.a=mix(smoothstep(-.6,2.6,wShore)*.75+.25,1.,smoothstep(20.,120.,dist));
}
`;
const FS_LIGHT = /* glsl */`
material.specularColor=vec3(.0205); material.specularColorBlended=vec3(.0205); material.specularF90=1.;
`;
/** After the ambient reflection is known: the hills (and the town when screen-space reflections are on) mirror in the water. */
const FS_REFLECT = /* glsl */`
#ifdef USE_ENVMAP
{
  vec3 V=normalize(vW-cameraPosition), n=normalize(mix(wN,vec3(0.,1.,0.),.35)), R=reflect(V,n); R.y=abs(R.y);
  vec2 Rh=normalize(R.xz+1e-5); float el=R.y/max(length(R.xz),1e-3), sp=.05+.22*material.roughness, occ=0.;
  float dd=45.; for(int i=0;i<HILL_TAPS;i++){ vec2 q=vW.xz+Rh*dd; float hh=texture2D(uHills,(q+4096.)/8192.).r*765.; occ=max(occ,smoothstep(-sp,sp,(hh-vW.y)/dd-el)*step(1.5,hh)); dd*=HILL_STEP; }
  radiance=mix(radiance,uHillCol,occ*uHillsOn*.88);
  SSR_HOOK
}
#endif
`;

export class Water {
  sea: THREE.Mesh; lakes: THREE.Mesh | null = null; amp = 1; uniforms: Record<string, { value: any }>;
  private open: Uint8Array; private uw: THREE.Vector4[]; private lakeBox: { x0: number; z0: number; x1: number; z1: number; r: number[]; y: number }[] = []; private flow = new THREE.Vector2();
  private ctx: Ctx;
  constructor(ctx: Ctx, noise: THREE.Texture) {
    this.ctx = ctx;
    const { world, settings } = ctx, tex = (d: Uint8Array, w: number, h: number) => { const t = new THREE.DataTexture(d, w, h, THREE.RedFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
    this.open = openness(ctx); const openT = tex(this.open, ON, ON); let sdf: Uint8Array = world.sdf, sn = 4096; if (settings.quality === 'low') { sn = 2048; sdf = new Uint8Array(sn * sn); for (let j = 0, k = 0; j < sn; j++) for (let i = 0; i < sn; i++, k++) sdf[k] = world.sdf[j * 2 * 4096 + i * 2]; }
    this.uw = WAVES.map(w => new THREE.Vector4(w.kx, w.kz, 0, w.a));
    this.uniforms = { uOpen: { value: openT }, uSdf: { value: tex(sdf, sn, sn) }, uRip: { value: rippleTexture() }, uNoiseW: { value: noise }, uHills: { value: tex(skyline(ctx), ON, ON) }, uWave: { value: this.uw }, uAmp: { value: 1 }, uTime: ctx.env.uniforms.uTime, uRain: { value: 0 }, uWindS: { value: 4 }, uHillsOn: { value: 1 }, uNightW: ctx.env.uniforms.uNight, uHillCol: { value: new THREE.Color() }, uFlow: { value: this.flow } };
    const q = settings.quality, A = q === 'low' ? 64 : 128, fine = q === 'low' ? 2 : 1, pos: number[] = [0, 0, 0], idx: number[] = []; let r = 0;
    for (let i = 0; r < 34000; i++) { r += Math.max(.8, r < 320 ? r * .042 : r * .13) * fine; for (let a = 0; a < A; a++) { const t = (a + (i & 1) * .5) / A * Math.PI * 2; pos.push(Math.cos(t) * r, 0, Math.sin(t) * r); } }
    const rings = (pos.length / 3 - 1) / A; for (let a = 0; a < A; a++) { const n = (a + 1) % A; idx.push(0, 1 + n, 1 + a); for (let i = 0; i < rings - 1; i++) { const p = 1 + i * A, s = p + A; if (i & 1) idx.push(p + a, p + n, s + n, p + a, s + n, s + a); else idx.push(p + a, p + n, s + a, p + n, s + n, s + a); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(idx);
    this.sea = new THREE.Mesh(g, this.material(false)); this.sea.frustumCulled = false; this.sea.renderOrder = -5; this.sea.receiveShadow = true; this.sea.name = 'water'; ctx.scene.add(this.sea); this.buildLakes();
  }
  private material(lake: boolean) {
    const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .08, metalness: 0, transparent: true }); const low = this.ctx.settings.quality === 'low'; m.defines = { ...m.defines, HILL_TAPS: low ? 3 : 7, HILL_STEP: low ? '4.5' : '1.95', ...(lake ? { LAKE: '' } : {}) };
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, this.uniforms); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + VS_PARS).replace('#include <begin_vertex>', VS);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + FS_PARS + (m.userData.ssrPars ?? '')).replace('#include <map_fragment>', FS_COLOR)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor; { float d=distance(cameraPosition,vW); roughnessFactor=mix(.055,.24,smoothstep(20.,1500.,d))+.05*clamp(uWindS/16.,0.,1.)*vOpen; roughnessFactor=mix(roughnessFactor,.85,wFoam); }')
        .replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(wN,0.)).xyz);').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>' + FS_LIGHT)
        .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>' + FS_REFLECT.replace('SSR_HOOK', m.userData.ssr ?? ''));
    };
    m.customProgramCacheKey = () => `water${lake}${m.userData.ssr ? 1 : 0}`; return m;
  }
  /** Post-processing calls this to add screen-space reflections. */
  setSSR(pars: string, body: string, uniforms: Record<string, { value: any }>) { Object.assign(this.uniforms, uniforms); for (const o of [this.sea, this.lakes]) if (o) { const m = o.material as THREE.Material; m.userData.ssrPars = pars; m.userData.ssr = body; m.needsUpdate = true; } }
  private buildLakes() {
    const pos: number[] = [], idx: number[] = [];
    for (const l of this.ctx.world.lakes) {
      const ring = (a: number[]) => { const o: THREE.Vector2[] = []; for (let i = 0; i < a.length; i += 2) o.push(new THREE.Vector2(a[i], a[i + 1])); return o; }, c = ring(l.r[0]), h = l.r.slice(1).filter(a => a.length >= 6).map(ring); if (c.length < 3) continue;
      const f = THREE.ShapeUtils.triangulateShape(c, h), b = pos.length / 3; for (const p of [c, ...h].flat()) pos.push(p.x, l.y, p.y); for (const t of f) idx.push(b + t[0], b + t[2], b + t[1]);
      const bx = { x0: 1e9, z0: 1e9, x1: -1e9, z1: -1e9, r: l.r[0], y: l.y }; for (const p of c) { bx.x0 = Math.min(bx.x0, p.x); bx.x1 = Math.max(bx.x1, p.x); bx.z0 = Math.min(bx.z0, p.y); bx.z1 = Math.max(bx.z1, p.y); } this.lakeBox.push(bx);
    }
    // make every triangle face up whatever the ring direction was
    for (let i = 0; i < idx.length; i += 3) { const [a, b, c] = [idx[i] * 3, idx[i + 1] * 3, idx[i + 2] * 3]; if ((pos[b + 2] - pos[a + 2]) * (pos[c] - pos[a]) - (pos[b] - pos[a]) * (pos[c + 2] - pos[a + 2]) < 0) { const t = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = t; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(idx);
    this.lakes = new THREE.Mesh(g, this.material(true)); this.lakes.receiveShadow = true; this.lakes.renderOrder = -5; this.lakes.name = 'lakes'; this.ctx.scene.add(this.lakes);
  }
  private openAt(x: number, z: number) { const u = Math.max(0, Math.min(ON - 1.001, (x + 4096) / OC - .5)), v = Math.max(0, Math.min(ON - 1.001, (z + 4096) / OC - .5)), i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * ON + i, O = this.open; return ((O[k] * (1 - f) + O[k + 1] * f) * (1 - g) + (O[k + ON] * (1 - f) + O[k + ON + 1] * f) * g) / 255; }
  height(x: number, z: number): number {
    for (const l of this.lakeBox) if (x > l.x0 && x < l.x1 && z > l.z0 && z < l.z1 && pointInRing(l.r, x, z)) return l.y;
    let h = 0; for (let i = 0; i < WAVES.length; i++) { const w = this.uw[i], t = x * w.x + z * w.y + w.z; h += w.w * (Math.sin(t) - .18 * Math.cos(2 * t)); } return h * this.amp * this.openAt(x, z);
  }
  update(dt: number, wind: number, rain: number, cam: THREE.Vector3, hill: THREE.Color) {
    this.amp += ((.16 + Math.pow(wind / 10, 1.5) * .62) - this.amp) * (dt ? Math.min(1, dt * .08) : 0); this.uniforms.uAmp.value = this.amp; this.uniforms.uRain.value = rain; this.uniforms.uWindS.value = wind; const f = 1 + wind * .12; this.flow.x += dt * f; this.flow.y += dt * f * .35;
    for (let i = 0; i < WAVES.length; i++) this.uw[i].z = (this.uw[i].z + WAVES[i].w * dt) % (Math.PI * 2);
    this.sea.position.set(Math.round(cam.x / 2) * 2, 0, Math.round(cam.z / 2) * 2); (this.uniforms.uHillCol.value as THREE.Color).copy(hill);
  }
  settle(wind: number) { this.amp = .16 + Math.pow(wind / 10, 1.5) * .62; }
}
