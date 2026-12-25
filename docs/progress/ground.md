# Ground (`src/ground`)
Everything it draws hangs under the group `ground` in the scene.

| file | what |
|---|---|
| `textures.ts` | 16 scanned detail layers (albedo+height, normal), ground types (layer + tint), shoreline field, far colour, 8 m land cover |
| `streets.ts` | road graph + map areas -> flat primitives per tile: capsules, corner fillets, polygons, markings, lamps |
| `bake.ts` | GPU baker: one square -> colour + lamp light (mip-mapped) and, near the camera, material layer + kerb distance |
| `material.ts` | terrain shader: baked colour x detail, kerbs, rock on slopes, puddles, snow, lamp pools; cut-outs through the shoreline field |
| `terrain.ts` | quadtree of 64..2048 m squares, texture streaming (1 bake per frame), quality table `CFG` |
| `structures.ts` | `Mesh3` builder, one masonry/steel/wood/deck material, lazy cells |
| `build.ts` | quays, banks, bridges, tunnels + portals, walls/fences/hedges, stairs, colliders |
| `furniture.ts` | instanced lamps, benches, shelters, bins... with colliders, knock-over, lamp halos, power lines |

Debug: `&gdebug=1` prints boot timings; `window.__ground` has terrain, baker, streets, portals, furniture.

## Done
Terrain, baked streets, markings, kerbs, wet and snowy look, quays, bridges, tunnels, stairs, walls, street furniture.
