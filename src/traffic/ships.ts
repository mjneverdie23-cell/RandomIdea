/** Harbour life: the small ferry across Vågen, express boats, ships in the fjord, sailing boats, moored ships, wakes. */
import * as THREE from 'three';
import { applyEnv } from '../core/shading.ts';
import type { Ctx, TransitStop, Vehicle } from '../core/types.ts';
import type { Bodies } from './bodies.ts';
import { canvas } from './railview.ts';
import type { Rides } from './rides.ts';
import type { RouteData } from './tram.ts';
import { Poly, clamp, hash, wrap } from './util.ts';
interface Ship { d: RouteData; path: Poly; loop: boolean; twoWay: boolean; /** arc position, direction of travel, speed */ s: number; dir: 1 | -1; v: number; dwell: number; at: number; top: number; accel: number; v3: Vehicle | null; wake: THREE.Mesh | null; stops: (TransitStop | null)[]; seed: number; len: number }
const SPEED: Record<string, number> = { beffen: 4, expressboat: 14, carferry: 7.5, cruise: 7, sailboat: 2.6, fishingboat: 4.2, motorboat: 11 }, ACCEL: Record<string, number> = { beffen: .5, expressboat: .45, carferry: .12 };
const smooth = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
export class Harbour {
  name = 'ships'; ships: Ship[] = []; private b: Bodies; private moored: { d: RouteData; v: Vehicle | null; seed: number }[] = []; private wakeMat: THREE.Material; private wakeGeo: THREE.BufferGeometry; private P = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 }; private tick = 0; private small: boolean;
  constructor(ctx: Ctx, bodies: Bodies, routes: RouteData[], rides: Rides, small = true) {
    this.b = bodies; this.small = small; const NAMES: Record<string, string> = { beffen: 'Ferry across Vågen', express1: 'Express boat west', express2: 'Express boat north', askoy: 'Car ferry' }, COL: Record<string, string> = { beffen: '#e0662b', express1: '#2b6fb3', express2: '#2b6fb3', askoy: '#5b6b78' };
    const tex = canvas(128, 256, c => { const g = c.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(.25, 'rgba(235,244,246,.55)'); g.addColorStop(1, 'rgba(225,238,242,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(54, 0); c.lineTo(74, 0); c.lineTo(128, 256); c.lineTo(0, 256); c.fill(); c.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 900; i++) { const y = hash(i, 31) * 256; c.fillStyle = `rgba(0,0,0,${.15 + hash(i, 32) * .5})`; c.beginPath(); c.arc(hash(i, 33) * 128, y, 1 + hash(i, 34) * (2 + y / 40), 0, 7); c.fill(); } c.fillStyle = 'rgba(0,0,0,.35)'; c.beginPath(); c.moveTo(62, 60); c.lineTo(66, 60); c.lineTo(100, 256); c.lineTo(28, 256); c.fill(); }, false);
    this.wakeMat = applyEnv(new THREE.MeshStandardMaterial({ map: tex, transparent: true, depthWrite: false, roughness: .9, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -12 }), ctx, { wet: 0, snow: 0, key: 'wake' }); this.wakeGeo = new THREE.PlaneGeometry(1, 1, 1, 10).rotateX(-Math.PI / 2).translate(0, 0, .5);   // grows astern (+z), v = 1 at the hull
    let k = 0; for (const d of routes) {
      if (d.kind === 'berth') this.moored.push({ d, v: null, seed: this.moored.length }); if (d.kind !== 'ship') continue; k++; const path = new Poly(Float64Array.from(d.p)), loop = d.dir === 1, L = this.b.spec(d.line).size[2];
      const s: Ship = { d, path, loop, twoWay: !loop, s: hash(k, 41) * path.len, dir: hash(k, 42) < .5 && !loop ? -1 : 1, v: 0, dwell: 0, at: -1, top: SPEED[d.line] ?? 5, accel: ACCEL[d.line] ?? .4, v3: null, wake: null, stops: [null, null], seed: k, len: L };
      if (d.id === 'express1') { s.s = 0; s.at = 0; s.dwell = 25; s.dir = 1; } if (d.id === 'express2') { s.s = 900; s.dir = -1; } if (d.id === 'beffen') { s.s = 0; s.at = 0; s.dwell = 20; s.dir = 1; }
      if (!loop) { d.stops.forEach(([n], i) => { if (!n) return; const q = path.at(i ? path.len : 0), t: TransitStop = { id: `ferry-${d.id}-${i}`, name: n, kind: 'ferry', x: q.x, y: 0, z: q.z }; s.stops[i] = t; if (!ctx.traffic.stops.some(o => o.name === n && o.kind === 'ferry')) ctx.traffic.stops.push(t); }); const pts: [number, number][] = []; for (let i = 0; i < d.p.length; i += 3) pts.push([d.p[i], d.p[i + 2]]); ctx.traffic.lines.push({ id: d.id, name: NAMES[d.id] ?? d.id, kind: 'ferry', color: COL[d.id] ?? '#5b6b78', pts }); }
      this.ships.push(s);
      if (d.id === 'beffen') rides.list.push({ id: 'beffen', get label() { return `the ferry to ${s.stops[s.at === 0 ? 1 : 0]?.name ?? 'the other side'}`; }, cars: () => s.v3 ? [s.v3] : [], at: () => s.dwell > 0 && s.at >= 0 ? s.stops[s.at] : null, next: () => s.stops[s.dir > 0 ? 1 : 0]?.name ?? null, reach: 6, exit: v => this.ashore(ctx, v) });
    }
  }
  /** Nearest dry spot next to the boat. */
  private ashore(ctx: Ctx, v: Vehicle) { const W = ctx.world; for (let r = 3; r < 26; r += 1) for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2, x = v.pos.x + Math.cos(a) * r, z = v.pos.z + Math.sin(a) * r; if (W.shore(x, z) > 1.2 && !W.collide(x, z, .4, W.heightAt(x, z)).hit) return { x, y: W.heightAt(x, z), z, heading: a + Math.PI / 2 }; } return { x: v.pos.x, y: 3, z: v.pos.z, heading: 0 }; }
  private heading(s: Ship): number {
    const p = s.path, a = p.at(clamp(s.s + 6, 0, p.len), this.P), x = a.x, z = a.z, b = p.at(clamp(s.s - 6, 0, p.len), this.P); let h = Math.atan2(x - b.x, b.z - z); if (s.d.line === 'beffen') { const turn = (q: number, d: number) => { const base = Math.cos(q - h) < 0 ? q + Math.PI : q; h += wrap(base - h) * (1 - smooth((d - 3) / 30)); }; turn(s.d.h ?? h, s.s); turn(s.d.h2 ?? h, p.len - s.s); return h; }
    if (s.dir < 0) h += Math.PI; if (!s.loop && s.s < 130 && s.d.h !== undefined && s.stops[0]) { const berth = Math.cos(s.d.h - (h + (s.dir > 0 ? Math.PI : 0))) < 0 ? s.d.h + Math.PI : s.d.h, k = s.dir > 0 ? smooth((s.s - 28) / 90) : smooth(s.s / 60); h = berth + wrap(h - berth) * k; } return h;
  }
  update(dt: number, ctx: Ctx) {
    const P = ctx.player.pos, wave = ctx.env.waveHeight; this.tick++;
    for (const s of this.ships) {
      const len = s.path.len;
      if (s.dwell > 0) { s.dwell -= dt; s.v = 0; if (s.dwell <= 0) { s.dir = s.at === 0 ? 1 : -1; s.at = -1; if (s.v3 && s.stops[0]) ctx.audio.play('ship_horn', { pos: s.v3.pos, vol: .5 }); } }
      else {
        const p = s.path.at(s.s, this.P); let top = p.x > -960 && p.z > -1010 && p.x < 200 ? Math.min(s.top, 5) : s.top; if (!s.loop) top = Math.min(top, Math.sqrt(2 * s.accel * .8 * Math.max(0, s.dir > 0 ? len - s.s : s.s)) + .25); s.v += clamp(top - s.v, -s.accel * 1.4 * dt, s.accel * dt); s.s += s.v * s.dir * dt;
        if (s.loop) { if (s.s > len) s.s -= len; } else if (s.s <= .2 && s.dir < 0) this.dock(s, 0); else if (s.s >= len - .2 && s.dir > 0) this.dock(s, 1);
      }
      const p = s.path.at(s.s, this.P), x = p.x, z = p.z, R = s.len > 30 ? 3000 : s.d.line === 'sailboat' ? 1800 : 1100, d = Math.hypot(x - P.x, z - P.z), out = Math.max(Math.abs(x), Math.abs(z)) > 5300; if (d > R + 150 || out) { this.drop(ctx, s); continue; }
      if (!s.v3) { if (d > R) continue; s.v3 = this.b.spawn(s.d.line, x, 0, z, 0, { locked: true }); s.v3.userData.noEnter = true; } this.float(ctx, s.v3, x, z, this.heading(s), s.seed, wave); s.v3.speed = s.v; s.v3.vel.set(p.dx * s.v * s.dir, 0, p.dz * s.v * s.dir); s.v3.lights = ctx.env.uniforms.uNight.value > .2 || ctx.state.weather === 'fog';
      this.trail(ctx, s, x, z, p.dx * s.dir, p.dz * s.dir, d);
    }
    if (this.tick % 20 === 0 || this.tick < 3) for (const m of this.moored) { const big = m.d.line === 'cruise' || m.d.line === 'tallship' || m.d.line === 'carferry' || m.d.line === 'expressboat'; if (!big && !this.small) continue; const d = Math.hypot(m.d.p[0] - P.x, m.d.p[2] - P.z), R = big ? 2600 : 330; if (m.v && (!this.b.exists(m.v) || m.v.mode === 'dynamic' && !big)) { m.v = null; m.seed = -1; } if (m.seed < 0) continue; if (!m.v && d < R) { const c = this.b.spec(m.d.line).colors; m.v = this.b.spawn(m.d.line, m.d.p[0], 0, m.d.p[2], m.d.dir, { mode: big ? 'kinematic' : 'parked', driver: 'none', locked: big, color: c ? c[Math.floor(hash(m.seed, 51) * c.length)] : undefined }); if (big) m.v.userData.noEnter = true; } else if (m.v && d > R + 60) { this.b.remove(m.v); m.v = null; } }
    for (const m of this.moored) if (m.v && m.v.mode !== 'dynamic' && Math.hypot(m.v.pos.x - P.x, m.v.pos.z - P.z) < 700) this.float(ctx, m.v, m.d.p[0], m.d.p[2], m.d.dir, m.seed, wave);
  }
  private float(ctx: Ctx, v: Vehicle, x: number, z: number, h: number, seed: number, wave: (x: number, z: number) => number) {
    const L = v.spec.size[2], W = v.spec.size[0], k = 1 / (1 + L / 18), sx = Math.sin(h), sz = -Math.cos(h), t = ctx.time, a = wave(x + sx * L * .35, z + sz * L * .35), b = wave(x - sx * L * .35, z - sz * L * .35), c = wave(x - sz * W * .5, z + sx * W * .5), e = wave(x + sz * W * .5, z - sx * W * .5);
    v.pos.set(x, (a + b + c + e) / 4 * Math.min(1, k * 2.2) + Math.sin(t * .7 + seed) * .035 * k * 2, z); v.heading = wrap(h); v.pitch = Math.atan2(a - b, L * .7) * Math.min(1, k * 1.6) + Math.sin(t * .5 + seed * 2) * .008 * k; v.roll = -Math.atan2(c - e, W) * k * 1.2 + Math.sin(t * .62 + seed * 3) * .02 * k * 1.6;
  }
  private dock(s: Ship, end: 0 | 1) { s.v = 0; s.s = end ? s.path.len : 0; s.at = end; const n = s.stops[end]; s.dwell = !n ? 45 : s.d.line === 'beffen' ? 32 : 70; }
  private drop(ctx: Ctx, s: Ship) { if (s.v3) { this.b.remove(s.v3); s.v3 = null; } if (s.wake) { ctx.scene.remove(s.wake); s.wake = null; } }
  private trail(ctx: Ctx, s: Ship, x: number, z: number, dx: number, dz: number, d: number) {
    const show = s.v > .8 && d < 1600; if (!show) { if (s.wake) s.wake.visible = false; return; } if (!s.wake) { s.wake = new THREE.Mesh(this.wakeGeo, this.wakeMat); s.wake.renderOrder = 3; ctx.scene.add(s.wake); }
    const w = s.wake, W = this.b.spec(s.d.line).size[0], l = clamp(s.v * (4 + s.len * .12), 5, 170); w.visible = true; w.position.set(x + dx * s.len * .36, .14 + ctx.env.waveHeight(x - dx * s.len, z - dz * s.len) * .6, z + dz * s.len * .36); w.rotation.set(0, -Math.atan2(dx, -dz), 0); w.scale.set(W * 1.1 + s.v * 1.3, 1, l + s.len * .8);
  }
}
