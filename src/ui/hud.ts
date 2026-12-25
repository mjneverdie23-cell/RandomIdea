import type { Ctx, Vehicle, Weather } from '../core/types.ts';
import { clock, dist, Flag, h, icon, kr, mmss, Num, setIcon, Txt } from './dom.ts';
import { tr } from './i18n.ts';
import { districtAt, streetAt } from './places.ts';
import type { Gps } from './gps.ts';

const WX: Record<Weather, [icon: string, base: number]> = { clear: ['sun', 14], cloudy: ['cloud', 11], overcast: ['cloud', 9], rain: ['rain', 8], storm: ['storm', 7], fog: ['fog', 6], snow: ['snow', -2] };
export const temperature = (w: Weather, hour: number) => Math.round(WX[w][1] + 3 * Math.cos((hour - 15) / 24 * Math.PI * 2));
export const weatherIcon = (w: Weather, hour: number) => w === 'clear' && (hour < 6 || hour > 21) ? 'moon' : WX[w][0];
const arc = (r: number, a0: number, a1: number) => { const p = (a: number) => `${(100 + r * Math.sin(a * Math.PI / 180)).toFixed(2)} ${(100 - r * Math.cos(a * Math.PI / 180)).toFixed(2)}`; return `M${p(a0)}A${r} ${r} 0 0 ${a1 > a0 ? 1 : 0} ${p(a1)}`; };
/** What the vehicles system may tell us about a rented scooter (all optional). */
/** The running scooter rental. `lock` is the speed the rider locked in km/h, 0 = off. */
export interface Rental { seconds?: number; cost?: number; lock?: number; setLock?(kmh: number): void }
export const LOCKS = [0, 10, 20, 35, 50];
export const rental = (c: Ctx): Rental => c.vehicles.rental ?? {};

