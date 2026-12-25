/** Turns one footprint into walls, roof and trimmings. plan() is deterministic per building; base() is always drawn, detail() only near the camera. */
import { SURF, type Building, type World } from '../core/world.ts';
import { BLOCK, BRICKS, DOORS, HALL, OFFICE, SHED, SLATES, TILES, TOWN, W, WALL, WIN, WOOD, pick, rng, shade } from './config.ts';
import type { Mesh, Skin, V3 } from './mesh.ts';
import { gableAt, gableRoof, hipRoof, mainAxis, outBy, ringArea, roofPoint, shrink, wings, type Rect } from './roofs.ts';
import { SIGNS, signUv } from './signs.ts';

/** Hand-set look for single buildings (landmarks.ts). */
export interface Look {
  style?: string; roof?: string; wall?: number; col?: number; win?: number; cell?: number; fh?: number; roofLayer?: number; roofCol?: number; height?: number; rise?: number; shop?: boolean; noShop?: boolean; band?: boolean; corner?: boolean;
  /** ridge direction for gables */ along?: [number, number]; plainRoof?: boolean; hatch?: boolean; doorCol?: number; dormers?: boolean; noDoor?: boolean; noChimney?: boolean; /** odd number of window bays, leaving the middle for hatches */ odd?: boolean; /** window height share of the eaves height on churches */ tall?: number;
}
export const looks = new Map<number, Look>();
interface Edge { x0: number; z0: number; x1: number; z1: number; l: number; nx: number; nz: number; g0: number; g1: number; skip: boolean; blind: boolean; /** blind below the neighbour's roof, windows above it */ over: boolean; lowest: number; street: number; n: number; cw: number; shop: boolean; hole: boolean; seed: number }
export interface Plan { b: Building; st: string; roof: string; r: () => number; L: Look; ring: number[]; edges: Edge[]; front: number; eave: number; rise: number; top: number; nf: number; fh: number; gfH: number; wall: number; win: number; flags: number; col: number; roofLayer: number; roofCol: number; over: number; rects: Rect[] | null; area: number; minW: number; base: number; seed: number; trim: number; skew?: { x: number; z: number; ax: number; az: number; lo: number; hi: number } }
const MG = .45, WHITE = 0xe4e1d8;

