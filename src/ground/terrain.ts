/** Chunked level-of-detail terrain whose squares each carry their own baked street texture, streamed around the camera. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { HALF, N, STEP, type World } from '../core/world.ts';
import { PAD, type Baker } from './bake.ts';
import { terrainMaterial, type SharedUniforms } from './material.ts';

interface Cfg { split: number; near: number; mid: number; hiDist: number; caps: [number, number, number]; perFrame: number }
export const CFG: Record<string, Cfg> = {   // caps = textures kept: 1024+material, 512+material, `mid` colour only
  low: { split: 1.15, near: 512, mid: 256, hiDist: 0, caps: [0, 14, 56], perFrame: 1 }, medium: { split: 1.45, near: 512, mid: 256, hiDist: 0, caps: [0, 22, 72], perFrame: 1 },
  high: { split: 1.75, near: 1024, mid: 384, hiDist: 42, caps: [5, 24, 84], perFrame: 1 }, ultra: { split: 2.3, near: 1024, mid: 512, hiDist: 80, caps: [16, 44, 100], perFrame: 2 },
};
const LEAF = 64, ROOT = 2048, MAXBAKE = 512;
interface Baked { rt: THREE.WebGLRenderTarget; cls: number; key: string; x: number; z: number; size: number; used: number }
interface Node { key: string; x: number; z: number; size: number; y0: number; y1: number; mesh: THREE.Mesh | null; mat: ReturnType<typeof terrainMaterial> | null; used: number; box: THREE.Box3 }

const cells = (size: number) => size === LEAF ? 16 : 32;
export function patchGeometry(w: World, x0: number, z0: number, size: number): THREE.BufferGeometry {
  const n = cells(size), st = size / n / STEP, v = n + 1, H = w.heights, i0 = (x0 + HALF) / STEP, j0 = (z0 + HALF) / STEP, cnt = v * v + 4 * v, pos = new Float32Array(cnt * 3), nor = new Float32Array(cnt * 3), h = (i: number, j: number) => H[Math.max(0, Math.min(N - 1, j)) * N + Math.max(0, Math.min(N - 1, i))];
  for (let j = 0, k = 0; j < v; j++) for (let i = 0; i < v; i++, k += 3) {
    const a = i0 + i * st, b = j0 + j * st, dx = (h(a + st, b) - h(a - st, b)) / (2 * STEP * st), dz = (h(a, b + st) - h(a, b - st)) / (2 * STEP * st), l = 1 / Math.hypot(dx, 1, dz);
    pos[k] = i * st * STEP; pos[k + 1] = h(a, b); pos[k + 2] = j * st * STEP; nor[k] = -dx * l; nor[k + 1] = l; nor[k + 2] = -dz * l;
  }
  const drop = 1 + st * STEP * .6, edge = (e: number, i: number) => e === 0 ? i : e === 1 ? i * v + n : e === 2 ? n * v + n - i : (n - i) * v;
  let k = v * v; for (let e = 0; e < 4; e++) for (let i = 0; i < v; i++, k++) { const s = edge(e, i); for (let c = 0; c < 3; c++) { pos[k * 3 + c] = pos[s * 3 + c] - (c === 1 ? drop : 0); nor[k * 3 + c] = nor[s * 3 + c]; } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setIndex(index(n)); g.computeBoundingSphere(); return g;
}
const idx = new Map<number, THREE.BufferAttribute>();
function index(n: number): THREE.BufferAttribute {
  let r = idx.get(n); if (r) return r; const v = n + 1, a: number[] = [], edge = (e: number, i: number) => e === 0 ? i : e === 1 ? i * v + n : e === 2 ? n * v + n - i : (n - i) * v;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * v + i; a.push(k, k + v, k + v + 1, k, k + v + 1, k + 1); }
  for (let e = 0; e < 4; e++) for (let i = 0; i < n; i++) { const p = edge(e, i), q = edge(e, i + 1), s = v * v + e * v + i; a.push(p, q, s, q, s + 1, s); }
  r = new THREE.BufferAttribute(new Uint16Array(a), 1); idx.set(n, r); return r;
}

export class Terrain {
  group = new THREE.Group(); private nodes = new Map<string, Node>(); private baked = new Map<string, Baked>(); private pool: THREE.WebGLRenderTarget[][] = [[], [], []]; private count = [0, 0, 0]; private cfg: Cfg; private tick = 0; private lastCam = new THREE.Vector3(1e9, 0, 0); private visible: Node[] = []; private aniso: number;
  pending = 0;
  private ctx: Ctx; private baker: Baker; private shared: SharedUniforms;
  constructor(ctx: Ctx, baker: Baker, shared: SharedUniforms) { this.ctx = ctx; this.baker = baker; this.shared = shared; this.cfg = CFG[ctx.settings.quality] ?? CFG.high; this.aniso = Math.min(ctx.settings.quality === 'low' ? 4 : 12, ctx.renderer.capabilities.getMaxAnisotropy()); this.group.name = 'terrain'; }
  get memoryMB() { const mb = (r: number, d: number) => r * r * 4 * (1.333 + d) / 1e6; return this.count[0] * mb(1024, 1) + this.count[1] * mb(this.cfg.near > 512 ? 512 : this.cfg.near, 1) + this.count[2] * mb(this.cfg.mid, 0); }
  private node(x: number, z: number, size: number): Node {
    const key = `${size}:${x}:${z}`; let n = this.nodes.get(key); if (n) return n;
    const H = this.ctx.world.heights, st = Math.max(1, size / STEP / 16); let y0 = 1e9, y1 = -1e9; const i0 = (x + HALF) / STEP, j0 = (z + HALF) / STEP, c = size / STEP; for (let j = 0; j <= c; j += st) for (let i = 0; i <= c; i += st) { const h = H[(j0 + j) * N + i0 + i]; if (h < y0) y0 = h; if (h > y1) y1 = h; }
    n = { key, x, z, size, y0, y1, mesh: null, mat: null, used: 0, box: new THREE.Box3(new THREE.Vector3(x, y0, z), new THREE.Vector3(x + size, y1, z + size)) }; this.nodes.set(key, n); return n;
  }
  update(force = false) {
    const cam = this.ctx.camera.position, jump = cam.distanceTo(this.lastCam); this.tick++;
    if (jump > 3 || force) {
      this.lastCam.copy(cam); for (const n of this.visible) n.mesh!.visible = false; this.visible = [];
      const walk = (x: number, z: number, size: number) => { const n = this.node(x, z, size); if (size > LEAF && n.box.distanceToPoint(cam) < size * this.cfg.split) { const h = size / 2; walk(x, z, h); walk(x + h, z, h); walk(x, z + h, h); walk(x + h, z + h, h); } else this.show(n); };
      for (let z = -HALF; z < HALF; z += ROOT) for (let x = -HALF; x < HALF; x += ROOT) walk(x, z, ROOT);
      if (this.nodes.size > 900) for (const [k, n] of this.nodes) if (this.tick - n.used > 600 && !n.mesh?.visible) { if (n.mesh) { n.mesh.geometry.dispose(); n.mat!.dispose(); this.group.remove(n.mesh); } this.nodes.delete(k); }
    }
    this.stream(jump > 150 ? 200 : this.cfg.perFrame);
  }
  private show(n: Node) {
    if (!n.mesh) { n.mat = terrainMaterial(this.shared, n.size === LEAF); n.mesh = new THREE.Mesh(patchGeometry(this.ctx.world, n.x, n.z, n.size), n.mat); n.mesh.position.set(n.x, 0, n.z); n.mesh.receiveShadow = true; n.mesh.matrixAutoUpdate = false; n.mesh.updateMatrix(); this.group.add(n.mesh); }
    n.mesh.visible = true; n.used = this.tick; this.visible.push(n); this.assign(n);
  }
  /** Use the node's own texture, or the closest ancestor that has one. */
  private assign(n: Node) {
    let x = n.x, z = n.z, s = n.size, b: Baked | undefined; while (s <= MAXBAKE && !(b = this.baked.get(`${s}:${x}:${z}`))) { s *= 2; x = Math.floor((x + HALF) / s) * s - HALF; z = Math.floor((z + HALF) / s) * s - HALF; }
    const u = n.mat!.tile; if (!b) { u.uRect.value.set(0, 0, 0, 0); u.uT1.value = u.uT2.value = null; return; }
    b.used = this.tick; const L = b.size * (1 + 2 * PAD); u.uT1.value = b.rt.textures[0]; u.uT2.value = b.rt.textures[1] ?? null; u.uRect.value.set(b.x - b.size * PAD, b.z - b.size * PAD, 1 / L, b.rt.textures[1] && n.size === LEAF ? 2 : 1);
  }
  private want(n: Node, d: number) { return n.size > MAXBAKE ? -1 : n.size === LEAF ? (d < this.cfg.hiDist ? 0 : 1) : 2; }
  private stream(budget: number) {
    const cam = this.ctx.camera.position, todo: { n: Node; c: number; p: number }[] = [], live = new Set<string>();
    for (const n of this.visible) { const d = n.box.distanceToPoint(cam), c = this.want(n, d); if (c < 0) continue; const b = this.baked.get(n.key); if (b) { b.used = this.tick; live.add(n.key); if (b.cls <= c) continue; } todo.push({ n, c, p: d + (b ? 60 : 0) }); }
    this.pending = todo.length; if (!todo.length) return; todo.sort((a, b) => a.p - b.p);
    for (const { n, c } of todo.slice(0, budget)) {
      const rt = this.take(c, live); if (!rt) continue; this.baker.bake(n.x, n.z, n.size, rt); const old = this.baked.get(n.key); if (old) this.pool[old.cls].push(old.rt);
      this.baked.set(n.key, { rt, cls: c, key: n.key, x: n.x, z: n.z, size: n.size, used: this.tick }); live.add(n.key); this.pending--;
    }
    for (const n of this.visible) this.assign(n);
  }
  private take(c: number, live: Set<string>): THREE.WebGLRenderTarget | null {
    const p = this.pool[c].pop(); if (p) return p;
    if (this.count[c] < this.cfg.caps[c]) { this.count[c]++; return this.baker.makeTarget(c === 0 ? 1024 : c === 1 ? Math.min(512, this.cfg.near) : this.cfg.mid, c < 2, this.aniso); }
    let o: Baked | null = null; for (const b of this.baked.values()) if (b.cls === c && !live.has(b.key) && (!o || b.used < o.used)) o = b;
    if (!o && c === 0) { let far = 0; for (const b of this.baked.values()) if (b.cls === 0) { const d = Math.hypot(b.x + b.size / 2 - this.lastCam.x, b.z + b.size / 2 - this.lastCam.z); if (d > far) { far = d; o = b; } } if (far < this.cfg.hiDist + LEAF * 1.5) o = null; }
    if (!o) return null; this.baked.delete(o.key); return o.rt;
  }
}
