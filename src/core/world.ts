/** Static world queries: terrain height, water, surfaces, building collision, bridge decks and tunnels. Pure data, no rendering. */
import { loadBin, loadJson } from './data.ts';

export const HALF = 4096, STEP = 4, N = 2049;
export const SURF = { water: 0, asphalt: 1, cobble: 2, paved: 3, gravel: 4, dirt: 5, grass: 6, garden: 7, pitch: 8, forest: 9, rock: 10, sand: 11, ballast: 12, scrub: 13, deck: 14, wetland: 15 } as const;
export const STYLES = ['wood', 'townhouse', 'brick', 'apartment', 'office', 'industrial', 'shed', 'church', 'bryggen', 'civic', 'canopy'] as const;
export const ROOFS = ['auto', 'flat', 'gabled', 'hipped', 'pyramidal', 'dome', 'skillion', 'gambrel', 'mansard', 'onion', 'round'] as const;
export interface Building {
  id: number; style: number; roof: number; floors: number; height: number;   // height = above ground ref to roof top
  minHeight: number; base: number; bottom: number;                            // base = ground reference y, bottom = lowest footprint y - 0.6
  roofHeight: number; color: number; roofColor: number; name: string;         // colours -1 = unknown
  rings: Float32Array[];                                                      // [outer, ...holes], xz pairs, not closed
  minX: number; minZ: number; maxX: number; maxZ: number;
  /** Set by the landmark builder to skip the generic mesh (collision stays). */
  hidden?: boolean;
}
export interface Area { k: string; n: string; s: string; r: number[][] }
export interface Prop { k: string; x: number; y: number; z: number; n?: string; d?: number; [k: string]: any }
export interface Lake { n: string; y: number; r: number[][] }
export interface Collider { x: number; z: number; r: number; y0: number; y1: number; /** half extents + rotation make it a box */ hx?: number; hz?: number; rot?: number; tag?: string; data?: any }
export interface Ground { y: number; nx: number; ny: number; nz: number; surface: number; water: boolean; deck: 'bridge' | 'tunnel' | null }
export interface Hit { x: number; z: number; nx: number; nz: number; hit: boolean; building: number; collider: Collider | null }

const CELL = 16, GN = (2 * HALF) / CELL;
const cellOf = (v: number) => Math.max(0, Math.min(GN - 1, Math.floor((v + HALF) / CELL)));

export function decodeTerrain(buf: ArrayBuffer): Float32Array {
  const b = new Uint8Array(buf), n2 = N * N, h = new Float32Array(n2);
  for (let i = 0, k = 0; i < N; i++) { let a = 0; for (let j = 0; j < N; j++, k++) { a += (b[k] | b[k + n2] << 8) << 16 >> 16; h[k] = a * 0.02; } }
  return h;
}
export function decodeBuildings(buf: ArrayBuffer, names: string[]): Building[] {
  const v = new DataView(buf), n = v.getUint32(0, true), out: Building[] = []; let o = 4;
  for (let i = 0; i < n; i++) {
    const style = v.getUint8(o), roof = v.getUint8(o + 1), floors = v.getUint8(o + 2), nr = v.getUint8(o + 3); o += 4; const f = (k: number) => v.getFloat32(o + k * 4, true);
    const b: Building = { id: i, style, roof, floors, height: f(0), minHeight: f(1), base: f(2), bottom: f(3), roofHeight: f(4), color: v.getInt32(o + 24, true), roofColor: v.getInt32(o + 28, true), name: names[v.getInt32(o + 32, true)] ?? '', rings: [], minX: 1e9, minZ: 1e9, maxX: -1e9, maxZ: -1e9 };
    o += 36;
    for (let r = 0; r < nr; r++) { const m = v.getUint32(o, true); o += 4; const a = new Float32Array(m * 2); for (let k = 0; k < m * 2; k++) a[k] = v.getFloat32(o + k * 4, true); o += m * 8; b.rings.push(a); }
    const a = b.rings[0]; for (let k = 0; k < a.length; k += 2) { b.minX = Math.min(b.minX, a[k]); b.maxX = Math.max(b.maxX, a[k]); b.minZ = Math.min(b.minZ, a[k + 1]); b.maxZ = Math.max(b.maxZ, a[k + 1]); }
    out.push(b);
  }
  return out;
}
export interface TreeData { n: number; x: Float32Array; z: Float32Array; h: Float32Array; /** 1 broadleaf 2 spruce 3 birch 4 pine */ kind: Uint8Array; mapped: Uint8Array }
export function decodeTrees(buf: ArrayBuffer): TreeData {
  const n = new DataView(buf).getUint32(0, true), ux = new Uint16Array(buf.slice(4, 4 + 2 * n)), uz = new Uint16Array(buf.slice(4 + 2 * n, 4 + 4 * n)), h = new Uint8Array(buf, 4 + 4 * n, n), k = new Uint8Array(buf, 4 + 5 * n, n);
  return { n, x: Float32Array.from(ux, v => v / 8 - HALF), z: Float32Array.from(uz, v => v / 8 - HALF), h: Float32Array.from(h, v => v / 8), kind: Uint8Array.from(k, v => v & 127), mapped: Uint8Array.from(k, v => v >> 7) };
}

