/** Generators for quays, shore banks, bridges, tunnels, stairs, walls, fences and hedges. They only queue closures on Cells and register colliders. */
import type { Edge, RoadGraph } from '../core/roads.ts';
import { HALF, SURF, type World } from '../core/world.ts';
import type { Maps } from './textures.ts';
import type { Cells, Mesh3, V3 } from './structures.ts';

const rnd = (i: number) => { const s = Math.sin(i * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const inWorld = (x: number, z: number) => Math.abs(x) < HALF - 6 && Math.abs(z) < HALF - 6;
/** Remove terrain inside a straight strip by lowering the shoreline field that the terrain shader cuts along. */
function carve(m: Maps, ax: number, az: number, bx: number, bz: number, hw: number) {
  const D = m.sdf.image.data as Uint8Array, l = Math.hypot(bx - ax, bz - az) || 1, ex = (bx - ax) / l, ez = (bz - az) / l, g = (v: number) => Math.max(0, Math.min(4095, Math.floor((v + HALF) / 2))), r = hw + 3;
  for (let j = g(Math.min(az, bz) - r); j <= g(Math.max(az, bz) + r); j++) for (let i = g(Math.min(ax, bx) - r); i <= g(Math.max(ax, bx) + r); i++) {
    const px = i * 2 - HALF + 1 - ax, pz = j * 2 - HALF + 1 - az, t = px * ex + pz * ez, s = Math.abs(pz * ex - px * ez) - hw, u = Math.abs(t - l / 2) - l / 2, d = Math.max(s, u) > 0 && s > 0 && u > 0 ? Math.hypot(s, u) : Math.max(s, u), v = Math.max(0, Math.min(255, Math.round(d * 4 + 128)));
    const k = j * 4096 + i; if (v < D[k]) D[k] = v;
  }
  m.sdf.needsUpdate = true;
}
/** Largest height difference between a bridge or tunnel and the terrain; tiny ones are just streets. */
export function spanHeight(w: World, e: Edge): number { let m = 0; for (let i = 0; i < e.pts.length; i += 3) { const x = e.pts[i], z = e.pts[i + 2]; if (!inWorld(x, z)) continue; if (w.isWater(x, z)) return 9; const d = e.flags & 1 ? e.pts[i + 1] - w.heightAt(x, z) : w.heightAt(x, z) - e.pts[i + 1]; m = Math.max(m, d); } return m; }
export const isFlat = (w: World, e: Edge) => (e.flags & 3) !== 0 && spanHeight(w, e) < .6;

const deckHalf = (e: Edge) => e.width / 2 + (e.cls <= 8 ? 1 : .4);
interface Pt { x: number; y: number; z: number; dx: number; dz: number; t: number }
/** Points along an edge with averaged directions, no further apart than `step`. */
function sample(r: RoadGraph, e: Edge, step: (t: number) => number): Pt[] {
  const o: Pt[] = []; for (let t = 0; ;) { const a = r.at(e, t); o.push({ x: a.x, y: a.y, z: a.z, dx: a.dx, dz: a.dz, t }); if (t >= e.len) break; t = Math.min(e.len, t + step(t)); if (e.len - t < .4) t = e.len; }
  for (let i = 1; i < o.length - 1; i++) { const dx = o[i + 1].x - o[i - 1].x, dz = o[i + 1].z - o[i - 1].z, l = Math.hypot(dx, dz) || 1; o[i].dx = dx / l; o[i].dz = dz / l; } return o;
}
class Spans {
  list: { e: Edge; x0: number; z0: number; x1: number; z1: number }[] = [];
  add(e: Edge) { const q = { e, x0: 1e9, z0: 1e9, x1: -1e9, z1: -1e9 }, m = deckHalf(e) + 1; for (let i = 0; i < e.pts.length; i += 3) { q.x0 = Math.min(q.x0, e.pts[i] - m); q.x1 = Math.max(q.x1, e.pts[i] + m); q.z0 = Math.min(q.z0, e.pts[i + 2] - m); q.z1 = Math.max(q.z1, e.pts[i + 2] + m); } this.list.push(q); }
  /** Is the point on another span at about the same height? */
  covers(x: number, z: number, y: number, self: Edge, dy: number, carsOnly = false) {
    for (const q of this.list) { if (q.e === self || carsOnly && q.e.cls > 8 || x < q.x0 || x > q.x1 || z < q.z0 || z > q.z1) continue; const p = q.e.pts, h = deckHalf(q.e) + .05; for (let i = 0; i + 5 < p.length; i += 3) { const ex = p[i + 3] - p[i], ez = p[i + 5] - p[i + 2], L = ex * ex + ez * ez || 1e-6, t = Math.max(0, Math.min(1, ((x - p[i]) * ex + (z - p[i + 2]) * ez) / L)); if (Math.hypot(x - p[i] - ex * t, z - p[i + 2] - ez * t) < h && Math.abs(p[i + 1] + (p[i + 4] - p[i + 1]) * t - y) < dy) return true; } }
    return false;
  }
}
/** Tunnel mouths: position and the direction that leads out. */
export const portals: { x: number; y: number; z: number; ox: number; oz: number; car: boolean }[] = [];
/** Is the point on the carriageway of a street (other than `self`) at about this height? Keeps walls and posts out of side roads. */
export function onRoad(r: RoadGraph, x: number, z: number, y: number, self: Edge | null, dy = 2.6, spansOnly = false): boolean {
  const skip = new Set<Edge>(); for (let k = 0; k < 5; k++) { const n = r.nearest(x, z, 7, e => e !== self && e.cls <= 8 && !skip.has(e) && (!spansOnly || (e.flags & 3) !== 0)); if (!n) return false; if (n.dist < n.edge.width / 2 + .5 && Math.abs(n.y - y) < dy) return true; skip.add(n.edge); } return false;
}
export interface Out { near: Cells; far: Cells }

export function buildSpans(w: World, r: RoadGraph, m: Maps, o: Out) {
  const br = new Spans(), tu = new Spans(); for (const n of [r, r.rail]) for (const e of n.edges) if (e.flags & 3 && e.len > 1 && !isFlat(w, e)) (e.flags & 1 ? br : tu).add(e);
  for (const { e } of br.list) bridge(w, r, m, o, br, e); for (const { e } of tu.list) tunnel(w, r, m, o, tu, e);
}
const floorY = (w: World, x: number, z: number) => w.isWater(x, z) ? w.waterLevel(x, z) : w.heightAt(x, z);
function deckTint(q: Mesh3, e: Edge, inside: number) { const lamp = e.cls <= 7 && !inside ? e.len / Math.max(1, Math.round(e.len / (e.cls <= 4 ? 30 : 27))) / 64 : 0; q.set(e.surface === 1 ? 1 : 0, (e.width / 2) / 20, e.cls > 6 ? 0 : e.oneway ? (e.width > 6.9 ? .5 : .1) : .3, lamp, inside, 1); }

function bridge(w: World, r: RoadGraph, m: Maps, o: Out, br: Spans, e: Edge) {
  const P = sample(r, e, () => 6); for (const p of P) if (inWorld(p.x, p.z) && !w.isWater(p.x, p.z)) { const g = w.heightAt(p.x, p.z) + .02; if (g > p.y && g < p.y + 3) p.y = g; }
  const car = e.cls <= 8, rail = e.cls >= 15, hw = deckHalf(e); let mc = 0; for (const p of P) mc = Math.max(mc, p.y - floorY(w, p.x, p.z)); const T = car || rail ? (mc > 12 ? 2 : mc > 4 ? 1.1 : .7) : .3, timber = e.cls === 12 || e.cls === 14 || e.cls === 13;
  const side = (p: Pt, s: number, y: number): V3 => [p.x - p.dz * s, p.y + y, p.z + p.dx * s];
  for (let i = 0; i + 1 < P.length; i++) {
    const a = { ...P[i] }, b = { ...P[i + 1] }; if (!inWorld(a.x, a.z) || !inWorld(b.x, b.z)) continue; if (i === 0) { a.x -= a.dx * .12; a.z -= a.dz * .12; } if (i === P.length - 2) { b.x += b.dx * .12; b.z += b.dz * .12; }
    const mx = (a.x + b.x) / 2, mz = (a.z + b.z) / 2, my = (a.y + b.y) / 2, L = b.t - a.t;
    if (!w.isWater(mx, mz) && w.heightAt(mx, mz) > my - .25) carve(m, a.x, a.z, b.x, b.z, hw - .3);
    const rails = [1, -1].map(s => { const q: V3 = [mx - (a.dz + b.dz) / 2 * s * (hw + .3), my, mz + (a.dx + b.dx) / 2 * s * (hw + .3)]; const ends = [a, b].some(p => onRoad(r, p.x - p.dz * s * hw, p.z + p.dx * s * hw, p.y, e)); return !(ends || onRoad(r, q[0], q[2], my, e) || br.covers(q[0], q[2], my, e, 1.3) || !w.isWater(q[0], q[2]) && w.heightAt(q[0], q[2]) > my - .45); });
    rails.forEach((on, k) => { if (!on) return; const s = k ? -1 : 1; w.addCollider({ x: mx - (a.dz + b.dz) / 2 * s * (hw - .1), z: mz + (a.dx + b.dx) / 2 * s * (hw - .1), r: L / 2, hx: L / 2, hz: .15, rot: Math.atan2(b.z - a.z, b.x - a.x), y0: my - .6, y1: my + 1.2, tag: 'railing' }); });
    o.far.add(mx, mz, q => {
      if (car) deckTint(q, e, 0); else if (rail) q.set(11, .8); else if (timber) q.set(10, .85, .8, .74); else q.set(0, 1.5);
      if (timber) q.quad(side(a, -hw, 0), side(a, hw, 0), side(b, hw, 0), side(b, -hw, 0), a.t, -hw, a.t, hw); else q.quad(side(a, -hw, 0), side(a, hw, 0), side(b, hw, 0), side(b, -hw, 0), -hw, a.t, hw, b.t);
      if (timber) q.set(10, .5, .46, .42); else q.set(11, .92, .92, .9);
      q.quad(side(a, hw, -T), side(b, hw, -T), side(b, hw, 0), side(a, hw, 0), a.t, 0); q.quad(side(b, -hw, -T), side(a, -hw, -T), side(a, -hw, 0), side(b, -hw, 0), a.t, 0); q.set(q.l, .6); q.quad(side(a, -hw, -T), side(b, -hw, -T), side(b, hw, -T), side(a, hw, -T), a.t, 0);
      rails.forEach((on, k) => {
        if (!on) return; const s = (k ? -1 : 1) * (hw - .14); if (car) { q.set(11, .85); q.bar(side(a, s, .11), side(b, s, .11), .28, .26); }
        q.set(timber ? 10 : 11, timber ? .7 : .5, timber ? .62 : .52, timber ? .55 : .53); const H = 1.12, w0 = timber ? .09 : .06; for (const h of timber ? [.55, H] : [.42, .77, H]) q.bar(side(a, s, h), side(b, s, h), w0, h === H ? w0 * 1.4 : w0);
        const n = Math.max(1, Math.round(L / 2)); for (let j = 0; j < n; j++) { const f = j / n, x = a.x + (b.x - a.x) * f - a.dz * s, z = a.z + (b.z - a.z) * f + a.dx * s; q.box(x, a.y + (b.y - a.y) * f, z, w0 * .6, H, w0 * .6, Math.atan2(a.dz, a.dx)); }
      });
    });
  }
  if (e.len < 14) return; const span = mc > 12 ? 42 : 24, n = Math.max(1, Math.round(e.len / span));        // piers
  for (let i = 0; i < n; i++) for (const off of [0, 5, -5, 9, -9]) {
    const p = { ...r.at(e, (i + .5) * e.len / n + off) }; if (!inWorld(p.x, p.z)) break; const wet = w.isWater(p.x, p.z), g = floorY(w, p.x, p.z); if (p.y - T - g < 1.8) break;
    if (!wet && (r.nearest(p.x, p.z, hw + 7, q => q !== e && !(q.flags & 3) && (q.cls <= 11)) ?? { dist: 99, edge: e }).dist < hw + 2 || w.buildingAt(p.x, p.z, g, 3) >= 0) continue;
    const two = hw > 3.3, R = mc > 12 ? .95 : two ? .6 : .38, at = two ? [hw * .55, -hw * .55] : [0], y0 = wet ? g - 4 : g - .5, y1 = p.y - T;
    for (const s of at) w.addCollider({ x: p.x - p.dz * s, z: p.z + p.dx * s, r: R, y0, y1 });
    o.far.add(p.x, p.z, q => { q.set(11, .8, .8, .78); for (const s of at) { q.column(p.x - p.dz * s, y0, y1 - .5, p.z + p.dx * s, R, 12); if (wet) q.box(p.x - p.dz * s, g - 3, p.z + p.dx * s, R * 1.7, 3.6, R * 1.7, Math.atan2(p.dz, p.dx)); } q.box(p.x, y1 - .7, p.z, R * 1.2, .72, two ? hw * .85 : hw * .7, Math.atan2(p.dz, p.dx)); });
    break;
  }
}

function tunnel(w: World, r: RoadGraph, m: Maps, o: Out, tu: Spans, e: Edge) {
  const car = e.cls <= 8, rail = e.cls >= 15, H = rail ? 5.6 : car ? 5 : 2.7, hw = deckHalf(e), P = sample(r, e, t => Math.min(t, e.len - t) < 110 ? 3 : 12), n = P.length;
  const cov = P.map(p => inWorld(p.x, p.z) ? w.heightAt(p.x, p.z) - p.y : 99), lid = P.map((p, i) => cov[i] < H + 1 && !!r.nearest(p.x, p.z, 9, q => !(q.flags & 3) && q.cls <= 11 && q.a !== e.a && q.a !== e.b && q.b !== e.a && q.b !== e.b ) && cov[i] > 1.4 && (() => { const q = r.nearest(p.x, p.z, 9, k => !(k.flags & 3) && k.cls <= 11)!; return q.dist < q.edge.width / 2 + 1.6; })());
  const open = P.map((_, i) => cov[i] < H + .35 && !lid[i]), dist = P.map(() => 1e9); let d = 1e9; for (let i = 0; i < n; i++) { d = open[i] ? 0 : d + (i ? P[i].t - P[i - 1].t : 1e9); dist[i] = d; } d = 1e9; for (let i = n - 1; i >= 0; i--) { d = open[i] ? 0 : d + (i < n - 1 ? P[i + 1].t - P[i].t : 1e9); dist[i] = Math.min(dist[i], d); }
  const dark = dist.map(v => .15 + .85 * (1 - Math.exp(-v / 9))), side = (p: Pt, s: number, y: number): V3 => [p.x - p.dz * s, p.y + y, p.z + p.dx * s], prof = [[-1, 0], [-1, .55], [-.8, .82], [-.42, .97], [.42, .97], [.8, .82], [1, .55], [1, 0]];
  const hAt = (i: number) => Math.max(1.9, Math.min(H, (cov[i] - .25) / .97));
  for (let i = 0; i + 1 < n; i++) {
    const a = P[i], b = P[i + 1]; if (!inWorld(a.x, a.z) || !inWorld(b.x, b.z)) continue; const mx = (a.x + b.x) / 2, mz = (a.z + b.z) / 2, my = (a.y + b.y) / 2, L = b.t - a.t, op = open[i] && open[i + 1] || open[i] !== open[i + 1] && Math.min(cov[i], cov[i + 1]) < H + .35 && !(lid[i] || lid[i + 1]), rot = Math.atan2(b.z - a.z, b.x - a.x);
    if (Math.max(cov[i], cov[i + 1]) < -.4) { continue; }
    if (op) { const g = i + 1 < n && !open[i + 1] ? .3 : 0, h = !open[i] ? .3 : 0; carve(m, a.x - a.dx * h, a.z - a.dz * h, b.x + b.dx * g, b.z + b.dz * g, hw + .1); }
    const walls = [1, -1].map(s => ![a, { x: mx, y: my, z: mz, dx: a.dx, dz: a.dz }, b].some(p => onRoad(r, p.x - p.dz * s * (hw + .1), p.z + p.dx * s * (hw + .1), p.y, e)) && !tu.covers(mx - (a.dz + b.dz) / 2 * s * hw * .75, mz + (a.dx + b.dx) / 2 * s * hw * .75, my, e, 1.6, car)), low = Math.min(cov[i], cov[i + 1]);
    walls.forEach((on, k) => { const y1 = op ? my + (cov[i] + cov[i + 1]) / 2 + .3 : my + Math.min(H, low - .4); if (on && y1 > my + .5) { const s = k ? -1 : 1; w.addCollider({ x: mx - (a.dz + b.dz) / 2 * s * (hw + .15), z: mz + (a.dx + b.dx) / 2 * s * (hw + .15), r: L / 2, hx: L / 2 + .1, hz: .15, rot, y0: my - .5, y1, tag: 'tunnel' }); } });
    (op ? o.far : o.near).add(mx, mz, q => {
      const fa = op ? 0 : dark[i], fb = op ? 0 : dark[i + 1], ins = [fa, fa, fb, fb];
      if (car) deckTint(q, e, op ? 0 : 1); else q.set(rail ? 9 : 0, rail ? 1 : 1.5); q.quad(side(a, -hw, 0), side(a, hw, 0), side(b, hw, 0), side(b, -hw, 0), -hw, a.t, hw, b.t, undefined, ins);
      if (op) {
        for (const k of [0, 1]) { if (!walls[k]) continue; const s = k ? -1 : 1, top = (p: Pt) => Math.max(.12, w.heightAt(p.x - p.dz * s * (hw + .5), p.z + p.dx * s * (hw + .5)) - p.y + .3), A = top(a), B = top(b); q.set(car || rail ? 12 : 11, 1);
          if (k) q.quad(side(a, -hw, -.1), side(b, -hw, -.1), side(b, -hw, B), side(a, -hw, A), a.t, 0); else q.quad(side(b, hw, -.1), side(a, hw, -.1), side(a, hw, A), side(b, hw, B), a.t, 0);
          q.set(11, .95); const s1 = s * hw, s2 = s * (hw + .55); if (k) { q.quad(side(a, s2, A), side(a, s1, A), side(b, s1, B), side(b, s2, B)); q.quad(side(b, s2, -.1), side(a, s2, -.1), side(a, s2, A), side(b, s2, B)); } else { q.quad(side(a, s1, A), side(a, s2, A), side(b, s2, B), side(b, s1, B)); q.quad(side(a, s2, -.1), side(b, s2, -.1), side(b, s2, B), side(a, s2, A)); } }
        return;
      }
      const ha = hAt(i), hb = hAt(i + 1), rock = car && e.len > 500 && Math.min(dist[i], dist[i + 1]) > 60; let g = 0;
      for (let j = 0; j < 7; j++) { const u = prof[j], v = prof[j + 1], gl = Math.hypot((v[0] - u[0]) * hw, (v[1] - u[1]) * H); if ((j < 1 && !walls[1]) || (j > 5 && !walls[0])) { g += gl; continue; } q.set(rock ? 7 : 11, rock ? .9 : j < 1 || j > 5 ? 1.05 : .75);
        q.quad(side(a, u[0] * hw, u[1] * ha), side(b, u[0] * hw, u[1] * hb), side(b, v[0] * hw, v[1] * hb), side(a, v[0] * hw, v[1] * ha), a.t, g, b.t, g + gl, undefined, [fa, fb, fb, fa]); g += gl; }
      for (let t = Math.ceil((a.t - 6) / 12) * 12 + 6; t < b.t; t += 12) { const f = (t - a.t) / L; if (f < 0) continue; const c: V3 = [a.x + (b.x - a.x) * f, a.y + (b.y - a.y) * f + (ha + (hb - ha) * f) * .97 - .16, a.z + (b.z - a.z) * f]; q.set(11, 1, .88, .68, 1, 3); q.box(c[0], c[1], c[2], car || rail ? .8 : .45, .1, .16, rot); }
    });
  }
  for (let i = 0; i + 1 < n; i++) if (open[i] !== open[i + 1] && inWorld(P[i].x, P[i].z)) {        // portals
    const k = open[i] ? i + 1 : i, p = P[k], s = open[i] ? 1 : -1; if (lid[k] || cov[k] < 1.2) { if (cov[k] < 2) continue; }
    portals.push({ x: p.x, y: p.y, z: p.z, ox: -p.dx * s, oz: -p.dz * s, car });
    o.far.add(p.x, p.z, q => {
      const h = hAt(k), W = 1 + 1.7 / hw, top = Math.max(h + .5, cov[k] + .9), out = [[-W, 0], [-W, .55 * h], [-W, top], [-.42, top], [.42, top], [W, top], [W, .55 * h], [W, 0]]; q.set(car || rail ? 12 : 11, .95);
      for (let j = 0; j < 7; j++) { const A = side(p, prof[j][0] * hw, prof[j][1] * h), B = side(p, prof[j + 1][0] * hw, prof[j + 1][1] * h), C = side(p, out[j + 1][0] * hw, out[j + 1][1]), D = side(p, out[j][0] * hw, out[j][1]);
        const uv = [prof[j], prof[j + 1], out[j + 1], out[j]].map((v, z) => [v[0] * hw, z < 2 ? v[1] * h : v[1]]); face(q, s > 0 ? [B, A, D, C] : [A, B, C, D], s > 0 ? [uv[1], uv[0], uv[3], uv[2]] : uv, [-p.dx * s, 0, -p.dz * s]); }
      q.set(11, 1.05); q.box(p.x + p.dx * .3 * s, p.y + top, p.z + p.dz * .3 * s, W * hw + .15, .3, .5, Math.atan2(p.dx, -p.dz));
    });
  }
}
function face(q: Mesh3, v: V3[], uv: number[][], n: V3) { const k = q.pos.length / 3; v.forEach((p, i) => { q.pos.push(...p); q.nor.push(...n); q.uv.push(uv[i][0], uv[i][1]); q.col.push(...q.c); q.lay.push(q.l, q.mode); }); q.idx.push(k, k + 1, k + 2, k, k + 2, k + 3); }

/** Shorelines: granite quays in town, timber around piers, rocky banks elsewhere. */
export function buildShore(w: World, o: Out, bollard: (x: number, y: number, z: number) => void) {
  const rings: { r: number[]; y: number }[] = []; for (const s of w.sea) for (const r of s) rings.push({ r, y: 0 }); for (const l of w.lakes) for (const r of l.r) rings.push({ r, y: l.y });
  for (const { r, y: wl } of rings) {
    const P: [number, number][] = [], n = r.length; for (let i = 0; i < n; i += 2) { const x = r[i], z = r[i + 1], X = r[(i + 2) % n], Z = r[(i + 3) % n], c = Math.max(1, Math.ceil(Math.hypot(X - x, Z - z) / 7)); for (let k = 0; k < c; k++) P.push([x + (X - x) * k / c, z + (Z - z) * k / c]); }
    const m = P.length; if (m < 3) continue; let A = 0; for (let i = 0; i < m; i++) { const a = P[i], b = P[(i + 1) % m]; A += a[0] * b[1] - b[0] * a[1]; }
    // unit normals towards the land, decided once per ring by sampling
    const nr = P.map((_, i) => { const a = P[(i + m - 1) % m], b = P[(i + 1) % m], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; }); let v = 0; for (let i = 0; i < m; i += Math.max(1, m >> 5)) v += w.shore(P[i][0] + nr[i][0] * 2, P[i][1] + nr[i][1] * 2) > w.shore(P[i][0] - nr[i][0] * 2, P[i][1] - nr[i][1] * 2) ? 1 : -1; const flip = v < 0; if (flip) for (const q of nr) { q[0] = -q[0]; q[1] = -q[1]; }
    const at = (i: number, d: number): [number, number] => [P[i][0] + nr[i][0] * d, P[i][1] + nr[i][1] * d], land = P.map((_, i) => { const q = at(i, .7); return Math.max(wl + .25, w.heightAt(q[0], q[1])); });
    const kind = P.map((_, i) => { const q = at(i, 3.5), s = w.surfaceAt(q[0], q[1]); if (!inWorld(q[0], q[1])) return -1; if (s === SURF.deck) return 2; return s === SURF.asphalt || s === SURF.cobble || s === SURF.paved || s === SURF.ballast ? (land[i] - wl < 5.5 ? 1 : 0) : 0; });
    let run = 0; for (let i = 0; i < m; i++) {
      const j = (i + 1) % m, a = P[i], b = P[j], L = Math.hypot(b[0] - a[0], b[1] - a[1]), k = kind[i]; if (k < 0 || L < .05) continue; const u = run; run += L; const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2;
      const V = (i: number, d: number, y: number): V3 => { const q = at(i, d); return [q[0], y, q[1]]; }, ya = land[i], yb = land[j], [I, J] = flip ? [i, j] : [j, i], Y = (q: number) => q === i ? ya : yb;       // walking I -> J the water is on the right
      o.far.add(mx, mz, q => {
        if (k) {
          const wood = k === 2; if (wood) q.set(10, .34, .3, .27); else q.set(12, .82, .82, .82);
          const mid = wl + .35; q.quad(V(I, 0, wl - 3), V(J, 0, wl - 3), V(J, 0, mid), V(I, 0, mid), u, 0); if (!wood) { q.set(12, 1, 1, 1); } q.quad(V(I, 0, mid), V(J, 0, mid), V(J, 0, Y(J) + .04), V(I, 0, Y(I) + .04), u, 3.35);
          if (wood) q.set(10, .8, .76, .7); else q.set(11, 1.02, 1.02, 1); const c0 = -.16, c1 = .75; q.quad(V(I, c0, Y(I) - .26), V(J, c0, Y(J) - .26), V(J, c0, Y(J) + .06), V(I, c0, Y(I) + .06), u, 0); q.quad(V(I, c0, Y(I) + .06), V(J, c0, Y(J) + .06), V(J, c1, Y(J) + .06), V(I, c1, Y(I) + .06), u, 0); q.quad(V(J, c1, Y(J) - .2), V(I, c1, Y(I) - .2), V(I, c1, Y(I) + .06), V(J, c1, Y(J) + .06), u, 0); q.quad(V(I, 0, Y(I) - .26), V(J, 0, Y(J) - .26), V(J, c0, Y(J) - .26), V(I, c0, Y(I) - .26), u, 0);
          if (wl > .5 || L < .8) return; const rot = Math.atan2(b[1] - a[1], b[0] - a[0]);
          for (let t = Math.ceil(u / 5) * 5; t < u + L; t += 5) { const f = (t - u) / L, x = a[0] + (b[0] - a[0]) * f, z = a[1] + (b[1] - a[1]) * f, y = ya + (yb - ya) * f; q.set(10, .3, .26, .22); q.box(x - nr[i][0] * .3, wl - 2, z - nr[i][1] * .3, .14, y - wl + 1.75, .16, rot); }
          if (Math.floor(u / 42) !== Math.floor((u + L) / 42)) { q.set(11, .75, .5, .12); const px = mx - nr[i][0] * .32, pz = mz - nr[i][1] * .32, tx = (b[0] - a[0]) / L * .24, tz = (b[1] - a[1]) / L * .24, y = Math.min(ya, yb); for (const s of [1, -1]) q.bar([px + tx * s, wl - .8, pz + tz * s], [px + tx * s + nr[i][0] * .001, y + .05, pz + tz * s], .05); for (let h = wl - .6; h < y; h += .3) q.bar([px - tx, h, pz - tz], [px + tx, h, pz + tz], .035); }
        } else {
          const bump = (i: number, s: number) => (rnd(i * 3 + s) - .5), D = (i: number) => 1.2 + 1.6 * rnd(i) + Math.min(3, (land[i] - wl) * .5); const row = (i: number): V3[] => [V(i, .9, land[i] - .12), V(i, .1, land[i] - .1 + bump(i, 1) * .1), V(i, -D(i) * .45 + bump(i, 2) * .5, wl + (land[i] - wl) * .5 + bump(i, 3) * .5), V(i, -D(i), wl - .15 + bump(i, 4) * .4), V(i, -D(i) - 2.5, wl - 2.5)], R0 = row(I), R1 = row(J);
          for (let s = 0; s < 4; s++) { const t = [1, .95, .5, .3][s]; q.set(7, t, t, t * (s > 1 ? .9 : 1)); q.quad(R0[s + 1], R1[s + 1], R1[s], R0[s], u, s * 2); }
        }
      });
      if (k === 1 && wl < .5 && Math.floor(u / 16) !== Math.floor((u + L) / 16) && ya < 4) { const c = at(i, .95); if (w.buildingAt(c[0], c[1]) < 0) bollard(c[0], ya, c[1]); }
    }
  }
}

/** Mapped walls, fences and hedges. */
export function buildLines(w: World, r: RoadGraph, o: Out) {
  w.lines.forEach((ln, id) => {
    const k = ln.k, p = ln.p; if (!['wall', 'city_wall', 'retaining_wall', 'fence', 'hedge', 'guard_rail'].includes(k)) return; const v = rnd(id), H = k === 'wall' ? .8 + v * .5 : k === 'city_wall' ? 2.6 : k === 'fence' ? 1 + v * .3 : k === 'hedge' ? 1.1 + v * .7 : .75; let run = 0;
    for (let s = 0; s + 3 < p.length; s += 2) {
      const L = Math.hypot(p[s + 2] - p[s], p[s + 3] - p[s + 1]), n = Math.max(1, Math.ceil(L / 3)), ex = (p[s + 2] - p[s]) / L, ez = (p[s + 3] - p[s + 1]) / L, rot = Math.atan2(ez, ex); if (!(L > .1)) continue;
      for (let c = 0, cn = Math.ceil(L / 12); c < cn; c++) { const x = p[s] + ex * L * (c + .5) / cn, z = p[s + 1] + ez * L * (c + .5) / cn, y = w.heightAt(x, z); if (inWorld(x, z) && !onRoad(r, x, z, y, null, 1.5)) w.addCollider({ x, z, r: L / cn / 2, hx: L / cn / 2, hz: k === 'hedge' ? .35 : .15, rot, y0: y - 2, y1: y + H + (k === 'retaining_wall' ? .4 : 0), tag: k }); }
      for (let i = 0; i < n; i++) {
        const x0 = p[s] + ex * L * i / n, z0 = p[s + 1] + ez * L * i / n, x1 = p[s] + ex * L * (i + 1) / n, z1 = p[s + 1] + ez * L * (i + 1) / n; if (!inWorld(x0, z0) || !inWorld(x1, z1) || w.isWater(x0, z0) || onRoad(r, (x0 + x1) / 2, (z0 + z1) / 2, w.heightAt(x0, z0), null, 1.5)) continue; const u = run; run += L / n;
        o.near.add(x0, z0, q => {
          const y0 = w.heightAt(x0, z0), y1 = w.heightAt(x1, z1), X = -ez, Z = ex, slab = (t: number, b0: number, b1: number, h0: number, h1: number) => { const A = (e: number, d: number, y: number): V3 => [(e ? x1 : x0) + X * d, y, (e ? z1 : z0) + Z * d]; q.quad(A(0, t, b0), A(1, t, b1), A(1, t, h1), A(0, t, h0), u, 0); q.quad(A(1, -t, b1), A(0, -t, b0), A(0, -t, h0), A(1, -t, h1), u, 0); q.quad(A(0, t, h0), A(1, t, h1), A(1, -t, h1), A(0, -t, h0), u, 0); if (!i) q.quad(A(0, -t, b0), A(0, t, b0), A(0, t, h0), A(0, -t, h0)); if (i === n - 1) q.quad(A(1, t, b1), A(1, -t, b1), A(1, -t, h1), A(1, t, h1)); };
          if (k === 'wall' || k === 'city_wall') { q.set(v > .5 ? 13 : 12, 1); slab(.2, y0 - .5, y1 - .5, y0 + H, y1 + H); q.set(11, .95); q.bar([x0, y0 + H + .04, z0], [x1, y1 + H + .04, z1], .5, .1); }
          else if (k === 'retaining_wall') { const h = (x: number, z: number) => { const a = w.heightAt(x + X * 1.6, z + Z * 1.6), b = w.heightAt(x - X * 1.6, z - Z * 1.6); return [Math.min(a, b), Math.max(a, b)]; }, a = h(x0, z0), b = h(x1, z1); q.set(v > .4 ? 12 : 13, 1); slab(.22, a[0] - .4, b[0] - .4, a[1] + .35, b[1] + .35); q.set(11, .95); q.bar([x0, a[1] + .4, z0], [x1, b[1] + .4, z1], .54, .1); }
          else if (k === 'hedge') { q.set(14, 1.5, 1.6, 1.3); const w0 = .38 + .06 * rnd(i + id); slab(w0, y0 - .2, y1 - .2, y0 + H * (.94 + .08 * rnd(i)), y1 + H * (.94 + .08 * rnd(i + 1))); }
          else if (k === 'fence') {
            const white = v > .55; if (white) q.set(10, 2.1, 2.1, 2.05); else q.set(11, .3, .32, .32); const m = Math.max(1, Math.round(L / n / (white ? .16 : 2.4)));
            q.bar([x0, y0 + H - .12, z0], [x1, y1 + H - .12, z1], .04, white ? .09 : .04); q.bar([x0, y0 + .25, z0], [x1, y1 + .25, z1], .04, white ? .09 : .04);
            if (!white) for (const h of [.45, .65, .8]) q.bar([x0, y0 + h * H, z0], [x1, y1 + h * H, z1], .015);
            for (let j = 0; j < m; j++) { const f = (j + .5) / m, x = x0 + (x1 - x0) * f, z = z0 + (z1 - z0) * f, y = y0 + (y1 - y0) * f; if (white) { const e = .05, A = (d: number, t: number, h: number): V3 => [x + ex * d + X * t, y + h, z + ez * d + Z * t]; q.quad(A(-e, .03, .06), A(e, .03, .06), A(e, .03, H), A(-e, .03, H)); q.quad(A(e, .03, .06), A(-e, .03, .06), A(-e, .03, H), A(e, .03, H)); } else q.box(x, y - .1, z, .03, H + .12, .03, rot); }
          } else { q.set(11, .62, .64, .66); q.bar([x0, y0 + .6, z0], [x1, y1 + .6, z1], .08, .3); q.box(x0, y0 - .1, z0, .06, .75, .06, rot); }
        });
      }
    }
  });
}

/** Real steps on `steps` ways, with a handrail on the longer ones. */
export function buildStairs(w: World, r: RoadGraph, o: Out) {
  for (const e of r.edges) {
    if (e.cls !== 13 || e.flags & 3 || e.len < 1 || !inWorld(e.pts[0], e.pts[2])) continue; const hw = Math.max(.7, e.width / 2);
    const ch = Math.max(1, Math.round(e.len / 24)); for (let c = 0; c < ch; c++) {
      const T0 = e.len * c / ch, T1 = e.len * (c + 1) / ch, mid = { ...r.at(e, (T0 + T1) / 2) };
      o.near.add(mid.x, mid.z, q => {
        let t = T0; const gy = (t: number) => { const p = r.at(e, t), X = -p.dz, Z = p.dx; return Math.max(w.heightAt(p.x, p.z), w.heightAt(p.x + X * hw, p.z + Z * hw), w.heightAt(p.x - X * hw, p.z - Z * hw)); };
        while (t < T1 - .05) {
          const slope = Math.abs(gy(Math.min(T1, t + 1.2)) - gy(t)) / Math.max(.2, Math.min(T1, t + 1.2) - t), d = slope < .1 ? 1.2 : Math.max(.24, Math.min(1.1, .16 / slope)), t2 = Math.min(T1, t + d), a = { ...r.at(e, t) }, b = { ...r.at(e, t2) }, y = Math.max(gy(t), gy(t2)) + .02, low = Math.min(gy(t), gy(t2)) - .35;
          const A = (p: { x: number; z: number; dx: number; dz: number }, s: number, y: number): V3 => [p.x - p.dz * s, y, p.z + p.dx * s]; q.set(11, .95, .95, .93);
          q.quad(A(a, -hw, y), A(a, hw, y), A(b, hw, y), A(b, -hw, y), -hw, t, hw, t2); q.set(11, .62, .62, .6); q.quad(A(a, hw, low), A(a, -hw, low), A(a, -hw, y), A(a, hw, y), 0, y - .2, 2 * hw, y); q.quad(A(b, -hw, low), A(b, hw, low), A(b, hw, y), A(b, -hw, y), 0, y - .2, 2 * hw, y); q.quad(A(a, hw, low), A(b, hw, low), A(b, hw, y), A(a, hw, y)); q.quad(A(b, -hw, low), A(a, -hw, low), A(a, -hw, y), A(b, -hw, y)); t = t2;
        }
        if (e.len > 4) { q.set(11, .28, .29, .3); for (let u = T0; u < T1 - .3; u += 2) { const u2 = Math.min(T1, u + 2), a = { ...r.at(e, u) }, b = { ...r.at(e, u2) }, s = hw - .08, ya = gy(u), yb = gy(u2), A: V3 = [a.x - a.dz * s, ya + .95, a.z + a.dx * s], B: V3 = [b.x - b.dz * s, yb + .95, b.z + b.dx * s]; q.bar(A, B, .045); q.box(A[0], ya, A[2], .02, .95, .02); } }
      });
    }
  }
}
