# Raptor Strike - Modding & Development Handbook (Godot 4.7)

Everything you need to change this prototype without rewriting it.

Each section names **exactly which file to open**, shows a **concrete example**, and says
what else (if anything) is affected. Where a section says "nothing else changes", that is a
promise the architecture is meant to keep - if you find otherwise, that's a bug.

---

## Table of contents

1. [Open, run and test](#1-open-run-and-test)
2. [Project structure](#2-project-structure)
3. [Architecture in one page](#3-architecture-in-one-page)
4. [Changing the dinosaur models](#4-changing-the-dinosaur-models)
5. [Character classes: add, remove, change](#5-character-classes-add-remove-change)
6. [Class stats](#6-class-stats)
7. [Adding a new dinosaur (end to end)](#7-adding-a-new-dinosaur-end-to-end)
8. [Abilities](#8-abilities)
9. [Weapons: creating and adding](#9-weapons-creating-and-adding)
10. [Weapon tuning: damage, fire rate, ammo, reload, range, recoil](#10-weapon-tuning-damage-fire-rate-ammo-reload-range-recoil)
11. [Shop items and prices](#11-shop-items-and-prices)
12. [Starting money and economy rewards](#12-starting-money-and-economy-rewards)
13. [Round settings](#13-round-settings)
14. [Win conditions and game modes](#14-win-conditions-and-game-modes)
15. [Bomb: timer, plant, defuse](#15-bomb-timer-plant-defuse)
16. [Editing the map](#16-editing-the-map)
17. [Map art: props, cliffs, jungle and materials](#17-map-art-props-cliffs-jungle-and-materials)
18. [Adding bomb sites](#18-adding-bomb-sites)
19. [Adding a new map](#19-adding-a-new-map)
20. [Team rules](#20-team-rules)
21. [Changing the UI](#21-changing-the-ui)
22. [Sounds, music and VFX](#22-sounds-music-and-vfx)
23. [Bots](#23-bots)
24. [Input and controls](#24-input-and-controls)
25. [Events reference](#25-events-reference)
26. [Testing](#26-testing)
27. [Exporting a build](#27-exporting-a-build)
28. [Troubleshooting](#28-troubleshooting)

---

## 1. Open, run and test

**Requires Godot 4.7** (developed and verified against 4.7.2-stable). No addons, no C#,
no external dependencies. After cloning, let the editor import the assets once (or run
`godot --headless --path . --import`).

- **Play:** open this folder with the Godot project manager and press **F5**.
- **From the command line:**

```bash
godot --path .                                   # play
godot --path . -- --seed 7 --difficulty hard     # options go after the bare --
godot --headless --path . res://tests/test_main.tscn        # 123 tests, ~75s, exit code 0/1
godot --headless --path . res://tools/headless_match.tscn -- --verbose   # simulate a whole match
godot --path . res://tools/screenshot.tscn -- --out shot.png --autostart # capture a frame
```

**Command-line options** (always after a bare `--`):

| Option | Example | Effect |
|---|---|---|
| `--mode` | `--mode solo` | game mode: `pvp` (5v5) or `solo` (1v1), see §14 |
| `--seed` | `--seed 7` | repeatable match; without it every match is different |
| `--map` | `--map jurassic_basin` | map id from `Config.get_map()` |
| `--difficulty` | `--difficulty hard` | bot difficulty (`easy`/`normal`/`hard`) |
| `--class` | `--class TANK` | your starting class |
| `--debug` | `--debug` | on-screen readout: fps, phase, position, bot goals |

**Controls:** WASD move, Space jump, Ctrl crouch, Shift sprint, LMB fire, RMB aim,
R reload, **E hold** to plant/defuse/pick up the bomb, 1/2/3 weapon slots, V grenade,
Q/F abilities, B buy menu, Tab scoreboard, P overhead debug camera, Esc pause. All of these
can be changed in Settings -> Controls.

---

## 2. Project structure

```
project.godot                 autoloads, input map, physics (64 Hz), layers

autoload/                     singletons, loaded before everything else
  events.gd                   Events   - the global signal hub
  config.gd                   Config   - loads every data resource once
  settings.gd                 Settings - player preferences and key bindings (§21)
  game.gd                     Game     - points at the current MatchSession
  audio_manager.gd            AudioManager - event-driven cues

data/                         *** ALL TUNING LIVES HERE *** (.tres, inspector-editable)
  config/game_config.tres     match, round, bomb, economy, combat, movement
  config/bot_config.tres      bot difficulty and behaviour
  modes/*.tres                game modes: which rules each one changes (§14)
  weapons/*.tres              25 guns and the claws
  equipment/*.tres            5 pieces of gear
  classes/*.tres              5 dinosaur classes
  abilities/*.tres            10 abilities

assets/
  models/characters/          one rigged GLB per dinosaur, plus the first-person arms
  models/weapons/             one GLB per gun
  models/props|foliage|backdrop/   cover, plants, mountains and wildlife
  textures/  shaders/         shared surfaces, used through MaterialLibrary
  audio/                      one file per cue (§22)
  ui/                         theme, fonts, icons, rendered item and class pictures

scripts/
  config/                     the Resource *types* behind those .tres files
    game_config.gd  weapon_data.gd  equipment_data.gd  character_class_data.gd
    ability_data.gd  bot_config.gd
    map_definition.gd  map_area.gd  map_prop.gd  spawn_point_data.gd  bomb_site_data.gd
  core/                       the simulation
    match_session.gd          composition root: builds the world, owns the systems, ticks
    character.gd              CharacterBody3D: transform + components, no input, no rules
    character_models.gd       *** THE DINOSAUR SWAP POINT ***
    placeholder_capsule.gd    what a class without a model looks like
    character_visual.gd       mirrors simulation state onto whatever model is loaded
    intent.gd                 the one input contract players and bots share
    player_controller.gd      keyboard/mouse -> Intent, plus the camera
    view_model.gd             first-person arms and weapon
    world_query.gd            "who is near?", "can A see B?", "what does this ray hit?"
    ability_context.gd        the sandbox an ability runs inside
    status_effect.gd          one timed modifier
    game_enums.gd             every shared enum
    components/               health, inventory, effects, abilities
    weapons/                  weapon.gd (runtime state), grenade.gd
    world/                    compiled_map.gd (rasteriser), map_builder.gd (nodes)
    systems/                  combat, bomb, round, match, team, economy, shop, spawn
    ai/bot_brain.gd           perceive -> pick a goal -> path -> shoot
  abilities/                  one script per ability
  render/                     presentation only, never read by the simulation
    dinosaur_model.gd         poses the rig at runtime
    weapon_model.gd           *** THE WEAPON SWAP POINT ***
    material_library.gd       every shared material, by name
    combat_effects.gd         tracers, flashes, casings, impacts, explosions
    jurassic_dresser.gd       grows cliffs, ground and jungle around the map
    jurassic_skyline.gd       mountains, volcano, sauropods, pterosaurs
  ui/                         screens and HUD (§21)
  maps/jurassic_basin_map.gd  the map layout

scenes/
  main.tscn                   entry point: environment, sun, UI, spawns the MatchSession
  character.tscn              body, collider, visual holder, head, name tag
  ui/hud.tscn                 the HUD layout (edit this to restyle)
  ui/ui_root.tscn             HUD + screens

tests/                        123 tests, run headless (see §26)
tools/                        match simulator, screenshots, and the scripts that made the assets
web-prototype/                the earlier three.js prototype, kept for reference
```

---

## 3. Architecture in one page

```
        input (keyboard/mouse)                 BotBrain
                    \                            /
                     v                          v
                  +--------------------------------+
                  |            Intent              |   move, look, fire, use, abilities
                  +--------------------------------+
                                 |
                                 v
   +-------------------------------------------------------------------+
   |                MatchSession._physics_process(delta)                |
   |  bots think -> apply intents -> move bodies -> systems -> round    |
   +-------------------------------------------------------------------+
        |             |              |             |              |
    WorldQuery   CombatSystem   BombSystem   EconomySystem   RoundManager
   (raycasts,     (hitscan,     (plant/       (money)        (phases,
    proximity)     damage)       defuse)                      win rules)
        \_________________ Events (global signals) _________________/
                                 |
             +-------------------+--------------------+
             v                   v                    v
      HUD / menus          AudioManager       CharacterVisual,
                                              CombatEffects
```

Rules the codebase follows - keep them and extensions stay cheap:

1. **One tick order, written down once.** `MatchSession.tick()` runs think -> act -> move ->
   resolve -> round rules, every physics frame. No system schedules itself.
2. **Systems talk through `Events`,** not direct references. `EconomySystem` does not know
   `CombatSystem` exists; it listens for `character_died`.
3. **Players and bots are identical downstream of `Intent`.** Anything a bot can do, a
   player can do, and vice versa.
4. **Data over code.** Weapons, classes, abilities, prices, round rules and the map are
   resources and data, not `if` statements inside systems.
5. **The visual layer only reads.** `CharacterVisual`, `scripts/render`, the HUD and the audio
   never write simulation state. Headless runs skip the art completely and play the same match.
6. **`data/*.tres` is the source of truth for tuning.** `tools/generate_data.gd` can
   regenerate the defaults, but it is a "restore defaults" button, not a build step.

---

## 4. Changing the dinosaur models

Each class names a `model_key` in its resource (`data/classes/*.tres`): `dino_ankylo`,
`dino_ptera`, `dino_raptor`, `dino_para`, `dino_rex`. The game loads
`assets/models/characters/<model_key>.glb` for it.

**Recolour a dinosaur** - no modelling needed. On the class resource, under *Visuals*:
`hide_color`, `belly_color`, `accent_color` (crest, spikes, feathers) and `stripes` (0..1).

**Replace a model** - overwrite its GLB. Keep these bones, facing -Z, and it will walk, aim,
hold any gun and fall over without a single animation:

```
hips > chest > neck > head > jaw
hips > tail1 > tail2 > tail3
hips > thigh_L > shin_L > foot_L      (and _R)
chest > arm_L > fore_L > hand_L       (and _R)
```

There are no baked clips. `scripts/render/dinosaur_model.gd` solves the legs from how far the
body really moved, bends the spine towards the aim, and puts both hands on the weapon's grip
markers. That is why a new gun works with every dinosaur straight away.

**Use something completely different** (your own scene, `AnimationPlayer` clips, a store
asset) - register a factory early, for example at the top of `scripts/main.gd`:

```gdscript
CharacterModels.register(&"dino_raptor", func(class_data, team_color):
    return preload("res://my_raptor.tscn").instantiate())
```

The node may implement any of these, and `CharacterVisual` calls only what exists:

```gdscript
set_pose(pose: Dictionary)        # yaw, pitch, speed, crouching, airborne, aiming ...
play_animation(name: StringName)  # &"idle" | &"run" | &"jump" | &"fire" | &"death"
set_team_color(color: Color)
set_opacity(value: float)         # used by camouflage
```

`CharacterVisual.sync()` lists every key in `pose`. A class with neither a GLB nor a factory
is drawn as a labelled capsule, so gameplay never waits for art.

**Rebuild the shipped models** - they come from `tools/blender/build_characters.py`:

```bash
blender-python tools/blender/build_characters.py assets/models/characters dino_raptor
godot --headless --path . --import
godot --path . res://tools/pose_gallery.tscn -- --out poses.png    # every pose on one sheet
godot --path . res://tools/render_icons.tscn                       # refresh the portraits
```

`blender-python` is any Python that can `import bpy` (`pip install bpy`).

Notes:

- **The hitbox does not come from the model.** It comes from `hitbox_radius` /
  `hitbox_height` in the class resource. `tests/test_art.gd` checks that each head sits in
  the headshot zone.
- The first-person arms are `arm_left.glb` and `arm_right.glb`, tinted with the class hide.
- **No gameplay file changes.** `Character`, `MatchSession` and every system stay untouched.

---

## 5. Character classes: add, remove, change

### Add a class

1. **Duplicate a class resource.** In the FileSystem dock, right-click
   `data/classes/RANGER.tres` -> Duplicate -> `SUPPORT.tres`.
2. **Edit it in the inspector**: set `id` to `SUPPORT` (it must match the file name's intent
   and be unique), pick stats, allowed categories, abilities, and a `model_key`.
3. That's it. `Config` scans `data/classes/` at startup, so the new class appears in the
   class picker, gets its own filtered shop, and enters the bot class rotation.

To do the same in code (for example in `tools/generate_data.gd`):

```gdscript
var support := CharacterClassData.new()
support.id = &"SUPPORT"
support.display_name = "Stego"
support.species = "Stegosaurus"
support.role = "Support"
support.max_health = 115.0
support.move_speed = 5.3
support.hitbox_radius = 0.55
support.hitbox_height = 1.88
support.allowed_categories = [
    GameEnums.WeaponCategory.PISTOL, GameEnums.WeaponCategory.SMG,
    GameEnums.WeaponCategory.RIFLE, GameEnums.WeaponCategory.MELEE,
    GameEnums.WeaponCategory.EQUIPMENT] as Array[int]
support.abilities = [&"ability_field_dressing", &"ability_echo_call"] as Array[StringName]
support.bot_buy_priority = [&"rifle_apex", &"smg_swarm"] as Array[StringName]
support.model_key = &"dino_stego"
ResourceSaver.save(support, "res://data/classes/SUPPORT.tres")
```

### Remove a class

Delete its `.tres`. Then check nothing still references the id:

```bash
grep -rn "ASSASSIN" scripts/ tests/ data/
```

`Config.default_class_id()` falls back to `RANGER`, then to the first class found - make
sure at least one class survives.

### Change which weapons a class may buy

Edit `allowed_categories` on the class resource. For per-weapon control, set
`allowed_classes` on the weapon itself (empty = "any class whose categories allow it"):

```gdscript
sniper_longneck.allowed_classes = [&"SNIPER"]   # only snipers, ever
```

---

## 6. Class stats

**File: `data/classes/<CLASS>.tres`** (inspector), typed by
`scripts/config/character_class_data.gd`.

| Property | Meaning | Read by |
|---|---|---|
| `max_health` | hit points | `HealthComponent` |
| `max_armor` / `starting_armor` | armour cap / free armour each round | `HealthComponent` |
| `has_helmet_by_default` | free helmet | `HealthComponent` |
| `move_speed` | base walk speed (m/s) | `Character.target_speed()` |
| `jump_velocity` | jump impulse | `Character.tick_movement()` |
| `damage_taken_multiplier` | below 1.0 = tanky | `CombatSystem.apply_damage()` |
| `damage_dealt_multiplier` | above 1.0 = hits harder | `CombatSystem.apply_damage()` |
| `hitbox_radius` / `hitbox_height` | the capsule people shoot at | `Character.apply_class()` |
| `eye_height_fraction` | camera height as a fraction of hitbox height | `Character.eye_position()` |

Example - make the Tank slower but tougher: open `data/classes/TANK.tres` and set
`max_health = 175`, `move_speed = 4.2`, `damage_taken_multiplier = 0.75`.

Global movement feel (gravity, acceleration, friction, sprint/crouch multipliers, fall
damage) is in `data/config/game_config.tres` under **Movement** and applies to every class.

Changes take effect the next time `apply_class()` runs - that is, the next round or the
next match.

---

## 7. Adding a new dinosaur (end to end)

1. **Class data** - add `data/classes/<ID>.tres` with a unique `model_key` (§5).
2. **Abilities** - reuse existing ability ids or add new ones (§8).
3. **Model** - add `assets/models/characters/<model_key>.glb` (§4). Skip this and it gets a
   coloured capsule, which is fine while you prototype.
4. **Weapons** - set `allowed_categories`, and add class-specific guns if you want (§9).
5. **Bots** - set `bot_buy_priority` so bots buy sensibly. Nothing else: bots handle any
   class automatically.
6. **Portrait** - run `tools/render_icons.tscn`, or save a picture as
   `assets/ui/classes/<ID>.webp`.

No system file changes at any step.

---

## 8. Abilities

**Data: `data/abilities/*.tres`. Behaviour: `scripts/abilities/*.gd`.**

An ability is a Resource that extends `AbilityData` and overrides `activate()`. It receives
an `AbilityContext` - the only surface it may touch:

```gdscript
ctx.character                                   # the user
ctx.time                                        # simulation seconds
ctx.rng                                         # seeded RNG - never use randf() directly
ctx.characters_within(origin, radius, filter)   # filter: {"enemy_of":, "team":, "alive_only":}
ctx.has_line_of_sight(from_character, to_character)
ctx.apply_damage(target, amount, source)
```

Adding one:

```gdscript
# scripts/abilities/ability_ash_cloud.gd
class_name AbilityAshCloud
extends AbilityData

func activate(ctx: AbilityContext) -> void:
    for enemy in ctx.characters_within(ctx.character.global_position, radius, {"enemy_of": ctx.character}):
        enemy.effects.add(StatusEffect.new(&"ash_blind", duration, {
            "speed": 0.55, "spread": 2.5,
        }))
```

Then create the resource (inspector: New Resource -> AbilityAshCloud, save as
`data/abilities/ability_ash_cloud.tres`, set `id`, `cooldown`, `duration`, `radius`), and
list its id in a class's `abilities` array. Slot order is Q, then F (rebind in §24).

**Effect modifier keys** (`scripts/core/components/effect_component.gd`): `speed`,
`damage_taken`, `damage_dealt`, `spread`, `gravity`, `invisible`. To add a new one: add it
to `NEUTRAL`, fold it in `_recompute()`, and read it where it matters (for example
`Character.target_speed()`).

Extra hooks on a `StatusEffect`: `tick_callback` (see `ability_charge.gd` for a per-tick
trample) and `break_on_fire` (see `ability_camouflage.gd`). Abilities can be instant
(`duration = 0`) or charge-limited (`charges_per_round`).

---

## 9. Weapons: creating and adding

**Data: `data/weapons/*.tres`, typed by `scripts/config/weapon_data.gd`.**

Weapons are data, not subclasses: `Weapon` (`scripts/core/weapons/weapon.gd`) holds only
mutable state (ammo, cooldowns, recoil) and reads every stat from the resource.

**In the editor:** duplicate `data/weapons/rifle_ranger.tres`, rename it
`rifle_thagomizer.tres`, set `id = rifle_thagomizer`, and tune it in the inspector.

**In code** (for example inside `tools/generate_data.gd`, next to the others):

```gdscript
_weapon({
    "id": &"rifle_thagomizer", "display_name": "Thagomizer AR",
    "category": GameEnums.WeaponCategory.RIFLE, "slot": GameEnums.WeaponSlot.PRIMARY,
    "fire_mode": GameEnums.FireMode.AUTO, "price": 3100,
    "damage": 36.0, "fire_rate": 600.0, "mag_size": 25, "reserve_ammo": 75,
    "reload_time": 2.6, "range": 110.0, "falloff_start": 50.0, "falloff_end": 95.0,
    "armor_penetration": 0.8, "move_speed_multiplier": 0.94,
    "spread_base": 0.5, "spread_moving": 3.8,
    "recoil_vertical": 0.6, "recoil_max_vertical": 10.0,
    "inspired_by": "AK-12", "description": "Heavy hitter that kicks like a tail.",
    "model_key": &"rifle_thagomizer",
})
```

It appears in the shop automatically for every class whose `allowed_categories` include
`RIFLE` - the buy menu is generated from the data, not from a list (§11).

**Its looks and sound are files named after it.** All are optional; the game falls back to a
simple shape, a glyph and the Ranger AR's shot:

| File | What it is |
|---|---|
| `assets/models/weapons/<model_key>.glb` | the gun |
| `assets/audio/weapon.fire.<id>.wav` | its shot |
| `assets/ui/weapons/<id>.webp` | its picture; `tools/render_icons.tscn` makes it from the model |

A weapon GLB has its origin at the top of the pistol grip and points down -Z. These child
nodes are used when they exist: `mag` (drops out on reload), `action` (slide, bolt or pump),
and the empty markers `muzzle`, `eject`, `sight` and `foregrip`. `action_style` on the
resource says how `action` moves. To build a gun in code instead, call
`WeaponModel.register(&"rifle_thagomizer", func(data): return my_node)`. The shipped guns
come from `tools/blender/build_weapons.py`.

### The arsenal

| Category | Weapons (and the real gun each one borrows from) |
|---|---|
| Sidearms | Scavenger P9 (Glock 17), Hush SD (USP Tactical), Warden .45 (M1911A1), Dart Repeater (Beretta 93R), Crest .357 (Colt Python), Talon .50 (Desert Eagle) |
| SMGs | Gecko MP (MAC-10), Swarm SMG (MP5), Needler PDW (UMP), Hornet P50 (P90) |
| Rifles | Bulwark BR (FAMAS), Apex Carbine (G36C), Ridgeback 47 (AKM), Ranger AR (M4A1), Tricera BR (FN FAL), Aviary Scout-AR (Steyr AUG) |
| Snipers | Skimmer Bolt (Steyr Scout), Horizon DMR (SVD), Longneck Bolt (AWM), Quetzal .50 (Barrett M82) |
| Shotguns | Twin Fang (sawn-off), Maw Breaker (Remington 870), Stampede 12 (Benelli M4) |
| Heavy | Thunderfoot LMG (M249), Brachio GPMG (M60) |

**Equipment** (`data/equipment/*.tres`, typed by `scripts/config/equipment_data.gd`) has an
`effect` enum instead of stats: `ARMOR`, `ARMOR_HELMET`, `DEFUSE_KIT`, `GRENADE`, `HEAL`.
Adding a new *kind* of gear means adding an enum value and one branch in
`EquipmentData.apply()` - never a change in `ShopSystem`.

---

## 10. Weapon tuning: damage, fire rate, ammo, reload, range, recoil

All in `data/weapons/<weapon>.tres` (inspector), grouped exactly as listed here.

| Want to change | Property | Notes |
|---|---|---|
| Damage | `damage` | before falloff and hit-zone multipliers |
| Headshot damage | `headshot_multiplier` | HEAD zone only |
| Armour effectiveness | `armor_penetration` | 0..1, fraction that bypasses armour |
| Fire rate | `fire_rate` | **rounds per minute** |
| Burst behaviour | `burst_count`, `burst_delay` | with `fire_mode = BURST` |
| Magazine / reserve | `mag_size`, `reserve_ammo` | `-1` = never reloads (melee) |
| Reload time | `reload_time` | seconds; per shell when `reload_per_round` is on, and firing interrupts it |
| Draw time | `equip_time` | cannot fire while drawing |
| Max range | `range` | rays stop here |
| Damage falloff | `falloff_start`, `falloff_end`, `falloff_min_multiplier` | linear between start and end |
| Hip/moving accuracy | `spread_base`, `spread_moving`, `spread_jumping` | degrees of cone |
| Crouch/ADS accuracy | `spread_crouching`, `spread_ads` | **added**, so negative = tighter |
| Recoil climb | `recoil_vertical`, `recoil_horizontal`, `recoil_max_vertical` | degrees per shot |
| Recoil recovery | `recoil_recovery`, `recoil_recovery_delay` | recovery starts this long after the last shot, never mid-burst |
| Shotgun pellets | `pellets` | each pellet is its own ray |
| Scope | `ads_zoom`, `ads_time`, `scoped` | FOV divisor; `scoped` draws the scope overlay |
| Suppressor | `suppressed` | carries less far and does not show on the enemy radar |
| Carry speed | `move_speed_multiplier` | multiplies the class `move_speed` |
| Kill money | `kill_reward` | paid by `EconomySystem` |

The damage actually applied is:

```
damage
  x range falloff                    (WeaponData.falloff_multiplier)
  x hit-zone multiplier              (GameConfig.hit_zone_multiplier)
  x weapon headshot_multiplier       (head only)
  x attacker damage_dealt_multiplier (class + active effects)
  x target damage_taken_multiplier   (class + active effects)
  -> armour model                    (HealthComponent.take_damage, armor_penetration)
```

Hit-zone sizes are `head_zone_fraction`, `stomach_zone_fraction` and `legs_zone_fraction`
in `data/config/game_config.tres`.

---

## 11. Shop items and prices

- **Price:** the `price` property on the item resource itself. One number, one place.
- **What appears and in what order:** `ShopSystem.CATEGORY_ORDER` and `CATEGORY_NAMES` in
  `scripts/core/systems/shop_system.gd`. The *items* inside each category are collected
  from the data, filtered by class, and sorted by price - you never maintain a list.
- **Purchase rules:** `shop_require_spawn_zone` and `shop_allowed_phases` in
  `data/config/game_config.tres`.

Rejections are reported as `GameEnums.PurchaseResult` values (`WRONG_PHASE`,
`NOT_IN_BUY_ZONE`, `NOT_ENOUGH_MONEY`, `CLASS_RESTRICTED`, `SIDE_RESTRICTED`,
`ALREADY_OWNED`, `UNKNOWN_ITEM`, `DEAD`). The buy menu greys out what you cannot afford
and says why a purchase failed; items your class can *never* use are hidden entirely.

The menu itself is `scripts/ui/shop_ui.gd`, built from `item_card.gd` and `weapon_detail.gd`.

---

## 12. Starting money and economy rewards

**File: `data/config/game_config.tres` -> Economy group.**

| Property | Default | Meaning |
|---|---|---|
| `starting_money` | 800 | per player at match start and after the side switch |
| `max_money` | 16000 | wallet cap |
| `reset_money_on_side_switch` | true | false = carry money into the second half |
| `round_win_reward` | 3250 | to every member of the winning team |
| `bomb_detonated_bonus` / `bomb_defused_bonus` | 300 | on top of the win reward |
| `loss_bonus_base` / `loss_bonus_increment` / `loss_bonus_max` | 1400 / 500 / 3400 | consecutive-loss bonus |
| `loss_with_plant_bonus` | 800 | lost the round but planted |
| `plant_reward` / `defuse_reward` | 300 | to the individual |
| `team_kill_penalty` / `suicide_penalty` | -300 | |

Per-kill money is the **weapon's** `kill_reward` - that is how a claw kill pays 1200 while
a sniper kill pays 100.

`tests/test_economy.gd` covers every one of these numbers; run the suite after editing.

---

## 13. Round settings

**File: `data/config/game_config.tres` -> Round group.** A game mode can override any of these
(see "Game modes" in §14); Solo 1v1 has a shorter buy phase and round.

| Property | Default | Meaning |
|---|---|---|
| `warmup_duration` | 6 | free roam before round 1 |
| `buy_duration` | 15 | freeze time; players rooted, shop open |
| `round_duration` | 115 | live time before the defenders win on the clock |
| `round_end_duration` | 5 | pause between rounds |
| `respawn_during_warmup` | true | warmup deathmatch |

The state machine is `scripts/core/systems/round_manager.gd`:

```
WARMUP -> BUY -> LIVE -> ROUND_END -> BUY (next round) ... -> MATCH_END
```

- **Freeze time** is `_enter_phase(BUY)` setting `character.frozen = true` and
  `combat.combat_enabled = false`.
- **Skip a phase** (a "ready up" button, or a test): `session.round_manager.skip_phase()`.
- **Pause everything** (debugging): `session.round_manager.paused = true`.
- **Add a phase:** add it to `GameEnums.RoundPhase`, handle it in `update()` and
  `_enter_phase()`, and give it a label in `HUD._phase_label()`.

---

## 14. Win conditions and game modes

**File: `data/config/game_config.tres` -> Match group.**

| Property | Default | Meaning |
|---|---|---|
| `rounds_to_win` | 13 | first team to this many round wins takes the match |
| `switch_sides_after_round` | 12 | sides swap once this many rounds are complete |
| `max_rounds` | 24 | regulation cap (normally 2 x the switch round) |
| `team_size` | 5 | players per team; empty slots become bots |
| `overtime_enabled` | false | when false, an exhausted regulation is a draw |

Examples:

- **Short scrim (first to 5, switch at 4):** `rounds_to_win = 5`,
  `switch_sides_after_round = 4`, `max_rounds = 8`.
- **MR15 (first to 16, switch at 15):** `16 / 15 / 30`.
- **Overtime instead of draws:** `overtime_enabled = true`; sides then switch every
  `overtime_rounds_per_half` rounds and everyone gets `overtime_starting_money`.

### Game modes

**Files: `data/modes/*.tres`.** The main menu offers one tab per file, sorted by `order`; the
first is the default. The empty places in a match are filled by bots in every mode.

| | PvP 5v5 (`pvp.tres`) | Solo 1v1 (`solo.tres`) |
|---|---|---|
| Players per team | 5 | 1 |
| Match | first to 13, sides switch after 12, 12-12 is a draw | first to 7, sides switch after 6, a 13th round settles 6-6 |
| Buy phase / round | 15 s / 115 s | 12 s / 75 s |
| Money | the full economy (§12) | everyone is topped up to $4500 each round |
| Bomb sites | both | one per round, A and B in turn |

A mode is a `GameModeData`: a name, a description, `rotate_sites`, and `overrides`, a dictionary
of `GameConfig` property names and values. Anything it does not list comes from
`game_config.tres`, so tuning weapons or movement there reaches every mode. **To add a mode**,
duplicate a file in `data/modes/`, give it a new `id` and `order`, and edit the overrides. For
example `{"team_size": 2, "rounds_to_win": 9, "switch_sides_after_round": 8, "max_rounds": 16}`
is a short 2v2.

In code, `Config.set_mode(&"SOLO")` applies a mode, `Config.mode` is the current one, and
`MatchSession.configure({"mode": &"SOLO"})` does it for a match. `Config.game` always holds the
rules in force. The sites in play this round are `session.bomb_sites`; the map's full list is
`session.map_definition.bomb_sites`.

### How a round is won

**Round** win conditions live in `RoundManager` and are deliberately explicit:

| Condition | Winner | Implemented in |
|---|---|---|
| Bomb detonates | attackers | `_on_bomb_exploded()` |
| Bomb defused | defenders | `_on_bomb_defused()` |
| All defenders dead | attackers | `_check_elimination()` |
| All attackers dead **and the bomb is not planted** | defenders | `_check_elimination()` |
| Round timer expires with no plant | defenders | `_update_live()` |

Note the deliberate CS rule: once the bomb is planted, wiping the attackers does **not** end
the round - the defenders have to defuse. Remove the `not bomb.is_planted()` guard in
`_check_elimination()` to change that.

---

## 15. Bomb: timer, plant, defuse

**File: `data/config/game_config.tres` -> Bomb group.**

| Property | Default | Meaning |
|---|---|---|
| `bomb_fuse_duration` | 40 | plant to detonation |
| `plant_duration` | 3.2 | uninterrupted hold to plant |
| `defuse_duration` / `defuse_duration_with_kit` | 10 / 5 | |
| `plant_max_height_above_site` | 2.5 | stops planting from on top of tall cover |
| `bomb_interact_radius` | 2.2 | defuse distance |
| `bomb_pickup_radius` | 1.8 | pick a dropped bomb back up |
| `explosion_radius` / `explosion_damage` / `explosion_min_damage_fraction` | 28 / 500 / 0.15 | |

Behaviour is `scripts/core/systems/bomb_system.gd`
(`CARRIED -> DROPPED/PLANTED -> DEFUSED/EXPLODED`). It emits events and never decides who
wins - `RoundManager` does that.

Common tweaks:

- **Plant anywhere:** make `site_at()` return a dummy site.
- **Require standing still to plant:** in `update()`, add
  `if planting.horizontal_speed() > 0.5: cancel_plant()`.
- **Defuse only in the last 10 seconds:** guard inside `can_defuse()`.
- **The bomb never drops:** remove the `drop()` call in `_on_character_died()`.

The plant/defuse prompt and progress bar come from `can_plant` / `can_defuse` /
`plant_progress` / `defuse_progress` in `HUD._update_interaction()`.

---

## 16. Editing the map

**File: `scripts/maps/jurassic_basin_map.gd`.**

The map is authored as **walkable rectangles** ("areas") plus **props**.
`CompiledMap.compile()` rasterises the areas onto a grid, turns every cell that is *not*
walkable into merged wall boxes, and builds the navigation mesh from the same grid.
**You never place a wall by hand, and the layout cannot develop a hole between two rooms.**
The cliffs, ground and jungle are grown around the same grid when the map loads, so they
follow your edit too.

Orientation: `+Z` north (defenders), `-Z` south (attackers), `+X` east (A side), `-X` west
(B side), `Y` up, floor at 0.

### Add a room or corridor

```gdscript
MapArea.make(&"A_BALCONY", 58, 24, 70, 40, "A Balcony"),
```

Areas connect wherever their rectangles touch or overlap: `A_BALCONY` starts at x=58, which
is where `A_SITE` ends, so they are joined and the walls regenerate around it. The last
argument is the callout shown under the radar.

### Add cover

```gdscript
MapProp.box(&"a_balcony_crate", Vector2(64, 32), Vector3(2.5, 2.2, 2.5), 0.0, WOOD).with_model(&"crate_big"),
MapProp.cylinder(&"a_balcony_stump", Vector2(60, 36), 1.0, 1.8, 0.0, WOOD).with_model(&"petrified_stump", 70.0),
MapProp.ramp(&"a_balcony_ramp", Vector2(62, 22), 6.0, 3.0, 1.2, "+z", ROCK).with_model(&"stone_ramp"),
MapProp.decor(&"a_balcony_bones", Vector3(66, 0, 38), &"bones_scatter", 40.0),   # no collision
```

- `.with_model(name, yaw)` picks the art from `assets/models/props/`. Leave it off and you get
  a plain block of the right size, which is the quickest way to try out cover.

- `Vector2(x, z)` is the **footprint centre**; `Vector3(w, h, d)` is the size; the next
  argument is the base height.
- Props taller than **1.4** block bot navigation by default. Pass `0` as the last argument
  to let bots walk over a low prop, or `1` to send them around it (the shipped low cover does).
- `MapProp.ramp(id, at, width, length, height, direction, color)` builds a walkable slope -
  that is how characters reach the raised platforms.

### Move spawns, buy zones and sites

```gdscript
map.attacker_spawns = [SpawnPointData.make(-16, -66, PI), ...]   # PI faces north, 0 faces south
map.attacker_buy_zone = Rect2(Vector2(-30, -72), Vector2(60, 16))
map.bomb_sites = [BombSiteData.make(&"A", 34, 28, 52, 42, Vector3(42, 0, 32)), ...]
```

Give each side at least `team_size` spawn points; extras are scattered nearby.

### Verify your edit

```bash
godot --headless --path . res://tests/test_main.tscn
```

`tests/test_map.gd` flood-fills the navigation grid and fails on unreachable pockets, checks
every spawn is walkable and inside its buy zone, and proves both sites are pathable from
both spawns. Then look at it: press **P** in game for the overhead camera.

Map-level knobs on the `MapDefinition`: `cell_size` (grid resolution, default 2 - lower it
for finer walls at the cost of more boxes), `wall_height`, `padding`, the colours, `theme`
(§17), and `showcase_eye` / `showcase_target`, the view behind the main menu.

---

## 17. Map art: props, cliffs, jungle and materials

**Collision never comes from art.** Physics always uses the authored box or cylinder, so a
nicer model can never become a different obstacle. `tests/test_art.gd` does the reverse
check: every prop model has to be as wide and as tall as its collider, so players are not
shot through something that looks solid.

| Want to change | Where |
|---|---|
| The model of one prop | `.with_model(&"name")` in the map file, plus `assets/models/props/name.glb` |
| How a prop looks everywhere | overwrite its GLB, or edit `tools/blender/build_props.py` and rebuild |
| A prop built in code | `map_builder.prop_models[&"prop_id"] = func(prop: MapProp) -> Node3D: ...`, set in `MatchSession.configure()` before `map_builder.build()`; a `GameEnums.PropKind` works as the key too |
| Rock, bark, mud, metal ... | `DEFINITIONS` in `scripts/render/material_library.gd` |
| Cliff shape, ground, plants and where they grow | `scripts/render/jurassic_dresser.gd` |
| Mountains, volcano, sauropods, pterosaurs | `scripts/render/jurassic_skyline.gd` |
| Sun, sky, fog, colour grading | `scenes/main.tscn` |

**Materials are matched by name.** A model says "this face is `bark`" and `MaterialLibrary`
supplies the real material, so textures are shared, models stay small, and restyling every
wooden thing in the game is one edit. A name the library does not know keeps the material it
was imported with, so store assets work as they are.

**Rebuild the shipped art:**

```bash
python tools/blender/make_textures.py assets/textures             # needs numpy and Pillow
blender-python tools/blender/build_props.py assets/models crate_big
godot --headless --path . --import
godot --path . res://tools/gallery.tscn -- --dir props --out props.png    # contact sheet
```

**A different setting** is a new dresser: give the map another `theme`, write a class like
`JurassicDresser` with a `dress(compiled)` method, and choose it in `MapBuilder.build()`. An
empty `theme` draws a plain greybox.

---

## 18. Adding bomb sites

**File: `scripts/maps/<map>_map.gd`.**

```gdscript
map.bomb_sites = [
    BombSiteData.make(&"A", 34, 28, 52, 42, Vector3(42, 0, 32)),
    BombSiteData.make(&"B", -52, 28, -34, 42, Vector3(-42, 0, 32)),
    BombSiteData.make(&"C", -9, -46, 9, -30, Vector3(0, 0, -38)),
]
```

- The rect is the plantable footprint and must sit inside walkable areas.
- The plant point is where bots head to plant - keep it clear of props
  (`tests/test_map.gd` checks this).
- Everything adapts: `BombSystem.site_at()` scans all sites in play, the HUD prints whichever
  `site_id` was planted, the site is marked on the ground and on the radar, defending bots
  split evenly across the sites, and attacking bots pick one (`BotBrain._plan_round()`; with
  exactly two sites it uses `site_b_preference`).
- Removing a site is just deleting its entry - a one-site map works.

---

## 19. Adding a new map

1. Copy `scripts/maps/jurassic_basin_map.gd` to `scripts/maps/my_map.gd`, rename the class, and
   change `id` / `display_name`.
2. Edit its areas, props, spawns and sites (§16).
3. Register it in `autoload/config.gd`:

```gdscript
func get_map(map_id: StringName = &"jurassic_basin") -> MapDefinition:
    match map_id:
        &"jurassic_basin": return JurassicBasinMap.build()
        &"my_map": return MyMap.build()
    ...

func map_ids() -> Array[StringName]:
    return [&"jurassic_basin", &"my_map"]
```

4. Play it: `godot --path . -- --map my_map`, or `MatchSession.configure({"map_id": &"my_map"})`.

---

## 20. Team rules

**Files: `scripts/core/systems/team_manager.gd` and `data/config/game_config.tres`.**

The distinction that matters: a **team** (`TEAM_ONE`, `TEAM_TWO`) is permanent and owns the
score; a **side** (`ATTACKERS`, `DEFENDERS`) is a role that swaps at halftime. Never assume
"team one attacks" - ask `teams.side_of(team_id)`.

```gdscript
# team names: scripts/core/match_session.gd, where TeamManager is constructed
teams = TeamManager.new("Sauropods", "Theropods")

# team size: data/config/game_config.tres -> team_size
# friendly fire: data/config/game_config.tres -> friendly_fire, friendly_fire_multiplier
```

Team colours come from `Character.team_color()` and the HUD's theme overrides.

A **third team** would need more work: `switch_sides()` assumes two, and `MatchManager`
compares two scores. Everything else is keyed by id already, so it is contained.

---

## 21. Changing the UI

| Element | File |
|---|---|
| Fonts, panels, buttons, tabs, sliders | `assets/ui/theme.tres` - **edit this in the editor** |
| Colours of things drawn by hand, picture lookup, small builders | `scripts/ui/ui_kit.gd` |
| HUD layout | `scenes/ui/hud.tscn` - **edit this in the editor** |
| HUD behaviour (what text goes where) | `scripts/ui/hud.gd` |
| Radar | `scripts/ui/radar.gd` |
| Hit markers, damage numbers and direction, scope, objective tags | `scripts/ui/combat_overlay.gd` |
| Crosshair | `scripts/ui/crosshair.gd` |
| Main menu, pause menu, match end | `main_menu.gd`, `pause_menu.gd`, `match_end_screen.gd` in `scripts/ui/` |
| Settings | generated from `Settings.SCHEMA` in `autoload/settings.gd` |
| Buy menu, armory | `shop_ui.gd`, `armory.gd`; both use `item_card.gd`, `weapon_detail.gd` and `model_stage.gd` |
| Class picker, scoreboard | `class_select.gd`, `scoreboard.gd` |
| Shared menu frame, tab bar | `overlay_panel.gd`, `tab_strip.gd` |
| Which screen is open, mouse capture, pausing | `scripts/ui/ui_root.gd` |
| Icons | `assets/ui/icons/*.svg`, looked up by file name |

`tools/generate_theme.gd` wrote the theme. Running it again overwrites your edits, so either
edit the script or edit the resource, not both.

### Add a setting

The menu is generated, so one line in `Settings.SCHEMA` gives you the row, the right
control, its default, validation, saving and "Reset this tab":

```gdscript
&"screen_shake": {"tab": &"gameplay", "group": "View", "label": "Screen shake",
    "type": "slider", "default": 1.0, "min": 0.0, "max": 1.0, "step": 0.1,
    "format": "%d%%", "scale": 100.0, "hint": "Explosions move the camera."},
```

Types are `toggle`, `slider`, `choice` (with `options`) and `color`. Read it anywhere with
`Settings.get_value(&"screen_shake")`, or react to `Settings.changed(key, value)`. Options
that touch the engine are applied in `Settings._apply()`. A `preset` list of four values makes
an option follow the quality preset. A new tab is one entry in `Settings.TABS` and one in
`SettingsMenu.TAB_NAMES`.

Preferences are stored in `user://settings.cfg`. They never affect the rules of the match:
those live in `data/config/`.

### Add a screen

Extend `OverlayPanel`, fill `content` in `build()` and update it in `refresh()`. Add an
instance to `ui_root.gd` and open it with `push(screen)`. Screens form a stack: closing one
returns to the one below, the mouse is free while any screen is open, and the match is paused
while the pause menu is in the stack.

### Add something to the HUD

Add the node in `hud.tscn`, mark it *Access as Unique Name*, reference it with
`@onready var x = %MyNode` in `hud.gd`, and set it in `_process()`.

The UI is a **read-only consumer**: it reads `Game.session`, `Game.local_player()` and the
systems, and listens to `Events`. Never mutate simulation state from the UI - route it
through an intent or a system call (`Game.session.shop.buy(...)` is the model).
`MatchSession.snapshot()` gives a plain-data view if you want to build a different UI.

### Look at your change without playing

```bash
godot --path . res://tools/screenshot.tscn -- --default-settings --out shots/ --screens menus
godot --path . res://tools/screenshot.tscn -- --default-settings --out shots/ --screens match
```

writes a picture of every screen. `--fp` does the same for first-person views with the HUD;
the header of `tools/screenshot.gd` lists every option.

---

## 22. Sounds, music and VFX

### Sound

**A cue is a file.** `AudioManager.play(&"bomb.beep")` plays `assets/audio/bomb.beep.wav`. To
replace a sound, overwrite the file; `.ogg` works too. Weapon shots are
`weapon.fire.<weapon id>`, and a gun without its own file borrows the Ranger AR's.

A missing cue logs one warning and stays silent - it never throws. Volume trims and how far a
cue carries are the `VOLUME` and `RANGE` tables in `autoload/audio_manager.gd`.

Adding a *new* cue means adding the file and one line in `_bind_events()`:

```gdscript
Events.ability_used.connect(func(character, ability_id):
    play(StringName("ability.%s" % ability_id), character.global_position))
```

With a position the sound comes from that point in the world, without one it is an interface
sound. There are three buses under Master: `Effects`, `Ambience` and `Interface`, each with a
slider in Settings -> Audio.

The shipped sounds are synthesised by `tools/audio/make_sounds.py`. Recorded gunshots would
be the single biggest upgrade here.

**Music:** none ships. Add a looping `AudioStreamPlayer` in `scenes/main.tscn`.

### VFX

**File: `scripts/render/combat_effects.gd`** - tracers, muzzle flashes, casings, impact dust,
blood, bullet holes and explosions. It listens to `Events`, reuses a fixed pool of nodes per
effect, and never touches gameplay. Adding an effect is a new connection in `_ready()`:

```gdscript
Events.bomb_planted.connect(func(_character, _site, position): _start_smoke(position))
```

---

## 23. Bots

**Tuning: `data/config/bot_config.tres`. Behaviour: `scripts/core/ai/bot_brain.gd`.**

| Property | Meaning |
|---|---|
| `enabled`, `fill_teams` | whether bots exist and top both teams up to `team_size` |
| `default_difficulty` | `EASY` / `NORMAL` / `HARD` (see `with_difficulty()`) |
| `aim_turn_rate`, `aim_error`, `reaction_time` | how fast and how accurately they track |
| `fire_burst_min` / `fire_burst_max` | trigger discipline |
| `view_distance`, `field_of_view`, `target_memory` | perception |
| `site_b_preference` | attack split on a two-site map |
| `save_threshold`, `think_interval`, `combat_strafe` | economy and movement |

### Add or remove bots

```gdscript
MatchSession.configure({"fill_bots": false})                  # no bots at all
session.add_bot("Spike", &"TANK", GameEnums.Team.TEAM_TWO, &"HARD")   # one specific bot
```

A new difficulty tier is a branch in `BotConfig.with_difficulty()`. Bot names come from
`MatchSession.BOT_NAMES`; classes cycle through `Config.class_ids`, starting at a random one when
the teams are too small to show them all.

### What they already do

- **Attackers** go to one site together, plant, then guard the charge.
- **Defenders** split across the sites, watch the way the enemy will come
  (`_find_watch_direction()`), and rotate once per round when a team-mate meets the carrier or
  two enemies (`_consider_rotating()`).
- **Retakes**: the best-placed defender defuses and the others cover; they wait for company
  while the fuse allows it (`_is_best_defuser()`, `_should_regroup()`).
- **Frags** go where an enemy was last seen (`_update_grenade()`).

They do not use abilities.

Walking is `_follow_path()`. Team-mates pass through each other (a collision exception set in
`MatchSession._create_character()`), enemies do not. The navigation mesh stays
`CompiledMap.NAV_CLEARANCE` (0.75 m) away from walls. Raise that if you add a class with a hitbox
radius above it: a mesh that hugs the walls sends bodies into corners they cannot get around.
It is also cut along the edges of `PLATFORM` props, so bots go up by the `RAMP` that leads there.
A platform without a ramp is out of their reach.

### Add a behaviour

Goals are `BotBrain.Goal`; the decision is `_choose_goal()`, movement is
`_update_movement()`, shooting is `_update_combat()`. A bot acts only by filling in its
`Intent`, the same one a player fills in. Example - tap the first ability when hurt:

```gdscript
# inside _update_combat()
if target != null and character.health.health < character.class_data.max_health * 0.5:
    character.intent.use_ability = 0
```

### Measure whether the game is fair

```bash
godot --headless --path . res://tools/headless_match.tscn -- --seed 21 --rounds 12 --money 4500
```

`--money` gives every bot the same budget each round, so the rounds are independent and the
result says something about the map and the bots. Without it an early lead snowballs through
the economy, and a single match can be completely one-sided. Use several seeds: on the shipped map,
attackers won 46 of 120 equal-money 5v5 rounds and 25 of 45 in Solo 1v1 (`--mode solo`).

**Bots need no navigation authoring.** They use `NavigationAgent3D` against the navigation
mesh `CompiledMap` generates, so they path correctly on any map you draw.

---

## 24. Input and controls

**Project Settings -> Input Map** (stored in `project.godot`). Actions:
`move_forward/backward/left/right`, `jump`, `crouch`, `sprint`, `fire`, `aim`, `reload`,
`use`, `drop_bomb`, `ability_primary`, `ability_secondary`, `throw_grenade`, `toggle_shop`,
`scoreboard`, `slot_primary/secondary/melee`, `toggle_freecam`.

Those are the defaults. Players rebind them in Settings -> Controls, together with mouse
sensitivity, inversion and toggles for aim and crouch. `PlayerController` and the HUD read
action names, not key codes, so labels on screen follow the player's keys.

To add an action: add it to the Input Map, add it to `BINDABLE` in
`autoload/settings.gd` so it can be rebound, handle it in `PlayerController._poll_actions()`,
and add the field to `Intent` so bots can express it too. **Adding a gamepad or a network
client means writing another producer of `Intent` - nothing in the simulation changes.**

---

## 25. Events reference

**File: `autoload/events.gd`** - the full catalogue, with payload documentation inline.
Subscribe from anywhere:

```gdscript
Events.bomb_planted.connect(func(character, site_id, position): ...)
Events.round_ended.connect(_on_round_ended)
```

Groups: match/round lifecycle, characters, weapons/combat, abilities, economy/shop, bomb,
and presentation hooks (`notification_posted`, `kill_feed`).

This is the seam for anything additive - stats tracking, a demo recorder, achievements, a
spectator overlay - with no changes to gameplay code.

`Events.reset()` disconnects *every* listener, including the interface and the audio. Only the
test runner uses it, between files. Restarting a match must not.

---

## 26. Testing

```bash
godot --headless --path . res://tests/test_main.tscn      # 123 tests, ~75s, exit code 0 or 1
godot --headless --path . res://tests/test_main.tscn -- --only ui,settings   # some of them
godot --headless --path . res://tools/headless_match.tscn -- --seed 3 --verbose
```

| File | Covers |
|---|---|
| `tests/test_map.gd` | compilation, full connectivity, spawns, buy zones, navigation paths |
| `tests/test_movement.gd` | gravity, walls, crouch, jump, ramps, class speed |
| `tests/test_weapons.gd` | resources, fire modes, fire rate, reload, recoil, spread, switching |
| `tests/test_combat.gd` | damage model, headshots, armour, falloff, line of sight, grenades |
| `tests/test_economy.gd` | starting money, kill rewards, win/loss income, caps |
| `tests/test_shop.gd` | phase/zone/class/side restrictions, gear limits |
| `tests/test_bomb.gd` | plant, interrupt, fuse, defuse (+kit), drop/pickup, both sites |
| `tests/test_round.gd` | phase machine, freeze time, all five win conditions, round reset |
| `tests/test_match.gd` | scoring, side switch at 12, match win at 13, halftime reset |
| `tests/test_classes.gd` | class data, stats, abilities, effects, class switching |
| `tests/test_bots.gd` | buying, navigation, fighting, a full match, determinism |
| `tests/test_arsenal.gd` | the roster, shell-by-shell reload, repeat purchases, corpses, bot grenades |
| `tests/test_art.gd` | every weapon, class and icon has art; models fit their hitboxes and colliders |
| `tests/test_settings.gd` | validation, presets, key bindings, saving, damaged settings files |
| `tests/test_modes.gd` | both game modes: rules, team sizes, bomb sites taking turns, a whole duel |
| `tests/test_ui.gd` | the real game driven through its menus: start, buy, rebind, pause, restart |

Writing a test: create `tests/test_<thing>.gd` extending `TestCase` with `test_*` methods.
The runner discovers it automatically. Helpers in `tests/test_case.gd`: `make_session`,
`advance`, `advance_until`, `start_live_round`, `pause_rounds`, `place`, `aim_at`, `record`,
`sync_navigation`, and the `check_*` assertions.

Three things worth knowing before you write one:

- **A script error fails the suite**, even when every check passed.
- **The runner speeds time up** by raising `Engine.physics_ticks_per_second` and
  `Engine.time_scale` together, so each tick still advances 1/64 s. `advance(session, 2.0)`
  means two *game* seconds.
- **GDScript lambdas capture by value.** To record something from inside a signal handler,
  mutate a Dictionary or Array, never a plain local.

---

## 27. Exporting a build

Nothing in the project blocks exporting: no editor-only APIs at runtime, no absolute paths.

1. Editor -> Project -> Export -> add a preset (Windows/Linux/macOS/Web).
2. Export. `Config` loads `data/**.tres` through `ResourceLoader`, and its directory scan
   already strips the `.remap` suffix exported builds add.
3. `tools/` and `tests/` are dev-only; add `res://tools/*` and `res://tests/*` to the
   preset's exclude filter if you want them out of the shipped build.

---

## 28. Troubleshooting

**"Cannot infer the type of X" when you add code**
GDScript refuses `:=` when the right-hand side is untyped. Either annotate
(`var weapon: Weapon = ...`) or use `=`. Fields like `Character.damage_sink` are untyped on
purpose to avoid cyclic class references.

**The mouse is not captured**
It is only captured while no menu is open. Press Play in the main menu; Esc, the buy menu and
the class picker release it again.

**Everything is grey boxes, or sounds are missing**
The assets were never imported. Open the project in the editor once, or run
`godot --headless --path . --import`.

**The first few seconds stutter**
Godot compiles shaders the first time it draws them. If it stays slow, lower the quality
preset in Settings -> Video; foliage density and shadows matter most.

**A broken setting stops me from playing**
Delete `settings.cfg` from the user data folder (editor: Project -> Open User Data Folder).

**I see my own dinosaur from the inside**
The local player's own visual is hidden by `PlayerController`. If you replaced the model,
make sure your factory's root is a `Node3D` under `Character/Visual` so hiding still works.

**Bots stand still**
`tests/test_bots.gd` walks every class to its post, and `tests/test_map.gd` checks that paths
leave room for the widest one, so run those first.
Their goal is unreachable, or navigation is not synced yet. `--debug` prints each bot's
goal. Navigation needs two server sync iterations after the map is built; in game the
warmup covers it, and in tests use `sync_navigation()`. If a bot's goal is on a
nav-blocking prop, `CompiledMap.nearest_navigable()` should have fixed it - check the prop
sizes in the map file.

**Bots never plant**
The carrier died and nobody picked the bomb up (check `session.bomb.state`), the site's
`plant_point` is inside a prop (`tests/test_map.gd` catches this), or
`plant_max_height_above_site` is too small for a raised site.

**Shots pass through enemies**
`hitbox_radius` / `hitbox_height` in the class resource no longer match your model.
Collision uses the *resource*, not the mesh.

**A weapon fires far too fast or slow**
`fire_rate` is **rounds per minute**, not per second.

**Recoil does nothing**
`recoil_recovery` is high relative to `recoil_vertical`, or `recoil_recovery_delay` is 0.
Recovery only starts that long after the last shot and never while the trigger is held.

**Nothing happens when I buy**
You are outside the buy phase or outside your spawn zone. The reason is shown in the HUD
banner and returned by `shop.buy()`.

**The round never ends**
A team has an alive member you did not expect (`session.teams.alive_count(id)`), or
`round_manager.paused` is still true from a debugging session.

**The match ends too early or too late**
`rounds_to_win`, `switch_sides_after_round` and `max_rounds` are inconsistent. Normally
`max_rounds = 2 x switch_sides_after_round` and `rounds_to_win = switch_sides_after_round + 1`.

**Changes to a .tres do nothing**
Most data is read when a character or weapon is *created*. Class stat changes apply next
round; match and round settings apply to the next match. `Config.reload()` re-reads
everything at runtime.

**Audio is silent**
Expected in `--headless` (the manager disables itself). In a normal run check Settings ->
Audio, including "Mute when the window is not focused".

**"map_get_path returned empty" in your own code**
Query the navigation map only after it has synced twice. Copy the readiness probe in
`tests/test_case.gd -> sync_navigation()`.
