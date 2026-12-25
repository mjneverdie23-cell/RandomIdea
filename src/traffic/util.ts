/** Small maths helpers for traffic. Pure logic, no three.js, so node tests can use it. */
export const clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v;
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const wrap = (a: number) => { a = (a + Math.PI) % (2 * Math.PI); return a < 0 ? a + Math.PI : a - Math.PI; };
export const headingOf = (dx: number, dz: number) => Math.atan2(dx, -dz);
/** Deterministic 0..1 from integers. */
export function hash(a: number, b = 0, c = 0): number { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 2147483647 - 77); h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; h = Math.imul(h, 2246822519); h ^= h >>> 13; return (h >>> 0) / 4294967296; }
/** Seedable generator, so a test run is repeatable. */
export function rng(seed: number) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function pick<T>(items: readonly T[], weight: (t: T) => number, r: number): T { let sum = 0; for (const i of items) sum += weight(i); r *= sum; for (const i of items) { r -= weight(i); if (r <= 0) return i; } return items[items.length - 1]; }

export interface PolyPoint { x: number; y: number; z: number; dx: number; dy: number; dz: number }
/** Polyline [x,y,z,...] addressed by horizontal arc length. */
export class Poly {
  pts: ArrayLike<number>; cum: Float64Array; len: number; n: number;
  constructor(pts: ArrayLike<number>) { this.pts = pts; this.n = pts.length / 3; this.cum = new Float64Array(this.n); for (let i = 1; i < this.n; i++) this.cum[i] = this.cum[i - 1] + Math.hypot(pts[i * 3] - pts[i * 3 - 3], pts[i * 3 + 2] - pts[i * 3 - 1]); this.len = this.cum[this.n - 1]; }
  index(s: number) { const c = this.cum; let lo = 0, hi = this.n - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (c[m] <= s) lo = m; else hi = m - 1; } return lo; }
  /** Point at arc length s; runs on in a straight line past either end. */
  at(s: number, out: PolyPoint = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0 }): PolyPoint {
    const i = this.index(s), p = this.pts, k = i * 3, l = this.cum[i + 1] - this.cum[i] || 1e-6, f = (s - this.cum[i]) / l;
    out.dx = (p[k + 3] - p[k]) / l; out.dy = (p[k + 4] - p[k + 1]) / l; out.dz = (p[k + 5] - p[k + 2]) / l;
    const over = s < 0 || s > this.len; out.x = p[k] + out.dx * l * f; out.y = over ? p[(s < 0 ? 0 : this.n - 1) * 3 + 1] : p[k + 1] + out.dy * l * f; out.z = p[k + 2] + out.dz * l * f; return out;
  }
  /** Arc length of the closest point, and the distance to it. */
  project(x: number, z: number, from = 0, to = Infinity): { s: number; d: number } {
    let bd = 1e18, bs = 0; const p = this.pts;
    for (let i = 0; i + 1 < this.n; i++) { if (this.cum[i + 1] < from || this.cum[i] > to) continue; const k = i * 3, ex = p[k + 3] - p[k], ez = p[k + 5] - p[k + 2], L = ex * ex + ez * ez || 1e-9, t = clamp(((x - p[k]) * ex + (z - p[k + 2]) * ez) / L, 0, 1), d = (x - p[k] - ex * t) ** 2 + (z - p[k + 2] - ez * t) ** 2; if (d < bd) { bd = d; bs = this.cum[i] + (this.cum[i + 1] - this.cum[i]) * t; } }
    return { s: bs, d: Math.sqrt(bd) };
  }
}
