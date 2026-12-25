# Bergen Open World: architecture

Browser game: Vite + TypeScript + three.js (WebGL2). Real Bergen, 8 x 8 km, built from open data.

## Run
`npm install`, `npm run dev`, open http://127.0.0.1:5173. `npm run check` type-checks, `npm test` tests the map data and queries.

## World frame
Metres. +x east, +y up, **+z south**, origin at Torget (60.3930 N, 5.3240 E). Sea level y = 0. World is -4096..4096.
Heading: radians, 0 = north (-z), clockwise. forward = (sin h, 0, -cos h). Models have their nose on -z, so `object.rotation.y = -h`.

Useful places (x,z): Torget 60,-110 · Bryggen quay -40,-420 · Torgallmenningen -12,56 · Lille Lungegårdsvann 230,280 · Bergen station 530,330 · Grieghallen 220,450
Johanneskirken -260,480 · Nordnes tip -1200,-830 · Puddefjordsbroen -370,980 · Fløyen top 990,-300 · Danmarks plass 740,1960 · Ulriken top 3480,1720 · Store Lungegårdsvann 1000,1300

## Code layout and ownership
| dir | owner | what |
|---|---|---|
| `src/core` | lead | contracts (`types.ts`), `world.ts` (height, water, collision, bridges), `roads.ts` (graph, A*), input, events, state, assets, shading |
| `src/ground` | ground | terrain, road surfaces and markings, bridges, tunnels, quays, street furniture |
| `src/city` | city | buildings, roofs, facades, landmarks, streaming |
| `src/env` | env | sky, sun, weather, water, trees, distant mountains, post-processing |
| `src/vehicles` | vehicles | vehicle models, physics, e-scooter rental, boats, damage |
| `src/traffic` | traffic | AI cars, parked cars, signals, Bybanen, trains, ferries, Fløibanen, Ulriksbanen |
| `src/people` | people | avatars, player controller, camera, pedestrians |
| `src/net` | net | playing together: shared vehicles, friends, name tags, menu page (`docs/progress/net.md`) |
| `src/ui` | ui | HUD, minimap, map, menus, phone, missions, audio, saves |
| `tools/pipeline` | lead | open data -> `public/data` |
| `tools/assets/<dir>` | each owner | Blender / texture scripts that made `public/models`, `public/textures`, `public/audio` |

Each `src/<dir>/index.ts` exports `create(): System`. `init(ctx)` runs in the order env, ground, city, vehicles, traffic, people, ui; then assign your service (`ctx.vehicles = ...`).
A system that throws is skipped and replaced by a stub, so the game always boots.

## Data (`public/data`, raw-deflate; loaded by World / RoadGraph)
terrain 2049^2 at 4 m · watersdf 4096^2 at 2 m · surface 4096^2 at 2 m (`SURF` codes) · buildings 25k · roads and rails graph · areas (park, plaza, pitch, parking...) · props · lines (walls, fences, hedges) · trees 73k · canopy 512^2 · terrain_far 501^2 over 48 km · ferries (routes) · pois.

## Testing without a GPU
`node tools/shot.mjs out.png "<url params>" [--eval js] [--keys KeyW] [--wait n] [--size WxH]` boots the game headless, prints errors and render stats and saves a picture. Read its header.
URL params: `q=low|medium|high|ultra`, `sys=env,ground` (only these systems), `fly=1`, `pos=x,z`, `alt=` (above ground) or `y=`, `yaw=`, `pitch=` (degrees), `hour=`, `weather=clear|cloudy|overcast|rain|storm|fog|snow`, `nomenu=1`.
Software GL is slow: use 960x540 or smaller, `--wait 3`, only the systems you need, and check logic with `__sim(n)` (no drawing) or node tests.

## Budgets (high quality, whole frame)
60 fps on a mid-range laptop GPU: at most ~1200 draw calls and ~3 M triangles. ground 200 calls, city 300, env 150, vehicles + traffic 350, people 150. No per-frame allocation in hot loops. Boot under 10 s.
Download (`public/`) total 50 MB, at most 200 files: data 11 MB, people 14, vehicles 11, city+ground textures 8, env 3, audio 3.

## Rules
- Load files only through `core/assets.ts` / `core/data.ts`.
- Lit materials go through `applyEnv` (core/shading.ts) so rain and snow affect them.
- Core files: add optional things only; anything else, ask the lead.
- Real street and landmark names are fine; companies, car makes and shop names are fictional. No child characters. No gore.
- Every third-party asset gets a line (title, author, licence, URL) in `docs/credits/<dir>.md`. Only CC0, CC-BY, MIT or similar; nothing NC or ND.
