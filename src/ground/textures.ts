/** Tiling detail materials (scanned, CC0) as texture arrays, plus the world-wide maps: shoreline field, far colour and base land cover. */
import * as THREE from 'three';
import { fetchAsset } from '../core/assets.ts';
import { HALF, SURF, type World } from '../core/world.ts';

/** Layers of the detail arrays. */
export const LAY = { asphalt: 0, cobble: 1, slabs: 2, gravel: 3, dirt: 4, grass: 5, forest: 6, rock: 7, sand: 8, ballast: 9, wood: 10, concrete: 11, granite: 12, drystone: 13, hedge: 14, asphaltOld: 15 } as const;
/** Metres covered by one repeat of each layer. */
export const REPEAT = [2.6, 1.7, 1.35, 1.5, 2.2, 1.9, 3.2, 5.5, 2, 1.7, 2.1, 3.2, 3.4, 2.2, 1.6, 4.2];
/** Ground types = layer + tint. Index is what the baker writes. */
export const TYPES: { layer: number; tint: [number, number, number] }[] = [
  { layer: 0, tint: [1, 1, 1] },                     // 0 unused
  { layer: 0, tint: [1.55, 1.53, 1.5] },                 // 1 asphalt street
  { layer: 15, tint: [1.6, 1.58, 1.52] },           // 2 old asphalt, yards
  { layer: 1, tint: [.86, .86, .88] },               // 3 cobble
  { layer: 2, tint: [.74, .74, .73] },               // 4 slabs
  { layer: 3, tint: [.8, .78, .74] },                // 5 gravel
  { layer: 4, tint: [1, 1, 1] },                     // 6 dirt
  { layer: 5, tint: [.62, .72, .66] },               // 7 grass
  { layer: 5, tint: [.7, .84, .72] },                // 8 garden lawn
  { layer: 5, tint: [.42, .82, .62] },               // 9 artificial turf
  { layer: 0, tint: [2.3, .95, .8] },                // 10 running track, courts
  { layer: 6, tint: [.8, .86, .8] },                 // 11 forest floor
  { layer: 7, tint: [.95, .95, .97] },               // 12 rock
  { layer: 8, tint: [.95, .93, .88] },               // 13 sand
  { layer: 9, tint: [1.05, 1, .95] },                // 14 ballast
  { layer: 10, tint: [.85, .82, .78] },              // 15 timber deck
  { layer: 11, tint: [.85, .85, .84] },              // 16 concrete
  { layer: 4, tint: [1.1, .85, .7] },                // 17 bark / playground
  { layer: 6, tint: [.75, .95, .55] },               // 18 wetland
  { layer: 5, tint: [.72, .62, .55] },               // 19 heath, scrub
  { layer: 4, tint: [.6, .55, .5] },                 // 20 flower bed soil
];
const SURF2TYPE: Record<number, number> = { [SURF.asphalt]: 1, [SURF.cobble]: 3, [SURF.paved]: 2, [SURF.gravel]: 5, [SURF.dirt]: 6, [SURF.grass]: 7, [SURF.garden]: 8, [SURF.pitch]: 9, [SURF.forest]: 11, [SURF.rock]: 12, [SURF.sand]: 13, [SURF.ballast]: 14, [SURF.scrub]: 19, [SURF.deck]: 15, [SURF.wetland]: 18, [SURF.water]: 11 };

export interface Detail { albedo: THREE.DataArrayTexture; relief: THREE.DataArrayTexture; /** linear mean colour per layer */ mean: number[][] }
const LIN = Float32Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });
const toS = (v: number) => Math.round(255 * Math.min(1, Math.max(0, v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055)));

