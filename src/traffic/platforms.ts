/** Raised platforms with shelters, name signs and a tactile strip. The mapped platform outline is used where there is one. */
import * as THREE from 'three';
import { applyEnv } from '../core/shading.ts';
import type { Ctx } from '../core/types.ts';
import { Strip, canvas } from './railview.ts';
import { pointInRing } from '../core/world.ts';
import { Poly } from './util.ts';
interface Platform { x: number; z: number; group: THREE.Group }
export class Platforms {
  ctx: Ctx; list: Platform[] = []; /** centre of every mapped platform */ mids: [number, number, number][] = []; private stone: THREE.Material; private metal: THREE.Material; private glass: THREE.Material; private used = new Set<number>(); private signs = new Map<string, THREE.Material>();
  constructor(ctx: Ctx) {
    this.ctx = ctx; this.stone = applyEnv(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 }), ctx, { key: 'platform' }); this.metal = applyEnv(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .5 }), ctx, { key: 'shelter' }); this.glass = applyEnv(new THREE.MeshStandardMaterial({ color: 0xbfd3d6, transparent: true, opacity: .28, roughness: .08, metalness: 0, side: THREE.DoubleSide, depthWrite: false }), ctx, { snow: .2, key: 'glass' });
    ctx.world.areas.forEach((a, i) => { if (a.k !== 'platform') return; const r = a.r[0], n = r.length / 2; let x = 0, z = 0; for (let k = 0; k < r.length; k += 2) { x += r[k] / n; z += r[k + 1] / n; } this.mids.push([x, z, i]); });
  }
  near(x: number, z: number, r = 26): [number, number] | null { let b: [number, number] | null = null, bd = r; for (const m of this.mids) { const d = Math.hypot(m[0] - x, m[1] - z); if (d < bd) { bd = d; b = [m[0], m[1]]; } } return b; }
  private sign(name: string, tag: string, color: string): THREE.Material {
    const k = name + tag; let m = this.signs.get(k); if (m) return m; const t = canvas(512, 96, c => { c.fillStyle = '#10202b'; c.fillRect(0, 0, 512, 96); c.fillStyle = color; c.fillRect(0, 0, 14, 96); let x = 34; if (tag) { for (const l of tag.split(',')) { c.fillStyle = l === '2' ? '#1f7a4d' : color; c.beginPath(); c.arc(x + 24, 48, 27, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = '700 34px Arial, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(l, x + 24, 50); x += 62; } } c.fillStyle = '#fff'; c.textAlign = 'left'; c.textBaseline = 'middle'; let s = 50; do { c.font = `600 ${s}px Arial, sans-serif`; s -= 2; } while (c.measureText(name).width > 500 - x && s > 16); c.fillText(name, x + 6, 50); }, false);
    m = applyEnv(new THREE.MeshStandardMaterial({ map: t, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: .35, roughness: .4 }), this.ctx, { snow: .1, key: 'sign' }); this.signs.set(k, m); return m;
  }
  /** s0..s1 along the track, side +1 = right of travel. h = platform height over the track path. Returns a spot to stand on. */
  add(name: string, tag: string, path: Poly, s0: number, s1: number, h: number, o: { color?: string; shelters?: number; width?: number; half?: number; side?: number; mapped?: boolean } = {}): { x: number; y: number; z: number; side: number } {
    const { color = '#c8372d', shelters = 2, width = 3, half = 1.42 } = o, W = this.ctx.world, mid = (s0 + s1) / 2, p = path.at(mid); let poly: number[] | null = null, side = o.side ?? 0;
    if (o.mapped !== false) { const near = this.mids.filter(m => Math.hypot(m[0] - p.x, m[1] - p.z) < 26).map(m => ({ m, r: path.project(m[0], m[1], s0 - 20, s1 + 20) })).filter(q => q.r.d < 7).sort((a, b) => a.r.d - b.r.d)[0]; if (near) { const m = near.m, q = path.at(near.r.s); side = (m[0] - q.x) * -q.dz + (m[1] - q.z) * q.dx > 0 ? 1 : -1; poly = W.areas[m[2]].r[0]; if (this.used.has(m[2])) { const t = path.at(mid); return { x: t.x - t.dz * side * (half + 1.3), y: t.y + h, z: t.z + t.dx * side * (half + 1.3), side }; } this.used.add(m[2]); } }
    if (!side) { const f = (k: number) => { const x = p.x - p.dz * k * 3, z = p.z + p.dx * k * 3, n = this.ctx.roads.nearest(x, z, 8); return (W.buildingAt(x, z) >= 0 ? -20 : 0) + (n ? n.dist - n.edge.width / 2 : 8); }; side = f(1) >= f(-1) - .5 ? 1 : -1; }
    const G = new THREE.Group(), S = new Strip(), M = new Strip(), Q = new Strip(), at = (s: number, d: number) => { const q = path.at(s); return [q.x - q.dz * side * d, q.y + h, q.z + q.dx * side * d]; }, up = [0, 1, 0], uv = [0, 0, 1, 0, 1, 1, 0, 1], n = Math.max(2, Math.ceil((s1 - s0) / 5));
    // body: follows the track on the near side
    for (let i = 0; i < n; i++) {
      const a = s0 + (s1 - s0) * i / n, b = s0 + (s1 - s0) * (i + 1) / n, flip = (q: number[][]) => side > 0 ? q : [q[1], q[0], q[3], q[2]], quad = (o0: number, o1: number, g: number, dy = 0) => { const q = flip([at(a, o0), at(a, o1), at(b, o1), at(b, o0)]); for (const v of q) v[1] += dy; S.quad(q[0], q[1], q[2], q[3], up, uv, g); };
      quad(half, half + width, .24); quad(half, half + .28, .42, .004); quad(half + .55, half + .85, .72, .004); const t = path.at((a + b) / 2), low = (v: number[]) => [v[0], v[1] - h - .6, v[2]], A = at(a, half), B = at(b, half), C = at(a, half + width), D = at(b, half + width), nn = [t.dz * side, 0, -t.dx * side];
      S.quad(low(A), low(B), B, A, nn, uv, .3); S.quad(low(D), low(C), C, D, [-nn[0], 0, -nn[2]], uv, .26);
    }
    for (const [s, e] of [[s0, -1], [s1, 1]]) { const A = at(s, half), B = at(s, half + width), t = path.at(s), l = (v: number[]) => [v[0], v[1] - h - .6, v[2]]; S.quad(l(A), l(B), B, A, [t.dx * e, 0, t.dz * e], uv, .26); }
    const back = half + width - .35;
    for (let k = 0; k < shelters; k++) { const s = s0 + (s1 - s0) * (k + .5) / shelters, c = at(s, back - .55), t = path.at(s), r = Math.atan2(t.dz, t.dx); for (const e of [-2.1, 0, 2.1]) { const q = at(s + e, back); M.box(q[0], q[1], q[2], .08, 2.45, .08, r, .3); } M.box(c[0], c[1] + 2.45, c[2], 4.6, .1, 1.6, r, .22); const z = at(s, back); Q.box(z[0], z[1] + .15, z[2], 4.2, 2.2, .03, r); const seat = at(s, back - .4); M.box(seat[0], seat[1] + .42, seat[2], 2.6, .06, .4, r, .62); for (const e of [-1, 1]) { const w = at(s + e * 2.1, back - .45); Q.box(w[0], w[1] + .15, w[2], .03, 2.2, .95, r); } }
    const sg = at(s0 + (s1 - s0) * .5, back), t = path.at(mid), r = Math.atan2(t.dz, t.dx); for (const e of [-1.35, 1.35]) { const q = at(mid + e, back + .05); M.box(q[0], q[1], q[2], .07, 3.25, .07, r, .3); }
    const plate = new THREE.PlaneGeometry(2.6, .49), mat = this.sign(name, tag, color); for (const f of [0, Math.PI]) { const m = new THREE.Mesh(plate, mat); m.position.set(sg[0], sg[1] + 2.95, sg[2]); m.rotation.y = -r + f; m.translateZ(.05); G.add(m); }
    const put = (s: Strip, m: THREE.Material, shadow: boolean) => { if (s.empty) return; const q = new THREE.Mesh(s.geometry(), m); (m as any).side = THREE.DoubleSide; q.castShadow = shadow; q.receiveShadow = true; G.add(q); }; put(S, this.stone, false); put(M, this.metal, true); put(Q, this.glass, false); void poly;
    G.visible = false; this.ctx.scene.add(G); this.list.push({ x: p.x, z: p.z, group: G });
    for (let i = 0; i < n; i++) { const a = at(s0 + (s1 - s0) * i / n, half + width / 2), b = at(s0 + (s1 - s0) * (i + 1) / n, half + width / 2); W.addDeck([...a, ...b], width / 2, 1); } const st = at(mid + 3, half + 1.1); return { x: st[0], y: st[1], z: st[2], side };
  }
  /** Long mapped platform at the railway station: raised slab that people can walk on. */
  slab(index: number, h: number) {
    const W = this.ctx.world, r = W.areas[index].r[0], n = r.length / 2, S = new Strip(), y = (x: number, z: number) => W.heightAt(x, z) + h, v: THREE.Vector2[] = []; let cx = 0, cz = 0; for (let i = 0; i < n; i++) { v.push(new THREE.Vector2(r[i * 2], r[i * 2 + 1])); cx += r[i * 2] / n; cz += r[i * 2 + 1] / n; }
    let bl = 0, ux = 1, uz = 0; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const dx = v[j].x - v[i].x, dz = v[j].y - v[i].y, l = Math.hypot(dx, dz); if (l > bl) { bl = l; ux = dx / l; uz = dz / l; } }
    // cut across every 6 m: gives both the top surface and the walkable deck
    const cut = (t: number) => { const c: number[] = []; for (let i = 0; i < n; i++) { const a = v[i], b = v[(i + 1) % n], f = (q: THREE.Vector2) => (q.x - cx) * ux + (q.y - cz) * uz - t, A = f(a), B = f(b); if (A < 0 !== B < 0) { const k = A / (A - B), x = a.x + (b.x - a.x) * k, z = a.y + (b.y - a.y) * k; c.push((z - cz) * ux - (x - cx) * uz); } } return c.length > 1 ? [Math.min(...c), Math.max(...c)] : null; }; let t0 = 1e9, t1 = -1e9; for (const q of v) { const t = (q.x - cx) * ux + (q.y - cz) * uz; t0 = Math.min(t0, t); t1 = Math.max(t1, t); }
    const m = Math.max(2, Math.ceil((t1 - t0) / 6)), at = (t: number, d: number) => { const x = cx + ux * t - uz * d, z = cz + uz * t + ux * d; return [x, y(cx + ux * t, cz + uz * t), z]; }, up = [0, 1, 0], uv = [0, 0, 1, 0, 1, 1, 0, 1], low = (p: number[]) => [p[0], p[1] - h - .7, p[2]];
    for (let i = 0; i < m; i++) { const a = t0 + .15 + (t1 - t0 - .3) * i / m, b = t0 + .15 + (t1 - t0 - .3) * (i + 1) / m, p = cut(a), q = cut(b); if (!p || !q) continue; const A = at(a, p[0]), B = at(a, p[1]), C = at(b, q[1]), D = at(b, q[0]); S.quad(A, B, C, D, up, uv, .24); for (const [l, o0, o1] of [[.42, 0, .3], [.72, .7, 1]]) { const lift = (w: number[]) => [w[0], w[1] + .004, w[2]]; S.quad(lift(at(a, p[0] + o0)), lift(at(a, p[0] + o1)), lift(at(b, q[0] + o1)), lift(at(b, q[0] + o0)), up, uv, l); S.quad(lift(at(a, p[1] - o1)), lift(at(a, p[1] - o0)), lift(at(b, q[1] - o0)), lift(at(b, q[1] - o1)), up, uv, l); }
      S.quad(low(D), low(A), A, D, [uz, 0, -ux], uv, .28); S.quad(low(B), low(C), C, B, [-uz, 0, ux], uv, .28); if (!i) S.quad(low(A), low(B), B, A, [-ux, 0, -uz], uv, .26); if (i === m - 1) S.quad(low(C), low(D), D, C, [ux, 0, uz], uv, .26);
      const e = at(a, (p[0] + p[1]) / 2), f = at(b, (q[0] + q[1]) / 2); W.addDeck([...e, ...f], Math.min(p[1] - p[0], q[1] - q[0]) / 2, 1); }
    const G = new THREE.Mesh(S.geometry(), this.stone); G.receiveShadow = true; const g = new THREE.Group(); g.add(G); this.ctx.scene.add(g); this.list.push({ x: cx, z: cz, group: g });
  }
  /** Columns under a building that stands above streets and tracks. */
  pillars(name: string) {
    const W = this.ctx.world, b = W.buildings.find(q => q.name === name && q.minHeight > 3); if (!b) return; const r = b.rings[0], S = new Strip(); let bl = 0, ux = 1, uz = 0; for (let i = 0; i < r.length; i += 2) { const dx = r[(i + 2) % r.length] - r[i], dz = r[(i + 3) % r.length] - r[i + 1], l = Math.hypot(dx, dz); if (l > bl) { bl = l; ux = dx / l; uz = dz / l; } }
    const cx = (b.minX + b.maxX) / 2, cz = (b.minZ + b.maxZ) / 2, R = Math.hypot(b.maxX - b.minX, b.maxZ - b.minZ) / 2, tracks = this.ctx.roads.rail.edges.filter(e => !(e.flags & 2) && Math.hypot(e.pts[0] - cx, e.pts[2] - cz) < R + e.len).map(e => new Poly(e.pts));
    for (let a = -R; a <= R; a += 11) for (let c = -R; c <= R; c += 11) { const x = cx + ux * a - uz * c, z = cz + uz * a + ux * c; if (!pointInRing(r, x, z) || tracks.some(t => t.project(x, z).d < 3) || W.groundAt(x, z).deck) continue; const n = this.ctx.roads.nearest(x, z, 9); if (n && n.dist < n.edge.width / 2 + .7) continue; const y = W.heightAt(x, z); S.box(x, y - .3, z, .7, b.base + b.minHeight - y + .5, .7, Math.atan2(uz, ux), .3); W.addCollider({ x, z, r: .45, y0: y - 1, y1: y + 6, tag: 'pole' }); }
    if (S.empty) return; const m = new THREE.Mesh(S.geometry(), this.stone), g = new THREE.Group(); m.castShadow = true; g.add(m); this.ctx.scene.add(g); this.list.push({ x: cx, z: cz, group: g });
  }
  update() { const c = this.ctx.camera.position; for (const p of this.list) p.group.visible = Math.hypot(p.x - c.x, p.z - c.z) < 420; }
}
