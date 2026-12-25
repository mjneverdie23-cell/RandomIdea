/**
 * Draws every vehicle with a handful of instanced meshes: one per model, level of detail and part (body, glass, wheel style).
 * Per instance: matrix, paint colour (aPaint) and state (aState = head light, brake, blinker bits + siren, damage).
 */
import * as THREE from 'three';
import { applyEnv } from '../core/shading.ts';
import type { Ctx } from '../core/types.ts';
import { wheelGeo, type ModelDef, type WheelStyle } from './models.ts';
import type { Parts } from './geo.ts';

const VERT_HEAD = `
attribute vec4 _surf; attribute vec3 aPaint; attribute vec4 aState; varying vec4 vSurf; varying vec3 vPaint; varying float vEm; varying float vDmg;
float vhash(vec3 p){ return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453); }
float vnoise(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); float a=mix(mix(vhash(i),vhash(i+vec3(1,0,0)),f.x),mix(vhash(i+vec3(0,1,0)),vhash(i+vec3(1,1,0)),f.x),f.y),b=mix(mix(vhash(i+vec3(0,0,1)),vhash(i+vec3(1,0,1)),f.x),mix(vhash(i+vec3(0,1,1)),vhash(i+vec3(1,1,1)),f.x),f.y); return mix(a,b,f.z); }`;
const VERT_BODY = `#include <begin_vertex>
{ vSurf=_surf; vPaint=aPaint; vDmg=aState.w; int ch=int(_surf.w*16.+.5); float bl=mod(aState.z,4.), si=step(4.,aState.z), e=0.;
  float on=step(fract(uTime*1.45),.5), fl=fract(uTime*1.9), burst=step(.5,fract(uTime*11.));
  if(ch==1) e=.12+aState.x*3.2; else if(ch==2) e=aState.x*.75+max(0.,aState.y)*1.1; else if(ch==3) e=max(0.,aState.y)*2.6;
  else if(ch==4) e=on*2.6*step(.5,bl)*(1.-step(1.5,bl)*step(bl,2.5)); else if(ch==5) e=on*2.6*step(1.5,bl);
  else if(ch==6) e=.05+si*7.*burst*step(fl,.45); else if(ch==7) e=.05+si*7.*burst*step(.5,fl); else if(ch==8) e=step(aState.y,-.5)*2.;
  else if(ch==9) e=.9; else if(ch==10) e=uNight*1.3; else if(ch==11) e=.5+aState.z*3.;
  if(aState.w>.98) e=0.; vEm=e;
  #ifdef LIVERY
    vLP=position; vLN=normal;
  #endif
  if(aState.w>.01){ vec3 q=position*2.1+aPaint*9.; float d=max(0.,vnoise(q)+.5*vnoise(q*2.3)-.62); transformed-=normal*d*aState.w*.42; } }`;
