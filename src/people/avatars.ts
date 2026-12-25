/** Avatar meshes, the shared clip library, and the instanced crowd renderer (skinning from a baked bone texture on the GPU). */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { applyEnv } from '../core/shading.ts';
import { fetchAsset, loadTexture } from '../core/assets.ts';
import { inflate } from '../core/data.ts';

export const NB = 24, HAND_L = 9, HAND_R = 14;
export interface ClipData { n: string; o: number; f: number; fps: number; loop: boolean; v: number }
export interface Lod { geo: THREE.BufferGeometry }
export interface Avatar {
  index: number; id: string; sex: 'm' | 'f'; role: string; tint: string; h: number; lum: [number, number]; parent: number[];
  off: THREE.Vector3[]; rest: THREE.Matrix4[]; inv: THREE.Matrix4[]; pelvis: number; lods: Lod[]; map: Promise<THREE.Texture>;
  /** Crowd data, made on first use. */
  baked?: Baked;
}
interface Baked { tex: THREE.DataTexture; hands: Float32Array /* per row: left xyz, right xyz */; uniforms: { uBones: { value: THREE.Texture }; uRows: { value: number }; uLum: { value: THREE.Vector2 } }; meshes: THREE.InstancedMesh[]; n: number[] }
/** Clips kept in the crowd texture; long idles are sampled at half rate. */
const CROWD = ['walk', 'walkF', 'run', 'runF', 'sprint', 'drunk', 'idle', 'idleF', 'idle2', 'wait', 'sit', 'sitF', 'talk', 'talkF', 'listen', 'phone', 'text', 'photo', 'angry', 'getup', 'umbrella', 'umbrellaStand', 'aim', 'shoot', 'drive', 'ride', 'scooter', 'hands', 'cower', 'fall', 'hit', 'knock', 'lie', 'punch', 'punch2'];

