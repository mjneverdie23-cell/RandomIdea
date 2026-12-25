/** Vehicle service: specs, spawning, simulation, damage and drawing. See docs/progress/vehicles.md. */
import * as THREE from 'three';
import type { Ctx, SpawnOpts, System, Vehicle, VehicleService } from '../core/types.ts';
import { Fx } from './fx.ts';
import { loadModel } from './loader.ts';
import { buildModel } from './models.ts';
import { FIXED, pairs, stepBoat, stepRoad, Veh, type World2 } from './physics.ts';
import { VehicleRenderer } from './render.ts';
import { Scooters } from './scooters.ts';
import { SPECS } from './specs.ts';

const v3 = new THREE.Vector3();
export function create(): System {
  let ctx: Ctx, R: VehicleRenderer, fx: Fx, scooters: Scooters, nextId = 1; const list: Veh[] = [], all = new Set<Vehicle>(), specs = new Map(SPECS.map(s => [s.id, s])), pedCool = new WeakMap<object, number>();

  const out: World2 = {
    crash(v, impulse, x, z, other) {
      if (ctx.time - v.lastHit < .12) return; v.lastHit = ctx.time; if (other) v.hitBy = other.driver === 'player' ? 'player' : 'ai';
      const strong = Math.max(0, impulse - 2.6); if (strong > 0 && v.spec.kind !== 'boat') out.hurt(v, strong * strong * .1 + strong * .6, v.driver === 'player' || other?.driver === 'player' ? 'player' : 'ai'); else if (strong > 0) out.hurt(v, strong * 1.5);
      if (impulse > 3) for (let i = 0; i < Math.min(14, impulse * 1.5); i++) fx.emit('spark', x, v.pos.y + .5, z, (Math.random() - .5) * 6 - v.vel.x * .1, Math.random() * 3.5, (Math.random() - .5) * 6 - v.vel.z * .1);
      ctx.bus.emit('vehicle:crash', { vehicle: v, impulse, x, z }); if (v.driver === 'player' && other && other.driver === 'ai' && !other.userData.friend && impulse > 3) ctx.bus.emit('crime', { type: other.spec.tags?.includes('police') ? 'police' : 'crash', severity: other.spec.tags?.includes('police') ? 2 : 1, x, z });
    },
    hurt(v, amount, by) { if (v.wreck || FIXED.has(v.spec.kind) || v.userData.invincible) return; if (by) v.hitBy = by; v.health = Math.max(0, v.health - amount * (v.spec.mass > 5000 ? .45 : v.spec.kind === 'escooter' || v.spec.kind === 'bicycle' ? 0 : 1)); v.userData.damage = Math.min(.9, Math.max(v.userData.damage ?? 0, (100 - v.health) / 105)); if (v.health <= 0 && v.burn < 0) v.burn = v.two || v.spec.kind === 'boat' ? 4 : 6.5; },
  };
  const explode = (v: Veh) => {
    v.wreck = true; v.health = 0; v.burn = 0; v.userData.damage = 1; v.lights = false; v.siren = false; v.blinker = 0; const p = v.pos; if (v.mode !== 'dynamic') v.mode = 'dynamic'; v.vel.y += 5.5; v.rollV += (Math.random() - .5) * 3; v.pitchV += (Math.random() - .5) * 2; v.contacts = 0; fx.burst(p.x, p.y, p.z, v.two ? .6 : v.spec.mass > 5000 ? 1.6 : 1); ctx.audio.play('explosion', { pos: p, vol: 1 });
    ctx.bus.emit('vehicle:destroyed', { vehicle: v }); if (v.hitBy === 'player' || v.driver === 'player') ctx.bus.emit('crime', { type: 'explosion', severity: 4, x: p.x, z: p.z });
    for (const o of list) { const d = o.pos.distanceTo(p); if (o === v || d > 11 || FIXED.has(o.spec.kind)) continue; const k = 1 - d / 11, f = v3.copy(o.pos).sub(p).normalize().multiplyScalar(k * 9 * Math.min(1, 1500 / o.mass)); if (o.mode !== 'dynamic') o.mode = 'dynamic'; o.vel.add(f); o.vel.y += k * 2.5; out.hurt(o, k * 85, v.hitBy); }
    for (const q of ctx.people.within(p.x, p.z, 8)) { const d = q.pos.distanceTo(p); ctx.people.hit(q, v3.copy(q.pos).sub(p).setY(1).normalize().multiplyScalar(9 * (1 - d / 10)).clone(), 90 * (1 - d / 9), v.hitBy === 'player' ? 'player' : 'ai'); }
    const P = ctx.player, d = P.pos.distanceTo(p); if (P.state === 'foot' && d < 8) P.damage(80 * (1 - d / 8), 'explosion');
  };
  /** Passengers: beside the driver, then in rows behind; on a motorcycle on the back. */
  const beside = (v: Vehicle, p: THREE.Vector3, n: number) => { const k = v.spec.kind, [w, , l] = v.spec.size; if ((v as Veh).two) { p.z += .42 * n; p.y += .06; return; } if (k === 'boat') { p.x = n % 2 ? Math.max(.35, -p.x) : -.35; p.z += n > 1 ? .9 * (n >> 1) : 0; return; } if (k === 'bus') { p.x = w * (n % 2 ? .28 : -.28); p.z = Math.min(l * .38, -l * .22 + .9 * (n >> 1)); return; } if (k === 'tram' || k === 'train' || k === 'ferry' || k === 'funicular' || k === 'gondola') { p.z += (n % 2 ? .85 : -.85) * ((n + 1) >> 1); return; } p.x = n > 3 ? 0 : n % 2 ? -p.x : p.x; if (n > 1 && k === 'car') p.z += .86; else if (n > 1) p.x *= .1; };
  const service: VehicleService = {
    specs, all,
    spawn(id, x, z, heading, o: SpawnOpts = {}) {
      const s = specs.get(id); if (!s) throw new Error(`unknown vehicle ${id}`); const v = new Veh(nextId++, s, R.def(id)), c = s.colors ?? [0xffffff]; v.heading = v.lastHeading = heading; v.color = o.color ?? c[Math.floor(Math.random() * c.length)]; v.paint.setHex(v.color); v.mode = o.mode ?? 'dynamic'; v.driver = o.driver ?? 'none'; v.owner = o.owner ?? ''; v.locked = !!o.locked; if (s.sound === 'electric') v.battery = 60 + Math.random() * 40;
      const g = ctx.world.groundAt(x, z, o.y ?? Infinity); v.pos.set(x, o.y ?? (v.float ? ctx.env.waveHeight(x, z) : g.y), z); if (!v.float && !FIXED.has(s.kind) && !g.water) { const hb = Math.max(.4, s.wheelbase / 2), ht = Math.max(.3, s.track / 2), sx = Math.sin(heading), cz = Math.cos(heading), y = v.pos.y, h = (f: number, r: number) => ctx.world.groundAt(x + sx * f + cz * r, z - cz * f + sx * r, y + .8).y; const f = h(hb, 0), b = h(-hb, 0), l = h(0, -ht), r = h(0, ht); v.pitch = Math.atan2(f - b, hb * 2); if (!v.two) v.roll = Math.atan2(l - r, ht * 2); if (o.y === undefined) v.pos.y = Math.max((f + b) / 2, g.y - .1); }
      if (v.two && v.driver === 'none') v.roll = -.13; v.sync(); list.push(v); all.add(v); ctx.scene.add(v.object); return v;
    },
    remove(v) { const i = list.indexOf(v as Veh); if (i < 0) return; list[i] = list[list.length - 1]; list.pop(); all.delete(v); ctx.scene.remove(v.object); if (ctx.player.vehicle === v) ctx.player.exit(); },
    nearest(x, z, r, filter) { let b: Veh | null = null, bd = r * r; for (const v of list) { const d = (v.pos.x - x) ** 2 + (v.pos.z - z) ** 2; if (d < bd && (!filter || filter(v))) { bd = d; b = v; } } return b; },
    within(x, z, r, o = []) { o.length = 0; const q = r * r; for (const v of list) if ((v.pos.x - x) ** 2 + (v.pos.z - z) ** 2 < q) o.push(v); return o; },
    createModel(id, color) { const s = specs.get(id); if (!s) throw new Error(`unknown vehicle ${id}`); return R.standalone(id, new THREE.Color(color ?? s.colors?.[0] ?? 0xffffff)); },
    exitPoint(v) {
      const s = v.spec, V = v as Veh, seat = V.def?.seat ?? [0, 0, 0], sx = Math.sin(v.heading), cz = Math.cos(v.heading), at = (lx: number, lz: number) => new THREE.Vector3(v.pos.x + cz * lx - sx * lz, v.pos.y, v.pos.z + sx * lx + cz * lz), W = ctx.world;
      if (s.kind === 'boat') { let best: THREE.Vector3 | null = null, bd = -1e9; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, q = new THREE.Vector3(v.pos.x + Math.cos(a) * (s.size[2] / 2 + 1.6), 0, v.pos.z + Math.sin(a) * (s.size[2] / 2 + 1.6)), sh = W.shore(q.x, q.z); if (sh > bd) { bd = sh; best = q; } } const q = bd > .3 ? best! : at(-s.size[0] / 2 - .8, 0); q.y = W.groundAt(q.x, q.z).y; return q; }
      const hw = s.size[0] / 2 + (V.two ? .35 : .55), tries: [number, number][] = [[-hw, seat[2]], [hw, seat[2]], [-hw, seat[2] + 1.4], [hw, seat[2] + 1.4], [0, s.size[2] / 2 + .7], [0, -s.size[2] / 2 - .7]]; let first: THREE.Vector3 | null = null;
      for (const [a, b] of tries) { const q = at(a, b), h = W.collide(q.x, q.z, .3, v.pos.y + .3, 1.4); q.y = W.groundAt(q.x, q.z, v.pos.y + .8).y; first ??= q; if (!h.hit && Math.abs(q.y - v.pos.y) < 1.4 && !W.isWater(q.x, q.z)) return q; } return first!;
    },
    seat(v, place = 0) { const d = (v as Veh).def; if (!d) return { pos: v.pos.clone(), pose: 'sit' }; const p = new THREE.Vector3(...d.seat); if (place) beside(v, p, place); (v as Veh).sync(); p.applyMatrix4((v as Veh).matrix); return { pos: p, pose: d.pose }; },
    damage(v, a, by) { out.hurt(v as Veh, a, by); },
  };

  const peds = (v: Veh, dt: number) => {
    const sp = Math.hypot(v.vel.x, v.vel.z); if (sp < 1.6) return; const [w, , l] = v.spec.size, fx = Math.sin(v.heading), fz = -Math.cos(v.heading); void dt;
    for (const p of ctx.people.within(v.pos.x, v.pos.z, l / 2 + 1.2)) { const dx = p.pos.x - v.pos.x, dz = p.pos.z - v.pos.z, f = dx * fx + dz * fz, r = -dx * fz + dz * fx; if (Math.abs(f) > l / 2 + .3 || Math.abs(r) > w / 2 + .25 || Math.abs(p.pos.y - v.pos.y) > 1.6 || (pedCool.get(p) ?? -9) > ctx.time - 1.2) continue; pedCool.set(p, ctx.time); const by = v.driver === 'player' ? 'player' : 'ai'; ctx.people.hit(p, new THREE.Vector3(v.vel.x * .8, 1.5 + sp * .12, v.vel.z * .8), v.two ? sp * 2.2 : sp * sp * .55 + 4, by); if (v.two) { v.vel.multiplyScalar(.55); } else v.vel.multiplyScalar(1 - Math.min(.2, 60 / v.mass)); if (by === 'player') ctx.bus.emit('crime', { type: 'hit-ped', severity: v.two ? 1 : 2, x: p.pos.x, z: p.pos.z }); }
  };
  const effects = (v: Veh, dt: number) => {
    const p = v.pos, near = Math.abs(p.x - ctx.camera.position.x) + Math.abs(p.z - ctx.camera.position.z) < 220; if (!near) return; const rnd = Math.random() < dt * 30, fx_ = Math.sin(v.heading), fz = -Math.cos(v.heading), l = v.spec.size[2], h = v.spec.size[1], at = (f: number, r: number): [number, number] => [p.x + fx_ * f - fz * r, p.z + fz * f + fx_ * r];
    if (v.health < 38 && v.sink < 1 && !v.float && rnd && (v.health > 0 || v.burn > 0 || v.wreck && (v.userData.smoulder ??= 14) > 0)) { const [x, z] = at(v.wreck ? 0 : l * .36, (Math.random() - .5) * .8); if (v.wreck) v.userData.smoulder -= dt * 2; fx.emit(v.health < 18 ? 'dark' : 'smoke', x, p.y + h * .55, z, v.vel.x * .5, .8, v.vel.z * .5, v.health < 18 ? .8 : .7); }
    if ((v.burn > 0 || v.wreck && v.userData.smoulder > 0) && v.sink < 1) for (let i = 0; i < 2; i++) if (Math.random() < dt * 40) { const [x, z] = at(v.wreck ? (Math.random() - .5) * l * .7 : l * .33 + (Math.random() - .5) * .6, (Math.random() - .5) * v.spec.size[0] * .7); fx.emit('fire', x, p.y + h * .5, z, v.vel.x * .7, 1.2, v.vel.z * .7, v.wreck ? 1.3 : 1); }
    if (v.mode !== 'dynamic') return; const sp = Math.abs(v.speed), wet = ctx.env.uniforms.uWet.value;
    if (v.float) { if (sp > 1.2 && Math.random() < dt * (10 + sp * 2.4)) for (const r of [-1, 1]) { const [x, z] = at(-l * .42, r * v.spec.size[0] * .3); fx.emit('foam', x, p.y, z, -fz * r * sp * .1, 0, fx_ * r * sp * .1, Math.min(2.2, .6 + sp * .07)); if (sp > 7) { const [a, b] = at(l * .12, r * v.spec.size[0] * .52); fx.emit('spray', a, p.y + .4, b, v.vel.x * .5 - fz * r * 3, 1.8, v.vel.z * .5 + fx_ * r * 3, 1 + sp * .04); } } return; }
    if (v.userData.splash) { v.userData.splash = false; for (let i = 0; i < 22; i++) { const [x, z] = at((Math.random() - .5) * l, (Math.random() - .5) * 2); fx.emit('spray', x, .3, z, (Math.random() - .5) * 5, 4 + Math.random() * 5, (Math.random() - .5) * 5, 2.2); fx.emit('foam', x, .1, z, 0, 0, 0, 1.6); } }
    if (!v.contacts) return; const hb = v.spec.wheelbase / 2, ht = v.spec.track / 2, soft = v.surface >= 4 && v.surface !== 14;
    if (v.slip > .25) for (const r of v.two ? [0] : [-1, 1]) { const [x, z] = at(-hb, r * ht); if (!soft && wet < .5) fx.mark(v.id * 4 + r + 1, x, p.y + .03, z, -fz, fx_, .1); if (Math.random() < dt * 26 * v.slip) fx.emit(soft ? 'dust' : wet > .4 ? 'spray' : 'tyre', x, p.y + .15, z, v.vel.x * .25, .3, v.vel.z * .25, .8); }
    else if (soft && sp > 6 && Math.random() < dt * sp) { const [x, z] = at(-hb, (Math.random() - .5) * ht * 2); fx.emit('dust', x, p.y + .1, z, v.vel.x * .2, .3, v.vel.z * .2); }
    if (wet > .35 && sp > 7 && !soft && Math.random() < dt * sp * 1.6) { const [x, z] = at(-hb - .4, (Math.random() < .5 ? -1 : 1) * ht); fx.emit('spray', x, p.y + .15, z, v.vel.x * .55, .8, v.vel.z * .55, .7 + sp * .02); }
  };

  return {
    name: 'vehicles',
    async init(c) { ctx = c; R = new VehicleRenderer(c); fx = new Fx(c); for (const s of SPECS) R.setModel(buildModel(s));
      await Promise.all(SPECS.map(async s => { try { const m = await loadModel(s, R.def(s.id)); if (m) R.setModel(m); } catch (e) { console.warn(`vehicle model ${s.id}: using the simple version`, e); } })); ctx.vehicles = service;
      scooters = new Scooters(ctx, q => { const v = service.spawn('escooter', q.x, q.z, q.heading, { mode: 'parked', owner: 'scooters', locked: true, color: q.paint.getHex(), y: q.y }) as Veh; v.battery = q.battery; if (q.fallen) { v.fallen = q.fallen; v.roll = 1.42 * q.fallen; } return v; }, v => service.remove(v)); service.scooters = scooters.service; service.rental = scooters.rental;
    },
    fixed(dt) {
      for (const v of list) {
        if (v.burn > 0 && !v.wreck) { v.burn -= dt; if (v.sink > .5) v.burn = -1; else if (v.burn <= 0) explode(v); }
        if (v.userData.friend && v.mode === 'kinematic' && !v.float) peds(v, dt);
        if (v.mode !== 'dynamic') { if (v.mode === 'parked' && v.driver === 'player') v.mode = 'dynamic'; else continue; }
        if (FIXED.has(v.spec.kind) && v.driver !== 'player') continue;
        if (v.float) stepBoat(v, dt, ctx, out); else stepRoad(v, dt, ctx, out); peds(v, dt);
        const still = v.driver === 'none' && v.vel.lengthSq() < .02 && Math.abs(v.yawV) < .05 && v.contacts > 0; v.rest = still && !v.float && v.sink === 0 ? v.rest + dt : 0; if (v.rest > 1.5 && v.burn <= 0) { v.mode = 'parked'; v.vel.set(0, 0, 0); v.yawV = 0; }
      }
      pairs(list, out);
    },
    update(dt) {
      for (let i = list.length - 1; i >= 0; i--) { const v = list[i]; if (dt) effects(v, dt); if (v.sink > 25 && v.driver === 'none' && v.owner !== 'traffic') service.remove(v); } if (dt) fx.update(dt); scooters.update(dt); },
    late(dt) {
      const night = ctx.env.uniforms.uNight.value; R.begin(); for (const v of list) {
        if (v.mode === 'kinematic') { const r = v.def.wheels[0]?.r ?? .35; v.spin += v.speed * dt / r; let dh = v.heading - v.lastHeading; if (dh > 3) dh -= 6.283; else if (dh < -3) dh += 6.283; if (dt > 0) v.steer += (Math.max(-.6, Math.min(.6, Math.atan(v.spec.wheelbase * dh / Math.max(.02, Math.abs(v.speed) * dt)))) - v.steer) * Math.min(1, dt * 8); } v.lastHeading = v.heading; v.sync();
        const on = v.lights || v.driver !== 'none' && (night > .25 || ctx.env.uniforms.uWet.value > .5), d = v as Veh & { head: number; brake: number }; const bl = v.blinker === 2 ? 3 : v.blinker === -1 ? 1 : v.blinker === 1 ? 2 : 0;
        R.draw(v.spec.id, { matrix: v.matrix, color: v.paint, head: on ? 1 : v.driver !== 'none' ? .12 : 0, brake: v.braking && v.driver !== 'none' ? 1 : v.speed < -.3 && v.driver !== 'none' ? -1 : 0, blink: bl + (v.siren ? 4 : 0) + (v.shine ? v.shine : 0), damage: v.userData.damage ?? 0, wheels: v }, v.radius); void d;
      } scooters.draw(R); R.end();
    },
  };
}
export type { Veh };
