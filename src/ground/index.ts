import * as THREE from 'three';
import type { Ctx, System } from '../core/types.ts';
import { Baker } from './bake.ts';
import { portals, buildLines, buildShore, buildSpans, buildStairs } from './build.ts';
import { Furniture } from './furniture.ts';
import { sharedUniforms } from './material.ts';
import { Streets } from './streets.ts';
import { Cells, structureMaterial } from './structures.ts';
import { CFG, Terrain } from './terrain.ts';
import { loadDetail, makeMaps } from './textures.ts';

/** Everything below people's feet: terrain, streets, bridges, tunnels, quays, walls, stairs and street furniture. */
export function create(): System {
  let terrain: Terrain, near: Cells, far: Cells, furniture: Furniture;
  return {
    name: 'ground',
    async init(ctx: Ctx) {
      const root = new THREE.Group(); root.name = 'ground'; ctx.scene.add(root); const q = ctx.settings.quality, log = (s: string, t: number) => { if (ctx.params.has('gdebug')) console.info(`[ground] ${s} ${(performance.now() - t).toFixed(0)} ms`); };
      let t = performance.now(); const detail = await loadDetail(q === 'low' ? 2 : 8); log('textures', t); t = performance.now();
      const maps = makeMaps(ctx.world, detail); log('maps', t); t = performance.now(); const streets = new Streets(ctx.world, ctx.roads, maps); log(`streets, ${streets.lamps.length} lamps`, t);
      const shared = sharedUniforms(ctx, detail, maps, q === 'low' ? 60 : q === 'medium' ? 90 : 130), baker = new Baker(ctx.renderer, streets, detail, maps, CFG[q].near); terrain = new Terrain(ctx, baker, shared); root.add(terrain.group);
      if (!ctx.scene.getObjectByName('water')) { const w = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x16303c, roughness: .18 })); w.name = 'ground-water'; root.add(w); }
      t = performance.now(); const mat = structureMaterial(ctx, shared), D = ctx.settings.drawDistance; near = new Cells(128, Math.min(420, D * .16), mat, 'near'); far = new Cells(384, Math.min(2200, D * .8), mat, 'far'); root.add(near.group, far.group);
      buildSpans(ctx.world, ctx.roads, maps, { near, far }); for (const p of portals) ctx.world.keepClear.push({ x: p.x, z: p.z, r: p.car ? 11 : 7 }); const moor: number[][] = []; buildShore(ctx.world, { near, far }, (x, y, z) => moor.push([x, y, z])); buildLines(ctx.world, ctx.roads, { near, far }); buildStairs(ctx.world, ctx.roads, { near, far }); log('structures', t);
      t = performance.now(); furniture = new Furniture(ctx, streets, mat, far); for (const [x, y, z] of moor) furniture.put('mooring', x, z, 0, y); root.add(furniture.group); log('furniture', t);
      (window as any).__ground = { terrain, streets, baker, portals, furniture, near, far };
    },
    late(dt, ctx) { const p = ctx.camera.position; terrain.update(); near.update(p); far.update(p); furniture.update(dt); },
  };
}