/** Shared by body, glass and wheels. */
export type Livery = 'police' | 'ambulance';
const LIVERY: Record<Livery, string> = { // side bands painted by the shader so they follow the body shape
  police: `if(abs(vLN.x)>.45){ float b_=step(.56,vLP.y)*step(vLP.y,.98)*step(-1.62,vLP.z)*step(vLP.z,1.72), q_=mod(floor(vLP.z/.42)+floor((vLP.y-.56)/.21),2.); vec3 k_=mix(vec3(.006,.008,.012),vec3(.92,.72,.0),q_); diffuseColor.rgb=mix(diffuseColor.rgb,k_,b_); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.01,.05,.32),step(.49,vLP.y)*step(vLP.y,.535)); }`,
  ambulance: `if(abs(vLN.x)>.45){ float b_=step(.8,vLP.y)*step(vLP.y,1.32)*step(-1.1,vLP.z), q_=mod(floor(vLP.z/.55)+floor((vLP.y-.8)/.26),2.); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.0,.16,.045),b_*q_); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.55,.01,.015),step(1.95,vLP.y)*step(vLP.y,2.07)*step(-.9,vLP.z)); }`,
};
function material(ctx: Ctx, kind: 'body' | 'glass' | 'far', map?: THREE.Texture, livery?: Livery) {
  const near = kind === 'body' && ctx.settings.quality !== 'low', o = { vertexColors: true, roughness: 1, metalness: 1, map: map ?? null };
  const m = near ? new THREE.MeshPhysicalMaterial({ ...o, clearcoat: 1, clearcoatRoughness: .06 }) : new THREE.MeshStandardMaterial(o);
  if (map) m.side = THREE.DoubleSide;   // some loaded panels are wound inside out
  if (kind === 'glass') { m.transparent = true; m.opacity = .52; m.depthWrite = false; }
  const lv = livery ? '#define LIVERY\nvarying vec3 vLP; varying vec3 vLN;\n' : '', patch = (s: THREE.WebGLProgramParametersWithUniforms) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${lv}uniform float uTime,uNight;${VERT_HEAD}`).replace('#include <begin_vertex>', VERT_BODY);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + lv + 'varying vec4 vSurf; varying vec3 vPaint; varying float vEm; varying float vDmg;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        diffuseColor.rgb*=mix(vec3(1.),vPaint,vSurf.x); ${livery ? `if(vSurf.x>.5){ ${LIVERY[livery]} }` : ''} { float b_=smoothstep(.9,1.,vDmg); diffuseColor.rgb*=1.-.35*vDmg*fract(sin(dot(floor(vEnvP*3.),vec3(3.1,7.7,5.3)))*91.7); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.018,.016,.015),b_); }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(vSurf.y,.85,smoothstep(.6,1.,vDmg));')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor=vSurf.z*(1.-smoothstep(.9,1.,vDmg));')
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
        #ifdef USE_CLEARCOAT
          material.clearcoat*=vSurf.x*(1.-smoothstep(.4,.9,vDmg));
        #endif`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vEm;')
      .replace('#include <opaque_fragment>', kind === 'glass' ? 'diffuseColor.a=clamp(diffuseColor.a+.55*pow(1.-abs(dot(normalize(vViewPosition),normal)),3.),0.,1.);\n#include <opaque_fragment>' : '#include <opaque_fragment>');
  };
  return applyEnv(m, ctx, { wet: .35, snow: kind === 'glass' ? .2 : .55, key: `veh-${kind}-${near}-${!!map}-${livery ?? ''}`, patch });
}

/** One instanced mesh that is refilled every frame. */
class Bucket {
  mesh: THREE.InstancedMesh; n = 0; private paint!: THREE.InstancedBufferAttribute; private state!: THREE.InstancedBufferAttribute; private base: THREE.BufferGeometry; private parent: THREE.Object3D; private cap = 0;
  constructor(base: THREE.BufferGeometry, mat: THREE.Material, parent: THREE.Object3D, shadow: boolean, order = 0, cap = 8) {
    this.base = base; this.parent = parent; this.mesh = new THREE.InstancedMesh(base, mat, 1); this.mesh.castShadow = shadow; this.mesh.receiveShadow = !mat.transparent; this.mesh.frustumCulled = false; this.mesh.renderOrder = order; this.mesh.matrixAutoUpdate = false; this.grow(cap); parent.add(this.mesh);
  }
  private grow(cap: number) {
    const im = new THREE.InstancedBufferAttribute(new Float32Array(cap * 16), 16), g = new THREE.BufferGeometry(); for (const k in this.base.attributes) g.setAttribute(k, this.base.attributes[k]); g.setIndex(this.base.index); g.boundingSphere = this.base.boundingSphere;
    const p = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), s = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4);
    if (this.cap) { (im.array as Float32Array).set(this.mesh.instanceMatrix.array); (p.array as Float32Array).set(this.paint.array); (s.array as Float32Array).set(this.state.array); this.mesh.geometry.dispose(); }
    for (const a of [im, p, s]) a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aPaint', p); g.setAttribute('aState', s); this.mesh.geometry = g; this.mesh.instanceMatrix = im; this.paint = p; this.state = s; this.cap = cap;
  }
  add(m: THREE.Matrix4, c: THREE.Color, a: number, b: number, z: number, w: number) {
    if (this.n >= this.cap) this.grow(this.cap * 2); const i = this.n++, P = this.paint.array as Float32Array, S = this.state.array as Float32Array; m.toArray(this.mesh.instanceMatrix.array, i * 16); P[i * 3] = c.r; P[i * 3 + 1] = c.g; P[i * 3 + 2] = c.b; S[i * 4] = a; S[i * 4 + 1] = b; S[i * 4 + 2] = z; S[i * 4 + 3] = w;
  }
  flush() { const m = this.mesh; m.count = this.n; m.visible = this.n > 0; if (this.n) for (const [a, k] of [[m.instanceMatrix, 16], [this.paint, 3], [this.state, 4]] as [THREE.InstancedBufferAttribute, number][]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * k); a.needsUpdate = true; } this.n = 0; }
  dispose() { this.parent.remove(this.mesh); this.mesh.geometry.dispose(); }
}
interface Look { def: ModelDef; body: Bucket[]; glass: (Bucket | null)[]; extra: Bucket | null }
/** What the renderer needs to know about one vehicle. */
export interface Drawable { matrix: THREE.Matrix4; color: THREE.Color; head: number; brake: number; blink: number; damage: number; wheels?: { spin: number; steer: number; susp: Float32Array } }

