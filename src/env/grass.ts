/** Grass tufts, ferns and low bushes round the camera. The ground is split into 8 m tiles that wrap onto a fixed set of buffer slots. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { SURF } from '../core/world.ts';
import { crossCard } from './treegen.ts';
import { leafMaterial, leafUniforms } from './trees.ts';
import { rng } from './noise.ts';

const TILE = 8, SOFT = new Set<number>([SURF.grass, SURF.garden, SURF.forest, SURF.scrub, SURF.wetland, SURF.rock, SURF.dirt]), soft = (s: number) => SOFT.has(s);
export class Grass {
  private kinds: { m: THREE.InstancedMesh; per: number }[] = []; private K = 0; private owner: Int32Array = new Int32Array(0); private R = 0; private dens = 1;
  constructor(ctx: Ctx, map: THREE.Texture, group: THREE.Group) {
    const q = ctx.settings.quality; if (q === 'low') return; this.R = { low: 0, medium: 24, high: 40, ultra: 56 }[q]; this.dens = { low: 0, medium: 1.3, high: 2.4, ultra: 3 }[q]; this.K = Math.ceil(this.R / TILE) * 2 + 1; this.owner = new Int32Array(this.K * this.K).fill(-1);
    leafUniforms.uTuftR.value.set(this.R * .62, this.R * .95); const mat = leafMaterial(ctx, map, 'tuft', 'tuft', .55), add = (g: THREE.BufferGeometry, dens: number) => { const per = Math.ceil(TILE * TILE * dens), m = new THREE.InstancedMesh(g, mat, per * this.K * this.K); (m.instanceMatrix.array as Float32Array).fill(0); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.receiveShadow = true; m.name = 'grass'; group.add(m); this.kinds.push({ m, per }); };
    add(crossCard(6, 1.5, 3, .12), this.dens); add(crossCard(5, 1.7, 2, .22), this.dens * .22); add(crossCard(1, 1.5, 3, .3), this.dens * .13);
  }
  update(ctx: Ctx, all = false) {
    if (!this.K) return; const c = ctx.camera.position, ci = Math.floor(c.x / TILE), cj = Math.floor(c.z / TILE), h = this.K >> 1; let n = all ? 1e9 : 5; for (const k of this.kinds) k.m.instanceMatrix.clearUpdateRanges();
    for (let r = 0; r <= h && n > 0; r++) for (let j = -r; j <= r && n > 0; j++) for (let i = -r; i <= r; i += Math.abs(j) === r ? 1 : 2 * r || 1) { const a = ci + i, b = cj + j, s = (((b % this.K) + this.K) % this.K) * this.K + (((a % this.K) + this.K) % this.K), id = (a + 2048) * 4096 + b + 2048; if (this.owner[s] === id) continue; this.owner[s] = id; this.fill(ctx, a, b, s, id); if (--n <= 0) break; }
  }
  private fill(ctx: Ctx, a: number, b: number, slot: number, id: number) {
    const w = ctx.world, r = rng(id), cnt = [0, 0, 0], x0 = a * TILE, z0 = b * TILE, far = Math.abs(x0) > 4080 || Math.abs(z0) > 4080, clear = w.keepClear.filter(c => c.x > x0 - c.r && c.x < x0 + TILE + c.r && c.z > z0 - c.r && c.z < z0 + TILE + c.r);
    const put = (k: number, x: number, z: number, wd: number, ht: number) => { const K = this.kinds[k]; if (cnt[k] >= K.per) return; const A = K.m.instanceMatrix.array as Float32Array, o = (slot * K.per + cnt[k]++) * 16, t = r() * 6.283, co = Math.cos(t) * wd, si = Math.sin(t) * wd; A.fill(0, o, o + 16); A[o] = co; A[o + 2] = -si; A[o + 5] = ht; A[o + 8] = si; A[o + 10] = co; A[o + 12] = x; A[o + 13] = w.heightAt(x, z); A[o + 14] = z; A[o + 15] = 1; };
    if (!far) for (let i = 0, n = this.kinds[0].per; i < n; i++) {
      const x = x0 + r() * TILE, z = z0 + r() * TILE, s = w.surfaceAt(x, z), u = r(), patch = .5 + .5 * Math.sin(x * .13 + Math.sin(z * .09) * 2) * Math.cos(z * .11 + x * .05); if (s === SURF.water || w.shore(x, z) < .5 || clear.some(c => Math.hypot(x - c.x, z - c.z) < c.r) || w.onDeck(x, z, w.heightAt(x, z) - 1)) continue; if (s !== SURF.rock && !(soft(w.surfaceAt(x + 1.3, z)) && soft(w.surfaceAt(x - 1.3, z)) && soft(w.surfaceAt(x, z + 1.3)) && soft(w.surfaceAt(x, z - 1.3)))) continue;
      const wild = w.heights[Math.round((z + 4096) / 4) * 2049 + Math.round((x + 4096) / 4)] > 110;
      if (s === SURF.grass || s === SURF.garden) { if (w.buildingAt(x, z) >= 0) continue; const t = wild ? .3 + .25 * patch : .09 + .07 * u + (patch > .86 ? .14 : 0); put(0, x, z, wild ? .8 : .55, t); }
      else if (s === SURF.scrub || s === SURF.wetland) { if (u < .8) put(0, x, z, .8, .3 + .35 * patch); else if (u < .9) put(2, x, z, .7 + r() * .6, .35 + r() * .5); }
      else if (s === SURF.forest) { if (u < .16) put(1, x, z, .55 + r() * .5, .4 + r() * .45); else if (u < .26) put(2, x, z, .5 + r() * .7, .25 + r() * .45); else if (u < .36 + .55 * patch * patch) put(0, x, z, .6, .14 + .26 * patch); }
      else if ((s === SURF.rock || s === SURF.dirt) && wild && u < .3) put(u < .22 ? 0 : 2, x, z, .6, .2 + .25 * patch);
    }
    this.kinds.forEach((K, k) => { const o = slot * K.per * 16, A = K.m.instanceMatrix.array as Float32Array; A.fill(0, o + cnt[k] * 16, o + K.per * 16); K.m.instanceMatrix.addUpdateRange(o, K.per * 16); K.m.instanceMatrix.needsUpdate = true; });
  }
}
