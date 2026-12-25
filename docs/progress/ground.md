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
Checked (25 Dec): Haukelandtunnelen, Munkebotntunnelen, Nygårdstunnelen, Puddefjordsbroen and Nygårdsbroen driven end to end with `__sim`, no damage. 30 s at 60 km/h (high): worst frame 8.6 ms CPU for env + ground together, terrain worst 7.1 ms, 41 bakes, no unbaked 64 m square within 60 m. Tile textures 174 MB + about 85 MB fixed maps.
Not measured: GPU time of a bake (no GPU here). If it shows as hitches, lower `caps`/`near` in `CFG` (`terrain.ts`).

## Next
- Models from open libraries for statues; murals and graffiti are skipped (they belong on walls).
- Bus lane text, bike symbols, speed humps, gates and lift gates (`gate`, `lift_gate` props are unused).
- Real shapes for slip-road merges inside tunnels: floors of two lanes can differ by up to 1 m in the map data (Damsgårdstunnelen -604,1250; Nygårdstunnelen 22,814).

## Known problems
- Sidewalks are flat: the kerb is shading only, because `world.groundAt` has no kerb height.
- The last 78 m of Nygårdsbroen (636,1173 to 645,1126) lie 0.6 to 2.3 m under the terrain in the data; the deck is drawn at terrain height there so cars do not float.
- Undergrowth from env can hang over the cut in front of a tunnel mouth (seen at Haukelandtunnelen, 1945,2271).
- Headroom under streets that cross shallow underpasses can be as low as 1.9 m.
