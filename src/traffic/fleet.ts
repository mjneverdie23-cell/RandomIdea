/** Puts the traffic simulation and the parked cars into the game world. */
import type { Ctx, Vehicle } from '../core/types.ts';
import type { Bodies } from './bodies.ts';
import { RoadSim, type Agent, type CarKind, type Host } from './cars.ts';
import type { LaneNet } from './lanes.ts';
import { CELL, type ParkedField, type Slot } from './parked.ts';
import { pick } from './util.ts';

/** What drives in Bergen: half the cars are electric, many estates and small SUVs. */
const MIX: [id: string, weight: number, parked: number][] = [['ev', 30, 26], ['estate', 15, 18], ['suv', 14, 14], ['hatchback', 13, 20], ['sedan', 7, 9], ['taxi', 7, 1], ['van', 6, 5], ['delivery', 4, 2], ['truck', 3, 0], ['motorcycle', 0, 2], ['bus', 1, 0]];
/** Share of full traffic for each hour. */
const HOURS = [.22, .15, .12, .1, .14, .3, .65, 1, 1, .85, .8, .85, .9, .9, .95, 1.05, 1.1, 1, .85, .75, .65, .55, .45, .32];
export class CarFleet {
  name = 'cars'; sim: RoadSim; /** another player's traffic is on screen */ quiet = false; private b: Bodies; private field: ParkedField; private left: Vehicle[] = []; private standing = new Map<number, { v: Vehicle; slot: Slot }>(); private gone = new Set<number>(); private streamT = 0; private wish: Slot[] = [];
  constructor(ctx: Ctx, bodies: Bodies, net: LaneNet, field: ParkedField) {
    this.b = bodies; this.field = field;
    const host: Host = { spawn: (k, x, y, z, h) => bodies.spawn(k.id, x, y, z, h) as any, remove: b => bodies.remove(b as any), taken: b => { const v = b as unknown as Vehicle; return v.mode !== 'kinematic' || v.driver === 'player' || !bodies.exists(v); } };
    this.sim = new RoadSim(net, host, ctx.world); this.sim.kinds = MIX.filter(m => m[1] && (!bodies.real || ctx.vehicles.specs.has(m[0]))).map(([id, weight]): CarKind => { const s = bodies.spec(id), big = s.size[2] > 7.5; return { id, weight, w: s.size[0], l: s.size[2], wb: s.wheelbase, big, bus: id === 'bus', accel: big ? 1.35 : id === 'ev' ? 2.8 : 2.2 }; });
    this.sim.onTaken = a => this.abandon(a.body as any); 
    ctx.bus.on('vehicle:crash', e => { const a: Agent | undefined = e.vehicle.userData.agent; if (a) { if (e.impulse > 7) { e.vehicle.mode = 'dynamic'; } else { a.held = Math.max(a.held, 3); a.horn = .7; } } this.sim.frighten(e.x, e.z, 18, 2); });
    ctx.bus.on('crime', e => { if (e.type === 'assault' || e.type === 'explosion' || e.type === 'hit-ped') this.sim.frighten(e.x, e.z, 45, 9); });
  }
  /** Everything on the road except standing parked cars. */
  moving(): Vehicle[] { return [...this.sim.agents.map(a => a.body as unknown as Vehicle), ...this.left.filter(v => this.b.exists(v))]; }
  /** Stolen or wrecked: hazard lights on, and it stays until nobody is near. */
  private abandon(v: Vehicle) { if (!this.b.exists(v)) return; delete v.userData.agent; if (v.driver === 'ai') { v.driver = 'none'; v.blinker = 2; v.controls.throttle = 0; v.controls.brake = 1; v.controls.handbrake = true; } v.controls.horn = false; this.left.push(v); }
  update(dt: number, ctx: Ctx) {
    const s = this.sim, P = ctx.player.pos, d = ctx.settings.density * +(ctx.params.get('cars') ?? 1); s.others = this.b.obstacles; s.target = Math.round(45 * d * HOURS[Math.floor(ctx.state.hour) % 24]); s.buses = Math.round(s.target / 9); if (this.quiet) s.clear(); else s.update(dt, { x: P.x, z: P.z, sees: this.b.sees });
    for (const a of s.agents) if ((a.body as unknown as Vehicle).controls.brake > .5) { a.held = .6; (a.body as unknown as Vehicle).controls.brake = 0; }
    const night = ctx.env.uniforms.uNight.value > .25 || ctx.state.weather !== 'clear'; for (const a of s.agents) (a.body as unknown as Vehicle).lights = night;
    if ((this.streamT -= dt) <= 0) { this.streamT = .25; this.stream(ctx); this.sweep(ctx); }
  }
  private sweep(ctx: Ctx) {
    const P = ctx.player.pos; for (let i = this.left.length - 1; i >= 0; i--) { const v = this.left[i]; if (!this.b.exists(v)) { this.left.splice(i, 1); continue; } if (ctx.player.vehicle === v || v.driver === 'player') continue; const d = Math.hypot(v.pos.x - P.x, v.pos.z - P.z); if (d > 260 || (d > 90 && this.left.length > 10 && !this.b.sees(v.pos.x, v.pos.y + 1, v.pos.z))) { this.left.splice(i, 1); this.b.remove(v); } }
  }
  /** Parked cars appear and disappear around the player, a few at a time. */
  private stream(ctx: Ctx) {
    const P = ctx.player.pos, R = 220, max = Math.round(100 * ctx.settings.density), W = this.wish; W.length = 0; const cx = Math.floor(P.x / CELL), cz = Math.floor(P.z / CELL);
    for (let z = cz - 3; z <= cz + 3; z++) for (let x = cx - 3; x <= cx + 3; x++) for (const s of this.field.cell(x, z)) if (!this.gone.has(s.key) && (s.x - P.x) ** 2 + (s.z - P.z) ** 2 < R * R) W.push(s);
    const far = (s: Slot) => (s.x - P.x) ** 2 + (s.z - P.z) ** 2; W.sort((a, b) => far(a) - far(b)); const lim = W.length > max ? far(W[max]) : 1e9, first = this.standing.size === 0;
    for (const [k, q] of this.standing) { const v = q.v; if (!this.b.exists(v) || v.mode !== 'parked' || v.driver !== 'none') { this.standing.delete(k); this.gone.add(k); if (this.b.exists(v)) this.left.push(v); continue; } const d = far(q.slot); if (d > (R + 30) ** 2 || d > lim * 1.35) { this.standing.delete(k); this.b.remove(v); } }
    let n = first ? 999 : 12; for (let i = 0; i < W.length && i < max && n > 0; i++) { const s = W[i]; if (this.standing.has(s.key)) continue; if (!first && far(s) < 90 * 90 && this.b.sees(s.x, s.y + 1, s.z) && far(s) > 30 * 30 && this.streamT < 0) continue; if (!this.sim.free(s.x, s.z, 3)) continue; n--; this.park(ctx, s); }
    if (this.gone.size > 400) this.gone.clear();
  }
  private park(ctx: Ctx, s: Slot) {
    const list = MIX.filter(m => m[2] && (!this.b.real || ctx.vehicles.specs.has(m[0]))), id = pick(list, m => m[2], s.pickA)[0], spec = this.b.spec(id), colors = spec.colors, v = this.b.spawn(id, s.x, s.y, s.z, s.heading, { mode: 'parked', driver: 'none', color: colors ? colors[Math.floor(s.pickB * colors.length)] : undefined });
    const h = spec.wheelbase / 2, sx = Math.sin(s.heading), sz = -Math.cos(s.heading), W = ctx.world, f = W.heightAt(s.x + sx * h, s.z + sz * h), r = W.heightAt(s.x - sx * h, s.z - sz * h), a = W.heightAt(s.x - sz * .8, s.z + sx * .8), b = W.heightAt(s.x + sz * .8, s.z - sx * .8); v.pos.y = (f + r) / 2; v.pitch = Math.atan2(f - r, spec.wheelbase); v.roll = -Math.atan2(a - b, 1.6); v.speed = 0; v.lights = false; this.standing.set(s.key, { v, slot: s });
  }
}
