/** Vector map rendered into cached canvas tiles, a small slice of work per frame. Look: a dark sea chart with depth contours along the real shoreline. */
import { SURF, type Building, type World } from '../core/world.ts';
import type { Edge, RoadGraph } from '../core/roads.ts';
export const LEVELS = [.5, 1, 2, 4, 8, 16], PX = 256;          // metres per pixel
export const C = { sea: [13, 38, 52], shallow: [31, 71, 86], line: [58, 108, 122], land: [44, 55, 58], green: [36, 58, 47], forest: [28, 49, 40], rock: [52, 60, 60], paved: [54, 65, 68], pitch: [44, 78, 56] };
const TINT: Record<number, number[]> = { [SURF.grass]: C.green, [SURF.garden]: [40, 58, 50], [SURF.pitch]: C.pitch, [SURF.forest]: C.forest, [SURF.scrub]: [33, 52, 44], [SURF.wetland]: [33, 54, 52], [SURF.rock]: C.rock, [SURF.sand]: [70, 72, 62], [SURF.paved]: C.paved, [SURF.cobble]: C.paved, [SURF.asphalt]: [50, 61, 64], [SURF.deck]: [66, 66, 58] };
interface Tile { cv: HTMLCanvasElement; done: boolean; used: number; job: Generator<void> | null; lvl: number }
const GC = 256, GN = 32, gc = (v: number) => Math.max(0, Math.min(GN - 1, Math.floor((v + 4096) / GC)));
const ROAD = (c: number) => c <= 1 ? [7, '#f0b545'] : c === 2 ? [6, '#e9c883'] : c <= 4 ? [5, '#d5dcd8'] : c <= 7 ? [4, '#a9b5b4'] : c === 8 ? [2.500, '#7d8b8c'] : c === 9 ? [3.500, '#8fa09f'] : c === 13 ? [1.500, '#b98f72'] : [1.200, '#6f8582'];
const RANK = (e: Edge) => (e.flags & 2 ? 0 : 100) + (e.level > 0 ? 40 : 0) + (30 - e.cls);

export class MapTiles {
  private tiles = new Map<string, Tile>(); private queue: string[] = []; private grid: Edge[][] = Array.from({ length: GN * GN }, () => []); private rails: Edge[][] = Array.from({ length: GN * GN }, () => []); private tick = 0;
  private w: World;
  constructor(w: World, r: RoadGraph) {
    this.w = w;
    for (const [net, g] of [[r.edges, this.grid], [r.rail.edges, this.rails]] as const) for (const e of net) { const s = new Set<number>(), p = e.pts; for (let i = 0; i < p.length; i += 3) s.add(gc(p[i + 2]) * GN + gc(p[i])); for (const k of s) g[k].push(e); }
  }
  /** Spend at most ms on unfinished tiles. Newest requests first. */
  pump(ms: number) {
    const end = performance.now() + ms;
    while (this.queue.length) { const k = this.queue[this.queue.length - 1], t = this.tiles.get(k); if (!t?.job) { this.queue.pop(); continue; } if (performance.now() >= end) return; if (t.job.next().done) { t.job = null; t.done = true; this.queue.pop(); } }
  }
  get busy() { return this.queue.length > 0; }
  private tile(l: number, x: number, z: number): Tile {
    const k = `${l}/${x}/${z}`; let t = this.tiles.get(k);
    if (!t) { const cv = document.createElement('canvas'); cv.width = cv.height = PX; t = { cv, done: false, used: 0, job: null, lvl: l }; t.job = this.paint(cv, LEVELS[l], x * PX * LEVELS[l], z * PX * LEVELS[l]); this.tiles.set(k, t); this.queue.push(k); if (this.tiles.size > 150) this.evict(); }
    t.used = this.tick; return t;
  }
  private evict() { const a = [...this.tiles].filter(([, t]) => t.lvl < 4 && t.used < this.tick).sort((p, q) => p[1].used - q[1].used); for (const [k] of a.slice(0, 40)) this.tiles.delete(k); }
  /** Draw the map centred on cx,cz (metres) at mpp metres per canvas pixel, rotated by rot, over a canvas area with half-diagonal R px. The context must be translated to the centre. */
  draw(g: CanvasRenderingContext2D, cx: number, cz: number, mpp: number, R: number) {
    this.tick++; let l = 0; while (l < LEVELS.length - 1 && LEVELS[l + 1] <= mpp * 1.150) l++;
    g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'medium'; let missing = false; const m = LEVELS[l], S = m * PX, r = R * mpp;
    for (let z = Math.floor((cz - r) / S); z <= Math.floor((cz + r) / S); z++) for (let x = Math.floor((cx - r) / S); x <= Math.floor((cx + r) / S); x++) {
      if (x * S >= 4096 || z * S >= 4096 || (x + 1) * S <= -4096 || (z + 1) * S <= -4096) continue; const t = this.tile(l, x, z), px = (x * S - cx) / mpp, pz = (z * S - cz) / mpp, d = S / mpp;
      if (t.done) { g.drawImage(t.cv, px, pz, d + .6, d + .6); continue; } missing = true;
      for (let q = l + 1; q < LEVELS.length; q++) { const Q = LEVELS[q] * PX, k = this.tiles.get(`${q}/${Math.floor(x * S / Q)}/${Math.floor(z * S / Q)}`); if (!k?.done) continue; k.used = this.tick; const f = S / Q * PX; g.drawImage(k.cv, (x * S / Q - Math.floor(x * S / Q)) * PX, (z * S / Q - Math.floor(z * S / Q)) * PX, f, f, px, pz, d + .6, d + .6); break; }
    }
    return !missing;
  }
  /** Prepare the coarse overview so zooming out never shows holes. */
  warm() { for (const l of [5, 4]) { const n = 4096 / (LEVELS[l] * PX); for (let z = -n; z < n; z++) for (let x = -n; x < n; x++) this.tile(l, x, z); } }

