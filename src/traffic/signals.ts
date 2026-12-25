/** Traffic lights: real signal positions grouped into junctions, each with a fixed-time plan. Pure logic. */
import type { Prop } from '../core/world.ts';
import type { Crossing, Light, Lights } from './cars.ts';
import type { LaneNet } from './lanes.ts';
import { hash, wrap } from './util.ts';
export interface Approach { way: number; phase: 0 | 1; /** stop line, right kerb and direction of travel */ x: number; y: number; z: number; dx: number; dz: number; px: number; pz: number }
export interface Junction { nodes: number[]; approaches: Approach[]; plan: [a: number, b: number]; offset: number; cycle: number; tram: Crossing[]; hold: number }
const AMBER = 3, CLEAR = 2;
export class SignalPlan implements Lights {
  junctions: Junction[] = []; clock = 0; private of = new Map<number, { j: Junction; phase: 0 | 1 }>(); private net: LaneNet;
  constructor(net: LaneNet, props: Prop[], crossings: Crossing[] = []) {
    this.net = net; const N = net.g.nodes, used = (n: number) => net.deg[n] > 0, C = 40, key = (x: number, z: number) => Math.floor(x / C) * 4096 + Math.floor(z / C), grid = new Map<number, number[]>(); N.forEach((n, i) => { if (!used(i)) return; const k = key(n.x, n.z); let L = grid.get(k); if (!L) grid.set(k, L = []); L.push(i); });
    const near = (x: number, z: number, r: number) => { const out: number[] = []; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const i of grid.get(key(x + a * C, z + b * C)) ?? []) if (Math.hypot(N[i].x - x, N[i].z - z) < r) out.push(i); return out; };
    const root = new Map<number, number>(), find = (i: number): number => { const p = root.get(i)!; if (p === i) return i; const r = find(p); root.set(i, r); return r; }, alone: number[] = [], best = (L: number[], p: Prop) => L.sort((a, b) => Math.hypot(N[a].x - p.x, N[a].z - p.z) - Math.hypot(N[b].x - p.x, N[b].z - p.z))[0];
    // only junctions of real streets get lights, not driveways
    const real = (i: number) => N[i].edges.filter(id => (net.ok[id * 2] || net.ok[id * 2 + 1]) && net.g.edges[id].cls <= 7).length >= 3;
    for (const p of props) { if (p.k !== 'traffic_signals') continue; const J = near(p.x, p.z, 30).filter(real); if (J.length) { const n = best(J, p); if (!root.has(n)) root.set(n, n); } else { const M = near(p.x, p.z, 14); if (M.length) alone.push(best(M, p)); } }
    const heads = [...root.keys()]; for (const a of heads) for (const b of heads) if (a < b && Math.hypot(N[a].x - N[b].x, N[a].z - N[b].z) < 27) root.set(find(a), find(b));
    const groups = new Map<number, number[]>(); for (const h of heads) { const r = find(h); let L = groups.get(r); if (!L) groups.set(r, L = []); L.push(h); }
    for (const g of groups.values()) this.make(g, near, crossings); for (const n of new Set(alone)) if (!this.junctions.some(j => j.nodes.some(m => Math.hypot(N[m].x - N[n].x, N[m].z - N[n].z) < 25))) this.make([n], near, crossings);
  }
  private make(heads: number[], near: (x: number, z: number, r: number) => number[], crossings: Crossing[]) {
    const net = this.net, N = net.g.nodes, single = heads.length === 1 && net.deg[heads[0]] < 3, set = new Set(heads); if (!single) for (const h of heads) for (const i of near(N[h].x, N[h].z, 10)) set.add(i);
    // streets that run between two heads belong to the inside
    if (heads.length > 1) for (let k = 0; k < 3; k++) for (const i of [...set]) for (const id of N[i].edges) { const e = net.g.edges[id], o = e.a === i ? e.b : e.a; if (!set.has(o) && net.deg[o] && e.len < 24 && N[o].edges.some(q => { const f = net.g.edges[q], u = f.a === o ? f.b : f.a; return u !== i && set.has(u) && f.len < 24; })) set.add(o); }
    const ways: number[] = []; for (const i of set) for (const id of N[i].edges) for (const w of [id * 2, id * 2 + 1]) if (net.ok[w] && net.end(w) === i && !set.has(net.start(w)) && net.edge(w).cls <= 8 && !this.of.has(w)) ways.push(w); if (!ways.length) return;
    const main = ways.reduce((a, b) => net.edge(b).cls < net.edge(a).cls || net.edge(b).cls === net.edge(a).cls && net.edge(b).len > net.edge(a).len ? b : a), h0 = net.dir(main, 1), ap: Approach[] = ways.map(w => { const L = net.lane(w).p, n = L.length, d = net.dir(w, 1), dx = Math.sin(d), dz = -Math.cos(d), e = net.edge(w), side = (e.oneway ? e.width / 2 : e.width / 2 - net.side(w)) + .55; return { way: w, phase: single || Math.abs(Math.sin(wrap(d - h0))) < .64 ? 0 : 1, x: L[n - 3], y: L[n - 2], z: L[n - 1], dx, dz, px: L[n - 3] - dz * side, pz: L[n - 1] + dx * side }; });
    const both = ap.some(a => a.phase), k = heads[0], a = single ? 26 + hash(k) * 12 : 15 + hash(k) * 9, b = both ? 10 + hash(k, 1) * 6 : 8, j: Junction = { nodes: [...set], approaches: ap, plan: [a, b], offset: hash(k, 2) * 60, cycle: a + b + 2 * (AMBER + CLEAR), tram: crossings.filter(c => [...set].some(i => Math.hypot(N[i].x - c.x, N[i].z - c.z) < 16)), hold: 0 };
    this.junctions.push(j); for (const q of ap) this.of.set(q.way, { j, phase: q.phase });
  }
  update(dt: number) { this.clock += dt; for (const j of this.junctions) j.hold = j.tram.some(c => c.closed) ? Math.min(AMBER + 1, j.hold + dt) : 0; }
  phase(j: Junction, p: 0 | 1): Exclude<Light, null> {
    const t = (this.clock + j.offset) % j.cycle, s = p ? j.plan[0] + AMBER + CLEAR : 0, u = t - s, g = j.plan[p]; const l = u < 0 || u >= g + AMBER ? 'red' : u < g ? 'green' : 'amber'; if (j.hold && l !== 'red') return j.hold < AMBER ? 'amber' : 'red'; return l;
  }
  light(way: number): Light { const q = this.of.get(way); return q ? this.phase(q.j, q.phase) : null; }
  controlled(way: number) { return this.of.has(way); }
  /** May people cross here? null = no lights near. */
  walk(x: number, z: number): boolean | null {
    let b: { j: Junction; a: Approach } | null = null, bd = 13; for (const j of this.junctions) { if (Math.abs(j.approaches[0].x - x) > 90 || Math.abs(j.approaches[0].z - z) > 90) continue; for (const a of j.approaches) { const d = Math.hypot(a.x - x, a.z - z); if (d < bd) { bd = d; b = { j, a }; } } }
    if (!b) return null; if (this.phase(b.j, b.a.phase) !== 'red') return false; const t = (this.clock + b.j.offset) % b.j.cycle, s = b.a.phase ? b.j.plan[0] + AMBER + CLEAR : b.j.cycle; return s - t > 4;
  }
}
