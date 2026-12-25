/** Title screen, pause menu and their pages. */
import type { Ctx, Quality, Settings, Weather } from '../core/types.ts';
import { PRESETS } from '../core/state.ts';
import { fetchAsset } from '../core/assets.ts';
import { attr, button, clock, dist, h, icon, kr, retranslate, store } from './dom.ts';
import { SLOTS, latest, readSave } from './save.ts';
import { getLang, setLang, tr, type Lang } from './i18n.ts';

const CREDITS = import.meta.glob('/docs/credits/*.md', { query: '?raw', eager: true, import: 'default' }) as Record<string, string>;
export interface MenuActions { resume(): void; newGame(): void; load(slot: string): void; save(slot: string): boolean; map(): void; phone(): void; photo(): void; quit(): void; click(): void }
type Page = 'friends' | 'home' | 'saves' | 'settings' | 'controls' | 'credits' | 'new';
const HOUSES: [label: string, wall: string, trim: string, height: number, roof: number][] = [['Continue', '#d9962f', '#f4e8cf', 100, 30], ['New game', '#a63d2a', '#f1dfc8', 92, 34], ['Play together', '#e9e4d6', '#5a4632', 104, 27], ['Load', '#b9553a', '#f3e2cf', 88, 30], ['Settings', '#c06a2b', '#f3e6cc', 95, 32], ['Controls', '#8c2f24', '#eeddc6', 101, 29], ['Credits', '#dfa94a', '#f7ecd6', 90, 34]];