  private *paint(cv: HTMLCanvasElement, m: number, X: number, Z: number): Generator<void> {
    const g = cv.getContext('2d')!, w = this.w, S = PX * m, pad = Math.max(12, m * 6);
    // land: surface colour + hill shade at 2 m or coarser, smoothed up
    const q = Math.max(2, m), n = Math.ceil(S / q) + 2, lo = document.createElement('canvas'); lo.width = lo.height = n; const lg = lo.getContext('2d')!, im = lg.createImageData(n, n), d = im.data;
    for (let j = 0, k = 0; j < n; j++) { for (let i = 0; i < n; i++, k += 4) { const x = X + (i - .5) * q, z = Z + (j - .5) * q, c = TINT[w.surfaceAt(x, z)] ?? C.land, e = Math.max(4, q), dx = w.heightAt(x - e, z) - w.heightAt(x + e, z), dz = w.heightAt(x, z - e) - w.heightAt(x, z + e), s = 1 + Math.max(-.38, Math.min(.5, (dx * -.75 + dz * -.75) / (2 * e) * .85)); d[k] = c[0] * s; d[k + 1] = c[1] * s; d[k + 2] = c[2] * s; d[k + 3] = 255; } if (j % 24 === 23) yield; }
    lg.putImageData(im, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(lo, -q / m, -q / m, n * q / m, n * q / m); yield;
    // water from the signed distance field, with contour lines 8, 16 and 24 m off the shore
    const wi = document.createElement('canvas'); wi.width = wi.height = PX; const wg = wi.getContext('2d')!, wm = wg.createImageData(PX, PX), o = wm.data; let any = false;
    for (let j = 0, k = 0; j < PX; j++) {
      for (let i = 0; i < PX; i++, k += 4) {
        const s = -w.shore(X + (i + .5) * m, Z + (j + .5) * m); if (s < -m) continue; any = true; const t = Math.min(1, Math.max(0, s / 30)); let r = C.shallow[0] + (C.sea[0] - C.shallow[0]) * t, gg = C.shallow[1] + (C.sea[1] - C.shallow[1]) * t, b = C.shallow[2] + (C.sea[2] - C.shallow[2]) * t;
        if (m <= 2) { const f = Math.abs(s - Math.round(s / 9) * 9) / m, a = s > 5 && s < 29 ? Math.max(0, 1 - f) * .45 : s < 1.5 * m ? .6 : 0; r += (C.line[0] - r) * a; gg += (C.line[1] - gg) * a; b += (C.line[2] - b) * a; }
        o[k] = r; o[k + 1] = gg; o[k + 2] = b; o[k + 3] = 255 * Math.max(0, Math.min(1, s / m + .5));
      }
      if (j % 32 === 31) yield;
    }
    if (any) { wg.putImageData(wm, 0, 0); g.drawImage(wi, 0, 0); } yield;
    const P = (x: number) => (x - X) / m, Q = (z: number) => (z - Z) / m;
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
    const collect = (G: Edge[][]) => { const s = new Set<Edge>(); for (let cz = gc(Z - 300); cz <= gc(Z + S + 300); cz++) for (let cx = gc(X - 300); cx <= gc(X + S + 300); cx++) for (const e of G[cz * GN + cx]) s.add(e); return [...s]; };
    const line = (e: Edge) => { const p = e.pts; g.moveTo(P(p[0]), Q(p[2])); for (let i = 3; i < p.length; i += 3) g.lineTo(P(p[i]), Q(p[i + 2])); };
    if (m <= 4) {
      const bs: Building[] = w.buildingsNear(X + S / 2, Z + S / 2, S / 2 + pad).filter(b => b.maxX > X && b.minX < X + S && b.maxZ > Z && b.minZ < Z + S && b.style !== 10); let k = 0;
      for (const named of [false, true]) { g.beginPath(); for (const b of bs) { if (!!b.name !== named) continue; for (const r of b.rings) { g.moveTo(P(r[0]), Q(r[1])); for (let i = 2; i < r.length; i += 2) g.lineTo(P(r[i]), Q(r[i + 1])); g.closePath(); } if (++k % 400 === 0) { g.fillStyle = named ? '#7c8580' : '#5b6c72'; g.fill('evenodd'); g.beginPath(); yield; } } g.fillStyle = named ? '#7c8580' : '#5b6c72'; g.fill('evenodd'); if (m <= .5) { g.strokeStyle = 'rgba(12,23,28,.55)'; g.lineWidth = 1; g.stroke(); } }
      yield;
    }
    const minCls = m >= 16 ? 3 : m >= 8 ? 4 : m >= 4 ? 7 : m >= 2 ? 10 : 14, roads = collect(this.grid).filter(e => e.cls <= minCls && (m < 2 || e.cls < 11 || e.cls === 11)).sort((a, b) => RANK(a) - RANK(b)); yield;
    const wid = (e: Edge) => { const [c] = ROAD(e.cls); return Math.max((e.cls <= 7 ? e.width : c as number * .8) / m, (c as number) * (m <= 1 ? .42 : m <= 2 ? .4 : m <= 4 ? .34 : .28)); };
    let i = 0; const groups = new Map<string, Edge[]>(); for (const e of roads) { const k = `${RANK(e) >= 100 ? e.level > 0 ? 2 : 1 : 0}|${30 - e.cls}|${Math.round(wid(e) * 2)}`; let a = groups.get(k); if (!a) groups.set(k, a = []); a.push(e); }
    const order = [...groups].sort((a, b) => { const [p, q] = [a[0].split('|').map(Number), b[0].split('|').map(Number)]; return p[0] - q[0] || p[1] - q[1]; });
    for (const layer of [0, 1, 2]) {
      const gs = order.filter(([k]) => +k[0] === layer); if (layer === 0) { g.globalAlpha = .45; g.setLineDash([5, 5]); g.lineCap = 'butt'; } else { g.globalAlpha = 1; g.setLineDash([]); g.lineCap = 'round'; }
      if (layer && m <= 4) for (const [, a] of gs) { if (a[0].cls > 9) continue; g.beginPath(); a.forEach(line); g.strokeStyle = layer === 2 ? '#0c171c' : 'rgba(12,23,28,.6)'; g.lineWidth = wid(a[0]) + (layer === 2 ? 3 : 2); g.stroke(); if (++i % 6 === 0) yield; }
      for (const [, a] of gs) { g.beginPath(); a.forEach(line); g.strokeStyle = ROAD(a[0].cls)[1] as string; g.lineWidth = wid(a[0]); g.stroke(); if (++i % 6 === 0) yield; }
    }
    g.globalAlpha = 1; g.setLineDash([]); yield;
    for (const e of collect(this.rails)) { const tram = e.cls === 15 || e.cls === 18, fun = e.cls === 17; g.globalAlpha = e.flags & 2 ? .35 : 1; g.beginPath(); line(e); g.lineCap = 'butt'; g.lineWidth = Math.max(1.200, 2.200 / m); g.strokeStyle = fun ? '#e5a52f' : tram ? '#e0694c' : '#0c171c'; g.stroke(); if (!tram && !fun && m <= 4) { g.setLineDash([4, 4]); g.lineWidth = Math.max(.6, 1 / m); g.strokeStyle = '#b9c5c5'; g.stroke(); g.setLineDash([]); } }
    g.restore();
  }
}
