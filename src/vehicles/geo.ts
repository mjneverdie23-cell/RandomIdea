/** Small mesh builder: coloured triangles with per-vertex surface data, smoothed by crease angle. Output is split into opaque and glass parts. */
import * as THREE from 'three';

/** Light channels, read by the vehicle shader. */
export const CH = { none: 0, head: 1, tail: 2, brake: 3, left: 4, right: 5, blueA: 6, blueB: 7, reverse: 8, sign: 9, cabin: 10, unlock: 11 } as const;
export interface Mat { c: number; /** 0..1 how much the instance paint colour applies */ paint?: number; rough?: number; metal?: number; ch?: number; glass?: boolean }
export const M = {
  paint: { c: 0xffffff, paint: 1, rough: .38, metal: .12 } as Mat,
  glass: { c: 0x10161a, rough: .06, metal: 0, glass: true } as Mat,
  dark: { c: 0x15171a, rough: .7 } as Mat, plastic: { c: 0x24272b, rough: .62 } as Mat, rubber: { c: 0x141416, rough: .92 } as Mat,
  chrome: { c: 0xc9ced2, rough: .22, metal: .9 } as Mat, steel: { c: 0x8d9499, rough: .42, metal: .7 } as Mat, white: { c: 0xeef0f0, rough: .45 } as Mat,
  head: { c: 0xf4f7fa, rough: .12, ch: CH.head } as Mat, tail: { c: 0x9c1013, rough: .2, ch: CH.tail } as Mat, brake: { c: 0x8c0c10, rough: .2, ch: CH.brake } as Mat,
  left: { c: 0xd97a14, rough: .25, ch: CH.left } as Mat, right: { c: 0xd97a14, rough: .25, ch: CH.right } as Mat, reverse: { c: 0xe8ecee, rough: .2, ch: CH.reverse } as Mat,
  plate: { c: 0xf2f2ee, rough: .5 } as Mat, seat: { c: 0x2c2f35, rough: .85 } as Mat, wood: { c: 0x9a6a3c, rough: .7 } as Mat, sign: { c: 0xffa93a, rough: .4, ch: CH.sign } as Mat,
};
export const tint = (m: Mat, c: number, o: Partial<Mat> = {}): Mat => ({ ...m, c, ...o });
export type V = [number, number, number];
export interface Parts { solid: THREE.BufferGeometry | null; glass: THREE.BufferGeometry | null }

