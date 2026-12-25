/** Vehicles shared between players. Every vehicle has one owner whose game moves it; the others only show it. Getting into it, or knocking it over, takes it over. */
import type { Ctx, Vehicle, VehicleKind } from '../core/types.ts';
import { beats, MAX_CARS, MAX_TRAFFIC, TRAFFIC, type Car, type Shared } from './proto.ts';
import { pose, Track } from './track.ts';

const KINDS = new Set<VehicleKind>(['car', 'van', 'bus', 'truck', 'motorcycle', 'escooter', 'bicycle', 'boat']), KEEP = 320;
interface Claim { v: Vehicle; id: string; epoch: number; /** performance.now() after which a parked scooter need not be mentioned */ until: number }
export interface Remote { v: Vehicle; id: string; epoch: number; peer: string; track: Track; car: Car }
interface Guest { v: Vehicle; id: string; peer: string; track: Track; s: Shared }
type When = (peer: string) => number | null;
export class Cars {
  mine: Claim[] = []; theirs = new Map<string, Remote>(); guests = new Map<string, Guest>(); me = ''; private ctx: Ctx; private known = new Map<string, number>(); private P = pose(); private tmp: Vehicle[] = [];
  constructor(ctx: Ctx) { this.ctx = ctx; ctx.bus.on('player:enter', e => { if (ctx.player.state === 'vehicle') this.claim(e.vehicle); }); }
  private get scooters() { return this.ctx.vehicles.scooters; }
  private static wash(v: Vehicle) { delete v.userData.net; v.userData.friend = v.userData.noEnter = v.userData.noRider = v.userData.invincible = false; if (v.owner === 'net') v.owner = ''; }

  /** This player now moves the vehicle. */
  claim(v: Vehicle, first = true) {
    const n = v.userData.net as { id: string } | undefined; let i = this.mine.findIndex(c => c.v === v), c = this.mine[i];
    if (!c) { const s = this.scooters?.of?.(v), id = n?.id ?? (s ? `s:${s.id}` : ''); c = { v, id, epoch: (id ? this.known.get(id) ?? 0 : 0) + 1, until: Infinity }; if (n) { this.theirs.delete(n.id); this.guests.delete(n.id); Cars.wash(v); } } else this.mine.splice(i, 1);
    if (c.id) this.known.set(c.id, c.epoch); this.mine.splice(first ? 0 : Math.min(1, this.mine.length), 0, c);
  }
  /** What to tell the others, own vehicle first. */
  pack(still: boolean): Car[] {
    const c = this.ctx, p = c.player, now = performance.now();
    this.mine = this.mine.filter(q => { if (!c.vehicles.all.has(q.v)) return false; if (p.vehicle === q.v) { q.until = Infinity; return true; } if (q.id.startsWith('s:')) { if (q.until === Infinity) q.until = now + 5000; return now < q.until; } return Math.hypot(q.v.pos.x - p.pos.x, q.v.pos.z - p.pos.z) < KEEP; }); this.mine.length = Math.min(this.mine.length, MAX_CARS);
    return this.mine.map(q => { const v = q.v, k = still ? 0 : 1; q.id ||= `${this.me}:${v.id}`; this.known.set(q.id, q.epoch); return { id: q.id, epoch: q.epoch, spec: v.spec.id, color: v.color, x: v.pos.x, y: v.pos.y, z: v.pos.z, h: v.heading, pitch: v.pitch, roll: v.roll, speed: v.speed * k, vx: v.vel.x * k, vz: v.vel.z * k, driven: v.driver === 'player', lights: v.lights, braking: v.braking, horn: v.controls.horn, siren: v.siren, wreck: !!(v as any).wreck, blinker: v.blinker, health: v.health }; });
  }
  private drop(v: Vehicle) { if (this.ctx.player.vehicle === v) this.ctx.player.exit(); this.ctx.vehicles.remove(v); }
  private spawn(spec: string, color: number, x: number, y: number, z: number, h: number, driven: boolean): Vehicle | null {
    const s = this.ctx.vehicles.specs.get(spec); if (!s || !KINDS.has(s.kind)) return null; return this.ctx.vehicles.spawn(spec, x, z, h, { mode: 'kinematic', driver: driven ? 'ai' : 'none', owner: 'net', color, y });
  }

