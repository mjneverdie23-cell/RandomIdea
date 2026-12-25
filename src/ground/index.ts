import * as THREE from 'three';
import type { Ctx, System } from '../core/types.ts';
import { HALF, N } from '../core/world.ts';
/** Placeholder: coarse untextured terrain so other systems have something to stand on. */
export function create(): System {
  return { name: 'ground', init(ctx: Ctx) {
    const S = 8, n = (N - 1) / S + 1, g = new THREE.PlaneGeometry(2 * HALF, 2 * HALF, n - 1, n - 1); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, ctx.world.isWater(p.getX(i), p.getZ(i)) ? -2 : ctx.world.heightAt(p.getX(i), p.getZ(i)) - .1); g.computeVertexNormals();
    ctx.scene.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x6f7a5c })));
    const w = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x24465c, roughness: .2 })); ctx.scene.add(w);
  } };
}
