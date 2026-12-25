/** Small tileable textures made at start-up instead of being downloaded. */
import * as THREE from 'three';

export function rng(seed: number) { let s = seed >>> 0; return () => { s = s + 0x6d2b79f5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/** Tileable gradient noise on a size^2 grid with `freq` cells per tile, roughly -1..1. */
function perlin(size: number, freq: number, seed: number): Float32Array {
  const r = rng(seed), gx = new Float32Array(freq * freq), gy = new Float32Array(freq * freq), out = new Float32Array(size * size), fade = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
  for (let i = 0; i < gx.length; i++) { const a = r() * Math.PI * 2; gx[i] = Math.cos(a); gy[i] = Math.sin(a); }
  for (let y = 0; y < size; y++) { const v = y / size * freq, j = v | 0, fy = v - j, j1 = (j + 1) % freq, wy = fade(fy);
    for (let x = 0; x < size; x++) { const u = x / size * freq, i = u | 0, fx = u - i, i1 = (i + 1) % freq, wx = fade(fx), a = j * freq + i, b = j * freq + i1, c = j1 * freq + i, d = j1 * freq + i1;
      const n0 = gx[a] * fx + gy[a] * fy, n1 = gx[b] * (fx - 1) + gy[b] * fy, n2 = gx[c] * fx + gy[c] * (fy - 1), n3 = gx[d] * (fx - 1) + gy[d] * (fy - 1);
      out[y * size + x] = ((n0 + (n1 - n0) * wx) * (1 - wy) + (n2 + (n3 - n2) * wx) * wy) * 1.5; } }
  return out;
}
/** R: billowy fbm for clouds, G: smooth fbm, B: fine fbm, A: another smooth fbm. 0..1 with mean about .5 */
export function cloudNoise(size = 256): THREE.DataTexture {
  const d = new Uint8Array(size * size * 4), add = (ch: number, f: number[], a: number[], seed: number, billow = false) => {
    const s = new Float32Array(size * size); f.forEach((fr, k) => { const p = perlin(size, fr, seed + k); for (let i = 0; i < s.length; i++) s[i] += (billow ? .55 - Math.abs(p[i]) * 1.6 : p[i]) * a[k]; });
    for (let i = 0; i < s.length; i++) d[i * 4 + ch] = Math.max(0, Math.min(255, 127.5 + s[i] * 127.5));
  };
  add(0, [6, 12, 24, 48], [.75, .4, .22, .12], 11, true); add(1, [4, 8, 16], [.7, .35, .18], 23); add(2, [32, 64], [.6, .4], 37); add(3, [5, 10, 20], [.7, .35, .18], 51);
  const t = new THREE.DataTexture(d, size, size, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
/** Tileable water ripples: a sum of random directional waves with a wind sea spectrum. RG = slope, B = height, A = steepness for foam. */
export function rippleTexture(size = 256): THREE.DataTexture {
  const r = rng(7), h = new Float32Array(size * size), sx = new Float32Array(size * size), sy = new Float32Array(size * size), T = Math.PI * 2;
  for (let k = 0; k < 90; k++) {
    const len = Math.pow(r(), 1.6) * 21 + 1.5, a = (r() - .5) * 2.6 + .5, fx = Math.round(Math.cos(a) * len), fy = Math.round(Math.sin(a) * len), f = Math.hypot(fx, fy); if (!f) continue;
    const amp = 1 / Math.pow(f, 1.15), ph = r() * T; const cx = new Float32Array(size), sxn = new Float32Array(size); for (let x = 0; x < size; x++) { cx[x] = Math.cos(x / size * fx * T); sxn[x] = Math.sin(x / size * fx * T); }
    for (let y = 0; y < size; y++) { const b = y / size * fy * T + ph, cb = Math.cos(b), sb = Math.sin(b); for (let x = 0, i = y * size; x < size; x++, i++) { const s = sxn[x] * cb + cx[x] * sb, c = cx[x] * cb - sxn[x] * sb; h[i] += s * amp; sx[i] += c * amp * fx; sy[i] += c * amp * fy; } }
  }
  const d = new Uint8Array(size * size * 4), c = (v: number) => Math.max(0, Math.min(255, 127.5 + v * 127.5));
  for (let i = 0; i < h.length; i++) { d[i * 4] = c(sx[i] * .09); d[i * 4 + 1] = c(sy[i] * .09); d[i * 4 + 2] = c(h[i] * .35); d[i * 4 + 3] = c(Math.hypot(sx[i], sy[i]) * .1 - 1); }
  const t = new THREE.DataTexture(d, size, size, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
