/** On-screen controls for phones and tablets. Writes to input.virtual only. */
import type { Ctx } from '../core/types.ts';
import type { Action } from '../core/input.ts';
import { Flag, h, icon } from './dom.ts';

export class Touch {
  root: HTMLElement; private on: Flag; private car: Flag; private stick = { id: -1, x: 0, y: 0, dx: 0, dy: 0 }; private base: HTMLElement; private knob: HTMLElement; private look = { id: -1, x: 0, y: 0 }; private pedal = { gas: false, brake: false }; private taps: { a: Action; n: number }[] = []; private ctx: Ctx; private was = false;
  constructor(ui: HTMLElement, ctx: Ctx, open: { map(): void; phone(): void; pause(): void }) {
    this.ctx = ctx; const r = this.root = h('div', 'touch', ui); this.on = new Flag(r); this.car = new Flag(r, 'car'); const L = h('div', 'tl-pad', r), R = h('div', 'tr-pad', r); this.base = h('div', 'stick', r); this.knob = h('i', '', this.base); const V = ctx.input.virtual;
    L.addEventListener('pointerdown', e => { const s = this.stick; if (s.id >= 0) return; L.setPointerCapture(e.pointerId); s.id = e.pointerId; s.x = e.clientX; s.y = e.clientY; s.dx = s.dy = 0; this.base.style.transform = `translate(${s.x}px,${s.y}px)`; this.base.classList.add('act'); }); L.addEventListener('pointermove', e => { const s = this.stick; if (e.pointerId !== s.id) return; const m = 52; let dx = e.clientX - s.x, dy = e.clientY - s.y; const d = Math.hypot(dx, dy); if (d > m) { dx *= m / d; dy *= m / d; } s.dx = dx / m; s.dy = dy / m; this.knob.style.transform = `translate(${dx}px,${dy}px)`; });
    const endL = (e: PointerEvent) => { if (e.pointerId !== this.stick.id) return; this.stick.id = -1; this.stick.dx = this.stick.dy = 0; this.knob.style.transform = ''; this.base.classList.remove('act'); }; L.addEventListener('pointerup', endL); L.addEventListener('pointercancel', endL);
    R.addEventListener('pointerdown', e => { if (this.look.id >= 0) return; R.setPointerCapture(e.pointerId); this.look = { id: e.pointerId, x: e.clientX, y: e.clientY }; }); R.addEventListener('pointermove', e => { const l = this.look; if (e.pointerId !== l.id) return; V.lookX += (e.clientX - l.x) * .0055; V.lookY += (e.clientY - l.y) * .0045; l.x = e.clientX; l.y = e.clientY; }); const endR = (e: PointerEvent) => { if (e.pointerId === this.look.id) this.look.id = -1; }; R.addEventListener('pointerup', endR); R.addEventListener('pointercancel', endR);
    const hold = (cls: string, ic: string, label: string, a: Action | null, f?: (d: boolean) => void) => { const b = h('button', 'tb ' + cls, r); b.type = 'button'; b.setAttribute('aria-label', label); icon(ic, b); b.addEventListener('pointerdown', e => { e.preventDefault(); b.setPointerCapture(e.pointerId); b.classList.add('dn'); if (a) V.down.add(a); f?.(true); }); const up = () => { b.classList.remove('dn'); if (a) V.down.delete(a); f?.(false); }; b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('lostpointercapture', up); return b; };
    hold('f b1', 'up', 'Jump', 'jump'); hold('f b2', 'run', 'Run', 'sprint'); hold('f b3', 'fist', 'Hit or shoot', 'attack'); hold('f b4', 'eye', 'Aim', 'aim'); hold('b5', 'door', 'Enter or leave a vehicle', 'enter');
    hold('v gas', 'up', 'Gas', null, d => { this.pedal.gas = d; }); hold('v brk', 'stop', 'Brake', null, d => { this.pedal.brake = d; }); hold('v b2', 'horn', 'Horn', 'horn'); hold('v b3', 'note', 'Next station', 'radio'); hold('v b4', 'hand', 'Handbrake', 'handbrake');
    const top = h('div', 'ttop', r), t = (ic: string, l: string, run: () => void) => { const b = h('button', 'tb sm', top); b.type = 'button'; b.setAttribute('aria-label', l); icon(ic, b); b.addEventListener('click', run); }; t('camera', 'Change camera', () => this.tap('camera')); t('phone', 'Phone', open.phone); t('map', 'Map', open.map); t('cog', 'Pause', open.pause);
  }
  /** Press an action for a couple of frames. */
  tap(a: Action) { this.ctx.input.virtual.down.add(a); this.taps.push({ a, n: 2 }); }
  update() {
    const c = this.ctx, V = c.input.virtual, on = c.settings.touch && (c.state.mode === 'playing' || c.state.mode === 'photo'), veh = !!c.player.vehicle && c.player.state !== 'passenger'; for (let i = this.taps.length - 1; i >= 0; i--) if (--this.taps[i].n < 0) { V.down.delete(this.taps[i].a); this.taps.splice(i, 1); }
    this.on.set(on && c.state.mode === 'playing'); this.car.set(veh); if (!on) { if (this.was) { V.x = V.y = 0; V.down.clear(); this.pedal.gas = this.pedal.brake = false; this.was = false; } return; } this.was = true; const s = this.stick, dz = (v: number) => Math.abs(v) < .12 ? 0 : v; V.x = dz(s.dx); V.y = veh ? (this.pedal.gas ? 1 : 0) - (this.pedal.brake ? 1 : 0) : -dz(s.dy);
  }
}
