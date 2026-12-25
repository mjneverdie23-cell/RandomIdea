import type { Ctx, Weather } from '../core/types.ts';
import { addMoney, setState } from '../core/state.ts';
import { button, clock, dist, h, icon, kr, mmss, Txt } from './dom.ts';
import { LOCKS, rental } from './hud.ts';
import { tr } from './i18n.ts';
import { STATIONS, type Radio } from './audio/radio.ts';
import { temperature, weatherIcon } from './hud.ts';
import { LANDMARKS, districtAt, streetAt } from './places.ts';
import { Taxi } from './taxi.ts';
import type { Gps } from './gps.ts';

type App = 'home' | 'scooter' | 'taxi' | 'weather' | 'music' | 'photos' | 'contacts' | 'messages';
export interface PhoneActions { close(): void; map(): void; camera(): void }
interface Msg { who: string; text: string; at: number; read: boolean }
const APPS: [App | 'map' | 'camera', string, string, string][] = [['map', 'Map', 'map', '#4f8f66'], ['scooter', 'Scooters', 'scooter', '#18a58a'], ['taxi', 'Taxi', 'taxi', '#d99426'], ['weather', 'Rain', 'rain', '#3d7f94'], ['music', 'Music', 'note', '#a63d2a'], ['camera', 'Camera', 'camera', '#55656b'], ['photos', 'Photos', 'eye', '#7a5a86'], ['contacts', 'Contacts', 'call', '#5d8f3a'], ['messages', 'Messages', 'chat', '#3a6ea5']];
const MUM = ['Are you wearing wool? Not cotton. Wool.', 'I saw on the news it is raining in Bergen. Are you all right?', 'Your cousin has bought a cabin. I am just mentioning it.', 'Did you eat? A sausage is not dinner. Well. It is a small dinner.', 'I am not worried. I am only calling for the fourth time today.'];
const RAINY: Weather[] = ['rain', 'rain', 'overcast', 'rain', 'cloudy', 'storm', 'rain', 'fog', 'rain', 'cloudy', 'rain', 'clear'];

export class Phone {
  root: HTMLElement; private view: HTMLElement; private head: HTMLElement; private time: Txt; private badge: HTMLElement; private app: App = 'home'; private ctx: Ctx; private act: PhoneActions; private radio: Radio; private taxi: Taxi; private gps: Gps; msgs: Msg[] = []; photos: string[]; private t = 0; private live: (() => void) | null = null; open = false; private wall: HTMLElement;
  constructor(ui: HTMLElement, ctx: Ctx, radio: Radio, taxi: Taxi, gps: Gps, photos: string[], act: PhoneActions) {
    this.ctx = ctx; this.radio = radio; this.taxi = taxi; this.gps = gps; this.photos = photos; this.act = act; const r = this.root = h('div', 'phone', ui), s = h('div', 'pscreen', r); this.wall = s; const st = h('div', 'pstat', s); this.time = new Txt(h('b', '', st)); this.badge = h('span', '', st, ''); icon('battery', st); this.head = h('div', 'phead', s); this.view = h('div', 'pview', s); const nav = h('div', 'pnav', s); button('Back', nav, () => this.back(), 'pn', 'back'); button('Home', nav, () => this.go('home'), 'pn', 'home'); button('Put away', nav, () => act.close(), 'pn', 'close');
    ctx.bus.on('scooter:return', e => this.message('Sparkeriet', `Receipt: ${kr(e.cost)} for ${Math.max(1, Math.round(e.seconds / 60))} min on a scooter.`, true)); ctx.bus.on('player:respawn', () => { if (ctx.state.stats.deaths) this.message('Haukeland', 'Thank you for visiting. Please rate your ambulance.'); });
    ctx.bus.on('weather', e => { if (e.weather === 'clear') this.message('Mamma', 'The sun is out! Go outside! Hurry!'); else if (e.weather === 'storm') this.message('Weather warning', 'Yellow warning for wind. Hold on to your hat, your bin and your trampoline.'); });
  }
  message(who: string, text: string, quiet = false) { this.msgs.unshift({ who, text, at: this.ctx.state.hour, read: false }); this.msgs.length = Math.min(this.msgs.length, 30); if (!quiet && (this.ctx.state.mode === 'playing' || this.open)) { this.ctx.audio.play('message', { vol: .5 }); if (!this.open) this.ctx.ui.toast(`${tr(who)}: ${tr(text)}`, 5200); else if (this.app === 'messages') this.go('messages'); } }
  set(on: boolean) { this.open = on; this.root.classList.toggle('on', on); if (on) { this.ctx.audio.play('open', { vol: .5 }); this.go(this.app === 'taxi' && this.taxi.busy ? 'taxi' : 'home'); } else if (this.live) this.live = null; }
  back() { if (this.app === 'home') this.act.close(); else this.go('home'); }
  private go(a: App) { this.app = a; this.live = null; this.view.replaceChildren(); this.view.scrollTop = 0; this.head.textContent = a === 'home' ? '' : tr(APPS.find(q => q[0] === a)![1]); this.wall.classList.toggle('home', a === 'home'); ({ home: () => this.home(), scooter: () => this.scooter(), taxi: () => this.taxiApp(), weather: () => this.weather(), music: () => this.music(), photos: () => this.photosApp(), contacts: () => this.contacts(), messages: () => this.messages() })[a](); }
  update(real: number) { if (!this.open) return; this.time.set(clock(this.ctx.state.hour)); if ((this.t -= real) < 0) { this.t = .5; this.live?.(); } }
  private item(ic: string, title: string, sub: string, color = ''): HTMLElement { const r = h('div', 'pi', this.view), i = icon(ic, r); if (color) i.style.color = color; const w = h('div', '', r); h('b', '', w, title); h('span', '', w, sub); return r; }