const _m = new THREE.Matrix4(), _w = new THREE.Matrix4(), _r = new THREE.Matrix4(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), white = new THREE.Color(1, 1, 1);
export class VehicleRenderer {
  root = new THREE.Group(); private looks = new Map<string, Look>(); private wheels = new Map<string, Bucket>(); private mats: Record<'body' | 'glass' | 'far', THREE.Material>; private ctx: Ctx;
  private glow: THREE.InstancedMesh; private glowN = 0; private pool: THREE.InstancedMesh; private poolN = 0; private frustum = new THREE.Frustum(); private sphere = new THREE.Sphere(); private lodK = 1;
  constructor(ctx: Ctx) {
    this.ctx = ctx; this.root.name = 'vehicles'; ctx.scene.add(this.root); this.mats = { body: material(ctx, 'body'), glass: material(ctx, 'glass'), far: material(ctx, 'far') };
    const tex = (f: (x: number, y: number) => number) => { const n = 64, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = Math.max(0, Math.min(1, f((x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1))) * 255, k = (y * n + x) * 4; d[k] = d[k + 1] = d[k + 2] = v; d[k + 3] = 255; } const t = new THREE.DataTexture(d, n, n); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    const add = (geo: THREE.BufferGeometry, map: THREE.Texture, n: number, extra: Partial<THREE.MeshBasicMaterialParameters>) => { const m = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, ...extra }), n); m.setColorAt(0, white); m.frustumCulled = false; m.renderOrder = 6; m.count = 0; this.root.add(m); return m; };
    this.glow = add(new THREE.PlaneGeometry(1, 1), tex((x, y) => { const r = Math.hypot(x, y); return Math.pow(Math.max(0, 1 - r), 3.4) * .8 + .4 * Math.max(0, 1 - r * 6); }), 700, {});
    // light thrown on the road: a soft fan, y = distance ahead
    this.pool = add(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), tex((x, y) => { const t = (y + 1) / 2, w = .25 + t * .62; return Math.exp(-(x * x) / (w * w) * 2.2) * Math.min(1, t * 7) * Math.pow(1 - t, 1.4) * 1.5 * Math.max(0, 1 - Math.abs(x)); }), 160, { polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  }
  has(id: string) { return this.looks.has(id); }
  /** Register or replace a model (GLB versions arrive after the procedural ones). */
  setModel(def: ModelDef) {
    const old = this.looks.get(def.id), lv = def.livery, special = def.map || lv; old?.body.forEach(b => b.dispose()); old?.glass.forEach(b => b?.dispose()); old?.extra?.dispose(); const bodyMat = special ? this.special('body', def.map, lv) : this.mats.body, farMat = special ? this.special('far', def.map, lv) : this.mats.far;
    this.looks.set(def.id, { def, body: def.lods.map((l, i) => new Bucket(l.solid!, i ? farMat : bodyMat, this.root, i < 2)), glass: def.lods.map(l => l.glass ? new Bucket(l.glass, this.mats.glass, this.root, false, 3) : null), extra: def.extra?.solid ? new Bucket(def.extra.solid, this.mats.far, this.root, true) : null });
  }
  private cache = new Map<string, THREE.Material>();
  private special(kind: 'body' | 'far', map?: THREE.Texture, lv?: Livery) { const k = `${kind}|${map?.uuid}|${lv}`; let m = this.cache.get(k); if (!m) this.cache.set(k, m = material(this.ctx, kind, map, lv)); return m; }
  def(id: string) { return this.looks.get(id)!.def; }
  private wheel(style: WheelStyle, far: boolean) { const k = style + far; let b = this.wheels.get(k); if (!b) this.wheels.set(k, b = new Bucket(wheelGeo(style, far).solid!, far ? this.mats.far : this.mats.body, this.root, !far, 0, 64)); return b; }
  begin() { const c = this.ctx.camera; this.frustum.setFromProjectionMatrix(_m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); this.glowN = this.poolN = 0; this.lodK = ({ low: 1.7, medium: 1.25, high: 1, ultra: .75 })[this.ctx.settings.quality]; }
  /** Draw one vehicle this frame at the level that suits its distance; returns false when culled. */
  draw(id: string, d: Drawable, radius: number): boolean {
    const L = this.looks.get(id)!, cam = this.ctx.camera.position; _p.setFromMatrixPosition(d.matrix); const dist = _p.distanceTo(cam); this.sphere.center.copy(_p); this.sphere.radius = radius + (dist < 60 ? 12 : 0); if (dist > Math.max(900, radius * 160) || !this.frustum.intersectsSphere(this.sphere)) return false;
    const big = Math.max(1, radius / 3.2), q = dist * this.lodK / big, n = L.body.length, lod = Math.min(n - 1, q < 42 ? 0 : q < 200 ? 1 : 2), z = d.blink; L.body[lod].add(d.matrix, d.color, d.head, d.brake, z, d.damage); L.glass[lod]?.add(d.matrix, d.color, 0, 0, 0, d.damage); if (lod < 2) L.extra?.add(d.matrix, d.color, d.head, d.brake, z, d.damage);
    if (d.wheels && (lod < 2 || n < 3) && q < 260 && !(lod && L.def.whole)) for (let i = 0; i < L.def.wheels.length; i++) {
      const w = L.def.wheels[i], s = d.wheels, b = this.wheel(w.style, q > 30); _w.makeTranslation(w.x, w.y + (s.susp[i] ?? 0), w.z); if (w.steer && s.steer) _w.multiply(_r.makeRotationY(-s.steer)); _w.multiply(_r.makeRotationX(-s.spin)); if (w.x < 0) _w.multiply(_r.makeRotationY(Math.PI)); _w.scale(_s.set(w.w, w.r, w.r)); b.add(_m.multiplyMatrices(d.matrix, _w), white, 0, 0, 0, Math.max(0, d.damage - .02));
    }
    // glow sprites and light pools
    const night = this.ctx.env.uniforms.uNight.value; if (d.damage < .98) {
      if (d.head > .3 && (night > .15 || dist < 400)) { for (const v of L.def.head) this.flare(v, d.matrix, dist, 0xfff2d8, (.35 + night * .8) * Math.min(1, .38 + dist * .012), 1.7, 1); if (night > .15 && dist < 170) this.spot(d.matrix, L.def, night, dist); }
      if (d.head > .3 || d.brake > .1) for (const v of L.def.tail) this.flare(v, d.matrix, dist, 0xff1a10, (d.brake > .1 ? .9 : .35) * (.35 + night * .65), .9, -1);
      if (d.blink >= 4 && L.def.blue) { const t = this.ctx.time, fl = t * 1.9 % 1, on = t * 11 % 1 > .5; L.def.blue.forEach((v, i) => { if (on && (i % 2 ? fl > .5 : fl < .45)) this.flare(v, d.matrix, dist, 0x2a5cff, 1.1, 3.2, 0); }); }
    }
    return true;
  }
  private col = new THREE.Color(); private q = new THREE.Quaternion(); private f = new THREE.Vector3(); private right = new THREE.Vector3();
  private flare(v: [number, number, number], m: THREE.Matrix4, dist: number, color: number, k: number, size: number, dir: number) {
    if (this.glowN >= 700) return; const cam = this.ctx.camera; _p.set(...v).applyMatrix4(m); if (dir) { this.f.set(-m.elements[8] * dir, -m.elements[9] * dir, -m.elements[10] * dir); const c = _s.copy(cam.position).sub(_p).normalize().dot(this.f); if (c < .05) return; k *= Math.min(1, c * 1.4); }
    const s = size * (.55 + Math.min(3.5, dist * .012)); _p.addScaledVector(_s.copy(cam.position).sub(_p).normalize(), .15); this.glow.setMatrixAt(this.glowN, _w.compose(_p, cam.quaternion, _s.setScalar(s))); this.glow.setColorAt(this.glowN++, this.col.setHex(color).multiplyScalar(k));
  }
  private spot(m: THREE.Matrix4, def: ModelDef, night: number, dist: number) {
    if (this.poolN >= 160) return; const h = def.head[0] ?? [0, 1, 0], w = this.ctx.world; this.f.set(-m.elements[8], 0, -m.elements[10]).normalize(); this.right.set(-this.f.z, 0, this.f.x); const len = 17; _p.set(0, h[1], h[2]).applyMatrix4(m); const x0 = _p.x, z0 = _p.z, y = m.elements[13], g0 = w.groundAt(x0 + this.f.x * 2, z0 + this.f.z * 2, y + 1).y, g1 = w.groundAt(x0 + this.f.x * len * .7, z0 + this.f.z * len * .7, y + 4).y, sl = Math.max(-.35, Math.min(.35, (g1 - g0) / (len * .7 - 2)));
    const back = this.f.clone().negate(); back.y = -sl; back.normalize(); const up = _s.crossVectors(back, this.right).normalize().clone(); _w.makeBasis(this.right.clone().multiplyScalar(8), up, back.multiplyScalar(len)); _w.setPosition(x0 + this.f.x * len * .5, g0 + sl * len * .4 + .07, z0 + this.f.z * len * .5); this.pool.setMatrixAt(this.poolN, _w); this.pool.setColorAt(this.poolN++, this.col.setHex(0xffe9c4).multiplyScalar(night * .55 * Math.max(0, 1 - dist / 170)));
  }
  end() { for (const l of this.looks.values()) { l.body.forEach(b => b.flush()); l.glass.forEach(b => b?.flush()); l.extra?.flush(); } for (const b of this.wheels.values()) b.flush(); for (const [m, n] of [[this.glow, this.glowN], [this.pool, this.poolN]] as [THREE.InstancedMesh, number][]) { m.count = n; m.visible = n > 0; if (n) { m.instanceMatrix.needsUpdate = true; m.instanceColor!.needsUpdate = true; } } }
  /** Stand-alone model for previews and long consists: body, glass and wheels merged, sharing the instanced materials. userData.state(head, brake, blink) updates its lights. */
  standalone(id: string, color: THREE.Color): THREE.Object3D {
    const L = this.looks.get(id)!, g = new THREE.Group(), lod = L.def.lods, state: THREE.InstancedBufferAttribute[] = []; g.name = id;
    const mesh = (base: THREE.BufferGeometry, mat: THREE.Material, parent: THREE.Object3D, n = 1, shadow = true) => { const geo = new THREE.BufferGeometry(); for (const k in base.attributes) geo.setAttribute(k, base.attributes[k]); geo.setIndex(base.index); geo.boundingSphere = base.boundingSphere; const p = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3), s = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); for (let i = 0; i < n; i++) p.setXYZ(i, color.r, color.g, color.b); geo.setAttribute('aPaint', p); geo.setAttribute('aState', s); state.push(s); const m = new THREE.InstancedMesh(geo, mat, n); for (let i = 0; i < n; i++) m.setMatrixAt(i, _m.identity()); m.castShadow = shadow; m.receiveShadow = shadow; parent.add(m); return m; };
    const levels = (parts: Parts[], pick: (p: Parts) => THREE.BufferGeometry | null, mat: (i: number) => THREE.Material, shadow: boolean) => { const l = new THREE.LOD(); parts.forEach((p, i) => { const q = pick(p), h = new THREE.Group(); if (q) mesh(q, mat(i), h, 1, shadow); l.addLevel(h, i === 0 ? 0 : i === 1 ? 70 : 300); }); g.add(l); };
    levels(lod, p => p.solid, i => L.body[i].mesh.material as THREE.Material, true); if (lod.some(p => p.glass)) levels(lod, p => p.glass, () => this.mats.glass, false);
    if (L.def.extra?.solid) mesh(L.def.extra.solid, this.mats.far, g); const st = L.def.wheels[0]?.style; if (st) { const W = L.def.wheels, m = mesh(wheelGeo(st, W.length > 4).solid!, this.mats.body, g, W.length); W.forEach((w, i) => { _w.makeTranslation(w.x, w.y, w.z); if (w.x < 0) _w.multiply(_r.makeRotationY(Math.PI)); m.setMatrixAt(i, _w.scale(_s.set(w.w, w.r, w.r))); }); m.computeBoundingSphere(); }
    g.userData.state = (head: number, brake = 0, blink = 0) => { for (const s of state) { for (let i = 0; i < s.count; i++) s.setXYZW(i, head, brake, blink, 0); s.needsUpdate = true; } }; return g;
  }
}