export class World {
  /** N*N heights, row = z, col = x. */
  heights!: Float32Array; sdf!: Uint8Array; surface!: Uint8Array;
  buildings: Building[] = []; areas: Area[] = []; props: Prop[] = []; lines: { k: string; p: number[] }[] = []; pois: { c: string; x: number; z: number; n?: string }[] = [];
  sea: number[][][] = []; lakes: Lake[] = [];
  /** Spots where no plants may grow (tunnel mouths). Filled by ground, read by env. */
  keepClear: { x: number; z: number; r: number }[] = [];
  private walls: (number[] | undefined)[] = new Array(GN * GN);       // flat [x0,z0,x1,z1,building] per wall
  private inside: (number[] | undefined)[] = new Array(GN * GN);      // building ids overlapping the cell
  private decks: (number[] | undefined)[] = new Array(GN * GN);       // [x0,y0,z0,x1,y1,z1,halfW,kind(1 bridge,2 tunnel),edge]
  private cols: (Set<Collider> | undefined)[] = new Array(GN * GN);

  async load() {
    const [t, s, sf, b, bm, ar, pr, li, po, wa] = await Promise.all([loadBin('terrain'), loadBin('watersdf'), loadBin('surface'), loadBin('buildings'), loadJson('buildings_meta'), loadJson('areas'), loadJson('props'), loadJson('lines'), loadJson('pois'), loadJson('water')]);
    this.heights = decodeTerrain(t); this.sdf = new Uint8Array(s); this.surface = new Uint8Array(sf); this.areas = ar; this.props = pr; this.lines = li; this.pois = po; this.sea = wa.sea; this.lakes = wa.lakes;
    this.setBuildings(decodeBuildings(b, bm.names));
  }
  setBuildings(bs: Building[]) {
    this.buildings = bs; for (const b of bs) if (b.name === 'Bygarasjen') b.minHeight = Math.max(b.minHeight, 5.2);   // car park on pillars: buses and Bybanen run underneath
    for (const b of bs) {
      for (let cz = cellOf(b.minZ); cz <= cellOf(b.maxZ); cz++) for (let cx = cellOf(b.minX); cx <= cellOf(b.maxX); cx++) (this.inside[cz * GN + cx] ??= []).push(b.id);
      for (const r of b.rings) for (let i = 0, n = r.length; i < n; i += 2) {
        const x0 = r[i], z0 = r[i + 1], x1 = r[(i + 2) % n], z1 = r[(i + 3) % n];
        for (let cz = cellOf(Math.min(z0, z1) - 1); cz <= cellOf(Math.max(z0, z1) + 1); cz++) for (let cx = cellOf(Math.min(x0, x1) - 1); cx <= cellOf(Math.max(x0, x1) + 1); cx++) (this.walls[cz * GN + cx] ??= []).push(x0, z0, x1, z1, b.id);
      }
    }
  }
  /** pts = [x,y,z,...]; used for road and rail bridges/tunnels. */
  addDeck(pts: ArrayLike<number>, halfW: number, kind: 1 | 2, edge = -1) {
    for (let i = 0; i + 5 < pts.length; i += 3) {
      const [x0, y0, z0, x1, y1, z1] = [pts[i], pts[i + 1], pts[i + 2], pts[i + 3], pts[i + 4], pts[i + 5]], m = halfW + 1;
      for (let cz = cellOf(Math.min(z0, z1) - m); cz <= cellOf(Math.max(z0, z1) + m); cz++) for (let cx = cellOf(Math.min(x0, x1) - m); cx <= cellOf(Math.max(x0, x1) + m); cx++) (this.decks[cz * GN + cx] ??= []).push(x0, y0, z0, x1, y1, z1, halfW, kind, edge);
    }
  }
  addCollider(c: Collider): Collider { const r = c.hx ? Math.hypot(c.hx, c.hz!) : c.r; for (let cz = cellOf(c.z - r - 1); cz <= cellOf(c.z + r + 1); cz++) for (let cx = cellOf(c.x - r - 1); cx <= cellOf(c.x + r + 1); cx++) (this.cols[cz * GN + cx] ??= new Set()).add(c); return c; }
  removeCollider(c: Collider) { const r = c.hx ? Math.hypot(c.hx, c.hz!) : c.r; for (let cz = cellOf(c.z - r - 1); cz <= cellOf(c.z + r + 1); cz++) for (let cx = cellOf(c.x - r - 1); cx <= cellOf(c.x + r + 1); cx++) this.cols[cz * GN + cx]?.delete(c); }

