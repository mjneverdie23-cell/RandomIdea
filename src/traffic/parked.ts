/** Where cars stand parked: kerbs of quiet streets and the mapped car parks. Always the same for a given place. Pure logic. */
import { FLAG, type RoadGraph } from '../core/roads.ts';
import { SURF, pointInRing, type World } from '../core/world.ts';
import type { LaneNet } from './lanes.ts';
import { hash, headingOf } from './util.ts';
export interface Slot { key: number; x: number; y: number; z: number; heading: number; roll: number; /** 0..1 for model and colour */ pickA: number; pickB: number; lot: boolean }
export const CELL = 96; const cellKey = (cx: number, cz: number) => (cx + 512) * 1024 + cz + 512;
export class ParkedField {
  private w: World; private g: RoadGraph; private net: LaneNet; private edges = new Map<number, number[]>(); private lots = new Map<number, number[]>(); private streets = new Map<number, number[]>(); private lines = new Map<number, Map<number, number[]>>(); private done = new Map<number, Slot[]>(); private avoid = new Map<number, { x: number; z: number; r: number }[]>();
  constructor(w: World, g: RoadGraph, net: LaneNet) {
    this.w = w; this.g = g; this.net = net; const put = (m: Map<number, any[]>, x: number, z: number, v: any) => { const k = cellKey(Math.floor(x / CELL), Math.floor(z / CELL)); let L = m.get(k); if (!L) m.set(k, L = []); L.push(v); };
    for (const e of g.edges) if (e.cls >= 4 && e.cls <= 6 && !(e.flags & (FLAG.bridge | FLAG.tunnel | FLAG.link | FLAG.driveway)) && e.len > 22 && e.width >= 3.5 && !net.ring[e.id]) { const p = g.at(e, e.len / 2); put(this.edges, p.x, p.z, e.id); }
    for (const e of g.edges) if (net.ok[e.id * 2] || net.ok[e.id * 2 + 1]) { const seen = new Set<number>(); for (let t = 0; ; t += 30) { const p = g.at(e, Math.min(t, e.len)); for (const dx of [-14, 14]) for (const dz of [-14, 14]) { const cx = Math.floor((p.x + dx) / CELL), cz = Math.floor((p.z + dz) / CELL), k = cellKey(cx, cz); if (!seen.has(k)) { seen.add(k); put(this.streets, p.x + dx, p.z + dz, e.id); } } if (t >= e.len) break; } }
    w.areas.forEach((a, i) => { if (a.k !== 'parking') return; let x = 0, z = 0; const r = a.r[0], n = r.length / 2; for (let k = 0; k < r.length; k += 2) { x += r[k] / n; z += r[k + 1] / n; } put(this.lots, x, z, i); });
    for (const p of w.props) { const r = p.k === 'crossing' ? 6.5 : p.k === 'bus_stop' ? 15 : p.k === 'traffic_signals' ? 11 : p.k === 'fire_hydrant' || p.k === 'gate' || p.k === 'lift_gate' ? 4 : 0; if (r) for (const dx of [-CELL, 0, CELL]) for (const dz of [-CELL, 0, CELL]) put(this.avoid, p.x + dx, p.z + dz, { x: p.x, z: p.z, r }); }
  }
  /** Slots whose street or car park is centred in this cell. */
  cell(cx: number, cz: number): Slot[] {
    const k = cellKey(cx, cz); let out = this.done.get(k); if (out) return out; out = [];
    for (const id of this.edges.get(k) ?? []) this.kerb(id, out); for (const i of this.lots.get(k) ?? []) this.lot(i, out); this.done.set(k, out); return out;
  }
  private clear(x: number, z: number, y: number, heading: number, half: number): boolean {
    const s = Math.sin(heading), c = -Math.cos(heading), w = this.w; for (const t of [-half, 0, half]) { const px = x + s * t, pz = z + c * t; if (w.shore(px, pz) < 1.5) return false; const h = w.collide(px, pz, 1.05, y + .3, 1.4); if (h.hit) return false; }
    const a = this.avoid.get(cellKey(Math.floor(x / CELL), Math.floor(z / CELL))); if (a) for (const q of a) if ((q.x - x) ** 2 + (q.z - z) ** 2 < q.r * q.r) return false; return true;
  }
  /** Everything cars drive along in a cell: x, z, direction and half width needed, hashed by 8 m squares. */
  private driven(cx: number, cz: number): Map<number, number[]> {
    const k = cellKey(cx, cz); let M = this.lines.get(k); if (M) return M; M = new Map(); this.lines.set(k, M); const net = this.net, nx: number[] = [];
    const add = (p: Float32Array, hw: number) => { for (let i = 0; i + 5 < p.length; i += 3) { const dx = p[i + 3] - p[i], dz = p[i + 5] - p[i + 2], l = Math.hypot(dx, dz) || 1e-6, n = Math.ceil(l / 1.2); for (let j = 0; j < n; j++) { const x = p[i] + dx * j / n, z = p[i + 2] + dz * j / n; if (Math.floor((x + 9) / CELL) < cx || Math.floor((x - 9) / CELL) > cx || Math.floor((z + 9) / CELL) < cz || Math.floor((z - 9) / CELL) > cz) continue; const q = cellKey(Math.floor(x / 8), Math.floor(z / 8)); let L = M!.get(q); if (!L) M!.set(q, L = []); L.push(x, z, dx / l, dz / l, hw); } } };
    for (const id of this.streets.get(k) ?? []) for (const w of [id * 2, id * 2 + 1]) if (net.ok[w]) { const e = this.g.edges[id], hw = e.cls <= 4 ? 1.3 : 1; add(net.lane(w).p, hw); if (e.oneway && e.width >= 8.5) add(net.lane(w, true).p, hw); for (const v of net.next(w, nx).slice()) add(net.move(w, v).p, Math.min(hw, this.g.edges[v >> 1].cls <= 4 ? 1.3 : 1)); }
    return M;
  }
  /** Would a car standing here be in the way of traffic? */
  private blocks(x: number, z: number, heading: number): boolean {
    const M = this.driven(Math.floor(x / CELL), Math.floor(z / CELL)), s = Math.sin(heading), c = Math.cos(heading), gx = Math.floor(x / 8), gz = Math.floor(z / 8);
    for (let a = gx - 1; a <= gx + 1; a++) for (let b = gz - 1; b <= gz + 1; b++) { const L = M.get(cellKey(a, b)); if (L) for (let i = 0; i < L.length; i += 5) { const dx = L[i] - x, dz = L[i + 1] - z, ac = Math.abs(s * L[i + 2] - c * L[i + 3]), hw = L[i + 4]; if (Math.abs(dx * c + dz * s) < 1 + ac * (hw + .3) + (1 - ac) * .3 && Math.abs(dx * s - dz * c) < 2.45 + (1 - ac) * (hw + .3) + ac * .3) return true; } } return false;
  }
  private kerb(id: number, out: Slot[]) {
    const g = this.g, e = g.edges[id], busy = e.cls === 4 ? .55 : e.cls === 5 ? .7 : .85; if (hash(id, 11) > busy) return; const side = e.oneway === -1 || !e.oneway && hash(id, 12) < .5 ? -1 : 1, open = this.net.ok[id * 2] || this.net.ok[id * 2 + 1], need = !open ? 0 : this.net.side(side > 0 ? id * 2 : id * 2 + 1) + (e.cls === 4 ? 2.62 : 2.32), out2 = Math.max(e.oneway ? e.width / 2 + .75 : e.width / 2 + .42, need), off = side * out2, fill = .35 + hash(id, 13) * .45;
    if (out2 > e.width / 2 + 1.15) return;   // too narrow: a parked car would close the street
    const n = Math.floor((e.len - 18) / 6.1);
    for (let i = 0; i < n; i++) {
      if (hash(id, i, 1) > fill) continue; const t = 9 + (i + .5) * 6.1, p = g.at(e, t, off), y = this.w.heightAt(p.x, p.z); if (Math.abs(y - p.y) > .7) continue; const q = g.at(e, Math.min(e.len, t + 4), off), b = g.at(e, Math.max(0, t - 4), off); if (Math.abs(headingOf(q.x - p.x, q.z - p.z) - headingOf(p.x - b.x, p.z - b.z)) % 6.28 > .2) continue;
      const surf = this.w.surfaceAt(p.x, p.z); if (surf === SURF.water || surf === SURF.rock || surf === SURF.forest || surf === SURF.ballast) continue;
      // parked with the traffic on their own side, sometimes the other way round
      const flip = side < 0 && !e.oneway ? hash(id, i, 2) > .15 : e.oneway === -1, h = headingOf(p.dx, p.dz) + (flip ? Math.PI : 0) + (hash(id, i, 3) - .5) * .05; if (!this.clear(p.x, p.z, y, h, 2.2)) continue;
      const o = g.nearest(p.x, p.z, 14, f => f.id !== id && f.cls <= 9 && !(f.flags & 3)); if (o && o.dist < o.edge.width / 2 + 1.7) continue; if (this.onRail(p.x, p.z) || this.blocks(p.x, p.z, h)) continue;
      out.push({ key: id * 64 + i, x: p.x, y, z: p.z, heading: h, roll: 0, pickA: hash(id, i, 4), pickB: hash(id, i, 5), lot: false });
    }
  }
  private lot(i: number, out: Slot[]) {
    const r = this.w.areas[i].r, o = r[0]; let bl = 0, ux = 1, uz = 0, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; const n = o.length;
    for (let k = 0; k < n; k += 2) { const dx = o[(k + 2) % n] - o[k], dz = o[(k + 3) % n] - o[k + 1], l = Math.hypot(dx, dz); if (l > bl) { bl = l; ux = dx / l; uz = dz / l; } } if (bl < 5) return;
    for (let k = 0; k < n; k += 2) { const a = o[k] * ux + o[k + 1] * uz, b = -o[k] * uz + o[k + 1] * ux; x0 = Math.min(x0, a); x1 = Math.max(x1, a); z0 = Math.min(z0, b); z1 = Math.max(z1, b); }
    const depth = z1 - z0, rows: { c: number; dir: number }[] = []; if (depth < 9) rows.push({ c: (z0 + z1) / 2, dir: 0 }); else for (let b = z0 + 2.7; b < z1 - 2; b += 16.4) { rows.push({ c: b, dir: 1 }); if (b + 11 < z1 - 1.5) rows.push({ c: b + 11.2, dir: -1 }); }
    const along = depth < 4.4, pitch = along ? 5.9 : 2.6, fill = .3 + hash(i, 21) * .45, max = 70; let m = 0;
    for (const [ri, q] of rows.entries()) for (let a = x0 + pitch / 2 + .3; a < x1 - pitch / 2 && m < max; a += pitch) {
      const k = Math.round(a * 10); if (hash(i * 7 + ri, k, 22) > fill) continue; const x = a * ux - q.c * uz, z = a * uz + q.c * ux; let h = along ? headingOf(ux, uz) : headingOf(-uz, ux); if (!along && (q.dir < 0 || !q.dir && hash(i, k, 23) < .5)) h += Math.PI; if (hash(i, k, 24) < .25) h += Math.PI;
      const s = Math.sin(h), c = -Math.cos(h); let ok = true; for (const t of [-2, 2]) for (const u of [-.8, .8]) { const px = x + s * t - c * u, pz = z + c * t + s * u; if (!pointInRing(o, px, pz)) ok = false; for (let v = 1; ok && v < r.length; v++) if (pointInRing(r[v], px, pz)) ok = false; } if (!ok) continue;
      const y = this.w.heightAt(x, z), g = this.w.normalAt(x, z); if (g.y < .97 || !this.clear(x, z, y, h, 2) || this.onRail(x, z, 4.3)) continue; const e = this.g.nearest(x, z, 12, f => f.cls <= 9 && !(f.flags & 3)); if (e && e.dist < e.edge.width / 2 + 2.4) { const along2 = Math.abs(e.dirX * s + e.dirZ * c); if (along2 < .6 ? e.dist < e.edge.width / 2 + 2.2 : e.dist < e.edge.width / 2 + 1) continue; } if (this.blocks(x, z, h)) continue;
      out.push({ key: 1e8 + i * 4096 + (k & 4095), x, y, z, heading: h, roll: 0, pickA: hash(i, k, 25), pickB: hash(i, k, 26), lot: true }); m++;
    }
  }
  private railCells: Map<number, [number, number][]> | null = null;
  private onRail(x: number, z: number, r = 3.4): boolean {
    if (!this.railCells) { this.railCells = new Map(); for (const e of this.g.rail.edges) if (!(e.flags & 2)) for (let t = 0; t < e.len; t += 2) { const p = this.g.at(e, t), k = cellKey(Math.floor(p.x / 16), Math.floor(p.z / 16)); let L = this.railCells.get(k); if (!L) this.railCells.set(k, L = []); L.push([p.x, p.z]); } }
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) for (const [a, b] of this.railCells.get(cellKey(Math.floor(x / 16) + dx, Math.floor(z / 16) + dz)) ?? []) if (Math.hypot(a - x, b - z) < r) return true; return false;
  }
}