async function pixels(path: string): Promise<ImageData> {
  const bmp = await createImageBitmap(new Blob([await fetchAsset(path)], { type: 'image/webp' }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const c = document.createElement('canvas'); c.width = bmp.width; c.height = bmp.height; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(bmp, 0, 0); return g.getImageData(0, 0, c.width, c.height);
}
export async function loadDetail(aniso: number): Promise<Detail> {
  const [a, r] = await Promise.all([pixels('textures/ground/albedo.webp'), pixels('textures/ground/relief.webp')]), S = a.width / 4, W = a.width, n = S * S;
  const al = new Uint8Array(n * 16 * 4), re = new Uint8Array(n * 16 * 2), mean: number[][] = [], A = a.data, R = r.data;
  for (let l = 0; l < 16; l++) {
    const ox = (l & 3) * S, oy = (l >> 2) * S, m = [0, 0, 0];
    for (let y = 0, k = l * n; y < S; y++) for (let x = 0; x < S; x++, k++) {
      const s = ((oy + y) * W + ox + x) * 4, v = W * W * 4;
      al[k * 4] = A[s]; al[k * 4 + 1] = A[s + 1]; al[k * 4 + 2] = A[s + 2]; al[k * 4 + 3] = R[s + 2 * v]; re[k * 2] = R[s]; re[k * 2 + 1] = R[s + v];
      m[0] += LIN[A[s]]; m[1] += LIN[A[s + 1]]; m[2] += LIN[A[s + 2]];
    }
    mean.push(m.map(v => v / n));
  }
  const mk = (d: Uint8Array, f: THREE.PixelFormat, srgb: boolean) => { const t = new THREE.DataArrayTexture(d as any, S, S, 16); t.format = f; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
  return { albedo: mk(al, THREE.RGBAFormat, true), relief: mk(re, THREE.RGFormat, false), mean };
}
/** Linear colour of a ground type. */
export const typeColor = (d: Detail, t: number) => TYPES[t].tint.map((v, i) => v * d.mean[TYPES[t].layer][i]);

export interface Maps { sdf: THREE.DataTexture; far: THREE.DataTexture; base: THREE.DataTexture; /** steepness over 16 m, 1 = 50 % */ slope: THREE.DataTexture; baseData: Uint8Array }
/** 8 m land cover without streets: r = town, g = grass, b = forest, a = rock. */
function baseCover(w: World): Uint8Array {
  const M = 1024, c = new Uint16Array(M * M * 4), S = w.surface, slot = new Int8Array(16).fill(-1); slot[3] = 0; slot[6] = slot[7] = slot[13] = 1; slot[9] = 2; slot[10] = 3; slot[1] = slot[2] = 4;
  const hard = new Uint8Array(M * M);
  for (let z = 0, k = 0; z < 4096; z++) { const r = (z >> 2) * M; for (let x = 0; x < 4096; x++, k++) { const s = slot[S[k]]; if (s >= 0) { if (s === 4) hard[r + (x >> 2)]++; else c[(r + (x >> 2)) * 4 + s]++; } } }
  for (let i = 0; i < M * M; i++) { const k = i * 4, t = c[k] + c[k + 1] + c[k + 2] + c[k + 3]; if (t) for (let j = 0; j < 4; j++) c[k + j] = c[k + j] / t * 255; else if (hard[i] > 12) c[k] = 255; }
  for (let pass = 0; pass < 5; pass++) { const p = c.slice(); for (let z = 1; z < M - 1; z++) for (let x = 1; x < M - 1; x++) { const k = (z * M + x) * 4; if (p[k] + p[k + 1] + p[k + 2] + p[k + 3]) continue; let n = 0; const a = [0, 0, 0, 0]; for (const q of [k - 4, k + 4, k - 4 * M, k + 4 * M]) { if (p[q] + p[q + 1] + p[q + 2] + p[q + 3]) { n++; for (let j = 0; j < 4; j++) a[j] += p[q + j]; } } if (n) for (let j = 0; j < 4; j++) c[k + j] = a[j] / n; } }
  const out = new Uint8Array(M * M * 4); for (let i = 0; i < out.length; i++) out[i] = c[i]; for (let i = 0; i < out.length; i += 4) if (!(out[i] | out[i + 1] | out[i + 2] | out[i + 3])) out[i + 1] = 255; return out;
}
export function makeMaps(w: World, d: Detail): Maps {
  const sdf = new THREE.DataTexture(w.sdf.slice() as any, 4096, 4096, THREE.RedFormat); sdf.minFilter = sdf.magFilter = THREE.LinearFilter; sdf.unpackAlignment = 1; sdf.needsUpdate = true;
  const M = 2048, f = new Uint8Array(M * M * 4), lut = Array.from({ length: 16 }, (_, s) => typeColor(d, SURF2TYPE[s] ?? 7)), S = w.surface;
  for (let z = 0; z < M; z++) for (let x = 0; x < M; x++) { const k = z * 2 * 4096 + x * 2, o = (z * M + x) * 4, a = lut[S[k]], b = lut[S[k + 1]], c = lut[S[k + 4096]], e = lut[S[k + 4097]]; for (let j = 0; j < 3; j++) f[o + j] = toS((a[j] + b[j] + c[j] + e[j]) * .25); f[o + 3] = 0; }
  const far = new THREE.DataTexture(f as any, M, M); far.colorSpace = THREE.SRGBColorSpace; far.minFilter = THREE.LinearMipmapLinearFilter; far.magFilter = THREE.LinearFilter; far.generateMipmaps = true; far.anisotropy = 4; far.needsUpdate = true;
  const baseData = baseCover(w), base = new THREE.DataTexture(baseData as any, 1024, 1024); base.minFilter = base.magFilter = THREE.LinearFilter; base.needsUpdate = true;
  const sl = new Uint8Array(1024 * 1024), H = w.heights; for (let j = 0; j < 1024; j++) for (let i = 0; i < 1024; i++) { const a = j * 2, b = i * 2, y0 = Math.max(0, a - 1), y1 = Math.min(2048, a + 3), x0 = Math.max(0, b - 1), x1 = Math.min(2048, b + 3), c = (a + 1) * 2049, dx = H[c + x1] - H[c + x0], dz = H[y1 * 2049 + b + 1] - H[y0 * 2049 + b + 1]; sl[j * 1024 + i] = Math.min(255, Math.hypot(dx, dz) / 16 * 510); }
  const slope = new THREE.DataTexture(sl as any, 1024, 1024, THREE.RedFormat); slope.minFilter = slope.magFilter = THREE.LinearFilter; slope.unpackAlignment = 1; slope.needsUpdate = true;
  return { sdf, far, base, slope, baseData };
}
/** 0..1 share of built-up ground around a point. */
export const urbanAt = (m: Maps, x: number, z: number) => { const i = Math.max(0, Math.min(1023, (x + HALF) / 8 | 0)), j = Math.max(0, Math.min(1023, (z + HALF) / 8 | 0)); return m.baseData[(j * 1024 + i) * 4] / 255; };
