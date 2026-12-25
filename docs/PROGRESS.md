# Progress and handoff

Read this first when resuming. Each owner keeps `docs/progress/<dir>.md` current: Done, Next, Known problems.

## State
- [x] Map pipeline (`tools/pipeline`): fetch 20 s, build 60 s. Needs a Python venv with `tools/pipeline/requirements.txt`.
- [x] Engine core, contracts, headless screenshot tool, tests
- [x] Wave 1 first pass: all seven systems boot together without errors (2026-12-25 10:00 UTC)
- [x] Wave 1: all seven systems finished (2026-12-25 11:00 UTC), details in `docs/progress/*.md`
- [x] Optional Google 3D Tiles mode (`src/google`), alignment tested offline only: no key here to test the live service
- [x] `node tools/pack.mjs` builds `dist-pack/` for the claude.ai artifact (binaries wrapped as JSON so shared links work)
- [x] Integration: 23 tests, two 70 s drives through traffic, police arrest, boat, scooter lock, packaged build under strict host rules (`node tools/hosttest.mjs`)
- [x] Automatic picture quality (`src/core/auto.ts`): starts on high (phones: low), steps down below 38 fps until the player picks a level
- [ ] Never measured on a real graphics card or phone, and nobody has listened to the sound: act on the user's feedback first
- [ ] LiDAR building heights from wms.geonorge.no: postponed. The user will allow the host later on (2026-12-25); wait for them, do not prompt.
- [ ] Wishes: passengers in trams, dog walkers, better bus model, walkable passages at Bryggen, fountain in Lille Lungegårdsvann, map border zone, street trees hiding the station and Mariakirken
- [x] Playing together through the artifact's room (`src/net`, 2026-12-25), no chat at the user's wish. Declared capabilities: `room`, `user` with `profile`. Not yet tried between two real computers.
- Missions: **dropped for now** at the user's request (2026-12-25). Do not build them unless asked again.
- [x] First playable build in the private artifact 61ffad60-b111-4dc9-a173-a847fbee38aa. Update: `node tools/pack.mjs`, `node tools/hosttest.mjs .shots/h.png`, then publish every file in `dist-pack.files.json` with mode replace (file names contain hashes)

## Decision: stay a browser game (2026-12-25)
User asked to choose between browser and Unreal/Godot. Chosen: browser (three.js).
- The city is generated from ~10 MB of map data at load time, so size is not the limit; the 50 MB budget is only for the web link.
- The build container has no GPU and ~29 GB free disk: Unreal cannot be installed or tested there, and only Godot 3.5 is packaged.
- If more detail is wanted: wrap the same game as a desktop app with a larger texture/model pack (no 50 MB budget).
- If Unreal is wanted later: `tools/pipeline` output (terrain, footprints, road and rail graph, trees) and the GLB models carry over; game code does not. Needs the user's own gaming PC.

## Known map problems
- Sotraveien bridge ramp at (-3992,3062), ~100 m from the west edge, rises 1 m in 2.5 m; its junction with Knappetunnelen is not drivable. The outer ~110 m should be a border zone the player is turned back from (not built yet).

## How to resume after a limit reset
The scheduled task for automatic continuation was deleted when the first build was ready (2026-12-25).
1. `git pull`, `npm install`, `npm test`, then `node tools/shot.mjs .shots/now.png "nomenu=1"`.
2. Read `docs/progress/*.md`; continue the first unfinished item of each.
3. Source assets are not in git. Rocketbox avatars: `git clone --depth 1 https://github.com/microsoft/microsoft-rocketbox`. Openly licensed models: Objaverse on Hugging Face. Blender: `apt-get install blender python3-numpy`.
