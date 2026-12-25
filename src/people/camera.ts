/** Third-person orbit, first person, vehicle chase and cinematic cameras. */
import * as THREE from 'three';
import type { Ctx, Vehicle } from '../core/types.ts';
import type { Player } from './player.ts';

const PI = Math.PI, wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), damp = (a: number, b: number, k: number, dt: number) => b + (a - b) * Math.exp(-k * dt);
export class CameraRig {
  zoom = 3.3; private carZoom = 1; private dist = 3.3; private side = .45; private pivot = new THREE.Vector3(); private look = new THREE.Vector3(); private idle = 9; private fov = 62; private shake = 0; private cine = new THREE.Vector3(); private cineT = 0; private lastHeading = 0; private smoothY = 0; private started = false; private g = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null as any };
  snap() { this.started = false; this.cineT = 0; }
  kick(a: number) { this.shake = Math.min(1, this.shake + a); }
  update(dt: number, ctx: Ctx, p: Player) {
    const i = ctx.input, s = ctx.settings, cam = ctx.camera, v = p.vehicle, playing = ctx.state.mode === 'playing', aim = p.aiming;
    if (playing) {
      const sens = s.mouseSens * (aim ? .55 : 1), lx = i.look.x * sens, ly = i.look.y * sens * (s.invertY ? -1 : 1);
      if (lx || ly) this.idle = 0; else this.idle += dt; p.yaw = wrap(p.yaw + lx); p.pitch = Math.max(-1.35, Math.min(1.25, p.pitch - ly));
      const w = i.wheel + (i.pressed('zoomout') ? 1 : 0) - (i.pressed('zoomin') ? 1 : 0);
      if (w) { if (v) this.carZoom = Math.max(.7, Math.min(2.2, this.carZoom * (w > 0 ? 1.14 : .88))); else this.zoom = Math.max(1.6, Math.min(8, this.zoom * (w > 0 ? 1.16 : .86))); }
      if (i.pressed('camera')) { const o = v ? ['third', 'first', 'cinematic'] as const : ['third', 'first'] as const; p.view = o[(o.indexOf(p.view as any) + 1) % o.length]; this.cineT = 0; }
    }
    if (!v && p.view === 'cinematic') p.view = 'third';
    const back = playing && i.held('lookback') ? PI : 0; let fov = s.fov;
    if (v && p.view === 'cinematic' && !back) { this.cinematic(dt, ctx, v); fov = 42; }
    else if (p.view === 'first') this.first(ctx, p, v, back);
    else if (v) fov += this.chase(dt, ctx, p, v, back);
    else { this.orbit(dt, ctx, p, back, aim); if (aim) fov -= 14; else if (p.sprinting) fov += 5; }
    if (this.shake > .002) { this.shake *= Math.exp(-dt * 5); const a = this.shake * .22; cam.position.x += Math.sin(ctx.time * 71) * a; cam.position.y += Math.sin(ctx.time * 83) * a; cam.rotateZ(Math.sin(ctx.time * 57) * a * .1); }
    this.fov = damp(this.fov, fov, 7, dt); if (Math.abs(cam.fov - this.fov) > .02) { cam.fov = this.fov; cam.updateProjectionMatrix(); } this.started = true;
  }
  private place(ctx: Ctx, px: number, py: number, pz: number, yaw: number, pitch: number, want: number, dt: number, tunnel: boolean, min = .35) {
    const cp = Math.cos(pitch), dx = Math.sin(yaw) * cp, dy = Math.sin(pitch), dz = -Math.cos(yaw) * cp, w = ctx.world; let d = want;
    if (!tunnel) { const f = w.ray(px, py, pz, px - dx * (want + .3), py - dy * (want + .3), pz - dz * (want + .3)); d = Math.max(min, f * (want + .3) - .3); } else d = Math.min(want, 4.5);
    this.dist = !this.started || d < this.dist ? d : damp(this.dist, d, 5, dt); d = this.dist; const cam = ctx.camera; cam.position.set(px - dx * d, py - dy * d, pz - dz * d);
    const g = w.groundAt(cam.position.x, cam.position.z, py, this.g); let floor = g.y + .3; if (g.water) floor = Math.max(floor, ctx.env.waveHeight(cam.position.x, cam.position.z) + g.y + .35); if (cam.position.y < floor) cam.position.y = floor;
    this.look.set(px + dx * 8, py + dy * 8, pz + dz * 8); cam.up.set(0, 1, 0); cam.lookAt(this.look);
  }
  private orbit(dt: number, ctx: Ctx, p: Player, back: number, aim: boolean) {
    const low = p.state === 'swim' ? .95 : p.state === 'ragdoll' || p.state === 'dead' ? .6 : 1.56, y = p.pos.y + low; this.smoothY = this.started && Math.abs(y - this.smoothY) < 3 ? damp(this.smoothY, y, 11, dt) : y;
    this.side = damp(this.side, aim ? .5 : Math.min(.45, this.zoom * .13), 8, dt); const yaw = p.yaw + back, rx = Math.cos(yaw), rz = Math.sin(yaw), w = ctx.world, f = w.ray(p.pos.x, this.smoothY, p.pos.z, p.pos.x + rx * (this.side + .2), this.smoothY, p.pos.z + rz * (this.side + .2)), sd = this.side * (f < 1 ? Math.max(0, f - .35) : 1);
    this.place(ctx, p.pos.x + rx * sd, this.smoothY + (aim ? .06 : 0), p.pos.z + rz * sd, yaw, p.pitch, aim ? 1.55 : this.zoom, dt, p.inTunnel);
  }
  private first(ctx: Ctx, p: Player, v: Vehicle | null, back: number) {
    const cam = ctx.camera; let y = p.pos.y + (p.state === 'swim' ? 1.2 : 1.66), x = p.pos.x, z = p.pos.z;
    if (v) { const seat = ctx.vehicles.seat(v); x = seat.pos.x; z = seat.pos.z; y = seat.pos.y + (seat.pose === 'sit' ? .72 : seat.pose === 'ride' ? .78 : 1.6); if (seat.pose === 'hidden') { x = v.object.position.x; z = v.object.position.z; y = v.object.position.y + v.spec.size[1] * .7; } p.yaw = wrap(p.yaw + wrap(v.heading - this.lastHeading)); this.lastHeading = v.heading; if (this.idle > 1.2 && Math.abs(v.speed) > 2) p.yaw = v.heading + wrap(p.yaw - v.heading) * .92; }
    const yaw = p.yaw + back, cp = Math.cos(p.pitch); cam.position.set(x, y, z); if (!v) { cam.position.x += Math.sin(yaw) * .1; cam.position.z -= Math.cos(yaw) * .1; }
    cam.up.set(0, 1, 0); cam.lookAt(x + Math.sin(yaw) * cp * 9, y + Math.sin(p.pitch) * 9, z - Math.cos(yaw) * cp * 9); if (v) cam.rotateZ(-v.roll * .7);
  }
  /** Returns the extra field of view from speed. */
  private chase(dt: number, ctx: Ctx, p: Player, v: Vehicle, back: number) {
    const [, h, l] = v.spec.size, big = l > 11, sp = Math.abs(v.speed), o = v.object.position, small = l < 2.6; this.lastHeading = v.heading;
    if (this.idle > 1.1 && !p.aiming) { const target = v.speed < -2 ? v.heading + PI : v.heading, k = Math.min(1, sp / 8) * (this.idle > 2 ? 3.6 : 2); p.yaw = wrap(p.yaw + wrap(target - p.yaw) * (1 - Math.exp(-k * dt))); p.pitch = damp(p.pitch, -.17, 1.4 * Math.min(1, sp / 6), dt); }
    if (!this.started) { p.yaw = v.heading; p.pitch = -.17; }
    const up = big ? h * .8 : small ? 1.55 : h * .85 + .35, want = (small ? 3.6 : big ? Math.min(26, l * .8 + 5) : l * .72 + 2.9) * this.carZoom + Math.min(2.4, sp * .055), ty = o.y + up; this.smoothY = this.started && Math.abs(ty - this.smoothY) < 6 ? damp(this.smoothY, ty, 9, dt) : ty;
    this.place(ctx, o.x, this.smoothY, o.z, p.yaw + back, p.pitch, want, dt, p.inTunnel, l * .3); if (sp > 25) this.shake = Math.max(this.shake, Math.min(.05, (sp - 25) * .002));
    return Math.min(16, sp * .34);
  }
  private cinematic(dt: number, ctx: Ctx, v: Vehicle) {
    const o = v.object.position, w = ctx.world, cam = ctx.camera; this.cineT -= dt; const blocked = () => w.ray(this.cine.x, this.cine.y, this.cine.z, o.x, o.y + 1.2, o.z) < .97;
    if (this.cineT <= 0 || this.cine.distanceTo(o) > 85 || (this.cineT < 5 && blocked())) {
      const a = v.heading, ahead = 14 + Math.abs(v.speed) * 2.4;
      for (let n = 0; n < 8; n++) { const side = (n & 1 ? 1 : -1) * (4 + n * 1.2), f = ahead * (1 - n * .1); this.cine.set(o.x + Math.sin(a) * f + Math.cos(a) * side, 0, o.z - Math.cos(a) * f + Math.sin(a) * side); const g = w.groundAt(this.cine.x, this.cine.z, o.y + 2, this.g); this.cine.y = g.y + 1 + (n % 3) * 1.6; if (w.buildingAt(this.cine.x, this.cine.z) < 0 && !blocked()) break; } this.cineT = 7;
    }
    cam.position.copy(this.cine); cam.up.set(0, 1, 0); cam.lookAt(o.x, o.y + v.spec.size[1] * .5, o.z);
  }
}