/** One gabled timber house as SVG: vertical boards, white-framed windows that light up on hover. */
function house(wall: string, trim: string, top: number, roof: number, i: number): string {
  const W = 100, H = 150, y0 = H - top - roof * .55, eave = y0 + roof; let s = `<path d="M50 ${y0}L${W - 1} ${eave}V${H}H1V${eave}Z" fill="${wall}"/>`;
  for (let x = 6; x < W; x += 6) { const y = eave - (1 - Math.abs(x - 50) / 50) * roof; s += `<path d="M${x} ${y.toFixed(1)}V${H}" stroke="#0c171c" stroke-opacity=".16" stroke-width="1"/>`; }
  s += `<path d="M50 ${y0 - 1}L${W} ${eave}M50 ${y0 - 1}L0 ${eave}" stroke="${trim}" stroke-width="4" fill="none"/>`;
  const win = (x: number, y: number, w: number, hh: number) => `<g><rect class="gl" x="${x}" y="${y}" width="${w}" height="${hh}" style="transition-delay:${((x * 7 + y * 3 + i * 5) % 9) * 22}ms"/><path d="M${x} ${y}h${w}v${hh}h${-w}zM${x + w / 2} ${y}v${hh}M${x} ${y + hh / 2}h${w}" fill="none" stroke="${trim}" stroke-width="1.8"/></g>`;
  s += win(44, y0 + roof * .5, 12, 13); for (const x of [14, 44, 74]) s += win(x, eave + 38, 12, 17); for (const x of [14, 74]) s += win(x, eave + 68, 12, 17); s += `<path d="M42 ${H}V${eave + 66}h16V${H}" fill="${trim}"/><path d="M45 ${H}V${eave + 69}h10V${H}" fill="#22343b"/>`; return `<svg viewBox="0 0 100 150" preserveAspectRatio="xMidYMax meet" aria-hidden="true">${s}</svg>`;
}
export class Menus {
  title: HTMLElement; sheet: HTMLElement; private nav: HTMLElement; private body: HTMLElement; private ctx: Ctx; private act: MenuActions; private from: 'title' | 'pause' = 'title'; private attribution: string[] = []; private cont: HTMLButtonElement; page: Page = 'home';
  constructor(ui: HTMLElement, ctx: Ctx, act: MenuActions) {
    this.ctx = ctx; this.act = act; const t = this.title = h('div', 'title screen', ui); const w = h('div', 'word', t); h('h1', '', w, 'Bergen'); h('p', '', w, 'An open world between seven mountains. Bring a jacket.');
    const row = h('div', 'houses', t), run = [() => { const l = latest(); l ? act.load(l.slot) : act.newGame(); }, () => latest() ? this.show('new', 'title') : act.newGame(), () => this.show('friends', 'title'), () => this.show('saves', 'title'), () => this.show('settings', 'title'), () => this.show('controls', 'title'), () => this.show('credits', 'title')]; this.cont = null!;
    HOUSES.forEach(([label, wall, trim, top, roof], i) => { const b = h('button', 'house', row); b.type = 'button'; b.innerHTML = house(wall, trim, top, roof, i); const s = h('span', '', b, label); s.style.bottom = `${(top - roof * .45 - 27) / 1.5}%`; if (i === 2) s.classList.add('dark'); b.addEventListener('click', () => { act.click(); run[i](); }); if (!i) this.cont = b; });
    h('div', 'quay', t); h('p', 'fine', t, 'Map © OpenStreetMap contributors, © Kartverket. Fictional companies and characters.');
    const s = this.sheet = h('div', 'sheet screen', ui); this.nav = h('nav', 'nav', s); this.body = h('div', 'body', s);
    void fetchAsset('data/meta.json').then(b => { this.attribution = JSON.parse(new TextDecoder().decode(b)).attribution ?? []; }).catch(() => {});
  }
  openTitle() { const l = latest(); this.cont.style.display = l ? '' : 'none'; this.cont.title = l ? `${l.s!.place}, ${kr(l.s!.money)}` : ''; this.title.classList.add('on'); this.close(); }
  closeTitle() { this.title.classList.remove('on'); }
  close() { this.sheet.classList.remove('on'); }
  get open() { return this.sheet.classList.contains('on'); }
  /** Back out one level. Returns false when there is nothing left to close. */
  back(): boolean { if (!this.open) return false; if (this.from === 'title') this.close(); else if (this.page !== 'home') this.show('home', 'pause'); else return false; return true; }
  show(page: Page, from: 'title' | 'pause') {
    this.page = page; this.from = from; this.sheet.classList.add('on'); this.sheet.classList.toggle('deep', page !== 'home'); const n = this.nav, a = this.act; n.replaceChildren(); this.body.replaceChildren(); this.body.scrollTop = 0; const go = (p: Page) => () => { a.click(); this.show(p, from); }, it = (l: string, run: () => void, p?: Page) => button(l, n, () => { a.click(); run(); }, 'ni' + (p === page ? ' cur' : ''));
    if (from === 'pause') { h('h2', '', n, 'Paused'); it('Resume', a.resume); it('Map', a.map); it('Photo mode', a.photo); it('Play together', go('friends'), 'friends'); it('Save', go('saves'), 'saves'); it('Settings', go('settings'), 'settings'); it('Controls', go('controls'), 'controls'); it('Credits', go('credits'), 'credits'); it('Quit to title', a.quit); }
    else { h('h2', '', n, 'Bergen'); it('Back', () => this.close()); it('Play together', go('friends'), 'friends'); it('Load', go('saves'), 'saves'); it('Settings', go('settings'), 'settings'); it('Controls', go('controls'), 'controls'); it('Credits', go('credits'), 'credits'); }
    const names: Record<Page, string> = { home: 'Your day so far', friends: 'Play together', saves: from === 'pause' ? 'Save and load' : 'Load a game', settings: 'Settings', controls: 'Controls', credits: 'Credits', new: 'New game' }, hd = h('header', '', this.body); button('Back', hd, () => { a.click(); if (!this.back()) a.resume(); }, 'btn bk', 'back'); h('h2', '', hd, names[page]);
    ({ home: () => this.home(), friends: () => this.ctx.net?.page(this.body), saves: () => this.saves(), settings: () => this.settings(), controls: () => this.controls(), credits: () => this.credits(), new: () => this.fresh() })[page]();
  }
  private fresh() { const b = this.body; h('p', 'lead', b, 'Start a new day at Torgallmenningen? Your saved slots stay. The autosave is replaced the next time the game saves.'); const r = h('div', 'cb', b); button('Start new game', r, () => { this.act.click(); this.act.newGame(); }, 'btn main'); button('Cancel', r, () => { this.act.click(); this.close(); }); }
  private home() {
    const s = this.ctx.state, S = s.stats, d = h('dl', 'facts', this.body), f = (k: string, v: string) => { h('dt', '', d, k); h('dd', '', d, v); }, t = S.seconds ?? 0; f('Time', clock(s.hour)); f('Money', kr(s.money)); f('Played', `${t / 3600 | 0} h ${(t / 60 | 0) % 60} min`); f('Walked', dist(S.walked ?? 0)); f('Driven', dist(S.driven ?? 0)); f('At sea', dist(S.sailed ?? 0)); f('Scooter rides', String(S.scooters ?? 0)); f('Stops visited', `${Object.keys(s.flags).filter(k => k.startsWith('stop:')).length} of ${this.ctx.traffic.stops.length}`); f('Minutes of rain', String(Math.round((S.rain ?? 0) / 60))); f('Woke up in hospital', String(S.deaths ?? 0));
    if (!store.ok) h('p', 'note', this.body, 'This page cannot store data, so saves only last until you close it.');
  }
  private saves() {
    const L = h('div', 'slots', this.body), a = this.act; for (const slot of SLOTS) {
      const s = readSave(slot), r = h('div', 'slot', L), i = h('div', '', r); h('b', '', i, slot === 'auto' ? 'Autosave' : `Slot ${slot}`); h('span', '', i, s ? `${s.place}, ${clock(s.hour)}, ${kr(s.money)}. Saved ${new Date(s.t).toLocaleString(getLang() === 'no' ? 'nb-NO' : 'en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}` : 'Empty');
      const c = h('div', 'cb', r); if (this.from === 'pause' && slot !== 'auto') button(s ? 'Overwrite' : 'Save here', c, () => { a.click(); a.save(slot); this.show('saves', this.from); }, 'btn'); if (s) button('Load', c, () => { a.click(); a.load(slot); }, 'btn main');
    }
    if (!store.ok) h('p', 'note', this.body, 'This page cannot store data, so saves only last until you close it.');
  }
  private settings() {
    const S = this.ctx.settings, b = this.body, ctx = this.ctx, put = () => { store.set('settings', JSON.stringify(S)); ctx.bus.emit('settings', S); }, sec = (t: string) => { h('h3', '', b, t); return h('div', 'opts', b); };
    const row = (p: HTMLElement, l: string, help?: string) => { const r = h('label', 'opt', p), t = h('span', 'ol', r, l); if (help) h('small', '', t, help); return r; };
    const slide = (p: HTMLElement, l: string, min: number, max: number, step: number, k: keyof Settings, fmt: (v: number) => string, help?: string) => { const r = row(p, l, help), i = h('input', '', r), o = h('output', '', r, fmt(S[k] as number)); i.type = 'range'; i.min = String(min); i.max = String(max); i.step = String(step); i.value = String(S[k]); i.style.setProperty('--p', String((+i.value - min) / (max - min))); i.addEventListener('input', () => { (S as any)[k] = +i.value; i.style.setProperty('--p', String((+i.value - min) / (max - min))); o.textContent = fmt(+i.value); put(); }); };
    const sw = (p: HTMLElement, l: string, k: keyof Settings, help?: string) => { const r = row(p, l, help), i = h('input', 'sw', r); i.type = 'checkbox'; i.checked = !!S[k]; i.addEventListener('change', () => { (S as any)[k] = i.checked; put(); }); };
    const lr = row(sec('Language'), 'Language'), ls = h('div', 'seg', lr); for (const [k, n] of [['en', 'English'], ['no', 'Norsk']] as [Lang, string][]) { const x = button(n, ls, () => { this.act.click(); setLang(k); store.set('lang', k); retranslate(document.getElementById('ui')!); this.show('settings', this.from); }, 'sb' + (getLang() === k ? ' cur' : '')); x.setAttribute('aria-pressed', String(getLang() === k)); }
    const g = sec('Picture'), q = row(g, 'Quality', 'Textures and detail change fully after a reload.'), se = h('div', 'seg', q); for (const k of ['low', 'medium', 'high', 'ultra'] as Quality[]) { const x = button(k[0].toUpperCase() + k.slice(1), se, () => { this.act.click(); Object.assign(S, PRESETS[k], { quality: k }); store.set('quality', k); put(); this.show('settings', this.from); }, 'sb' + (S.quality === k ? ' cur' : '')); x.setAttribute('aria-pressed', String(S.quality === k)); }
    if (this.ctx.params.get('q') !== S.quality && S.quality !== started) { const r = h('div', 'opt', g); h('span', 'ol', r, 'The new quality needs a reload.'); button('Reload now', r, () => { try { location.reload(); } catch { /* sandboxed */ } }, 'btn main'); }
    slide(g, 'View distance', 500, 6000, 100, 'drawDistance', v => dist(v)); slide(g, 'Traffic and people', 0, 2, .1, 'density', v => `${Math.round(v * 100)} %`); slide(g, 'Sharpness', .5, 2, .05, 'pixelRatio', v => `${Math.round(v * 100)} %`, 'Lower it first if the game is slow.'); slide(g, 'Field of view', 45, 95, 1, 'fov', v => `${v}°`); sw(g, 'Shadows', 'shadows'); sw(g, 'Light effects', 'postfx');
    const a = sec('Sound'); slide(a, 'Sound effects', 0, 1, .05, 'sfx', v => `${Math.round(v * 100)} %`); slide(a, 'Music and radio', 0, 1, .05, 'music', v => `${Math.round(v * 100)} %`); const c = sec('Controls'); slide(c, 'Look sensitivity', .2, 3, .05, 'mouseSens', v => `${v.toFixed(2)}×`); sw(c, 'Invert up and down', 'invertY'); sw(c, 'Touch controls', 'touch');
    if ((globalThis as any).__PACKED) return;      // the hosted build may not contact Google
    const G = sec('Google 3D view (optional)'), k = row(G, 'Your key', 'Paste your own Google Maps Platform key with the Map Tiles API enabled. The key stays in this browser. Google may refuse accounts billed in Norway or the EEA.'), inp = h('input', 'txt', k); inp.type = 'password'; inp.autocomplete = 'off'; inp.spellcheck = false; let has = false; try { has = !!localStorage.getItem('bergen.googleKey'); } catch { /* sandboxed */ } attr(inp, 'placeholder', has ? 'A key is saved. Leave empty to remove it.' : 'Google Maps Platform key');
    const ar = h('div', 'opt', G); h('span', 'ol', ar, 'The page reloads to apply it.'); button('Apply', ar, () => { try { const v = inp.value.trim(); if (v) localStorage.setItem('bergen.googleKey', v); else localStorage.removeItem('bergen.googleKey'); location.reload(); } catch { const n = h('p', 'note', G, 'This page cannot store the key here.'); setTimeout(() => n.remove(), 5000); } }, 'btn');
  }
  private controls() {
    const G: [string, [string, string][]][] = [['On foot', [['W A S D', 'Walk'], ['Mouse', 'Look'], ['Shift', 'Run'], ['Space', 'Jump, climb'], ['Right button', 'Aim'], ['Left button', 'Hit or shoot'], ['E', 'Use, rent, board'], ['F', 'Enter a vehicle']]], ['Driving', [['W S', 'Gas, brake and reverse'], ['A D', 'Steer'], ['Space', 'Handbrake'], ['H', 'Horn'], ['L', 'Lights'], ['R', 'Next radio station'], ['T', 'Speed lock on a scooter'], ['C', 'Look back'], ['F', 'Get out']]], ['Anywhere', [['M', 'Map'], ['P or ↑', 'Phone'], ['V', 'Camera'], ['Esc', 'Pause']]], ['Gamepad', [['Left stick', 'Walk, steer'], ['Right stick', 'Look'], ['RT LT', 'Gas, brake'], ['A', 'Jump'], ['B', 'Use'], ['Y', 'Enter or leave vehicle'], ['RB', 'Handbrake'], ['View, Menu', 'Map, pause'], ['D-pad up', 'Phone']]]];
    const w = h('div', 'keys', this.body); for (const [t, L] of G) { const s = h('section', '', w); h('h3', '', s, t); const d = h('dl', '', s); for (const [k, v] of L) { const dt = h('dt', '', d); h('kbd', '', dt, k); h('dd', '', d, v); } }
  }
  private credits() {
    const w = h('div', 'cred', this.body); h('h3', '', w, 'Map'); for (const a of this.attribution) h('p', '', w, a); const names: Record<string, string> = { ui: 'Interface and sound', env: 'Sky, water and trees', ground: 'Streets', city: 'Houses', vehicles: 'Vehicles', traffic: 'Traffic', people: 'People' };
    for (const [f, md] of Object.entries(CREDITS)) { const n = f.split('/').pop()!.replace('.md', ''); h('h3', '', w, names[n] ?? n); for (const raw of md.split('\n')) { const l = raw.replace(/^\s*[-*]\s*/, '').replace(/[*`]/g, '').replace(/\[([^\]]+)\]\(([^)]+)\)/g, '$1 ($2)').trim(); if (l && !l.startsWith('#') && !/^\|?\s*-{2,}/.test(l)) h('p', '', w, l.replace(/^\||\|$/g, '').replace(/\s*\|\s*/g, ' · ')); } }
    h('h3', '', w, 'Engine'); h('p', '', w, 'three.js, MIT licence, © three.js authors'); h('p', '', w, 'Not affiliated with the City of Bergen or any game studio. Companies, brands and characters are made up.');
  }
}
let started: Quality = 'high';
/** Merge stored settings over the defaults. URL params win, so tests stay reproducible. */
export function loadSettings(ctx: Ctx) {
  started = ctx.settings.quality; if (ctx.params.has('q')) return; const s = store.json<Partial<Settings>>('settings'); if (!s) return; const S = ctx.settings as any; for (const k of Object.keys(S)) if (k !== 'quality' && typeof (s as any)[k] === typeof S[k]) S[k] = (s as any)[k]; ctx.bus.emit('settings', ctx.settings);
}
export const WEATHERS: [Weather, string][] = [['clear', 'Clear'], ['cloudy', 'Cloudy'], ['overcast', 'Overcast'], ['rain', 'Rain'], ['storm', 'Storm'], ['fog', 'Fog'], ['snow', 'Snow']];
void icon; void tr;
