/** Bridge to VehicleService, with plain boxes when it is missing. Also collects everything on the road that drivers must see. */
import * as THREE from 'three';
import type { Ctx, SpawnOpts, Vehicle, VehicleSpec } from '../core/types.ts';
import type { Obstacle } from './cars.ts';
type Dim = [w: number, h: number, l: number];
const SIZE: Record<string, Dim> = { bus: [2.55, 3.1, 12.2], truck: [2.5, 3.6, 8.6], van: [2, 2.2, 5.4], tram_front: [2.65, 3.6, 7], tram_mid: [2.65, 3.6, 6.2], tram_rear: [2.65, 3.6, 7], train_loco: [2.95, 4.3, 18.5], train_coach: [2.95, 4.1, 26], train_emu: [3.1, 4.2, 22], funicular: [2.5, 3.4, 13.2], gondola: [2.5, 5.6, 4], beffen: [4.2, 5.2, 13.6], expressboat: [10.4, 11.5, 38], carferry: [17, 19, 106], cruise: [20, 32, 125], tallship: [12.6, 48, 98], sailboat: [3.3, 14, 10.4], fishingboat: [4.2, 6.5, 12.5], motorboat: [2.35, 1.9, 6.4] };
const RAILS = /^(tram|train|funicular|gondola)/, SHIPS = /^(beffen|expressboat|carferry|cruise|tallship)/, BOATS = /boat|rib/;
export class Bodies {
  ctx: Ctx; real: boolean; private boxes = new Set<Vehicle>(); private seq = -1;
  /** moving and parked things within reach of traffic, refreshed every third frame */
  obstacles: Obstacle[] = []; /** the same without what other systems pushed */ others: Obstacle[] = []; /** other systems push their own (trams) */ extra: (() => Obstacle[])[] = [];
  private pool: Obstacle[] = []; private near: Vehicle[] = []; private tick = 0;
  constructor(ctx: Ctx) { this.ctx = ctx; this.real = ctx.vehicles.specs.size > 0; }
  spec(id: string): VehicleSpec {
    const s = this.ctx.vehicles.specs.get(id); if (s) return s; const z = SIZE[id] ?? [1.85, 1.5, 4.6];
    return { id, name: id, kind: RAILS.test(id) ? 'tram' : SHIPS.test(id) ? 'ferry' : BOATS.test(id) ? 'boat' : id === 'bus' ? 'bus' : 'car', size: z, wheelbase: z[2] * .6, track: 1.6, mass: 1500, topSpeed: 40, accel: 3, brake: 8, grip: 1, steer: .6, seats: 4 };
  }
  spawn(id: string, x: number, y: number, z: number, heading: number, o: SpawnOpts = {}): Vehicle {
    if (this.ctx.vehicles.specs.has(id)) { const v = this.ctx.vehicles.spawn(id, x, z, heading, { mode: 'kinematic', driver: 'ai', owner: 'traffic', y, ...o }); v.pos.set(x, y, z); v.heading = heading; return v; }
    const spec = this.spec(id), [w, h, l] = spec.size, m = new THREE.Mesh(new THREE.BoxGeometry(w, h * .8, l).translate(0, h * .5, 0), new THREE.MeshStandardMaterial({ color: o.color ?? new THREE.Color().setHSL(Math.random(), .3, .5).getHex() })); m.position.set(x, y, z); m.rotation.y = -heading; this.ctx.scene.add(m);
    const v: Vehicle = { id: this.seq--, spec, object: m, pos: new THREE.Vector3(x, y, z), heading, pitch: 0, roll: 0, vel: new THREE.Vector3(), speed: 0, mode: o.mode ?? 'kinematic', driver: o.driver ?? 'ai', owner: 'traffic', controls: { throttle: 0, brake: 0, steer: 0, handbrake: false, horn: false }, health: 100, lights: false, braking: false, siren: false, blinker: 0, locked: false, color: 0, userData: {} }; this.boxes.add(v); return v;
  }
  remove(v: Vehicle) { if (this.boxes.delete(v)) { this.ctx.scene.remove(v.object); (v.object as THREE.Mesh).geometry?.dispose(); } else if (this.ctx.vehicles.all.has(v)) this.ctx.vehicles.remove(v); }
  exists(v: Vehicle) { return this.boxes.has(v) || this.ctx.vehicles.all.has(v); }
  private slot(i: number): Obstacle { return this.pool[i] ??= { x: 0, y: 0, z: 0, hw: 0, hl: 0, sin: 0, cos: 1, vx: 0, vz: 0, agent: null, person: false, body: null }; }
  gather(ctx: Ctx) {
    if (this.tick++ % 3) return; const P = ctx.player, L = this.obstacles; L.length = 0; let n = 0;
    const person = (x: number, y: number, z: number, vx: number, vz: number) => { const o = this.slot(n++); o.x = x; o.y = y; o.z = z; o.hw = o.hl = .35; o.sin = 0; o.cos = 1; o.vx = vx; o.vz = vz; o.person = true; o.agent = null; o.body = null; L.push(o); };
    const car = (v: Vehicle) => { if (v.userData.agent || v.userData.rail || v.spec.kind === 'ferry' || v === P.vehicle && P.state === 'passenger' && !v.userData.net) return; const o = this.slot(n++); o.x = v.pos.x; o.y = v.pos.y; o.z = v.pos.z; o.hw = v.spec.size[0] / 2; o.hl = v.spec.size[2] / 2; o.sin = Math.sin(v.heading); o.cos = Math.cos(v.heading); o.vx = v.vel.x; o.vz = v.vel.z; o.person = false; o.agent = null; o.body = v; L.push(o); };
    this.near.length = 0; if (this.real) for (const v of ctx.vehicles.within(P.pos.x, P.pos.z, 380, this.near)) car(v); for (const v of this.boxes) car(v);
    if (P.state === 'foot' && ctx.params.get('fly') !== '1') person(P.pos.x, P.pos.y, P.pos.z, P.vel.x, P.vel.z); for (const p of ctx.net?.people ?? []) person(p.pos.x, p.pos.y, p.pos.z, p.vel.x, p.vel.z); for (const p of ctx.people.all) if (Math.abs(p.pos.x - P.pos.x) < 160 && Math.abs(p.pos.z - P.pos.z) < 160) person(p.pos.x, p.pos.y, p.pos.z, p.vel.x, p.vel.z);
    this.others = L.slice(); for (const f of this.extra) for (const o of f()) L.push(o);
  }
  /** Boxes have no vehicle system that moves them. */
  sync() { for (const v of this.boxes) { v.object.position.copy(v.pos); v.object.rotation.set(v.pitch, -v.heading, -v.roll, 'YXZ'); } }
  private frustum = new THREE.Frustum(); private m = new THREE.Matrix4(); private p = new THREE.Vector3(); private stamp = -1;
  /** Is this spot in view of the camera and not behind a house? */
  sees = (x: number, y: number, z: number): boolean => {
    const c = this.ctx.camera; if (this.stamp !== this.ctx.frame) { this.stamp = this.ctx.frame; this.frustum.setFromProjectionMatrix(this.m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse.copy(c.matrixWorld).invert())); }
    this.p.set(x, y, z); if (this.p.distanceTo(c.position) < 25) return true; if (!this.frustum.containsPoint(this.p)) return false; return this.ctx.world.ray(c.position.x, c.position.y, c.position.z, x, y, z) > .97;
  };
}