  /** Terrain height, identical to the rendered triangles at full resolution (cells split along the (0,0)-(1,1) diagonal). */
  heightAt(x: number, z: number): number {
    const gx = Math.max(0, Math.min(N - 1.001, (x + HALF) / STEP)), gz = Math.max(0, Math.min(N - 1.001, (z + HALF) / STEP)), ix = gx | 0, iz = gz | 0, fx = gx - ix, fz = gz - iz, k = iz * N + ix, H = this.heights;
    const a = H[k], b = H[k + 1], c = H[k + N], d = H[k + N + 1];
    return fx > fz ? a + (b - a) * fx + (d - b) * fz : a + (d - c) * fx + (c - a) * fz;
  }
  normalAt(x: number, z: number, out = { x: 0, y: 1, z: 0 }) {
    const e = 1.5, dx = (this.heightAt(x + e, z) - this.heightAt(x - e, z)) / (2 * e), dz = (this.heightAt(x, z + e) - this.heightAt(x, z - e)) / (2 * e), l = 1 / Math.hypot(dx, 1, dz);
    out.x = -dx * l; out.y = l; out.z = -dz * l; return out;
  }
  /** Signed distance to the shoreline in metres (clamped to about +-32), positive on land. */
  shore(x: number, z: number): number {
    const gx = Math.max(0, Math.min(4094.999, (x + HALF) / 2 - .5)), gz = Math.max(0, Math.min(4094.999, (z + HALF) / 2 - .5)), ix = gx | 0, iz = gz | 0, fx = gx - ix, fz = gz - iz, k = iz * 4096 + ix, S = this.sdf;
    return ((S[k] * (1 - fx) + S[k + 1] * fx) * (1 - fz) + (S[k + 4096] * (1 - fx) + S[k + 4097] * fx) * fz - 128) / 4;
  }
  isWater(x: number, z: number) { return this.shore(x, z) < 0; }
  /** Calm water level at a point known to be water: 0 for the sea, else the lake's own level. */
  waterLevel(x: number, z: number): number { for (const l of this.lakes) if (pointInRing(l.r[0], x, z)) return l.y; const h = this.heightAt(x, z); return h > 6.5 ? h - .3 : 0; }      // just outside a simplified lake outline
  /** SURF.* code of the ground raster (2 m cells). */
  surfaceAt(x: number, z: number): number { const ix = Math.max(0, Math.min(4095, (x + HALF) / 2 | 0)), iz = Math.max(0, Math.min(4095, (z + HALF) / 2 | 0)); return this.surface[iz * 4096 + ix]; }

