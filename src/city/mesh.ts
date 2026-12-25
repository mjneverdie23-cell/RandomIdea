/** Growable vertex buffer in the facade material's layout (see material.ts). All faces are flat-shaded with their own vertices. */
import * as THREE from 'three';
export type V3 = [number, number, number];
/** What a face looks like. layer/win index the texture arrays; see config.ts. */
export interface Skin { col: number; kind?: 0 | 1 | 2 | 3; layer: number; win?: number; gf?: number; seed?: number; cw?: number; fh?: number; n?: number; floors?: number; gfH?: number }

export class Mesh {
  nv = 0; ni = 0; private cap = 4096; private icap = 8192;
  pos = new Float32Array(this.cap * 3); nor = new Int8Array(this.cap * 4); uv = new Float32Array(this.cap * 3); att = new Uint8Array(this.cap * 12); idx = new Uint32Array(this.icap);
  private c = new Uint8Array(12);
  reset() { this.nv = this.ni = 0; }
  private grow(v: number, i: number) {
    if (this.nv + v > this.cap) { while (this.nv + v > this.cap) this.cap *= 2; const g = <T extends Float32Array | Int8Array | Uint8Array>(a: T, k: number): T => { const b = new (a.constructor as any)(this.cap * k); b.set(a); return b; }; this.pos = g(this.pos, 3); this.nor = g(this.nor, 4); this.uv = g(this.uv, 3); this.att = g(this.att, 12); }
    if (this.ni + i > this.icap) { while (this.ni + i > this.icap) this.icap *= 2; const b = new Uint32Array(this.icap); b.set(this.idx); this.idx = b; }
  }
  /** Select the skin for the following vertices. */
  skin(s: Skin) {
    const c = this.c; c[0] = s.col >> 16 & 255; c[1] = s.col >> 8 & 255; c[2] = s.col & 255; c[3] = Math.min(255, Math.round((s.gfH ?? 0) * 40));
    c[4] = (s.kind ?? 1) * 16 + s.layer; c[5] = s.win ?? 0; c[6] = s.gf ?? 0; c[7] = s.seed ?? 0;
    c[8] = Math.min(255, Math.round((s.cw ?? 1) * 32)); c[9] = Math.min(255, Math.round((s.fh ?? 3) * 50)); c[10] = Math.min(255, s.n ?? 0); c[11] = Math.min(255, s.floors ?? 0);
  }
  vert(x: number, y: number, z: number, nx: number, ny: number, nz: number, u: number, v: number, g = 0): number {
    if (this.nv + 1 > this.cap) this.grow(1, 0); const i = this.nv++; let k = i * 3; this.pos[k] = x; this.pos[k + 1] = y; this.pos[k + 2] = z; this.uv[k] = u; this.uv[k + 1] = v; this.uv[k + 2] = g; k = i * 4; this.nor[k] = nx * 127; this.nor[k + 1] = ny * 127; this.nor[k + 2] = nz * 127; this.att.set(this.c, i * 12); return i;
  }
  tri(a: number, b: number, c: number) { if (this.ni + 3 > this.icap) this.grow(0, 3); this.idx[this.ni++] = a; this.idx[this.ni++] = b; this.idx[this.ni++] = c; }
  /** Convex planar polygon, any winding; faces the side of `out`. Texture runs in metres along the slope. */
  face(p: V3[], ox: number, oy: number, oz: number) {
    let nx = 0, ny = 0, nz = 0; const n = p.length;
    for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1]); }
    const l = Math.hypot(nx, ny, nz); if (l < 1e-5) return; nx /= l; ny /= l; nz /= l; const flip = nx * ox + ny * oy + nz * oz < 0; if (flip) { nx = -nx; ny = -ny; nz = -nz; }
    let tx = nz, tz = -nx; const h = Math.hypot(tx, tz); if (Math.abs(ny) > .995) { tx = 1; tz = 0; } else { tx /= h; tz /= h; }
    const bx = ny * tz, by = nz * tx - nx * tz, bz = -ny * tx, s = this.nv;
    for (const q of p) this.vert(q[0], q[1], q[2], nx, ny, nz, q[0] * tx + q[2] * tz, q[0] * bx + q[1] * by + q[2] * bz);
    for (let i = 1; i + 1 < n; i++) flip ? this.tri(s, s + i + 1, s + i) : this.tri(s, s + i, s + i + 1);
  }
  /** Horizontal polygon with holes, triangulated. */
  cap2d(ring: ArrayLike<number>, y: number, up: boolean, holes: ArrayLike<number>[] = []) {
    const v2 = (r: ArrayLike<number>) => { const o: THREE.Vector2[] = []; for (let i = 0; i < r.length; i += 2) o.push(new THREE.Vector2(r[i], r[i + 1])); return o; };
    const c = v2(ring), hs = holes.map(v2), t = THREE.ShapeUtils.triangulateShape(c, hs), s = this.nv, ny = up ? 1 : -1;
    for (const q of [c, ...hs].flat()) this.vert(q.x, y, q.y, 0, ny, 0, q.x, up ? -q.y : q.y);
    for (const [a, b, d] of t) { const A = this.pos, i = (s + a) * 3, j = (s + b) * 3, k = (s + d) * 3, cr = (A[j] - A[i]) * (A[k + 2] - A[i + 2]) - (A[j + 2] - A[i + 2]) * (A[k] - A[i]); cr < 0 === up ? this.tri(s + a, s + b, s + d) : this.tri(s + a, s + d, s + b); }
  }
  /** Upright box: centre, half sizes along (ax,az) and across, y range. Bottom face optional. */
  box(x: number, z: number, ax: number, az: number, hl: number, hw: number, y0: number, y1: number, bottom = false) {
    const bx = -az, bz = ax, P = (i: number, j: number, y: number): V3 => [x + ax * hl * i + bx * hw * j, y, z + az * hl * i + bz * hw * j];
    this.face([P(1, -1, y0), P(1, 1, y0), P(1, 1, y1), P(1, -1, y1)], ax, 0, az); this.face([P(-1, -1, y0), P(-1, 1, y0), P(-1, 1, y1), P(-1, -1, y1)], -ax, 0, -az);
    this.face([P(-1, 1, y0), P(1, 1, y0), P(1, 1, y1), P(-1, 1, y1)], bx, 0, bz); this.face([P(-1, -1, y0), P(1, -1, y0), P(1, -1, y1), P(-1, -1, y1)], -bx, 0, -bz);
    this.face([P(-1, -1, y1), P(1, -1, y1), P(1, 1, y1), P(-1, 1, y1)], 0, 1, 0); if (bottom) this.face([P(-1, -1, y0), P(1, -1, y0), P(1, 1, y0), P(-1, 1, y0)], 0, -1, 0);
  }
  /** Upright textured rectangle (window, door, sign): centre x,z, facing (nx,nz), pushed out by d. uv rect defaults to the whole layer. */
  sprite(x: number, z: number, nx: number, nz: number, w: number, y0: number, y1: number, d = .04, u0 = 0, v0 = 0, u1 = 1, v1 = 1) {
    const tx = nz, tz = -nx, a = w / 2; x += nx * d; z += nz * d; const s = this.nv;
    this.vert(x - tx * a, y0, z - tz * a, nx, 0, nz, u0, v0, w); this.vert(x + tx * a, y0, z + tz * a, nx, 0, nz, u1, v0, w); this.vert(x + tx * a, y1, z + tz * a, nx, 0, nz, u1, v1, w); this.vert(x - tx * a, y1, z - tz * a, nx, 0, nz, u0, v1, w); this.tri(s, s + 1, s + 2); this.tri(s, s + 2, s + 3);
  }
  /** Tapering tower or cone: regular n-gon rings [radius, y], optional rotation and centre. */
  lathe(x: number, z: number, prof: [number, number][], n: number, rot = 0) {
    for (let k = 0; k + 1 < prof.length; k++) { const [r0, y0] = prof[k], [r1, y1] = prof[k + 1]; for (let i = 0; i < n; i++) { const a = rot + i / n * 2 * Math.PI, b = rot + (i + 1) / n * 2 * Math.PI, c = (a + b) / 2, P = (r: number, t: number, y: number): V3 => [x + Math.cos(t) * r, y, z + Math.sin(t) * r], q = [P(r0, a, y0), P(r0, b, y0), P(r1, b, y1), P(r1, a, y1)]; const f = q.filter((v, j) => { const w = q[(j + 1) % 4]; return Math.hypot(v[0] - w[0], v[1] - w[1], v[2] - w[2]) > 1e-3; }); if (f.length > 2) this.face(f, Math.cos(c) * (Math.abs(y1 - y0) + .001), r0 - r1, Math.sin(c) * (Math.abs(y1 - y0) + .001)); } }
  }
  geometry(): THREE.BufferGeometry | null {
    if (!this.ni) return null; const g = new THREE.BufferGeometry(), n = this.nv, ib = new THREE.InterleavedBuffer(this.att.slice(0, n * 12), 12);
    g.setAttribute('position', new THREE.BufferAttribute(this.pos.slice(0, n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(this.nor.slice(0, n * 4), 4, true)); g.setAttribute('aUv', new THREE.BufferAttribute(this.uv.slice(0, n * 3), 3));
    g.setAttribute('aCol', new THREE.InterleavedBufferAttribute(ib, 4, 0, true)); g.setAttribute('aA', new THREE.InterleavedBufferAttribute(ib, 4, 4)); g.setAttribute('aB', new THREE.InterleavedBufferAttribute(ib, 4, 8));
    g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(this.idx.subarray(0, this.ni)) : this.idx.slice(0, this.ni), 1)); g.computeBoundingSphere(); return g;
  }
}
