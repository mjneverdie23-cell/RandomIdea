import type { Ctx, ScooterSpot, TransitStop } from '../core/types.ts';
import { fetchAsset } from '../core/assets.ts';
import { attr, button, dist, h, icon, kr } from './dom.ts';
import { drawIcon } from './icons.ts';
import { ICON_OF, STOP_COLOR } from './minimap.ts';
import { DISTRICTS, LANDMARKS, SHOPS, districtAt, streetAt } from './places.ts';
import type { Gps } from './gps.ts';
import type { Markers } from './markers.ts';
import { LEVELS, type MapTiles } from './maptiles.ts';

interface Pin { x: number; z: number; i: string; c: string; n: string; sub: string; g: Group; stop?: TransitStop; min: number; zoom?: boolean }
type Group = 'tram' | 'train' | 'ferry' | 'bus' | 'mountain' | 'scooter' | 'sight' | 'view' | 'shop';
const GROUPS: [Group, string, string, string][] = [['tram', 'Bybanen', 'tram', '#e0694c'], ['train', 'Trains', 'train', '#c9d2d2'], ['ferry', 'Ferries', 'ferry', '#5fb6c2'], ['mountain', 'Mountain lifts', 'funicular', '#f0b545'], ['bus', 'Bus stops', 'bus', '#e98b3a'], ['scooter', 'E-scooters', 'scooter', '#7fe0c8'], ['sight', 'Landmarks', 'museum', '#eef3f1'], ['view', 'Viewpoints', 'eye', '#eef3f1'], ['shop', 'Food and garages', 'food', '#9cc26e']];
const KIND: Record<string, string> = { tram: 'Bybanen light rail', train: 'Train station', bus: 'Bus stop', ferry: 'Ferry quay', funicular: 'Funicular', gondola: 'Cable car' };
export const FARE = 46;
export class BigMap {
  root: HTMLElement; private cv: HTMLCanvasElement; private g: CanvasRenderingContext2D; private x = 0; private z = 0; private mpp = 3; private to = 3; private ax = 0; private ay = 0; private dirty = true; private pins: Pin[] = []; private off = new Set<Group>(['bus']); private card: HTMLElement; private sel: Pin | null = null; private streets: { n: string; x: number; z: number; a: number; len: number; c: number }[] | null = null; private dpr = 1; private W = 1; private H = 1; private open = false; private scoot: ScooterSpot[] = []; private groups: { x: number; z: number; n: number; one: ScooterSpot }[] = [];
  /** Set by the owner: close the map, and travel between stops. */
  onClose = () => {}; onTravel: (s: TransitStop) => void = () => {}; onClick = () => {};
  private ctx: Ctx; private tiles: MapTiles; private gps: Gps; private marks: Markers;
  constructor(ui: HTMLElement, ctx: Ctx, tiles: MapTiles, gps: Gps, marks: Markers) {
    this.ctx = ctx; this.tiles = tiles; this.gps = gps; this.marks = marks; const r = this.root = h('div', 'bigmap screen', ui); this.cv = h('canvas', '', r); this.g = this.cv.getContext('2d')!;
    const leg = h('div', 'legend', r); const head = h('button', 'lh', leg); head.type = 'button'; icon('map', head); h('span', '', head, 'Show on map'); head.addEventListener('click', () => leg.classList.toggle('shut')); if (innerWidth < 760 || innerHeight < 520) leg.classList.add('shut'); const lb = h('div', 'lb', leg);
    for (const [k, n, i, c] of GROUPS) { const l = h('label', 'chk', lb), b = h('input', '', l); b.type = 'checkbox'; b.checked = !this.off.has(k); const ic = icon(i, l); ic.style.color = c; h('span', '', l, n); b.addEventListener('change', () => { b.checked ? this.off.delete(k) : this.off.add(k); this.dirty = true; }); }
    const zo = h('div', 'zoom', r); button('+', zo, () => this.zoomBy(.6)); button('−', zo, () => this.zoomBy(1 / .6)); const me = button('', zo, () => { this.x = ctx.player.pos.x; this.z = ctx.player.pos.z; this.dirty = true; }, 'btn', 'up'); attr(me, 'aria-label', 'Centre on me'); button('Close', r, () => this.onClose(), 'btn mapclose', 'close');
    this.card = h('div', 'card', r); const at = h('div', 'attr', r, 'Map data © OpenStreetMap contributors · Elevation © Kartverket · Tree heights Meta and WRI');
    void fetchAsset('data/meta.json').then(b => { const a = JSON.parse(new TextDecoder().decode(b)).attribution; if (Array.isArray(a)) at.textContent = a.map(String).join(' · '); }).catch(() => {});
    this.input();
  }
  private zoomBy(f: number, sx = this.W / 2, sy = this.H / 2) { this.to = Math.max(.35, Math.min(8192 / Math.min(this.W, this.H), this.to * f)); this.ax = sx; this.ay = sy; this.dirty = true; }
  private input() {
    const c = this.cv, pts = new Map<number, { x: number; y: number }>(); let moved = 0, d0 = 0;
    c.addEventListener('pointerdown', e => { c.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pts.size === 1) moved = 0; d0 = 0; });
    c.addEventListener('pointermove', e => {
      const p = pts.get(e.pointerId); if (!p) { this.hover(e.clientX, e.clientY); return; } const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy); const k = 1 / pts.size; this.x -= dx * this.mpp * k; this.z -= dy * this.mpp * k; this.dirty = true;
      if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a.x - b.x, a.y - b.y); if (d0) { this.zoomBy(d0 / d, (a.x + b.x) / 2, (a.y + b.y) / 2); } d0 = d; }
    });
    const up = (e: PointerEvent) => { if (!pts.delete(e.pointerId)) return; d0 = 0; if (e.type === 'pointerup' && moved < 8 && !pts.size) this.click(e.clientX, e.clientY, e.button); if (pts.size) moved = 99; }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    c.addEventListener('wheel', e => { e.preventDefault(); this.zoomBy(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .006), e.clientX, e.clientY); }, { passive: false }); c.addEventListener('contextmenu', e => e.preventDefault());
  }
  private hit(sx: number, sy: number): Pin | null {
    let b: Pin | null = null, bd = 17; for (const q of this.groups) { const d = Math.hypot((q.x - this.x) / this.mpp + this.W / 2 - sx, (q.z - this.z) / this.mpp + this.H / 2 - sy); if (d < bd) { bd = d; b = { x: q.x, z: q.z, i: 'scooter', c: '#7fe0c8', n: q.n > 1 ? `${q.n} e-scooters` : `${q.one.operator} e-scooter`, sub: q.n > 1 ? 'For rent' : `Battery ${Math.round(q.one.battery)} %`, g: 'scooter', min: 99, zoom: q.n > 1 }; } }
    for (const p of this.pins) { if (this.off.has(p.g) || this.mpp > p.min) continue; const d = Math.hypot((p.x - this.x) / this.mpp + this.W / 2 - sx, (p.z - this.z) / this.mpp + this.H / 2 - sy); if (d < bd) { bd = d; b = p; } } return b; }
  private hover(sx: number, sy: number) { this.cv.style.cursor = this.hit(sx, sy) ? 'pointer' : 'crosshair'; }
  private click(sx: number, sy: number, btn: number) {
    this.onClick(); if (btn === 2) { this.ctx.ui.setWaypoint(null); this.show(null); return; } const p = this.hit(sx, sy); if (p) { if (p.zoom && this.mpp > .5) this.zoomBy(.45, sx, sy); this.show(p); return; }
    const x = this.x + (sx - this.W / 2) * this.mpp, z = this.z + (sy - this.H / 2) * this.mpp, T = this.gps.target; if (T && Math.hypot(T.x - x, T.z - z) < 16 * this.mpp) { this.ctx.ui.setWaypoint(null); this.show(null); return; }
    if (Math.abs(x) > 4090 || Math.abs(z) > 4090) return; this.way(x, z); const w = this.ctx.world.isWater(x, z); this.show({ x, z, i: 'pin', c: '#ffd166', n: (!w && streetAt(this.ctx, x, z)) || districtAt(x, z, w) || 'Bergen', sub: 'Waypoint', g: 'sight', min: 99 });
  }
  private way(x: number, z: number) { this.ctx.ui.setWaypoint({ x, z }); this.gps.update(5, this.ctx); this.dirty = true; }
  private show(p: Pin | null) {
    this.sel = p; const c = this.card; c.replaceChildren(); c.classList.toggle('on', !!p); this.dirty = true; if (!p) return; const x = this.ctx, d = Math.hypot(p.x - x.player.pos.x, p.z - x.player.pos.z), t = h('div', 'ct', c); const ic = icon(p.i, t); ic.style.color = p.c; const w = h('div', '', t); h('b', '', w, p.n); h('span', '', w, `${p.sub} · ${dist(d)}`); const row = h('div', 'cb', c), T = this.gps.target, set = !!T && Math.hypot(T.x - p.x, T.z - p.z) < 2;
    button(set ? 'Remove waypoint' : 'Set waypoint', row, () => { if (set) { x.ui.setWaypoint(null); this.show(null); } else { this.way(p.x, p.z); this.show(p); } }, 'btn', 'pin');
    if (p.stop) { const seen = !!x.state.flags['stop:' + p.stop.id], here = this.at(), why = !seen ? 'Visit this stop once to unlock travel' : x.state.wanted ? 'No travel while the police want you' : !here ? 'Go to any stop you know to travel' : here.id === p.stop.id ? 'You are here' : ''; if (why) h('span', 'why', row, why); else button(`Travel here, ${kr(FARE)}`, row, () => this.onTravel(p.stop!), 'btn main', 'play'); }
  }
  /** The visited stop the player is standing at. */
  at(): TransitStop | null { const p = this.ctx.player; if (p.vehicle) return null; for (const s of this.ctx.traffic.stops) if (Math.hypot(s.x - p.pos.x, s.z - p.pos.z) < 45) return s; return null; }
  private collect() {
    const c = this.ctx, P: Pin[] = this.pins = []; const near = (x: number, z: number) => P.some(p => p.g === 'view' && Math.hypot(p.x - x, p.z - z) < 60);
    for (const p of c.world.props) if (p.k === 'viewpoint' && !near(p.x, p.z)) P.push({ x: p.x, z: p.z, i: 'eye', c: '#eef3f1', n: p.n && p.n !== 'benk' && p.n !== 'Viewpoint' ? p.n : `${districtAt(p.x, p.z, false)} viewpoint`, sub: `Viewpoint, ${Math.round(p.y)} m above the sea`, g: 'view', min: 4.500 });
    this.scoot = [...(c.vehicles.scooters?.list ?? [])].filter(q => !q.busy);
    for (const l of LANDMARKS) P.push({ ...l, c: '#eef3f1', sub: l.i === 'mountain' ? 'Mountain' : 'Landmark', g: 'sight', min: 9 }); for (const s of SHOPS) P.push({ x: s.x, z: s.z, i: ICON_OF(s.kind), c: '#9cc26e', n: s.n, sub: s.kind === 'food' ? `Food, ${kr(s.price)}` : `Garage, repairs ${kr(s.price)}`, g: 'shop', min: 6 });
    for (const s of c.traffic.stops) P.push({ x: s.x, z: s.z, i: s.kind, c: STOP_COLOR[s.kind], n: s.name, sub: KIND[s.kind], g: s.kind === 'funicular' || s.kind === 'gondola' ? 'mountain' : s.kind as Group, stop: s, min: s.kind === 'bus' ? 2.500 : 14 });
  }
  private names() {
    const by = new Map<string, { n: string; x: number; z: number; a: number; len: number; c: number }[]>();
    for (const e of this.ctx.roads.edges) { if (!e.name || e.cls > 9 || e.len < 30) continue; const m = e.len / 2, p = this.ctx.roads.at(e, m), q = this.ctx.roads.at(e, Math.max(0, m - 12)), r = this.ctx.roads.at(e, Math.min(e.len, m + 12)); let a = Math.atan2(r.z - q.z, r.x - q.x); if (a > Math.PI / 2) a -= Math.PI; if (a < -Math.PI / 2) a += Math.PI; let L = by.get(e.name); if (!L) by.set(e.name, L = []); L.push({ n: e.name, x: p.x, z: p.z, a, len: e.len, c: e.cls }); }
    const out = []; for (const L of by.values()) { L.sort((a, b) => b.len - a.len); const k: typeof L = []; for (const s of L) if (k.length < 8 && k.every(t => Math.hypot(t.x - s.x, t.z - s.z) > 260)) k.push(s); out.push(...k); } return out.sort((a, b) => a.c - b.c || b.len - a.len);
  }
  show2(on: boolean) { this.open = on; this.root.classList.toggle('on', on); if (on) { this.x = this.ctx.player.pos.x; this.z = this.ctx.player.pos.z; this.collect(); this.streets ??= this.names(); this.show(null); this.resize(); this.mpp = this.to = Math.min(3.2, Math.max(1.2, 1500 / Math.min(this.W, this.H))); this.dirty = true; } }
  resize() { this.W = innerWidth; this.H = innerHeight; this.dpr = Math.min(2, devicePixelRatio || 1); this.cv.width = this.W * this.dpr; this.cv.height = this.H * this.dpr; this.dirty = true; }
  update(dt: number) {
    if (!this.open) return; const k = this.ctx.input.keys, pan = 700 * this.mpp * dt; if (k.has('KeyA') || k.has('ArrowLeft')) this.pan(-pan, 0); if (k.has('KeyD') || k.has('ArrowRight')) this.pan(pan, 0); if (k.has('KeyW') || k.has('ArrowUp')) this.pan(0, -pan); if (k.has('KeyS') || k.has('ArrowDown')) this.pan(0, pan); if (k.has('Equal')) this.zoomBy(1 - 1.5 * dt); if (k.has('Minus')) this.zoomBy(1 + 1.5 * dt);
    if (Math.abs(this.to / this.mpp - 1) > .002) { const m = this.mpp * Math.pow(this.to / this.mpp, Math.min(1, dt * 14)); this.x += (this.ax - this.W / 2) * (this.mpp - m); this.z += (this.ay - this.H / 2) * (this.mpp - m); this.mpp = m; this.dirty = true; }
    if (this.tiles.busy) this.dirty = true; if (!this.dirty) return; this.dirty = false; this.x = Math.max(-4096, Math.min(4096, this.x)); this.z = Math.max(-4096, Math.min(4096, this.z)); this.draw();
  }
  private pan(x: number, z: number) { this.x += x; this.z += z; this.dirty = true; }
  private draw() {
    const g = this.g, D = this.dpr, { W, H, mpp: m } = this, X = (x: number) => (x - this.x) / m + W / 2, Z = (z: number) => (z - this.z) / m + H / 2, c = this.ctx; g.setTransform(D, 0, 0, D, 0, 0); g.fillStyle = '#0a1c27'; g.fillRect(0, 0, W, H); g.save(); g.translate(W / 2, H / 2); this.tiles.draw(g, this.x, this.z, m, Math.hypot(W, H) / 2); g.restore(); g.lineJoin = g.lineCap = 'round';
    for (const l of c.traffic.lines) { const gr: Group = l.kind === 'funicular' || l.kind === 'gondola' ? 'mountain' : l.kind as Group; if (this.off.has(gr) || l.pts.length < 2) continue; g.beginPath(); l.pts.forEach(([x, z], i) => i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z))); if (l.kind === 'ferry') g.setLineDash([2, 7]); g.strokeStyle = 'rgba(12,23,28,.6)'; g.lineWidth = 5.5; if (l.kind !== 'ferry') g.stroke(); g.strokeStyle = l.kind === 'bus' ? STOP_COLOR.bus : l.kind === 'tram' || l.kind === 'ferry' ? STOP_COLOR[l.kind] : l.color || STOP_COLOR[l.kind]; g.lineWidth = 3; g.stroke(); g.setLineDash([]); }
    this.groups = []; if (!this.off.has('scooter') && m < 7) {      // scooters: one dot per screen cell, single icons when close
      const cell = m < .7 ? 0 : 60, G = new Map<string, { x: number; z: number; n: number; one: ScooterSpot }>(); for (const q of this.scoot) { const sx = X(q.x), sy = Z(q.z); if (sx < -20 || sx > W + 20 || sy < -20 || sy > H + 20) continue; if (!cell) { this.groups.push({ x: q.x, z: q.z, n: 1, one: q }); continue; } const k = `${Math.floor(q.x / m / cell)},${Math.floor(q.z / m / cell)}`, a = G.get(k); if (a) { a.x += q.x; a.z += q.z; a.n++; } else G.set(k, { x: q.x, z: q.z, n: 1, one: q }); } for (const a of G.values()) { a.x /= a.n; a.z /= a.n; this.groups.push(a); }
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 11px Archivo, system-ui'; for (const q of this.groups) { const sx = X(q.x), sy = Z(q.z), r = q.n > 1 ? 7 + Math.min(7, Math.sqrt(q.n) * 1.3) : cell ? 4.500 : 9; g.beginPath(); g.arc(sx, sy, r, 0, 7); g.fillStyle = cell ? '#18a58a' : '#0c171c'; g.fill(); g.lineWidth = 1.5; g.strokeStyle = cell ? '#0c171c' : '#7fe0c8'; g.stroke(); if (!cell) drawIcon(g, 'scooter', sx, sy, 12, '#7fe0c8'); else if (q.n > 1) { g.fillStyle = '#fff'; g.fillText(String(q.n), sx, sy + .5); } }
    }
    // labels, most important first, skipping overlaps
    const boxes: number[][] = [], free = (x: number, y: number, w: number, hh: number) => { const b = [x - w / 2, y - hh / 2, x + w / 2, y + hh / 2]; if (b[2] < 0 || b[0] > W || b[3] < 0 || b[1] > H) return false; for (const q of boxes) if (b[0] < q[2] && b[2] > q[0] && b[1] < q[3] && b[3] > q[1]) return false; boxes.push(b); return true; }; g.textAlign = 'center'; g.textBaseline = 'middle';
    const vis = this.pins.filter(p => !this.off.has(p.g) && (m <= p.min || p === this.sel)), big = m > .9; for (const p of vis) { const sx = X(p.x), sy = Z(p.z); if (sx > -20 && sx < W + 20 && sy > -20 && sy < H + 20) boxes.push([sx - 11, sy - 11, sx + 11, sy + 11]); }
    const text = (t: string, x: number, y: number, col: string) => { g.lineWidth = 3.500; g.strokeStyle = 'rgba(12,23,28,.85)'; g.strokeText(t, x, y); g.fillStyle = col; g.fillText(t, x, y); };
    if (big) { const size = Math.max(12, Math.min(19, 13 + 7 / m)); g.font = `640 ${size}px Archivo, system-ui`; for (const [n, x, z, w = 1] of DISTRICTS) { if (m > 7 && w < 1.3) continue; const water = ['Vågen', 'Byfjorden', 'Puddefjorden', 'Store Lungegårdsvann'].includes(n), t = water ? n : n.toUpperCase(), sx = X(x), sy = Z(z); if (free(sx, sy, g.measureText(t).width + 16, size + 10)) text(t, sx, sy, water ? '#8fc9d3' : '#eef3f1'); } }
    if (m < 3 && this.streets) { const lim = m < .8 ? 9 : m < 1.4 ? 5 : m < 2.2 ? 4 : 2; g.font = `540 ${m < .8 ? 13 : 12}px Archivo, system-ui`; let k = 0; for (const s of this.streets) { if (s.c > lim) break; const sx = X(s.x), sy = Z(s.z); if (sx < -60 || sx > W + 60 || sy < -20 || sy > H + 20 || k > 90) continue; const w = g.measureText(s.n).width; if (w > s.len / m * 2.4) continue; const ca = Math.abs(Math.cos(s.a)), sa = Math.abs(Math.sin(s.a)); if (!free(sx, sy, w * ca + 14 * sa + 8, w * sa + 14 * ca + 4)) continue; k++; g.save(); g.translate(sx, sy); g.rotate(s.a); text(s.n, 0, 0, '#dfe7e4'); g.restore(); } }
    if (this.gps.path(g, c.player.pos.x, c.player.pos.z, X, Z)) { g.strokeStyle = 'rgba(12,23,28,.7)'; g.lineWidth = 7; g.stroke(); g.strokeStyle = '#ffd166'; g.lineWidth = 4; g.stroke(); }
    g.font = '600 12.5px Archivo, system-ui'; for (const p of vis) { const sx = X(p.x), sy = Z(p.z); if (sx < -20 || sx > W + 20 || sy < -20 || sy > H + 20) continue; const known = !p.stop || c.state.flags['stop:' + p.stop.id], on = p === this.sel, r = on ? 15 : m > 8 && !p.stop ? 8 : 11; g.globalAlpha = 1; g.beginPath(); g.arc(sx, sy, r, 0, 7); g.fillStyle = on ? p.c : '#0c171c'; g.fill(); if (p.stop) { g.lineWidth = 1.5; g.strokeStyle = known ? p.c : 'rgba(165,184,189,.4)'; g.stroke(); } drawIcon(g, p.i, sx, sy, r * 1.3, on ? '#0c171c' : p.c); if ((p.g !== 'scooter' && p.g !== 'view' && p.g !== 'bus' && m < 3 || on) && free(sx, sy + r + 9, g.measureText(p.n).width, 13)) text(p.n, sx, sy + r + 9, '#eef3f1'); }
    for (const q of this.marks.all.values()) if (q.icon !== 'none') { const sx = X(q.x), sy = Z(q.z); g.beginPath(); g.arc(sx, sy, 14, 0, 7); g.fillStyle = q.color ?? '#f0b545'; g.fill(); drawIcon(g, q.icon, sx, sy, 17, '#0c171c'); }
    const p = c.player.pos; g.save(); g.translate(X(p.x), Z(p.z)); g.rotate(c.player.vehicle?.heading ?? c.player.heading); g.beginPath(); g.moveTo(0, -13); g.lineTo(9, 10); g.lineTo(0, 5); g.lineTo(-9, 10); g.closePath(); g.lineWidth = 4; g.strokeStyle = '#0c171c'; g.stroke(); g.fillStyle = '#fff'; g.fill(); g.restore();
    // scale bar
    const nice = [50, 100, 200, 500, 1000, 2000].find(v => v / m > 70) ?? 2000, w = nice / m, bx = W - 24 - w, by = H - 30; g.fillStyle = '#eef3f1'; g.fillRect(bx, by, w, 2); g.fillRect(bx, by - 5, 2, 7); g.fillRect(bx + w - 2, by - 5, 2, 7); g.font = '560 12px Archivo, system-ui'; text(dist(nice), bx + w / 2, by - 10, '#eef3f1');
  }
}
void LEVELS;