  /**
   * Walkable/drivable ground below yHint (pass the object's current y; omit for "topmost").
   * Handles bridge decks and tunnels; over open water returns water:true with y = water level.
   */
  groundAt(x: number, z: number, yHint = Infinity, out: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1, water: false, deck: null }): Ground {
    const reach = yHint + 1.2, water = this.isWater(x, z), ty = water ? this.waterLevel(x, z) : this.heightAt(x, z);
    let best = ty, kind = 0, slope = 0, dx = 0, dz = 0, near = Infinity; if (ty > reach) best = -Infinity; const D = this.decks[cellOf(z) * GN + cellOf(x)];
    if (D) for (let i = 0; i < D.length; i += 9) {
      const x0 = D[i], z0 = D[i + 2], ex = D[i + 3] - x0, ez = D[i + 5] - z0, L2 = ex * ex + ez * ez || 1e-6, t = ((x - x0) * ex + (z - z0) * ez) / L2; if (t < -.02 || t > 1.02) continue;
      const d = Math.abs((x - x0) * ez - (z - z0) * ex) / Math.sqrt(L2); if (d > D[i + 6]) continue; const y = D[i + 1] + (D[i + 4] - D[i + 1]) * Math.max(0, Math.min(1, t)); if (y > reach) continue;
      const off = Math.abs(y - yHint), fit = Math.abs(y - yHint + .4) + 3 * d / D[i + 6];      // callers ask from ~0.4 m above their floor; where lanes merge, the lane you are centred on wins
      if (D[i + 7] === 2 ? fit < near && ty > y - .3 && (ty - y < 1.4 || off <= Math.abs(ty - yHint) + .02) : kind === 2 ? fit < near : y > best) { best = y; kind = D[i + 7]; const L = Math.sqrt(L2); slope = (D[i + 4] - D[i + 1]) / L; dx = ex / L; dz = ez / L; near = fit; }
    }
    if (best === -Infinity) best = ty;
    out.y = best; out.water = water && !kind; out.deck = kind === 1 ? 'bridge' : kind === 2 ? 'tunnel' : null;
    if (kind) { const l = 1 / Math.hypot(1, slope); out.nx = -slope * dx * l; out.ny = l; out.nz = -slope * dz * l; out.surface = SURF.asphalt; }
    else if (water) { out.nx = out.nz = 0; out.ny = 1; out.surface = SURF.water; }
    else { const n = this.normalAt(x, z); out.nx = n.x; out.ny = n.y; out.nz = n.z; out.surface = this.surfaceAt(x, z) || SURF.paved; }
    return out;
  }
  /** True when the point is on a bridge or tunnel deck at about height y. */
  onDeck(x: number, z: number, y: number): boolean {
    const D = this.decks[cellOf(z) * GN + cellOf(x)]; if (!D) return false;
    for (let i = 0; i < D.length; i += 9) { const ex = D[i + 3] - D[i], ez = D[i + 5] - D[i + 2], L2 = ex * ex + ez * ez || 1e-6, t = ((x - D[i]) * ex + (z - D[i + 2]) * ez) / L2; if (t < -.02 || t > 1.02 || Math.abs((x - D[i]) * ez - (z - D[i + 2]) * ex) / Math.sqrt(L2) > D[i + 6]) continue; if (Math.abs(D[i + 1] + (D[i + 4] - D[i + 1]) * t - y) < 1.1) return true; }
    return false;
  }
  /** Push a vertical capsule (radius r, feet y, height h) out of buildings and colliders. Returns the corrected position. */
  collide(x: number, z: number, r: number, y = 0, h = 1.8, out: Hit = { x: 0, z: 0, nx: 0, nz: 0, hit: false, building: -1, collider: null }): Hit {
    out.hit = false; out.building = -1; out.collider = null; out.nx = out.nz = 0;
    for (let pass = 0; pass < 3; pass++) {
      const k = cellOf(z) * GN + cellOf(x), W = this.walls[k]; if (W && this.onDeck(x, z, y)) break;      // footprints overlap some portals and spans
      let bd = r, px = 0, pz = 0, bi = -1;
      const ins = this.buildingAt(x, z, y, h); if (ins >= 0) bd = 1e9;
      if (W) for (let i = 0; i < W.length; i += 5) {
        if (ins >= 0 && W[i + 4] !== ins) continue; const b = this.buildings[W[i + 4]]; if (y > b.base + b.height - .3 || y + h < b.base + b.minHeight) continue;
        const x0 = W[i], z0 = W[i + 1], ex = W[i + 2] - x0, ez = W[i + 3] - z0, t = Math.max(0, Math.min(1, ((x - x0) * ex + (z - z0) * ez) / (ex * ex + ez * ez || 1e-9))), qx = x0 + ex * t, qz = z0 + ez * t, d = Math.hypot(x - qx, z - qz);
        if (d < bd) { bd = d; px = qx; pz = qz; bi = W[i + 4]; }
      }
      if (bi < 0) break;
      let nx = x - px, nz = z - pz, l = Math.hypot(nx, nz); if (l < 1e-5) { nx = 1; nz = 0; l = 1; } nx /= l; nz /= l; if (ins >= 0) { nx = -nx; nz = -nz; }
      x = px + nx * (r + .01); z = pz + nz * (r + .01); out.hit = true; out.nx = nx; out.nz = nz; out.building = bi;
    }
    const C = this.cols[cellOf(z) * GN + cellOf(x)];
    if (C) for (const c of C) {
      if (y > c.y1 || y + h < c.y0) continue;
      if (c.hx) {
        const co = Math.cos(c.rot ?? 0), si = Math.sin(c.rot ?? 0), dx = x - c.x, dz = z - c.z, lx = dx * co + dz * si, lz = -dx * si + dz * co, qx = Math.max(-c.hx, Math.min(c.hx, lx)), qz = Math.max(-c.hz!, Math.min(c.hz!, lz)); let ox = lx - qx, oz = lz - qz, d = Math.hypot(ox, oz);
        if (d >= r) continue; if (d < 1e-5) { const ax = c.hx - Math.abs(lx), az = c.hz! - Math.abs(lz); if (ax < az) { ox = Math.sign(lx) || 1; oz = 0; d = -ax; } else { ox = 0; oz = Math.sign(lz) || 1; d = -az; } } else { ox /= d; oz /= d; }
        const nx = ox * co - oz * si, nz = ox * si + oz * co; x += nx * (r - d + .01); z += nz * (r - d + .01); out.nx = nx; out.nz = nz;
      } else { const dx = x - c.x, dz = z - c.z, d = Math.hypot(dx, dz), R = r + c.r; if (d >= R) continue; out.nx = d > 1e-5 ? dx / d : 1; out.nz = d > 1e-5 ? dz / d : 0; x = c.x + out.nx * (R + .01); z = c.z + out.nz * (R + .01); }
      out.hit = true; out.collider = c;
    }
    out.x = x; out.z = z; return out;
  }
  /** Id of the building containing the point (respecting vertical extent when y is given), or -1. */
  buildingAt(x: number, z: number, y?: number, h = 0): number {
    const L = this.inside[cellOf(z) * GN + cellOf(x)]; if (!L) return -1;
    for (const i of L) { const b = this.buildings[i]; if (x < b.minX || x > b.maxX || z < b.minZ || z > b.maxZ) continue; if (y !== undefined && (y > b.base + b.height - .3 || y + h < b.base + b.minHeight)) continue; if (!pointInRing(b.rings[0], x, z)) continue; let hole = false; for (let k = 1; k < b.rings.length; k++) if (pointInRing(b.rings[k], x, z)) hole = true; if (!hole) return i; }
    return -1;
  }
  buildingsNear(x: number, z: number, r: number): Building[] { const s = new Set<number>(); for (let cz = cellOf(z - r); cz <= cellOf(z + r); cz++) for (let cx = cellOf(x - r); cx <= cellOf(x + r); cx++) for (const i of this.inside[cz * GN + cx] ?? []) s.add(i); return [...s].map(i => this.buildings[i]); }
  /** First hit fraction 0..1 of a 3D segment against terrain and building walls (1 = clear). For cameras, line of sight, bullets. */
  ray(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): number {
    const dx = x1 - x0, dy = y1 - y0, dz = z1 - z0, L = Math.hypot(dx, dz), n = Math.max(1, Math.ceil(L / (CELL * .5))); let best = 1, last = -1;
    for (let s = 0; s <= n; s++) {
      const t = s / n, k = cellOf(z0 + dz * t) * GN + cellOf(x0 + dx * t); if (k === last) continue; last = k; const W = this.walls[k];
      if (W) for (let i = 0; i < W.length; i += 5) { const ex = W[i + 2] - W[i], ez = W[i + 3] - W[i + 1], den = dx * ez - dz * ex; if (Math.abs(den) < 1e-9) continue; const u = ((W[i] - x0) * ez - (W[i + 1] - z0) * ex) / den, v = ((W[i] - x0) * dz - (W[i + 1] - z0) * dx) / den; if (u <= 0 || u >= best || v < 0 || v > 1) continue; const b = this.buildings[W[i + 4]], y = y0 + dy * u; if (y < b.base + b.height && y > b.base + b.minHeight) best = u; }
      if (best < t) break;
    }
    const m = Math.max(2, Math.ceil(L / 3)); for (let s = 1; s <= m; s++) { const t = s / m; if (t > best) break; if (y0 + dy * t < this.heightAt(x0 + dx * t, z0 + dz * t) && !this.isWater(x0 + dx * t, z0 + dz * t)) { best = Math.min(best, (s - 1) / m + .3 / m); break; } }
    return best;
  }
}
export function pointInRing(r: ArrayLike<number>, x: number, z: number): boolean { let c = false; for (let i = 0, n = r.length, j = n - 2; i < n; j = i, i += 2) { const zi = r[i + 1], zj = r[j + 1]; if (zi > z !== zj > z && x < (r[j] - r[i]) * (z - zi) / (zj - zi) + r[i]) c = !c; } return c; }
