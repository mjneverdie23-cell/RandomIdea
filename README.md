# Raptor Strike

A **tactical dinosaur shooter** built in **Godot 4.7**: Counter-Strike's round and objective
structure, hero-shooter character classes, dinosaurs instead of humans.

It is a single-player prototype against bots, and every system is built to be extended.
All art and sound was generated for this project by the scripts in `tools/`. The only
third-party asset is the interface font, Barlow Condensed (SIL Open Font License,
`assets/ui/fonts/OFL.txt`).

```bash
# open the folder in Godot 4.7 and press F5, or:
godot --headless --path . --import                          # once, after cloning
godot --path .                                              # play
godot --headless --path . res://tests/test_main.tscn         # 123 tests, ~75s
godot --headless --path . res://tools/headless_match.tscn -- --verbose   # simulate a whole match
```

**[HANDBOOK.md](HANDBOOK.md) explains how to change everything** - models, classes, weapons,
prices, the map, round rules, UI, audio, bots - naming the exact file for each change.

## What's implemented

| Area | State |
|---|---|
| **Map** | "Amber Basin", a Jurassic river canyon: three lanes, mid, two bomb sites, raised terraces, cover. Authored as walkable rectangles; walls, navigation **and** the cliffs and jungle are generated from them |
| **Movement** | `CharacterBody3D` controller: acceleration, sprint, crouch (with headroom check), jump, gravity, ramps, fall damage |
| **Classes** | Tank (Ankylo), Sniper (Ptera), Assassin (Raptor), Ranger (Para), Bruiser (Rex) - each with its own model, stats, hitbox, ability pair and shop |
| **Abilities** | 10 abilities on cooldowns, driven by a stacking status-effect system (shields, dashes, scans, heals, buffs, camouflage) |
| **Weapons** | 25 guns, each modelled on a different real one, plus claws and 5 pieces of gear. Hitscan with spread, recoil, falloff, armour penetration, fire modes (auto/semi/burst/melee), magazine and shell-by-shell reloads, suppressors, scopes, shotgun pellets, physics grenades |
| **Teams** | Two persistent teams; attacker/defender sides swap at halftime |
| **Bomb** | Carrier, drop, pickup, plant on either site, interruptible plant and defuse, fuse, defuse kit, blast damage |
| **Rounds** | Warmup, buy (freeze), live, round end. Five win conditions, gear carry-over for survivors |
| **Game modes** | **PvP 5v5** and **Solo 1v1**, chosen in the main menu. You play against bots in both; there is no online play yet. A mode is one file in `data/modes/` |
| **Match** | 5v5: first to 13 round wins, sides switch after round 12, cap at 24, optional overtime. 1v1: first to 7, sides switch after round 6, one bomb site per round, equal money |
| **Economy** | Starting money, per-weapon kill rewards, win/loss income with a consecutive-loss bonus, objective rewards |
| **UI** | Main menu over the live map, tabbed settings (video, audio, controls with key rebinding, gameplay, crosshair), buy menu, armory, class picker, pause menu, scoreboard, match summary, and a HUD with radar, hit markers, damage direction, scope and kill feed |
| **Bots** | Fill both teams, buy per class, `NavigationAgent3D` pathing, vision cones and line of sight, burst fire, frags, plant and defuse, rotations between sites and grouped retakes. They do not use abilities yet |
| **Audio** | Event-driven, positional, one file per cue and per gun |

## Architecture in one line

`scripts/core` is the simulation, driven by one explicit tick order and talking to
everything else through the global `Events` signal hub; `scripts/ui`, `scripts/render`,
`autoload/audio_manager.gd` and `PlayerController` only read from it. Players and bots both
produce the same `Intent`, and all tuning lives in inspector-editable resources under `data/`.

See [HANDBOOK.md](HANDBOOK.md) §2-3 for the full map of the codebase.

## Where to swap things

- Dinosaurs -> `assets/models/characters/*.glb`, or `scripts/core/character_models.gd`
- Guns -> `assets/models/weapons/*.glb`, or `scripts/render/weapon_model.gd`
- Cover and scenery -> `assets/models/props/*.glb`, named by the map file
- Surfaces -> `scripts/render/material_library.gd`
- Sounds -> `assets/audio/<cue>.wav`
- Interface look -> `assets/ui/theme.tres` and `scenes/ui/hud.tscn`, both editable in the Godot editor

## Also in this repository

`web-prototype/` holds the earlier browser/three.js version of the same game. It still runs
(`npm start`), and the Godot port was built from it. It is not the main project.

`tactical-shooter-template/` is a separate, engine-portable **CS / Valorant-style template**
(5v5 bomb defusal with agents, economy, bots and full menus) implemented twice from one set of
shared rules and data: a **Unity 6** project and an **Unreal Engine 5** C++ project. See
[tactical-shooter-template/README.md](tactical-shooter-template/README.md).

`gem-match/` is a separate **Godot 4 match-3 puzzle game** with a gem theme: special gems,
cascades, eight levels, menus, saving and synthesised audio, with deliberately minimal
visuals. Open `gem-match/project.godot` on its own. See [gem-match/README.md](gem-match/README.md).

## Licence

MIT (see `LICENSE`).
