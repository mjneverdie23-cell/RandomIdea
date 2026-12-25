/** Everything fixed along the tracks: rails, sleepers, ballast or grass track, masts and wire, platforms with shelters and signs. Built per 256 m square near the camera. */
import * as THREE from 'three';
import { applyEnv } from '../core/shading.ts';
import { SURF } from '../core/world.ts';
import type { Ctx } from '../core/types.ts';
import { Poly, hash } from './util.ts';
import type { TramRoute } from './tram.ts';

const CELL = 256, GAUGE = .7175; type Kind = 'street' | 'green' | 'slab' | 'ballast' | 'mountain';
/** Rail head above the ground for each kind of track; vehicles on rails add this to the path height. */
export const RAIL_TOP: Record<Kind, number> = { street: .035, green: .06, slab: .06, ballast: .2, mountain: .2 };
class Strip {
  pos: number[] = []; nor: number[] = []; uv: number[] = []; col: number[] = []; ix: number[] = [];
  /** quad a b c d with one normal */
  quad(a: number[], b: number[], c: number[], d: number[], n: number[], uv: number[], g = 1) { const k = this.pos.length / 3; this.pos.push(...a, ...b, ...c, ...d); for (let i = 0; i < 4; i++) { this.nor.push(n[0], n[1], n[2]); this.col.push(g, g, g); } this.uv.push(...uv); this.ix.push(k, k + 1, k + 2, k, k + 2, k + 3); }
  box(x: number, y: number, z: number, sx: number, sy: number, sz: number, rot = 0, g = 1) {
    const c = Math.cos(rot), s = Math.sin(rot), v = (i: number, j: number, k: number) => { const a = i * sx / 2, b = k * sz / 2; return [x + a * c - b * s, y + j * sy, z + a * s + b * c]; }, f = (a: number[], b: number[], d: number[], e: number[], nx: number, ny: number, nz: number) => this.quad(a, b, d, e, [nx * c - nz * s, ny, nx * s + nz * c], [0, 0, 1, 0, 1, 1, 0, 1], g);
    f(v(-1, 1, 1), v(1, 1, 1), v(1, 1, -1), v(-1, 1, -1), 0, 1, 0); f(v(-1, 0, 1), v(1, 0, 1), v(1, 1, 1), v(-1, 1, 1), 0, 0, 1); f(v(1, 0, -1), v(-1, 0, -1), v(-1, 1, -1), v(1, 1, -1), 0, 0, -1); f(v(1, 0, 1), v(1, 0, -1), v(1, 1, -1), v(1, 1, 1), 1, 0, 0); f(v(-1, 0, -1), v(-1, 0, 1), v(-1, 1, 1), v(-1, 1, -1), -1, 0, 0);
  }
  get empty() { return !this.ix.length; }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3)); g.setIndex(this.ix); return g; }
}
function canvas(w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, repeat = true) { const e = document.createElement('canvas'); e.width = w; e.height = h; draw(e.getContext('2d')!); const t = new THREE.CanvasTexture(e); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
/** 3.4 m across, 2.6 m along: four sleepers in crushed stone. */
const ballastTex = () => canvas(256, 256, c => {
  c.fillStyle = '#67625c'; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 5200; i++) { const g = 62 + hash(i, 1) * 84, s = 1.5 + hash(i, 2) * 3; c.fillStyle = `rgb(${g + 6},${g},${g - 7})`; c.fillRect(hash(i, 3) * 256, hash(i, 4) * 256, s, s * .8); }
  for (let k = 0; k < 4; k++) { c.fillStyle = 'rgba(20,18,16,.45)'; c.fillRect(30, k * 64 + 18, 196, 29); c.fillStyle = '#8f8a82'; c.fillRect(32, k * 64 + 20, 192, 24); c.fillStyle = 'rgba(0,0,0,.18)'; c.fillRect(64, k * 64 + 20, 18, 24); c.fillRect(174, k * 64 + 20, 18, 24); }
});
const greenTex = () => canvas(256, 256, c => {
  c.fillStyle = '#4c6331'; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 6000; i++) { const g = hash(i, 5); c.fillStyle = `rgba(${50 + g * 60},${78 + g * 62},${30 + g * 34},.75)`; c.fillRect(hash(i, 6) * 256, hash(i, 7) * 256, 1.6, 3.4); }
  for (const x of [0, 246]) { c.fillStyle = '#9b978e'; c.fillRect(x, 0, 10, 256); } for (const x of [74, 182]) { c.fillStyle = '#7d7a73'; c.fillRect(x - 9, 0, 18, 256); }
});
const slabTex = () => canvas(256, 256, c => { c.fillStyle = '#96938c'; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 4200; i++) { const g = 118 + hash(i, 8) * 52; c.fillStyle = `rgba(${g},${g - 2},${g - 8},.5)`; c.fillRect(hash(i, 9) * 256, hash(i, 10) * 256, 2, 2); } c.fillStyle = 'rgba(40,38,34,.5)'; c.fillRect(0, 0, 256, 3); for (const x of [74, 182]) { c.fillStyle = '#5f5d58'; c.fillRect(x - 7, 0, 14, 256); } });

