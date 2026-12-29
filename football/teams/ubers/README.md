# Ubers

The squad in the black and white cross kit with the golden U. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with numbers
- `numberNN_sheet.png`: one sheet per player

All 16 players have the same medium build. Two pairs share a number apart from the zeros, so 005 and 013 are printed with their zeros to keep them apart from 5 and 13.

| Number | Look |
|---|---|
| 1 | light brown, combed back under a thin black band, ends flicking out |
| 2 | dark green-black waves, the long side running into purple |
| 4 | tight dark curls, ruled straight across the brow |
| 5 | ash-pale hair up in a bun, thin strands at the temples |
| 005 | great round black afro with a grey edge, one brow up |
| 6 | thick brown curls, low over the brow |
| 8 | black layered spikes from a side parting |
| 10 | wild cream mane, broad black headband with four white diamonds |
| 13 | tall black spire with three red stripes |
| 013 | smooth black pyramid with pale edges, deep point on the brow |
| 17 | very long straight black-brown hair |
| 18 | coral pink, one long lock past the cheek |
| 23 | shaggy indigo with lime green at the neck |
| 25 | short black fuzzy bowl, paler at the edge |
| 50 | very dark green crop, hard brows |
| 55 | short white hair, one side shaved dark |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.ubers sheets u05 u013
```

```bash
.mm/env/bin/python -m duel.ubers team
```

The players are named `u01`, `u02`, `u04` and so on in `code/duel/ubers.py` (`u005` and `u013` keep their zeros), which also holds the kit. To change a shirt number, edit the first value in that player's `new(...)` line. The drawing tools shared with FC Barcha are in `squad.py`, some hair helpers come from `barcha.py`, and the hair system is in `hair.py`.