export class Geo {
  private p: number[] = []; private m: Mat[] = []; private mx: THREE.Matrix4 | null = null;
  mat: Mat = M.paint;
  /** Run f with all emitted points transformed by a matrix. */
  at(m: THREE.Matrix4, f: () => void) { const o = this.mx; this.mx = o ? o.clone().multiply(m) : m; f(); this.mx = o; }
  use(m: Mat) { this.mat = m; return this; }
  tri(a: V, b: V, c: V, m = this.mat) {
    if (this.mx) { const t = this.mx, f = (v: V): V => { const q = new THREE.Vector3(...v).applyMatrix4(t); return [q.x, q.y, q.z]; }; a = f(a); b = f(b); c = f(c); }
    this.p.push(...a, ...b, ...c); this.m.push(m);
  }
  quad(a: V, b: V, c: V, d: V, m = this.mat) { this.tri(a, b, c, m); this.tri(a, c, d, m); }
  /** Emit a closed solid and flip it if it came out inside-out. */
  private closed(f: () => void) {
    const s = this.p.length; f(); const p = this.p; let v = 0;
    for (let i = s; i < p.length; i += 9) v += p[i] * (p[i + 4] * p[i + 8] - p[i + 5] * p[i + 7]) - p[i + 1] * (p[i + 3] * p[i + 8] - p[i + 5] * p[i + 6]) + p[i + 2] * (p[i + 3] * p[i + 7] - p[i + 4] * p[i + 6]);
    if (v < 0) for (let i = s; i < p.length; i += 9) for (let k = 0; k < 3; k++) { const t = p[i + 3 + k]; p[i + 3 + k] = p[i + 6 + k]; p[i + 6 + k] = t; }
    return this;
  }
  /** Skin between rings of equal length. mat(i, j) chooses the material of the band i between points j and j+1. */
  loft(rings: V[][], o: { caps?: boolean; mat?: (i: number, j: number) => Mat | undefined; capMat?: Mat } = {}) {
    return this.closed(() => {
      const n = rings[0].length;
      for (let i = 0; i + 1 < rings.length; i++) for (let j = 0; j < n; j++) { const k = (j + 1) % n; this.quad(rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j], o.mat?.(i, j) ?? this.mat); }
      if (o.caps !== false) for (const [r, f] of [[rings[0], true], [rings[rings.length - 1], false]] as [V[], boolean][]) {
        const c: V = [0, 0, 0]; for (const q of r) for (let k = 0; k < 3; k++) c[k] += q[k] / n;
        for (let j = 0; j < n; j++) { const a = r[j], b = r[(j + 1) % n]; f ? this.tri(b, a, c, o.capMat) : this.tri(a, b, c, o.capMat); }
      }
    });
  }
  /** Axis box centred at x,z with its bottom at y. bevel chamfers the four vertical and the top edges. */
  box(x: number, y: number, z: number, w: number, h: number, l: number, m = this.mat, bevel = 0, top = 1) {
    const o = this.mat; this.mat = m; const b = Math.min(bevel, w / 2.2, l / 2.2, h / 2);
    const ring = (yy: number, k: number, i: number): V[] => { const hx = w / 2 * k - i, hz = l / 2 * k - i; return b ? [[x - hx + b, yy, z - hz], [x + hx - b, yy, z - hz], [x + hx, yy, z - hz + b], [x + hx, yy, z + hz - b], [x + hx - b, yy, z + hz], [x - hx + b, yy, z + hz], [x - hx, yy, z + hz - b], [x - hx, yy, z - hz + b]] : [[x - hx, yy, z - hz], [x + hx, yy, z - hz], [x + hx, yy, z + hz], [x - hx, yy, z + hz]]; };
    this.loft(b ? [ring(y, 1, 0), ring(y + h - b, top, 0), ring(y + h, top, b * .7)] : [ring(y, 1, 0), ring(y + h, top, 0)]); this.mat = o; return this;
  }
  /** Cylinder or cone from point a to b. */
  rod(a: V, b: V, r: number, m = this.mat, seg = 8, r2 = r) {
    const o = this.mat; this.mat = m; const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), u = new THREE.Vector3(Math.abs(d.y) > .9 ? 1 : 0, Math.abs(d.y) > .9 ? 0 : 1, 0).cross(d).normalize(), w = d.clone().cross(u);
    const ring = (c: V, q: number): V[] => Array.from({ length: seg }, (_, i) => { const t = i / seg * Math.PI * 2, s = Math.sin(t) * q, k = Math.cos(t) * q; return [c[0] + u.x * k + w.x * s, c[1] + u.y * k + w.y * s, c[2] + u.z * k + w.z * s] as V; });
    this.loft([ring(a, r), ring(b, r2)]); this.mat = o; return this;
  }
  /** Solid of revolution around the x axis (wheels). profile = [x, radius] pairs from one side to the other. */
  lathe(c: V, profile: [number, number][], seg: number, mat: (i: number) => Mat) {
    return this.loft(profile.map(([px, r]) => Array.from({ length: seg }, (_, i) => { const t = i / seg * Math.PI * 2; return [c[0] + px, c[1] + Math.cos(t) * r, c[2] + Math.sin(t) * r] as V; })), { mat: i => mat(i) });
  }
  get triangles() { return this.m.length; }
  /** Indexed geometries with crease-angle normals; glass merged into the solid when split = false (distant levels). */
  build(crease = 40, split = true): Parts {
    const n = this.m.length, P = this.p, fn = new Float32Array(n * 3), acc = new Map<string, number[]>(), key = (i: number) => `${Math.round(P[i] * 500)},${Math.round(P[i + 1] * 500)},${Math.round(P[i + 2] * 500)}`, keys: string[] = [];
    for (let t = 0; t < n; t++) {
      const i = t * 9, ax = P[i + 3] - P[i], ay = P[i + 4] - P[i + 1], az = P[i + 5] - P[i + 2], bx = P[i + 6] - P[i], by = P[i + 7] - P[i + 1], bz = P[i + 8] - P[i + 2];
      fn[t * 3] = ay * bz - az * by; fn[t * 3 + 1] = az * bx - ax * bz; fn[t * 3 + 2] = ax * by - ay * bx;
      for (let k = 0; k < 3; k++) { const q = key(i + k * 3); keys.push(q); let a = acc.get(q); if (!a) acc.set(q, a = []); a.push(t); }
    }
    const cos = Math.cos(crease * Math.PI / 180), len = (t: number) => Math.hypot(fn[t * 3], fn[t * 3 + 1], fn[t * 3 + 2]) || 1e-9, col = new THREE.Color();
    const make = (glass: boolean) => {
      const pos: number[] = [], nor: number[] = [], c: number[] = [], sf: number[] = [], idx: number[] = [], seen = new Map<string, number>();
      for (let t = 0; t < n; t++) {
        const m = this.m[t]; if (split ? !!m.glass !== glass : glass) continue; const lt = len(t); if (lt < 1e-8) continue;
        for (let k = 0; k < 3; k++) {
          const q = keys[t * 3 + k]; let x = 0, y = 0, z = 0;
          for (const o of acc.get(q)!) { const lo = len(o), d = (fn[o * 3] * fn[t * 3] + fn[o * 3 + 1] * fn[t * 3 + 1] + fn[o * 3 + 2] * fn[t * 3 + 2]) / lo / lt; if (d >= cos) { x += fn[o * 3]; y += fn[o * 3 + 1]; z += fn[o * 3 + 2]; } }
          const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l; const h = `${q}|${Math.round(x * 50)},${Math.round(y * 50)},${Math.round(z * 50)}|${m.c},${m.paint ?? 0},${m.ch ?? 0},${m.rough ?? .5},${m.metal ?? 0}`; let v = seen.get(h);
          if (v === undefined) { v = pos.length / 3; seen.set(h, v); const i = t * 9 + k * 3; pos.push(P[i], P[i + 1], P[i + 2]); nor.push(x, y, z); col.setHex(m.c); c.push(col.r, col.g, col.b); sf.push(m.paint ?? 0, m.rough ?? .5, m.metal ?? 0, (m.ch ?? 0) / 16); }
          idx.push(v);
        }
      }
      if (!idx.length) return null; const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setAttribute('_surf', new THREE.Float32BufferAttribute(sf, 4)); g.setIndex(idx); g.computeBoundingSphere(); return g;
    };
    return { solid: make(false), glass: split ? make(true) : null };
  }
}
