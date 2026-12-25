/** Taxi: drives along the road graph to the player, then to the chosen place. The passenger can watch or skip ahead. */
import type { Ctx, Vehicle } from '../core/types.ts';
import { addMoney } from '../core/state.ts';
import { routeBetween } from './gps.ts';
import { dist, kr } from './dom.ts';

export class Taxi {
  private v: Vehicle | null = null; private line: Float32Array | null = null; private i = 0; private s = 0; private sp = 0; private phase: 'idle' | 'come' | 'wait' | 'ride' | 'leave' = 'idle'; private dest: { x: number; z: number; name: string } | null = null; private t = 0; private stuck = 0; fare = 0; private near: Vehicle[] = []; private yaw = 0;
  fade: (f: () => void) => void = f => f();
  get busy() { return this.phase === 'come' || this.phase === 'wait' || this.phase === 'ride'; }
  get riding() { return this.phase === 'ride'; }
  get status() { return this.phase === 'come' ? 'On its way to you' : this.phase === 'wait' ? 'Waiting for you' : this.phase === 'ride' ? `Driving to ${this.dest?.name}` : ''; }
  static price(m: number) { return Math.round((64 + m / 1000 * 29) / 5) * 5; }
  order(ctx: Ctx, dest: { x: number; z: number; name: string }): string {
    if (this.busy) return 'You already have a taxi coming.'; if (ctx.state.wanted) return 'No driver wants to meet you while the police do.'; if (ctx.player.vehicle) return 'Get out of your vehicle first.'; if (!ctx.vehicles.specs.has('taxi')) return 'No taxis are free right now.';
    const p = ctx.player.pos, here = ctx.roads.nearest(p.x, p.z, 260, e => e.cls <= 7 && !(e.flags & 2)); if (!here) return 'No road near you. Walk closer to a street.'; const price = Taxi.price(Math.hypot(dest.x - p.x, dest.z - p.z) * 1.3); if (ctx.state.money < price) return `That trip costs about ${kr(price)}. You do not have it.`;
    let line: Float32Array | null = null; for (let k = 0; k < 14 && !line; k++) { const a = Math.random() * 6.283, d = 130 + k * 12, q = ctx.roads.nearest(p.x + Math.cos(a) * d, p.z + Math.sin(a) * d, 80, e => e.cls <= 7 && !(e.flags & 2)); if (!q || q.edge === here.edge) continue; const l = routeBetween(ctx, q.x, q.z, here.x, here.z, 'drive'); if (l && l.length > 8 && length(l) < 900) line = l; } if (!line) return 'No taxi can reach you here. Try a bigger street.';
    this.clear(ctx); this.dest = dest; this.fare = price; this.line = line; this.begin(); this.yaw = Math.atan2(line[2] - line[0], line[1] - line[3]); this.v = ctx.vehicles.spawn('taxi', line[0], line[1], this.yaw, { mode: 'kinematic', driver: 'ai', owner: 'ui-taxi' }); this.v.userData.place = 3; this.phase = 'come'; this.t = 0; return '';
  }
  private begin() { this.i = 0; this.s = 0; this.sp = 0; this.stuck = 0; }
  clear(ctx: Ctx) { if (this.v) { if (ctx.player.vehicle === this.v) ctx.player.exit(); ctx.vehicles.remove(this.v); this.v = null; } this.phase = 'idle'; ctx.ui.removeMarker('taxi'); }
  private arrive(ctx: Ctx) { addMoney(ctx, -this.fare); ctx.audio.play('cash'); ctx.ui.toast(`${this.dest!.name}. You paid ${kr(this.fare)}.`); ctx.player.exit(); this.phase = 'leave'; this.t = 0; ctx.ui.setObjective(null); }
  skip(ctx: Ctx) { if (this.phase !== 'ride') return; const d = this.dest!; this.phase = 'leave'; this.t = 0; this.fade(() => { ctx.player.exit(); const n = ctx.roads.nearest(d.x, d.z, 200, e => e.cls >= 5 && e.cls <= 13) ?? { x: d.x, z: d.z }; ctx.player.teleport(n.x, n.z, ctx.player.heading); ctx.state.hour = (ctx.state.hour + .2) % 24; addMoney(ctx, -this.fare); ctx.audio.play('cash'); ctx.ui.toast(`${d.name}. You paid ${kr(this.fare)}.`); ctx.ui.setObjective(null); this.clear(ctx); }); }
  update(dt: number, ctx: Ctx) {
    const v = this.v; if (!v || !dt) return; if (!ctx.vehicles.all.has(v)) { this.v = null; this.phase = 'idle'; ctx.ui.setObjective(null); return; } const p = ctx.player; this.t += dt;
    if (this.phase === 'wait') {
      ctx.ui.setMarker({ id: 'taxi', x: v.pos.x, z: v.pos.z, icon: 'taxi', color: '#f0b545', world: true, radius: 2.4 }); const d = Math.hypot(p.pos.x - v.pos.x, p.pos.z - v.pos.z); if (d < 4.500 && !p.vehicle) p.offer({ id: 'taxi', key: 'E', dist: Math.min(d, .5), label: `Taxi to ${this.dest!.name}, ${kr(this.fare)}`, run: () => this.board(ctx) });
      if (this.t > 90 || d > 160) { ctx.ui.toast('The taxi left without you.'); this.phase = 'leave'; this.t = 0; ctx.ui.removeMarker('taxi'); } return;
    }
    if (this.phase === 'leave') { this.t += dt; if (this.t > 6 && Math.hypot(ctx.camera.position.x - v.pos.x, ctx.camera.position.z - v.pos.z) > 90 || this.t > 60) this.clear(ctx); return; }
    if (this.phase === 'come' && p.vehicle) { ctx.ui.toast('Taxi cancelled.'); this.clear(ctx); return; } if (this.phase === 'ride' && p.vehicle !== v) { this.phase = 'leave'; this.t = 0; ctx.ui.setObjective(null); return; }
    const L = this.line!, n = L.length / 2; let block = false; const f = [Math.sin(v.heading), -Math.cos(v.heading)]; for (const o of ctx.vehicles.within(v.pos.x, v.pos.z, 14, this.near)) { if (o === v) continue; const dx = o.pos.x - v.pos.x, dz = o.pos.z - v.pos.z, a = dx * f[0] + dz * f[1], b = Math.abs(-dx * f[1] + dz * f[0]); if (a > 0 && a < 5 + this.sp && b < 1.7 && Math.abs(o.pos.y - v.pos.y) < 2) block = true; }
    for (const q of ctx.people.within(v.pos.x, v.pos.z, 9)) { const dx = q.pos.x - v.pos.x, dz = q.pos.z - v.pos.z, a = dx * f[0] + dz * f[1]; if (a > 0 && Math.abs(-dx * f[1] + dz * f[0]) < 1.5) block = true; } this.stuck = block ? this.stuck + dt : 0; if (this.stuck > 5) block = false;
    let left = 0, turn = 0; for (let k = this.i; k < Math.min(n - 1, this.i + 6); k++) { left += Math.hypot(L[k * 2 + 2] - L[k * 2], L[k * 2 + 3] - L[k * 2 + 1]); } left -= this.s; if (this.i + 6 < n - 1) left = 99; { const k = Math.min(n - 2, this.i + 2), a = Math.atan2(L[k * 2 + 2] - L[k * 2], L[k * 2 + 1] - L[k * 2 + 3]); turn = Math.abs(Math.atan2(Math.sin(a - v.heading), Math.cos(a - v.heading))); }
    const want = block ? 0 : Math.min(13.500 - Math.min(8.500, turn * 9), Math.sqrt(Math.max(0, left) * 5)); this.sp += Math.max(-9 * dt, Math.min(3.200 * dt, want - this.sp)); v.braking = want < this.sp - .4; let go = Math.max(this.sp, block ? 0 : .5) * dt;
    while (go > 0 && this.i < n - 1) { const seg = Math.hypot(L[this.i * 2 + 2] - L[this.i * 2], L[this.i * 2 + 3] - L[this.i * 2 + 1]); if (this.s + go < seg) { this.s += go; go = 0; } else { go -= seg - this.s; this.s = 0; this.i++; } }
    if (this.i >= n - 2) { this.sp = 0; v.speed = 0; v.vel.set(0, 0, 0); v.braking = true; if (this.phase === 'come') { this.phase = 'wait'; this.t = 0; ctx.ui.toast('Your taxi is here'); ctx.audio.play('message'); } else this.arrive(ctx); return; }
    // follow a point ahead for smooth corners, keep to the right
    const at = (d: number) => { let k = this.i, s = this.s + d; for (;;) { const seg = Math.hypot(L[k * 2 + 2] - L[k * 2], L[k * 2 + 3] - L[k * 2 + 1]); if (s <= seg || k >= n - 2) { const u = Math.min(1, s / (seg || 1)); return [L[k * 2] + (L[k * 2 + 2] - L[k * 2]) * u, L[k * 2 + 1] + (L[k * 2 + 3] - L[k * 2 + 1]) * u]; } s -= seg; k++; } }, a = at(0), b = at(5.500), h = Math.atan2(b[0] - a[0], a[1] - b[1]), dh = Math.atan2(Math.sin(h - this.yaw), Math.cos(h - this.yaw)); this.yaw += dh * Math.min(1, dt * 5); const sx = Math.cos(this.yaw) * 1.500, sz = Math.sin(this.yaw) * 1.500, x = a[0] + sx, z = a[1] + sz, k = Math.min(1, dt * 8); v.pos.x += (x - v.pos.x) * k; v.pos.z += (z - v.pos.z) * k; const y = ctx.world.groundAt(v.pos.x, v.pos.z, v.pos.y + 1).y; v.pos.y += (y - v.pos.y) * Math.min(1, dt * 12); v.heading = this.yaw; v.speed = this.sp; v.vel.set(Math.sin(this.yaw) * this.sp, 0, -Math.cos(this.yaw) * this.sp);
    if (this.phase === 'ride') p.offer({ id: 'taxi-skip', key: 'E', dist: .1, label: 'Skip the ride', run: () => this.skip(ctx) });
  }
  private board(ctx: Ctx) {
    const v = this.v, d = this.dest; if (!v || !d) return; const l = routeBetween(ctx, v.pos.x, v.pos.z, d.x, d.z, 'drive'); ctx.ui.removeMarker('taxi'); if (!l || !ctx.player.enter(v, true)) { ctx.ui.toast('The driver cannot get there.'); this.phase = 'leave'; this.t = 0; return; } this.line = l; this.begin(); this.phase = 'ride'; ctx.ui.setObjective(`Taxi to ${d.name}, ${dist(length(l))}`); ctx.ui.subtitle(LINES[(Math.random() * LINES.length) | 0], 5000, 'Driver');
  }
}
const LINES = ['Nice weather today. By nice I mean horizontal.', 'I drove a man to the airport in 1994. He is still in the tunnel queue.', 'Shoes off? No, no. But I appreciate that you thought about it.', 'You from here? No? Then you do not have an umbrella. They break. We stopped.', 'I can take the scenic route. It is all the scenic route.'];
const length = (l: Float32Array) => { let s = 0; for (let i = 2; i < l.length; i += 2) s += Math.hypot(l[i] - l[i - 2], l[i + 1] - l[i - 1]); return s; };
