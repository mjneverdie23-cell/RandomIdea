/** Road and rail graph with nearest-edge lookup and A* routing. */
import { loadJson } from './data.ts';
import { HALF, type World } from './world.ts';
export const CLASSES = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'pedestrian', 'footway', 'cycleway', 'path', 'steps', 'track', 'light_rail', 'standard_gauge', 'funicular', 'tram'] as const;
export const FLAG = { bridge: 1, tunnel: 2, link: 4, sidewalk: 8, crosswalk: 16, driveway: 32, covered: 64 } as const;
export interface Edge {
  id: number; a: number; b: number; cls: number; surface: number /* 0 paved 1 cobble 2 gravel 3 dirt 4 unpaved */; width: number; oneway: -1 | 0 | 1; flags: number; level: number; name: string; speed: number /* km/h */;
  /** [x,y,z, ...] from node a to node b */ pts: Float32Array; len: number; cum: Float32Array;
}
export interface Net { nodes: { x: number; z: number; edges: number[] }[]; edges: Edge[] }
export const isDrivable = (e: Edge) => e.cls <= 8;
export const isWalkable = (e: Edge) => e.cls >= 6 && e.cls <= 14;
const DEFSPEED = [80, 60, 50, 50, 40, 40, 30, 20, 20, 10, 5, 20, 5, 5, 10];
export function decodeNet(d: any): Net {
  const nodes = d.nodes.map(([x, z]: number[]) => ({ x, z, edges: [] as number[] }));
  const edges: Edge[] = d.edges.map((e: any[], id: number) => { const pts = Float32Array.from(e[10] as number[]), n = pts.length / 3, cum = new Float32Array(n); for (let i = 1; i < n; i++) cum[i] = cum[i - 1] + Math.hypot(pts[i * 3] - pts[i * 3 - 3], pts[i * 3 + 2] - pts[i * 3 - 1]); nodes[e[0]].edges.push(id); if (e[1] !== e[0]) nodes[e[1]].edges.push(id); return { id, a: e[0], b: e[1], cls: e[2], surface: e[3], width: e[4], oneway: e[5], flags: e[6], level: e[7], name: d.names[e[8]], speed: e[9] || DEFSPEED[e[2]] || 30, pts, cum, len: cum[n - 1] }; });
  return { nodes, edges };
}
export interface Nearest { edge: Edge; t: number /* metres from a */; dist: number; x: number; y: number; z: number; dirX: number; dirZ: number }
const C = 32, GN = (2 * HALF) / C, cl = (v: number) => Math.max(0, Math.min(GN - 1, Math.floor((v + HALF) / C)));
export class RoadGraph implements Net {
  nodes: Net['nodes'] = []; edges: Edge[] = []; rail: Net = { nodes: [], edges: [] };
  private grid: (number[] | undefined)[] = new Array(GN * GN);
  async load(world?: World) { const [r, l] = await Promise.all([loadJson('roads'), loadJson('rails')]); this.set(decodeNet(r), decodeNet(l), world); }
  set(net: Net, rail: Net, world?: World) {
    this.nodes = net.nodes; this.edges = net.edges; this.rail = rail;
    for (const e of net.edges) for (let i = 0; i + 5 < e.pts.length; i += 3) { const p = e.pts; for (let cz = cl(Math.min(p[i + 2], p[i + 5])); cz <= cl(Math.max(p[i + 2], p[i + 5])); cz++) for (let cx = cl(Math.min(p[i], p[i + 3])); cx <= cl(Math.max(p[i], p[i + 3])); cx++) (this.grid[cz * GN + cx] ??= []).push(e.id, i); }
    if (world) for (const s of [net, rail]) for (const e of s.edges) if (e.flags & 3) world.addDeck(e.pts, e.width / 2 + (e.cls <= 8 ? 1 : .4), e.flags & 1 ? 1 : 2, s === net ? e.id : -1);
  }
  /** Closest point on the network within r metres that passes the filter. */
  nearest(x: number, z: number, r = 60, ok: (e: Edge) => boolean = isDrivable): Nearest | null {
    let bd = r, be: Edge | null = null, bi = 0, bt = 0;
    for (let cz = cl(z - r); cz <= cl(z + r); cz++) for (let cx = cl(x - r); cx <= cl(x + r); cx++) { const L = this.grid[cz * GN + cx]; if (L) for (let k = 0; k < L.length; k += 2) { const e = this.edges[L[k]]; if (!ok(e)) continue; const i = L[k + 1], p = e.pts, ex = p[i + 3] - p[i], ez = p[i + 5] - p[i + 2], t = Math.max(0, Math.min(1, ((x - p[i]) * ex + (z - p[i + 2]) * ez) / (ex * ex + ez * ez || 1e-9))), d = Math.hypot(x - p[i] - ex * t, z - p[i + 2] - ez * t); if (d < bd) { bd = d; be = e; bi = i; bt = t; } } }
    if (!be) return null; const p = be.pts, s = bi / 3, l = be.cum[s + 1] - be.cum[s] || 1; return { edge: be, t: be.cum[s] + l * bt, dist: bd, x: p[bi] + (p[bi + 3] - p[bi]) * bt, y: p[bi + 1] + (p[bi + 4] - p[bi + 1]) * bt, z: p[bi + 2] + (p[bi + 5] - p[bi + 2]) * bt, dirX: (p[bi + 3] - p[bi]) / l, dirZ: (p[bi + 5] - p[bi + 2]) / l };
  }
  /** Point at distance t from a, shifted `side` metres to the right of travel a->b. */
  at(e: Edge, t: number, side = 0, out = { x: 0, y: 0, z: 0, dx: 0, dz: 0 }) {
    t = Math.max(0, Math.min(e.len, t)); let i = 0; const c = e.cum, n = c.length; let lo = 0, hi = n - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (c[m] <= t) lo = m; else hi = m - 1; } i = lo; const p = e.pts, l = c[i + 1] - c[i] || 1, f = (t - c[i]) / l, k = i * 3;
    out.dx = (p[k + 3] - p[k]) / l; out.dz = (p[k + 5] - p[k + 2]) / l; out.x = p[k] + (p[k + 3] - p[k]) * f - out.dz * side; out.y = p[k + 1] + (p[k + 4] - p[k + 1]) * f; out.z = p[k + 2] + (p[k + 5] - p[k + 2]) * f + out.dx * side; return out;
  }
  /** A* over the graph. Returns edge ids with travel direction, or null. drive respects one-ways. */
  route(from: number, to: number, mode: 'drive' | 'walk' = 'drive', maxVisit = 30000): { edge: number; fwd: boolean }[] | null {
    const N = this.nodes, T = N[to], g = new Map<number, number>([[from, 0]]), came = new Map<number, { n: number; edge: number; fwd: boolean }>(), h = (i: number) => Math.hypot(N[i].x - T.x, N[i].z - T.z), heap: [number, number][] = [[h(from), from]], done = new Set<number>();
    const push = (v: [number, number]) => { let i = heap.push(v) - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
    const pop = () => { const r = heap[0], l = heap.pop()!; if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[i][0] <= heap[c][0]) break;[heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } } return r; };
    while (heap.length && done.size < maxVisit) {
      const [, n] = pop(); if (done.has(n)) continue; done.add(n);
      if (n === to) { const r = []; let c = n; while (came.has(c)) { const q = came.get(c)!; r.push({ edge: q.edge, fwd: q.fwd }); c = q.n; } return r.reverse(); }
      for (const id of N[n].edges) { const e = this.edges[id]; if (mode === 'drive' ? !isDrivable(e) : e.cls < 5) continue; const fwd = e.a === n; if (mode === 'drive' && (e.oneway === 1 && !fwd || e.oneway === -1 && fwd)) continue; const m = fwd ? e.b : e.a, c = g.get(n)! + e.len * (mode === 'drive' ? (e.cls >= 8 ? 2.5 : e.cls <= 4 ? 1 : 1.35) : 1); if (c < (g.get(m) ?? Infinity)) { g.set(m, c); came.set(m, { n, edge: id, fwd }); push([c + h(m), m]); } }
    }
    return null;
  }
  nearestNode(x: number, z: number, ok: (e: Edge) => boolean = isDrivable): number { const n = this.nearest(x, z, 400, ok); if (!n) return -1; return n.t < n.edge.len / 2 ? n.edge.a : n.edge.b; }
}
