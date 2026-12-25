/**
 * Arcade-realistic vehicle dynamics at 60 Hz. Vertical: four springs on heave, pitch and roll (weight transfer, airtime).
 * Horizontal: two friction-limited axles, so cars grip, slide and drift. Boats float on the visible waves.
 */
import * as THREE from 'three';
import { SURF, type Ground, type Hit } from '../core/world.ts';
import type { Ctx, Vehicle, VehicleSpec } from '../core/types.ts';
import type { ModelDef } from './models.ts';

const G = 9.81, clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v;
const GRIP: number[] = []; for (const [k, v] of Object.entries({ water: .3, asphalt: 1, cobble: .88, paved: .92, gravel: .62, dirt: .56, grass: .5, garden: .48, pitch: .6, forest: .42, rock: .62, sand: .45, ballast: .52, scrub: .42, deck: .8, wetland: .35 })) GRIP[(SURF as any)[k]] = v;
export const TWO = new Set(['motorcycle', 'escooter', 'bicycle']); export const FIXED = new Set(['ferry', 'tram', 'train', 'funicular', 'gondola']);

export class Veh implements Vehicle {
  id: number; spec: VehicleSpec; object = new THREE.Object3D(); pos = new THREE.Vector3(); heading = 0; pitch = 0; roll = 0; vel = new THREE.Vector3(); speed = 0;
  mode: Vehicle['mode'] = 'dynamic'; driver: Vehicle['driver'] = 'none'; owner = ''; controls = { throttle: 0, brake: 0, steer: 0, handbrake: false, horn: false };
  health = 100; lights = false; braking = false; siren = false; blinker: Vehicle['blinker'] = 0; locked = false; color = 0xffffff; battery?: number; userData: Record<string, any> = {};
  // simulation state
  yawV = 0; pitchV = 0; rollV = 0; steer = 0; spin = 0; susp = new Float32Array(8); gaps = new Float32Array([0, 0, 0, 0]); contacts = 4; slip = 0; surface = 1; rest = 0; sink = 0; burn = -1; wreck = false; air = 0; accLong = 0; accLat = 0; fallen = 0; lastHit = 0; hitBy = '';
  // drawing
  matrix = new THREE.Matrix4(); paint = new THREE.Color(); lastHeading = 0; def: ModelDef; radius: number; two: boolean; float: boolean; k2: number; shine = 0; wheelR: number;
  constructor(id: number, spec: VehicleSpec, def: ModelDef) { this.id = id; this.spec = spec; this.def = def; const [w, h, l] = spec.size; this.radius = Math.hypot(w, h, l) / 2; this.two = TWO.has(spec.kind); this.wheelR = def.wheels[0]?.r ?? .3; this.float = spec.kind === 'boat' || spec.kind === 'ferry'; this.k2 = (l * l + w * w) / 12 * (this.two ? 1.6 : 1.05); }
  sync() { const o = this.object; o.position.copy(this.pos); if (this.two) o.position.y += Math.abs(Math.sin(this.roll)) * (this.driver === 'none' && this.fallen ? .1 : .03); o.rotation.set(this.pitch, -this.heading, -this.roll, 'YXZ'); o.updateMatrix(); this.matrix.copy(o.matrix); }
  get mass() { return this.spec.mass + (this.two && this.driver !== 'none' ? 78 : 0); }
}
export interface World2 { crash(v: Veh, impulse: number, x: number, z: number, other?: Veh): void; hurt(v: Veh, amount: number, by?: string): void }

const g: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null }, hit: Hit = { x: 0, z: 0, nx: 0, nz: 0, hit: false, building: -1, collider: null }, SX = [-1, 1, -1, 1], SZ = [1, 1, -1, -1];
const N = new Float32Array(4);