  private home() {
    const g = h('div', 'papps', this.view), n = this.msgs.filter(m => !m.read).length; for (const [id, name, ic, col] of APPS) { const b = h('button', 'papp', g); b.type = 'button'; const q = h('span', 'pic', b); q.style.background = col; icon(ic, q); if (id === 'messages' && n) h('i', '', q, String(n)); h('span', '', b, name); b.addEventListener('click', () => { this.ctx.audio.play('click', { vol: .4 }); if (id === 'map') this.act.map(); else if (id === 'camera') this.act.camera(); else this.go(id); }); }
  }
  private scooter() {
    const c = this.ctx, p = c.player, S = c.vehicles.scooters, box = this.view; let sig = '';
    this.live = () => {
      const riding = p.vehicle?.spec.kind === 'escooter' && p.state === 'vehicle', R = rental(c), L = (S?.list ?? []).filter(q => !q.busy).map(q => ({ q, d: Math.hypot(q.x - p.pos.x, q.z - p.pos.z) })).sort((a, b) => a.d - b.d).slice(0, 7), s = riding + '|' + (R.lock ?? 0) + '|' + (riding ? Math.floor((R.seconds ?? 0) / 5) : 0) + L.map(o => o.q.id + ':' + Math.round(o.d / 5)).join(); if (s === sig) return; sig = s; box.replaceChildren();
      if (riding) { const w = h('div', 'pwx', box); icon('scooter', w); const i = h('div', '', w); h('b', '', i, kr(R.cost ?? 10)); h('span', '', i, mmss(R.seconds ?? 0)); if (R.setLock) { const l = h('div', 'plock', box); h('b', '', l, 'Speed lock'); const g = h('div', 'seg', l); for (const k of LOCKS) { const b = button(k ? String(k) : 'Off', g, () => { R.setLock!(k); sig = ''; this.live?.(); }, 'sb' + ((R.lock ?? 0) === k ? ' cur' : '')); b.setAttribute('aria-pressed', String((R.lock ?? 0) === k)); } } h('p', 'ph', box, 'Get off to end the rental.'); button('End ride', box, () => { this.act.close(); p.exit(); }, 'btn main'); return; }
      h('p', 'ph', box, 'kr 10 to unlock, then kr 2,90 per minute. Up to 50 km/h.'); if (!L.length) { h('p', 'pe', box, 'No scooters near you. Try the city centre or a Bybanen stop.'); return; }
      for (const { q, d } of L) { const r = this.item('scooter', `${q.operator} ${Math.round(q.battery)} %`, `${dist(d)}, ${streetAt(c, q.x, q.z) || districtAt(q.x, q.z, false)}`, '#18a58a'); if (d < 9 && !p.vehicle) button('Unlock', r, () => { this.act.close(); S!.rent(q.id); }, 'btn main'); else button('Show way', r, () => { c.ui.setWaypoint({ x: q.x, z: q.z }); this.act.close(); }); }
    }; this.live();
  }
  private taxiApp() {
    const c = this.ctx, p = c.player.pos, box = this.view; if (this.taxi.busy) { h('p', 'ph', box, this.taxi.status); if (!this.taxi.riding) button('Cancel taxi', box, () => { this.taxi.clear(c); this.go('taxi'); }); else button('Skip the ride', box, () => { this.act.close(); this.taxi.skip(c); }, 'btn main'); return; } h('p', 'ph', box, 'Where to?');
    const go = (x: number, z: number, n: string, ic: string) => { const d = Math.hypot(x - p.x, z - p.z); if (d < 120) return; const r = this.item(ic, n, `${dist(d)}, about ${kr(Taxi.price(d * 1.3))}`, '#f0b545'); button('Order', r, () => { const e = this.taxi.order(c, { x, z, name: n }); if (e) { c.audio.play('error'); h('p', 'pe', box, e); box.scrollTop = 1e5; } else { c.audio.play('unlock'); this.go('taxi'); } }, 'btn main'); }; const T = this.gps.target; if (T) go(T.x, T.z, 'Your waypoint', 'pin');
    for (const n of ['Fisketorget', 'Bergen stasjon', 'Gamle Bergen', 'Akvariet, Nordnes', 'Johanneskirken', 'Haukeland sykehus', 'Brann stadion', 'Sandvikskirken']) { const l = LANDMARKS.find(q => q.n === n)!; go(l.x, l.z, n, l.i); }
  }
  private weather() {
    const s = this.ctx.state, box = this.view, now = h('div', 'pwx', box); icon(weatherIcon(s.weather, s.hour), now); const w = h('div', '', now); h('b', '', w, `${temperature(s.weather, s.hour)}°`); h('span', '', w, { clear: 'Clear. Do not trust it.', cloudy: 'Cloudy, some dry spells', overcast: 'Grey, all the way up', rain: 'Rain', storm: 'Rain, sideways', fog: 'Fog. The mountains are still there.', snow: 'Snow. The city stops now.' }[s.weather]);
    const k = Math.floor(s.hour) + Math.floor((s.stats.seconds ?? 0) / 600) * 3; for (let i = 1; i <= 7; i++) { const W = RAINY[(k * 7 + i * 5) % RAINY.length], hr = (Math.floor(s.hour) + i * 2) % 24, mm = W === 'rain' ? 1 + ((k + i * 3) % 6) : W === 'storm' ? 9 + (k + i) % 7 : 0; const r = this.item(weatherIcon(W, hr), clock(hr), mm ? `${mm} mm` : W === 'clear' ? 'Dry, allegedly' : 'Maybe a drizzle', '#5fb6c2'); h('em', '', r, `${temperature(W, hr)}°`); }
    h('p', 'pe', box, `Days of rain in a row: ${61 + Math.floor((s.stats.seconds ?? 0) / Math.max(60, s.dayLength))}`);
  }
  private music() {
    const R = this.radio, box = this.view; let sig = ''; this.live = () => { const s = R.current + R.title; if (s === sig) return; sig = s; box.replaceChildren(); h('p', 'ph', box, R.current >= 0 ? R.title || 'Tuning in' : 'Nothing playing'); STATIONS.forEach((q, i) => { const on = R.current === i, r = this.item('note', `${q.name} ${q.freq}`, q.style, on ? '#f0b545' : ''); button(on ? 'Stop' : 'Play', r, () => { this.ctx.player.vehicle && !R.isPhone && R.current >= 0 ? R.tune(on ? -1 : i) : R.phonePlay(on ? -1 : i); this.live?.(); }, on ? 'btn' : 'btn main', on ? 'stop' : 'play'); }); }; this.live();
  }
  private photosApp() { const box = this.view; if (!this.photos.length) { h('p', 'pe', box, 'No photos yet. Open Camera and take one.'); return; } const g = h('div', 'pgal', box); for (const s of this.photos) { const i = h('img', '', g); i.src = s; i.alt = tr('Photo of Bergen'); i.addEventListener('click', () => i.classList.toggle('full')); } }
  private contacts() {
    const c = this.ctx, call = (ic: string, n: string, sub: string, f: () => string | [string, string]) => { const r = this.item(ic, n, sub, '#9cc26e'); button('Call', r, () => { c.audio.play('ring', { vol: .4 }); this.act.close(); setTimeout(() => { const t = f(); const [who, line] = typeof t === 'string' ? [n, t] : t; c.ui.subtitle(line, 5200, who); }, 1500); }, 'btn', 'call'); };
    call('person', 'Mamma', 'Has called four times', () => MUM[(Math.random() * MUM.length) | 0]);
    call('wrench', 'Rust & Regn', `Car to your street, ${kr(900)}`, () => { const p = c.player; if (c.state.money < 900) return 'Come back when you have money. We take cash and dry fish.'; if (p.vehicle) return 'You are sitting in a car. How many do you need?'; const n = c.roads.nearest(p.pos.x, p.pos.z, 80, e => e.cls >= 3 && e.cls <= 8 && !(e.flags & 3)); if (!n || !c.vehicles.specs.has('hatchback')) return 'We cannot find a road where you are.'; const o = n.edge.width / 2 - 1; try { const v = c.vehicles.spawn('hatchback', n.x - n.dirZ * o, n.z + n.dirX * o, Math.atan2(n.dirX, -n.dirZ), { mode: 'parked', owner: 'ui' }); addMoney(c, -900); c.ui.setMarker({ id: 'owncar', x: v.pos.x, z: v.pos.z, icon: 'car', color: '#5fb6c2', world: true }); setTimeout(() => c.ui.removeMarker('owncar'), 60000); return 'It is parked by the road. The key is where the key always is.'; } catch { return 'The van broke down. Try again later.'; } });
    call('shield', 'Advokat Vrang', `Makes a star go away, ${kr(1500)}`, () => { if (!c.state.wanted) return 'You are innocent? How boring. Call me when that changes.'; if (c.state.money < 1500) return 'Justice is free. I am not.'; addMoney(c, -1500); setState(c, { wanted: Math.max(0, c.state.wanted - 1) }); return 'A misunderstanding, officer. My client was only borrowing it.'; });
    call('umbrella', 'Weather line', 'Recorded message', () => 'It is raining. Press one for more rain.');
  }
  private messages() { const box = this.view; if (!this.msgs.length) h('p', 'pe', box, 'No messages. Enjoy the silence.'); for (const m of this.msgs) { m.read = true; const e = h('div', 'pmsg', box); h('b', '', e, m.who); h('small', '', e, clock(m.at)); h('p', '', e, m.text); } }
}
