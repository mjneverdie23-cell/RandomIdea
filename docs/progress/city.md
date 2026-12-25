# City progress
How it works: `index.ts` chunks (256 m base meshes for all buildings, 96 m trimming meshes near the camera, 3 ms per frame), `building.ts` plan/base/detail per building, `roofs.ts` gables from rectangles and hips from a shrinking outline, `material.ts` one shader for walls, windows, interiors and signs, `config.ts` layer tables and palettes, `signs.ts` sign atlas. Textures: `tools/assets/city/textures.py`.
## Done
All 25k buildings with roofs, facades, doors, shopfronts, signs, balconies.
## Next
Landmarks (Bryggen first), polish of materials in rain and at night, vertex memory.
## Known problems
See Next.
