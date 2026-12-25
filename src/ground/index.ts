import * as THREE from 'three';
import type { Ctx, System } from '../core/types.ts';
import { Baker } from './bake.ts';
import { sharedUniforms } from './material.ts';
import { Streets } from './streets.ts';
import { CFG, Terrain } from './terrain.ts';
import { loadDetail, makeMaps } from './textures.ts';

/** Everything below people's feet: terrain, streets, bridges, tunnels, quays, walls, stairs and street furniture. */
export function create(): System {
  let terrain: Terrain;
  return {
    name: 'ground',
    async init(ctx: Ctx) {
      const root = new THREE.Group(); root.name = 'ground'; ctx.scene.add(root); const q = ctx.settings.quality, log = (s: string, t: number) => { if (ctx.params.has('gdebug')) console.info(`[ground] ${s} ${(performance.now() - t).toFixed(0)} ms`); };
      let t = performance.now(); const detail = await loadDetail(q === 'low' ? 2 : 8); log('textures', t); t = performance.now();
      const maps = makeMaps(ctx.world, detail); log('maps', t); t = performance.now(); const streets = new Streets(ctx.world, ctx.roads, maps); log(`streets, ${streets.lamps.length} lamps`, t);
      const shared = sharedUniforms(ctx, detail, maps, q === 'low' ? 60 : q === 'medium' ? 90 : 130), baker = new Baker(ctx.renderer, streets, detail, maps, CFG[q].near); terrain = new Terrain(ctx, baker, shared); root.add(terrain.group);
      if (!ctx.scene.getObjectByName('water')) { const w = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x16303c, roughness: .18 })); w.name = 'ground-water'; root.add(w); }
      (window as any).__ground = { terrain, streets, baker };
    },
    late() { terrain.update(); },
  };
}
