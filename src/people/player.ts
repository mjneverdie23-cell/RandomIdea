/** Player character: walking, jumping, swimming, vehicles, damage, death and arrest. */
import * as THREE from 'three';
import type { Ctx, Interaction, PlayerService, Vehicle, VehicleKind } from '../core/types.ts';
import type { Ground, Hit } from '../core/world.ts';
import { addMoney, setState, stat } from '../core/state.ts';
import { GAIT, seatFit, standIn, type Clip, type Figure } from './figure.ts';

const PI = Math.PI, wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), R = .3, G = 14.5;
export const DRIVABLE = new Set<VehicleKind>(['car', 'van', 'bus', 'truck', 'motorcycle', 'escooter', 'bicycle', 'boat']);
const HOSPITAL = { x: 1905, z: 2120, h: -PI / 2 }, STATION = { x: 268, z: 40, h: PI };
const V = new THREE.Vector3(), near: Vehicle[] = [];
/** Signed distance from a point to a vehicle's box in the ground plane, with outward normal. */
export function boxDist(v: Vehicle, x: number, z: number, out: { d: number; nx: number; nz: number }) {
  const s = Math.sin(v.heading), c = Math.cos(v.heading), dx = x - v.pos.x, dz = z - v.pos.z, lx = dx * c + dz * s, lz = -dx * s + dz * c, hx = v.spec.size[0] / 2, hz = v.spec.size[2] / 2;   // lx right, lz back
  const qx = Math.max(-hx, Math.min(hx, lx)), qz = Math.max(-hz, Math.min(hz, lz)); let ox = lx - qx, oz = lz - qz, d = Math.hypot(ox, oz);
  if (d < 1e-5) { const ax = hx - Math.abs(lx), az = hz - Math.abs(lz); if (ax < az) { ox = Math.sign(lx) || 1; oz = 0; d = -ax; } else { ox = 0; oz = Math.sign(lz) || 1; d = -az; } } else { ox /= d; oz /= d; }
  out.d = d; out.nx = ox * c - oz * s; out.nz = ox * s + oz * c; return out;
}
export interface Hooks {
  /** Called when the player pulls an AI driver out. */
  jack?(v: Vehicle, x: number, z: number): void; respawn?(): void; attack?(dt: number): boolean;
}
interface Seq { v: Vehicle; t: number; phase: 'walk' | 'in'; x: number; z: number }

