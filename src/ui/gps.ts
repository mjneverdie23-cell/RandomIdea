import type { Ctx } from '../core/types.ts';
import { isDrivable, isWalkable, type Edge } from '../core/roads.ts';

/** Walkers use paths, quiet streets and the sidewalks of bigger roads, but not motorways or road tunnels. */
const FOOT = (e: Edge) => isWalkable(e) || e.cls >= 5 && e.cls <= 9;
const cost = (e: Edge) => e.cls <= 1 || e.cls > 14 || e.cls <= 5 && (e.flags & 2) !== 0 ? 0 : e.cls <= 5 ? 1.25 : e.cls === 13 ? 1.15 : 1;
/** Cars pay extra for a wrong way or a pedestrian street instead of being refused, so a walled-in start still gets a route. */
const driveCost = (e: Edge, fwd: boolean) => e.cls > 9 ? 0 : (e.cls === 9 ? 12 : e.cls === 8 ? 2.5 : e.cls <= 4 ? 1 : 1.35) * (e.oneway === 1 && !fwd || e.oneway === -1 && fwd ? 10 : 1);
let G: Float32Array, came: Int32Array, seen: Uint8Array;
/** A*; people may use all streets so their network stays in one piece. */
function search(ctx: Ctx, from: number, to: number, drive: boolean): { edge: number; fwd: boolean }[] | null {
  const N = ctx.roads.nodes, E = ctx.roads.edges, T = N[to], heap: number[] = [], key: number[] = []; G ??= new Float32Array(N.length); came ??= new Int32Array(N.length); seen ??= new Uint8Array(N.length); G.fill(Infinity); seen.fill(0); G[from] = 0; came[from] = -1;
  const push = (n: number, f: number) => { let i = heap.push(n) - 1; key.push(f); while (i) { const p = (i - 1) >> 1; if (key[p] <= f) break; heap[i] = heap[p]; key[i] = key[p]; i = p; } heap[i] = n; key[i] = f; };
  const pop = () => { const r = heap[0], n = heap.pop()!, f = key.pop()!, L = heap.length; if (L) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= L) break; if (c + 1 < L && key[c + 1] < key[c]) c++; if (f <= key[c]) break; heap[i] = heap[c]; key[i] = key[c]; i = c; } heap[i] = n; key[i] = f; } return r; };
  push(from, 0);
  while (heap.length) {
    const n = pop(); if (seen[n]) continue; seen[n] = 1;
    if (n === to) { const r: { edge: number; fwd: boolean }[] = []; let c = n; while (came[c] >= 0) { const e = E[came[c]], fwd = e.b === c && (e.a !== c); r.push({ edge: e.id, fwd }); c = fwd ? e.a : e.b; } return r.reverse(); }
    for (const id of N[n].edges) { const e = E[id], k = drive ? driveCost(e, e.a === n) : cost(e); if (!k) continue; const m = e.a === n ? e.b : e.a, g = G[n] + e.len * k; if (g < G[m]) { G[m] = g; came[m] = id; push(m, g + Math.hypot(N[m].x - T.x, N[m].z - T.z)); } }
  }
  return null;
}
export function routeBetween(ctx: Ctx, ax: number, az: number, bx: number, bz: number, mode: 'drive' | 'walk', ok = mode === 'drive' ? isDrivable : FOOT): Float32Array | null {
  const R = ctx.roads, a = R.nearest(ax, az, 400, ok), b = R.nearest(bx, bz, 400, ok); if (!a || !b) return null;
  const out: number[] = [ax, az, a.x, a.z];
  if (a.edge !== b.edge) {
    const find = (f: number, t: number) => search(ctx, f, t, mode === 'drive'), startB = a.edge.oneway === 1 || a.edge.oneway !== -1 && a.t > a.edge.len / 2, endA = b.edge.oneway === 1 || b.edge.oneway !== -1 && b.t < b.edge.len / 2; let path = find(startB ? a.edge.b : a.edge.a, endA ? b.edge.a : b.edge.b);
    if (!path) path = find(startB ? a.edge.a : a.edge.b, endA ? b.edge.b : b.edge.a); if (!path) return ok === FOOT ? routeBetween(ctx, ax, az, bx, bz, mode, isDrivable) : null;      // a courtyard path without a link: start from the street instead
    const cut = (e: Edge, t: number, toB: boolean) => { const p = e.pts, c = e.cum; if (toB) { for (let i = 0; i < c.length; i++) if (c[i] > t) out.push(p[i * 3], p[i * 3 + 2]); } else for (let i = c.length - 1; i >= 0; i--) if (c[i] < t) out.push(p[i * 3], p[i * 3 + 2]); };
    if (!path.length || path[0].edge !== a.edge.id) cut(a.edge, a.t, startB);
    for (const s of path) { const p = R.edges[s.edge].pts, n = p.length / 3; if (s.edge === b.edge.id || s.edge === a.edge.id && s === path[0]) continue; for (let k = 0; k < n; k++) { const i = s.fwd ? k : n - 1 - k; out.push(p[i * 3], p[i * 3 + 2]); } }
    const e = b.edge, p = e.pts, c = e.cum; if (endA) { for (let i = 0; i < c.length; i++) if (c[i] < b.t) out.push(p[i * 3], p[i * 3 + 2]); } else for (let i = c.length - 1; i >= 0; i--) if (c[i] > b.t) out.push(p[i * 3], p[i * 3 + 2]);
  }
  out.push(b.x, b.z, bx, bz); return Float32Array.from(out);
}
/** Keeps a route to the current target, trims it as the player advances and recomputes when they leave it. */
export class Gps {
  target: { x: number; z: number } | null = null; line: Float32Array | null = null; at = 0; left = 0; reached: (() => void) | null = null; private wait = 0; private mode: 'drive' | 'walk' | 'direct' = 'walk'; private cum = new Float32Array(1); version = 0;
  set(p: { x: number; z: number } | null) { this.target = p; this.line = null; this.at = 0; this.wait = 0; this.left = 0; this.version++; }
  update(dt: number, ctx: Ctx) {
    const T = this.target; if (!T) return; const p = ctx.player.pos, v = ctx.player.vehicle, kind = v?.spec.kind, direct = Math.hypot(T.x - p.x, T.z - p.z);
    const mode = kind === 'boat' || kind === 'ferry' || ctx.player.state === 'swim' ? 'direct' : v && kind !== 'escooter' && kind !== 'bicycle' ? 'drive' : 'walk'; this.wait -= dt;
    if (mode !== this.mode) { this.mode = mode; this.line = null; this.wait = 0; }
    if (mode === 'direct') { this.line = null; this.left = direct; }
    else if (!this.line) { this.left = direct; if (this.wait <= 0) { this.wait = 4; this.line = routeBetween(ctx, p.x, p.z, T.x, T.z, mode) ?? (mode === 'drive' ? routeBetween(ctx, p.x, p.z, T.x, T.z, 'walk') : null); this.at = 0; this.version++; if (this.line) { const L = this.line, n = L.length / 2; this.cum = new Float32Array(n); for (let i = 1; i < n; i++) this.cum[i] = this.cum[i - 1] + Math.hypot(L[i * 2] - L[i * 2 - 2], L[i * 2 + 1] - L[i * 2 - 1]); } } }
    else {
      const L = this.line, n = L.length / 2; let bd = 1e9, bi = this.at, bt = 0;
      for (let i = this.at; i < Math.min(n - 1, this.at + 40); i++) { const ex = L[i * 2 + 2] - L[i * 2], ez = L[i * 2 + 3] - L[i * 2 + 1], t = Math.max(0, Math.min(1, ((p.x - L[i * 2]) * ex + (p.z - L[i * 2 + 1]) * ez) / (ex * ex + ez * ez || 1e-9))), d = Math.hypot(p.x - L[i * 2] - ex * t, p.z - L[i * 2 + 1] - ez * t); if (d < bd - .01) { bd = d; bi = i; bt = t; } }
      this.at = bi; this.left = this.cum[n - 1] - this.cum[bi] - (this.cum[Math.min(n - 1, bi + 1)] - this.cum[bi]) * bt; if (bd > (mode === 'drive' ? 45 : 60) && this.wait <= 0) this.line = null;
    }
    if (direct < (v ? 16 : 7)) { const f = this.reached; this.set(null); f?.(); }
  }
  /** Path the route on a canvas; f maps world to canvas. Starts at the player. */
  path(g: CanvasRenderingContext2D, px: number, pz: number, X: (x: number) => number, Z: (z: number) => number, reach = Infinity) {
    const T = this.target; if (!T) return false; g.beginPath(); g.moveTo(X(px), Z(pz)); if (!this.line) { g.lineTo(X(T.x), Z(T.z)); return true; } const L = this.line;
    for (let i = this.at + 1; i < L.length / 2; i++) { g.lineTo(X(L[i * 2]), Z(L[i * 2 + 1])); if (Math.abs(L[i * 2] - px) + Math.abs(L[i * 2 + 1] - pz) > reach) break; } return true;
  }
}
