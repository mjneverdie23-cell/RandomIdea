/** Bybanen: trams on the stitched tracks. Pure logic; the view reads module positions from here. */
import type { Crossing, Obstacle } from './cars.ts';
import { Poly, clamp } from './util.ts';
export interface RouteData { id: string; kind: string; line: string; dir: number; p: number[]; stops: [string, number][]; tun: [number, number][]; /** berth heading at the start and at the end */ h?: number; h2?: number }
export interface StopAt { name: string; /** where the front of the tram halts */ s: number; /** platform middle */ mid: number }
export interface TramRoute { data: RouteData; path: Poly; /** speed limit every 4 m */ vmax: Float32Array; stops: StopAt[]; crossings: { s: number; c: Crossing }[]; end: string; next: number }
export const MODULES = [7, 6.2, 6.2, 6.2, 6.2, 6.2, 7], GAP = .35, LENGTH = MODULES.reduce((a, b) => a + b + GAP, -GAP);
/** Middle of each module behind the front. */
export const OFFSETS = MODULES.map((l, i) => MODULES.slice(0, i).reduce((a, b) => a + b + GAP, 0) + l / 2);
export interface Tram { id: number; route: number; s: number; v: number; acc: number; /** next stop index */ stop: number; dwell: number; doors: boolean; bell: number; wait: number; waiting: boolean; blocked: Obstacle | null; hot: boolean }
const BRAKE = 1.25;
export function makeRoute(d: RouteData, next: number, city: (x: number, z: number) => number, mids: (name: string, x: number, z: number) => [number, number] | null): TramRoute {
  const path = new Poly(Float64Array.from(d.p)), n = Math.ceil(path.len / 4) + 2, vmax = new Float32Array(n), a = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 }, b = { ...a };
  for (let i = 0; i < n; i++) { const s = i * 4; path.at(clamp(s - 7, 0, path.len), a); path.at(clamp(s + 7, 0, path.len), b); const k = Math.abs(Math.asin(clamp(a.dx * b.dz - a.dz * b.dx, -1, 1))) / 14, p = path.at(clamp(s, 0, path.len)); vmax[i] = Math.max(3.6, Math.min(city(p.x, p.z), Math.sqrt(1.05 / Math.max(k, 1e-4)))); }
  for (let i = 1; i < n; i++) vmax[i] = Math.min(vmax[i], Math.sqrt(vmax[i - 1] ** 2 + 2 * 1.1 * 4)); for (let i = n - 2; i >= 0; i--) vmax[i] = Math.min(vmax[i], Math.sqrt(vmax[i + 1] ** 2 + 2 * BRAKE * 4));
  const stops = d.stops.map(([name, s]): StopAt => { const p = path.at(s), q = mids(name, p.x, p.z); let mid = s; if (q) { const r = path.project(q[0], q[1], s - 60, s + 60); if (r.d < 9) mid = r.s; } return { name, mid, s: clamp(mid + LENGTH / 2, LENGTH + .5, path.len - .8) }; });
  return { data: d, path, vmax, stops, crossings: [], end: stops[stops.length - 1].name, next };
}
export class TramSim {
  routes: TramRoute[]; trams: Tram[] = []; /** things on the track near the player */ obstacles: Obstacle[] = []; onStop: (t: Tram, s: StopAt) => void = () => {}; onStart: (t: Tram) => void = () => {}; onBell: (t: Tram) => void = () => {};
  view = { x: 0, z: 0 }; private tick = 0; private P = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 };
  constructor(routes: TramRoute[], perLine: number[]) {
    this.routes = routes; let id = 0;
    // spread the trams evenly in time over the round trip of each line
    for (let r = 0; r < routes.length; r += 2) { const n = perLine[r / 2], total = this.minutes(r) + this.minutes(r + 1); for (let k = 0; k < n; k++) { let t = (k + .35) / n * total, q = r; if (t > this.minutes(r)) { t -= this.minutes(r); q = r + 1; } this.trams.push(this.place(id++, q, t)); } }
  }
  private minutes(r: number) { const R = this.routes[r]; let t = 0; for (let i = 0; i < R.vmax.length; i++) t += 4 / R.vmax[i]; return t + R.stops.length * 32; }
  private place(id: number, r: number, t: number): Tram { const R = this.routes[r]; let s = LENGTH + 1; for (let i = Math.ceil(s / 4); i < R.vmax.length && t > 0; i++) { t -= 4 / R.vmax[i]; s = i * 4; for (const q of R.stops) if (q.s >= s - 4 && q.s < s) t -= 32; } s = Math.min(s, R.path.len - 2); const T: Tram = { id, route: r, s, v: 0, acc: 0, stop: 0, dwell: 0, doors: false, bell: 0, wait: 0, waiting: false, blocked: null, hot: false }; T.stop = this.nextStop(T); return T; }
  private nextStop(t: Tram) { const i = this.routes[t.route].stops.findIndex(q => q.s > t.s + .5); return i < 0 ? this.routes[t.route].stops.length : i; }
  /** Module centres and headings: every module hangs between two points of the track. */
  module(t: Tram, i: number, out: { x: number; y: number; z: number; heading: number; pitch: number }) {
    const p = this.routes[t.route].path, c = t.s - OFFSETS[i], h = MODULES[i] / 2 - .4, a = this.P; p.at(c + h, a); const x = a.x, y = a.y, z = a.z; p.at(c - h, a); out.x = (x + a.x) / 2; out.y = (y + a.y) / 2; out.z = (z + a.z) / 2; out.heading = Math.atan2(x - a.x, a.z - z); out.pitch = Math.atan2(y - a.y, 2 * h); return out;
  }
  private M = { x: 0, y: 0, z: 0, heading: 0, pitch: 0 };
  /** Metres to another tram or an obstacle on the track ahead. */
  private ahead(t: Tram, reach: number): number {
    const R = this.routes[t.route], P = this.P; t.blocked = null; let gap = 1e9; const front = R.path.at(t.s, { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 });
    for (const o of this.trams) {
      if (o === t) continue; const q = this.module(o, 3, this.M); if (Math.hypot(q.x - front.x, q.z - front.z) > reach + 32) continue; if (o.waiting && o.v < .1 && o.id > t.id && t.waiting) continue;
      for (let i = 0; i < 7; i++) { const m = this.module(o, i, this.M), r = R.path.project(m.x, m.z, t.s, t.s + reach + 6); if (r.d < 2.2 && r.s > t.s + .1 && Math.abs(R.path.at(r.s, P).y - m.y) < 3) gap = Math.min(gap, r.s - t.s - MODULES[i] / 2 - 2); }
    }
    if (Math.hypot(front.x - this.view.x, front.z - this.view.z) < 330) for (const o of this.obstacles) {
      const dx = o.x - front.x, dz = o.z - front.z; if (dx * dx + dz * dz > (reach + 10) ** 2 || dx * front.dx + dz * front.dz < -6) continue; const r = R.path.project(o.x, o.z, t.s, t.s + reach); if (r.d > 1.35 + Math.hypot(o.hw, o.hl) || r.s <= t.s + .05) continue; const p = R.path.at(r.s, P); if (Math.abs(p.y - o.y) > 3) continue;
      const c = Math.abs(p.dx * o.sin - p.dz * o.cos), side = o.hw * c + o.hl * (1 - c) + (o.person ? .1 : 0); if (r.d > 1.4 + side) continue; const g = r.s - t.s - (o.hl * c + o.hw * (1 - c)) - (o.person ? 2 : 2.5); if (g < gap) { gap = g; t.blocked = o; }
    }
    return gap;
  }
  update(dt: number) {
    this.tick++; for (const t of this.trams) {
      const R = this.routes[t.route]; t.bell -= dt;
      if (t.dwell > 0) { t.dwell -= dt; t.v = 0; t.acc = 0; t.waiting = false; if (t.dwell < 1.6) t.doors = false; if (t.dwell <= 0) { t.stop++; if (t.stop >= R.stops.length) this.turn(t); this.onStart(t); } continue; }
      if (t.stop >= R.stops.length && t.s > R.path.len - 1.2) { this.turn(t); continue; }
      const q = R.stops[t.stop], lim = R.vmax[clamp(Math.floor(t.s / 4), 0, R.vmax.length - 1)]; let want = Math.min(lim, R.vmax[clamp(Math.floor(t.s / 4) + 1, 0, R.vmax.length - 1)] + .3);
      for (let i = 0, s = t.s - LENGTH; i < 4; i++, s += LENGTH / 4) want = Math.min(want, R.vmax[clamp(Math.floor(s / 4), 0, R.vmax.length - 1)] + 1);      // the tail is still in the bend
      if (q) want = Math.min(want, Math.sqrt(2 * BRAKE * Math.max(0, q.s - t.s) + .02));
      if ((this.tick + t.id) % 6 === 0) { const g = this.ahead(t, t.v * t.v / (2 * BRAKE) + 26); t.wait = g; }
      t.waiting = false; if (t.wait < 1e8) { t.wait -= t.v * dt; const w = Math.sqrt(2 * BRAKE * Math.max(0, t.wait)); if (w < want) { want = w; t.waiting = true; if (t.blocked && t.bell <= 0 && t.wait < 22) { t.bell = 2.6; this.onBell(t); } } }
      const a = clamp((want - t.v) * 2.5, t.wait < 4 ? -3.4 : -1.7, 1.05); t.acc = a; t.v = Math.max(0, t.v + a * dt); t.s += t.v * dt;
      if (q && q.s - t.s < .35 && t.v < .8) { t.v = 0; t.s = Math.min(t.s, q.s); const last = t.stop === R.stops.length - 1; t.dwell = last ? 24 : 17 + (t.id * 7 % 5); t.doors = true; this.onStop(t, q); }
      if (t.s > R.path.len - .5) t.s = R.path.len - .5;
    }
    if (this.tick % 5 === 0) this.close();
  }
  /** At the end of the line the driver changes cab: same place, other direction. */
  private turn(t: Tram) {
    const R = this.routes[t.route], n = this.routes[R.next], a = R.path.at(Math.max(0, t.s - LENGTH)), r = n.path.project(a.x, a.z, 0, LENGTH + 90); t.route = R.next;
    t.s = r.d < 2.5 ? Math.max(r.s, LENGTH) : LENGTH + .5; t.v = 0; t.stop = this.nextStop(t); t.wait = 1e9; if (r.d < 2.5 && n.stops[0] && Math.abs(n.stops[0].s - t.s) < 12) t.stop = Math.max(1, t.stop); if (r.d >= 2.5) t.dwell = 0;
  }
  private near = new Set<Crossing>();
  private close() {
    const N = this.near; N.clear(); for (const t of this.trams) { const R = this.routes[t.route], q = R.stops[t.stop], stand = t.dwell > 3.5; for (const c of R.crossings) { const d = c.s - t.s; if (d < -LENGTH - 5) continue; if (d > 75) break; if (d > 3 && (stand || q && q.s < c.s - 2 && q.s - t.s > 1 && d > 34)) continue; N.add(c.c); } }
    for (const R of this.routes) for (const c of R.crossings) c.c.closed = N.has(c.c);
  }
}
