/** Rental e-scooters: about 700 parked in untidy clusters, three operators, unlock, ride up to 50 km/h with a speed lock, battery, pay. */
import * as THREE from 'three';
import { SURF } from '../core/world.ts';
import { addMoney, stat } from '../core/state.ts';
import type { Ctx, ScooterService, ScooterSpot, Vehicle } from '../core/types.ts';
import type { Veh } from './physics.ts';
import type { Drawable, VehicleRenderer } from './render.ts';

export const OPERATORS = [{ name: 'Vipp', color: 0x14b896 }, { name: 'Surr', color: 0xf5b816 }, { name: 'Fykk', color: 0xe8416c }];
const UNLOCK = 10, PER_MIN = 2.9, LOST = 250, NEAR = 170, SEE = 330;
/** km/h: top speed, and the steps of the speed lock (0 = off). */
const TOP = 50, LOCKS = [0, 10, 20, 35, 50];

interface Spot extends ScooterSpot { /** ridden by another player */ away?: boolean; heading: number; op: number; fallen: number; v: Veh | null; m: THREE.Matrix4 | null; paint: THREE.Color }
const TILT = .2;
export class Scooters {
  list: Spot[] = []; hubs = 0; private ctx: Ctx; private spawn: (s: Spot) => Veh; private drop: (v: Veh) => void; private ride: { s: Spot; t0: number; end: boolean } | null = null; private tick = 0; private q = new THREE.Object3D();
  private d: Drawable = { matrix: new THREE.Matrix4(), color: new THREE.Color(), head: 0, brake: 0, blink: 0, damage: 0 };
  service: ScooterService; rental: { seconds?: number; cost?: number; lock?: number; setLock(kmh: number): void; unlock(v: Vehicle): void };
  constructor(ctx: Ctx, spawn: (s: Spot) => Veh, drop: (v: Veh) => void) {
    this.ctx = ctx; this.spawn = spawn; this.drop = drop; this.place(); const list = this.list;
    this.service = { list, of: v => list.find(q => q.v === v) ?? null, away: id => { const s = list.find(q => q.id === id); if (!s || s.busy) return; if (s.v) { this.drop(s.v); s.v = null; } s.away = s.busy = true; }, put: (id, p) => { const s = list.find(q => q.id === id); if (!s || s.busy && !s.away) return; if (s.v) { this.drop(s.v); s.v = null; } s.away = s.busy = false; s.x = p.x; s.y = p.y; s.z = p.z; s.heading = p.heading; s.fallen = 0; s.m = null; }, rent: id => { const s = list.find(q => q.id === id); return !!s && this.rent(s); }, [Symbol.iterator]: () => list[Symbol.iterator]() };
    this.rental = { setLock: k => this.setLock(k), unlock: v => { const s = list.find(q => q.v === v); if (s) this.rent(s); } };
    ctx.bus.on('player:exit', e => { if (this.ride?.s.v === e.vehicle) this.ride.end = true; }); ctx.bus.on('player:respawn', () => { if (this.ride) this.ride.end = true; });
  }
  /** Clusters at tram stops, squares, quays and along central pavements; every spot is checked against walls, carriageways, rails and water. */
  private place() {
    const { world: W, roads: R } = this.ctx; let seed = 20260613; const r = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const cells = new Set<string>(), g = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null as any };
    const free = (x: number, z: number) => { if (W.shore(x, z) < 1.2 || W.buildingAt(x, z) >= 0) return false; const h = W.collide(x, z, .5, W.heightAt(x, z) + .2, 1.2); if (h.hit) return false; W.groundAt(x, z, Infinity, g); if (g.ny < .985 || g.deck || [SURF.forest, SURF.rock, SURF.garden, SURF.scrub, SURF.pitch, SURF.wetland, SURF.ballast].includes(g.surface as any)) return false; const n = R.nearest(x, z, 14); if (n && n.dist < n.edge.width / 2 + .45) return false; for (const e of R.rail.edges) { if (e.flags & 3) continue; const p = e.pts; if (Math.min(Math.abs(p[0] - x), Math.abs(p[p.length - 3] - x)) > e.len + 5) continue; for (let i = 0; i + 5 < p.length; i += 3) { const ex = p[i + 3] - p[i], ez = p[i + 5] - p[i + 2], t = Math.max(0, Math.min(1, ((x - p[i]) * ex + (z - p[i + 2]) * ez) / (ex * ex + ez * ez || 1))); if (Math.hypot(x - p[i] - ex * t, z - p[i + 2] - ez * t) < 2.3) return false; } } return true; };
    const cluster = (x: number, z: number, h: number, n: number) => {
      const op0 = Math.floor(r() * 3), turn = r() < .5 ? 0 : Math.PI, ax = Math.sin(h), az = -Math.cos(h); let k = 0;   // a rough row along h, scooters across it
      for (let i = 0; i < n; i++) {
        const messy = r() < .22, u = (i - n / 2) * (.52 + r() * .2) + (messy ? r() * 2 - 1 : 0), w = messy ? (r() - .5) * 1.8 : (r() - .5) * .35, X = x + ax * u - az * w, Z = z + az * u + ax * w; if (Math.abs(X) > 4000 || Math.abs(Z) > 4000 || !free(X, Z)) continue; const c = `${Math.round(X * 2.4)},${Math.round(Z * 2.4)}`; if (cells.has(c)) continue; cells.add(c);
        const op = r() < .7 ? op0 : Math.floor(r() * 3); this.list.push({ id: this.list.length, x: X, y: g.y, z: Z, heading: h + Math.PI / 2 + turn + (messy ? (r() - .5) * 3 : (r() - .5) * .4), op, operator: OPERATORS[op].name, battery: Math.round(25 + r() * 75), fallen: r() < .11 ? (r() < .5 ? 1 : -1) : 0, busy: false, v: null, m: null, paint: new THREE.Color(OPERATORS[op].color) }); k++;
      } return k;
    };
    const near = (x: number, z: number, n: number, spread: number) => { for (let t = 0; t < 14; t++) { const a = r() * 6.283, d = 2 + r() * spread, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (free(X, Z)) { const e = R.nearest(X, Z, 30, q => q.cls <= 13); if (cluster(X, Z, e ? Math.atan2(e.dirX, -e.dirZ) : r() * 6.28, n)) return; } } };
    const seen: [number, number][] = [], hub = (x: number, z: number, gap = 45) => { if (seen.some(s => Math.hypot(s[0] - x, s[1] - z) < gap)) return false; seen.push([x, z]); return true; };
    for (const p of W.props) if (p.k === 'platform' || p.k === 'ferry_terminal' || p.k === 'railway_station') { if (hub(p.x, p.z, 80) && r() < .8) near(p.x, p.z, 2 + Math.floor(r() * 5), 14); } else if (p.k === 'bicycle_rental' || p.k === 'bicycle_parking' && Math.hypot(p.x, p.z) < 2600) { if (r() < .16 && hub(p.x, p.z, 30)) near(p.x, p.z, 2 + Math.floor(r() * 3), 6); }
    for (const a of W.areas) if (a.k === 'plaza') { const o = a.r[0]; let x = 0, z = 0; for (let i = 0; i < o.length; i += 2) { x += o[i]; z += o[i + 1]; } x /= o.length / 2; z /= o.length / 2; const c = Math.hypot(x, z - 100) < 700, n = c && o.length > 40 ? 3 : c || r() < .4 ? 1 : 0; for (let i = 0; i < n; i++) near(x, z, 3 + Math.floor(r() * 5), 26); }
    this.hubs = this.list.length;
    // pavements: density falls off with the distance from the centre
    const streets = R.edges.filter(e => (e.cls >= 2 && e.cls <= 7 || e.cls === 9) && !(e.flags & 3) && e.len > 18);
    for (let t = 0; t < 9000 && this.list.length < 700; t++) { const e = streets[Math.floor(r() * streets.length)], q = R.at(e, r() * e.len), c = Math.min(Math.hypot(q.x - 0, q.z - 100) / 900, Math.hypot(q.x - 350, q.z - 1000) / 900, Math.hypot(q.x - 740, q.z - 1960) / 700, Math.hypot(q.x + 700, q.z + 400) / 800); if (r() > Math.exp(-c * c) * (e.flags & 8 || e.cls === 9 ? 1 : .35)) continue; const side = r() < .5 ? 1 : -1, w = e.width / 2 + (e.cls === 9 ? -.8 : .75 + r() * .4), p = R.at(e, r() * e.len, side * w); if (free(p.x, p.z)) cluster(p.x, p.z, Math.atan2(p.dx, -p.dz), 1 + Math.floor(r() * r() * 7)); }
  }
  private setLock(kmh: number) {
    const v = this.ride?.s.v; if (!v) return; const k = this.rental.lock = Math.max(0, Math.min(TOP, Math.round(kmh))); v.userData.hold = k > 0 && v.speed > 1; this.ctx.ui.toast(k ? `Speed lock ${k} km/h` : 'Speed lock off');
  }
  rent(s: Spot): boolean {
    const c = this.ctx, p = c.player; if (s.busy || this.ride || p.vehicle || p.state !== 'foot') return false;
    if (c.state.money < UNLOCK) { c.ui.toast(`You need ${UNLOCK} kr to unlock a scooter`); return false; } if (s.battery < 3) { c.ui.toast('Flat battery. Try another one.'); return false; }
    const v = s.v ??= this.spawn(s); s.fallen = 0; v.fallen = 0; v.roll = -TILT * .5; v.locked = false; if (!p.enter(v)) { v.locked = true; return false; }
    v.shine = .9; s.busy = true; addMoney(c, -UNLOCK); this.ride = { s, t0: c.time, end: false }; this.rental.lock = 0; v.userData.cap = TOP / 3.6; v.userData.rental = this.rental; c.bus.emit('scooter:rent', { vehicle: v }); c.ui.toast(`${s.operator} unlocked. ${UNLOCK} kr + ${PER_MIN.toFixed(1).replace('.', ',')} kr per minute`); return true;
  }
  private finish() {
    const c = this.ctx, { s, t0 } = this.ride!, v = s.v!; this.ride = null; const seconds = c.time - t0, lost = v.sink > .3 || c.world.isWater(v.pos.x, v.pos.z), run = Math.ceil(seconds / 60 * PER_MIN), cost = UNLOCK + run + (lost ? LOST : 0); addMoney(c, -(cost - UNLOCK)); stat(c, 'scooterMetres', Math.round(v.userData.trip ?? 0)); v.userData.trip = 0; this.rental.seconds = this.rental.cost = this.rental.lock = undefined;
    c.bus.emit('scooter:return', { vehicle: v, cost, seconds }); if (lost) { c.ui.toast(`Lost scooter fee: ${LOST} kr`); this.list.splice(this.list.indexOf(s), 1); v.userData.lost = true; return; } v.locked = true; v.shine = .9; v.userData.cap = undefined; v.userData.hold = false; s.busy = false; this.store(s);
  }
  private store(s: Spot) { const v = s.v!; s.x = v.pos.x; s.y = v.pos.y; s.z = v.pos.z; s.heading = v.heading; s.fallen = v.fallen; s.m = null; }
  update(dt: number) {
    const c = this.ctx, p = c.player, R = this.ride;
    if (R) {
      const v = R.s.v!; if (R.end || p.vehicle !== v) this.finish(); else {
        const sec = c.time - R.t0, k = v.controls; if (c.input.pressed('speedlock') && c.state.mode === 'playing') this.setLock(LOCKS[(LOCKS.indexOf(this.rental.lock ?? 0) + 1) % LOCKS.length]);
        // braking pauses the lock, throttle resumes it; an empty battery only crawls
        if (k.brake || k.handbrake || k.throttle < 0 || !this.rental.lock) v.userData.hold = false; else if (k.throttle > 0) v.userData.hold = true;
        v.userData.cap = R.s.battery <= 0 ? 1.2 : (this.rental.lock || TOP) / 3.6;
        const m = Math.abs(v.speed) * dt; v.userData.trip = (v.userData.trip ?? 0) + m; const b = R.s.battery; R.s.battery = v.battery = Math.max(0, b - m / 160); if (b > 0 && R.s.battery <= 0) c.ui.toast('Battery empty. Park it and find another one.');
        this.rental.seconds = sec; this.rental.cost = UNLOCK + sec / 60 * PER_MIN; if (Math.abs(v.speed) < 2.2) p.offer({ id: 'scooter-park', key: 'E', dist: .1, label: `Park and pay ${Math.ceil(this.rental.cost)} kr`, run: () => p.exit() });
      }
    }
    if (dt && this.tick++ % 12 === 0) for (const s of this.list) { if (s.away) continue; const d = Math.max(Math.abs(s.x - p.pos.x), Math.abs(s.z - p.pos.z)); if (!s.v && d < NEAR) s.v = this.spawn(s); else if (s.v && !s.busy) { if (s.v.mode === 'dynamic') this.store(s); if (d > NEAR + 25) { this.store(s); this.drop(s.v); s.v = null; } } }
    if (!this.ride && p.state === 'foot' && c.state.mode === 'playing') { let b: Spot | null = null, bd = 1.9; for (const s of this.list) { const v = s.v; if (!v || s.busy) continue; const d = Math.hypot(v.pos.x - p.pos.x, v.pos.z - p.pos.z); if (d < bd && Math.abs(v.pos.y - p.pos.y) < 1.6) { bd = d; b = s; } } if (b) { const s = b; p.offer({ id: 'scooter', key: 'E', dist: bd * .5, label: `Rent ${s.operator} scooter, ${UNLOCK} kr (battery ${Math.round(s.battery)} %)`, run: () => this.rent(s) }); } }
    for (const s of this.list) if (s.v && s.v.shine) s.v.shine = Math.max(0, s.v.shine - dt * .6);
  }
  /** Scooters too far away to be real vehicles. */
  draw(R: VehicleRenderer) {
    const p = this.ctx.camera.position; for (const s of this.list) { if (s.v || s.away || Math.abs(s.x - p.x) > SEE || Math.abs(s.z - p.z) > SEE) continue; if (!s.m) { const o = this.q; o.position.set(s.x, s.y + (s.fallen ? .1 : 0), s.z); o.rotation.set(0, -s.heading, -(s.fallen ? 1.42 * s.fallen : -.13), 'YXZ'); o.updateMatrix(); s.m = o.matrix.clone(); } this.d.matrix = s.m; this.d.color = s.paint; R.draw('escooter', this.d, .85); }
  }
}
