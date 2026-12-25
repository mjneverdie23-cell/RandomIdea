/** Buildings: a base mesh per 256 m chunk for the whole city, plus trimmings around the camera built in small time slices. */
import * as THREE from 'three';
import type { Ctx, System } from '../core/types.ts';
import type { Building } from '../core/world.ts';
import { base, detail, plan } from './building.ts';
import { cityMaterial } from './material.ts';
import { Mesh } from './mesh.ts';
import { signTexture } from './signs.ts';
import { build, setLooks } from './landmarks.ts';

const CHUNK = 256, CELL = 96, RADIUS = { low: 110, medium: 190, high: 290, ultra: 420 } as const;
export function create(): System {
  const group = new THREE.Group(); group.name = 'city'; const chunks: { mesh: THREE.Mesh; x: number; z: number; r: number }[] = [], cells = new Map<number, Building[]>(), live = new Map<number, THREE.Mesh | null>(), work = new Mesh();
  let mat: THREE.Material, job: { key: number; list: Building[]; i: number } | null = null, tick = 0; const keyOf = (cx: number, cz: number) => (cz + 64) * 256 + cx + 64;
  const add = (m: Mesh, mt: THREE.Material): THREE.Mesh | null => { const o = m.build(mt); if (o) { group.add(o); o.updateMatrixWorld(true); } return o; };
  return {
    name: 'city',
    async init(ctx: Ctx) {
      ctx.scene.add(group); setLooks(ctx.world); mat = await cityMaterial(ctx, signTexture()); const by = new Map<number, Building[]>(), W = ctx.world;
      for (const b of W.buildings) { if (b.hidden) continue; const x = (b.minX + b.maxX) / 2, z = (b.minZ + b.maxZ) / 2, k = keyOf(Math.floor(x / CHUNK), Math.floor(z / CHUNK)), q = keyOf(Math.floor(x / CELL), Math.floor(z / CELL)); let l = by.get(k); if (!l) by.set(k, l = []); l.push(b); l = cells.get(q); if (!l) cells.set(q, l = []); l.push(b); }
      let t = performance.now(), bad = 0, v = 0, tr = 0; const m = new Mesh();
      for (const l of by.values()) { m.reset(); for (const b of l) { const nv = m.nv, ni = m.ni; try { base(plan(b, W), m, W); } catch (e) { m.nv = nv; m.ni = ni; if (!bad++) console.error('building', b.id, e); } } v += m.nv; tr += m.ni / 3; const o = add(m, mat); if (o) { chunks.push({ mesh: o, x: o.position.x, z: o.position.z, r: o.geometry.boundingSphere!.radius * o.scale.x }); } if (performance.now() - t > 60) { await new Promise(r => setTimeout(r)); t = performance.now(); } }
      for (const o of build(ctx, mat, group)) chunks.push({ mesh: o as THREE.Mesh, x: o.position.x, z: o.position.z, r: (o as THREE.Mesh).geometry.boundingSphere!.radius * o.scale.x });
      console.info(`[city] ${chunks.length} chunks, ${v} vertices, ${tr} triangles, ${bad} failed`);
    },
    late(_dt, ctx) { const t = performance.now(); stream(ctx); const ms = performance.now() - t, u = group.userData; u.ms = ms; if (ms > (u.max ?? 0)) u.max = ms; },
  };
  function stream(ctx: Ctx) {
      const c = ctx.camera.position, D = ctx.settings.drawDistance * 1.15; if (tick++ % 8 === 0) for (const k of chunks) k.mesh.visible = Math.hypot(k.x - c.x, k.z - c.z) - k.r < D;
      const R = RADIUS[ctx.settings.quality], cx = Math.floor(c.x / CELL), cz = Math.floor(c.z / CELL), n = Math.ceil(R / CELL), t0 = performance.now();
      if (tick % 20 === 1) for (const [k, o] of live) { const x = (k % 256 - 64 + .5) * CELL, z = (Math.floor(k / 256) - 64 + .5) * CELL; if (Math.hypot(x - c.x, z - c.z) > R + CELL * 1.6) { if (o) { group.remove(o); o.geometry.dispose(); } live.delete(k); } }
      do {
        if (!job) { let bk = -1, bd = R + CELL * .5; for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) { const k = keyOf(cx + i, cz + j); if (live.has(k) || !cells.has(k)) continue; const d = Math.hypot((cx + i + .5) * CELL - c.x, (cz + j + .5) * CELL - c.z); if (d < bd) { bd = d; bk = k; } } if (bk < 0) return; job = { key: bk, list: cells.get(bk)!, i: 0 }; work.reset(); }
        while (job.i < job.list.length && performance.now() - t0 < 3) { const b = job.list[job.i++]; try { detail(plan(b, ctx.world), work, ctx.world); } catch { /* reported by the base pass */ } }
        if (job.i >= job.list.length) { live.set(job.key, add(work, mat)); job = null; }
      } while (performance.now() - t0 < 3);
  }
}