export function plan(b: Building, w: World): Plan {
  const r = rng(b.id + 11), L = looks.get(b.id) ?? {}, STY = ['wood', 'townhouse', 'brick', 'apartment', 'office', 'industrial', 'shed', 'church', 'bryggen', 'civic', 'canopy'], RF = ['auto', 'flat', 'gabled', 'hipped', 'pyramidal', 'dome', 'skillion', 'gambrel', 'mansard', 'onion', 'round'];
  const st = L.style ?? STY[b.style], ring = Array.from(b.rings[0]), area = Math.abs(ringArea(ring)), box = mainAxis(ring), minW = Math.min(box.hi - box.lo, box.hi2 - box.lo2), cx = (b.minX + b.maxX) / 2, cz = (b.minZ + b.maxZ) / 2, dc = Math.hypot(cx, cz + 60), h = L.height ?? b.height;
  let roof = L.roof ?? RF[b.roof]; if (roof === 'auto') roof = 'flat'; if (roof === 'gambrel' || roof === 'round') roof = 'gabled'; if (roof === 'hipped' && st === 'wood' && r() < .5) roof = 'gabled';
  // ---- materials
  const a = r(), c = r(), d = r(); let wall: number = WALL.plaster, win: number = W.town, col = 0, cell = 2.4, fh = 3.1, flags = 8, roofLayer: number = WALL.pantile, tileP = .66, over = .35;
  if (st === 'wood') { const old = dc < 2300; wall = a < (old ? .82 : .6) ? WALL.clap : WALL.vert; win = old ? (c < .55 ? W.cross : c < .85 ? W.sash : W.modern) : c < .25 ? W.cross : W.modern; col = pick(WOOD, d); cell = 2.25 + r() * .7; fh = 2.65; flags |= 16 | (r() < .55 ? 64 : 0); over = .42; }
  else if (st === 'townhouse') { wall = a < .80 ? WALL.plaster : a < .92 ? WALL.brick : WALL.clap; win = c < .72 ? W.town : c < .86 ? W.cross : W.arch; col = pick(wall === WALL.brick ? BRICKS : wall === WALL.clap ? WOOD : TOWN, d); cell = 2.15 + r() * .5; fh = 3.2; flags |= 64 | (wall === WALL.clap ? 16 : 128); tileP = .52; over = .4; }
  else if (st === 'apartment') { wall = a < .45 ? WALL.plaster : a < .7 ? WALL.brick : a < .85 ? WALL.concrete : WALL.vert; win = c < .6 ? W.balcony : W.modern; col = pick(wall === WALL.brick ? BRICKS : wall === WALL.vert ? WOOD : BLOCK, d); cell = 3 + r() * .6; fh = 2.85; tileP = .5; }
  else if (st === 'office') { wall = a < .5 ? WALL.concrete : a < .7 ? WALL.brick : WALL.plaster; win = c < .45 ? W.ribbon : c < .75 ? W.curtain : W.modern; col = pick(wall === WALL.brick ? BRICKS : OFFICE, d); cell = 2.8 + r() * .5; fh = 3.5; tileP = .3; }
  else if (st === 'industrial') { wall = a < .55 ? WALL.steel : a < .75 ? WALL.concrete : WALL.brick; win = W.steel; col = pick(wall === WALL.brick ? BRICKS : HALL, d); cell = 4.6; fh = 4.6; tileP = .1; over = .15; }
  else if (st === 'shed') { wall = a < .5 ? WALL.vert : a < .85 ? WALL.clap : WALL.plaster; win = W.sash; col = pick(SHED, d); cell = 9; fh = 3; flags = 0; tileP = .5; over = .18; }
  else if (st === 'church') { wall = WALL.plaster; win = W.gothic; col = c < .8 ? 0xeae6da : 0xb9b4a8; cell = 4.2; fh = 5; flags = 8 | 64; tileP = .35; over = .25; }
  else if (st === 'civic') { wall = a < .6 ? WALL.plaster : a < .85 ? WALL.brick : WALL.ashlar; win = c < .45 ? W.arch : c < .75 ? W.town : W.modern; col = pick(wall === WALL.brick ? BRICKS : wall === WALL.ashlar ? BLOCK : TOWN, d); cell = 2.9; fh = 3.7; flags |= 64 | 128; tileP = .4; }
  else if (st === 'bryggen') { flags = 8 | 64; over = .3; }
  else if (st === 'keep' || st === 'hall' || st === 'tower') { flags = 0; over = .2; }
  if (L.wall !== undefined) { wall = L.wall; if (wall !== WALL.plaster && wall !== WALL.brick && wall !== WALL.ashlar) flags &= ~128; } win = L.win ?? win; cell = L.cell ?? cell; fh = L.fh ?? fh; if (L.band === false) flags &= ~128; if (L.corner !== undefined) flags = flags & ~16 | (L.corner ? 16 : 0);
  col = L.col ?? (b.color >= 0 && b.color !== 0xff0000 && b.color !== 0xffa500 ? b.color : col); if (r() < .9) col = shade(col, .93 + r() * .12);
  const tiled = r() < tileP; roofLayer = roof === 'flat' ? (st === 'shed' && r() < .4 ? WALL.seam : WALL.membrane) : tiled ? WALL.pantile : roof === 'skillion' || st === 'industrial' ? WALL.seam : WALL.slate; roofLayer = L.roofLayer ?? roofLayer;
  let roofCol = roofLayer === WALL.pantile ? pick(TILES, r()) : roofLayer === WALL.slate ? pick(SLATES, r()) : roofLayer === WALL.seam ? pick([[0x4b5054, 3], [0x7b8083, 2], [0x5f8f7f, st === 'church' || st === 'civic' ? 3 : 0]], r()) : shade(0x6f7170, .75 + r() * .5); roofCol = shade(L.roofCol ?? (b.roofColor >= 0 ? b.roofColor : roofCol), .94 + r() * .12);
  // ---- heights
  let rise = 0; const hw = minW / 2, rh = L.rise ?? b.roofHeight; let rects: Rect[] | null = null;
  if (roof === 'gabled') { rise = rh || Math.min(hw * (st === 'wood' ? .82 : st === 'industrial' || st === 'office' ? .3 : .85), Math.max(1, h * .48), h - 2.3, 7); rects = wings(ring, rise, L.along); if (rects?.some(q => [-1, 1].some(s => [-1, 1].some(t => { const c = roofPoint(q, s * q.l, t * q.w, 0); return outBy(ring, c[0], c[2]) > 1.6; })))) rects = null; if (!rects) { roof = 'hipped'; } else if (!rh) { const k = rects[0].w * (st === 'industrial' || st === 'office' ? .3 : .8); if (k < rise) { for (const q of rects) q.ridge *= k / rise; rise = k; } } }
  if (roof === 'hipped') rise = rh || Math.min(hw * .75, 3.6, h * .4);
  if (roof === 'mansard') rise = rh || Math.min(3.4, h * .42); if (roof === 'pyramidal') rise = rh || Math.min(hw * .9, h * .4); if (roof === 'dome' || roof === 'onion') rise = rh || hw; if (roof === 'skillion') rise = rh || Math.min(1.5, h * .3);
  const eave = Math.max(st === 'church' ? 0 : 1.9, h - rise - b.minHeight) + b.minHeight, E = eave - b.minHeight; rise = Math.max(.2, h - eave);
  // ---- edges
  const edges: Edge[] = [], centre = dc < 640, canShop = (L.shop || centre && !L.noShop && (st === 'townhouse' || st === 'office') && E > 6 && (r() < .9 || dc < 260)) && b.minHeight < .5; let front = 0, bs = -1;
  b.rings.forEach((R, ri) => { const n = R.length; for (let i = 0; i < n; i += 2) {
    const x0 = R[i], z0 = R[i + 1], x1 = R[(i + 2) % n], z1 = R[(i + 3) % n], l = Math.hypot(x1 - x0, z1 - z0); if (l < .05) continue; const nx = (z1 - z0) / l, nz = -(x1 - x0) / l, e: Edge = { x0, z0, x1, z1, l, nx, nz, g0: Math.max(-1, w.heightAt(x0, z0)) - b.base, g1: Math.max(-1, w.heightAt(x1, z1)) - b.base, skip: false, blind: false, over: false, lowest: 1e9, street: 0, n: 0, cw: 1, shop: false, hole: ri > 0, seed: r() * 255 | 0 };
    if (area > 40 && st !== 'church') { let hit = 0, low = 1e9; for (const t of l > 1 ? [.12, .5, .88] : [.5]) { const k = w.buildingAt(x0 + (x1 - x0) * t + nx * .55, z0 + (z1 - z0) * t + nz * .55); if (k >= 0 && k !== b.id) { const o = w.buildings[k]; if (o.minHeight > 1 || o.style === 10 || o.style === 6 || o.base + o.height - b.base < eave * .45) continue; hit++; low = Math.min(low, o.base + o.height - (o.roof === 1 ? 0 : o.roofHeight || 3) - b.base); } } const need = l > 1 ? 3 : 1; if (hit === need) { if (low > eave - .4 && roof !== 'gabled') e.skip = true; else { e.blind = true; e.lowest = low - 1; e.over = eave - low > 6 && (l > 14 || r() < .6); } } }
    if (!e.skip && !e.blind && !e.hole) { const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; let s = 0; for (const [q, v] of [[2.5, 2], [6, 2], [10, 1]]) { const u = w.surfaceAt(mx + nx * q, mz + nz * q); if (u === SURF.asphalt || u === SURF.cobble || u === SURF.paved) s += v; else if (u === SURF.gravel) s += v * .5; } e.street = s; const k = s * 6 + Math.min(l, 14); if (l > 1.6 && k > bs) { bs = k; front = edges.length; } e.shop = canShop && s >= 2 && l > 3.4; }
    edges.push(e); const len = l - 2 * MG; if ((!e.blind || e.over) && !e.skip && st !== 'canopy' && st !== 'arcade') { let n = Math.max(0, Math.floor(len / cell + .18)); if (n < 1 && len > .95 && st !== 'shed') n = 1; if (e.shop) n = Math.max(2, n + n % 2 - (n % 2 && len / (n + 1) < 1.7 ? 2 : 0)); if (n > 250) n = 250; if (L.odd && n > 1 && n % 2 === 0) n--; e.n = n; e.cw = n ? len / n : 1; if (e.cw > 7.9) { e.n = Math.ceil(len / 7.9); e.cw = len / e.n; } if (st === 'shed' && n && l < 6) e.n = 0; }
  } });
  let gfH: number, nf: number; if (canShop && edges.some(e => e.shop) && E > 6.2) { gfH = 3.9; nf = 1 + Math.max(1, Math.round((E - gfH) / fh)); fh = (E - gfH) / (nf - 1); } else { nf = Math.max(1, Math.round((E - .1) / fh)); fh = E / nf; gfH = fh; for (const e of edges) e.shop = false; }
  if (win === W.curtain && gfH === fh && fh > 3.3) gfH = fh; if (st === 'church' || st === 'canopy' || st === 'arcade') nf = 0; if (st === 'industrial' && c < .5) win = W.grille;
  const p: Plan = { b, st, roof, r, L, ring, edges, front, eave, rise, top: h, nf, fh: Math.min(fh, 5.1), gfH: Math.min(gfH, 6.3), wall, win, flags, col, roofLayer, roofCol, over: b.minHeight > 1 && st !== 'church' ? .1 : over, rects, area, minW, base: b.base, seed: r() * 255 | 0, trim: st === 'wood' || st === 'shed' ? WHITE : shade(col, 1.06) };
  if (roof === 'skillion') { // high side against the neighbour or part it leans on
    let sx = 0, sz = 0; for (const e of edges) { const k = w.buildingAt((e.x0 + e.x1) / 2 + e.nx * .5, (e.z0 + e.z1) / 2 + e.nz * .5); if (k >= 0 && k !== b.id && w.buildings[k].height > h - rise) { sx += e.nx * e.l; sz += e.nz * e.l; } } let [ax, az] = [-box.az, box.ax]; if (Math.abs(sx) + Math.abs(sz) > .5) { const u = Math.abs(sx * box.ax + sz * box.az), v = Math.abs(-sx * box.az + sz * box.ax); if (u > v) [ax, az] = [box.ax, box.az]; if (sx * ax + sz * az < 0) { ax = -ax; az = -az; } }
    let lo = 1e9, hi = -1e9; for (let i = 0; i < ring.length; i += 2) { const q = ring[i] * ax + ring[i + 1] * az; lo = Math.min(lo, q); hi = Math.max(hi, q); } p.skew = { x: 0, z: 0, ax, az, lo, hi }; }
  return p;
}
const skewAt = (p: Plan, x: number, z: number) => { const s = p.skew!; return p.eave + p.rise * (x * s.ax + z * s.az - s.lo) / Math.max(.1, s.hi - s.lo); };
const facade = (p: Plan, e: Edge, gable: boolean): Skin => ({ kind: 0, layer: p.wall, col: p.col, win: p.win, gf: (e.shop ? 1 : 0) | p.flags | (gable ? 32 : 0), seed: e.seed, cw: e.cw, fh: p.fh, n: e.blind && !e.over ? 0 : e.n, floors: p.nf, gfH: p.gfH });
const trimSkin = (col: number): Skin => ({ kind: 1, layer: WALL.plaster, col });
/** Point on an edge for a window cell, measured like the shader does (from the far end). */
export const cellPos = (e: Edge, c: number, span = 1): [number, number] => { const s = e.l - MG - (c + span / 2) * e.cw, t = s / e.l; return [e.x0 + (e.x1 - e.x0) * t, e.z0 + (e.z1 - e.z0) * t]; };

