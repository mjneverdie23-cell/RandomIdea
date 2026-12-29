# Ubers

The squad in the black and white cross kit with the golden U. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with names and numbers
- `numberNN_sheet.png`: one sheet per player

All 16 players have the same medium build.

Goalkeepers Canali (1) and Fukaku (50) wear an all-orange kit with long sleeves and gloves, and only the crest and the maker's mark in front. Every shirt has the player's name over the number.

| Number | Name | Position | Look |
|---|---|---|---|
| 1 | Canali | Goalkeeper | light brown, combed back under a thin black band, ends flicking out |
| 2 | Lorenzo | Centre-back | dark green-black waves, the long side running into purple |
| 4 | Abdi | Left wing-back | tight dark curls, ruled straight across the brow |
| 5 | Drago | Defensive midfielder | ash-pale hair up in a bun, thin strands at the temples |
| 6 | Rico | Right wing-back | thick brown curls, low over the brow |
| 8 | Peron | Defensive midfielder | black layered spikes from a side parting |
| 10 | Snuffy | Striker / defensive midfielder | wild cream mane, broad black headband with four white diamonds |
| 13 | Barou | Striker | tall black spire with three red stripes |
| 17 | Aryu | Centre-back | very long straight black-brown hair |
| 18 | Sendou | Attacking midfielder / forward | coral pink, one long lock past the cheek |
| 19 | Tanaka | Forward | great round black afro with a grey edge, one brow up |
| 21 | Ishikari | Forward | smooth black pyramid with pale edges, deep point on the brow |
| 23 | Aiku | Centre-back | shaggy indigo with lime green at the neck |
| 25 | Niko | Defensive midfielder | short black fuzzy bowl, paler at the edge |
| 50 | Fukaku | Goalkeeper | very dark green crop, hard brows |
| 55 | Shiguma | Forward | short white hair, one side shaved dark |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.ubers sheets u05 u21
```

```bash
.mm/env/bin/python -m duel.ubers team
```

The players are named `u01`, `u02`, `u04` and so on in `code/duel/ubers.py`, which also holds the kit. To change a shirt number, edit the first value in that player's `new(...)` line. The drawing tools shared with FC Barcha are in `squad.py`, some hair helpers come from `barcha.py`, and the hair system is in `hair.py`.

Names and positions are in `code/duel/roster.py`, and the goalkeeper kits in `code/duel/keeper.py`.
