/** Main line: trains that arrive from the Ulriken tunnel, wait at Bergen station and leave again, plus rolling stock standing in the yard. */
import type { Ctx, TransitStop, Vehicle } from '../core/types.ts';
import type { Bodies } from './bodies.ts';
import type { Obstacle } from './cars.ts';
import type { Platforms } from './platforms.ts';
import { RAIL_TOP } from './railview.ts';
import type { Rides } from './rides.ts';
import type { RouteData } from './tram.ts';
import { Poly, clamp, hash } from './util.ts';
interface Unit { id: string; l: number; wb: number }
interface Train { k: number; units: Unit[]; total: number; in: RouteData & { path: Poly }; out: RouteData & { path: Poly }; state: 'away' | 'in' | 'wait' | 'out'; t: number; s: number; v: number; cars: Vehicle[] | null }
const GAP = .5;
export class Trains {
  name = 'trains'; trains: Train[] = []; private b: Bodies; private yard: { x: number; y: number; z: number; h: number; pitch: number; id: string; v: Vehicle | null }[] = []; private A = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 }; private tick = 0; private boxes: Obstacle[] = [];
  constructor(ctx: Ctx, bodies: Bodies, routes: RouteData[], rides: Rides, plats: Platforms) {
    this.b = bodies; const unit = (id: string): Unit => { const s = bodies.spec(id); return { id, l: s.size[2], wb: Math.min(s.wheelbase, s.size[2] - 3) }; }, E = unit('train_emu'), L = unit('train_loco'), C = unit('train_coach'), sets = [[E, E, E, E], [L, C, C, C, C, L], [E, E, E], [E, E, E, E]];
    for (let k = 0; k < 4; k++) { const a = routes.find(r => r.id === `train${k + 1}b`), b = routes.find(r => r.id === `train${k + 1}a`); if (!a || !b) continue; const units = sets[k], total = units.reduce((s, u) => s + u.l + GAP, -GAP); this.trains.push({ k, units, total, in: { ...a, path: new Poly(Float64Array.from(a.p)) }, out: { ...b, path: new Poly(Float64Array.from(b.p)) }, state: k < 2 ? 'wait' : 'away', t: [35, 160, 75, 230][k], s: 0, v: 0, cars: null }); }
    for (const t of this.trains) if (t.state === 'wait') t.s = t.total + 6;
    const plan: string[][] = [['train_coach', 'train_coach', 'train_loco'], ['train_loco'], ['train_coach', 'train_coach', 'train_coach', 'train_coach'], ['train_emu', 'train_emu', 'train_emu'], ['train_coach', 'train_coach'], ['train_loco', 'train_loco'], ['train_emu', 'train_emu'], ['train_coach', 'train_coach', 'train_coach'], ['train_loco', 'train_coach']];
    routes.filter(r => r.kind === 'yard').forEach((r, i) => { const p = new Poly(Float64Array.from(r.p)); let s = 8 + hash(i, 61) * 30; for (const id of plan[i % plan.length]) { const u = unit(id); if (s + u.l > p.len - 40) break; const q = this.pose(p, s + u.l / 2, u.wb / 2); this.yard.push({ ...q, id, v: null }); s += u.l + GAP; } });
    const p = this.trains[0]?.in.path.at(this.trains[0].in.path.len - 40); if (p) { const st: TransitStop = { id: 'train-bergen', name: 'Bergen stasjon', kind: 'train', x: p.x, y: p.y, z: p.z }; ctx.traffic.stops.push(st); } const o = this.trains[0]?.out; if (o) { const pts: [number, number][] = []; for (let i = 0; i < o.p.length; i += 3) pts.push([o.p[i], o.p[i + 2]]); ctx.traffic.lines.push({ id: 'bergensbanen', name: 'Main line', kind: 'train', color: '#3b3f45', pts }); }
    const halls = plats.mids.filter(m => m[0] > 490 && m[0] < 720 && m[1] > 300 && m[1] < 460); for (const m of halls) plats.slab(m[2], .5);
    const home = ctx.traffic.stops.find(q => q.id === 'train-bergen'); if (home) for (const t of this.trains) rides.list.push({ id: `train-${t.k}`, label: 'the train through Ulriken', cars: () => t.cars ?? [], at: () => t.state === 'wait' && t.t > 2 ? home : null, next: () => t.state === 'in' ? 'Bergen stasjon' : t.state === 'out' ? 'Ulriken tunnel, then back to Bergen' : null, reach: 3.6, far: 260, exit: v => this.leave(ctx, v) });
  }
  /** Step out onto the nearest platform, or beside the track where there is none. */
  private leave(ctx: Ctx, v: Vehicle) { const W = ctx.world, sx = Math.sin(v.heading), sz = -Math.cos(v.heading); for (const f of [0, 4, -4, 8, -8]) for (const o of [2.4, -2.4, 3, -3, 3.8, -3.8]) { const x = v.pos.x + sx * f - sz * o, z = v.pos.z + sz * f + sx * o, g = W.groundAt(x, z, v.pos.y + 1); if (g.deck === 'bridge') return { x, y: g.y + .05, z, heading: v.heading + (o > 0 ? 1 : -1) * Math.PI / 2 }; } const x = v.pos.x - sz * 2.6, z = v.pos.z + sx * 2.6; return { x, y: W.heightAt(x, z), z, heading: v.heading + Math.PI / 2 }; }
  private pose(p: Poly, c: number, h: number) { const a = p.at(c + h, this.A), x = a.x, y = a.y, z = a.z, b = p.at(c - h, this.A); return { x: (x + b.x) / 2, y: (y + b.y) / 2, z: (z + b.z) / 2, h: Math.atan2(x - b.x, b.z - z), pitch: Math.atan2(y - b.y, 2 * h) }; }
  /** Only one train at a time between the station throat and the tunnel. */
  private get busy() { return this.trains.some(t => t.state === 'in' || t.state === 'out'); }
  private limit(p: Poly, s: number): number { const a = p.at(clamp(s - 12, 0, p.len), this.A), dx = a.dx, dz = a.dz, b = p.at(clamp(s + 12, 0, p.len), this.A), k = Math.abs(Math.asin(clamp(dx * b.dz - dz * b.dx, -1, 1))) / 24; return Math.min(19, Math.sqrt(.7 / Math.max(k, 1e-4))); }
  update(dt: number, ctx: Ctx) {
    const P = ctx.player.pos; this.tick++;
    for (const t of this.trains) {
      const run = t.state === 'in' ? t.in.path : t.out.path; t.t -= dt;
      if (t.state === 'away') { t.v = 0; if (t.t <= 0 && !this.busy) { t.state = 'in'; t.s = 420; t.v = 16; } else { this.drop(t); continue; } }
      else if (t.state === 'wait') { t.v = 0; if (t.t <= 0 && !this.busy) { t.state = 'out'; } }
      else {
        const end = t.state === 'in' ? run.len - 6 : run.len + 20, away = t.state === 'in' ? run.len - t.s : t.s; let want = Math.min(this.limit(run, t.s), this.limit(run, t.s - t.total / 2), away < 260 ? 8.5 : away < 520 ? 12.5 : 19); if (t.state === 'in') want = Math.min(want, Math.sqrt(2 * .55 * Math.max(0, end - t.s)) + .05);
        t.v = Math.max(0, t.v + clamp((want - t.v) * 1.2, -.75, .5) * dt); t.s += t.v * dt; if (t.state === 'in' && end - t.s < .3) { t.state = 'wait'; t.t = 95 + hash(this.tick, t.k) * 90; t.s = t.total + 6; t.v = 0; } else if (t.state === 'out' && t.s > run.len) { if (t.cars?.includes(ctx.player.vehicle!)) { t.state = 'in'; t.s = t.total + 4; continue; } t.state = 'away'; t.t = 80 + hash(this.tick, t.k, 2) * 160; this.drop(t); continue; }
      }
      // while waiting the train stands on the outbound track geometry, which is the same rails
      const path = t.state === 'in' ? t.in.path : t.out.path, mid = path.at(clamp(t.s - t.total / 2, 0, path.len), this.A), d = Math.hypot(mid.x - P.x, mid.z - P.z); if (d > 1500 && !t.cars?.includes(ctx.player.vehicle!)) { this.drop(t); continue; }
      if (!t.cars) { if (d > 1350) continue; t.cars = t.units.map((u, i) => { const v = this.b.spawn(u.id, mid.x, mid.y, mid.z, 0, { locked: true, color: u.id === 'train_emu' ? [0xd9dcde, 0x9b1c22, 0xd9dcde, 0x2b5f8a][t.k] : 0xa91f24 }); v.userData.rail = true; v.userData.noEnter = true; void i; return v; }); }
      const flip = t.state !== 'in'; let c = t.s; for (let i = 0; i < t.cars.length; i++) { const j = flip ? t.cars.length - 1 - i : i, u = t.units[j], q = this.pose(path, c - u.l / 2, u.wb / 2), v = t.cars[j]; c -= u.l + GAP; const last = i === t.cars.length - 1, nose = last && (u.id === 'train_loco' || u.id === 'train_emu') && t.cars.length > 1 ? -1 : 1; v.pos.set(q.x, q.y + RAIL_TOP.ballast, q.z); v.heading = q.h + (nose < 0 ? Math.PI : 0); v.pitch = q.pitch * nose; v.roll = 0; v.speed = t.v * nose; v.vel.set(Math.sin(q.h) * t.v, 0, -Math.cos(q.h) * t.v); v.lights = true; v.braking = nose < 0; }
    }
    if (this.tick % 25 === 0 || this.tick < 3) for (const y of this.yard) { const d = Math.hypot(y.x - P.x, y.z - P.z); if (!y.v && d < 650) { y.v = this.b.spawn(y.id, y.x, y.y + RAIL_TOP.ballast, y.z, y.h, { locked: true, driver: 'none' }); y.v.userData.rail = true; y.v.userData.noEnter = true; y.v.pitch = y.pitch; y.v.lights = false; } else if (y.v && d > 720) { this.b.remove(y.v); y.v = null; } }
  }
  private drop(t: Train) { if (t.cars) { for (const v of t.cars) this.b.remove(v); t.cars = null; } }
}
