/** Bybanen in the game: tracks, platforms, tram cars near the player, boarding. */
import type { Ctx, TransitStop, Vehicle } from '../core/types.ts';
import type { Bodies } from './bodies.ts';
import type { CarFleet } from './fleet.ts';
import type { Obstacle } from './cars.ts';
import { findCrossings } from './crossings.ts';
import type { Platforms } from './platforms.ts';
import type { RailView } from './railview.ts';
import type { Rides } from './rides.ts';
import { LENGTH, MODULES, TramSim, makeRoute, type RouteData, type Tram } from './tram.ts';
const COLORS: Record<string, string> = { 1: '#d6402b', 2: '#1f7a4d' }, LIFT = .05;
export class Bybanen {
  name = 'bybanen'; sim: TramSim; private b: Bodies; private fleet: CarFleet | null; private cars = new Map<number, Vehicle[]>(); private pool: Obstacle[] = []; private stand = new Map<string, { x: number; y: number; z: number }>(); private M = { x: 0, y: 0, z: 0, heading: 0, pitch: 0 }; private stopOf = new Map<string, TransitStop>();
  constructor(ctx: Ctx, bodies: Bodies, fleet: CarFleet | null, routes: RouteData[], view: RailView, plats: Platforms, rides: Rides) {
    this.b = bodies; this.fleet = fleet; const R = routes.filter(r => r.kind === 'tram').map((r, i) => makeRoute(r, i ^ 1, (_x, z) => z < 700 ? 9.5 : z < 1500 ? 12.5 : 16.5, (_n, x, z) => plats.near(x, z)));
    const X = findCrossings(ctx.roads, R.map(r => r.path)); R.forEach((r, i) => { r.crossings = X.byPath[i]; }); if (fleet) fleet.sim.crossings = X.byEdge;
    this.sim = new TramSim(R, [Math.max(3, Math.round(7 * Math.min(1, ctx.settings.density + .2))), 6]); view.masts_(R.map(r => ({ path: r.path, tun: r.data.tun, h: 5.6, every: 34 })));
    const serve = new Map<string, Set<string>>(); for (const r of R) for (const s of r.stops) { let q = serve.get(s.name); if (!q) serve.set(s.name, q = new Set()); q.add(r.data.line); }
    for (const [i, r] of R.entries()) {
      for (const s of r.stops) { const tag = [...serve.get(s.name)!].sort().join(','), a = Math.max(1, s.s - LENGTH + 1), e = plats.add(s.name, tag, r.path, a, s.s + .5, .3); this.stand.set(`${i}:${s.name}`, e); if (!this.stopOf.has(s.name)) { const p = r.path.at(s.mid), q: TransitStop = { id: `tram-${this.stopOf.size}`, name: s.name, kind: 'tram', x: p.x, y: p.y, z: p.z }; this.stopOf.set(s.name, q); ctx.traffic.stops.push(q); } }
      if (!r.data.dir) { const pts: [number, number][] = [], p = r.data.p; for (let k = 0; k < p.length; k += 3) pts.push([p[k], p[k + 2]]); ctx.traffic.lines.push({ id: `bybanen-${r.data.line}`, name: `Bybanen ${r.data.line}: ${r.stops[0].name} - ${r.end}`, kind: 'tram', color: COLORS[r.data.line], pts }); }
    }
    this.sim.onStop = t => { const v = this.cars.get(t.id); if (v) ctx.audio.play('door_chime', { pos: v[3].pos, vol: .6 }); }; this.sim.onStart = t => { const v = this.cars.get(t.id); if (v) { v[0].controls.horn = true; t.hot = true; t.bell = Math.max(t.bell, .5); } }; this.sim.onBell = t => { const v = this.cars.get(t.id); if (v) v[0].controls.horn = true; };
    for (const t of this.sim.trams) rides.list.push({ id: `tram-${t.id}`, get label() { const q = R[t.route], r = t.stop >= q.stops.length - 1 ? R[q.next] : q; return `Bybanen ${r.data.line} to ${r.end}`; }, cars: () => this.cars.get(t.id) ?? [], at: () => t.doors ? this.stopOf.get(R[t.route].stops[t.stop]?.name ?? '') ?? null : null, next: () => { const q = R[t.route], i = t.stop + (t.dwell > 0 ? 1 : 0); return i < q.stops.length ? q.stops[i].name : R[q.next].stops[1]?.name ?? null; }, exit: v => { const e = this.stand.get(`${t.route}:${R[t.route].stops[t.stop]?.name}`), p = R[t.route].path.project(v.pos.x, v.pos.z), a = R[t.route].path.at(p.s), side = (e as any)?.side ?? 1; return { x: a.x - a.dz * side * 2.7, y: a.y + .35, z: a.z + a.dx * side * 2.7, heading: v.heading + side * Math.PI / 2 }; } });
    bodies.extra.push(() => this.boxes);
  }
  private boxes: Obstacle[] = []; private towed = new Map<number, number>();
  update(dt: number, ctx: Ctx) {
    const P = ctx.player.pos, S = this.sim; S.view.x = P.x; S.view.z = P.z; S.obstacles = this.b.others; if (this.fleet) for (const o of this.fleet.sim.boxes()) if (Math.hypot(o.x - P.x, o.z - P.z) < 330) S.obstacles.push(o);
    S.update(dt);
    // a wreck left on the rails is towed away once nobody looks
    for (const t of S.trams) { const k = t.blocked?.body as unknown as Vehicle | undefined; if (t.v < .1 && t.waiting && k && k.driver === 'none') { const w = (this.towed.get(t.id) ?? 0) + dt; this.towed.set(t.id, w); if (w > 20 && (w > 60 || !this.b.sees(k.pos.x, k.pos.y + 1, k.pos.z)) && ctx.player.vehicle !== k) { this.b.remove(k); this.towed.delete(t.id); } } else this.towed.delete(t.id); }
    this.boxes.length = 0; let n = 0;
    for (const t of S.trams) {
      const r = S.routes[t.route], p = r.path.at(t.s - LENGTH / 2), d = Math.hypot(p.x - P.x, p.z - P.z), out = p.x < -4090 || p.z > 4100; let v = this.cars.get(t.id);
      if (d > 520 || out) { if (v) { if (v.includes(ctx.player.vehicle!)) { this.place(t, v, ctx); continue; } for (const q of v) this.b.remove(q); this.cars.delete(t.id); } continue; }
      if (!v && d < 460) { v = MODULES.map((_, i) => { const m = S.module(t, i, this.M), q = this.b.spawn(i === 0 ? 'tram_front' : i === MODULES.length - 1 ? 'tram_rear' : 'tram_mid', m.x, m.y + LIFT, m.z, m.heading, { locked: true, color: 0xe9edee }); q.userData.rail = true; q.userData.line = r.data.line; q.userData.destination = r.end; q.lights = true; return q; }); this.cars.set(t.id, v); }
      if (!v) continue; this.place(t, v, ctx); if (d < 380) for (const q of v) { const o = this.pool[n++] ??= { x: 0, y: 0, z: 0, hw: 1.35, hl: 3.3, sin: 0, cos: 1, vx: 0, vz: 0, agent: null, person: false, body: null }; o.x = q.pos.x; o.y = q.pos.y; o.z = q.pos.z; o.hl = q.spec.size[2] / 2 + .2; o.sin = Math.sin(q.heading); o.cos = Math.cos(q.heading); o.vx = q.vel.x; o.vz = q.vel.z; o.body = q; this.boxes.push(o); }
    }
  }
  private place(t: Tram, v: Vehicle[], _ctx: Ctx) { const S = this.sim, line = S.routes[t.route]; for (let i = 0; i < v.length; i++) { const m = S.module(t, i, this.M), q = v[i]; q.pos.set(m.x, m.y + LIFT, m.z); q.heading = m.heading; q.pitch = m.pitch; q.roll = 0; q.speed = t.v; q.vel.set(Math.sin(m.heading) * t.v, 0, -Math.cos(m.heading) * t.v); q.braking = t.acc < -.4 || t.v < .05; q.userData.doors = t.doors; q.userData.destination = line.end; } if (t.bell < 2 && !t.hot) v[0].controls.horn = false; if (t.hot && t.bell <= 0) { t.hot = false; v[0].controls.horn = false; } }
}
