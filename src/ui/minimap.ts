import type { Ctx, TransitStop } from '../core/types.ts';
import { drawIcon } from './icons.ts';
import { h } from './dom.ts';
import type { Gps } from './gps.ts';
import type { Markers } from './markers.ts';
import type { MapTiles } from './maptiles.ts';
import { SHOPS } from './places.ts';

export const STOP_COLOR: Record<TransitStop['kind'], string> = { tram: '#e0694c', train: '#c9d2d2', bus: '#e98b3a', ferry: '#5fb6c2', funicular: '#f0b545', gondola: '#f0b545' };
export const ICON_OF = (k: string) => k === 'food' ? 'food' : k === 'garage' ? 'wrench' : k;
export class MiniMap {
  el: HTMLElement; private cv: HTMLCanvasElement; private g: CanvasRenderingContext2D; private px = 0; private zoom = .8; private t = 0; private near: { x: number; z: number; i: string; c: string }[] = []; private nearT = 0; private cops: { x: number; z: number }[] = [];
  private tiles: MapTiles; private gps: Gps; private marks: Markers;
  constructor(parent: HTMLElement, tiles: MapTiles, gps: Gps, marks: Markers) { this.tiles = tiles; this.gps = gps; this.marks = marks; this.el = h('div', 'mini', parent); this.cv = h('canvas', '', this.el); this.g = this.cv.getContext('2d')!; }
  resize() { const r = this.cv.clientWidth * Math.min(2, devicePixelRatio || 1); this.px = Math.max(96, Math.round(r)); if (this.cv.width !== this.px) this.cv.width = this.cv.height = this.px; }
  private scan(ctx: Ctx) {
    const p = ctx.player.pos, R = 420, n = this.near; n.length = 0; for (const s of ctx.traffic.stops) if (Math.abs(s.x - p.x) < R && Math.abs(s.z - p.z) < R) n.push({ x: s.x, z: s.z, i: s.kind, c: STOP_COLOR[s.kind] });
    for (const s of SHOPS) if (Math.abs(s.x - p.x) < R && Math.abs(s.z - p.z) < R) n.push({ x: s.x, z: s.z, i: ICON_OF(s.kind), c: s.kind === 'food' ? '#9cc26e' : '#c9d2d2' });
    if (!ctx.player.vehicle) { let k = 0; for (const q of ctx.vehicles.scooters?.list ?? []) if (!q.busy && Math.abs(q.x - p.x) < 130 && Math.abs(q.z - p.z) < 130 && k++ < 24) n.push({ x: q.x, z: q.z, i: '', c: '#3fd0b0' }); }
    this.cops.length = 0; if (ctx.state.wanted) { for (const q of ctx.people.all) if (q.kind === 'police') this.cops.push(q.pos); for (const v of ctx.vehicles.all) if (v.siren && v.driver === 'ai') this.cops.push(v.pos); }
  }
  update(dt: number, ctx: Ctx) {
    this.t += dt; if ((this.nearT -= dt) < 0) { this.nearT = .5; this.scan(ctx); } if (this.t < 1 / 32) return; this.t = 0; if (!this.px) this.resize();
    const g = this.g, S = this.px, p = ctx.player, v = p.vehicle, sp = v ? Math.abs(v.speed) : 0, R = S / 2, want = (v ? v.spec.kind === 'boat' || v.spec.kind === 'ferry' ? 420 : 135 + Math.min(1, sp / 28) * 190 : 95) / R; this.zoom += (want - this.zoom) * .06;
    const m = this.zoom, a = -p.yaw, oy = v ? R * .22 : 0, x = p.pos.x, z = p.pos.z, k = S / 200; g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#0d2634'; g.fillRect(0, 0, S, S); g.translate(R, R + oy); g.rotate(a); this.tiles.draw(g, x, z, m, R * 1.35);
    g.lineJoin = 'round'; g.lineCap = 'round'; if (this.gps.path(g, x, z, q => (q - x) / m, q => (q - z) / m, 900)) { g.strokeStyle = 'rgba(12,23,28,.7)'; g.lineWidth = 7 * k; g.stroke(); g.strokeStyle = '#ffd166'; g.lineWidth = 4 * k; g.stroke(); }
    g.setTransform(1, 0, 0, 1, 0, 0); const co = Math.cos(a), si = Math.sin(a), rim = R - 13 * k;
    const put = (wx: number, wz: number, i: string, c: string, size: number, clamp: boolean) => { const dx = (wx - x) / m, dz = (wz - z) / m; let sx = R + dx * co - dz * si, sy = R + oy + dx * si + dz * co; const q = Math.hypot(sx - R, sy - R); if (q > rim) { if (!clamp) return; sx = R + (sx - R) * rim / q; sy = R + (sy - R) * rim / q; } if (!i) { g.beginPath(); g.arc(sx, sy, 2.8 * k, 0, 7); g.fillStyle = c; g.strokeStyle = '#0c171c'; g.lineWidth = 1.5 * k; g.stroke(); g.fill(); return; } g.beginPath(); g.arc(sx, sy, size * .78 * k, 0, 7); g.fillStyle = '#0c171c'; g.fill(); drawIcon(g, i, sx, sy, size * k, c); };
    for (const s of this.near) put(s.x, s.z, s.i, s.c, 12, false); const T = this.gps.target;
    for (const q of this.marks.all.values()) if (q.icon !== 'none') put(q.x, q.z, q.icon, q.color ?? '#f0b545', 15, true); if (T && !this.marks.all.size) put(T.x, T.z, 'pin', '#ffd166', 15, true);
    if (this.cops.length) { const blue = (performance.now() / 250 | 0) & 1; for (const c of this.cops) { const dx = (c.x - x) / m, dz = (c.z - z) / m; let sx = dx * co - dz * si, sy = oy + dx * si + dz * co; const q = Math.hypot(sx, sy); if (q > rim) { sx *= rim / q; sy *= rim / q; } g.beginPath(); g.arc(R + sx, R + sy, 4 * k, 0, 7); g.fillStyle = blue ? '#4d8dff' : '#ff4d4d'; g.fill(); } }
    // player arrow
    g.translate(R, R + oy); g.rotate((v ? v.heading : p.heading) - p.yaw); g.beginPath(); g.moveTo(0, -9 * k); g.lineTo(6.5 * k, 7 * k); g.lineTo(0, 3.500 * k); g.lineTo(-6.5 * k, 7 * k); g.closePath(); g.fillStyle = '#fff'; g.strokeStyle = '#0c171c'; g.lineWidth = 2.5 * k; g.stroke(); g.fill();
    // north mark on the rim
    g.setTransform(1, 0, 0, 1, R + Math.sin(a) * (R - 9 * k), R - Math.cos(a) * (R - 9 * k)); g.beginPath(); g.arc(0, 0, 8 * k, 0, 7); g.fillStyle = '#0c171c'; g.fill(); g.fillStyle = '#eef3f1'; g.font = `800 ${11 * k}px Archivo, system-ui`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('N', 0, .8 * k);
  }
}