  /** Vehicles another player moves, as told by them at time t (their clock, ms). */
  hear(peer: string, list: Car[], t: number) {
    for (const q of list) {
      const had = this.mine.find(c => c.id === q.id); if (had) { if (!beats(q.epoch, peer, had.epoch, this.me)) continue; this.mine.splice(this.mine.indexOf(had), 1); this.drop(had.v); }
      else if (this.me && q.id.startsWith(this.me + ':')) { const n = +q.id.slice(this.me.length + 1); for (const v of this.ctx.vehicles.all) if (v.id === n && !v.userData.net) { this.drop(v); break; } }      // someone took a car out of our traffic
      if (q.epoch < (this.known.get(q.id) ?? 0)) continue; this.known.set(q.id, q.epoch); let r = this.theirs.get(q.id); const spot = q.id.startsWith('s:') ? +q.id.slice(2) : -1;
      if (spot >= 0 && !q.driven) { if (r) { this.theirs.delete(q.id); this.drop(r.v); this.scooters?.put?.(spot, { x: q.x, y: q.y, z: q.z, heading: q.h }); } continue; }
      if (r && r.peer !== peer) { if (!beats(q.epoch, peer, r.epoch, r.peer)) continue; r.peer = peer; r.track.clear(); } if (r && r.v.spec.id !== q.spec) { this.theirs.delete(q.id); this.drop(r.v); r = undefined; }
      if (!r) {
        const g = this.guests.get(q.id), v = g?.v ?? this.spawn(q.spec, q.color, q.x, q.y, q.z, q.h, q.driven); if (!v) continue; this.guests.delete(q.id); if (spot >= 0) this.scooters?.away?.(spot); else if (!g) this.twin(v);
        r = { v, id: q.id, epoch: q.epoch, peer, track: new Track(), car: q }; if (q.wreck) { (v as any).wreck = true; v.userData.damage = 1; } this.theirs.set(q.id, r);
      }
      r.epoch = q.epoch; if (q.wreck && !r.car.wreck && !(r.v as any).wreck) { r.v.health = 0; (r.v as any).burn = .01; } r.car = q; r.track.push(t, { ...q, vy: 0 });
      r.v.userData.net = { id: q.id }; r.v.userData.noRider = r.v.userData.invincible = true;
    }
    for (const r of this.theirs.values()) if (r.peer === peer && !list.some(q => q.id === r.id)) this.lose(r);
  }
  private lose(r: Remote) { this.theirs.delete(r.id); if (r.id.startsWith('s:')) this.scooters?.put?.(+r.id.slice(2), { x: r.car.x, y: r.car.y, z: r.car.z, heading: r.car.h }); this.drop(r.v); }
  /** The parked car they drove away in still stands in our street: take it away. */
  private twin(v: Vehicle) { for (const o of this.ctx.vehicles.within(v.pos.x, v.pos.z, 3.5, this.tmp).slice()) if (o !== v && o.spec.id === v.spec.id && o.mode === 'parked' && o.driver === 'none' && !o.userData.net && !this.mine.some(c => c.v === o)) { this.ctx.vehicles.remove(o); break; } }
  /** Traffic run by the player who has been here longest; null when they do not share it. */
  hearTraffic(peer: string, list: Shared[] | null, t: number) {
    const seen = new Set<string>(); for (const s of list ?? []) {
      const id = `${peer}:${s.id}`; seen.add(id); if (this.known.has(id) || this.theirs.has(id) || this.mine.some(c => c.id === id)) continue; let g = this.guests.get(id);
      if (!g) { const v = this.spawn(s.spec, s.color, s.x, s.y, s.z, s.h, !s.empty); if (!v) continue; v.userData.net = { id }; g = { v, id, peer, track: new Track(), s }; this.guests.set(id, g); } g.s = s; g.track.push(t, { x: s.x, y: s.y, z: s.z, vx: Math.sin(s.h) * s.speed, vy: 0, vz: -Math.cos(s.h) * s.speed, h: s.h, pitch: s.pitch, roll: 0, speed: s.speed });
    }
    for (const g of this.guests.values()) if (!seen.has(g.id)) { this.guests.delete(g.id); this.drop(g.v); }
  }
  forget(peer: string) { for (const r of this.theirs.values()) if (r.peer === peer) this.lose(r); for (const g of this.guests.values()) if (g.peer === peer) { this.guests.delete(g.id); this.drop(g.v); } }

