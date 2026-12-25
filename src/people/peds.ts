/** The crowd: who is where, how they walk, wait, talk, dodge, flee and fall. Rendering goes through CrowdRenderer. */
import * as THREE from 'three';
import type { Ctx, Ped, Vehicle } from '../core/types.ts';
import { FLAG, isDrivable, type Edge } from '../core/roads.ts';
import type { Ground, Hit } from '../core/world.ts';
import type { Avatar, CrowdRenderer, Library } from './avatars.ts';
import { GAIT } from './figure.ts';
import { boxDist, type Player } from './player.ts';
import { LINES, pick } from './lines.ts';
import { pistolGeometry } from './combat.ts';

const PI = Math.PI, rnd = (a: number, b: number) => a + Math.random() * (b - a), wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), sm = (t: number) => t * t * (3 - 2 * t);
const C = (h: number) => new THREE.Color(h);
const JACKETS = [0xe8b90c, 0xd2331f, 0x1f5fa8, 0x1c7a5a, 0xe5701a, 0x23303f, 0x7a1f3a, 0x3fa7b5, 0xf2d23c, 0x2f4f2f].map(C), PLAIN = [0x39424e, 0x6b7076, 0x8a6f52, 0x5a2e2a, 0x2f4a63, 0x40513f, 0xb9b2a3, 0x1d2126].map(C), TROUSERS = [0x28344a, 0x1d2025, 0x4a4238, 0x3b4653, 0x5d5a52, 0x2c2a33].map(C), BROLLY = [0x15181c, 0x15181c, 0x1d2f4a, 0x8c1f24, 0x2a5b46, 0xd6b21f, 0x6b2f5e].map(C);
/** People on the street by hour, 0..1. */
const HOURS = [.14, .1, .07, .05, .05, .1, .22, .5, .75, .8, .9, 1, 1, 1, 1, 1, 1, .95, .85, .75, .65, .5, .36, .24];
const HOT: [number, number, number, number][] = [[-12, 56, 95, 1], [60, -110, 80, .9], [-40, -400, 110, .9], [420, 180, 80, .7], [530, 330, 70, .6], [-60, 105, 60, .8]];
export type State = 'walk' | 'stand' | 'sit' | 'cross' | 'dodge' | 'flee' | 'cower' | 'fight' | 'down' | 'getup' | 'dead' | 'cop' | 'hands';
let ids = 1;
export class Person implements Ped {
  id = ids++; pos = new THREE.Vector3(); heading = 0; vel = new THREE.Vector3(); kind: Ped['kind'] = 'civilian'; state: State = 'walk'; health = 60; object: THREE.Object3D | null = null;
  a: Avatar; top: THREE.Color | null = null; leg: THREE.Color | null = null; brolly: THREE.Color | null = null; prop = 0; speed = 1.35; role = 'walk';
  clip = 'idle'; t = Math.random() * 9; rate = 1; prev = ''; pt = 0; prate = 1; w = 1; fade = .25; alpha = 0;
  edge: Edge | null = null; dir = 1; s = 0; lat = 0; until = 0; think = 0; acc = 0; wantX = 0; wantZ = 0; face: number | null = null; fearX = 0; fearZ = 0; cool = 0; slow = 0; cross: Cross | null = null; crossT = 0; downT = 0; lift = 0; blocked = 0; mate: Person | null = null; dist = 0; seen = 0; gone = false; attackT = 0; onGround = true;
  /** Police and other special people decide for themselves. */
  brain: ((p: Person, dt: number) => void) | null = null; data: any = null; armed = false;
  constructor(a: Avatar) { this.a = a; }
}
interface Cross { node: number; edge: number; x: number; z: number }
export class Crowd {
  list: Person[] = []; all = new Set<Ped>(); private ctx: Ctx; private lib: Library; private r: CrowdRenderer; private player: Player; private g: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null }; private h: Hit = { x: 0, z: 0, nx: 0, nz: 0, hit: false, building: -1, collider: null };
  private box = { d: 0, nx: 0, nz: 0 }; private near: Vehicle[] = []; private q = { x: 0, y: 0, z: 0, dx: 0, dz: 0 }; private live: Float32Array; private nextFill = 0; private burst = 2.5; private ax = 0; private az = 0; private say = 0; private frustum = new THREE.Frustum(); private pm = new THREE.Matrix4(); private sph = new THREE.Sphere(new THREE.Vector3(), 1.3); private rooms = new Map<number, number>(); private cwalk = new Map<number, Cross | null>(); private brolly: THREE.InstancedMesh; private phone: THREE.InstancedMesh; private guns: THREE.InstancedMesh; private V = new THREE.Vector3(); private M = new THREE.Matrix4(); private bench: { x: number; y: number; z: number; ry: number }[] = []; private used = new Set<number>(); target = 0; civil: Avatar[]; stats = { spawned: 0, removed: 0 };
  constructor(ctx: Ctx, lib: Library, r: CrowdRenderer, player: Player) {
    this.ctx = ctx; this.lib = lib; this.r = r; this.player = player; this.civil = lib.avatars.filter(a => !['player', 'police', 'armed'].includes(a.role));
    const G = 128; this.live = new Float32Array(G * G); for (const p of ctx.world.pois) { const i = Math.floor((p.x + 4096) / 64), j = Math.floor((p.z + 4096) / 64); for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const x = i + a, z = j + b; if (x >= 0 && z >= 0 && x < G && z < G) this.live[z * G + x] += a || b ? .5 : 1; } }
    for (const p of ctx.world.props) if (p.k === 'bench') { let ry = p.ry ?? (p.d !== undefined ? p.d * PI / 180 : undefined); if (ry === undefined) { const n = ctx.roads.nearest(p.x, p.z, 14, e => e.cls >= 6 && e.cls <= 14); ry = n && n.dist > .3 ? Math.atan2(n.x - p.x, -(n.z - p.z)) : 0; } this.bench.push({ x: p.x, y: p.y, z: p.z, ry }); }
    const pts: THREE.Vector3[] = [], idx: number[] = [], N = 10; pts.push(new THREE.Vector3(0, 1.02, 0)); for (let k = 0; k < N; k++) { const a = k / N * 2 * PI; pts.push(new THREE.Vector3(Math.sin(a) * .34, .95, Math.cos(a) * .34)); } for (let k = 0; k < N; k++) { const a = k / N * 2 * PI, s = .56; pts.push(new THREE.Vector3(Math.sin(a) * s, .77, Math.cos(a) * s)); } for (let k = 0; k < N; k++) { const n = (k + 1) % N; idx.push(0, 1 + k, 1 + n, 1 + k, 1 + N + k, 1 + n, 1 + n, 1 + N + k, 1 + N + n); }
    const o = pts.length; for (let k = 0; k < 4; k++) for (const y of [-.12, .98]) { const a = k / 4 * 2 * PI; pts.push(new THREE.Vector3(Math.sin(a) * .011, y, Math.cos(a) * .011)); } for (let k = 0; k < 4; k++) { const n = (k + 1) % 4, p = o + k * 2, q = o + n * 2; idx.push(p, q, p + 1, q, q + 1, p + 1); } const bg = new THREE.BufferGeometry().setFromPoints(pts); bg.setIndex(idx); bg.computeVertexNormals();
    const inst = (g: THREE.BufferGeometry, m: THREE.Material, n: number) => { const i = new THREE.InstancedMesh(g, m, n); i.frustumCulled = false; i.castShadow = true; i.count = 0; i.setColorAt(0, C(0xffffff)); i.instanceMatrix.setUsage(THREE.DynamicDrawUsage); ctx.scene.add(i); return i; };
    this.brolly = inst(bg, new THREE.MeshStandardMaterial({ roughness: .5, side: THREE.DoubleSide }), 90); this.phone = inst(new THREE.BoxGeometry(.074, .15, .012), new THREE.MeshStandardMaterial({ roughness: .3, color: 0x111316 }), 40); this.guns = inst(pistolGeometry(), new THREE.MeshStandardMaterial({ color: 0x1b1d20, roughness: .4, metalness: .6 }), 16);
  }
  liveness(x: number, z: number) { const i = Math.floor((x + 4096) / 64), j = Math.floor((z + 4096) / 64); let v = i < 0 || j < 0 || i > 127 || j > 127 ? 0 : Math.min(1, this.live[j * 128 + i] / 14); for (const [hx, hz, hr, hv] of HOT) { const d = Math.hypot(x - hx, z - hz); if (d < hr) v = Math.max(v, hv); } return v; }
  within(x: number, z: number, r: number, out: Ped[] = []): Ped[] { const r2 = r * r; for (const p of this.list) { const dx = p.pos.x - x, dz = p.pos.z - z; if (dx * dx + dz * dz < r2 && p.state !== 'dead' && !p.gone) out.push(p); } return out; }

  // ---- making and removing people
  make(a: Avatar, x: number, z: number, y?: number): Person { const p = new Person(a), g = this.ctx.world.groundAt(x, z, y ?? Infinity, this.g); p.pos.set(x, g.y, z); p.think = Math.random() * .1; this.r.ready(a); this.list.push(p); this.all.add(p); this.stats.spawned++; return p; }
  remove(p: Person) { p.gone = true; this.all.delete(p); const i = this.list.indexOf(p); if (i >= 0) { this.list[i] = this.list[this.list.length - 1]; this.list.pop(); } this.stats.removed++; if (p.data?.bench !== undefined) this.used.delete(p.data.bench); }
  clear() { for (const p of [...this.list]) if (!p.brain) this.remove(p); this.burst = 1.5; this.nextFill = 0; }
  civilian(x: number, z: number, y?: number): Person {
    const rain = this.raining(); let a = pick(this.civil); for (let n = 0; n < 6; n++) { if (a.role === 'sport' && (rain > .6 || Math.random() < .6) || a.role === 'rain' && rain < .2 && Math.random() < .7 || a.role === 'worker' && Math.random() < .5) a = pick(this.civil); else break; } if (rain > .4 && Math.random() < .22) a = this.civil.find(v => v.role === 'rain') ?? a;
    const p = this.make(a, x, z, y); p.kind = a.role === 'worker' ? 'worker' : 'civilian'; if (a.tint.includes('t') && Math.random() < (rain > .3 ? .95 : .7)) p.top = rain > .3 || a.role === 'rain' || Math.random() < .3 ? pick(JACKETS) : pick(PLAIN); if (a.tint.includes('l') && Math.random() < .7) p.leg = pick(TROUSERS);
    p.speed = a.role === 'elder' ? rnd(.85, 1.1) : a.role === 'sport' ? rnd(2.7, 3.3) : rnd(1.15, 1.6); if (rain > .3 && a.role !== 'sport' && a.role !== 'rain' && a.role !== 'worker' && Math.random() < .45) p.brolly = pick(BROLLY); const h = this.ctx.state.hour; if ((h < 4 || h > 23) && a.role === 'casual' && Math.random() < .3) { p.role = 'drunk'; p.speed = .8; p.brolly = null; } p.health = a.role === 'elder' ? 40 : 60; return p;
  }
  private raining() { const w = this.ctx.state.weather; return w === 'rain' ? .8 : w === 'storm' ? 1 : w === 'snow' ? .25 : 0; }
  private cls(e: Edge) { const c = e.cls; if (c < 1 || c > 14 || (c < 6 && e.flags & FLAG.tunnel)) return 0; if (c <= 5) return this.sidewalk(e) ? 1.3 : 0; return [1, 1.4, .35, 3.2, 2.6, .4, .8, 1.6, .15][c - 6] * (e.flags & FLAG.driveway ? .1 : 1); }
  private sidewalk(e: Edge) { return e.width >= 3.6 && !(e.flags & FLAG.link) && (this.liveness(e.pts[0], e.pts[2]) > .02 || !!(e.flags & FLAG.sidewalk)); }
  /** Distance from the centre line at which people walk. */
  private offset(e: Edge) { const w = e.width / 2; if (e.cls === 9 && this.liveness(e.pts[0], e.pts[2]) > .6) return rnd(.3, Math.max(1, this.room(e))); return e.cls <= 6 ? (this.sidewalk(e) ? w + 1.05 : Math.max(.3, w - .5)) : e.cls <= 8 ? Math.max(.3, w - .5) : e.cls === 9 ? rnd(.2, Math.max(.4, w - 1)) : Math.min(w * .5, .9); }
  /** On a square people use the whole width, up to the walls. */
  private room(e: Edge) { let r = this.rooms.get(e.id); if (r === undefined) { r = 9; const w = this.ctx.world, q = { x: 0, y: 0, z: 0, dx: 0, dz: 0 }; for (const t of [.05, .5, .95]) { this.ctx.roads.at(e, e.len * t, 0, q); for (const s of [-1, 1]) r = Math.min(r, w.ray(q.x, q.y + 1, q.z, q.x - q.dz * s * 11, q.y + 1, q.z + q.dx * s * 11) * 11 - 1.4); } this.rooms.set(e.id, r); } return r; }
  private visible(x: number, y: number, z: number) { this.sph.center.set(x, y + .9, z); if (!this.frustum.intersectsSphere(this.sph)) return false; const c = this.ctx.camera.position; return this.ctx.world.ray(c.x, c.y, c.z, x, y + 1.5, z) >= .98; }
  private fill() {
    const c = this.ctx, P = this.player.pos, d = c.settings.density, L = this.liveness(P.x, P.z), w = c.state.weather, wet = w === 'storm' ? .45 : w === 'rain' ? .75 : 1; this.target = Math.min(190, Math.round(105 * d * (.2 + .8 * Math.max(L, .6 * this.liveness(P.x + 60, P.z), .6 * this.liveness(P.x - 60, P.z))) * HOURS[Math.floor(c.state.hour) % 24] * wet));
    const n = this.list.reduce((s, p) => s + (p.brain ? 0 : 1), 0), rush = this.burst > 0; let tries = rush ? 40 : 6, made = 0; const want = Math.min(this.target - n, rush ? 40 : 2);
    while (tries-- > 0 && made < want) made += this.spawn(rush);
  }
  private spawn(rush: boolean): number {
    const c = this.ctx, P = this.player.pos, a = Math.random() * 2 * PI, r = rush ? Math.random() ** .8 * 100 + 5 : rnd(45, 115), x = P.x + Math.sin(a) * r, z = P.z + Math.cos(a) * r, k = Math.random();
    const ok = (x: number, y: number, z: number) => Math.abs(y - P.y) < 60 && (rush || !this.visible(x, y, z));
    if (k < .12) { const i = this.bench.findIndex((b, i) => !this.used.has(i) && Math.abs(b.x - x) < 25 && Math.abs(b.z - z) < 25); if (i >= 0 && this.raining() < .3) { const b = this.bench[i], side = Math.random() < .5 ? -.35 : .35; if (!ok(b.x, b.y, b.z)) return 0; const p = this.civilian(b.x + Math.cos(b.ry) * side, b.z + Math.sin(b.ry) * side); p.state = 'sit'; p.heading = b.ry; p.until = c.time + rnd(60, 240); p.data = { bench: i }; p.brolly = null; this.used.add(i); return 1; } }
    if (k < .3 && c.traffic.stops.length) { const S = c.traffic.stops.filter(s => Math.hypot(s.x - P.x, s.z - P.z) < 110 && s.kind !== 'ferry'); if (S.length) { const s = pick(S), n = c.roads.nearest(s.x, s.z, 12, e => e.cls >= 9 && e.cls <= 12), q = rnd(-9, 9), px = s.x + (n ? n.dirX * q + n.dirZ * rnd(-.8, .8) : rnd(-3, 3)), pz = s.z + (n ? n.dirZ * q - n.dirX * rnd(-.8, .8) : rnd(-3, 3)); const m = this.list.filter(o => o.role === 'stop' && Math.hypot(o.pos.x - s.x, o.pos.z - s.z) < 14).length; if (m < 7 && ok(px, s.y, pz) && c.world.buildingAt(px, pz) < 0) { const p = this.civilian(px, pz, s.y + 1); p.role = 'stop'; this.stand(p, rnd(40, 160)); p.face = Math.atan2(s.x - px, -(s.z - pz)); return 1; } } }
    const n = c.roads.nearest(x, z, 28, e => this.cls(e) > 0); if (!n) return 0; const e = n.edge, L = this.liveness(n.x, n.z); if (Math.random() > (.12 + L) * Math.min(1, this.cls(e) / 2)) return 0; const lat = this.offset(e) * (Math.random() < .5 ? -1 : 1), q = c.roads.at(e, n.t, lat, this.q); if (!ok(q.x, q.y, q.z) || c.world.buildingAt(q.x, q.z, q.y, 1.6) >= 0) return 0;
    const group = e.cls === 9 && e.width > 5 && Math.random() < .34 && L > .4; if (group) { const m = Math.random() < .35 ? 3 : 2, a0 = Math.random() * 6; let first: Person | null = null; for (let i = 0; i < m; i++) { const t = a0 + i / m * 2 * PI, gx = q.x + Math.sin(t) * .62, gz = q.z - Math.cos(t) * .62; if (c.world.collide(gx, gz, .3, q.y + .2, 1.5, this.h).hit) continue; const p = this.civilian(gx, gz, q.y + 1); p.role = 'talk'; p.heading = p.face = t + PI; this.stand(p, rnd(50, 200)); p.mate = first; first ??= p; this.onto(p, e, n.t); } return m; }
    const p = this.civilian(q.x, q.z, q.y + 1); this.onto(p, e, n.t, lat); p.heading = Math.atan2(q.dx * p.dir, -q.dz * p.dir); if (p.a.role !== 'sport' && L > .5 && e.cls === 9 && Math.random() < .16) { const bry = Math.hypot(q.x + 30, q.z + 420) < 160; p.role = bry || Math.random() < .3 ? 'photo' : 'pause'; if (bry) p.face = PI / 2 + rnd(-.5, .5); this.stand(p, rnd(15, 60)); } return 1;
  }
  onto(p: Person, e: Edge, t: number, lat = this.offset(e) * (Math.random() < .5 ? -1 : 1), dir = Math.random() < .5 ? -1 : 1) { p.edge = e; p.s = t; p.lat = lat; p.dir = dir; }
  stand(p: Person, secs: number) { p.state = 'stand'; p.until = this.ctx.time + secs; p.wantX = p.wantZ = 0; const k = Math.random(); p.data = { clip: p.brolly ? 'umbrellaStand' : p.role === 'talk' ? (k < .6 ? 'talk' : 'listen') : p.role === 'photo' ? 'photo' : k < .3 ? 'text' : k < .42 ? 'phone' : k < .7 ? 'wait' : 'idle2', next: this.ctx.time + rnd(4, 12) }; }
  resume(p: Person) { p.state = 'walk'; p.face = null; p.mate = null; if (p.data?.bench !== undefined) this.used.delete(p.data.bench); p.data = null; p.role = p.role === 'drunk' ? 'drunk' : 'walk'; const n = this.ctx.roads.nearest(p.pos.x, p.pos.z, 60, e => this.cls(e) > 0); if (n) { const dx = p.pos.x - n.x, dz = p.pos.z - n.z, side = dx * -n.dirZ + dz * n.dirX >= 0 ? 1 : -1; this.onto(p, n.edge, n.t, this.offset(n.edge) * side); } else p.edge = null; }

  // ---- reactions
  hit(q: Ped, dir: THREE.Vector3, dmg: number, by: 'player' | 'ai') {
    const p = q as Person; if (p.gone || p.state === 'dead') return; p.health -= dmg; const f = Math.hypot(dir.x, dir.z); if (p.health <= 0 || f > 3.4 || dmg > 28) { p.state = p.health <= 0 ? 'dead' : 'down'; p.downT = p.state === 'dead' ? 26 : rnd(1.6, 3.2); p.vel.set(dir.x, Math.min(5, Math.max(.6, dir.y)), dir.z); p.onGround = false; p.lift = .15; if (f > .3) p.heading = Math.atan2(-dir.x, dir.z); p.pos.y += .1; this.clip(p, 'knock', .08, true); this.ctx.audio.play('thud', { pos: p.pos, vol: .7 }); p.brolly = null; }
    else { this.clip(p, 'hit', .06, true); p.slow = .45; p.vel.set(dir.x * .5, 0, dir.z * .5); if (!p.brain) { if (p.a.sex === 'm' && p.a.role !== 'elder' && Math.random() < .3 || p.state === 'fight') this.fight(p); else this.scare(p, p.pos.x - dir.x, p.pos.z - dir.z, rnd(8, 14)); } }
    if (by === 'player') { p.data = { ...(p.data ?? {}), byPlayer: true }; p.brain && (p.attackT = Math.min(p.attackT, .3)); } this.panic(p.pos.x, p.pos.z, 16, p); this.onHit?.(p, by);
  }
  onHit?: (p: Person, by: 'player' | 'ai') => void;
  private fight(p: Person) { if (p.state !== 'fight') this.talk(p, LINES.fight); p.state = 'fight'; p.until = this.ctx.time + 20; p.brolly = null; p.attackT = .8; }
  scare(p: Person, x: number, z: number, secs: number) { if (p.brain || p.state === 'down' || p.state === 'dead' || p.state === 'getup' || p.state === 'fight') return; if (p.data?.bench !== undefined) this.used.delete(p.data.bench); p.data = null; p.fearX = x; p.fearZ = z; p.until = this.ctx.time + secs; p.face = null; const d = Math.hypot(p.pos.x - x, p.pos.z - z); p.state = Math.random() < (d < 9 ? .25 : .08) ? 'cower' : 'flee'; if (Math.random() < .3) p.brolly = null; }
  /** Everyone near runs away from this point. */
  panic(x: number, z: number, r: number, except?: Person) { let said = false; for (const p of this.list) { if (p === except || p.brain) continue; const d = Math.hypot(p.pos.x - x, p.pos.z - z); if (d < r && Math.random() < 1.1 - d / r * .5) { this.scare(p, x + rnd(-2, 2), z + rnd(-2, 2), rnd(7, 16)); if (!said && Math.random() < .5) { said = true; this.talk(p, LINES.flee); } } } }
  talk(p: Person, L: string[], force = false) { const c = this.ctx; if ((c.time < this.say && !force) || p.dist > 14) return; this.say = c.time + (L === LINES.chat ? 14 : 5); c.ui.subtitle(pick(L), 2800, p.kind === 'police' ? 'Politi' : p.a.sex === 'f' ? 'Woman' : 'Man'); c.audio.play(p.a.sex === 'f' ? 'voice_f' : 'voice_m', { pos: p.pos, vol: .5, rate: rnd(.92, 1.1) }); }
  /** Driver pulled out of a car. */
  ejected(v: Vehicle, x: number, z: number) { const p = this.civilian(x, z, v.pos.y + 1); p.brolly = null; p.alpha = 1; p.heading = v.heading; p.dist = 1; const side = Math.sign((x - v.pos.x) * Math.cos(v.heading) + (z - v.pos.z) * Math.sin(v.heading)) || -1; p.pos.x += Math.cos(v.heading) * side * .7; p.pos.z += Math.sin(v.heading) * side * .7; this.r.ready(p.a, true); this.talk(p, LINES.jacked, true); if (p.a.sex === 'm' && Math.random() < .35) this.fight(p); else { p.state = 'hands'; p.until = this.ctx.time + 1.6; } return p; }

  // ---- thinking
  clip(p: Person, c: string, fade = .25, restart = false) { if (p.a.sex === 'f' && this.lib.rows.has(c + 'F')) c += 'F'; if (p.clip === c && !restart) return; const g = p.clip.replace('F', '') in GAIT && c.replace('F', '') in GAIT, A = this.lib.rows.get(p.clip)!, B = this.lib.rows.get(c)!; p.prev = p.clip; p.pt = p.t; p.prate = p.rate; p.clip = c; p.t = g ? ((p.t * A.fps / A.f) % 1) * B.f / B.fps : 0; p.w = 0; p.fade = fade; p.rate = 1; }
  private nextEdge(p: Person) {
    const g = this.ctx.roads, e = p.edge!, node = p.dir > 0 ? e.b : e.a; let best: Edge | null = null, bw = 0; for (const id of g.nodes[node].edges) { const n = g.edges[id]; if (n === e) continue; const w = this.cls(n) * (n.len < 3 ? .8 : 1) * (.35 + Math.random()) * (1 + this.liveness(n.pts[0], n.pts[2])); if (w > bw) { bw = w; best = n; } }
    if (!best) { p.dir = -p.dir; p.lat = -p.lat * .6; return; } const dir = best.a === node && !(best.b === node && Math.random() < .5) ? 1 : -1, t0 = dir > 0 ? Math.min(3, best.len) : Math.max(0, best.len - 3), off = this.offset(best), q = this.q, r = { x: 0, z: 0 }; let bl = off, bd = 1e9; for (const l of best.cls <= 8 ? [off, -off] : [off * dir, -off * dir * .5]) { g.at(best, t0, l, q); const d = Math.hypot(q.x - p.pos.x, q.z - p.pos.z) + Math.random() * (best.cls <= 8 ? 1.5 : 3); if (d < bd) { bd = d; bl = l; r.x = q.x; r.z = q.z; } }
    let X: Cross | null = null; if (best.flags & FLAG.crosswalk) X = this.crosswalk(best); else for (const id of g.nodes[node].edges) { const s = g.edges[id]; if (!isDrivable(s) || s.cls > 7 || s.flags & 3) continue; const away = s.a === node, x0 = g.nodes[node].x, z0 = g.nodes[node].z; g.at(s, away ? Math.min(14, s.len) : Math.max(0, s.len - 14), 0, q); if (segs(p.pos.x, p.pos.z, r.x, r.z, x0, z0, q.x, q.z)) { X = { node, edge: s.id, x: (p.pos.x + r.x) / 2, z: (p.pos.z + r.z) / 2 }; break; } }
    p.edge = best; p.dir = dir; p.s = dir > 0 ? 0 : best.len; p.lat = bl; p.cross = X; p.crossT = 0;
  }
  private crosswalk(e: Edge): Cross | null { let c = this.cwalk.get(e.id); if (c !== undefined) return c; const g = this.ctx.roads, q = g.at(e, e.len / 2, 0, this.q), n = g.nearest(q.x, q.z, 9, k => isDrivable(k) && k.cls <= 7); c = n ? { node: n.t < n.edge.len / 2 ? n.edge.a : n.edge.b, edge: n.edge.id, x: n.x, z: n.z } : null; this.cwalk.set(e.id, c); return c; }
  private mayCross(p: Person): boolean {
    const X = p.cross!, T = this.ctx.traffic, walk = T.walk?.(X.x, X.z); if (walk === true) return true; if (walk === false) return p.crossT > 60; const s = T.signal(X.node, X.edge); if (s === 'green' || s === 'amber') return p.crossT > 45; if (s === 'red') return true; if (p.crossT > 7) return true; const L = this.near; L.length = 0;
    for (const v of this.ctx.vehicles.within(X.x, X.z, 24, L)) { const sp = Math.abs(v.speed); if (sp < 2.2) continue; const dx = X.x - v.pos.x, dz = X.z - v.pos.z, f = dx * Math.sin(v.heading) - dz * Math.cos(v.heading); if (f > -1 && f < sp * 3.2 && Math.abs(dx * Math.cos(v.heading) + dz * Math.sin(v.heading)) < 5) return false; } return true;
  }
  private steer(p: Person, dt: number) {
    const c = this.ctx; if (p.brain) { p.brain(p, dt); this.avoid(p, .55); return; }
    switch (p.state) {
      case 'walk': case 'cross': {
        if (!p.edge) { this.resume(p); if (!p.edge) { p.wantX = p.wantZ = 0; return; } }
        if (p.cross && p.state === 'walk') { p.crossT += dt; if (this.mayCross(p)) { p.cross = null; p.crossT = 0; } else { p.wantX = p.wantZ = 0; p.face = Math.atan2(p.cross.x - p.pos.x, -(p.cross.z - p.pos.z)); return; } } p.face = null;
        for (let k = 0; k < 4; k++) { c.roads.at(p.edge, p.s, p.lat, this.q); if (Math.hypot(this.q.x - p.pos.x, this.q.z - p.pos.z) > 1.3) break; p.s += p.dir * .7; if (p.s < 0 || p.s > p.edge.len) { this.nextEdge(p); if (p.cross) return; } }
        c.roads.at(p.edge, p.s, p.lat, this.q); const dx = this.q.x - p.pos.x, dz = this.q.z - p.pos.z, l = Math.hypot(dx, dz) || 1; if (l > 16) { this.resume(p); return; } p.wantX = dx / l * p.speed; p.wantZ = dz / l * p.speed; this.avoid(p, 1); if (p.a.role !== 'sport' && Math.random() < dt * .004 && p.edge.cls === 9) { p.role = 'pause'; this.stand(p, rnd(8, 30)); } break;
      }
      case 'stand': p.wantX = p.wantZ = 0; if (c.time > p.until) { this.resume(p); break; } if (c.time > p.data.next) { p.data.next = c.time + rnd(5, 14); if (p.role === 'talk') { p.data.clip = p.brolly ? 'umbrellaStand' : Math.random() < .6 ? 'talk' : 'listen'; if (p.dist < 7 && Math.random() < .4) this.talk(p, LINES.chat); } else if (!p.brolly && p.role !== 'photo') p.data.clip = pick(['wait', 'text', 'idle2', 'wait', 'phone']); } break;
      case 'sit': p.wantX = p.wantZ = 0; if (c.time > p.until) this.resume(p); break;
      case 'hands': p.wantX = p.wantZ = 0; if (c.time > p.until) this.scare(p, p.pos.x + Math.sin(p.heading), p.pos.z - Math.cos(p.heading), 10); break;
      case 'cower': p.wantX = p.wantZ = 0; if (c.time > p.until) this.resume(p); break;
      case 'flee': { let dx = p.pos.x - p.fearX, dz = p.pos.z - p.fearZ; const l = Math.hypot(dx, dz) || 1; if (c.time > p.until || l > 70) { this.resume(p); break; } const a = Math.atan2(dx, -dz) + Math.sin(p.id * 7.3) * .5 + p.blocked; dx = Math.sin(a); dz = -Math.cos(a); const v = p.a.role === 'elder' ? 2.4 : 4.4 + (p.id % 7) * .17; p.wantX = dx * v; p.wantZ = dz * v; const g = c.world.groundAt(p.pos.x + dx * 2, p.pos.z + dz * 2, p.pos.y, this.g); if (g.water && !p.lift) { p.blocked += .6; } this.avoid(p, .6); break; }
      case 'fight': { const P = this.player, dx = P.pos.x - p.pos.x, dz = P.pos.z - p.pos.z, l = Math.hypot(dx, dz) || 1; if (c.time > p.until || p.health < 22 || l > 25 || P.vehicle || P.state === 'dead') { p.state = 'walk'; this.scare(p, P.pos.x, P.pos.z, 8); break; } p.face = Math.atan2(dx, -dz); const v = l > 1.15 ? Math.min(4, l * 2) : 0; p.wantX = dx / l * v; p.wantZ = dz / l * v; p.attackT -= dt; if (l < 1.45 && p.attackT <= 0) { p.attackT = rnd(.9, 1.6); this.clip(p, Math.random() < .5 ? 'punch' : 'punch2', .08, true); p.slow = .4; P.damage(rnd(4, 8), 'ped', p.pos.x, p.pos.z); P.shove(dx / l * 1.5, dz / l * 1.5); c.audio.play('punch', { pos: P.pos }); } break; }
      default: p.wantX = p.wantZ = 0;
    }
  }
  /** Bends the wanted velocity around other people and the player. */
  private avoid(p: Person, k: number) {
    const v = Math.hypot(p.wantX, p.wantZ); if (v < .1) return; const ux = p.wantX / v, uz = p.wantZ / v; let side = 0, brake = 1; const see = (x: number, z: number, r: number) => { const dx = x - p.pos.x, dz = z - p.pos.z; if (Math.abs(dx) > 3 || Math.abs(dz) > 3) return; const f = dx * ux + dz * uz, s = dx * -uz + dz * ux; if (f < -.1 || f > 2.6 || Math.abs(s) > r) return; const w = (1 - f / 2.6) * (1 - Math.abs(s) / r * .5); side += (s > 0 ? -1 : s < 0 ? 1 : 1) * w; if (f < .8 && Math.abs(s) < .4) brake = Math.min(brake, .4); };
    for (const o of this.list) if (o !== p && o.state !== 'dead') see(o.pos.x, o.pos.z, .75); if (!this.player.vehicle) see(this.player.pos.x, this.player.pos.z, .85); if (side) { side = Math.max(-1.1, Math.min(1.1, side * 1.3)) * k; p.wantX = (ux - uz * side) * v * brake; p.wantZ = (uz + ux * side) * v * brake; }
  }
  /** Moving cars: jump aside. Standing ones: walk around. */
  private cars(p: Person) {
    const L = this.near; L.length = 0; for (const v of this.ctx.vehicles.within(p.pos.x, p.pos.z, 20, L)) {
      if (v.pos.y > p.pos.y + 1.7 || v.pos.y + v.spec.size[1] < p.pos.y + .2 || v.userData.noCollide) continue; const b = boxDist(v, p.pos.x, p.pos.z, this.box), sp = Math.abs(v.speed); if (b.d < .28) { const m = Math.min(.5, .28 - b.d); p.pos.x += b.nx * m; p.pos.z += b.nz * m; if (sp < 1) { const into = p.wantX * b.nx + p.wantZ * b.nz; if (into < 0) { const tx = -b.nz, tz = b.nx, s = Math.sign(p.wantX * tx + p.wantZ * tz) || 1; p.wantX = tx * s * p.speed + b.nx * .3; p.wantZ = tz * s * p.speed + b.nz * .3; } } }
      if (sp < 3 || p.state === 'dodge' || p.state === 'sit' || v.spec.kind === 'tram' || v.spec.kind === 'train') continue; const hs = Math.sin(v.heading) * Math.sign(v.speed), hc = -Math.cos(v.heading) * Math.sign(v.speed), dx = p.pos.x - v.pos.x, dz = p.pos.z - v.pos.z, f = dx * hs + dz * hc, s = dx * -hc + dz * hs, half = v.spec.size[0] / 2 + .55; if (f < 0 || f > sp * 1.15 + v.spec.size[2] / 2 || Math.abs(s) > half) continue;
      if (Math.random() < .12) { p.slow = .5; continue; } const d = s >= 0 ? 1 : -1; p.data = { back: p.state, was: p.data }; p.state = 'dodge'; p.downT = .55; p.wantX = -hc * d * 4.6; p.wantZ = hs * d * 4.6; p.vel.x = p.wantX * .7; p.vel.z = p.wantZ * .7; if (v.driver === 'player') this.talk(p, v.spec.kind === 'escooter' ? LINES.scooter : LINES.dodge); return;
    }
  }
  private body(p: Person, dt: number) {
    const w = this.ctx.world; if (p.state === 'down' || p.state === 'dead') {
      p.pos.x += p.vel.x * dt; p.pos.z += p.vel.z * dt; const h = w.collide(p.pos.x, p.pos.z, .3, p.pos.y + .2, .8, this.h); if (h.hit) { p.pos.x = h.x; p.pos.z = h.z; const d = p.vel.x * h.nx + p.vel.z * h.nz; if (d < 0) { p.vel.x -= h.nx * d * 1.3; p.vel.z -= h.nz * d * 1.3; } } const g = w.groundAt(p.pos.x, p.pos.z, p.pos.y + .3, this.g), fl = g.water ? g.y - .5 : g.y; p.vel.y -= 13 * dt; p.pos.y += p.vel.y * dt; if (p.pos.y <= fl) { p.pos.y = fl; p.vel.y = p.vel.y < -3 ? -p.vel.y * .2 : 0; const f = Math.exp(-3.4 * dt); p.vel.x *= f; p.vel.z *= f; }
      if (Math.hypot(p.vel.x, p.vel.z) < .6) p.downT -= dt; if (p.state === 'down' && p.downT <= 0) { p.vel.set(0, 0, 0); p.state = 'getup'; p.downT = 1.9; this.clip(p, 'getup', .25, true); p.rate = 1.15; } else if (p.state === 'dead' && p.downT < 4) { p.alpha = Math.max(0, p.downT / 4); if (p.downT <= 0) this.remove(p); } return;
    }
    if (p.state === 'getup') { if ((p.downT -= dt) <= 0) { p.state = 'walk'; if (!p.brain) { if (p.data?.byPlayer) this.scare(p, this.player.pos.x, this.player.pos.z, 12); else this.resume(p); } else p.state = 'cop'; } return; }
    if (p.state === 'dodge' && (p.downT -= dt) <= 0) { const d = p.data; p.state = d?.back === 'dodge' || !d ? 'walk' : d.back; p.data = d?.was ?? null; if (p.state === 'stand' && !p.data || p.state === 'sit') this.resume(p); }
    if (p.slow > 0) { p.slow -= dt; p.vel.x *= Math.exp(-6 * dt); p.vel.z *= Math.exp(-6 * dt); } else { const k = 1 - Math.exp(-(p.state === 'dodge' ? 14 : 6) * dt); p.vel.x += (p.wantX - p.vel.x) * k; p.vel.z += (p.wantZ - p.vel.z) * k; }
    p.pos.x += p.vel.x * dt; p.pos.z += p.vel.z * dt; const v = Math.hypot(p.vel.x, p.vel.z), to = p.face ?? (v > .25 ? Math.atan2(p.vel.x, -p.vel.z) : p.heading); p.heading = wrap(p.heading + wrap(to - p.heading) * Math.min(1, (v > 3 ? 9 : 5) * dt));
  }
  private settle(p: Person, dt: number) {
    const w = this.ctx.world; if (p.state !== 'sit' && (p.vel.x || p.vel.z || p.brain)) { const h = w.collide(p.pos.x, p.pos.z, .28, p.pos.y + .25, 1.4, this.h); if (h.hit) { p.pos.x = h.x; p.pos.z = h.z; if (p.state === 'walk') { p.lat += (p.lat > 0 ? -1 : 1) * .25; p.blocked += .1; if (p.blocked > 2.4) { p.blocked = 0; p.lat = 0; if (Math.random() < .5) this.resume(p); } } else if (p.state === 'flee' || p.brain) p.blocked += (p.id & 1 ? 1 : -1) * .35; } else p.blocked *= .97; }
    const g = w.groundAt(p.pos.x, p.pos.z, p.pos.y, this.g); if (g.water) { const s = w.shore(p.pos.x, p.pos.z); void s; p.pos.x -= p.vel.x * dt * 2 + p.wantX * .05; p.pos.z -= p.vel.z * dt * 2 + p.wantZ * .05; p.vel.x *= -.3; p.vel.z *= -.3; if (p.state === 'walk') { p.dir = -p.dir; p.lat *= .5; } return; } p.lift = 0; p.pos.y += (g.y - p.pos.y) * Math.min(1, 14 * dt); if (Math.abs(g.y - p.pos.y) > 1) p.pos.y = g.y;
  }
  update(dt: number) {
    const c = this.ctx, P = this.player.pos; if (dt) {
      if (Math.hypot(P.x - this.ax, P.z - this.az) > 90) { this.burst = 1.5; } this.ax = P.x; this.az = P.z; this.burst -= dt; if (c.time > this.nextFill) { this.nextFill = c.time + (this.burst > 0 ? .1 : .35); this.pm.multiplyMatrices(c.camera.projectionMatrix, c.camera.matrixWorldInverse); this.frustum.setFromProjectionMatrix(this.pm); this.fill(); }
      const bump = this.player.state === 'foot' && Math.hypot(this.player.vel.x, this.player.vel.z) > 2.6;
      for (let i = this.list.length - 1; i >= 0; i--) {
        const p = this.list[i]; if (!p) continue; const dx = p.pos.x - P.x, dz = p.pos.z - P.z; p.dist = Math.hypot(dx, dz); if (!p.brain && (p.dist > 150 || (p.dist > 122 && !(this.frustum.containsPoint(p.pos)) ))) { this.remove(p); continue; } if (p.state !== 'dead') p.alpha = Math.min(1, p.alpha + dt * (p.dist < 60 ? 3 : 1.6));
        p.acc += dt; p.think -= dt; if (p.think <= 0) { const h = p.acc; p.acc = 0; p.think = p.dist < 40 ? .07 : p.dist < 80 ? .12 : .2; if (p.state !== 'down' && p.state !== 'dead' && p.state !== 'getup') { if (p.state !== 'dodge') this.steer(p, h); if (p.gone) continue; if (p.dist < 70) this.cars(p); this.settle(p, h); } }
        this.body(p, dt); if (p.gone) continue;
        if (bump && p.dist < .75 && Math.abs(p.pos.y - P.y) < 1.2 && c.time > p.cool && p.state !== 'down' && p.state !== 'dead' && p.state !== 'getup') { p.cool = c.time + 2.5; const fast = this.player.sprinting; this.clip(p, 'hit', .06, true); p.slow = .5; p.vel.set(dx / (p.dist || 1) * 1.6, 0, dz / (p.dist || 1) * 1.6); this.talk(p, LINES.bump); if (fast && Math.random() < .25) this.hit(p, this.V.set(this.player.vel.x * .6, 1, this.player.vel.z * .6), 4, 'ai'); }
        this.animate(p, dt);
      }
    }
    this.draw();
  }
  private animate(p: Person, dt: number) {
    const v = Math.hypot(p.vel.x, p.vel.z), g = (c: string) => this.lib.rows.get(p.a.sex === 'f' && this.lib.rows.has(c + 'F') ? c + 'F' : c)!.v; let r = 1; const busy = p.slow > 0 || ((p.clip === 'punch' || p.clip === 'punch2' || p.clip === 'hit' || p.clip === 'shoot') && p.t < this.lib.rows.get(p.clip)!.len / this.lib.rows.get(p.clip)!.fps - .1);
    if (p.state === 'down' || p.state === 'dead') { /* knock plays out and holds */ } else if (p.state === 'getup') r = 1.15; else if (busy) r = 1.2;
    else if (v > 4.4) { this.clip(p, 'sprint'); r = v / g('sprint'); } else if (v > 2.05) { this.clip(p, 'run'); r = v / g('run'); } else if (v > .18) { const c = p.role === 'drunk' ? 'drunk' : p.brolly ? 'umbrella' : 'walk'; this.clip(p, c); r = Math.max(.5, v / g(c)); }
    else if (p.state === 'sit') this.clip(p, 'sit', .4); else if (p.state === 'stand' && p.data) this.clip(p, p.data.clip, .5); else if (p.state === 'cower') this.clip(p, 'cower', .3); else if (p.state === 'hands') this.clip(p, 'hands', .3); else if (p.state === 'cop' && p.data?.clip) this.clip(p, p.data.clip, .2); else this.clip(p, p.brolly ? 'umbrellaStand' : p.id % 2 ? 'idle' : 'wait', .3);
    p.rate = r; p.t += dt * r; if (p.w < 1) { p.w = Math.min(1, p.w + dt / p.fade); p.pt += dt * p.prate; }
  }
  private inst: import('./avatars.ts').Inst = { avatar: null as any, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, rowA: 0, rowB: 0, blend: 0, fade: 1, top: null, leg: null };
  private draw() {
    const c = this.ctx, r = this.r, cam = c.camera, I = this.inst; r.begin(); this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.frustum.setFromProjectionMatrix(this.pm); let nb = 0, np = 0, ng = 0; const shadows = c.settings.shadows;
    for (const p of this.list) {
      if (!p.a.baked && !r.ready(p.a)) continue; const d = Math.hypot(p.pos.x - cam.position.x, p.pos.z - cam.position.z); this.sph.center.set(p.pos.x, p.pos.y + .9, p.pos.z); this.sph.radius = shadows && d < 18 ? 4 : 1.3; if (!this.frustum.intersectsSphere(this.sph)) { p.seen = 0; continue; } p.seen = c.time;
      I.avatar = p.a; I.x = p.pos.x; I.y = p.pos.y; I.z = p.pos.z; if (p.state === 'sit') I.y -= .02; I.yaw = p.heading; I.pitch = I.roll = 0; I.rowA = r.row(p.clip, p.t); I.blend = p.w < 1 ? 1 - sm(p.w) : 0; I.rowB = p.w < 1 ? r.row(p.prev, p.pt) : I.rowA; I.fade = p.alpha; I.top = p.top; I.leg = p.leg; r.add(I, d < 20 ? 0 : 1);
      if (p.brolly && nb < 90 && (p.clip.startsWith('umbrella'))) { r.hand(p.a, I.rowA, false, this.V); this.attach(p, this.V); this.M.makeRotationY(p.id).setPosition(this.V); this.brolly.setMatrixAt(nb, this.M); this.brolly.setColorAt(nb++, p.brolly); }
      if (d < 22 && np < 40 && (p.clip === 'phone' || p.clip === 'text' || p.clip === 'photo') && p.w > .8) { r.hand(p.a, I.rowA, true, this.V); this.attach(p, this.V); this.M.makeRotationY(-p.heading).setPosition(this.V); this.phone.setMatrixAt(np++, this.M); }
      if (p.armed && ng < 16 && (p.clip === 'aim' || p.clip === 'shoot')) { r.hand(p.a, I.rowA, true, this.V); this.attach(p, this.V); this.M.makeRotationY(-p.heading).setPosition(this.V); this.guns.setMatrixAt(ng++, this.M); }
    }
    this.extra?.(I, this.frustum); r.end(); for (const [m, n] of [[this.brolly, nb], [this.phone, np], [this.guns, ng]] as [THREE.InstancedMesh, number][]) { m.count = n; m.visible = n > 0; if (n) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } }
  }
  extra?: (i: import('./avatars.ts').Inst, f: THREE.Frustum) => void;
  attach(p: { pos: THREE.Vector3; heading: number }, v: THREE.Vector3) { const s = Math.sin(p.heading), k = Math.cos(p.heading), x = v.x * k - v.z * s, z = v.x * s + v.z * k; return v.set(p.pos.x + x, p.pos.y + v.y, p.pos.z + z); }
}
function segs(ax: number, az: number, bx: number, bz: number, cx: number, cz: number, dx: number, dz: number) { const d = (bx - ax) * (dz - cz) - (bz - az) * (dx - cx); if (Math.abs(d) < 1e-6) return false; const u = ((cx - ax) * (dz - cz) - (cz - az) * (dx - cx)) / d, v = ((cx - ax) * (bz - az) - (cz - az) * (bx - ax)) / d; return u > 0 && u < 1 && v > 0 && v < 1; }