export class Hud {
  root: HTMLElement; mapSlot: HTMLElement; private t: Record<string, Txt> = {}; private f: Record<string, Flag> = {}; private n: Record<string, Num> = {}; private wIc: SVGSVGElement; private gunIc: SVGSVGElement; private toasts: HTMLElement; private queue: { text: string; ms: number }[] = [];
  private slow = 0; private street = ''; private place = ''; private placeT = 0; private vehT = 0; private lastV: Vehicle | null = null; private subT = 0; private bigT = 0; private bigEl: HTMLElement; private dmg: HTMLElement; private money = NaN; private moneyT = 0; private moneyD: Txt; private starT = 0; private rent = { t: 0, on: false }; private hurtT = 0; private radioT = 0;
  onPrompt: ((key: string) => void) | null = null;
  constructor(ui: HTMLElement, ctx: Ctx, gps: Gps) {
    this.gps = gps; const r = this.root = h('div', 'hud', ui); const T = (k: string, e: HTMLElement) => { this.t[k] = new Txt(e); return e; }, F = (k: string, e: Element, c?: string) => { this.f[k] = new Flag(e, c); return e; };
    const bl = h('div', 'bl', r), mm = this.mapSlot = h('div', 'mm', bl); const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('viewBox', '0 0 200 200'); svg.setAttribute('class', 'rim');
    const ring = (cls: string, a0: number, a1: number) => { for (const c of ['bg ' + cls, 'fg ' + cls]) { const p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('d', arc(94, a0, a1)); p.setAttribute('pathLength', '100'); p.setAttribute('class', c); svg.appendChild(p); if (c[0] === 'f') { this.n[cls] = new Num(p, '--v', '', 1); F(cls, p); this.f[cls + 'low'] = new Flag(p, 'low'); this.f[cls + 'bg'] = new Flag(p.previousElementSibling!, 'on'); } } };
    ring('hp', -178, -92); ring('ar', -88, -46); ring('st', 178, 92); mm.appendChild(svg);
    const loc = h('div', 'loc', bl); F('loc', loc); T('dist', h('span', 'district', loc)); T('street', h('b', '', loc)); T('gps', F('gps', h('span', 'gps', loc)) as HTMLElement);
    const tr = h('div', 'tr', r), row = h('div', 'row', tr); T('clock', h('b', 'clock', row)); this.wIc = icon('cloud', row); T('temp', h('span', 'temp', row)); T('money', h('div', 'money', tr)); this.moneyD = new Txt(h('div', 'delta', tr)); F('delta', this.moneyD.el); this.f.neg = new Flag(this.moneyD.el, 'neg');
    const st = h('div', 'stars', tr); F('stars', st); this.f.flash = new Flag(st, 'flash'); for (let i = 1; i <= 5; i++) this.f['s' + i] = new Flag(icon('star', st), 'lit');
    const gun = h('div', 'gun', tr); F('gun', gun); this.gunIc = icon('gun', gun); T('ammo', h('b', '', gun)); T('gunn', h('span', '', gun));
    const br = h('div', 'br', r); F('veh', br); T('vname', h('div', 'vname', br)); const sp = h('div', 'speed', br); const lim = h('div', 'limit', sp); F('limit', lim); T('limit', h('span', '', lim)); T('kmh', h('b', '', sp)); T('unit', h('span', '', sp, 'km/h')); const pw = h('div', 'power', br); this.n.pw = new Num(h('i', '', pw), '--v', '', .02);
    const ex = h('div', 'extra', br); const bat = h('div', 'bat', ex); F('bat', bat); this.f.batlow = new Flag(bat, 'low'); icon('battery', bat); T('bat', h('span', '', bat)); const re = h('div', 'rent', ex); F('rent', re); T('rent', h('span', '', re)); const dm = h('div', 'dam', ex); F('dam', dm); icon('wrench', dm); T('dam', h('span', '', dm));
    const tl = h('div', 'tl', r), ob = h('div', 'obj', tl); F('obj', ob); T('obj', h('span', '', ob)); this.toasts = h('div', 'toasts', tl);
    const bc = h('div', 'bc', r), pr = h('button', 'prompt', bc); pr.type = 'button'; F('prompt', pr); T('key', h('kbd', '', pr)); T('prompt', h('span', '', pr)); pr.addEventListener('click', () => this.onPrompt?.(ctx.player.interaction?.key ?? 'E')); const sub = h('div', 'sub', bc); F('sub', sub); T('who', h('b', '', sub)); T('sub', h('span', '', sub));
    const ra = h('div', 'radio', r); F('radio', ra); T('rname', h('b', '', ra)); T('rsong', h('span', '', ra));
    F('cross', h('div', 'cross', r)); this.dmg = h('div', 'dmg', r); F('dmg', this.dmg); F('low', h('div', 'lowhp', r)); this.bigEl = h('div', 'big', ui); F('big', this.bigEl); T('big', h('b', '', this.bigEl)); T('bigs', h('span', '', this.bigEl));
    ctx.bus.on('scooter:rent', () => { this.rent = { t: ctx.time, on: true }; }); ctx.bus.on('scooter:return', e => { this.rent.on = false; this.toast(`Scooter returned. ${mmss(e.seconds)}, ${kr(e.cost)}`); });
    ctx.bus.on('player:damage', e => this.hurt(ctx, e)); ctx.bus.on('player:dead', () => this.big('Wasted', 'You wake up at Haukeland hospital. The bill is real.', 'fail', 4600)); ctx.bus.on('player:busted', () => this.big('Busted', 'A night at the station in the town hall quarter.', 'fail', 4600)); ctx.bus.on('player:respawn', () => { this.bigT = 0; });
    ctx.bus.on('state', e => { if (e.key === 'wanted') this.starT = 4; });
  }
  private gps: Gps;
  /** The same message with a new number (speed lock steps) replaces the one on screen instead of queueing behind it. */
  toast(text: string, ms = 4200) { if (text.startsWith('Speed lock')) { const old = [...this.toasts.children].find(e => ((e as any).src0 as string)?.startsWith('Speed lock')); if (old) { old.textContent = tr(text); (old as any).src0 = text; return; } } if (this.toasts.childElementCount < 3) this.showToast(text, ms); else if (this.queue.length < 6) this.queue.push({ text, ms }); }
  private showToast(text: string, ms: number) { const e = h('div', 'toast', this.toasts, text); requestAnimationFrame(() => e.classList.add('on')); setTimeout(() => { e.classList.remove('on'); setTimeout(() => { e.remove(); const q = this.queue.shift(); if (q) this.showToast(q.text, q.ms); }, 260); }, ms); }
  subtitle(text: string, ms = 4000, who = '') { this.t.sub.set(text); this.t.who.set(who); this.f.sub.set(!!text); this.subT = ms / 1000; }
  big(title: string, sub = '', kind: 'pass' | 'fail' | 'info' = 'info', ms = 4200) { this.t.big.set(title); this.t.bigs.set(sub); this.bigEl.className = 'big ' + kind; this.f.big = new Flag(this.bigEl); this.f.big.set(true); this.bigT = ms / 1000; }
  /** Radio station card; shown for a moment. */
  station(name: string, song: string) { this.t.rname.set(name); this.t.rsong.set(song); this.f.radio.set(true); this.radioT = 4; }
  objective(text: string | null) { this.t.obj.set(text ?? ''); this.f.obj.set(!!text); }
  private hurt(ctx: Ctx, e: { amount: number; from?: string; x?: number; z?: number }) {
    this.hurtT = .7; const p = ctx.player; if (e.x !== undefined && e.z !== undefined) { this.dmg.classList.add('dir'); this.dmg.style.setProperty('--a', `${Math.round((Math.atan2(e.x - p.pos.x, p.pos.z - e.z) - p.yaw) * 57.3)}deg`); } else this.dmg.classList.remove('dir'); this.dmg.style.setProperty('--o', String(Math.min(1, .35 + e.amount / 40)));
  }
  update(real: number, ctx: Ctx, shown: boolean) {
    const s = ctx.state, p = ctx.player, t = this.t, f = this.f, n = this.n, v = p.vehicle;
    if (this.bigT > 0 && (this.bigT -= real) <= 0) f.big?.set(false); if (this.subT > 0 && (this.subT -= real) <= 0) f.sub.set(false); if (this.radioT > 0 && (this.radioT -= real) <= 0) f.radio.set(false); if (!shown) return;
    n.hp.set(Math.max(0, s.health)); f.hp.set(s.health > .5); f.hplow.set(s.health < 28); f.hpbg.set(true); n.ar.set(s.armor); f.ar.set(s.armor > .5); f.arbg.set(s.armor > .5); n.st.set(s.stamina); f.st.set(s.stamina > .5); f.stlow.set(s.stamina < 22); f.stbg.set(true); f.low.set(s.health > 0 && s.health < 28);
    t.clock.set(clock(s.hour)); setIcon(this.wIc, weatherIcon(s.weather, s.hour)); t.temp.set(`${temperature(s.weather, s.hour)}°`);
    if (s.money !== this.money) { if (!Number.isNaN(this.money)) { const d = s.money - this.money; this.moneyD.set((d > 0 ? '+ ' : '− ') + kr(Math.abs(d)).slice(3)); f.neg.set(d < 0); f.delta.set(true); this.moneyT = 2.600; } this.money = s.money; t.money.set(kr(s.money)); } if (this.moneyT > 0 && (this.moneyT -= real) <= 0) f.delta.set(false);
    f.stars.set(s.wanted > 0); for (let i = 1; i <= 5; i++) f['s' + i].set(i <= s.wanted); if (this.starT > 0) this.starT -= real; f.flash.set(s.wanted > 0 && (this.starT > 0 || s.flags.searching === true));
    const w = (p as any).weapon as { name?: string; icon?: string; ammo?: number; mag?: number } | undefined, armed = !!(w ?? (p as any).armed) && !v; f.gun.set(armed); if (armed) { setIcon(this.gunIc, w?.icon ?? (w?.name === 'Fists' ? 'fist' : 'gun')); const am = w?.ammo ?? (typeof s.flags.ammo === 'number' ? s.flags.ammo : undefined); t.ammo.set(am === undefined ? '' : w?.mag !== undefined ? `${w.mag} / ${am}` : String(am)); t.gunn.set(w?.name ?? ''); }
    f.cross.set(armed && ((p as any).aiming === true || ctx.input.held('aim')));
    // vehicle
    f.veh.set(!!v && p.state !== 'passenger'); if (v) {
      const kmh = Math.abs(v.speed) * 3.6, boat = v.spec.kind === 'boat' || v.spec.kind === 'ferry'; t.kmh.set(String(Math.round(boat ? kmh / 1.852 : kmh))); t.unit.set(boat ? 'knots' : 'km/h'); n.pw.set(Math.min(1, Math.abs(v.speed) / v.spec.topSpeed));
      if (v !== this.lastV) { this.vehT = 4; t.vname.set(v.spec.name); } const e = v.battery !== undefined; f.bat.set(e); if (e) { const b = v.battery! > 1 ? v.battery! : v.battery! * 100; t.bat.set(`${Math.round(b)} %`); f.batlow.set(b < 15); }
      const sc = v.spec.kind === 'escooter' && this.rent.on; const R = rental(ctx); f.rent.set(sc); f.limit.set(sc && !!R.lock); if (sc) { if (R.lock) t.limit.set(String(R.lock)); const sec = R.seconds ?? ctx.time - this.rent.t; t.rent.set(`${mmss(sec)}   ${kr(R.cost ?? 10 + sec / 60 * 2.9)}`); }
      f.dam.set(v.health < 70 && v.spec.kind !== 'escooter'); if (v.health < 70) t.dam.set(`${Math.max(0, Math.round(v.health))} %`);
    } this.lastV = v;
    const it = s.mode === 'playing' ? p.interaction : null; f.prompt.set(!!it); if (it) { t.key.set(it.key ?? 'E'); t.prompt.set(it.label); }
    if (this.hurtT > 0) { this.hurtT -= real; f.dmg.set(this.hurtT > 0); }
    // slow part: names a few times per second
    if ((this.slow -= real) < 0) {
      this.slow = .4; const x = p.pos.x, z = p.pos.z, water = ctx.world.isWater(x, z) && ctx.world.groundAt(x, z, p.pos.y + 1).water, d = districtAt(x, z, water) || 'Bergen', st = water ? '' : streetAt(ctx, x, z) || this.street; if (d !== this.place) { this.place = d; this.placeT = 6; } if (st !== this.street) { this.street = st; this.placeT = Math.max(this.placeT, 3.500); }
      t.dist.set(this.place); t.street.set(this.street || this.place); const g = this.gps.target; f.gps.set(!!g); if (g) t.gps.set(dist(this.gps.left));
    }
    if (this.placeT > 0) this.placeT -= real; f.loc.set(this.placeT > 0 || !!this.gps.target);
  }
}
