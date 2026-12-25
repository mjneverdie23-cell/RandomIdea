/** Level crossings between streets and the tram line. Pure logic. */
import { isDrivable, type RoadGraph } from '../core/roads.ts';
import type { Prop } from '../core/world.ts';
import type { LaneNet } from './lanes.ts';
import type { Crossing, RoadCrossing } from './cars.ts';
import type { Poly } from './util.ts';
/** For each path the crossings along it; for each road edge the places to stop at. Tracks close together share one crossing. */
export function findCrossings(g: RoadGraph, paths: Poly[]): { byPath: { s: number; c: Crossing }[][]; byEdge: Map<number, RoadCrossing[]> } {
  const C = 16, key = (x: number, z: number) => (Math.floor(x / C) + 2048) * 4096 + Math.floor(z / C) + 2048, grid = new Map<number, number[]>(), byEdge = new Map<number, RoadCrossing[]>();
  for (const e of g.edges) if (isDrivable(e)) for (let i = 0; i + 5 < e.pts.length; i += 3) { const p = e.pts, seen = new Set([key(p[i], p[i + 2]), key(p[i + 3], p[i + 5]), key(p[i], p[i + 5]), key(p[i + 3], p[i + 2])]); for (const k of seen) { let L = grid.get(k); if (!L) grid.set(k, L = []); L.push(e.id, i); } }
  const byPath = paths.map(P => {
    const out: { s: number; c: Crossing }[] = [], p = P.pts;
    for (let i = 0; i + 1 < P.n; i++) {
      const x0 = p[i * 3], y0 = p[i * 3 + 1], z0 = p[i * 3 + 2], ax = p[i * 3 + 3] - x0, az = p[i * 3 + 5] - z0, seen = new Set<string>(), steps = Math.ceil(Math.hypot(ax, az) / 12);
      for (let k = 0; k <= steps; k++) { const L = grid.get(key(x0 + ax * k / steps, z0 + az * k / steps)); if (!L) continue; for (let j = 0; j < L.length; j += 2) {
        const id = `${L[j]}:${L[j + 1]}`; if (seen.has(id)) continue; seen.add(id); const e = g.edges[L[j]], q = L[j + 1], bx = e.pts[q + 3] - e.pts[q], bz = e.pts[q + 5] - e.pts[q + 2], den = ax * bz - az * bx; if (Math.abs(den) < 1e-6) continue;
        const u = ((e.pts[q] - x0) * bz - (e.pts[q + 2] - z0) * bx) / den, v = ((e.pts[q] - x0) * az - (e.pts[q + 2] - z0) * ax) / den; if (u < 0 || u > 1 || v < 0 || v > 1) continue; if (Math.abs(y0 + (p[i * 3 + 4] - y0) * u - e.pts[q + 1] - (e.pts[q + 4] - e.pts[q + 1]) * v) > 2.2) continue;
        const t = e.cum[q / 3] + Math.hypot(bx, bz) * v, x = x0 + ax * u, z = z0 + az * u; let list = byEdge.get(e.id); if (!list) byEdge.set(e.id, list = []); let hit = list.find(h => Math.abs(h.t - t) < 11); if (!hit) { hit = { t, lo: t, hi: t, c: { x, z, closed: false } }; list.push(hit); } const la = Math.hypot(ax, az) * Math.hypot(bx, bz) || 1, sin = Math.abs(den) / la, cos = Math.abs(ax * bx + az * bz) / la, r = Math.max(4.6, Math.min(18, (3.2 + 1.6 * cos) / Math.max(.1, sin))); hit.lo = Math.min(hit.lo, t - r); hit.hi = Math.max(hit.hi, t + r); out.push({ s: P.cum[i] + Math.hypot(ax, az) * u, c: hit.c });
      } }
    }
    return out.sort((a, b) => a.s - b.s);
  });
  return { byPath, byEdge };
}
/** Ways whose lane lies on the tram tracks: tram-only streets such as Kaigaten. */
export function tramOnly(g: RoadGraph, side: (w: number) => number, paths: Poly[], share = .6): Set<number> {
  const C = 8, H = new Map<number, number[]>(), key = (a: number, b: number) => (a + 2048) * 4096 + b + 2048, out = new Set<number>(), total = new Map<string, number>(), q = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 }, p = { x: 0, y: 0, z: 0, dx: 0, dz: 0 };
  for (const P of paths) for (let s = 0; s < P.len; s += 1.5) { P.at(s, q); const k = key(Math.floor(q.x / C), Math.floor(q.z / C)); let L = H.get(k); if (!L) H.set(k, L = []); L.push(q.x, q.y, q.z, q.dx, q.dz); }
  for (const e of g.edges) if (isDrivable(e) && e.len > 7) for (const w of [e.id * 2, e.id * 2 + 1]) {
    let bad = 0, n = 0; const o = w & 1 ? -side(w) : side(w); for (let t = 1; t < e.len; t += 2) { n++; g.at(e, t, o, p); const a = Math.floor(p.x / C), b = Math.floor(p.z / C); let hit = false; for (let i = a - 1; i <= a + 1 && !hit; i++) for (let j = b - 1; j <= b + 1 && !hit; j++) { const L = H.get(key(i, j)); if (L) for (let k = 0; k < L.length && !hit; k += 5) hit = Math.hypot(L[k] - p.x, L[k + 2] - p.z) < 2.2 && Math.abs(L[k + 3] * p.dx + L[k + 4] * p.dz) > .9 && Math.abs(L[k + 1] - p.y) < 3; } if (hit) bad++; }
    if (bad / n > share) { out.add(w); total.set(e.name, (total.get(e.name) ?? 0) + e.len); }
  }
  for (const w of out) if (total.get(g.edges[w >> 1].name)! < 80) out.delete(w);   // a long skew crossing, not a tram street
  return out;
}
/** Where buses halt: way -> metres from the start of the edge for the front of the bus. The whole bus stands clear of the junction and any tracks behind it. */
export function busStops(g: RoadGraph, net: LaneNet, props: Prop[], crossings: Map<number, RoadCrossing[]>, length = 12.2): Map<number, number[]> {
  const out = new Map<number, number[]>();
  for (const p of props) {
    if (p.k !== 'bus_stop') continue; const tried = new Set<number>();
    for (let k = 0; k < 5; k++) {
      const n = g.nearest(p.x, p.z, 16, e => e.cls <= 4 && !tried.has(e.id) && (net.ok[e.id * 2] || net.ok[e.id * 2 + 1]) > 0); if (!n) break; const e = n.edge; tried.add(e.id);
      const right = (p.x - n.x) * -n.dirZ + (p.z - n.z) * n.dirX > 0, w = right ? e.id * 2 : e.id * 2 + 1; if (!net.ok[w] || net.ring[e.id]) continue;     // the kerb must be on the right
      const L = net.lane(w), from = net.deg[net.start(w)] >= 3 ? L.trimA + length + 1.5 : L.trimA + 1, to = e.len - L.trimB - .8; let t = Math.max(from, w & 1 ? e.len - n.t : n.t);
      for (const c of crossings.get(e.id) ?? []) { const lo = w & 1 ? e.len - c.hi : c.lo, hi = w & 1 ? e.len - c.lo : c.hi; if (t > lo - 1 && t < hi + length + 1.5) t = hi + length + 1.5; }
      if (t > to) { if (to < from || (crossings.get(e.id) ?? []).length) continue; t = to; }
      const at = w & 1 ? e.len - t : t; let q = out.get(w); if (!q) out.set(w, q = []); if (!q.some(o => Math.abs(o - at) < 30)) q.push(at); break;
    }
  }
  return out;
}
