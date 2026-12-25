/** One other player: smoothed position, figure, place in a vehicle. */
import * as THREE from 'three';
import type { Ctx, Vehicle } from '../core/types.ts';
import { pistolGeometry } from '../people/combat.ts';
import { GAIT, seatFit, type Clip, type Figure } from '../people/figure.ts';
import type { Cars } from './cars.ts';
import type { State } from './proto.ts';
import { pose, Sync, Track } from './track.ts';

const PALETTE = ['#f0b545', '#5fb6c2', '#e0694c', '#9cc26e', '#d58fd0', '#8fb4ff', '#ffd9a0', '#7fe0c8'], SEE = 260;
const hash = (s: string) => { let h = 7; for (const c of s) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
let gunGeo: THREE.BufferGeometry | null = null, gunMat: THREE.Material | null = null;
export class Friend {
  peer: string; state!: State; sync = new Sync(); pos = new THREE.Vector3(); vel = new THREE.Vector3(); heading = 0; vehicle: Vehicle | null = null; driving = false; /** performance.now() of the last word */ heard = 0; asked = false; profile = ''; order: number; other: boolean; shown = false; told = false; since = performance.now();
  private ctx: Ctx; private track = new Track(); private P = pose(); private fig: Figure | null = null; private look = -1; private gun: THREE.Mesh | null = null; private again = -1; private t = 0;
  constructor(ctx: Ctx, peer: string, order: number, other: boolean) { this.ctx = ctx; this.peer = peer; this.order = order; this.other = other; }
  get name() { return this.state.name || (this.other ? 'You, other window' : this.profile) || `Player ${this.order}`; }
  get color() { return this.state.color ?? PALETTE[hash(this.peer) % PALETTE.length]; }
  /** In the city, not in the menu before the first game. */
  get here() { return !!this.state.body && this.sync.ok; }
  get quiet() { return performance.now() - this.heard > 6000; }
  get away() { return this.quiet || !this.state.body || this.state.body.away; }
  hear(s: State, now: number) { const same = this.state?.body?.t === s.body?.t; this.state = s; if (s.body && !same) { this.heard = performance.now(); this.sync.hear(s.body.t, now); this.track.push(s.body.t, { ...s.body, pitch: 0, roll: 0, speed: 0 }); } else if (!s.body) this.track.clear(); return !same; }
  when(now: number) { return this.sync.ok ? this.sync.at(now) : null; }
  private ride(cars: Cars): { v: Vehicle; place: number } | null {
    const s = this.state, own = s.cars[0]?.driven ? cars.find(s.cars[0].id) : null; this.driving = !!own; if (own) return { v: own, place: 0 }; if (!s.ride) return null;
    if (s.ride.id.startsWith('r:')) { const v = this.ctx.traffic.share?.rides().find(r => 'r:' + r.id === s.ride!.id)?.cars()[s.ride.seat]; return v && v.pos.distanceTo(this.pos) < 400 ? { v, place: this.order + 1 } : null; } const v = cars.find(s.ride.id); return v ? { v, place: s.ride.seat } : null;
  }
  update(now: number, dt: number, cars: Cars) {
    const b = this.state.body, t = this.when(now); if (!b || t === null || !this.track.at(t, this.P)) { this.hide(); return; } const o = this.P; this.pos.set(o.x, o.y, o.z); this.vel.set(o.vx, o.vy, o.vz); this.heading = o.h; const r = this.ride(cars); this.vehicle = r?.v ?? null; if (r) this.pos.copy(r.v.pos);
    const d = this.pos.distanceTo(this.ctx.camera.position); if (d > SEE) { this.hide(); return; } const f = this.figure(), g = f.object; this.shown = g.visible = true;
    if (r) {
      const v = r.v, s = this.ctx.vehicles.seat(v, r.place), sit = s.pose === 'sit', drive = sit && !r.place && this.driving; g.visible = s.pose !== 'hidden'; g.position.copy(s.pos); g.scale.setScalar(sit ? seatFit(v.spec.kind, v.spec.size[1], s.pos.y - v.pos.y) : 1); if (sit) g.position.y -= drive ? .07 : .47; g.rotation.set(v.pitch, -v.heading, -v.roll, 'YXZ'); f.aimPitch = 0;
      f.play(s.pose === 'stand' ? (v.spec.kind === 'escooter' ? 'scooter' : 'idle') : s.pose === 'ride' ? 'ride' : drive ? 'drive' : 'sit', { fade: .15 }); if (this.gun) this.gun.visible = false;
    } else {
      g.scale.setScalar(1); g.position.copy(this.pos); g.rotation.set(0, -this.heading, 0, 'YXZ'); const sp = Math.hypot(o.vx, o.vz), gait = GAIT[b.clip], fresh = b.again !== this.again; f.aimPitch = b.aim;
      f.play(b.clip as Clip, { fade: .15, rate: gait ? Math.max(.5, sp / gait) : b.rate, restart: fresh }); if (fresh && this.again >= 0 && d < 90) { if (b.clip === 'shoot') this.ctx.audio.play('gun', { pos: this.pos }); else if (b.clip.startsWith('punch')) this.ctx.audio.play('swing', { pos: this.pos, vol: .4 }); } this.again = b.again;
      if (b.armed && !this.gun && f.hand) { this.gun = new THREE.Mesh(gunGeo ??= pistolGeometry(), gunMat ??= new THREE.MeshStandardMaterial({ color: 0x1b1d20, roughness: .38, metalness: .7 })); this.gun.position.set(0, .01, -.03); f.hand.add(this.gun); } if (this.gun) this.gun.visible = b.armed;
      if (sp > 1 && d < 25 && b.clip !== 'swim') { this.t += sp * dt; if (this.t > (sp > 2.4 ? 1.2 : .72)) { this.t = 0; this.ctx.audio.play('step', { pos: this.pos, vol: .3 }); } }
    }
    f.update(Math.min(.1, dt));
  }
  private figure(): Figure {
    const L = this.ctx.people.looks, want = L?.includes(this.state.look) ? this.state.look : L?.[0] ?? 0; if (this.fig && this.look === want) return this.fig; this.dispose(); this.look = want;
    const o = this.ctx.people.createFigure(want); this.fig = (o.userData.figure as Figure | undefined) ?? { object: o as THREE.Group, hand: null, play() {}, layer() {}, clip: 'idle', duration: () => 1, aimPitch: 0, update() {}, dispose() { o.removeFromParent(); } }; o.name = 'friend'; this.ctx.scene.add(o); return this.fig;
  }
  private hide() { this.shown = false; if (this.fig) this.fig.object.visible = false; }
  dispose() { this.fig?.dispose(); this.fig = null; this.gun = null; this.shown = false; }
}