export class Library {
  clips = new Map<string, ClipData>(); q!: Float32Array; t!: Float32Array; pelvis = 1; avatars: Avatar[] = []; rows = new Map<string, { o: number; f: number; fps: number; loop: boolean; v: number; len: number }>(); height = 0;
  static async load(): Promise<Library> {
    const L = new Library(), [a, m] = await Promise.all([fetchAsset('models/people/anims.bin').then(inflate), fetchAsset('models/people/avatars.bin').then(inflate)]);
    const text = (b: ArrayBuffer) => { const n = new DataView(b).getUint32(0, true); return { h: JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), at: 4 + n }; };
    const A = text(a), s = new Int16Array(a, A.at), n = s.length / 100; L.pelvis = A.h.pelvis; L.q = new Float32Array(n * 96); L.t = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { for (let k = 0; k < 96; k++) L.q[i * 96 + k] = s[i * 100 + k] / 32767; for (let k = 0; k < 3; k++) L.t[i * 3 + k] = s[i * 100 + 96 + k] / 4000; }
    for (const c of A.h.clips) L.clips.set(c.n, c);
    for (const n of CROWD) { const c = L.clips.get(n)!, st = c.f > 60 && !c.v ? 2 : 1, f = Math.floor(c.f / st); L.rows.set(n, { o: L.height, f, fps: c.fps / st, loop: c.loop, v: c.v, len: c.loop ? f : f - 1 }); L.height += f + 1; }
    const M = text(m); for (const d of M.h.avatars) L.avatars.push(L.avatar(d, m, M.at)); return L;
  }
  private avatar(d: any, buf: ArrayBuffer, at: number): Avatar {
    const rest = d.rest.map((r: number[]) => new THREE.Matrix4().set(r[0], r[3], r[6], r[9], r[1], r[4], r[7], r[10], r[2], r[5], r[8], r[11], 0, 0, 0, 1)) as THREE.Matrix4[], inv = rest.map(m => m.clone().invert());
    const off = rest.map((m, i) => { const p = new THREE.Vector3().setFromMatrixPosition(m); return d.parent[i] < 0 ? p : p.applyMatrix4(inv[d.parent[i]]); });
    const lods = d.lods.map((l: any) => {
      let o = at + l.o; const n = l.n, P = new Int16Array(buf.slice(o, o += n * 6)), N = new Int8Array(buf.slice(o, o += n * 4)), U = new Uint16Array(buf.slice(o, o += n * 4)), J = new Uint8Array(buf.slice(o, o += n * 4)), W = new Uint8Array(buf.slice(o, o += n * 4)), I = new Uint16Array(buf.slice(o, o + l.i * 2)), g = new THREE.BufferGeometry(), nm = new THREE.BufferAttribute(N, 4, true);
      g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(P, v => v / 8192), 3)); g.setAttribute('normal', nm); g.setAttribute('aMask', nm); g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 1.6); return { geo: g };
    });
    let map: Promise<THREE.Texture> | null = null; return { index: this.avatars.length, id: d.id, sex: d.sex, role: d.role, tint: d.tint, h: d.h, lum: d.lum, parent: d.parent, off, rest, inv, pelvis: off[0].y, lods, get map() { return map ??= loadTexture(`models/people/${d.id}.webp`, { repeat: false, aniso: 4 }); } };
  }
  /** Local rotations + pelvis position of a clip at time t (seconds) into q (NB*4) and p. */
  sample(name: string, t: number, a: Avatar, q: Float32Array, p: Float32Array) {
    const c = this.clips.get(name)!, x = t * c.fps; let i: number, j: number, f: number; if (c.loop) { const m = ((x % c.f) + c.f) % c.f; i = Math.floor(m); f = m - i; j = (i + 1) % c.f; } else { const m = Math.max(0, Math.min(c.f - 1, x)); i = Math.floor(m); f = m - i; j = Math.min(c.f - 1, i + 1); }
    const Q = this.q, A = (c.o + i) * 96, B = (c.o + j) * 96, k = a.pelvis / this.pelvis;
    for (let b = 0; b < 96; b += 4) { const s = Q[A + b] * Q[B + b] + Q[A + b + 1] * Q[B + b + 1] + Q[A + b + 2] * Q[B + b + 2] + Q[A + b + 3] * Q[B + b + 3] < 0 ? -f : f, g = 1 - f; const X = Q[A + b] * g + Q[B + b] * s, Y = Q[A + b + 1] * g + Q[B + b + 1] * s, Z = Q[A + b + 2] * g + Q[B + b + 2] * s, W = Q[A + b + 3] * g + Q[B + b + 3] * s, l = 1 / Math.sqrt(X * X + Y * Y + Z * Z + W * W); q[b] = X * l; q[b + 1] = Y * l; q[b + 2] = Z * l; q[b + 3] = W * l; }
    const T = this.t; for (let d = 0; d < 3; d++) p[d] = (T[(c.o + i) * 3 + d] * (1 - f) + T[(c.o + j) * 3 + d] * f) * k;
  }
  bake(a: Avatar): Baked {
    const H = this.height, data = new Uint16Array(NB * 3 * H * 4), hands = new Float32Array(H * 6), q = new Float32Array(NB * 4), p = new Float32Array(3), W = Array.from({ length: NB }, () => new THREE.Matrix4()), Q = new THREE.Quaternion(), V = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), M = new THREE.Matrix4(), hf = THREE.DataUtils.toHalfFloat;
    for (const [name, r] of this.rows) for (let f = 0; f <= r.f; f++) {
      this.sample(name, (f === r.f ? (r.loop ? 0 : r.f - 1) : f) / r.fps, a, q, p); const row = r.o + f;
      for (let b = 0; b < NB; b++) { M.compose(b ? a.off[b] : V.set(p[0], p[1], p[2]), Q.set(q[b * 4], q[b * 4 + 1], q[b * 4 + 2], q[b * 4 + 3]), one); if (b) W[b].multiplyMatrices(W[a.parent[b]], M); else W[b].copy(M); M.multiplyMatrices(W[b], a.inv[b]); const e = M.elements, o = (row * NB * 3 + b * 3) * 4; for (let k = 0; k < 3; k++) { data[o + k * 4] = hf(e[k]); data[o + k * 4 + 1] = hf(e[k + 4]); data[o + k * 4 + 2] = hf(e[k + 8]); data[o + k * 4 + 3] = hf(e[k + 12]); } }
      for (const [k, h] of [[0, HAND_L], [3, HAND_R]]) { V.set(.085, 0, 0).applyMatrix4(W[h]); hands[row * 6 + k] = V.x; hands[row * 6 + k + 1] = V.y; hands[row * 6 + k + 2] = V.z; }
    }
    const tex = new THREE.DataTexture(data, NB * 3, H, THREE.RGBAFormat, THREE.HalfFloatType); tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true; tex.onUpdate = () => { (tex.image as any).data = null; };
    return { tex, hands, uniforms: { uBones: { value: tex }, uRows: { value: H }, uLum: { value: new THREE.Vector2(a.lum[0], a.lum[1]) } }, meshes: [], n: [0, 0] };
  }
}
const HEAD = `
uniform sampler2D uBones; uniform float uRows; uniform vec2 uLum;
attribute vec4 skinIndex, skinWeight; attribute vec4 aAnim, aTop, aLeg; mat4 gSkin;
mat4 poseRow(float row){ mat4 m=mat4(0.); vec4 ix=skinIndex*3.+.5; float y=row/uRows; vec3 du=vec3(0.,1.,2.);
  for(int i=0;i<4;i++){ float w=skinWeight[i]; if(w<=0.) continue; float x=ix[i]; vec4 a=textureLod(uBones,vec2(x/${NB * 3}.,y),0.),b=textureLod(uBones,vec2((x+1.)/${NB * 3}.,y),0.),c=textureLod(uBones,vec2((x+2.)/${NB * 3}.,y),0.); m[0]+=vec4(a.x,b.x,c.x,0.)*w; m[1]+=vec4(a.y,b.y,c.y,0.)*w; m[2]+=vec4(a.z,b.z,c.z,0.)*w; m[3]+=vec4(a.w,b.w,c.w,0.)*w; }
  m[3][3]=1.; return m; }
void crowdSkin(){ gSkin=poseRow(aAnim.x); if(aAnim.z>.001){ mat4 o=poseRow(aAnim.y); gSkin=gSkin*(1.-aAnim.z)+o*aAnim.z; } }
`;
const TINT_V = `attribute vec4 aMask; varying vec4 vTint; varying float vTL, vFade;\n`, TINT_VM = `{ float k=aMask.w; vec4 t=k>0.?aTop:aLeg; vTint=vec4(t.rgb,t.a*abs(k)); vTL=k>0.?uLum.x:uLum.y; vFade=aAnim.w; }`;
export const TINT_F = `#include <map_fragment>\n if(vTint.a>.01){ float l_=dot(diffuseColor.rgb,vec3(.21,.72,.07))/max(vTL,.004); diffuseColor.rgb=mix(diffuseColor.rgb,vTint.rgb*clamp(.25+.75*l_,0.,2.),vTint.a); }`;
const FADE_F = `if(vFade<.99){ vec2 c_=mod(gl_FragCoord.xy,4.); float d_=fract(dot(c_,vec2(.5,.25))+dot(floor(c_*.5),vec2(.125,.0625)))+.03; if(vFade<d_) discard; }`;