export function base(p: Plan, m: Mesh, w: World) {
  const { b, ring, eave } = p, Y = p.base; if (p.st === 'canopy' || p.st === 'arcade') return canopy(p, m, w);
  // ---- walls
  for (const e of p.edges) {
    if (e.skip) continue; const pts: [number, number][] = [];
    if (p.roof === 'gabled' && p.rects && !e.hole) {
      pts.push([0, eave + gableAt(p.rects, e.x0 - e.nx * .02, e.z0 - e.nz * .02)]);
      for (const q of p.rects) { const t0 = -(e.x0 - q.x) * q.az + (e.z0 - q.z) * q.ax, t1 = -(e.x1 - q.x) * q.az + (e.z1 - q.z) * q.ax; if (t0 * t1 < 0 && Math.abs(t0 - t1) > .3) { const t = t0 / (t0 - t1), hx = e.x0 + (e.x1 - e.x0) * t, hz = e.z0 + (e.z1 - e.z0) * t, s = Math.abs((hx - q.x) * q.ax + (hz - q.z) * q.az); if (s < q.l + .45) { const y = gableAt(p.rects, hx, hz); if (y > .1) pts.push([t * e.l, eave + y]); } } }
      pts.push([e.l, eave + gableAt(p.rects, e.x1 - e.nx * .02, e.z1 - e.nz * .02)]); pts.sort((a, c) => a[0] - c[0]);
    } else if (p.skew) pts.push([0, skewAt(p, e.x0, e.z0)], [e.l, skewAt(p, e.x1, e.z1)]);
    else { const t = p.roof === 'flat' ? p.top : eave; pts.push([0, t], [e.l, t]); }
    const gable = pts.length > 2 || pts[0][1] > eave + .3 || pts[pts.length - 1][1] > eave + .3; m.skin(facade(p, e, gable));
    let b0 = Math.min(e.g0, e.g1) - 1; if (b.minHeight > .3) b0 = b.minHeight; if (e.blind) b0 = Math.max(b0, Math.min(e.lowest, eave - .5)); b0 = Math.min(Math.max(b0, b.bottom - Y - 1), eave - .5);
    const U = (s: number) => (e.l - s - MG) / e.cw, X = (s: number) => e.x0 + (e.x1 - e.x0) * s / e.l, Z = (s: number) => e.z0 + (e.z1 - e.z0) * s / e.l, G = (s: number) => e.over ? e.lowest + 1.6 : b.minHeight > .3 ? -50 : e.g0 + (e.g1 - e.g0) * s / e.l;
    const lo = pts.map(q => m.vert(X(q[0]), Y + b0, Z(q[0]), e.nx, 0, e.nz, U(q[0]), b0, G(q[0]))), hi = pts.map(q => m.vert(X(q[0]), Y + q[1], Z(q[0]), e.nx, 0, e.nz, U(q[0]), q[1], G(q[0])));
    for (let i = 0; i + 1 < pts.length; i++) { m.tri(lo[i + 1], lo[i], hi[i]); m.tri(lo[i + 1], hi[i], hi[i + 1]); }
  }
  if (b.minHeight > 2.2) { m.skin(trimSkin(shade(p.col, .8))); m.cap2d(ring, Y + b.minHeight, false); }
  roofs(p, m, w); openings(p, m);
}
function roofs(p: Plan, m: Mesh, w: World) {
  const { ring, eave, rise, over: o, r } = p, Y = p.base, ye = Y + eave, tile: Skin = { kind: 1, layer: p.roofLayer, col: p.roofCol, seed: p.seed }, solid: Skin = { kind: 1, layer: p.wall, col: p.col };
  if (p.roof === 'gabled' && p.rects) {
    m.skin(tile); gableRoof(m, p.rects, ye, o, o * .8);
    if (ring.length > 8) { m.skin(solid); for (const q of p.rects) for (const s of [1, -1]) if (q.open[s > 0 ? 0 : 1]) m.face([roofPoint(q, s * (q.l - .05), -q.w, ye), roofPoint(q, s * (q.l - .05), q.w, ye), roofPoint(q, s * (q.l - .05), 0, ye + q.ridge)], q.ax * s, 0, q.az * s); }
    // attic windows, dormers, chimney
    const q = p.rects[0], attic = p.st === 'wood' || p.st === 'townhouse' || p.st === 'civic';
    if (attic && q.ridge > 1.9 && !p.L.hatch) for (const s of [1, -1]) { const x = q.x + q.ax * q.l * s, z = q.z + q.az * q.l * s; if (p.b.minHeight < 1 && w.buildingAt(x + q.ax * s * .6, z + q.az * s * .6) >= 0) continue; const two = q.w > 3.6 && q.ridge > 2.7, y = ye + .25; m.skin({ kind: 2, layer: 0, win: p.win === W.town || p.win === W.arch ? W.cross : p.win === W.balcony ? W.modern : p.win, col: p.col, seed: p.seed + s }); for (const t of two ? [-.75, .75] : [0]) m.sprite(x - q.az * t, z + q.ax * t, q.ax * s, q.az * s, 1, y, y + Math.min(1.25, q.ridge - .95), .03); }
    if (attic && q.ridge > 2.3 && p.L.dormers !== false && (p.L.dormers || r() < .42)) { const n = q.l > 6 ? 2 : 1, both = r() < .5, s0 = r() < .5 ? 1 : -1, dw = r() < .35 ? 1.35 : .85; for (const s of both ? [1, -1] : [s0]) for (let i = 0; i < n; i++) dormer(p, m, q, s, n > 1 ? (i ? .5 : -.5) * q.l : (r() - .5) * q.l * .5, ye, dw, tile); }
    if (attic && !p.L.noChimney) { const n = q.l > 7 ? 2 : r() < .85 ? 1 : 0; for (let i = 0; i < n; i++) { const s = (n > 1 ? (i ? .55 : -.45) : (r() - .5) * 1.2) * q.l, t = (r() - .5) * .8, c = roofPoint(q, s, t, 0); chimney(p, m, c[0], c[2], ye + q.ridge - .8, ye + q.ridge + .75 + r() * .5, q.ax, q.az); } }
    if (p.st === 'industrial' || p.st === 'office') return;
  } else if (p.roof === 'hipped' || p.roof === 'mansard') {
    let out = shrink(ring, -o, () => {}); if (out.length < 6) out = ring; const convex = p.area > .8 * mainAxis(ring).area, hw = p.minW / 2;
    m.skin(trimSkin(p.st === 'wood' ? WHITE : p.trim)); for (let i = 0; i < out.length; i += 2) { const j = (i + 2) % out.length, a: V3 = [out[i], ye - .3, out[i + 1]], c: V3 = [out[j], ye - .3, out[j + 1]]; m.face([a, c, [c[0], ye + .02, c[2]], [a[0], ye + .02, a[2]]], c[2] - a[2], 0, a[0] - c[0]); }
    m.skin(tile); const flatTop = () => m.skin(p.roofLayer === WALL.pantile && rise > 2.2 ? { kind: 1, layer: WALL.membrane, col: 0x55585a } : tile);
    if (p.roof === 'hipped') { const d = convex ? Math.min(hw + .3, Math.max(3.4, hw)) : Math.min(hw * .8, 3.4), k = rise / Math.min(d, hw); hipRoof(m, out, [[-o, ye], [d, ye + (d + o) * rise / (Math.min(d, hw) + o)]], true, flatTop); void k; }
    else { const k = rise / 3.4, d = Math.min(1.15, hw * .4); hipRoof(m, out, [[-o, ye], [.15, ye + .12], [.15 + d, ye + 2.5 * k], [Math.min(hw * .85, 1.2 + d + 2.4), ye + rise]], true, flatTop); }
    if (p.roof === 'mansard' || p.st === 'townhouse' && p.minW > 8 && r() < .6) { const h = Math.min(1.75, rise * .62), steep = p.roof === 'mansard', back = steep ? .5 : .7, dep = steep ? 1.15 : Math.min(2.4, h / (rise / Math.max(1, Math.min(3.4, hw)))); for (const e of p.edges) { if (e.hole || e.l < 4.5 || e.blind && e.lowest > eave - 2) continue; const n = Math.max(1, Math.round((e.l - 2.4) / 3.2)); if (n > 14) continue; for (let i = 0; i < n; i++) { const t = (i + .5) / n * (e.l - 2) + 1, x = e.x0 + (e.x1 - e.x0) * t / e.l, z = e.z0 + (e.z1 - e.z0) * t / e.l; boxDormer(m, p, x - e.nx * back, z - e.nz * back, e.nx, e.nz, ye + .35, h, dep, e.seed + i); } } }
    if (p.st !== 'church') { const bx = mainAxis(ring), n = Math.min(4, 1 + (p.area / 160 | 0)); for (let i = 0; i < n; i++) { const s = (bx.lo + (bx.hi - bx.lo) * (.2 + .6 * (i + r() * .7) / n)), t = bx.lo2 + (bx.hi2 - bx.lo2) * (.35 + .3 * r()), x = s * bx.ax - t * bx.az, z = s * bx.az + t * bx.ax; if (w.buildingAt(x, z) === p.b.id) chimney(p, m, x, z, ye + rise * .4, ye + rise + .9 + r() * .6, bx.ax, bx.az); } }
  } else if (p.roof === 'pyramidal') {
    let cx = 0, cz = 0; const n = ring.length / 2; for (let i = 0; i < n; i++) { cx += ring[2 * i] / n; cz += ring[2 * i + 1] / n; } const out = shrink(ring, -Math.min(o, .2), () => {}); m.skin(tile); for (let i = 0; i < out.length; i += 2) { const j = (i + 2) % out.length; m.face([[out[i], ye - .02, out[i + 1]], [out[j], ye - .02, out[j + 1]], [cx, ye + rise, cz]], out[j + 1] - out[i + 1], .01, out[i] - out[j]); }
  } else if (p.roof === 'dome' || p.roof === 'onion') {
    let cx = 0, cz = 0, R = 0; const n = ring.length / 2; for (let i = 0; i < n; i++) { cx += ring[2 * i] / n; cz += ring[2 * i + 1] / n; } for (let i = 0; i < n; i++) R += Math.hypot(ring[2 * i] - cx, ring[2 * i + 1] - cz) / n; m.skin({ kind: 1, layer: WALL.seam, col: p.L.roofCol ?? 0x5f8f7f }); const rot = Math.atan2(ring[1] - cz, ring[0] - cx);
    m.lathe(cx, cz, p.roof === 'dome' ? [[R * 1.04, ye], [R * .98, ye + rise * .35], [R * .78, ye + rise * .68], [R * .42, ye + rise * .92], [.02, ye + rise]] : [[R, ye], [R * 1.2, ye + rise * .22], [R * .9, ye + rise * .5], [R * .3, ye + rise * .72], [.02, ye + rise]], Math.max(8, Math.min(16, n)), rot);
  } else if (p.skew) {
    m.skin(tile); const s = m.nv; m.cap2d(ring, 0, true); const k = p.rise / Math.max(.1, p.skew.hi - p.skew.lo), l = 1 / Math.hypot(1, k); for (let i = s; i < m.nv; i++) { m.pos[i * 3 + 1] = Y + skewAt(p, m.pos[i * 3], m.pos[i * 3 + 2]) + .04; m.nor[i * 4] = -p.skew.ax * k * l * 127; m.nor[i * 4 + 1] = l * 127; m.nor[i * 4 + 2] = -p.skew.az * k * l * 127; }
  } else {
    const yt = Y + p.top, holes = p.b.rings.slice(1); if (p.area < 60 || holes.length || p.b.minHeight > 1) { m.skin(tile); m.cap2d(ring, yt, true, holes); }
    else { m.skin(trimSkin(shade(p.trim, .85))); let inner = shrink(ring, .3, (a, c) => { for (let i = 0; i < a.length; i += 2) { const j = (i + 2) % a.length; m.face([[a[i], yt, a[i + 1]], [a[j], yt, a[j + 1]], [c[j], yt, c[j + 1]], [c[i], yt, c[i + 1]]], 0, 1, 0); } }); if (inner.length < 6) inner = ring; const yd = yt - .55; m.skin(solid); for (let i = 0; i < inner.length; i += 2) { const j = (i + 2) % inner.length; m.face([[inner[i], yd, inner[i + 1]], [inner[j], yd, inner[j + 1]], [inner[j], yt, inner[j + 1]], [inner[i], yt, inner[i + 1]]], -(inner[j + 1] - inner[i + 1]), 0, inner[j] - inner[i]); } m.skin(tile); m.cap2d(inner, yd, true);
      if (p.area > 220 && !p.L.plainRoof) { const bx = mainAxis(ring), n = Math.min(6, 1 + (p.area / 700 | 0)); for (let i = 0; i < n; i++) { const s = bx.lo + (bx.hi - bx.lo) * (.15 + .7 * (i + r()) / n), t = bx.lo2 + (bx.hi2 - bx.lo2) * (.3 + .4 * r()), x = s * bx.ax - t * bx.az, z = s * bx.az + t * bx.ax; if ([-1, 0, 1].some(a => [-1, 0, 1].some(c => outBy(ring, x + a * 2.8 * bx.ax - c * 2 * bx.az, z + a * 2.8 * bx.az + c * 2 * bx.ax) > 0))) continue; const big = i === 0 && p.nf > 2; m.skin({ kind: 1, layer: big ? WALL.plaster : WALL.seam, col: big ? shade(p.col, .9) : 0x8f9496 }); m.box(x, z, bx.ax, bx.az, big ? 2.6 : 1 + r() * 1.6, big ? 1.9 : .8 + r(), yd, yd + (big ? 2.7 : 1 + r() * 1.1)); } } }
  }
}
function chimney(p: Plan, m: Mesh, x: number, z: number, y0: number, y1: number, ax: number, az: number) { const k = p.seed % 3; m.skin({ kind: 1, layer: k ? WALL.brick : WALL.plaster, col: k ? 0x8a4a38 : 0xcfcac0 }); m.box(x, z, ax, az, .3 + (p.seed % 5) * .05, .3, y0, y1); }
function dormer(p: Plan, m: Mesh, q: Rect, s: number, a: number, ye: number, hw: number, tile: Skin) {
  const tf = q.w * .74, y0 = ye + q.ridge * (1 - tf / q.w), hh = Math.min(1.3, q.ridge * .74 - .75), y1 = y0 + hh, ya = y1 + hw * .55, tb = (y: number) => q.w * (1 - (y - ye) / q.ridge), P = (da: number, t: number, y: number) => roofPoint(q, a + da, s * t, y), nx = -q.az * s, nz = q.ax * s; if (hh < .7 || ya > ye + q.ridge) return;
  m.skin({ kind: 1, layer: p.wall, col: p.col }); m.face([P(-hw, tf, y0), P(hw, tf, y0), P(hw, tf, y1), P(0, tf, ya), P(-hw, tf, y1)], nx, 0, nz); for (const d of [-1, 1]) m.face([P(d * hw, tf, y0), P(d * hw, tf, y1), P(d * hw, tb(y1), y1)], q.ax * d, 0, q.az * d);
  m.skin(tile); const o = .16, e = o * .55; for (const d of [-1, 1]) m.face([P(d * (hw + o), tf + .2, y1 - e), P(d * (hw + o), tb(y1 - e), y1 - e), P(0, tb(ya), ya), P(0, tf + .2, ya)], 0, 1, 0);
  const c = P(0, tf, 0); m.skin({ kind: 2, layer: 0, win: p.win === W.modern ? W.modern : W.cross, col: p.col, seed: p.seed + 9 }); m.sprite(c[0], c[2], nx, nz, Math.min(1.25, hw * 1.35), y0 + .12, y1 + .02, .03);
}
function boxDormer(m: Mesh, p: Plan, x: number, z: number, nx: number, nz: number, y: number, h: number, dep: number, seed: number) {
  const tx = nz, tz = -nx, P = (t: number, d: number, yy: number): V3 => [x + tx * t - nx * d, yy, z + tz * t - nz * d], hw = .72; m.skin(trimSkin(shade(p.trim, .92))); for (const s of [-1, 1]) m.face([P(s * hw, 0, y), P(s * hw, dep, y), P(s * hw, dep, y + h), P(s * hw, 0, y + h)], tx * s, 0, tz * s); m.skin({ kind: 1, layer: WALL.seam, col: 0x55595c }); m.face([P(-hw - .1, -.12, y + h), P(hw + .1, -.12, y + h), P(hw + .1, dep, y + h + .12), P(-hw - .1, dep, y + h + .12)], 0, 1, 0);
  m.skin({ kind: 2, layer: 0, win: W.cross, col: p.trim, seed }); m.sprite(x, z, nx, nz, hw * 2, y, y + h, 0);
}
function canopy(p: Plan, m: Mesh, w: World) {
  const arcade = p.L.style === 'arcade', Y = p.base + (arcade ? 5 : p.top), y0 = Y - (arcade ? 1 : .35); m.skin(arcade ? { kind: 1, layer: WALL.membrane, col: 0x6f7170 } : { kind: 1, layer: WALL.seam, col: 0x6a6f72 }); m.cap2d(p.ring, Y, true); m.skin(trimSkin(arcade ? 0xe6e2d6 : 0xb9bcbc)); m.cap2d(p.ring, y0, false);
  for (const e of p.edges) { m.skin(arcade ? { kind: 1, layer: WALL.ashlar, col: 0xcfc8b8 } : trimSkin(0xb9bcbc)); m.face([[e.x0, y0, e.z0], [e.x1, y0, e.z1], [e.x1, Y, e.z1], [e.x0, Y, e.z0]], e.nx, 0, e.nz); if (e.blind || e.skip || e.l < 2) continue;
    const n = Math.max(1, Math.round(e.l / (arcade ? 4.8 : 7))), h = arcade ? .34 : .1, at = (t: number, d: number): [number, number] => [e.x0 + (e.x1 - e.x0) * t + e.nx * d, e.z0 + (e.z1 - e.z0) * t + e.nz * d];
    for (let i = 0; i < n; i++) { const [x, z] = at((i + .5) / n, -h - .06), g = w.heightAt(x, z); if (arcade && w.surfaceAt(x, z) === SURF.asphalt) continue; m.box(x, z, e.nx, e.nz, h, h, g - .3, y0); if (arcade) { w.addCollider({ x, z, r: .42, y0: g, y1: y0, tag: 'pillar' }); m.box(x, z, e.nx, e.nz, h + .07, h + .07, g - .3, g + .5); m.box(x, z, e.nx, e.nz, h + .07, h + .07, y0 - .3, y0); } }
    if (arcade && e.l > 7) { const k = Math.min(6, Math.floor(e.l / 6.5)); for (let i = 0; i < k; i++) { const [x, z] = at((i + .5) / k, 0), u = signUv((p.seed + i * 5) % SIGNS.length), wd = Math.min(4.6, e.l / k - 1); m.skin({ kind: 3, layer: 0, col: 0xffffff }); m.sprite(x, z, e.nx, e.nz, wd, y0 + .28, y0 + .28 + wd * .094, .05, ...u); } }
  }
}
function openings(p: Plan, m: Mesh) {
  const Y = p.base, { b } = p; if (b.minHeight > .5) return; const e = p.edges[p.front];
  if (p.st === 'church') { for (const q of p.edges) { if (q.l < 3.4) continue; const n = Math.max(1, Math.round((q.l - 1) / 4.4)), h = Math.min(p.L.tall ? 12 : 6.5, p.eave * (p.L.tall ?? .55)), ww = Math.min(p.L.tall ? 2.6 : 1.9, h * .38, (q.l - .8) / n * .7), y = Y + Math.max(p.eave * .3, Math.max(q.g0, q.g1) + 1.1); if (y + h > Y + p.eave - .2 || h < 1.4) continue; m.skin({ kind: 2, layer: 0, win: p.win, col: p.col, seed: q.seed }); for (let i = 0; i < n; i++) { const t = (i + .5) / n; m.sprite(q.x0 + (q.x1 - q.x0) * t, q.z0 + (q.z1 - q.z0) * t, q.nx, q.nz, ww, y, y + h, .05); } } return; }
  if (!e || e.skip || e.blind || p.L.noDoor) return; const col = p.L.doorCol ?? DOORS[p.seed % DOORS.length];
  if (p.st === 'shed') { if (p.area < 14 || p.area > 200 || e.l < 2.4) return; const gw = Math.min(2.6, e.l - .4), n = Math.max(1, Math.min(6, Math.floor(e.l / 3.1))); m.skin({ kind: 2, layer: 0, win: W.garage, col: p.seed & 1 ? 0xdedbd2 : shade(p.col, .8), seed: e.seed }); for (let i = 0; i < n; i++) { const t = (i + .5) / n, y = Y + e.g0 + (e.g1 - e.g0) * t; if (y + 2 > Y + p.eave) continue; m.sprite(e.x0 + (e.x1 - e.x0) * t, e.z0 + (e.z1 - e.z0) * t, e.nx, e.nz, gw, y, y + Math.min(2.2, p.eave - .25), .04); } return; }
  if (p.st === 'industrial') { m.skin({ kind: 2, layer: 0, win: W.garage, col: 0x8b9296, seed: e.seed }); const n = Math.min(5, Math.floor(e.l / 7)); for (let i = 0; i < n; i++) { const t = (i + .5) / n, y = Y + e.g0 + (e.g1 - e.g0) * t; if (y + 3.4 > Y + p.eave) continue; m.sprite(e.x0 + (e.x1 - e.x0) * t, e.z0 + (e.z1 - e.z0) * t, e.nx, e.nz, 3.6, y, y + Math.min(3.8, p.eave - .5), .05); } return; }
  if (e.shop) return; const c = doorCell(p, e); if (c < 0) return; const [x, z] = cellPos(e, c), y = doorY(p, e, c), big = p.st === 'office' || p.st === 'civic'; if (y + 2.3 > Y + p.eave) return; m.skin({ kind: 2, layer: 0, win: big ? W.entrance : W.door, col, seed: e.seed }); m.sprite(x, z, e.nx, e.nz, big ? 2.1 : p.st === 'wood' ? 1.25 : 1.35, y, y + (big ? 2.75 : p.st === 'wood' ? 2.3 : 2.6), .06);
}
const doorCell = (p: Plan, e: Edge) => e.n < 1 ? -1 : e.n < 3 ? 0 : p.seed % 3 ? e.n >> 1 : p.seed % e.n;
const doorY = (p: Plan, e: Edge, c: number) => { const t = 1 - (MG + (c + .5) * e.cw) / e.l, g = e.g0 + (e.g1 - e.g0) * t; return p.base + g + (p.st === 'wood' ? .36 : .12); };