export class Player implements PlayerService {
  pos = new THREE.Vector3(-12, 2, 56); heading = 0; vel = new THREE.Vector3(); object = new THREE.Group(); state: PlayerService['state'] = 'foot'; vehicle: Vehicle | null = null;
  yaw = 0; pitch = -.12; view: PlayerService['view'] = 'third'; interaction: Interaction | null = null;
  figure: Figure = standIn(); aiming = false; armed = false; sprinting = false; inTunnel = false; grounded = true; hooks: Hooks = {};
  /** Set by combat to hold a clip on the figure for a moment. */
  act: { clip: Clip; t: number; rate?: number } | null = null;
  private offers: Interaction[] = []; private ctx: Ctx; private seq: Seq | null = null; private stam = 100; private tired = false; private rag = 0; private up = 0; private end = 0; private airV = 0; private airT = 0; private stepD = 0; private mantle: { t: number; x0: number; y0: number; z0: number; x1: number; y1: number; z1: number } | null = null;
  private sinceHurt = 99; private cold = 0; private wet = 0; private lastSafe = new THREE.Vector3(-12, 2, 56); private hitCool = 0; private box = { d: 0, nx: 0, nz: 0 };
  private g: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null }; private h: Hit = { x: 0, z: 0, nx: 0, nz: 0, hit: false, building: -1, collider: null };
  constructor(ctx: Ctx) { this.ctx = ctx; this.object.name = 'player'; this.object.add(this.figure.object); ctx.scene.add(this.object); }
  setFigure(f: Figure) { this.figure.dispose(); this.figure = f; this.object.add(f.object); }

  // ---- service
  offer(a: Interaction) { this.offers.push(a); }
  teleport(x: number, z: number, heading = this.heading, y?: number) {
    if (this.vehicle) this.leave(); this.seq = this.mantle = null; const h = this.ctx.world.collide(x, z, R, y ?? this.ctx.world.heightAt(x, z), 1.8, this.h); x = h.x; z = h.z; const g = this.ctx.world.groundAt(x, z, y ?? Infinity, this.g);
    this.pos.set(x, g.water ? g.y - 1.1 : g.y, z); this.vel.set(0, 0, 0); this.heading = this.yaw = heading; if (this.state !== 'dead') this.state = g.water ? 'swim' : 'foot'; this.grounded = true; this.inTunnel = g.deck === 'tunnel'; this.lastSafe.copy(this.pos); this.onTeleport?.();
  }
  onTeleport?: () => void;
  enter(v: Vehicle, passenger = false): boolean {
    if (this.state === 'dead' || this.vehicle || !this.ctx.vehicles.all.has(v) && !passenger) return false;
    this.seq = this.mantle = null; this.rag = this.up = 0; this.vehicle = v; this.state = passenger ? 'passenger' : 'vehicle'; this.act = null; this.aiming = false; this.yaw = v.heading;
    if (!passenger) { v.driver = 'player'; v.mode = 'dynamic'; this.zero(v); if (v.spec.kind !== 'escooter' && v.spec.kind !== 'bicycle') v.lights = this.ctx.env.uniforms.uNight.value > .3 || v.lights; }
    this.ctx.bus.emit('player:enter', { vehicle: v }); this.ctx.audio.play('door', { pos: this.pos }); this.onTeleport?.(); return true;
  }
  exit() {
    const v = this.vehicle; if (!v) return; const w = this.ctx.world, sp = Math.hypot(v.vel.x, v.vel.z) || Math.abs(v.speed), passenger = this.state === 'passenger', p = this.ctx.vehicles.exitPoint(v), low = Math.min(p.y || v.pos.y, v.pos.y + 1);
    let x = p.x, z = p.z; if (w.buildingAt(x, z, low + .2, 1.6) >= 0) { x = 2 * v.pos.x - x; z = 2 * v.pos.z - z; } const h = w.collide(x, z, R, low + .2, 1.6, this.h); x = h.x; z = h.z; const g = w.groundAt(x, z, Math.max(low, v.pos.y) + .8, this.g);
    this.leave(); this.pos.set(x, g.water ? g.y - 1.1 : g.y, z); this.heading = v.heading; this.grounded = true; this.state = g.water ? 'swim' : 'foot'; this.vel.set(0, 0, 0);
    if (sp > 7 && !passenger) { this.vel.set(Math.sin(v.heading) * sp * .8, 1.5, -Math.cos(v.heading) * sp * .8); this.damage((sp - 6) * 3, 'fall'); this.tumble(); } this.ctx.audio.play('door', { pos: this.pos });
  }
  private leave() { const v = this.vehicle!; this.vehicle = null; if (v.driver === 'player') { v.driver = 'none'; this.zero(v); v.controls.brake = v.spec.kind === 'boat' ? 0 : .6; } this.ctx.bus.emit('player:exit', { vehicle: v }); this.object.visible = true; this.state = 'foot'; if (this.view === 'cinematic') this.view = 'third'; }
  private zero(v: Vehicle) { const c = v.controls; c.throttle = c.brake = c.steer = 0; c.handbrake = c.horn = false; }
  damage(amount: number, from?: string, x?: number, z?: number) {
    if (this.state === 'dead' || amount <= 0 || this.ctx.state.mode === 'busted' || this.ctx.state.flags.god) return; const s = this.ctx.state; this.sinceHurt = 0; let a = amount; if (s.armor > 0 && from !== 'fall' && from !== 'water') { const k = Math.min(s.armor, a * .7); setState(this.ctx, { armor: Math.round(s.armor - k) }); a -= k; }
    setState(this.ctx, { health: Math.max(0, s.health - a) }); this.ctx.bus.emit('player:damage', { amount, from, x, z }); this.ctx.audio.play('hurt', { pos: this.pos, vol: .6 }); this.onHurt?.(amount); if (s.health <= 0) this.die();
  }
  onHurt?: (a: number) => void;
  die() { if (this.state === 'dead') return; const inCar = this.vehicle; if (inCar) { this.zero(inCar); } this.seq = null; this.state = 'dead'; this.end = 5; this.aiming = false; this.figure.play(inCar ? 'sit' : 'knock', { fade: .15 }); stat(this.ctx, 'deaths'); setState(this.ctx, { mode: 'dead' }); this.ctx.bus.emit('player:dead', {}); }
  bust() { if (this.state === 'dead' || this.ctx.state.mode !== 'playing') return; if (this.vehicle) this.exit(); this.seq = null; this.vel.set(0, 0, 0); this.state = 'foot'; this.rag = this.up = 0; this.end = 5; this.aiming = this.armed = false; this.figure.play('hands', { fade: .3 }); stat(this.ctx, 'busted'); setState(this.ctx, { mode: 'busted' }); this.ctx.bus.emit('player:busted', {}); }
  private respawn() {
    const dead = this.state === 'dead', q = dead ? HOSPITAL : STATION, s = this.ctx.state; if (this.vehicle) this.leave(); this.state = 'foot'; this.rag = this.up = 0; addMoney(this.ctx, -Math.min(1500, Math.round(s.money * .1))); if (!dead) s.flags.ammo = 0;
    this.stam = 100; this.view = 'third'; this.pitch = -.12; setState(this.ctx, { health: 100, stamina: 100, wanted: 0, mode: 'playing' }); this.teleport(q.x, q.z, q.h); this.figure.play('idle', { restart: true }); this.hooks.respawn?.(); this.ctx.bus.emit('player:respawn', {});
  }
  shove(x: number, z: number) { if (this.state === 'foot') { this.vel.x += x; this.vel.z += z; } }
  tumble(t = 1.4) { if (this.state === 'dead') return; this.state = 'ragdoll'; this.seq = this.mantle = null; this.rag = t; this.up = 0; this.act = null; this.figure.play('knock', { fade: .1, restart: true }); }

  // ---- frame
  update(dt: number) {
    const c = this.ctx, i = c.input, playing = c.state.mode === 'playing'; this.sinceHurt += dt; this.hitCool -= dt;
    let best: Interaction | null = null, bf: Interaction | null = null; if (playing && this.state !== 'ragdoll') { const v = this.vehicle || this.seq ? null : this.enterable(); if (v) this.offers.push({ id: 'enter', key: 'F', dist: v.d, label: this.enterLabel(v.v), run: () => this.approach(v.v) }); for (const o of this.offers) { if (!best || o.dist < best.dist) best = o; if (o.key === 'F' && (!bf || o.dist < bf.dist)) bf = o; } }
    this.interaction = best;
    if (playing && dt) { let e: Interaction | null = null; if (i.pressed('interact')) for (const o of this.offers) if (o.key !== 'F' && (!e || o.dist < e.dist)) e = o; if (e) e.run(c); else if (i.pressed('enter')) { if (this.vehicle) this.tryExit(); else if (bf) bf.run(c); } } this.offers.length = 0;
    if ((this.end > 0) && (this.end -= dt) <= 0) { this.end = 0; if (c.state.mode === 'dead' || c.state.mode === 'busted') this.respawn(); }
    if (this.vehicle) this.ride(dt, playing); else if (this.state === 'dead') { this.bodyPhysics(dt); } else { const n = Math.max(1, Math.ceil(dt * 60)); if (dt) for (let k = 0; k < n && !this.vehicle; k++) this.step(dt / n, playing); }
    if (dt) { this.vitals(dt); if (!isFinite(this.pos.x + this.pos.y + this.pos.z)) { this.pos.copy(this.lastSafe); this.vel.set(0, 0, 0); } }
    if (this.act && (this.act.t -= dt) <= 0) this.act = null; this.pose(dt);
  }
  private enterLabel(v: Vehicle) { const k = v.spec.kind, ai = v.driver === 'ai'; return ai ? `Steal ${v.spec.name}` : k === 'escooter' || k === 'bicycle' || k === 'motorcycle' ? `Ride ${v.spec.name}` : k === 'boat' ? `Board ${v.spec.name}` : `Drive ${v.spec.name}`; }
  private enterable(): { v: Vehicle; d: number } | null {
    near.length = 0; let bv: Vehicle | null = null, bd = 1e9; for (const v of this.ctx.vehicles.within(this.pos.x, this.pos.z, 14, near)) {
      if (!DRIVABLE.has(v.spec.kind) || v.locked || v.driver === 'player' || v.health <= 0 || v.userData.noEnter || Math.abs(v.speed) > (v.driver === 'ai' ? 4 : 6)) continue; const boat = v.spec.kind === 'boat'; if (Math.abs(v.pos.y - this.pos.y) > (boat ? 4 : 2)) continue; const d = boxDist(v, this.pos.x, this.pos.z, this.box).d; if (d < (boat ? 4 : 2.4) && d < bd) { bd = d; bv = v; }
    } return bv ? { v: bv, d: Math.max(0, bd) + .5 } : null;
  }
  private approach(v: Vehicle) { if (v.driver === 'player' || this.state === 'ragdoll') return; if (v.driver === 'ai') { v.controls.throttle = 0; v.controls.brake = 1; } const p = this.ctx.vehicles.exitPoint(v); this.seq = { v, t: 0, phase: 'walk', x: p.x, z: p.z }; this.aiming = this.armed = false; }
  private tryExit() { const v = this.vehicle!; if (this.state === 'passenger' && Math.abs(v.speed) > 1.5) { this.ctx.ui.toast(v.userData.friend ? 'Wait until it stops' : 'Wait for the next stop'); return; } this.exit(); }

  private ride(dt: number, playing: boolean) {
    const v = this.vehicle!, i = this.ctx.input, c = v.controls, k = v.spec.kind; if (this.state !== 'passenger' && !this.ctx.vehicles.all.has(v)) { this.vehicle = null; this.state = 'foot'; this.object.visible = true; this.teleport(this.pos.x, this.pos.z, this.heading, this.pos.y + 1); return; }
    if (this.state === 'vehicle' && playing) {
      const y = i.move.y, x = i.move.x; c.steer = x; c.handbrake = i.held('handbrake'); c.horn = i.held('horn');
      if (y > .02) { if (v.speed < -1) { c.throttle = 0; c.brake = y; } else { c.throttle = y; c.brake = 0; } } else if (y < -.02) { if (v.speed > 1) { c.throttle = 0; c.brake = -y; } else { c.throttle = y; c.brake = 0; } } else c.throttle = c.brake = 0;
      if (i.pressed('lights')) v.lights = !v.lights; if (i.pressed('siren') && v.spec.tags?.some(t => t === 'police' || t === 'ambulance' || t === 'fire')) v.siren = !v.siren;
    } else if (this.state === 'vehicle' && this.ctx.state.mode === 'dead') { this.zero(v); c.brake = 1; }
    const g = this.ctx.world.groundAt(v.pos.x, v.pos.z, v.pos.y + .5, this.g); this.inTunnel = g.deck === 'tunnel';
    if (k !== 'boat' && k !== 'ferry' && g.water && v.pos.y < g.y - .7 && this.state === 'vehicle') { this.wet += dt; if (this.wet > 1.6) { this.wet = 0; this.exit(); } } else this.wet = 0;
    this.pos.copy(v.pos); this.heading = v.heading; this.vel.copy(v.vel); this.sprinting = false;
  }

  private step(dt: number, playing: boolean) {
    const c = this.ctx, i = c.input, w = c.world, p = this.pos, vel = this.vel;
    if (this.mantle) { const m = this.mantle; m.t += dt / .75; const k = Math.min(1, m.t), a = Math.min(1, k * 1.5), b = Math.max(0, (k - .4) / .6); p.set(m.x0 + (m.x1 - m.x0) * b, m.y0 + (m.y1 - m.y0) * a, m.z0 + (m.z1 - m.z0) * b); if (k >= 1) { this.mantle = null; this.state = 'foot'; this.grounded = true; vel.set(0, 0, 0); } return; }
    if (this.state === 'ragdoll') { this.rag -= dt; this.bodyPhysics(dt); if (this.up > 0) { if ((this.up -= dt) <= 0) { this.state = 'foot'; vel.set(0, 0, 0); } } else if (this.rag <= 0 && Math.hypot(vel.x, vel.z) < .7 && this.grounded) { const gw = w.groundAt(p.x, p.z, p.y + .3, this.g); if (gw.water) { this.state = 'swim'; return; } this.up = Math.min(1.6, this.figure.duration('getup')); this.figure.play('getup', { fade: .2, restart: true }); } return; }
    let mx = playing ? i.move.x : 0, my = playing ? i.move.y : 0, mag = Math.min(1, Math.hypot(mx, my)); const cs = Math.cos(this.yaw), sn = Math.sin(this.yaw); let dx = mag ? (cs * mx + sn * my) / Math.hypot(mx, my) : 0, dz = mag ? (sn * mx - cs * my) / Math.hypot(mx, my) : 0;
    if (this.seq) { const q = this.seqStep(dt, mag); if (q === null) return; if (q) { dx = q.dx; dz = q.dz; mag = q.mag; } }
    const swim = this.state === 'swim', wantSprint = playing && i.held('sprint') && mag > .5 && !this.aiming; if (this.stam <= 0) this.tired = true; if (this.stam > 18) this.tired = false; this.sprinting = wantSprint && !this.tired && !this.seq;
    if (swim) { this.swim(dt, dx, dz, mag); return; }
    const top = this.aiming ? 1.6 : this.seq ? 2.6 : i.held('crouch') ? 1.45 : this.sprinting ? 6.6 : mag < .55 ? 1.5 : 3.3, busy = this.act && this.act.clip.startsWith('punch') ? .25 : 1, tv = top * (mag > .05 ? Math.max(.4, mag) : 0) * busy, acc = this.grounded ? (mag > .05 ? 16 : 22) : 3.5; const ax = dx * tv - vel.x, az = dz * tv - vel.z, al = Math.hypot(ax, az), am = Math.min(al, acc * dt); if (al > 1e-4) { vel.x += ax / al * am; vel.z += az / al * am; }
    const face = this.aiming || (this.act && this.armed) ? this.yaw : mag > .05 ? Math.atan2(dx, -dz) : this.heading; this.heading = wrap(this.heading + Math.max(-11 * dt, Math.min(11 * dt, wrap(face - this.heading) * Math.min(1, 14 * dt))));
    if (playing && this.grounded && !this.seq && i.pressed('jump') && this.airT <= 0 && this.stam > 4) { vel.y = 5.3; this.grounded = false; this.airT = .25; this.stam -= 4; this.figure.play('jump', { fade: .08, restart: true }); c.audio.play('jump', { pos: p, vol: .4 }); }
    this.airT -= dt;
    // horizontal move, with walls, vehicles and steep ground
    let nx = p.x + vel.x * dt, nz = p.z + vel.z * dt; const h = w.collide(nx, nz, R, p.y + .25, 1.5, this.h); if (h.hit) { const d = vel.x * h.nx + vel.z * h.nz; if (d < 0) { vel.x -= h.nx * d; vel.z -= h.nz * d; } nx = h.x; nz = h.z; } if (!this.seq || this.seq.phase === 'walk') { V.set(nx, p.y, nz); this.vehiclePush(V); nx = V.x; nz = V.z; if (this.state !== 'foot') return; }
    nx = Math.max(-4080, Math.min(4080, nx)); nz = Math.max(-4080, Math.min(4080, nz)); let g = w.groundAt(nx, nz, p.y, this.g);
    if (this.grounded && !g.water && !g.deck && g.ny < .62) { const up = -(vel.x * g.nx + vel.z * g.nz); if (g.y > p.y + .01 && up > 0) { const l = Math.hypot(g.nx, g.nz), ux = g.nx / l, uz = g.nz / l, d = vel.x * ux + vel.z * uz; vel.x -= ux * d; vel.z -= uz * d; nx = p.x + vel.x * dt; nz = p.z + vel.z * dt; g = w.groundAt(nx, nz, p.y, this.g); if (g.y > p.y + .02) { nx = p.x; nz = p.z; g = w.groundAt(nx, nz, p.y, this.g); } } if (g.ny < .5) { nx += g.nx * 3 * dt; nz += g.nz * 3 * dt; } }
    if (this.grounded && g.y - p.y > .75) { nx = p.x; nz = p.z; vel.x = vel.z = 0; g = w.groundAt(nx, nz, p.y, this.g); }
    p.x = nx; p.z = nz; this.inTunnel = g.deck === 'tunnel'; const drop = p.y - g.y;
    if (this.grounded && !g.water && drop < .55) { p.y += (g.y - p.y) * Math.min(1, 18 * dt); if (p.y < g.y - .35) p.y = g.y - .35; vel.y = 0; this.airV = 0; if (g.ny > .7) this.lastSafe.copy(p); }
    else { this.grounded = false; vel.y -= G * dt; p.y += vel.y * dt; this.airV = Math.min(this.airV, vel.y); const floor = g.water ? g.y - 1.15 : g.y; if (p.y <= floor && vel.y <= 0) { p.y = floor; const hard = -this.airV; this.airV = 0; if (g.water) { this.state = 'swim'; this.cold = 0; vel.multiplyScalar(.3); vel.y = 0; c.audio.play('splash', { pos: p }); this.grounded = true; return; } this.grounded = true; vel.y = 0; c.audio.play('land', { pos: p, vol: Math.min(1, hard / 12) }); if (hard > 10) { this.damage((hard - 9) * 9, 'fall'); if (hard > 12.5 && (this.state as string) !== 'dead') this.tumble(1); } } }
    const sp = Math.hypot(vel.x, vel.z); if (this.grounded && sp > .4) { this.stepD += sp * dt; const L = sp > 5 ? 1.5 : sp > 2.4 ? 1.15 : .72; if (this.stepD > L) { this.stepD = 0; c.audio.play('step', { pos: p, vol: Math.min(.7, .15 + sp * .08), rate: .9 + Math.random() * .2 }); } stat(c, 'walked', sp * dt); }
  }
  /** null = the sequence owns the player this step; undefined = give control back; else a direction to walk. */
  private seqStep(dt: number, mag: number): { dx: number; dz: number; mag: number } | null | undefined {
    const s = this.seq!, p = this.pos, v = s.v; s.t += dt; if (!this.ctx.vehicles.all.has(v) || v.driver === 'player' || v.locked || Math.abs(v.speed) > 7) { this.seq = null; return undefined; }
    if (s.phase === 'walk') {
      if (mag > .5 && s.t > .45) { this.seq = null; return undefined; } if (v.driver === 'ai') { v.controls.throttle = 0; v.controls.brake = 1; } const e = this.ctx.vehicles.exitPoint(v); s.x = e.x; s.z = e.z; const dx = s.x - p.x, dz = s.z - p.z, d = Math.hypot(dx, dz);
      if (d < .45 || s.t > (v.spec.kind === 'boat' ? .8 : 2.2)) { s.phase = 'in'; s.t = 0; this.vel.set(0, 0, 0); if (v.driver === 'ai') { this.hooks.jack?.(v, e.x, e.z); v.driver = 'none'; v.mode = 'dynamic'; stat(this.ctx, 'stolen'); this.ctx.bus.emit('crime', { type: 'steal', severity: 2, x: p.x, z: p.z }); } else if (v.owner === 'traffic' || v.owner === 'parked') this.ctx.bus.emit('crime', { type: 'steal', severity: 1, x: p.x, z: p.z }); return null; }
      return { dx: dx / d, dz: dz / d, mag: 1 };
    }
    const seat = this.ctx.vehicles.seat(v), k = Math.min(1, dt * 7); if (s.t > .18) { p.x += (seat.pos.x - p.x) * k; p.z += (seat.pos.z - p.z) * k; } this.heading = wrap(this.heading + wrap(v.heading - this.heading) * k); if (s.t > .55) { this.seq = null; this.enter(v); } return null;
  }
  private vehiclePush(q: THREE.Vector3) {
    near.length = 0; const b = this.box; for (const v of this.ctx.vehicles.within(q.x, q.z, 26, near)) {
      if (this.seq?.v === v || v.spec.kind === 'gondola' || v.userData.noCollide || v.pos.y > q.y + 1.7 || v.pos.y + v.spec.size[1] < q.y + .25) continue; const d = boxDist(v, q.x, q.z, b); if (d.d >= R) continue; const push = Math.min(1.2, R - d.d); q.x += d.nx * push; q.z += d.nz * push;
      const vx = v.vel.x || Math.sin(v.heading) * v.speed, vz = v.vel.z || -Math.cos(v.heading) * v.speed, rel = (vx - this.vel.x) * d.nx + (vz - this.vel.z) * d.nz, into = this.vel.x * d.nx + this.vel.z * d.nz; if (into < 0) { this.vel.x -= d.nx * into; this.vel.z -= d.nz * into; }
      if (rel > 3.2 && this.hitCool <= 0 && Math.hypot(vx, vz) > 2.5) { this.hitCool = .8; this.vel.set(vx * .75 + d.nx * 1.5, Math.min(4.5, 1.2 + rel * .22), vz * .75 + d.nz * 1.5); this.grounded = false; this.ctx.audio.play('thud', { pos: this.pos }); this.damage((rel - 2.5) * (v.spec.mass < 200 ? 1.5 : 5), 'vehicle', v.pos.x, v.pos.z); if ((this.state as string) !== 'dead') this.tumble(); this.pos.copy(q); return; }
    }
  }
  private bodyPhysics(dt: number) {
    if (!dt) return; const w = this.ctx.world, p = this.pos, v = this.vel; let nx = p.x + v.x * dt, nz = p.z + v.z * dt; const h = w.collide(nx, nz, R, p.y + .2, 1, this.h); if (h.hit) { const d = v.x * h.nx + v.z * h.nz; if (d < 0) { v.x -= h.nx * d * 1.3; v.z -= h.nz * d * 1.3; } nx = h.x; nz = h.z; } p.x = nx; p.z = nz;
    const g = w.groundAt(p.x, p.z, p.y + .3, this.g), floor = g.water ? g.y - (this.state === 'dead' ? .35 : 1) : g.y; v.y -= G * dt; p.y += v.y * dt; if (p.y <= floor) { p.y = floor; if (v.y < -3) v.y *= -.2; else v.y = 0; this.grounded = true; const f = Math.exp(-(g.water ? 2 : 3.2) * dt); v.x *= f; v.z *= f; const s = Math.hypot(v.x, v.z); if (s < 2) { const q = Math.max(0, s - 3 * dt) / (s || 1); v.x *= q; v.z *= q; } } else this.grounded = false; this.airV = 0;
  }
  private swim(dt: number, dx: number, dz: number, mag: number) {
    const c = this.ctx, w = c.world, p = this.pos, v = this.vel, top = this.sprinting ? 2.7 : 1.5, k = 1 - Math.exp(-2.5 * dt); v.x += (dx * top * mag - v.x) * k; v.z += (dz * top * mag - v.z) * k; if (mag > .05) this.heading = wrap(this.heading + wrap(Math.atan2(dx, -dz) - this.heading) * Math.min(1, 5 * dt)); this.grounded = true;
    let nx = p.x + v.x * dt, nz = p.z + v.z * dt; const h = w.collide(nx, nz, R, p.y + 1, .6, this.h); nx = h.x; nz = h.z; V.set(nx, p.y + .6, nz); this.vehiclePush(V); if (this.state !== 'swim') return; nx = V.x; nz = V.z; const level = w.isWater(p.x, p.z) ? w.waterLevel(p.x, p.z) : 0;
    if (!w.isWater(nx, nz)) {
      const deck = w.groundAt(nx, nz, level + 1.5, this.g), y = deck.y, up = y - level; if (up < .35) { p.set(nx, y, nz); this.state = 'foot'; return; }
      const l = Math.hypot(v.x, v.z) || 1, fx = nx + v.x / l * .5, fz = nz + v.z / l * .5; if (up < 3.4 && mag > .3 && w.buildingAt(fx, fz) < 0) { const y1 = w.heightAt(fx, fz); this.mantle = { t: 0, x0: p.x, y0: p.y, z0: p.z, x1: fx, y1, z1: fz }; this.figure.play('jump', { fade: .1, restart: true }); return; }
      v.x = v.z = 0; nx = p.x; nz = p.z;
    }
    p.x = nx; p.z = nz; const s = level + c.env.waveHeight(p.x, p.z) - 1.22; p.y += (s - p.y) * Math.min(1, 6 * dt); v.y = 0; this.cold += dt; if (this.cold > 70) { this.sinceHurt = 0; setState(c, { health: Math.max(0, c.state.health - 1.2 * dt) }); if (c.state.health <= 0) this.die(); }
    if (this.cold > 50 && this.cold - dt <= 50) c.ui.toast('The fjord is 6 °C. Get out of the water!');
  }
  private vitals(dt: number) {
    const s = this.ctx.state, moving = Math.hypot(this.vel.x, this.vel.z) > 1; if (this.state === 'foot' || this.state === 'swim') this.stam += (this.sprinting && moving ? (this.state === 'swim' ? -7 : -5.5) : this.state === 'swim' ? 3 : moving ? 9 : 16) * dt; else this.stam += 12 * dt;
    this.stam = Math.max(0, Math.min(100, this.stam)); const r = Math.round(this.stam); if (r !== s.stamina) setState(this.ctx, { stamina: r }); if (this.sinceHurt > 9 && s.health < 50 && s.health > 0) setState(this.ctx, { health: Math.min(50, s.health + 2.5 * dt) });
  }
  private pose(dt: number) {
    const f = this.figure, o = this.object, v = this.vehicle; o.rotation.set(0, -this.heading, 0);
    if (v) {
      const s = this.ctx.vehicles.seat(v, this.state === 'passenger' ? v.userData.place ?? 0 : 0); o.visible = s.pose !== 'hidden' && this.view !== 'first'; o.position.copy(s.pos); const fit = s.pose === 'sit' ? seatFit(v.spec.kind, v.spec.size[1], s.pos.y - v.pos.y) : 1; o.scale.setScalar(fit); if (s.pose === 'sit') o.position.y -= this.state === 'passenger' ? .47 : .07; o.rotation.set(v.pitch, -v.heading, -v.roll, 'YXZ'); if (this.state !== 'dead') f.play(s.pose === 'stand' ? (v.spec.kind === 'escooter' ? 'scooter' : 'idle') : s.pose === 'ride' ? 'ride' : this.state === 'passenger' ? 'sit' : 'drive', { fade: .15 }); f.update(dt); return;
    }
    o.scale.setScalar(1); o.position.copy(this.pos); o.visible = this.view !== 'first' || this.state === 'dead'; const sp = Math.hypot(this.vel.x, this.vel.z); f.aimPitch = this.aiming ? this.pitch : 0;
    if (this.state === 'foot' && this.ctx.state.mode !== 'busted') {
      if (this.act) f.play(this.act.clip, { fade: .08, rate: this.act.rate }); else if (this.seq?.phase === 'in') f.play('idle', { fade: .2 }); else if (!this.grounded && this.vel.y < -4) f.play('fall', { fade: .25 }); else if (!this.grounded && this.airT > 0) { /* jump clip runs */ }
      else if (!this.grounded) f.play(f.clip === 'jump' ? 'jump' : 'fall', { fade: .2 }); else if (this.aiming) f.play('aim', { fade: .12 }); else if (sp > 4.9) f.play('sprint', { fade: .2, rate: sp / GAIT.sprint! }); else if (sp > 2.1) f.play('run', { fade: .2, rate: sp / GAIT.run! }); else if (sp > .25) f.play('walk', { fade: .2, rate: Math.max(.6, sp / GAIT.walk!) }); else f.play('idle', { fade: .25 });
    } else if (this.state === 'swim') f.play(sp > .5 ? 'swim' : 'tread', { fade: .3, rate: sp > .5 ? Math.max(.7, sp / 1.6) : 1 });
    f.update(dt);
  }
}
