# Progress and handoff

Read this first when resuming. Each owner keeps `docs/progress/<dir>.md` current: Done, Next, Known problems.

## State
- [x] Map pipeline (`tools/pipeline`): fetch 20 s, build 60 s. Needs a Python venv with `tools/pipeline/requirements.txt`.
- [x] Engine core, contracts, headless screenshot tool, tests
- [ ] Wave 1: ground, city, env, vehicles, traffic, people, ui (parallel subagents, one per directory)
- [x] Optional Google 3D Tiles mode (`src/google`), alignment tested offline only: no key here to test the live service
- [x] `node tools/pack.mjs` builds `dist-pack/` for the claude.ai artifact (binaries wrapped as JSON so shared links work)
- [ ] Wave 2: integration, balancing, performance, LiDAR building heights if the hosts get allowed
- Missions: **dropped for now** at the user's request (2026-12-25). Do not build them unless asked again.
- [ ] Publish build

## How to resume after a limit reset
1. `git pull`, `npm install`, `npm test`, then `node tools/shot.mjs .shots/now.png "nomenu=1"`.
2. Read `docs/progress/*.md`; continue the first unfinished item of each.
3. Source assets are not in git. Rocketbox avatars: `git clone --depth 1 https://github.com/microsoft/microsoft-rocketbox`. Openly licensed models: Objaverse on Hugging Face. Blender: `apt-get install blender python3-numpy`.