/** Trimmings for buildings near the camera. */
export function detail(p: Plan, m: Mesh, w: World) {
  const Y = p.base, ye = Y + p.eave, o = p.over; if (p.st === 'canopy' || p.st === 'arcade') return; const white = p.st === 'wood' || p.st === 'shed' ? WHITE : p.trim;
  if (p.roof === 'gabled' && p.rects) { m.skin({ kind: 1, layer: WALL.clap, col: white });
    for (const q of p.rects) { const k = q.ridge / q.w, y = ye - o * k + .05, yr = ye + q.ridge + .05, v = o * .8, l1 = q.l + (q.open[0] ? v : 0), l0 = -q.l - (q.open[1] ? v : 0), D = .2;
      for (const s of [1, -1]) { const nx = -q.az * s, nz = q.ax * s, t = s * (q.w + o); m.face([roofPoint(q, l0, t, y - D), roofPoint(q, l1, t, y - D), roofPoint(q, l1, t, y), roofPoint(q, l0, t, y)], nx, 0, nz); m.face([roofPoint(q, l0, t, y - D), roofPoint(q, l1, t, y - D), roofPoint(q, l1, s * (q.w - .02), y - D), roofPoint(q, l0, s * (q.w - .02), y - D)], 0, -1, 0); }
      for (const e of [1, -1]) if (q.open[e > 0 ? 0 : 1]) { const a = e * (q.l + v), a2 = e * (q.l - .02); for (const s of [1, -1]) { const t = s * (q.w + o); m.face([roofPoint(q, a, t, y - D), roofPoint(q, a, 0, yr - D), roofPoint(q, a, 0, yr), roofPoint(q, a, t, y)], q.ax * e, 0, q.az * e); m.face([roofPoint(q, a, t, y - D), roofPoint(q, a, 0, yr - D), roofPoint(q, a2, 0, yr - D), roofPoint(q, a2, t, y - D)], 0, -1, 0); } } } }
  else if (p.roof === 'hipped' || p.roof === 'mansard') { const out = shrink(p.ring, -o, () => {}); m.skin(trimSkin(shade(white, .95))); if (out.length === p.ring.length) for (let i = 0; i < out.length; i += 2) { const j = (i + 2) % out.length; m.face([[out[i], ye - .3, out[i + 1]], [out[j], ye - .3, out[j + 1]], [p.ring[j], ye - .3, p.ring[j + 1]], [p.ring[i], ye - .3, p.ring[i + 1]]], 0, -1, 0); }
    if (p.st === 'townhouse' || p.st === 'civic') { m.skin(trimSkin(p.trim)); for (const e of p.edges) if (!e.skip && !e.blind && !e.hole && e.l > 2) { const n = Math.min(40, Math.round(e.l / .6)); for (let i = 0; i < n; i++) { const t = (i + .5) / n; bracket(m, e.x0 + (e.x1 - e.x0) * t, e.z0 + (e.z1 - e.z0) * t, e.nx, e.nz, ye - .3, .11, .3, .22); } } } }
  const r = rng(p.b.id + 77);
  for (const e of p.edges) {
    if (e.skip || e.blind || e.hole) continue; const tx = e.nz, tz = -e.nx;
    // downpipe at one corner
    if (p.st !== 'shed' && p.st !== 'church' && e.l > 4 && p.b.minHeight < .5 && e.g0 < p.eave - 2 && r() < .6) { m.skin({ kind: 1, layer: WALL.seam, col: p.st === 'wood' ? 0xd9d7cf : 0x5b6063 }); const s = .3, x = e.x0 + (e.x1 - e.x0) * s / e.l + e.nx * .09, z = e.z0 + (e.z1 - e.z0) * s / e.l + e.nz * .09; m.box(x, z, tx, tz, .05, .05, Y + e.g0, ye - .1); }
    if (e.shop) shopFront(p, m, e, r); if (p.win === W.balcony && e.n >= 2 && Math.max(e.g0, e.g1) < p.gfH && p.nf > 1 && (e.seed & 3) !== 0) balconies(p, m, e);
  }
  const e = p.edges[p.front]; if (e && !e.skip && !e.blind && !e.shop && p.b.minHeight < .5 && (p.st === 'wood' || p.st === 'townhouse' || p.st === 'civic') && !p.L.noDoor) { const c = doorCell(p, e); if (c >= 0 && doorY(p, e, c) + 2.3 < ye) { const [x, z] = cellPos(e, c), y = doorY(p, e, c), n = p.st === 'wood' ? 2 : 1, tx = e.nz, tz = -e.nx; m.skin({ kind: 1, layer: WALL.concrete, col: 0x9a9892 }); for (let i = 0; i < n; i++) m.box(x + e.nx * (.3 + i * .16), z + e.nz * (.3 + i * .16), tx, tz, .85, .3 + i * .16, y - .9, y - .01 - i * .17);
    if (p.st === 'wood' && p.seed % 5 < 3) { const yc = y + 2.42, P = (t: number, d: number, yy: number): V3 => [x + tx * t + e.nx * d, yy, z + tz * t + e.nz * d]; m.skin({ kind: 1, layer: p.roofLayer, col: p.roofCol }); for (const s of [1, -1]) m.face([P(s * .95, 0, yc), P(s * .95, .95, yc), P(0, .95, yc + .5), P(0, 0, yc + .5)], tx * s * .1, 1, tz * s * .1); m.skin(trimSkin(WHITE)); m.face([P(-.95, .95, yc), P(.95, .95, yc), P(0, .95, yc + .5)], e.nx, 0, e.nz); m.face([P(-.95, 0, yc), P(.95, 0, yc), P(.95, .95, yc), P(-.95, .95, yc)], 0, -1, 0); for (const s of [1, -1]) bracket(m, x + tx * s * .8, z + tz * s * .8, e.nx, e.nz, yc, .06, .7, .6); } } }
}
/** Small triangular support under eaves, canopies and balconies. */
function bracket(m: Mesh, x: number, z: number, nx: number, nz: number, y: number, w: number, d: number, h: number) { const tx = nz, tz = -nx, P = (t: number, k: number, yy: number): V3 => [x + tx * t * w / 2 + nx * k, yy, z + tz * t * w / 2 + nz * k]; for (const s of [1, -1]) m.face([P(s, 0, y), P(s, d, y), P(s, 0, y - h)], tx * s, 0, tz * s); m.face([P(-1, d, y), P(1, d, y), P(1, 0, y - h), P(-1, 0, y - h)], nx, -1, nz); }
function balconies(p: Plan, m: Mesh, e: Edge) {
  const style = p.seed % 3, front = style === 0 ? shade(p.col, .8) : style === 1 ? 0xc9ced0 : 0xa9552f + (p.seed % 2) * 0x102030, tx = e.nz, tz = -e.nx;
  for (let c = 0; c < e.n; c += 2) for (let f = 1; f < p.nf; f++) { const [x, z] = cellPos(e, c), y = p.base + p.gfH + (f - 1) * p.fh + .02, hw = Math.min(e.cw * .5 + .25, 1.9), D = 1.35, q: [number, number] = [x + e.nx * D / 2, z + e.nz * D / 2]; m.skin({ kind: 1, layer: WALL.concrete, col: 0xb9b7b0 }); m.box(q[0], q[1], tx, tz, hw, D / 2, y - .16, y, true); m.skin({ kind: 1, layer: style === 1 ? WALL.seam : WALL.vert, col: front }); const P = (t: number, d: number, yy: number): V3 => [x + tx * t * hw + e.nx * d, yy, z + tz * t * hw + e.nz * d]; for (const k of [1, -1]) { m.face([P(-1, D, y - .1), P(1, D, y - .1), P(1, D, y + 1), P(-1, D, y + 1)], e.nx * k, 0, e.nz * k); for (const s of [1, -1]) m.face([P(s, .02, y - .1), P(s, D, y - .1), P(s, D, y + 1), P(s, .02, y + 1)], tx * s * k, 0, tz * s * k); } }
}
function shopFront(p: Plan, m: Mesh, e: Edge, r: () => number) {
  const tx = e.nz, tz = -e.nx, g = p.base + Math.max(e.g0, e.g1), y = Math.max(p.base + p.gfH - .52, g + 2.7), n = e.n >> 1; m.skin(trimSkin(p.trim)); const mx = (e.x0 + e.x1) / 2, mz = (e.z0 + e.z1) / 2; m.box(mx + e.nx * .12, mz + e.nz * .12, tx, tz, e.l / 2, .12, p.base + p.gfH - .1, p.base + p.gfH + .12, true);
  for (let i = 0; i < n; i += 1 + (r() < .4 ? 1 : 0)) { if (r() < .12) continue; const [x, z] = cellPos(e, i * 2, 2), k = r() * SIGNS.length | 0, wd = Math.min(e.cw * 1.8, 4.4), u = signUv(k); m.skin({ kind: 3, layer: 0, col: 0xffffff }); m.sprite(x, z, e.nx, e.nz, wd, p.base + p.gfH - .14 - wd / 9, p.base + p.gfH - .14, .08, u[0], u[1], u[2], u[3]);
    if (r() < .28) { const a = Math.min(e.cw * .95, 2.2), c = [0x7a2b22, 0x1f3a33, 0x27364f, 0xb98a2e, 0xd9d4c4][r() * 5 | 0], P = (t: number, d: number, yy: number): V3 => [x + tx * t * a + e.nx * d, yy, z + tz * t * a + e.nz * d]; m.skin({ kind: 1, layer: WALL.vert, col: c }); const y1 = y - .1, y0 = y - .62; for (const s of [1, -1]) m.face([P(-1, .1, y1), P(1, .1, y1), P(1, 1.15, y0), P(-1, 1.15, y0)], e.nx * s, s, e.nz * s); m.face([P(-1, 1.15, y0), P(1, 1.15, y0), P(1, 1.15, y0 - .2), P(-1, 1.15, y0 - .2)], e.nx, 0, e.nz); }
    if (r() < .3) { const q = cellPos(e, i * 2 + 1.6, 0), v = signUv(k, true), h = y + .5; m.skin({ kind: 3, layer: 0, col: 0xffffff }); const bx = q[0] + e.nx * .55, bz = q[1] + e.nz * .55; for (const s of [1, -1]) m.sprite(bx, bz, tx * s, tz * s, .8, h, h + .8, .03, v[0], v[1], v[2], v[3]); m.skin(trimSkin(0x2b2b2b)); m.box(q[0] + e.nx * .48, q[1] + e.nz * .48, e.nx, e.nz, .48, .02, h + .82, h + .86); } }
}
void WIN;