/** Wheel contacts, body springs and tyre forces for cars, vans, buses and two-wheelers. */
export function stepRoad(v: Veh, dt: number, ctx: Ctx, out: World2) {
  const s = v.spec, c = v.controls, W = ctx.world, U = ctx.env.uniforms, two = v.two, n = two ? 2 : 4, hb = s.wheelbase / 2, ht = s.track / 2, [w, h, L] = s.size, driven = v.driver !== 'none', p = v.pos, V = v.vel;
  const sin = Math.sin(v.heading), cos = Math.cos(v.heading), fx = sin, fz = -cos, rx = cos, rz = sin, sag = s.mass > 5000 ? .09 : two ? .05 : .1, wn = Math.sqrt(G / sag), cd = 2 * .42 * wn;
  let contacts = 0, water = 0, nx = 0, nz = 0, ny = 0, mu = 0, tunnel = false, top = -1e9;
  const sp = Math.sin(v.pitch), sr = two ? 0 : Math.sin(v.roll); let heave = 0, tp = 0, tr = 0;
  for (let i = 0; i < n; i++) {
    const f = two ? (i ? -hb : hb) : SZ[i] * hb, q = two ? 0 : SX[i] * ht, x = p.x + fx * f + rx * q, z = p.z + fz * f + rz * q; W.groundAt(x, z, p.y + .5, g);
    const gy = g.water ? -14 : g.y, gap = p.y + f * sp - q * sr - gy, rate = clamp((gap - v.gaps[i]) / dt, -9, 9); if (g.water) water++; let a = 0;
    if (gap < sag) {
      a = G / n * (1 - gap / sag) - cd / n * rate * (rate < 0 ? 1 : .8); if (gap < -.13) a += (-.13 - gap) * 900 / n; a = clamp(a, 0, 16 * G / n); if (a > 0) { contacts++; nx += g.nx; ny += g.ny; nz += g.nz; mu += GRIP[g.surface] ?? .8; if (g.deck === 'tunnel') tunnel = true; v.surface = g.surface; }
      // steep banks act like walls
      if (g.ny < .66 && !g.deck && gap < 0) { const l = Math.hypot(g.nx, g.nz), ax = g.nx / l, az = g.nz / l, vn = V.x * ax + V.z * az; if (vn < 0) { V.x -= ax * vn * 1.15; V.z -= az * vn * 1.15; if (vn < -3) out.crash(v, -vn, x, z); } p.x += ax * .04; p.z += az * .04; }
    }
    v.gaps[i] = gap; N[i] = a; heave += a; tp += a * f; tr -= a * q; top = Math.max(top, gy); const vis = clamp(-gap, -.11, .1); v.susp[i] = vis;
  }
  V.y += (heave - G) * dt; v.contacts = contacts; const on = contacts / n;
  if (p.y < top - .32 && contacts) { const up = top - .32 - p.y; if (up < 1.4) { p.y += up; if (V.y < 0) { if (V.y < -7) out.crash(v, -V.y * .7, p.x, p.z); V.y *= -.1; } } }
  if (two && on && v.wheelR < .2 && Math.abs(v.speed) > 1.2) { const rough = v.surface === SURF.cobble ? 1 : v.surface === SURF.asphalt || v.surface === SURF.paved ? .12 : .7, k = rough * Math.min(1, Math.abs(v.speed) / 5); v.pitchV += (Math.random() - .5) * k * .9; V.y += Math.random() < .12 * k ? .45 * k : 0; }
  const kp2 = (L * L + h * h) / 12, kr2 = (w * w + h * h) / 12, hc = Math.min(.62, h * .33);
  v.pitchV += (tp + v.accLong * hc * on * .8) / kp2 * dt; v.pitchV *= 1 - (on ? .4 : .05) * dt; v.pitch = clamp(v.pitch + v.pitchV * dt, -1.2, 1.2);
  if (two) { const lean = driven || Math.abs(v.speed) > 3 && !v.fallen ? clamp(Math.atan(v.speed * v.yawV / G), -.85, .85) : v.fallen ? 1.42 * v.fallen : -.13; v.roll += (lean - v.roll) * Math.min(1, dt * (driven ? 9 : 5)); if (driven) v.fallen = 0; }
  else { v.rollV += (tr - v.accLat * hc * on * .22) / kr2 * dt; v.rollV *= 1 - (on ? .4 : .05) * dt; v.roll = clamp(v.roll + v.rollV * dt, -1.3, 1.3); }
  if (on) v.air = 0; else v.air += dt;

  // horizontal forces
  let vl = V.x * fx + V.z * fz, vs = V.x * rx + V.z * rz; const v0l = vl, v0s = vs, av = Math.abs(vl);
  if (contacts) { mu /= contacts; const cob = v.surface === SURF.cobble || v.surface === SURF.paved || v.surface === SURF.deck; if (!tunnel) mu *= (1 - U.uWet.value * (cob ? .34 : .24)) * (1 - U.uSnow.value * .5); mu *= s.grip; const l = 1 / Math.max(.3, ny / contacts); nx = nx / contacts * l; nz = nz / contacts * l; }
  const lim = mu * G * on;
  const maxSteer = Math.min(s.steer, Math.atan(s.wheelbase * mu * G * (v.wheelR < .2 ? .55 : 1.05) / Math.max(6, av * av)) + (two ? .02 : .055)), slipA = av > 4 ? Math.atan2(vs, av) : 0, want = clamp(c.steer * maxSteer + (driven ? clamp(slipA * .55, -.4, .4) * Math.sign(vl || 1) : 0), -s.steer, s.steer); v.steer += clamp(want - v.steer, -dt * (3.4 - Math.min(1.6, av * .04)), dt * (3.4 - Math.min(1.6, av * .04)));
  if (contacts) {
    vl += G * (nx * fx + nz * fz) * dt * on; vs += G * (nx * rx + nz * rz) * dt * on;
    const dead = v.health <= 0 || v.wreck || v.sink > .5, cap0 = v.userData.cap as number | undefined, thr = dead ? 0 : v.userData.hold && !c.brake && !c.handbrake ? 1 : c.throttle, top = cap0 ? s.topSpeed * 1.5 : s.topSpeed, rev = Math.min(two ? 2 : 11, top * .35); let a = 0;
    if (thr > 0) a = s.accel * thr * (vl < 9 ? 1.3 - vl * .033 : 1) * Math.max(0, 1 - Math.pow(Math.max(0, vl) / top, 2.2)); else if (thr < 0) a = s.accel * .75 * thr * Math.max(0, 1 + Math.min(0, vl) / rev);
    const up = -(nx * fx + nz * fz); if (thr > .1 && up > .03 && vl < 9 && top > 5.4) a = Math.max(a, (Math.min(up, .3) * G + 1.1 * thr) * Math.min(1, 1.5 - vl / 9));   // low gear on steep lanes
    if (cap0) a = Math.min(a, Math.max(-3.5, (cap0 - vl) * 8));      // speed governor of rental scooters, also downhill
    const cap = lim * (two ? .8 : .72); let use = 0; if (Math.abs(a) > cap) { v.slip = Math.max(v.slip, Math.min(1, (Math.abs(a) / Math.max(.1, cap) - 1) * 1.5)); a = Math.sign(a) * cap * .92; } use = lim > .1 ? Math.abs(a) / lim : 0; vl += a * dt;
    let br = c.brake * Math.min(s.brake, lim * .97) + (c.handbrake ? lim * .42 : 0) + (thr === 0 ? (v.driver === 'none' ? 1.2 : .45) : 0) + (dead ? 1.5 : 0); const hold = thr === 0 && av < .6 && !(Math.abs(c.steer) > 2); if (hold) br = Math.max(br, lim * .8); br += .1 + av * av * .0011 * (s.mass > 5000 ? .6 : 1); const dv = br * dt; vl = Math.abs(vl) <= dv ? 0 : vl - Math.sign(vl) * dv; if (c.brake) use = Math.max(use, c.brake * Math.min(1, s.brake / Math.max(1, lim)) * .85);
    // axles: cancel sideways velocity within the friction circle
    const Nf = two ? N[0] : N[0] + N[1], Nr = two ? N[1] : N[2] + N[3], Nt = Nf + Nr || 1, ff = Nf / Nt, sd = Math.sin(v.steer), cs = Math.cos(v.steer), side = Math.sqrt(Math.max(.12, 1 - use * use)), k2 = v.k2, i1 = 1 / (1 + hb * hb / k2); let jf = 0, jr = 0;
    const slideF = Math.abs((vs + v.yawV * hb) * cs - vl * sd), slideR = Math.abs(vs - v.yawV * hb), mf = lim * ff * 2 * .5 * side * (slideF > 2.5 ? .86 : 1) * dt * 1.0, spinning = thr > .6 && v.slip > .3 && s.accel > 5, mr = lim * (1 - ff) * side * (slideR > 2.2 ? .84 : 1) * (c.handbrake && av > 2 ? .4 : 1) * (spinning ? .72 : 1) * dt;
    for (let it = 0; it < 3; it++) {
      let u = (vs + v.yawV * hb) * cs - vl * sd, j = clamp(jf - u * i1 * .62, -mf, mf) - jf; jf += j; vs += j * cs; vl -= j * sd * .55; v.yawV += j * cs * hb / k2;
      u = vs - v.yawV * hb; j = clamp(jr - u * i1 * .62, -mr, mr) - jr; jr += j; vs += j; v.yawV -= j * hb / k2;
    }
    v.slip = Math.max(v.slip * (1 - dt * 6), av > 3 ? clamp((Math.max(slideF * .6, slideR) - 1.6) / 5, 0, 1) : 0, c.handbrake && av > 4 ? .5 : 0, c.brake > .9 && av > 9 && s.brake >= lim * .97 ? .35 : 0);
    v.yawV *= 1 - .6 * dt; if (av < .3 && !thr) v.yawV *= .8;
  } else v.slip = 0;
  v.accLong += (clamp((vl - v0l) / dt, -14, 14) - v.accLong) * .25; v.accLat += (clamp((vs - v0s) / dt + 0, -14, 14) - v.accLat) * .25;
  V.x = fx * vl + rx * vs; V.z = fz * vl + rz * vs; v.speed = vl; v.heading += v.yawV * dt; if (v.heading > Math.PI) v.heading -= 2 * Math.PI; else if (v.heading < -Math.PI) v.heading += 2 * Math.PI;
  p.x = clamp(p.x + V.x * dt, -4085, 4085); p.z = clamp(p.z + V.z * dt, -4085, 4085); p.y += V.y * dt; v.spin += vl * dt / (v.def.wheels[0]?.r ?? .3); v.braking = c.brake > .05 && vl > -.5 || c.handbrake;

  // water: float a moment, then go down nose first
  if (water >= n - 1 && p.y < .4 + W.waterLevel(p.x, p.z)) {
    const lvl = ctx.env.waveHeight(p.x, p.z); if (p.y < lvl + .1) {
      if (!v.sink) { ctx.audio.play('splash', { pos: p }); V.multiplyScalar(.5); v.userData.splash = true; } v.sink += dt; const t = v.sink, buoy = two ? .4 : t < 3.5 ? 1.15 : Math.max(.55, 1.15 - (t - 3.5) * .13), depth = clamp((lvl + .1 - p.y) / Math.max(.5, h * .5), 0, 1.3); V.y += G * depth * buoy * dt; V.y *= 1 - 1.8 * dt; V.x *= 1 - 1.4 * dt; V.z *= 1 - 1.4 * dt; v.yawV *= 1 - 1.5 * dt; v.pitch += ((t > 2.5 ? -.42 : -.08) - v.pitch) * dt * .8; v.roll += (.1 * Math.sin(t) - v.roll) * dt; v.pitchV *= .9; v.rollV *= .9; if (t > 2) v.lights = v.lights && t < 5; if (t > 3) v.health = 0;
      const sh = W.shore(p.x, p.z); if (sh > -w * .6) { const e = 2, gx = W.shore(p.x + e, p.z) - W.shore(p.x - e, p.z), gz = W.shore(p.x, p.z + e) - W.shore(p.x, p.z - e), l = Math.hypot(gx, gz) || 1; p.x -= gx / l * dt * 3; p.z -= gz / l * dt * 3; }
    }
  } else if (contacts > n / 2) v.sink = 0;
  walls(v, dt, ctx, out, .3);
  if (p.y < -16) p.y = -16;
}
/** Push a body made of circles out of buildings and colliders, with sliding and spin. */
export function walls(v: Veh, _dt: number, ctx: Ctx, out: World2, lift: number) {
  const [w, h, L] = v.spec.size, r = Math.max(.2, w * .48), reach = Math.max(0, L / 2 - r), m = Math.max(1, Math.ceil(reach / (r * 1.1))), p = v.pos, V = v.vel, k2 = v.k2; if (v.sink > 4) return;
  for (let i = -m; i <= m; i++) {
    const o = i / m * reach, fx = Math.sin(v.heading), fz = -Math.cos(v.heading), cx = p.x + fx * o, cz = p.z + fz * o; ctx.world.collide(cx, cz, r, p.y + lift + o * Math.sin(v.pitch), Math.max(.5, Math.min(h, 3) - lift - .1), hit); if (!hit.hit) continue;
    const dx = hit.x - cx, dz = hit.z - cz, nx = hit.nx, nz = hit.nz, qx = cx - nx * r - p.x, qz = cz - nz * r - p.z, lever = -qz * nx + qx * nz, u = V.x - v.yawV * qz, q = V.z + v.yawV * qx, vn = u * nx + q * nz, data = hit.collider?.data;
    if (data?.knock && Math.abs(vn) > 3 && v.mass > 400) { data.knock(V.x, V.z, v); V.x *= .93; V.z *= .93; out.crash(v, Math.min(4, -vn * .2), cx, cz); continue; }
    p.x += dx; p.z += dz; v.heading += clamp((dx * -qz + dz * qx) / k2 * .6, -.04, .04);
    if (vn < 0) { const e = vn < -4 ? .22 : 0, j = -(1 + e) * vn / (1 + lever * lever / k2); V.x += nx * j; V.z += nz * j; v.yawV += j * lever / k2; const tx = -nz, tz = nx, lt = -qz * tx + qx * tz, vt = (V.x - v.yawV * qz) * tx + (V.z + v.yawV * qx) * tz, jt = clamp(-vt / (1 + lt * lt / k2), -j * .3, j * .3); V.x += tx * jt; V.z += tz * jt; v.yawV += jt * lt / k2; if (vn < -2.2) out.crash(v, -vn, cx - nx * r, cz - nz * r); }
  }
  v.speed = V.x * Math.sin(v.heading) - V.z * Math.cos(v.heading);
}
/** Boats: buoyancy on the visible waves, thrust, keel and rudder, shoreline contact. */
export function stepBoat(v: Veh, dt: number, ctx: Ctx, out: World2) {
  const s = v.spec, c = v.controls, [w, h, L] = s.size, p = v.pos, V = v.vel, W = ctx.world, wave = ctx.env.waveHeight, sin = Math.sin(v.heading), cos = Math.cos(v.heading), fx = sin, fz = -cos, rx = cos, rz = sin, hl = L * .38, hw = w * .38;
  const a = wave(p.x + fx * hl, p.z + fz * hl), b = wave(p.x - fx * hl, p.z - fz * hl), l = wave(p.x - rx * hw, p.z - rz * hw), r = wave(p.x + rx * hw, p.z + rz * hw); let vl = V.x * fx + V.z * fz, vs = V.x * rx + V.z * rz;
  const plane = clamp(vl / s.topSpeed, 0, 1), fast = s.topSpeed > 12, dead = v.health <= 0, tyT = (a + b + l + r) / 4 + (fast ? plane * .16 : 0) - (v.sink ? v.sink * .5 : 0), tp = Math.atan2(a - b, hl * 2) + (fast ? Math.sin(Math.min(1, plane * 1.25) * Math.PI) * .1 + plane * .025 : 0) + v.accLong * .008, tr = Math.atan2(l - r, hw * 2) + clamp(v.yawV * vl * .028, -.4, .4);
  const inAir = p.y > tyT + .35; if (inAir) V.y -= G * dt; else { V.y += ((tyT - p.y) * 26 - V.y * 6.5) * dt; } p.y += V.y * dt;
  v.pitchV += ((tp - v.pitch) * 14 - v.pitchV * 4.6) * dt; v.pitch += v.pitchV * dt; v.rollV += ((tr - v.roll) * 12 - v.rollV * 3.6) * dt; v.roll += v.rollV * dt;
  const v0 = vl, thr = dead || inAir ? 0 : c.throttle, dragK = s.accel / (s.topSpeed * s.topSpeed); if (thr > 0) vl += s.accel * thr * dt; else if (thr < 0) vl += s.accel * .45 * thr * dt; vl -= (Math.sign(vl) * vl * vl * dragK * .9 + vl * .06 + c.brake * clamp(vl, -1, 1) * s.brake) * dt; vs *= Math.exp(-dt * (fast ? 1.7 : 2.6));
  v.steer += clamp(c.steer - v.steer, -dt * 2.5, dt * 2.5); const auth = clamp(Math.abs(vl) / (s.topSpeed * .25), 0, 1) * Math.sign(vl || 1) * .75 + Math.abs(thr) * .35, rate = v.steer * auth * s.steer * 7.5 / Math.sqrt(L); v.yawV += (rate - v.yawV) * Math.min(1, dt * (fast ? 2.4 : 1.1)); v.heading += v.yawV * dt;
  if (v.driver === 'none') { const U = ctx.env.uniforms.uWind.value; vs += (U.x * rx + U.y * rz) * .01 * dt; v.yawV *= 1 - dt; }
  v.accLong += ((vl - v0) / dt - v.accLong) * .1; V.x = fx * vl + rx * vs; V.z = fz * vl + rz * vs; p.x = clamp(p.x + V.x * dt, -4085, 4085); p.z = clamp(p.z + V.z * dt, -4085, 4085); v.speed = vl; v.slip = Math.abs(vl) > 1.5 ? plane : 0; if (v.heading > Math.PI) v.heading -= 2 * Math.PI; else if (v.heading < -Math.PI) v.heading += 2 * Math.PI;
  // shoreline and quay walls: sample the outline of the hull
  for (let i = 0; i < 5; i++) { const o = (i / 4 - .5) * L * .9, rad = i === 0 || i === 4 ? w * .22 : w * .48, x = p.x + fx * o, z = p.z + fz * o, sh = W.shore(x, z) + rad; if (sh <= 0) continue; const e = 1.5, gx = W.shore(x + e, z) - W.shore(x - e, z), gz = W.shore(x, z + e) - W.shore(x, z - e), gl = Math.hypot(gx, gz); if (gl < 1e-4) continue; const nx = -gx / gl, nz = -gz / gl; p.x += nx * Math.min(sh, .6); p.z += nz * Math.min(sh, .6); const qx = fx * o, qz = fz * o, lever = -qz * nx + qx * nz, vn = (V.x - v.yawV * qz) * nx + (V.z + v.yawV * qx) * nz; if (vn < 0) { const j = -1.12 * vn / (1 + lever * lever / v.k2); V.x += nx * j; V.z += nz * j; v.yawV += clamp(j * lever / v.k2, -1, 1); if (vn < -3) out.crash(v, -vn, x, z); } }
  walls(v, dt, ctx, out, .4); v.braking = false; if (dead) { v.sink += dt; }
  void h;
}

