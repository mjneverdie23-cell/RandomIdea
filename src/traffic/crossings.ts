/** Level crossings between streets and the tram line. Pure logic. */
import { isDrivable, type RoadGraph } from '../core/roads.ts';
import type { Crossing } from './cars.ts';
import type { Poly } from './util.ts';
/** For each path the crossings along it; for each road edge the places to stop at. Tracks close together share one crossing. */
export function findCrossings(g: RoadGraph, paths: Poly[]): { byPath: { s: number; c: Crossing }[][]; byEdge: Map<number, { t: number; c: Crossing }[]> } {
  const C = 16, key = (x: number, z: number) => (Math.floor(x / C) + 2048) * 4096 + Math.floor(z / C) + 2048, grid = new Map<number, number[]>(), byEdge = new Map<number, { t: number; c: Crossing }[]>();
  for (const e of g.edges) if (isDrivable(e)) for (let i = 0; i + 5 < e.pts.length; i += 3) { const p = e.pts, seen = new Set([key(p[i], p[i + 2]), key(p[i + 3], p[i + 5]), key(p[i], p[i + 5]), key(p[i + 3], p[i + 2])]); for (const k of seen) { let L = grid.get(k); if (!L) grid.set(k, L = []); L.push(e.id, i); } }
  const byPath = paths.map(P => {
    const out: { s: number; c: Crossing }[] = [], p = P.pts;
    for (let i = 0; i + 1 < P.n; i++) {
      const x0 = p[i * 3], y0 = p[i * 3 + 1], z0 = p[i * 3 + 2], ax = p[i * 3 + 3] - x0, az = p[i * 3 + 5] - z0, seen = new Set<string>(), steps = Math.ceil(Math.hypot(ax, az) / 12);
      for (let k = 0; k <= steps; k++) { const L = grid.get(key(x0 + ax * k / steps, z0 + az * k / steps)); if (!L) continue; for (let j = 0; j < L.length; j += 2) {
        const id = `${L[j]}:${L[j + 1]}`; if (seen.has(id)) continue; seen.add(id); const e = g.edges[L[j]], q = L[j + 1], bx = e.pts[q + 3] - e.pts[q], bz = e.pts[q + 5] - e.pts[q + 2], den = ax * bz - az * bx; if (Math.abs(den) < 1e-6) continue;
        const u = ((e.pts[q] - x0) * bz - (e.pts[q + 2] - z0) * bx) / den, v = ((e.pts[q] - x0) * az - (e.pts[q + 2] - z0) * ax) / den; if (u < 0 || u > 1 || v < 0 || v > 1) continue; if (Math.abs(y0 + (p[i * 3 + 4] - y0) * u - e.pts[q + 1] - (e.pts[q + 4] - e.pts[q + 1]) * v) > 2.2) continue;
        const t = e.cum[q / 3] + Math.hypot(bx, bz) * v, x = x0 + ax * u, z = z0 + az * u; let list = byEdge.get(e.id); if (!list) byEdge.set(e.id, list = []); let hit = list.find(h => Math.abs(h.t - t) < 11); if (!hit) { hit = { t, c: { x, z, closed: false } }; list.push(hit); } out.push({ s: P.cum[i] + Math.hypot(ax, az) * u, c: hit.c });
      } }
    }
    return out.sort((a, b) => a.s - b.s);
  });
  return { byPath, byEdge };
}
