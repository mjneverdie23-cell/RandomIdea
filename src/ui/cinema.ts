/** Camera work owned by the UI: the title flight and photo mode. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { setState } from '../core/state.ts';
import { clock, h, button, icon } from './dom.ts';
import { WEATHERS } from './menus.ts';

/** Camera position and look-at point per key, metres. y is above the sea. */
const KEYS: number[][] = [
  [-420, 46, -760, 120, 20, -330], [-190, 30, -520, 60, 12, -300], [-60, 38, -300, 40, 22, -560], [90, 74, -40, -60, 14, -480], [330, 120, 60, 40, 20, -200], [520, 150, 420, 120, 20, 150], [260, 96, 760, -140, 40, 500], [-240, 110, 860, -260, 50, 480], [-620, 80, 420, -300, 30, 60], [-900, 70, -220, -500, 10, -480], [-760, 58, -760, -200, 10, -600],
];
const cr = (a: number, b: number, c: number, d: number, t: number) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
export class TitleFlight {
  private t = Math.random() * KEYS.length; private look = new THREE.Vector3();
  update(dt: number, ctx: Ctx) {
    this.t = (this.t + dt / 17) % KEYS.length; const i = this.t | 0, f = this.t - i, n = KEYS.length, K = [KEYS[(i + n - 1) % n], KEYS[i], KEYS[(i + 1) % n], KEYS[(i + 2) % n]], v = (j: number) => cr(K[0][j], K[1][j], K[2][j], K[3][j], f), c = ctx.camera;
    c.position.set(v(0), v(1), v(2)); c.position.y = Math.max(c.position.y, ctx.world.heightAt(c.position.x, c.position.z) + 22); this.look.set(v(3), v(4), v(5)); c.lookAt(this.look); if (c.fov !== 50) { c.fov = 50; c.updateProjectionMatrix(); }
  }
}
export class PhotoMode {
  root: HTMLElement; private yaw = 0; private pitch = 0; private roll = 0; private pos = new THREE.Vector3(); private fov = 50; private f = new THREE.Vector3(); private hidden = false; private hour!: HTMLInputElement; private saved = { hour: 0, weather: 'cloudy' as any, auto: true }; private bar: HTMLElement; private dragging = false;
  onClose = () => {}; onShot = () => {};
  constructor(ui: HTMLElement, ctx: Ctx) {
    const r = this.root = h('div', 'photo screen', ui), look = h('div', 'pad', r), b = this.bar = h('div', 'pbar', r); let id = -1, x = 0, y = 0;
    look.addEventListener('pointerdown', e => { id = e.pointerId; x = e.clientX; y = e.clientY; look.setPointerCapture(id); if (this.hidden) this.hide(false); this.dragging = true; }); look.addEventListener('pointermove', e => { if (e.pointerId !== id) return; const k = .0032 * this.fov / 50; this.yaw -= (e.clientX - x) * k; this.pitch = Math.max(-1.5, Math.min(1.5, this.pitch + (e.clientY - y) * k)); x = e.clientX; y = e.clientY; }); look.addEventListener('pointerup', () => { id = -1; this.dragging = false; }); look.addEventListener('wheel', e => { this.fov = Math.max(12, Math.min(100, this.fov * Math.exp(Math.sign(e.deltaY) * .08))); }, { passive: true });
    const sl = (l: string, min: number, max: number, step: number, get: () => number, set: (v: number) => void, fmt: (v: number) => string) => { const w = h('label', 'psl', b); const s = h('span', '', w, l), i = h('input', '', w), o = h('output', '', w); void s; i.type = 'range'; i.min = String(min); i.max = String(max); i.step = String(step); const draw = () => { o.textContent = fmt(+i.value); i.style.setProperty('--p', String((+i.value - min) / (max - min))); }; i.addEventListener('input', () => { set(+i.value); draw(); }); this.sync.push(() => { i.value = String(get()); draw(); }); return i; };
    this.hour = sl('Time', 0, 24, .05, () => ctx.state.hour, v => { ctx.state.hour = Math.min(23.99, v); }, clock); sl('Lens', 12, 100, 1, () => this.fov, v => { this.fov = v; }, v => `${Math.round(18 / Math.tan(v * Math.PI / 360))} mm`); sl('Tilt', -45, 45, 1, () => this.roll, v => { this.roll = v; }, v => `${v}°`);
    const w = h('div', 'seg wx', b); for (const [k, n] of WEATHERS) button(n, w, () => { setState(ctx, { weather: k, autoWeather: false }); ctx.env.setWeather(k, 0); [...w.children].forEach((c, i) => c.classList.toggle('cur', WEATHERS[i][0] === k)); }, 'sb'); this.sync.push(() => [...w.children].forEach((c, i) => c.classList.toggle('cur', WEATHERS[i][0] === ctx.state.weather)));
    const cb = h('div', 'cb', b); button('Take photo', cb, () => this.onShot(), 'btn main', 'camera'); button('Hide controls', cb, () => this.hide(true)); button('Done', cb, () => this.onClose(), 'btn', 'close'); h('p', 'tip', b, 'Drag to look. W A S D to move, Q and E for height, Shift for speed. Take a screenshot with your device while the controls are hidden.'); void icon;
  }
  private sync: (() => void)[] = [];
  hide(v: boolean) { this.hidden = v; this.root.classList.toggle('clean', v); }
  start(ctx: Ctx) { this.saved = { hour: ctx.state.hour, weather: ctx.state.weather, auto: ctx.state.autoWeather }; const c = ctx.camera; c.getWorldDirection(this.f); this.yaw = Math.atan2(this.f.x, -this.f.z); this.pitch = Math.asin(this.f.y); this.pos.copy(c.position); this.roll = 0; this.fov = c.fov; this.sync.forEach(f => f()); this.hide(false); this.root.classList.add('on'); }
  stop(ctx: Ctx) { this.root.classList.remove('on'); ctx.state.hour = this.saved.hour; setState(ctx, { weather: this.saved.weather, autoWeather: this.saved.auto }); ctx.env.setWeather(this.saved.weather, 0); }
  update(dt: number, ctx: Ctx) {
    const k = ctx.input.keys, s = (k.has('ShiftLeft') ? 45 : 11) * dt, ax = (k.has('KeyD') ? 1 : 0) - (k.has('KeyA') ? 1 : 0) + ctx.input.virtual.x, ay = (k.has('KeyW') ? 1 : 0) - (k.has('KeyS') ? 1 : 0) + ctx.input.virtual.y, up = (k.has('KeyE') ? 1 : 0) - (k.has('KeyQ') ? 1 : 0), cp = Math.cos(this.pitch); this.f.set(Math.sin(this.yaw) * cp, Math.sin(this.pitch), -Math.cos(this.yaw) * cp);
    this.pos.addScaledVector(this.f, ay * s); this.pos.x += Math.cos(this.yaw) * ax * s; this.pos.z += Math.sin(this.yaw) * ax * s; this.pos.y += up * s; const p = ctx.player.pos, d = Math.hypot(this.pos.x - p.x, this.pos.z - p.z); if (d > 400) { this.pos.x = p.x + (this.pos.x - p.x) * 400 / d; this.pos.z = p.z + (this.pos.z - p.z) * 400 / d; } this.pos.y = Math.max(ctx.world.isWater(this.pos.x, this.pos.z) ? .4 : ctx.world.heightAt(this.pos.x, this.pos.z) + .3, Math.min(this.pos.y, 900));
    const c = ctx.camera; c.position.copy(this.pos); c.up.set(0, 1, 0); c.lookAt(this.pos.x + this.f.x, this.pos.y + this.f.y, this.pos.z + this.f.z); if (this.roll) c.rotateZ(-this.roll * Math.PI / 180); if (Math.abs(c.fov - this.fov) > .01) { c.fov = this.fov; c.updateProjectionMatrix(); }
  }
}
