# People
Files: `player.ts` (controller, vehicles, damage, respawn), `camera.ts`, `avatars.ts` (mesh and clip library, instanced crowd renderer with a baked bone texture), `figure.ts` (single skinned figure, stand-in), `peds.ts` (crowd), `combat.ts`, `police.ts`, `riders.ts` (drivers), `lines.ts` (remarks). Asset build: `tools/assets/people` (avatars.py and anims_fbx.py in Blender, then atlas.py, pack_avatars.py, build_anims.py).

## Done and tested
- Walk, sprint with stamina, jump, slopes and stairs (57 of 64 mapped stair runs, the rest go through buildings), swim, climb out, fall damage, tumble, death (Haukeland), arrest (police station).
- Third, first, chase, look-back and cinematic cameras.
- Enter, drive, leave and steal vehicles; seated, riding and scooter poses; drivers visible within 42 m.
- 24 avatars, 39 clips, 5.7 MB. Crowd of about 62 at density 1: 0.14 ms per frame, no foot sliding, under 0.2 % of samples inside a wall, car or each other.
- Rain: umbrellas and coloured jackets. Talk, phone, photo, bench, stops, jog, dodge, flee, cower, fight, knocked down and get up.
- Fists, pistol (hold right mouse, left shoots), pickups at seven places.
- Police: witnesses, 0-5 stars, search area, officers on foot, armed from 3 stars, pursuit cars, arrest.

## Known problems
- Pursuit cars take about 25 s to reach a fast driver, and sometimes stop behind traffic.
- Sports car: the driver's head comes close to the roof.
- Phones and pistols held by pedestrians are simple boxes; no dog walkers yet (Rocketbox has rigged dogs without clips).
- Boarding people do not enter trams; they wait at stops and walk away.
- No police boat.

## Next
Dog walkers, passengers in trams, wrecks blocking police, voice sounds (`voice_m`, `voice_f` are played but not in the sound bank).
Debug in the console: `__police.set(3)`, `__combat.give('pistol')`, `__crowd.list`.
