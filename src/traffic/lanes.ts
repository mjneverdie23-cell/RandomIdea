/** Lane geometry and junction movements on top of the road graph. A "way" is a directed edge: edge id * 2, +1 when driven from b to a. */
import { FLAG, type Edge, type RoadGraph } from '../core/roads.ts';
import { HALF } from '../core/world.ts';
import { clamp, wrap } from './util.ts';

export interface Lane { /** x,y,z triplets, trimmed at both junctions */ p: Float32Array; trimA: number; trimB: number; side: number }
export interface Move { id: number; from: number; to: number; node: number; p: Float32Array; /** right positive */ turn: number }
/** Chance of driving on, and of spawning on, each road class (motorway .. service). */
const CHOOSE = [6, 6, 5, 4, 3, 1.1, .7, .3, .05];
export const SPAWN = [2.4, 2.4, 2.2, 1.8, 1.3, .6, .45, .15, .04];

export class LaneNet {
  g: RoadGraph; ok: Uint8Array; /** number of drivable edges meeting at a node */ deg: Uint8Array; ring: Uint8Array;
  exits = new Set<number>(); private lanes = new Map<number, Lane>(); private moves = new Map<number, Move>(); private clash = new Map<number, boolean>(); private nMoves = 0;
  constructor(g: RoadGraph, closed?: (net: LaneNet) => Set<number>) {
    this.g = g; const E = g.edges, N = g.nodes; this.ok = new Uint8Array(E.length * 2); this.deg = new Uint8Array(N.length); this.ring = new Uint8Array(E.length);
    for (const e of E) { if (e.cls > 8 || e.a === e.b || e.flags & FLAG.driveway) continue; if (e.oneway >= 0) this.ok[e.id * 2] = 1; if (e.oneway <= 0) this.ok[e.id * 2 + 1] = 1; }
    if (closed) for (const w of closed(this)) this.ok[w] = 0;
    // drop ways that lead into a dead end (nobody wants to watch forty three-point turns); roads leaving the map stay
    let work = E.map(e => e.id * 2).concat(E.map(e => e.id * 2 + 1)).filter(w => this.ok[w]);
    while (work.length) { const again: number[] = []; for (const w of work) { if (!this.ok[w]) continue; const n = this.end(w), q = N[n]; if (Math.max(Math.abs(q.x), Math.abs(q.z)) > HALF - 60) { this.exits.add(n); continue; } if (!this.next(w).length) { this.ok[w] = 0; for (const id of N[this.start(w)].edges) for (const v of [id * 2, id * 2 + 1]) if (this.ok[v] && this.end(v) === this.start(w)) again.push(v); } } work = again; }
    for (const e of E) if (this.ok[e.id * 2] || this.ok[e.id * 2 + 1]) { this.deg[e.a]++; this.deg[e.b]++; }
    this.findRings();
  }
  edge(w: number): Edge { return this.g.edges[w >> 1]; }
  start(w: number) { const e = this.edge(w); return w & 1 ? e.b : e.a; }
  end(w: number) { const e = this.edge(w); return w & 1 ? e.a : e.b; }
  /** Ways that can follow w (no U-turn). */
  next(w: number, out: number[] = []): number[] { out.length = 0; const n = this.end(w); for (const id of this.g.nodes[n].edges) { if (id === w >> 1) continue; const e = this.g.edges[id], v = e.a === n ? id * 2 : id * 2 + 1; if (this.ok[v]) out.push(v); } return out; }
  /** Roundabouts: short counter-clockwise loops of one-way edges. Traffic inside has priority. */
  private findRings() {
    for (const e of this.g.edges) {
      if (!e.oneway || e.cls > 7 || e.len > 60 || this.ring[e.id]) continue; const first = e.oneway > 0 ? e.id * 2 : e.id * 2 + 1; if (!this.ok[first]) continue;
      const stack: { w: number; len: number; turn: number; path: number[] }[] = [{ w: first, len: e.len, turn: 0, path: [first] }]; let guard = 0;
      while (stack.length && guard++ < 60) { const q = stack.pop()!; for (const v of this.next(q.w)) { const f = this.edge(v); if (!f.oneway || q.len + f.len > 130 || q.path.length > 16) continue; const t = q.turn + wrap(this.dir(v, 0) - this.dir(q.w, 1)) + this.bend(v); if (v === first) { if (t < -4.6 && t > -8) for (const k of q.path) this.ring[k >> 1] = 1; continue; } if (!q.path.includes(v)) stack.push({ w: v, len: q.len + f.len, turn: t, path: [...q.path, v] }); } }
    }
  }
  /** Heading at the start (0) or end (1) of a way. */
  dir(w: number, at: 0 | 1): number { const p = this.edge(w).pts, n = p.length / 3, rev = w & 1; let i = at ? n - 2 : 0; if (rev) i = n - 2 - i; const k = i * 3, s = rev ? -1 : 1; return Math.atan2((p[k + 3] - p[k]) * s, -(p[k + 5] - p[k + 2]) * s); }
  private bend(w: number) { const p = this.edge(w).pts, n = p.length / 3; let t = 0; for (let i = 1; i + 1 < n; i++) t += wrap(Math.atan2(p[i * 3 + 3] - p[i * 3], -(p[i * 3 + 5] - p[i * 3 + 2])) - Math.atan2(p[i * 3] - p[i * 3 - 3], -(p[i * 3 + 2] - p[i * 3 - 1]))); return w & 1 ? -t : t; }
  /** Metres right of the centre line; k 0..1 picks a lane on wide one-way roads. */
  side(w: number, k = 0): number { const e = this.edge(w); if (e.oneway) return e.width >= 8.5 ? (k < .7 ? e.width / 4 : -e.width / 4) : 0; const s = Math.max(1.15, e.width / 4); return e.cls >= 5 && e.cls <= 7 ? Math.min(s, 1.2) : s; }
  /** Half the junction size at a node: where lanes stop and turning curves begin. */
  private trim(n: number, e: Edge): number {
    if (this.deg[n] < 3) { let o: Edge | null = null; for (const id of this.g.nodes[n].edges) if (id !== e.id && (this.ok[id * 2] || this.ok[id * 2 + 1])) o = this.g.edges[id]; if (!o) return 0; const a = this.dir(e.b === n ? e.id * 2 : e.id * 2 + 1, 1), b = this.dir(o.a === n ? o.id * 2 : o.id * 2 + 1, 0), d = Math.abs(wrap(b - a)); return Math.min(e.len * .3, d < .3 ? .8 : 1 + d * 3); }
    let w = 0; for (const id of this.g.nodes[n].edges) if (id !== e.id && (this.ok[id * 2] || this.ok[id * 2 + 1])) w = Math.max(w, this.g.edges[id].width); return Math.min(e.len * .42, w / 2 + 2.6);
  }
  /** Where two carriageways meet in one node their centre lines touch: keep to the right there. */
  private squeeze(w: number, at: 0 | 1): number {
    const e = this.edge(w); if (!e.oneway || this.ring[e.id]) return 0; const n = at ? this.end(w) : this.start(w), h = this.dir(w, at);
    for (const id of this.g.nodes[n].edges) { if (id === e.id) continue; const o = this.g.edges[id]; for (const v of [id * 2, id * 2 + 1]) { if (!this.ok[v]) continue; const same = at ? this.end(v) === n : this.start(v) === n, d = Math.abs(wrap(this.dir(v, this.start(v) === n ? 0 : 1) - h)); if (d > 2.3 && (!same || !o.oneway) && Math.abs(o.cls - e.cls) <= 2) return 1.7; } } return 0;
  }
  lane(w: number, inner = false): Lane {
    const key = w * 2 + (inner ? 1 : 0); let L = this.lanes.get(key); if (L) return L;
    const e = this.edge(w), rev = w & 1, base = this.side(w, inner ? 1 : 0), qa = this.squeeze(w, 0), qb = this.squeeze(w, 1), ta = this.trim(this.start(w), e), tb = this.trim(this.end(w), e), c = e.cum, P = e.pts, n = c.length, out: number[] = [];
    const put = (t: number) => {  // t from the way's own start
      const side = base + Math.max(qa * clamp(1.2 - t / 26, 0, 1), qb * clamp(1.2 - (e.len - t) / 26, 0, 1));
      const u = clamp(rev ? e.len - t : t, 0, e.len); let i = 0; while (i < n - 2 && c[i + 1] < u) i++; const k = i * 3, l = c[i + 1] - c[i] || 1e-6, f = (u - c[i]) / l;
      let dx = (P[k + 3] - P[k]) / l, dz = (P[k + 5] - P[k + 2]) / l;
      if (f > .999 && i < n - 2) { const m = c[i + 2] - c[i + 1] || 1e-6; dx += (P[k + 6] - P[k + 3]) / m; dz += (P[k + 8] - P[k + 5]) / m; const q = Math.hypot(dx, dz) || 1; dx /= q; dz /= q; } else if (f < .001 && i > 0) { const m = c[i] - c[i - 1] || 1e-6; dx += (P[k] - P[k - 3]) / m; dz += (P[k + 2] - P[k - 1]) / m; const q = Math.hypot(dx, dz) || 1; dx /= q; dz /= q; }
      if (rev) { dx = -dx; dz = -dz; }
      out.push(P[k] + (P[k + 3] - P[k]) * f - dz * side, P[k + 1] + (P[k + 4] - P[k + 1]) * f, P[k + 2] + (P[k + 5] - P[k + 2]) * f + dx * side);
    };
    put(ta); for (let j = 0; j < n; j++) { const t = rev ? e.len - c[n - 1 - j] : c[j]; if (t > ta + .7 && t < e.len - tb - .7) put(t); } put(Math.max(ta + .05, e.len - tb));
    L = { p: Float32Array.from(out), trimA: ta, trimB: tb, side: base }; this.lanes.set(key, L); return L;
  }
  move(from: number, to: number, innerA = false, innerB = false): Move {
    const key = ((from * 2 + +innerA) * 131072 + to) * 2 + +innerB; let m = this.moves.get(key); if (m) return m;
    const A = this.lane(from, innerA).p, B = this.lane(to, innerB).p, n = A.length, x0 = A[n - 3], y0 = A[n - 2], z0 = A[n - 1], x3 = B[0], y3 = B[1], z3 = B[2], d = Math.hypot(x3 - x0, z3 - z0);
    let ax = x0 - A[n - 6], az = z0 - A[n - 4], bx = B[3] - x3, bz = B[5] - z3; const la = Math.hypot(ax, az) || 1, lb = Math.hypot(bx, bz) || 1; ax /= la; az /= la; bx /= lb; bz /= lb;
    const turn = wrap(Math.atan2(bx, -bz) - Math.atan2(ax, -az)), out: number[] = [x0, y0, z0];
    if (d > 1.6) { const h = d * (.36 + .1 * Math.min(1, Math.abs(turn) / 2)), k = Math.max(3, Math.min(14, Math.ceil(d / 1.6))); for (let i = 1; i < k; i++) { const t = i / k, u = 1 - t, c1 = 3 * u * u * t, c2 = 3 * u * t * t, c0 = u * u * u, c3 = t * t * t; out.push(c0 * x0 + c1 * (x0 + ax * h) + c2 * (x3 - bx * h) + c3 * x3, y0 + (y3 - y0) * t, c0 * z0 + c1 * (z0 + az * h) + c2 * (z3 - bz * h) + c3 * z3); } }
    out.push(x3, y3, z3); m = { id: this.nMoves++, from, to, node: this.end(from), p: Float32Array.from(out), turn }; this.moves.set(key, m); return m;
  }
  /** Do two movements through one junction cross or merge? */
  conflict(a: Move, b: Move): boolean {
    if (a.from >> 1 === b.from >> 1) return false; const key = a.id < b.id ? a.id * 1048576 + b.id : b.id * 1048576 + a.id; let c = this.clash.get(key); if (c !== undefined) return c; c = false;
    for (let i = 0; i < a.p.length && !c; i += 3) for (let j = 0; j + 3 < b.p.length; j += 3) { const ex = b.p[j + 3] - b.p[j], ez = b.p[j + 5] - b.p[j + 2], t = clamp(((a.p[i] - b.p[j]) * ex + (a.p[i + 2] - b.p[j + 2]) * ez) / (ex * ex + ez * ez || 1e-9), 0, 1); if (Math.hypot(a.p[i] - b.p[j] - ex * t, a.p[i + 2] - b.p[j + 2] - ez * t) < 2.15) { c = true; break; } }
    this.clash.set(key, c); return c;
  }
  /** Lower is more important. */
  rank(w: number): number { const e = this.edge(w); return this.ring[e.id] ? -1 : e.cls <= 1 ? 1 : e.cls + (e.flags & FLAG.link ? .5 : 0); }
  weight(from: number, to: number, big: boolean): number { const a = this.edge(from), b = this.edge(to), t = Math.abs(wrap(this.dir(to, 0) - this.dir(from, 1))); return CHOOSE[b.cls] * Math.exp(-t * .75) * (a.name && a.name === b.name ? 2.2 : 1) * (t > 2.4 ? .02 : 1) * (big && b.cls > 4 ? b.cls > 5 ? .001 : .01 : 1) * (b.flags & FLAG.link ? .6 : 1); }
}
