/** Roof geometry on arbitrary footprints: gables from a decomposition into rectangles, hips and mansards from a shrinking outline. Rings are flat [x,z,...], positive area (outward = right of travel). */
import type { Mesh, V3 } from './mesh.ts';

export interface Rect { /** centre */ x: number; z: number; /** ridge direction */ ax: number; az: number; /** half length along the ridge, half width */ l: number; w: number; ridge: number; /** the ridge runs this much further at the + / - end into another roof (0 = a real gable) */ ext: [number, number]; open: [boolean, boolean] }
export const ringArea = (r: ArrayLike<number>) => { let a = 0; for (let i = 0, n = r.length; i < n; i += 2) a += r[i] * r[(i + 3) % n] - r[(i + 2) % n] * r[i + 1]; return a / 2; };

/** Direction of the smallest enclosing rectangle, along its long side. */
export function mainAxis(r: ArrayLike<number>): { ax: number; az: number; lo: number; hi: number; lo2: number; hi2: number; area: number } {
  const n = r.length, e: [number, number, number][] = []; for (let i = 0; i < n; i += 2) { const dx = r[(i + 2) % n] - r[i], dz = r[(i + 3) % n] - r[i + 1], l = Math.hypot(dx, dz); if (l > .5) e.push([l, dx / l, dz / l]); }
  e.sort((a, b) => b[0] - a[0]); let best = { ax: 1, az: 0, lo: 0, hi: 0, lo2: 0, hi2: 0, area: 1e18 };
  for (const [, dx, dz] of e.slice(0, 14)) {
    let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (let i = 0; i < n; i += 2) { const a = r[i] * dx + r[i + 1] * dz, b = -r[i] * dz + r[i + 1] * dx; if (a < a0) a0 = a; if (a > a1) a1 = a; if (b < b0) b0 = b; if (b > b1) b1 = b; }
    const A = (a1 - a0) * (b1 - b0); if (A < best.area * .985) best = a1 - a0 >= b1 - b0 ? { ax: dx, az: dz, lo: a0, hi: a1, lo2: b0, hi2: b1, area: A } : { ax: -dz, az: dx, lo: b0, hi: b1, lo2: -a1, hi2: -a0, area: A };
  }
  return best;
}
const inside = (r: ArrayLike<number>, x: number, z: number) => { let c = false; for (let i = 0, n = r.length, j = n - 2; i < n; j = i, i += 2) if (r[i + 1] > z !== r[j + 1] > z && x < (r[j] - r[i]) * (z - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) c = !c; return c; };

/** Split a roughly rectilinear outline into a main body and wings; null when it does not fit. rise = roof height over the main body. */
export function wings(r: ArrayLike<number>, rise: number, along?: [number, number]): Rect[] | null {
  const m = mainAxis(r), area = ringArea(r), n = r.length / 2; let { ax, az } = m; if (along && Math.abs(along[0] * ax + along[1] * az) < .7) { [ax, az] = [-az, ax]; }
  const A: number[] = [], B: number[] = []; for (let i = 0; i < n; i++) { A.push(r[2 * i] * ax + r[2 * i + 1] * az); B.push(-r[2 * i] * az + r[2 * i + 1] * ax); }
  const cuts = (v: number[]) => { const s = [...v].sort((a, b) => a - b), o = [s[0]]; for (const q of s) if (q - o[o.length - 1] > .7) o.push(q); o[o.length - 1] = Math.max(o[o.length - 1], s[s.length - 1]); return o; };
  const W = (a: number, b: number): [number, number] => [a * ax - b * az, a * az + b * ax], one = (a0: number, a1: number, b0: number, b1: number): Rect => { const [x, z] = W((a0 + a1) / 2, (b0 + b1) / 2); return { x, z, ax, az, l: (a1 - a0) / 2, w: (b1 - b0) / 2, ridge: rise, ext: [0, 0], open: [true, true] }; };
  if (area / m.area > .945 && !along) return [one(m.lo, m.hi, m.lo2, m.hi2)];
  const ca = cuts(A), cb = cuts(B), na = ca.length - 1, nb = cb.length - 1; if (na > 11 || nb > 11 || na < 1 || nb < 1) return null;
  const cell = new Uint8Array(na * nb); let cov = 0; for (let i = 0; i < na; i++) for (let j = 0; j < nb; j++) { let k = 0; for (const [s, t] of [[.5, .5], [.2, .2], [.8, .2], [.2, .8], [.8, .8]]) { const [x, z] = W(ca[i] + (ca[i + 1] - ca[i]) * s, cb[j] + (cb[j + 1] - cb[j]) * t); if (inside(r, x, z)) k++; } if (k >= 3) { cell[i * nb + j] = 1; cov += (ca[i + 1] - ca[i]) * (cb[j + 1] - cb[j]); } }
  if (Math.abs(cov - area) > .13 * area) return null;
  const biggest = (must: Uint8Array) => { let best = 0, q = [0, 0, 0, 0]; for (let i0 = 0; i0 < na; i0++) for (let j0 = 0; j0 < nb; j0++) { let jm = nb; for (let i1 = i0; i1 < na; i1++) { for (let j = j0; j < jm; j++) if (!must[i1 * nb + j]) { jm = j; break; } if (jm <= j0) break; const s = (ca[i1 + 1] - ca[i0]) * (cb[jm] - cb[j0]); if (s > best) { best = s; q = [i0, i1, j0, jm - 1]; } } } return { best, q }; };
  const out: Rect[] = [], first = biggest(cell), [i0, i1, j0, j1] = first.q; let a0 = ca[i0], a1 = ca[i1 + 1], b0 = cb[j0], b1 = cb[j1 + 1]; if (first.best < 9) return null;
  const main = one(a0, a1, b0, b1); if (main.l < main.w * .92 && !along) { Object.assign(main, { ax: -az, az: ax, l: main.w, w: main.l }); } out.push(main); const slope = rise / main.w, swap = main.ax !== ax;
  const clear = (q: number[]) => { for (let i = q[0]; i <= q[1]; i++) for (let j = q[2]; j <= q[3]; j++) cell[i * nb + j] = 0; }; clear(first.q);
  for (let k = 0; k < 5; k++) {
    const { best, q } = biggest(cell); if (best < 4) break; clear(q); const c0 = ca[q[0]], c1 = ca[q[1] + 1], d0 = cb[q[2]], d1 = cb[q[3] + 1], t = one(c0, c1, d0, d1);
    // the wing's ridge leaves the main body at a right angle to the side it touches
    const side = d0 >= b1 - .1 ? 2 : d1 <= b0 + .1 ? -2 : c0 >= a1 - .1 ? 1 : -1, acrossB = Math.abs(side) === 2; if (acrossB) Object.assign(t, { ax: -az, az: ax, l: t.w, w: t.l });
    t.ridge = Math.min(t.w * slope, rise * .96); const intoSlope = acrossB !== swap, into = intoSlope ? t.ridge / slope : 0, neg = side > 0; t.ext = neg ? [0, into] : [into, 0]; t.open = neg ? [true, false] : [false, true]; if (t.w < .6 || t.l < .4) continue; out.push(t);
  }
  return out;
}
const at = (r: Rect, s: number, t: number, y: number): V3 => [r.x + r.ax * s - r.az * t, y, r.z + r.az * s + r.ax * t];

/** Gable roof planes for the rectangles. eave = wall top, o = eaves overhang, v = overhang at the gable ends. */
export function gableRoof(m: Mesh, rs: Rect[], eave: number, o: number, v: number) {
  for (const r of rs) { const k = r.ridge / r.w, ye = eave - o * k + .05, yr = eave + r.ridge + .05, l1 = r.l + (r.open[0] ? v : 0), l0 = -r.l - (r.open[1] ? v : 0);
    for (const s of [1, -1]) m.face([at(r, l0, s * (r.w + o), ye), at(r, l1, s * (r.w + o), ye), at(r, l1 + r.ext[0], 0, yr), at(r, l0 - r.ext[1], 0, yr)], 0, 1, 0); }
}
export const roofPoint = at;
/** How far a point lies outside an outline (0 = inside). */
export function outBy(r: ArrayLike<number>, x: number, z: number): number { if (inside(r, x, z)) return 0; let d = 1e9; for (let i = 0, n = r.length, j = n - 2; i < n; j = i, i += 2) { const ex = r[i] - r[j], ez = r[i + 1] - r[j + 1], t = Math.max(0, Math.min(1, ((x - r[j]) * ex + (z - r[j + 1]) * ez) / (ex * ex + ez * ez || 1))); d = Math.min(d, Math.hypot(x - r[j] - ex * t, z - r[j + 1] - ez * t)); } return d; }
/** Height of the gable profile above the eaves at a point (max over the rectangles it lies in). */
export function gableAt(rs: Rect[], x: number, z: number): number { let h = 0; for (const r of rs) { const dx = x - r.x, dz = z - r.z, s = dx * r.ax + dz * r.az, t = Math.abs(-dx * r.az + dz * r.ax); if (Math.abs(s) < r.l + .45 && t < r.w - .35) h = Math.max(h, r.ridge * (1 - t / r.w)); } return h; }

/** Move an outline inwards step by step (negative d = outwards). Calls strip for every quad ring between two depths, returns what is left (< 3 points = closed). */
export function shrink(ring: number[], d: number, strip: (a: number[], b: number[], d0: number, d1: number) => void): number[] {
  let r = clean(ring), done = 0; const goal = d, convex = isConvex(r);
  for (let it = 0; it < 60 && r.length >= 6 && Math.abs(goal - done) > 1e-4; it++) {
    const n = r.length / 2, vx = new Array(n), vz = new Array(n), ex: number[] = [], ez: number[] = [], el: number[] = [];
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, dx = r[2 * j] - r[2 * i], dz = r[2 * j + 1] - r[2 * i + 1], l = Math.hypot(dx, dz); ex.push(dx / l); ez.push(dz / l); el.push(l); }
    for (let i = 0; i < n; i++) { const p = (i + n - 1) % n, ax = -ez[p], az = ex[p], bx = -ez[i], bz = ex[i], k = 1 / Math.max(d < 0 ? .6 : .12, 1 + ax * bx + az * bz); vx[i] = (ax + bx) * k; vz[i] = (az + bz) * k; }
    let step = goal - done; if (d > 0) for (let i = 0; i < n; i++) { const j = (i + 1) % n, rate = (vx[j] - vx[i]) * ex[i] + (vz[j] - vz[i]) * ez[i]; if (rate < -1e-6) step = Math.min(step, el[i] / -rate); }
    step = d > 0 ? Math.max(step, .001) : step; const move = (k: number) => r.map((v, i) => v + (i & 1 ? vz[i >> 1] : vx[i >> 1]) * k); let q = move(step), stop = false;
    if (d > 0 && !convex && !sound(q, r)) { stop = true; let k = 0; for (const t of [.8, .6, .4, .2]) if (sound(q = move(step * t), r)) { k = t; break; } if (!k) return r; step *= k; }
    strip(r, q, done, done + step); done += step; r = clean(q); if (stop) return r; if (d > 0 && ringArea(r) < .05) return [];
  }
  return r;
}
function isConvex(r: number[]) { let turn = 0; for (let i = 0, n = r.length; i < n; i += 2) { const ax = r[(i + 2) % n] - r[i], az = r[(i + 3) % n] - r[i + 1], bx = r[(i + 4) % n] - r[(i + 2) % n], bz = r[(i + 5) % n] - r[(i + 3) % n], t = Math.atan2(ax * bz - az * bx, ax * bx + az * bz); if (t < -.02) return false; turn += t; } return turn < 6.6; }
/** The shrunken outline q still lies inside r and does not cross itself. */
function sound(q: number[], r: number[]) {
  const n = q.length; for (let i = 0; i < n; i += 2) if (!inside(r, q[i], q[i + 1]) && Math.hypot(q[i] - r[i], q[i + 1] - r[i + 1]) > .05) return false;
  const side = (ax: number, az: number, bx: number, bz: number, cx: number, cz: number) => (bx - ax) * (cz - az) - (bz - az) * (cx - ax);
  for (let i = 0; i < n; i += 2) for (let j = i + 4; j < n; j += 2) { if (i === 0 && j === n - 2) continue; const a = q[i], b = q[i + 1], c = q[i + 2], d = q[i + 3], e = q[j], f = q[j + 1], g = q[(j + 2) % n], h = q[(j + 3) % n]; if (side(a, b, c, d, e, f) * side(a, b, c, d, g, h) < 0 && side(e, f, g, h, a, b) * side(e, f, g, h, c, d) < 0) return false; }
  return true;
}
function clean(r: number[]): number[] {
  let o = r; for (let pass = 0; pass < 3; pass++) { const n = o.length / 2, k: number[] = []; for (let i = 0; i < n; i++) { const p = (i + n - 1) % n, j = (i + 1) % n, ax = o[2 * i] - o[2 * p], az = o[2 * i + 1] - o[2 * p + 1], bx = o[2 * j] - o[2 * i], bz = o[2 * j + 1] - o[2 * i + 1], la = Math.hypot(ax, az), lb = Math.hypot(bx, bz); if (la < .03) continue; if (lb > .03 && Math.abs(ax * bz - az * bx) < .004 * la * lb) continue; k.push(o[2 * i], o[2 * i + 1]); } if (k.length === o.length) break; o = k; if (o.length < 6) return []; }
  return o;
}
/** Sloped ring(s) then an optional flat cap. steps = [inset depth, y] breakpoints starting at the eaves. */
export function hipRoof(m: Mesh, ring: number[], steps: [number, number][], cap = true, capSkin?: () => void) {
  let r = ring; for (let k = 0; k + 1 < steps.length; k++) { const [d0, y0] = steps[k], [d1, y1] = steps[k + 1], s = (y1 - y0) / (d1 - d0); let last = y0, depth = 0;
    r = shrink(r, d1 - d0, (a, b, e0, e1) => { const n = a.length, h0 = y0 + e0 * s, h1 = y0 + e1 * s; for (let i = 0; i < n; i += 2) { const j = (i + 2) % n, dx = a[j] - a[i], dz = a[j + 1] - a[i + 1], q: V3[] = [[a[i], h0, a[i + 1]], [a[j], h0, a[j + 1]], [b[j], h1, b[j + 1]], [b[i], h1, b[i + 1]]]; if (Math.hypot(b[j] - b[i], b[j + 1] - b[i + 1]) < .02) q.pop(); if (Math.abs(dx) + Math.abs(dz) > .02) m.face(q, dz * .01, 1, -dx * .01); } last = h1; depth = e1; });
    if (r.length < 6) return last; if (depth < d1 - d0 - .02) { capSkin?.(); m.cap2d(r, last, true); return last; } }
  if (cap && r.length >= 6) { capSkin?.(); m.cap2d(r, steps[steps.length - 1][1], true); } return steps[steps.length - 1][1];
}