export interface Inst { avatar: Avatar; x: number; y: number; z: number; yaw: number; pitch: number; roll: number; rowA: number; rowB: number; blend: number; fade: number; scale?: number; top: THREE.Color | null; leg: THREE.Color | null }
export class CrowdRenderer {
  group = new THREE.Group(); private used = new Set<Avatar>(); private e = new THREE.Euler(0, 0, 0, 'YXZ'); private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private p = new THREE.Vector3(); private s = new THREE.Vector3(1, 1, 1); private bakeAt = -1; private lib: Library; private ctx: Ctx; private max: number;
  constructor(lib: Library, ctx: Ctx, max = 40) { this.lib = lib; this.ctx = ctx; this.max = max; this.group.name = 'crowd'; ctx.scene.add(this.group); }
  /** Makes the GPU data for an avatar; at most one per frame unless forced. Returns false when it has to wait. */
  ready(a: Avatar, force = false): boolean {
    if (a.baked) return true; if (!force && this.bakeAt === this.ctx.frame) return false; this.bakeAt = this.ctx.frame; const b = a.baked = this.lib.bake(a); this.used.add(a);
    const mat = new THREE.MeshStandardMaterial({ roughness: .82, metalness: 0, alphaTest: .45, side: THREE.DoubleSide }); a.map.then(t => { mat.map = t; mat.needsUpdate = true; for (const m of b.meshes) m.userData.ok = true; }).catch(() => {});
    applyEnv(mat, this.ctx, { wet: .7, snow: .25, key: 'crowd', patch: s => { Object.assign(s.uniforms, b.uniforms); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + HEAD + TINT_V).replace('#include <beginnormal_vertex>', `crowdSkin(); ${TINT_VM}\n#include <beginnormal_vertex>\nobjectNormal=mat3(gSkin)*objectNormal;`).replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed=(gSkin*vec4(transformed,1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vTint; varying float vTL, vFade;').replace('#include <map_fragment>', TINT_F + FADE_F); } });
    const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.BasicDepthPacking }); depth.onBeforeCompile = s => { Object.assign(s.uniforms, b.uniforms); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + HEAD).replace('#include <begin_vertex>', '#include <begin_vertex>\ncrowdSkin(); transformed=(gSkin*vec4(transformed,1.)).xyz;'); }; depth.customProgramCacheKey = () => 'crowd-depth';
    a.lods.forEach((l, i) => { const g = l.geo.clone(), me = new THREE.InstancedMesh(g, mat, this.max); for (const k of ['aAnim', 'aTop', 'aLeg']) { const at = new THREE.InstancedBufferAttribute(new Float32Array(this.max * 4), 4); at.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, at); } me.instanceMatrix.setUsage(THREE.DynamicDrawUsage); me.frustumCulled = false; me.castShadow = true; me.receiveShadow = true; me.customDepthMaterial = depth; me.count = 0; me.visible = false; me.name = `crowd ${a.id} ${i}`; me.raycast = () => {}; this.group.add(me); b.meshes.push(me); });
    return true;
  }
  begin() { for (const a of this.used) a.baked!.n[0] = a.baked!.n[1] = 0; }
  add(i: Inst, lod: number) {
    const b = i.avatar.baked; if (!b) return; const me = b.meshes[lod], n = b.n[lod]; if (n >= this.max || !me.userData.ok) return; b.n[lod] = n + 1;
    this.q.setFromEuler(this.e.set(i.pitch, -i.yaw, -i.roll)); this.m.compose(this.p.set(i.x, i.y, i.z), this.q, this.s.setScalar(i.scale ?? 1)); this.m.toArray(me.instanceMatrix.array, n * 16);
    const g = me.geometry.attributes, A = g.aAnim.array as Float32Array, T = g.aTop.array as Float32Array, L = g.aLeg.array as Float32Array, o = n * 4; A[o] = i.rowA; A[o + 1] = i.rowB; A[o + 2] = i.blend; A[o + 3] = i.fade;
    if (i.top) { T[o] = i.top.r; T[o + 1] = i.top.g; T[o + 2] = i.top.b; T[o + 3] = 1; } else T[o + 3] = 0; if (i.leg) { L[o] = i.leg.r; L[o + 1] = i.leg.g; L[o + 2] = i.leg.b; L[o + 3] = 1; } else L[o + 3] = 0;
  }
  end() { for (const a of this.used) a.baked!.meshes.forEach((me, l) => { const n = a.baked!.n[l]; me.count = n; me.visible = n > 0; if (!n) return; const g = me.geometry.attributes; for (const [at, k] of [[me.instanceMatrix, 16], [g.aAnim, 4], [g.aTop, 4], [g.aLeg, 4]] as [THREE.InstancedBufferAttribute, number][]) { at.clearUpdateRanges(); at.addUpdateRange(0, n * k); at.needsUpdate = true; } }); }
  /** Texture row for a clip at time t. */
  row(clip: string, t: number): number { const r = this.lib.rows.get(clip)!, x = t * r.fps; return r.o + .5 + (r.loop ? ((x % r.f) + r.f) % r.f : Math.max(0, Math.min(r.f - 1, x))); }
  hand(a: Avatar, row: number, right: boolean, out: THREE.Vector3) { const h = a.baked!.hands, i = Math.floor(row) * 6 + (right ? 3 : 0); return out.set(h[i], h[i + 1], h[i + 2]); }
}
