/** Turns the road graph and map areas into flat primitives (capsules, corner fillets, polygons, markings, lamps) that the baker draws per tile. */
import * as THREE from 'three';
import { FLAG, type Edge, type RoadGraph } from '../core/roads.ts';
import { HALF, pointInRing, type Area, type World } from '../core/world.ts';
import { isFlat } from './build.ts';
import { urbanAt, type Maps } from './textures.ts';

const C = 64, GN = (2 * HALF) / C, cl = (v: number) => Math.max(0, Math.min(GN - 1, Math.floor((v + HALF) / C)));
class Grid<T> {
  private g = new Map<number, T[]>();
  add(x0: number, z0: number, x1: number, z1: number, v: T) { for (let cz = cl(Math.min(z0, z1)); cz <= cl(Math.max(z0, z1)); cz++) for (let cx = cl(Math.min(x0, x1)); cx <= cl(Math.max(x0, x1)); cx++) { const k = cz * GN + cx, a = this.g.get(k); if (a) a.push(v); else this.g.set(k, [v]); } }
  query(x0: number, z0: number, x1: number, z1: number, out = new Set<T>()) { for (let cz = cl(z0); cz <= cl(z1); cz++) for (let cx = cl(x0); cx <= cl(x1); cx++) { const a = this.g.get(cz * GN + cx); if (a) for (const v of a) out.add(v); } return out; }
}
/** kind 0 = capsule a-b with half width w; kind 1 = corner fillet, quad P,A,C,B (p,a,b,c). */
export interface Prim { p: number[]; w: number; type: number; order: number; /** 0 road 1 path 2 rail */ chan: number; cls: number; walk: number; fillet: boolean }
/** pattern 0 solid, 1 dashed, 2 zebra, 3 give-way teeth, 4 ring; col 0 white 1 yellow 2 grey seam */
export interface Mark { ax: number; az: number; bx: number; bz: number; w: number; pat: number; on: number; off: number; col: number }
export interface Lamp { x: number; y: number; z: number; /** arm direction */ dx: number; dz: number; h: number; style: 0 | 1 | 2; mapped: boolean }
export interface TileData { prims: Prim[]; marks: Mark[]; lamps: Lamp[]; areas: { tri: Float32Array; type: number }[]; walls: number[] }

const AREA_TYPE: Record<string, number> = { park: 7, grass: 7, garden: 8, pitch: 9, playground: 17, plaza: 4, cemetery: 8, gravel: 5, forest: 11, scrub: 19, wetland: 18, heath: 19, rock: 12, sand: 13, parking: 2, platform: 4, pier: 15, flowerbed: 20 };
const ORDER = ['forest', 'scrub', 'heath', 'wetland', 'rock', 'park', 'cemetery', 'grass', 'garden', 'gravel', 'sand', 'pitch', 'playground', 'plaza', 'parking', 'flowerbed', 'platform', 'pier'];
function areaType(a: Area) {
  const s = a.s; if (a.k === 'pitch') return /asphalt|tartan|basket|skate|concrete|athletics|running|cycl|tennis/.test(s) ? 10 : /gravel|sand|volley|ground/.test(s) ? 5 : /^grass$/.test(s) ? 8 : 9;
  if (a.k === 'playground') return /grass/.test(s) ? 8 : /sand/.test(s) ? 13 : 17;
  if (/sett|cobble/.test(s)) return 3; if (/gravel|compacted|unpaved/.test(s)) return 5; if (/asphalt/.test(s)) return 1; if (/^concrete$/.test(s)) return 16; if (/paving_stones|concrete:plates/.test(s)) return 4; if (/wood/.test(s)) return 15;
  if (a.k === 'plaza' && a.r[0][1] < -60 && a.r[0][1] > -900 && Math.abs(a.r[0][0]) < 320) return 3;
  if (a.k === 'pier') { let A = 0; const r = a.r[0]; for (let i = 0, n = r.length, j = n - 2; i < n; j = i, i += 2) A += r[j] * r[i + 1] - r[i] * r[j + 1]; return Math.abs(A) > 1600 ? 16 : 15; }
  return AREA_TYPE[a.k] ?? 0;
}

