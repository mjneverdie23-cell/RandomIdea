/** Builds the tree models: 4 kinds (broadleaf, spruce, birch, pine) in 3 sizes, from leaf cards and tapered tubes. Needs only the foliage atlas. */
import * as THREE from 'three';
import { fetchAsset } from '../core/assets.ts';
import { rng } from './noise.ts';

/** Atlas cells: 0,1 broadleaf  2 birch  3 spruce bough  4 pine  5 fern  6 grass  7 bark strips. v runs downwards in the picture. */
export async function loadFoliage(half: boolean): Promise<THREE.DataTexture> {
  const bmp = await createImageBitmap(new Blob([await fetchAsset('textures/env/foliage.webp')], { type: 'image/webp' }), { colorSpaceConversion: 'none' }), s = half ? 1024 : 2048, cv = document.createElement('canvas'); cv.width = cv.height = s;
  const g = cv.getContext('2d', { willReadFrequently: true })!; g.drawImage(bmp, 0, 0, s, s); const px = g.getImageData(0, 0, s, s).data, n = s * s / 2, d = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { const k = i * 4; d[k] = px[k]; d[k + 1] = px[k + 1]; d[k + 2] = px[k + 2]; d[k + 3] = px[k + n * 4]; }
  const t = new THREE.DataTexture(d, s, s / 2, THREE.RGBAFormat); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
export interface TreeModel { geo: THREE.BufferGeometry; h: number; r: number; kind: number }
type P = THREE.Vector3; const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
class Mesher {
  p: number[] = []; n: number[] = []; uv: number[] = []; aux: number[] = []; idx: number[] = [];
  vert(p: P, n: P, u: number, v: number, ao: number, sway: number) { this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.uv.push(u, v); this.aux.push(ao, sway); return this.p.length / 3 - 1; }
  /** Leaf card along `up` from its base point, optionally bent halfway by `bend`. */
  card(cell: number, base: P, up: P, right: P, nrm: (p: P) => P, ao0: number, ao1: number, sw: number, bend?: P) {
    const u0 = (cell % 4) / 4 + .003, u1 = u0 + .244, v0 = (cell >> 2) / 2 + .003, v1 = v0 + .494, rows = bend ? 2 : 1, i0 = this.p.length / 3;
    for (let r = 0; r <= rows; r++) { const t = r / rows; for (const s of [-1, 1]) { const q = base.clone().addScaledVector(up, t).addScaledVector(right, s); if (bend) q.addScaledVector(bend, t * t); this.vert(q, nrm(q), s < 0 ? u0 : u1, v1 + (v0 - v1) * t, ao0 + (ao1 - ao0) * t, sw * (.3 + .7 * t)); } }
    for (let r = 0; r < rows; r++) { const a = i0 + r * 2; this.idx.push(a, a + 1, a + 3, a, a + 3, a + 2); }
  }
  tube(pts: P[], rad: number[], sides: number, strip: number, sw0: number, sw1: number, ao = 1) {
    const u0 = .75 + strip / 16 + .004, du = 1 / 16 - .008, base = this.p.length / 3, x = V(), y = V();
    pts.forEach((p, i) => { const d = (pts[i + 1] ?? p).clone().sub(pts[i - 1] ?? p).normalize(); x.set(1, 0, 0).cross(d); if (x.lengthSq() < .01) x.set(0, 0, 1).cross(d); x.normalize(); y.crossVectors(d, x); for (let k = 0; k <= sides; k++) { const a = k / sides * Math.PI * 2, n = x.clone().multiplyScalar(Math.cos(a)).addScaledVector(y, Math.sin(a)); this.vert(p.clone().addScaledVector(n, rad[i]), n, u0 + du * (1 - Math.abs(k / sides * 2 - 1)), .505 + .49 * (i & 1), ao * (i ? 1 : .6), sw0 + (sw1 - sw0) * i / (pts.length - 1)); } });
    for (let i = 0; i < pts.length - 1; i++) for (let k = 0; k < sides; k++) { const a = base + i * (sides + 1) + k, b = a + sides + 1; this.idx.push(a, a + 1, b + 1, a, b + 1, b); }
  }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setAttribute('aux', new THREE.Float32BufferAttribute(this.aux, 2)); g.setIndex(this.idx); return g; }
}
const SIZES = [7, 14, 24];