/** Oriented boxes in the ground plane; returns penetration and normal from b to a, or null. */
const sat = { nx: 0, nz: 0, pen: 0, x: 0, z: 0 };
function overlap(a: Veh, b: Veh) {
  const dx = a.pos.x - b.pos.x, dz = a.pos.z - b.pos.z, ha = [a.spec.size[0] / 2, a.spec.size[2] / 2], hb = [b.spec.size[0] / 2, b.spec.size[2] / 2], A = [Math.cos(a.heading), Math.sin(a.heading), Math.sin(a.heading), -Math.cos(a.heading)], B = [Math.cos(b.heading), Math.sin(b.heading), Math.sin(b.heading), -Math.cos(b.heading)]; let best = 1e9;
  for (let i = 0; i < 4; i++) { const S = i < 2 ? A : B, k = (i & 1) * 2, ax = S[k], az = S[k + 1], d = dx * ax + dz * az, ra = ha[0] * Math.abs(A[0] * ax + A[1] * az) + ha[1] * Math.abs(A[2] * ax + A[3] * az), rb = hb[0] * Math.abs(B[0] * ax + B[1] * az) + hb[1] * Math.abs(B[2] * ax + B[3] * az), pen = ra + rb - Math.abs(d); if (pen <= 0) return null; if (pen < best) { best = pen; const g = d < 0 ? -1 : 1; sat.nx = ax * g; sat.nz = az * g; } }
  let x = 0, z = 0, n = 0; const corners = (v: Veh, V: number[], hv: number[], o: Veh, O: number[], ho: number[]) => { for (let i = 0; i < 4; i++) { const sx = i & 1 ? 1 : -1, sz = i & 2 ? 1 : -1, px = v.pos.x + V[0] * hv[0] * sx + V[2] * hv[1] * sz, pz = v.pos.z + V[1] * hv[0] * sx + V[3] * hv[1] * sz, ex = px - o.pos.x, ez = pz - o.pos.z; if (Math.abs(ex * O[0] + ez * O[1]) < ho[0] + .05 && Math.abs(ex * O[2] + ez * O[3]) < ho[1] + .05) { x += px; z += pz; n++; } } };
  corners(a, A, ha, b, B, hb); corners(b, B, hb, a, A, ha); if (n) { sat.x = x / n; sat.z = z / n; } else { sat.x = (a.pos.x + b.pos.x) / 2; sat.z = (a.pos.z + b.pos.z) / 2; } sat.pen = best; return sat;
}
/** Vehicle against vehicle with impulses. Kinematic ones are immovable until the blow is strong enough to take them from their owner. */
export function pairs(list: Veh[], out: World2) {
  for (const a of list) {
    if (a.mode !== 'dynamic' || a.sink > 1) continue;
    for (const b of list) {
      if (a === b || b.sink > 1 || b.mode === 'dynamic' && b.id < a.id || b.userData.ghost || a.userData.ghost) continue; const R = a.radius + b.radius; if (Math.abs(a.pos.x - b.pos.x) > R || Math.abs(a.pos.z - b.pos.z) > R || a.pos.y > b.pos.y + b.spec.size[1] || b.pos.y > a.pos.y + a.spec.size[1]) continue; const c = overlap(a, b); if (!c) continue;
      if (b.mode === 'kinematic') { b.vel.x = Math.sin(b.heading) * b.speed; b.vel.z = -Math.cos(b.heading) * b.speed; }
      const { nx, nz } = c, fixed = FIXED.has(b.spec.kind) || b.userData.rail, ma = a.mass, mb = b.mass, ax = c.x - a.pos.x, az = c.z - a.pos.z, bx = c.x - b.pos.x, bz = c.z - b.pos.z, la = -az * nx + ax * nz, lb = -bz * nx + bx * nz, rvx = a.vel.x - a.yawV * az - b.vel.x + b.yawV * bz, rvz = a.vel.z + a.yawV * ax - b.vel.z - b.yawV * bx, vn = rvx * nx + rvz * nz;
      if (!fixed && b.mode !== 'dynamic' && (-vn * Math.min(1, ma / mb) > 1.4 || b.mode === 'parked' && -vn > .3)) { b.mode = 'dynamic'; b.rest = 0; if (b.driver !== 'player') { b.controls.throttle = 0; b.controls.brake = b.driver === 'ai' ? 1 : .4; b.controls.handbrake = b.driver === 'none'; } if (b.two && b.driver === 'none') b.fallen = nx * Math.cos(b.heading) + nz * Math.sin(b.heading) > 0 ? -1 : 1; }
      const free = b.mode === 'dynamic', ia = 1 / ma, ib = free ? 1 / mb : 0, share = ia / (ia + ib), pen = Math.min(c.pen, .5); a.pos.x += nx * pen * share; a.pos.z += nz * pen * share; if (free) { b.pos.x -= nx * pen * (1 - share); b.pos.z -= nz * pen * (1 - share); }
      if (vn >= 0) continue; const e = vn < -3 ? .18 : 0, j = -(1 + e) * vn / (ia + ib + la * la / a.k2 * ia + (free ? lb * lb / b.k2 * ib : 0)); a.vel.x += nx * j * ia; a.vel.z += nz * j * ia; a.yawV = clamp(a.yawV + j * la * ia / a.k2, -5, 5); if (free) { b.vel.x -= nx * j * ib; b.vel.z -= nz * j * ib; b.yawV = clamp(b.yawV - j * lb * ib / b.k2, -5, 5); b.rest = 0; }
      const tx = -nz, tz = nx, vt = rvx * tx + rvz * tz, jt = clamp(-vt / (ia + ib) * .5, -j * .25, j * .25); a.vel.x += tx * jt * ia; a.vel.z += tz * jt * ia; if (free) { b.vel.x -= tx * jt * ib; b.vel.z -= tz * jt * ib; }
      const da = j * ia, db = j / mb; if (da > 1.4) out.crash(a, da, c.x, c.z, b); if (db > 1.4) out.crash(b, db, c.x, c.z, a);
    }
  }
}
