# City progress
How it works: `index.ts` builds one mesh per 256 m chunk for all buildings at start (`base`) and trimmings per 96 m cell near the camera in 3 ms slices (`detail`). `building.ts` plans one building (materials, floors, window bays, party walls, shop edges). `roofs.ts`: gables from rectangles, hips from a shrinking outline that stops before it folds. `material.ts`: one shader for walls, windows, rooms behind glass, shop displays and signs. `config.ts`: texture layers and palettes. `landmarks.ts`: `setLooks` (per-building looks by id or name) and hand-built parts. Everything hangs under the scene group `city`. Textures: `tools/assets/city/textures.py`.
## Done
- 25k buildings with roofs, facades, doors, shopfronts, signs, awnings, balconies, dormers, chimneys; arcades on Torgallmenningen.
- Landmarks: Bryggen, Håkonshallen, Rosenkrantztårnet, Mariakirken, Johanneskirken, Domkirken, Korskirken, Nykirken, station, Grieghallen, theatre, Treet, Zachariasbryggen, music pavilion, Ulriken mast, market stalls, two monuments, Fløibanen and Fløien.
- `tests/city.test.ts`: no roof or wall leaves its footprint. `CITY_LIST=1` prints the offenders by type.
- Drive test (900 steps at 40 m/s, high, software machine): worst city frame 4.8 ms, mean 0.1 ms, about 70 city draw calls. `ctx.scene.getObjectByName('city').userData` holds `ms` and `max`.
## Next
- Fountain jet in Lille Lungegårdsvann. Eye-level check of Domkirken, Korskirken, Nykirken, Grieghallen, Treet, the mast, the stalls and KODE (looks set, not inspected closely).
- Walkable passages through the Bryggen fronts: the openings are painted, collision still uses the closed footprint.
## Known problems
- 2.8 M vertices for the whole city at 32 bytes: about 90 MB if every chunk is uploaded; chunks upload when first drawn and then free their CPU copy.
- Walls are single-sided: a free camera inside a building sees through them.
