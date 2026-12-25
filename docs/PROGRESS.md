# Progress and handoff

Read this first when resuming. Each owner keeps `docs/progress/<dir>.md` current: Done, Next, Known problems.

## State
- [x] Map pipeline (`tools/pipeline`): fetch 20 s, build 60 s. Needs a Python venv with `tools/pipeline/requirements.txt`.
- [x] Engine core, contracts, headless screenshot tool, tests
- [x] Wave 1 first pass: all seven systems boot together without errors (2026-12-25 10:00 UTC)
- [ ] Wave 1 finishing, group A (running from 10:05 UTC): vehicles (rental scooters, car models, boats), traffic (trains, Fløibanen, gondola, soak test), people (start position, police, combat, riders), env (far mountains, light, grass, post-processing)
- [ ] Wave 1 finishing, group B (after A): ground (street furniture, lamps, stairs check), city (landmark polish, white timber colours, night), ui (audio, phone, touch, shops)
- [x] Optional Google 3D Tiles mode (`src/google`), alignment tested offline only: no key here to test the live service
- [x] `node tools/pack.mjs` builds `dist-pack/` for the claude.ai artifact (binaries wrapped as JSON so shared links work)
- [ ] Wave 2: integration, balancing, performance, LiDAR building heights if the hosts get allowed
- Missions: **dropped for now** at the user's request (2026-12-25). Do not build them unless asked again.
- [ ] Publish build

## Decision: stay a browser game (2026-12-25)
User asked to choose between browser and Unreal/Godot. Chosen: browser (three.js).
- The city is generated from ~10 MB of map data at load time, so size is not the limit; the 50 MB budget is only for the web link.
- The build container has no GPU and ~29 GB free disk: Unreal cannot be installed or tested there, and only Godot 3.5 is packaged.
- If more detail is wanted: wrap the same game as a desktop app with a larger texture/model pack (no 50 MB budget).
- If Unreal is wanted later: `tools/pipeline` output (terrain, footprints, road and rail graph, trees) and the GLB models carry over; game code does not. Needs the user's own gaming PC.

## Known map problems
- Sotraveien bridge ramp at (-3992,3062), ~100 m from the west edge, rises 1 m in 2.5 m; its junction with Knappetunnelen is not drivable. The outer ~110 m should be a border zone the player is turned back from (not built yet).

## How to resume after a limit reset
The user asked for automatic continuation (2026-12-25): a scheduled task named "Fortsett Bergen-spillet" wakes the lead session at 01:10, 06:10, 15:10 and 20:10 UTC. Delete it when the game is published.
1. `git pull`, `npm install`, `npm test`, then `node tools/shot.mjs .shots/now.png "nomenu=1"`.
2. Read `docs/progress/*.md`; continue the first unfinished item of each.
3. Source assets are not in git. Rocketbox avatars: `git clone --depth 1 https://github.com/microsoft/microsoft-rocketbox`. Openly licensed models: Objaverse on Hugging Face. Blender: `apt-get install blender python3-numpy`.
