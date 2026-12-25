/** Boarding and leaving trams, trains, the funicular, the cable car and the small ferry. */
import type { Ctx, TransitStop, Vehicle } from '../core/types.ts';
export interface Ride { id: string; /** shown as "Board ..." */ label: string; cars: () => Vehicle[]; /** the stop when doors are open */ at: () => TransitStop | null; next: () => string | null; /** where to stand after getting off */ exit: (v: Vehicle) => { x: number; y: number; z: number; heading: number }; reach?: number; /** how far from the stop marker the doors may be */ far?: number; /** another place to board from, such as a station entrance */ gate?: () => { x: number; y: number; z: number } | null }
export class Rides {
  list: Ride[] = []; on: { ride: Ride; car: Vehicle } | null = null; private told = '';
  update(ctx: Ctx) {
    const p = ctx.player;
    if (this.on) {
      const { ride, car } = this.on; if (p.state !== 'passenger' || p.vehicle !== car) { const s = ride.at(); this.on = null; if (s) ctx.bus.emit('transit:alight', { stop: s }); return; }
      const s = ride.at(), n = ride.next(); if (s) { this.told = ''; p.offer({ id: 'ride-off', label: `Get off at ${s.name}`, key: 'E', dist: 0, run: c => this.leave(c, s) }); } else if (n && n !== this.told) { this.told = n; ctx.ui.toast(`Next stop: ${n}`, 3500); } return;
    }
    if (p.state !== 'foot') return; let best: { r: Ride; v: Vehicle; s: TransitStop; d: number } | null = null;
    for (const r of this.list) { const s = r.at(); if (!s || Math.hypot(s.x - p.pos.x, s.z - p.pos.z) > (r.far ?? 90)) continue; const gate = r.gate?.(), gd = gate ? Math.hypot(gate.x - p.pos.x, gate.z - p.pos.z) : 99; for (const v of r.cars()) { const dx = p.pos.x - v.pos.x, dz = p.pos.z - v.pos.z, si = Math.sin(v.heading), co = Math.cos(v.heading), a = Math.max(0, Math.abs(dx * co + dz * si) - v.spec.size[0] / 2), b = Math.max(0, Math.abs(dx * si - dz * co) - v.spec.size[2] / 2), near = gd < 4.5, d = near ? gd / 2 : Math.hypot(a, b); if ((near || Math.abs(p.pos.y - v.pos.y) < 4 && d < (r.reach ?? 2.8)) && (!best || d < best.d)) best = { r, v, s, d }; } }
    if (best) { const { r, v, s, d } = best; p.offer({ id: 'ride-on', label: `Board ${r.label}`, key: 'E', dist: d, run: c => { if (c.player.enter(v, true)) { this.on = { ride: r, car: v }; this.told = ''; c.bus.emit('transit:board', { stop: s }); c.audio.play('door', { pos: v.pos }); } } }); }
  }
  /** Straight aboard, wherever it is: to join another player. */
  join(ctx: Ctx, id: string, car: Vehicle): boolean { const ride = this.list.find(r => r.id === id && r.cars().includes(car)); if (!ride) return false; if (ctx.player.vehicle) ctx.player.exit(); if (!ctx.player.enter(car, true)) return false; this.on = { ride, car }; this.told = ''; return true; }
  private leave(ctx: Ctx, s: TransitStop) { const q = this.on!; const e = q.ride.exit(q.car); this.on = null; ctx.player.exit(); ctx.player.teleport(e.x, e.z, e.heading, e.y); ctx.bus.emit('transit:alight', { stop: s }); }
}
