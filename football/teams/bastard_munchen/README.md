# Bastard Munchen

The squad in the red, black and cream kit. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with numbers
- `numberNN_sheet.png`: one sheet per player
- The kit itself is in [`../../kits/bastard_munchen/`](../../kits/bastard_munchen/)

| Number | Build | Look |
|---|---|---|
| 00 | medium | silver-blue hair brushed up into two corners, dot eyes, short pale eyebrows |
| 2 | medium | black flat-top, shaved sides, big eyes |
| 3 | medium | long white hair, bun and black headband |
| 4 | medium | big round black afro |
| 5 | medium | black roots into long white waves, two ringlets |
| 6 | medium | sandy hair swept up and across, shaved sides |
| 8 | medium | dusty pink mop turning crimson at the ends |
| 9 | medium | short lavender-white hair with a side parting, gold eyes |
| 10 | medium | blond curtains, blue ends, two thin tails |
| 11 | slim | dark blue mop |
| 13 | medium | tall ash-coloured crest, shaved sides, one strand over the brow |
| 15 | medium | brown waves, orange sports glasses |
| 16 | medium | shaggy pink hair with a long plait |
| 20 | medium | pale blond hair combed across a high forehead |
| 22 | medium | short olive-blond hair, jagged fringe |
| 23 | slim | ice-blue bob |
| 50 | muscular | spiky orange mane |
| 69 | medium | dark violet curls, one long lock in front |
| 76 | medium | black buzz cut, thick eyebrows, round eyes |
| 99 | medium | white topknot with a red ribbon, black roots, two long front locks |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.munchen sheets b00 b10
```

```bash
.mm/env/bin/python -m duel.munchen team
```

The new players are named `b00`, `b02`, `b03` and so on in `code/duel/munchen.py`. The hair system they share is `code/duel/hair.py`. To change a shirt number, edit the first value in that player's `new(...)` line. Numbers 11, 23 and 50 come from `ace.py` and `mates.py`.
