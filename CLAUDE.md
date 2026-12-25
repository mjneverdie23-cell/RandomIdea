# Bergen Open World

GTA-style open-world browser game in the real Bergen, Norway. Read `docs/ARCHITECTURE.md` (contracts, coordinates, budgets, test tool) and `docs/PROGRESS.md` (state, how to resume) first.

## Working rules (several agents share this checkout)
- Edit only the directories you own (table in ARCHITECTURE.md), plus `public/<models|textures|audio>/<yours>`, `tools/assets/<yours>`, `docs/progress/<yours>.md`, `docs/credits/<yours>.md`. `src/core` is shared: optional additions only.
- Commit early and often, only your own paths: `git add <paths> && git commit -m "..." -- <paths> && git push`. If `index.lock` exists, wait a second and retry. Never reset, stash, rebase, switch branch or force-push. Work can stop at any moment, so what is committed must run.
- Keep `docs/progress/<yours>.md` current (Done / Next / Known problems) so another session can take over.
- The machine has 4 cores and no GPU, shared by all. Keep commands under about a minute; split long ones. Stop only processes you started.
- Verify by looking: `node tools/shot.mjs ...` then open the picture. `npx tsc --noEmit` must stay clean for your files.
- Look at real Bergen for every choice: white timber houses with red-orange tile roofs, steep cobbled lanes, wet asphalt, dark fjord, seven green mountains, low clouds.
- Three-dimensional models only from CC0, CC-BY, MIT or similar sources, credited. Company, car and shop names are fictional. No child characters, no gore.
- Plain readable TypeScript, few comments, no new runtime dependencies without need.