export class Streets {
  lamps: Lamp[] = [];
  /** Distance to keep free of markings at each end of an edge. */
  trim = new Map<number, [number, number]>();
  private eg = new Grid<number>(); private rg = new Grid<number>(); private fil = new Grid<Prim>(); private lg = new Grid<Lamp>(); private mk = new Grid<Mark>();
  private areas: { a: Area; type: number; x0: number; z0: number; x1: number; z1: number; tri?: Float32Array }[] = [];
  private w: World; private r: RoadGraph; private maps: Maps;
  constructor(w: World, r: RoadGraph, maps: Maps) {
    this.w = w; this.r = r; this.maps = maps;
    for (const [g, es] of [[this.eg, r.edges], [this.rg, r.rail.edges]] as const) for (const e of es) { if (e.flags & 3 && !isFlat(w, e)) continue; const p = e.pts, m = e.width / 2 + 4; for (let i = 0; i + 5 < p.length; i += 3) g.add(Math.min(p[i], p[i + 3]) - m, Math.min(p[i + 2], p[i + 5]) - m, Math.max(p[i], p[i + 3]) + m, Math.max(p[i + 2], p[i + 5]) + m, e.id * 4096 + i / 3); }
    for (const a of w.areas) { const type = areaType(a); if (!type || !ORDER.includes(a.k)) continue; const q = { a, type, x0: 1e9, z0: 1e9, x1: -1e9, z1: -1e9 }; for (let i = 0; i < a.r[0].length; i += 2) { q.x0 = Math.min(q.x0, a.r[0][i]); q.x1 = Math.max(q.x1, a.r[0][i]); q.z0 = Math.min(q.z0, a.r[0][i + 1]); q.z1 = Math.max(q.z1, a.r[0][i + 1]); } this.areas.push(q); }
    this.areas.sort((a, b) => ORDER.indexOf(a.a.k) - ORDER.indexOf(b.a.k));
    this.junctions(); this.markings(); this.makeLamps();
  }
  /** Ground type of a street or path. */
  typeOf(e: Edge): number {
    if (e.surface === 1) return e.flags & FLAG.sidewalk || e.cls === 10 ? 4 : 3; if (e.surface === 2 || e.surface === 4) return 5; if (e.surface === 3) return 6;
    if (e.cls === 12) return 6; if (e.cls === 14) return 5; if (e.cls === 9) return this.central(e) ? 3 : 4; if (e.cls === 13) return 16;
    if (e.flags & FLAG.sidewalk || e.cls === 10) return this.central(e) ? 4 : 2; if (e.cls === 7) return 3; return 1;
  }
  private central(e: Edge) { return Math.hypot(e.pts[0], e.pts[2] - 60) < 800; }
  walkWidth(e: Edge): number {
    if (e.cls < 1 || e.cls > 6 || e.width < 3.6 || e.surface > 1 || e.flags & FLAG.link && e.cls < 3) return 0; const i = (e.pts.length / 6 | 0) * 3, u = urbanAt(this.maps, e.pts[i], e.pts[i + 2]);
    if (u > .35) return e.cls <= 4 ? 2.4 : e.width < 5 ? 1.2 : 1.8; return e.cls <= 4 && u > .05 ? 1.9 : 0;
  }
  private dir(e: Edge, node: number, d = 7) { const s = e.a === node, q = this.r.at(e, s ? Math.min(d, e.len) : Math.max(0, e.len - d)), n = this.r.nodes[node], x = q.x - n.x, z = q.z - n.z, l = Math.hypot(x, z) || 1; return [x / l, z / l]; }
  private junctions() {
    const N = this.r.nodes, E = this.r.edges;
    for (let n = 0; n < N.length; n++) {
      const es = N[n].edges.filter(i => E[i].cls <= 8 && !(E[i].flags & 3) && E[i].len > 1.5); if (es.length < 2) continue;
      const q = es.map(i => { const e = E[i], [dx, dz] = this.dir(e, n); return { e, dx, dz, a: Math.atan2(dz, dx), h: e.width / 2 }; }).sort((a, b) => a.a - b.a);
      if (q.length > 2) { const m = Math.max(...q.map(v => v.h)); for (const v of q) { const o = Math.max(...q.filter(u => u !== v && Math.abs(u.dx * v.dx + u.dz * v.dz) < .85).map(u => u.h), 0), t = this.trim.get(v.e.id) ?? [0, 0]; t[v.e.a === n ? 0 : 1] = (o || m * .5) + 2.5; this.trim.set(v.e.id, t); } }
      for (let i = 0; i < q.length; i++) {
        const a = q[i], b = q[(i + 1) % q.length]; let th = b.a - a.a; if (th <= 0) th += Math.PI * 2; if (th < .35 || th > 2.8) continue;
        // corner of the right edge of a and the left edge of b (angles grow towards +z)
        const s = Math.sin(th), ta = (b.h + a.h * Math.cos(th)) / s, x = N[n].x + a.dx * ta - a.dz * a.h, z = N[n].z + a.dz * ta + a.dx * a.h; if (ta < -2 || ta > 40) continue;
        let R = Math.min(a.e.cls, b.e.cls) <= 4 ? 7 : Math.max(a.e.cls, b.e.cls) >= 8 ? 3 : 4.5; const L = Math.min(R / Math.tan(th / 2), .7 * a.e.len, .7 * b.e.len, 14); R = L * Math.tan(th / 2); if (R < .5) continue;
        const bx = a.dx + b.dx, bz = a.dz + b.dz, bl = Math.hypot(bx, bz) || 1, D = R / Math.sin(th / 2), lo = a.e.cls >= b.e.cls ? a.e : b.e;
        const p = [x, z, x + a.dx * L, z + a.dz * L, x + b.dx * L, z + b.dz * L, x + bx / bl * D, z + bz / bl * D];
        this.fil.add(Math.min(p[0], p[2], p[4], p[6]), Math.min(p[1], p[3], p[5], p[7]), Math.max(p[0], p[2], p[4], p[6]), Math.max(p[1], p[3], p[5], p[7]), { p, w: R, type: this.typeOf(lo), order: 60 - lo.cls - .5, chan: 0, cls: lo.cls, walk: Math.min(this.walkWidth(a.e), this.walkWidth(b.e)), fillet: true });
      }
    }
  }
  private mark(ax: number, az: number, bx: number, bz: number, w: number, pat = 0, on = 0, off = 0, col = 0) { const m = { ax, az, bx, bz, w, pat, on, off, col }, k = pat === 4 ? on + 1 : w; this.mk.add(Math.min(ax, bx) - k, Math.min(az, bz) - k, Math.max(ax, bx) + k, Math.max(az, bz) + k, m); }
  /** Line along an edge between two distances, `side` metres right of the axis. */
  private along(e: Edge, t0: number, t1: number, side: number, w: number, pat: number, on: number, off: number, col: number) {
    if (t1 - t0 < 1) return; let a = { ...this.r.at(e, t0, side) }; const ts = [...e.cum].filter(t => t > t0 + .5 && t < t1 - .5); ts.push(t1);
    if (pat === 1) { const per = on + off; for (let t = t0; t + on < t1; t += per) { const p = { ...this.r.at(e, t, side) }, q = this.r.at(e, t + on, side); this.mark(p.x, p.z, q.x, q.z, w, 0, 0, 0, col); } return; }
    for (const t of ts) { const b = { ...this.r.at(e, t, side) }; this.mark(a.x, a.z, b.x, b.z, w, pat, 0, 0, col); a = b; }
  }
  private markings() {
    const { edges: E, nodes: N } = this.r, W = this.w, sig = new Set<string>(); for (const p of W.props) if (p.k === 'traffic_signals') for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) sig.add(`${Math.round(p.x / 14) + i},${Math.round(p.z / 14) + j}`);
    const ground = (e: Edge) => e.cls <= 8 && !(e.flags & 3);
    for (const e of E) {
      if (e.flags & 3) continue; const [t0, t1] = this.trim.get(e.id) ?? [0, 0], h = e.width / 2;
      if (e.cls <= 6 && e.surface === 0) {
        const main = e.cls <= 4;
        if (e.oneway === 0 && (e.width >= 6.3 || main && e.width >= 5.4)) this.along(e, t0, e.len - t1, 0, .06, 1, 3, e.speed >= 60 ? 9 : 5, 1);
        else if (e.oneway && e.width >= 7) this.along(e, t0, e.len - t1, 0, .06, 1, 3, 6, 0);
        for (const at of [0, 1] as const) {      // stop and give-way lines
          const node = at ? e.b : e.a, t = at ? t1 : t0; if (!t || e.len < t + 4 || e.oneway === (at ? -1 : 1)) continue;
          const major = N[node].edges.some(i => E[i].cls < Math.min(e.cls, 6) && E[i].cls <= 5 && ground(E[i])), lights = sig.has(`${Math.round(N[node].x / 14)},${Math.round(N[node].z / 14)}`); if (!lights && !major) continue;
          const d = at ? e.len - t : t, q = { ...this.r.at(e, d) }, s = at ? 1 : -1, w0 = e.oneway ? -h + .3 : .15; // incoming lane is right of travel towards the node
          const px = -q.dz * s, pz = q.dx * s; this.mark(q.x + px * w0, q.z + pz * w0, q.x + px * (h - .3), q.z + pz * (h - .3), lights ? .25 : .35, lights ? 0 : 3, .55, .35, 0);
        }
      }
      if (e.flags & FLAG.crosswalk) {          // zebra where the crossing lies on a street
        const n = Math.ceil(e.len / .4); let a = -1, b = -1; for (let i = 0; i <= n; i++) { const q = this.r.at(e, i / n * e.len), r = this.r.nearest(q.x, q.z, 7, ground); if (r && r.dist < r.edge.width / 2 - .1) { if (a < 0) a = i / n * e.len; b = i / n * e.len; } }
        if (a >= 0 && b - a > 2) { const p = { ...this.r.at(e, a) }, q = this.r.at(e, b); this.mark(p.x, p.z, q.x, q.z, 1.6, 2, .5, .5, 0); }
      }
      if (e.cls === 11 && e.width >= 2.4) this.along(e, 1, e.len - 1, 0, .05, 1, 1, 3, 1);
      if (e.flags & FLAG.driveway && e.cls === 8) {            // bays on both sides of a parking aisle
        const q = this.r.at(e, e.len / 2), P = this.areas.find(a => a.a.k === 'parking' && q.x > a.x0 && q.x < a.x1 && q.z > a.z0 && q.z < a.z1 && pointInRing(a.a.r[0], q.x, q.z)); if (!P) continue;
        for (let t = 1; t < e.len; t += 2.5) for (const s of [-1, 1]) { const a = { ...this.r.at(e, t, s * (h + .3)) }, b = this.r.at(e, t, s * (h + 5)); if (pointInRing(P.a.r[0], b.x, b.z) && W.buildingAt(b.x, b.z) < 0 && !this.r.nearest((a.x + b.x) / 2, (a.z + b.z) / 2, 2.6, o => o !== e && ground(o))) this.mark(a.x, a.z, b.x, b.z, .05); }
      }
    }
    for (const q of this.areas) if (q.a.k === 'pitch' && /soccer|football/.test(q.a.s) && q.x1 - q.x0 > 25) this.pitch(q.a.r[0]);
  }
  /** Football lines in the best-fitting rectangle. */
  private pitch(r: number[]) {
    let bl = 0, a = 0; for (let i = 0, n = r.length; i < n; i += 2) { const x = r[(i + 2) % n] - r[i], z = r[(i + 3) % n] - r[i + 1], l = Math.hypot(x, z); if (l > bl) { bl = l; a = Math.atan2(z, x); } }
    const c = Math.cos(a), s = Math.sin(a); let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (let i = 0; i < r.length; i += 2) { const u = r[i] * c + r[i + 1] * s, v = -r[i] * s + r[i + 1] * c; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
    if (v1 - v0 > u1 - u0) return; const k = Math.min(3, (v1 - v0) * .05); u0 += k; u1 -= k; v0 += k; v1 -= k; const L = (a0: number, b0: number, a1: number, b1: number) => this.mark(a0 * c - b0 * s, a0 * s + b0 * c, a1 * c - b1 * s, a1 * s + b1 * c, .07), um = (u0 + u1) / 2, vm = (v0 + v1) / 2, H = v1 - v0;
    L(u0, v0, u1, v0); L(u0, v1, u1, v1); L(u0, v0, u0, v1); L(u1, v0, u1, v1); L(um, v0, um, v1); const x = um * c - vm * s, z = um * s + vm * c; this.mark(x, z, x + .01, z, .07, 4, H * .14, 0, 0);
    for (const [u, d] of [[u0, 1], [u1, -1]]) { const D = H * .24 * d, G = H * .3; L(u, vm - G, u + D, vm - G); L(u, vm + G, u + D, vm + G); L(u + D, vm - G, u + D, vm + G); }
  }
  private makeLamps() {
    const W = this.w, cell = (x: number, z: number) => `${Math.floor(x / 20)},${Math.floor(z / 20)}`, seen = new Map<string, Lamp[]>();
    const near = (x: number, z: number, r: number) => { const cx = Math.floor(x / 20), cz = Math.floor(z / 20); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const l of seen.get(`${cx + i},${cz + j}`) ?? []) if (Math.hypot(l.x - x, l.z - z) < r) return true; return false; };
    const put = (l: Lamp) => { this.lamps.push(l); const k = cell(l.x, l.z); seen.has(k) ? seen.get(k)!.push(l) : seen.set(k, [l]); this.lg.add(l.x - 14, l.z - 14, l.x + 14, l.z + 14, l); };
    const old = (x: number, z: number) => Math.hypot(x, z) < 900;       // cast-iron lanterns in the old town
    for (const p of W.props) if (p.k === 'street_lamp') { const n = this.r.nearest(p.x, p.z, 14); let dx = 0, dz = 0; if (n && n.dist > .3) { dx = (n.x - p.x) / n.dist; dz = (n.z - p.z) / n.dist; } put({ x: p.x, y: p.y, z: p.z, dx, dz, h: old(p.x, p.z) ? 4.2 : 6.5, style: old(p.x, p.z) ? 0 : 1, mapped: true }); }
    for (const q of this.areas) if (q.a.k === 'plaza' && (q.x1 - q.x0) * (q.z1 - q.z0) > 500) {          // lanterns spread over the squares
      for (let z = q.z0 + 5, row = 0; z < q.z1; z += 17, row++) for (let x = q.x0 + 5 + (row & 1) * 10; x < q.x1; x += 20) { if (![[0, 0], [2.5, 0], [-2.5, 0], [0, 2.5], [0, -2.5]].every(([a, b]) => pointInRing(q.a.r[0], x + a, z + b) && W.buildingAt(x + a, z + b) < 0) || near(x, z, 15) || W.shore(x, z) < 1.5) continue; const o = this.r.nearest(x, z, 8, v => v.cls <= 8 && !(v.flags & 3)); if (o && o.dist < o.edge.width / 2 + .6) continue; put({ x, y: W.heightAt(x, z), z, dx: 0, dz: 1, h: 4.2, style: 0, mapped: false }); }
    }
    for (const e of [...this.r.edges].sort((a, b) => a.cls - b.cls)) {
      const lane = e.cls === 13 || e.cls === 10 && !(e.flags & (FLAG.sidewalk | FLAG.crosswalk)); if (e.cls > 7 && e.cls !== 9 && !lane || e.flags & 2 || e.len < 4 || lane && urbanAt(this.maps, e.pts[0], e.pts[2]) < .3) continue; const main = e.cls <= 4, step = main ? 30 : 27, side0 = e.width / 2 + (main ? .7 : .45), u = urbanAt(this.maps, e.pts[0], e.pts[2]); if (!main && u < .02 && e.cls > 6) continue;
      const n = Math.max(1, Math.round(e.len / step));
      for (let i = 0; i < n; i++) {
        for (const s of [1, -1]) {
          const q = this.r.at(e, (i + .5) / n * e.len, side0 * s), bridge = e.flags & 1; if (near(q.x, q.z, 19)) break;
          if (!bridge) { if (W.shore(q.x, q.z) < .6 || W.buildingAt(q.x, q.z) >= 0) continue; const o = this.r.nearest(q.x, q.z, 8, v => v.cls <= 8 && v !== e && !(v.flags & 3)); if (o && o.dist < o.edge.width / 2 + .3) continue; }
          const o = old(q.x, q.z) && !main || e.cls >= 9; put({ x: q.x, y: bridge ? q.y : W.heightAt(q.x, q.z), z: q.z, dx: q.dz * s, dz: -q.dx * s, h: o ? 4.2 : main ? 8 : 6, style: o ? 0 : main ? 2 : 1, mapped: false }); break;
        }
      }
    }
  }
  tile(x0: number, z0: number, size: number, walls: boolean): TileData {
    const x1 = x0 + size, z1 = z0 + size, prims: Prim[] = [], out: TileData = { prims, marks: [], lamps: [], areas: [], walls: [] };
    for (const [g, es, rail] of [[this.rg, this.r.rail.edges, true], [this.eg, this.r.edges, false]] as const) for (const k of g.query(x0, z0, x1, z1)) {
      const e = es[k / 4096 | 0], i = (k % 4096) * 3, p = e.pts; if (size > 300 && e.cls >= 10 && e.cls <= 13 && e.width < 2.5) continue;
      if (rail && e.cls === 17) continue;
      const c = e.cls, chan = rail ? 2 : c <= 8 ? 0 : 1, type = rail ? (c === 16 ? 14 : 16) : this.typeOf(e);
      prims.push({ p: [p[i], p[i + 2], p[i + 3], p[i + 5]], w: e.width / 2 + (c === 16 ? .7 : 0), type, order: rail ? (c === 16 ? 0 : 58.7) : c <= 8 ? 60 - c : c === 12 ? 10 : c === 14 ? 11 : c === 10 ? (e.flags & FLAG.sidewalk ? 20 : 15) : c === 13 ? 25 : 30, chan, cls: c, walk: chan ? 0 : this.walkWidth(e), fillet: false });
    }
    for (const f of this.fil.query(x0, z0, x1, z1)) prims.push(f);
    prims.sort((a, b) => a.order - b.order);
    if (size < 600) for (const m of this.mk.query(x0, z0, x1, z1)) out.marks.push(m);
    for (const l of this.lg.query(x0, z0, x1, z1)) out.lamps.push(l);
    for (const q of this.areas) if (q.x0 < x1 && q.x1 > x0 && q.z0 < z1 && q.z1 > z0) {
      if (!q.tri) { const R = q.a.r.map(r => { const v: THREE.Vector2[] = []; for (let i = 0; i < r.length; i += 2) v.push(new THREE.Vector2(r[i], r[i + 1])); return v; }); try { const all = R.flat(), T = THREE.ShapeUtils.triangulateShape(R[0], R.slice(1)); q.tri = new Float32Array(T.length * 6); T.forEach((t, i) => t.forEach((v, j) => { q.tri![i * 6 + j * 2] = all[v].x; q.tri![i * 6 + j * 2 + 1] = all[v].y; })); } catch { q.tri = new Float32Array(0); } }
      out.areas.push({ tri: q.tri, type: q.type });
    }
    if (walls) { const m = size / 2; for (const b of this.w.buildingsNear(x0 + m, z0 + m, m)) { if (b.minHeight > 1 || b.style === 10) continue; for (const r of b.rings) for (let i = 0, n = r.length; i < n; i += 2) out.walls.push(r[i], r[i + 1], r[(i + 2) % n], r[(i + 3) % n]); } }
    return out;
  }
  /** Lamps within a box, for the lamp-post instancer. */
  lampsIn(x0: number, z0: number, x1: number, z1: number) { return this.lg.query(x0, z0, x1, z1); }
}