interface Track { path: Poly; kind: (x: number, z: number) => Kind; cells: Map<number, [number, number][]> }
interface Mast { x: number; z: number; y: number; ax: number; az: number; reach: number }
const cellOf = (x: number, z: number) => (Math.floor(x / CELL) + 64) * 256 + Math.floor(z / CELL) + 64;
export class RailView {
  ctx: Ctx; private tracks: Track[] = []; private byCell = new Map<number, { t: Track; a: number; b: number }[]>(); private masts = new Map<number, Mast[]>(); private wires = new Map<number, number[][]>(); private live = new Map<number, THREE.Group>();
  private steel: THREE.Material; private beds: Record<string, THREE.Material>; private metal: THREE.Material; private wire: THREE.Material; private tick = 0; kindAt: (x: number, z: number, cls: number) => Kind;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const W = ctx.world, off = (m: THREE.Material, f: number) => { m.polygonOffset = true; m.polygonOffsetFactor = f; m.polygonOffsetUnits = f * 2; return m; };
    this.steel = off(applyEnv(new THREE.MeshStandardMaterial({ vertexColors: true, metalness: .75, roughness: .36 }), ctx, { snow: .2, key: 'rail' }), -4); const bed = (t: THREE.Texture) => off(applyEnv(new THREE.MeshStandardMaterial({ map: t, vertexColors: true, roughness: .95 }), ctx, { key: 'railbed' }), -2);
    const ballast = bed(ballastTex()); this.beds = { ballast, mountain: ballast, green: bed(greenTex()), slab: bed(slabTex()) }; this.metal = applyEnv(new THREE.MeshStandardMaterial({ vertexColors: true, color: 0x8b9094, metalness: .4, roughness: .55 }), ctx, { snow: .4, key: 'mast' }); this.wire = new THREE.MeshBasicMaterial({ color: 0x16181a, vertexColors: false });
    this.kindAt = (x, z, cls) => { if (cls === 16) return 'ballast'; if (cls === 17) return 'mountain'; if (cls === 18) return 'street'; const s = W.surfaceAt(x, z); if (z < 640 || s === SURF.asphalt || s === SURF.cobble) return 'street'; return W.isWater(x, z) || z < 1700 && z > 1240 ? 'slab' : z < 1240 && z > 700 && x < 560 ? 'street' : 'green'; };
    for (const e of ctx.roads.rail.edges) { if (e.flags & 2) continue; this.add(new Poly(e.pts), (x, z) => this.kindAt(x, z, e.cls)); }
  }
  private add(path: Poly, kind: Track['kind']) { const t: Track = { path, kind, cells: new Map() }; this.tracks.push(t); let a = 0, k = -1; const p = path.pts; for (let i = 0; i + 1 < path.n; i++) { const q = cellOf((p[i * 3] + p[i * 3 + 3]) / 2, (p[i * 3 + 2] + p[i * 3 + 5]) / 2); if (q !== k) { if (k >= 0) this.span(k, t, a, i); a = i; k = q; } } this.span(k, t, a, path.n - 1); }
  private span(k: number, t: Track, a: number, b: number) { let L = this.byCell.get(k); if (!L) this.byCell.set(k, L = []); L.push({ t, a, b }); }
  /** Masts every 34 m on the right-hand side of each running line, kept off the street, with wire between them. */
  masts_(paths: { path: Poly; tun: [number, number][]; from?: number; to?: number; h: number; every: number }[]) {
    const R = this.ctx.roads, W = this.ctx.world, taken: [number, number][] = [];
    for (const q of paths) {
      const at = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 }, end = Math.min(q.path.len, q.to ?? 1e9); let run: number[] = [];
      const flush = () => { if (run.length >= 6) for (let i = 0; i + 5 < run.length; i += 3) { const k = cellOf(run[i], run[i + 2]); let L = this.wires.get(k); if (!L) this.wires.set(k, L = []); L.push(run.slice(i, i + 6)); } run = []; };
      for (let s = q.from ?? 4; s < end; s += q.every) {
        if (q.tun.some(t => s > t[0] - 3 && s < t[1] + 3)) { flush(); continue; } q.path.at(s, at); if (Math.max(Math.abs(at.x), Math.abs(at.z)) > 4090) { flush(); continue; } run.push(at.x, at.y + q.h, at.z); if (taken.some(t => Math.hypot(t[0] - at.x, t[1] - at.z) < 2.2)) continue;
        for (const side of [2.5, 3.1, 4, 5.2, 6.4, -2.4]) { const x = at.x - at.dz * side, z = at.z + at.dx * side; if (W.isWater(x, z) && !(at.z > 1330 && at.z < 1470) || W.buildingAt(x, z) >= 0) continue; const n = R.nearest(x, z, 9); if (n && n.dist < n.edge.width / 2 + .35) continue; if (R.rail.edges.some(e => Math.abs(e.pts[0] - x) < e.len + 5 && Math.abs(e.pts[2] - z) < e.len + 5 && !(e.flags & 2) && new Poly(e.pts).project(x, z).d < 2.1)) continue;
          const k = cellOf(x, z); let L = this.masts.get(k); if (!L) this.masts.set(k, L = []); L.push({ x, z, y: Math.min(W.heightAt(x, z), at.y + .5), ax: at.x - x, az: at.z - z, reach: Math.abs(side) }); taken.push([at.x, at.z]); this.ctx.world.addCollider({ x, z, r: .16, y0: at.y - 1, y1: at.y + 7, tag: 'pole' }); break; }
      }
      flush();
    }
  }
  private build(k: number): THREE.Group {
    const G = new THREE.Group(), steel = new Strip(), beds: Record<string, Strip> = {}, W = this.ctx.world;
    for (const { t, a, b } of this.byCell.get(k) ?? []) {
      const p = t.path.pts, c = t.path.cum, dir = (i: number) => { const u = Math.max(0, i - 1), v = Math.min(t.path.n - 1, i + 1), dx = p[v * 3] - p[u * 3], dz = p[v * 3 + 2] - p[u * 3 + 2], l = Math.hypot(dx, dz) || 1; return [dx / l, dz / l]; };
      for (let i = a; i < b; i++) {
        const x0 = p[i * 3], y0 = p[i * 3 + 1], z0 = p[i * 3 + 2], x1 = p[i * 3 + 3], y1 = p[i * 3 + 4], z1 = p[i * 3 + 5], [ax, az] = dir(i), [bx, bz] = dir(i + 1), kind = t.kind((x0 + x1) / 2, (z0 + z1) / 2), top = RAIL_TOP[kind], raised = kind === 'ballast' || kind === 'mountain', water = W.isWater(x0, z0);
        const P = (e: 0 | 1, o: number, y: number) => e ? [x1 - bz * o, y1 + y, z1 + bx * o] : [x0 - az * o, y0 + y, z0 + ax * o], strip = (S: Strip, o0: number, o1: number, h0: number, h1: number, n: number[], g: number, u0 = 0, u1 = 1) => S.quad(P(0, o0, h0), P(0, o1, h1), P(1, o1, h1), P(1, o0, h0), n, [u0, c[i] / 2.6, u1, c[i] / 2.6, u1, c[i + 1] / 2.6, u0, c[i + 1] / 2.6], g);
        const up = [0, 1, 0];
        for (const s of [-GAUGE, GAUGE]) { if (kind === 'street') strip(steel, s - .085, s + .085, top - .012, top - .012, up, .13); strip(steel, s - .036, s + .036, top, top, up, .95); if (raised) { strip(steel, s + .036, s + .036, top, top - .13, [-az, 0, ax], .3); strip(steel, s - .036, s - .036, top - .13, top, [az, 0, -ax], .3); } }
        if (kind !== 'street' && !(water && kind !== 'slab')) { const S = beds[kind === 'mountain' ? 'ballast' : kind] ??= new Strip(), h = raised ? top - .12 : top - .03, g = .92 + hash(i, a) * .1; strip(S, -1.7, 1.7, h, h, up, g); if (raised) { strip(S, 1.7, 2.3, h, -.12, [-az * .4, .9, ax * .4], g * .92, 0, .12); strip(S, -2.3, -1.7, -.12, h, [az * .4, .9, -ax * .4], g * .92, 0, .12); } }
      }
    }
    const add = (s: Strip, m: THREE.Material, cast = false) => { if (s.empty) return; const q = new THREE.Mesh(s.geometry(), m); q.receiveShadow = true; q.castShadow = cast; q.matrixAutoUpdate = false; G.add(q); };
    add(steel, this.steel); for (const b in beds) add(beds[b], this.beds[b]);
    const poles = new Strip(); for (const m of this.masts.get(k) ?? []) { const r = Math.atan2(m.az, m.ax); poles.box(m.x, m.y - .3, m.z, .2, 6.9, .2, r); poles.box(m.x + m.ax * .5, m.y + 5.95, m.z + m.az * .5, m.reach + .2, .07, .07, r); poles.box(m.x + m.ax * .32, m.y + 5.62, m.z + m.az * .32, m.reach * .72, .05, .05, r, .8); poles.box(m.x + m.ax * .06, m.y + 5.6, m.z + m.az * .06, .16, .16, .16, r, .35); } add(poles, this.metal, true);
    const wire = new Strip(); for (const w of this.wires.get(k) ?? []) { const dx = w[3] - w[0], dz = w[5] - w[2], l = Math.hypot(dx, dz) || 1, nx = -dz / l * .014, nz = dx / l * .014; for (const [h, sag] of [[0, 0], [.75, .5]]) for (let j = 0; j < (sag ? 4 : 1); j++) { const n = sag ? 4 : 1, u = j / n, v = (j + 1) / n, y = (t: number) => w[1] + (w[4] - w[1]) * t + h - sag * 4 * t * (1 - t), a = [w[0] + dx * u, y(u), w[2] + dz * u], b = [w[0] + dx * v, y(v), w[2] + dz * v]; wire.quad([a[0] - nx, a[1], a[2] - nz], [a[0] + nx, a[1], a[2] + nz], [b[0] + nx, b[1], b[2] + nz], [b[0] - nx, b[1], b[2] - nz], [0, 1, 0], [0, 0, 1, 0, 1, 1, 0, 1]); wire.quad([a[0], a[1] - .014, a[2]], [a[0], a[1] + .014, a[2]], [b[0], b[1] + .014, b[2]], [b[0], b[1] - .014, b[2]], [0, 1, 0], [0, 0, 1, 0, 1, 1, 0, 1]); } }
    if (!wire.empty) { const m = new THREE.Mesh(wire.geometry(), this.wire); (this.wire as THREE.MeshBasicMaterial).side = THREE.DoubleSide; m.matrixAutoUpdate = false; m.name = 'wire'; G.add(m); }
    return G;
  }
  update() {
    if (this.tick++ % 10 && this.live.size) return; const c = this.ctx.camera.position, R = Math.min(720, this.ctx.settings.drawDistance * .5), want = new Set<number>(); let made = 0;
    for (let x = Math.floor((c.x - R) / CELL); x <= Math.floor((c.x + R) / CELL); x++) for (let z = Math.floor((c.z - R) / CELL); z <= Math.floor((c.z + R) / CELL); z++) {
      const k = (x + 64) * 256 + z + 64; if (!this.byCell.has(k) && !this.masts.has(k)) continue; const dx = Math.max(0, Math.abs((x + .5) * CELL - c.x) - CELL / 2), dz = Math.max(0, Math.abs((z + .5) * CELL - c.z) - CELL / 2), d = Math.hypot(dx, dz); if (d > R) continue; want.add(k);
      let g = this.live.get(k); if (!g) { if (made >= (this.tick < 3 ? 99 : 2)) continue; made++; g = this.build(k); this.live.set(k, g); this.ctx.scene.add(g); } for (const m of g.children) if (m.name === 'wire') m.visible = d < 170;
    }
    for (const [k, g] of this.live) if (!want.has(k)) { this.live.delete(k); this.ctx.scene.remove(g); for (const m of g.children) (m as THREE.Mesh).geometry.dispose(); }
  }
}
export type { Kind, TramRoute }; export { Strip, canvas };