function trunk(m: Mesher, r: () => number, H: number, top: number, strip: number, rad: number, lean = .02) { const n = H > 20 ? 9 : H > 10 ? 6 : 4, pts: P[] = [], ra: number[] = []; let x = 0, z = 0; for (let i = 0; i <= n; i++) { const t = i / n; pts.push(V(x, (t === 0 ? -.4 : t * top), z)); ra.push(rad * (i === 0 ? 1.45 : 1 - t * .82)); x += (r() - .5) * H * lean * 5 / n; z += (r() - .5) * H * lean * 5 / n; } m.tube(pts, ra, H > 10 ? 7 : 5, strip, 0, .25); return pts; }

function crownTree(kind: 1 | 3 | 4, size: number, seed: number): TreeModel {
  const r = rng(seed), H = SIZES[size], m = new Mesher(), birch = kind === 3, pine = kind === 4;
  const R = H * (birch ? [.24, .2, .165][size] : pine ? [.24, .2, .17][size] : [.38, .34, .3][size]), y0 = H * (birch ? .2 : pine ? [.35, .5, .56][size] : [.14, .16, .17][size]), cy = (y0 + H) / 2, ry = (H - y0) / 2, strip = birch ? 1 : pine ? 2 : 0;
  const pts = trunk(m, r, H, H * (pine ? .93 : .82), strip, H * (birch ? .010 : pine ? .0145 : .017) + .03, pine ? .035 : birch ? .03 : .02), nL = [8, 13, 19][size], per = pine ? [6, 8, 9][size] : [8, 10, 11][size], C = V(0, cy, 0);
  for (let i = 0; i < nL; i++) {
    const yy = .92 - (i + .3) / nL * (pine ? 1.6 : 1.52), rr = Math.sqrt(1 - yy * yy), a = i * 2.39996 + r() * .6, wide = pine ? .9 : yy < 0 ? .95 : .8, k = .58 + r() * .16;
    const c = V(Math.cos(a) * rr * R * k * wide / .8, cy + yy * ry * .78, Math.sin(a) * rr * R * k * wide / .8), lr = R * (birch ? .42 : pine ? .40 : .47) * (.85 + r() * .35);
    if (i % 2 === 0 || pine) { const ty = Math.max(y0 * .8, c.y - rr * R * .9), f = ty / (H * .85), ti = Math.min(pts.length - 1.01, f * (pts.length - 1)), p0 = pts[ti | 0].clone().lerp(pts[(ti | 0) + 1], ti % 1), mid = p0.clone().lerp(c, .55); mid.y -= .04 * H * rr * (pine ? -1 : 1); m.tube([p0, mid, c], [H * .0065, H * .0042, .015], 4, strip === 1 ? 3 : strip, .1, .5, .7); }
    for (let j = 0; j < per; j++) {
      const u = r() * 2 - 1, th = r() * Math.PI * 2, q = Math.sqrt(1 - u * u), d = V(Math.cos(th) * q, u * (pine ? .5 : 1), Math.sin(th) * q), out = c.clone().sub(C); out.y *= R / ry; out.normalize(); d.addScaledVector(out, .55).normalize();
      const pos = c.clone().addScaledVector(d, lr * (.45 + r() * .5)), s = Math.min(2.7, Math.max(.8, lr * (birch ? 1.25 : 1.2))) * (.85 + r() * .35); if (pine) pos.y = c.y + (pos.y - c.y) * .7;
      const pn = d.clone().add(V((r() - .5) * 1.5, (r() - .5) * 1.5, (r() - .5) * 1.5)).normalize(); let up = birch ? V((r() - .5) * .35, 1, (r() - .5) * .35).addScaledVector(d, -.35) : V(0, 1, 0).addScaledVector(d, .4).add(V((r() - .5) * .9, 0, (r() - .5) * .9)); if (pine && r() < .5) up = d.clone().add(V(0, .4, 0)); up.normalize();
      const right = pn.clone().cross(up); if (right.lengthSq() < .02) right.set(1, 0, 0).cross(up); right.normalize().multiplyScalar(s * .5); const h = s * (birch ? 1.25 : 1); up.multiplyScalar(h); const base = pos.clone().addScaledVector(up, -.5);
      const nrm = (p: P) => { const o = p.clone().sub(C); o.y *= R / ry * .9; return o.normalize().multiplyScalar(.75).add(p.clone().sub(c).normalize().multiplyScalar(.45)).add(V(0, .22, 0)).normalize(); };
      const e = pos.clone().sub(C); e.y *= R / ry; const depth = Math.min(1, e.length() / (R * .95)), ao = (.34 + .66 * depth * depth) * (.78 + .22 * (pos.y - y0) / (H - y0)); m.card(birch ? 2 : pine ? 4 : (seed + j) % 3 ? 0 : 1, base, up, right, nrm, ao * (birch ? 1 : .85), ao, .6 + .4 * depth);
    }
  }
  return { geo: m.geo(), h: H, r: R * 1.25, kind };
}
function spruceTree(size: number, seed: number): TreeModel {
  const r = rng(seed), H = SIZES[size], m = new Mesher(), R = H * [.25, .2, .155][size], rows = [9, 14, 21][size]; trunk(m, r, H, H * .96, 3, H * .0115 + .03, .004);
  for (let i = 0; i < rows; i++) {
    const t = Math.pow((i + .2) / rows, .86), y = H * (.05 + .9 * t), L = R * Math.pow(1 - t, .82) * 1.1 + .3 + H * .008, n = t > .9 ? 5 : size === 0 ? 5 : 6, a0 = r() * 6.28;
    for (let j = 0; j < n; j++) {
      const a = a0 + (j + (r() - .5) * .5) / n * Math.PI * 2, l = L * (.8 + r() * .38), rad = V(Math.cos(a), 0, Math.sin(a)), slope = .15 + .5 * t - .35 * (1 - t), up = rad.clone().multiplyScalar(l).add(V(0, l * slope, 0)), bend = V(0, -l * (.5 + .35 * (1 - t) + r() * .15), 0);
      const roll = (r() - .5) * .7, right = V(-rad.z, 0, rad.x).multiplyScalar(Math.cos(roll)).add(V(0, Math.sin(roll), 0)).multiplyScalar(Math.max(.42, l * .56)), sh = .62 + .38 * t;
      m.card(3, V(0, y + (r() - .5) * H * .03, 0), up, right, p => V(p.x, Math.hypot(p.x, p.z) * .55 + .1, p.z).normalize().addScaledVector(rad, .5).normalize(), .3 * sh, sh, .55, bend);
    }
  }
  for (const a of [0, 1.57]) m.card(3, V(0, H * .9, 0), V(0, H * .115, 0), V(Math.cos(a), 0, Math.sin(a)).multiplyScalar(H * .02 + .12), p => V(p.x, .3, p.z).normalize(), .9, 1, .3);
  return { geo: m.geo(), h: H, r: R * 1.25, kind: 2 };
}
/** 12 models: index = (kind - 1) * 3 + size, sizes 7, 14 and 24 m. */
export function buildTrees(): TreeModel[] { const o: TreeModel[] = []; for (const k of [1, 2, 3, 4]) for (let s = 0; s < 3; s++) o.push(k === 2 ? spruceTree(s, 40 + s * 7) : crownTree(k as 1 | 3 | 4, s, k * 31 + s * 7)); return o; }
/** Three crossed cards for ferns, tufts and bushes, one metre high. */
export function crossCard(cell: number, w: number, n: number, lean: number): THREE.BufferGeometry { const m = new Mesher(); for (let i = 0; i < n; i++) { const a = i / n * Math.PI + .3, d = V(Math.cos(a), 0, Math.sin(a)), o = V(-d.z, 0, d.x).multiplyScalar(lean * (i & 1 ? 1 : -1)); m.card(cell, V(0, -.03, 0), V(o.x, 1, o.z), d.multiplyScalar(w / 2), () => V(0, 1, 0), .45, 1, 1); } return m.geo(); }