  private put(v: Vehicle, driven: boolean) { const o = this.P; v.pos.set(o.x, o.y, o.z); v.heading = o.h; v.pitch = o.pitch; v.roll = o.roll; v.speed = o.speed; v.vel.set(o.vx, 0, o.vz); const m = driven || Math.abs(o.speed) > .2 ? 'kinematic' : 'parked'; if (v.mode !== m) v.mode = m; v.driver = driven ? 'ai' : 'none'; }
  update(when: When) {
    for (const r of [...this.theirs.values()]) {
      const v = r.v, q = r.car, t = when(r.peer); if (!this.ctx.vehicles.all.has(v)) { this.theirs.delete(r.id); continue; } if (v.mode === 'dynamic' && !q.driven && !q.wreck && !(v as any).wreck) { this.claim(v, false); continue; }
      if (t === null || !r.track.at(t, this.P)) continue; this.put(v, q.driven); v.userData.friend = v.userData.noEnter = q.driven; v.lights = q.lights; v.braking = q.braking; v.siren = q.siren; v.controls.horn = q.horn; v.blinker = q.blinker as Vehicle['blinker']; if (!q.wreck) { v.health = Math.max(1, q.health); v.userData.damage = Math.min(.9, (100 - q.health) / 105); }
    }
    for (const g of [...this.guests.values()]) {
      const v = g.v, s = g.s, t = when(g.peer); if (!this.ctx.vehicles.all.has(v)) { this.guests.delete(g.id); this.known.set(g.id, 1); continue; }
      if (v.mode === 'dynamic') { this.claim(v, false); if (v.driver === 'ai') { v.driver = 'none'; v.blinker = 2; v.controls.throttle = 0; v.controls.brake = 1; v.controls.handbrake = true; } continue; }      // crashed into: ours from now on
      if (t === null || !g.track.at(t, this.P)) continue; this.put(v, !s.empty); v.braking = s.braking; v.lights = s.lights; v.blinker = s.blinker as Vehicle['blinker'];
    }
  }
  /** Our own traffic near any of these places. */
  traffic(near: { x: number; z: number }[], reach: number): Shared[] {
    const L: { d: number; v: Vehicle }[] = []; for (const v of this.ctx.traffic.share?.cars() ?? []) { if (TRAFFIC.indexOf(v.spec.id) < 0 || v.driver === 'player' || v.userData.net || this.mine.some(c => c.v === v)) continue; let d = 1e9; for (const p of near) d = Math.min(d, Math.hypot(v.pos.x - p.x, v.pos.z - p.z)); if (d < reach) L.push({ d, v }); }
    L.sort((a, b) => a.d - b.d); return L.slice(0, MAX_TRAFFIC).map(({ v }) => ({ id: v.id, spec: v.spec.id, color: v.color, x: v.pos.x, y: v.pos.y, z: v.pos.z, h: Math.atan2(Math.sin(v.heading), Math.cos(v.heading)), pitch: v.pitch, speed: v.speed, braking: v.braking, lights: v.lights, empty: v.driver === 'none', blinker: v.blinker }));
  }
  find(id: string): Vehicle | null { return this.mine.find(c => c.id === id)?.v ?? this.theirs.get(id)?.v ?? null; }
  idOf(v: Vehicle): string | null { return (v.userData.net as { id: string } | undefined)?.id ?? this.mine.find(c => c.v === v)?.id ?? null; }
}
