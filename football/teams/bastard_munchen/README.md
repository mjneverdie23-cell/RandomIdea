# Bastard Munchen

The squad in the red, black and cream kit. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with names and numbers
- `numberNN_sheet.png`: one sheet per player
- The kit itself is in [`../../kits/bastard_munchen/`](../../kits/bastard_munchen/)

Goalkeepers Bachman (1) and Gagamaru (99) wear an all-green kit with long sleeves and gloves, and only the crest and the maker's mark in front. Every shirt has the player's name over the number.

Bachman and Ali had no reference picture, so their looks are made up.

| Number | Name | Position | Build | Look |
|---|---|---|---|---|
| 00 | Neru | Right-back | medium | silver-blue hair brushed up into two corners, dot eyes, short pale eyebrows |
| 1 | Bachman | Goalkeeper | medium | auburn hair parted at one side, long fringe, one curl on top |
| 2 | Mensah | Centre-back | medium | black flat-top, shaved sides, big eyes |
| 3 | Sachs | Left-back | medium | long white hair, bun and black headband |
| 4 | Ndiaye | Right-back | medium | big round black afro |
| 5 | Grim | Left winger | medium | black roots into long white waves, two ringlets |
| 6 | Birkenstock | Centre-back | medium | sandy hair swept up and across, shaved sides |
| 7 | Ali | Defensive midfielder | medium | short black spikes with teal glints, close-cut sides |
| 8 | Ness | Attacking midfielder | medium | dusty pink mop turning crimson at the ends |
| 9 | Noa | Striker | medium | short lavender-white hair with a side parting, gold eyes |
| 10 | Kaiser | Striker | medium | blond curtains, blue ends, two thin tails |
| 11 | Isagi | Forward / right midfielder | slim | dark blue mop |
| 13 | Gesner | Forward / midfielder | medium | tall ash-coloured crest, shaved sides, one strand over the brow |
| 15 | Yukimiya | Left-back / left winger | medium | brown waves, orange sports glasses |
| 16 | Kurona | Right-back | medium | shaggy pink hair with a long plait |
| 20 | Schneider | Midfielder | medium | pale blond hair combed across a high forehead |
| 22 | Raichi | Defensive midfielder | medium | short olive-blond hair, jagged fringe |
| 23 | Hiori | Right-back / attacking midfielder | slim | ice-blue bob |
| 50 | Kunigami | Striker / defensive midfielder | muscular | spiky orange mane |
| 69 | Kiyora | Left-back | medium | dark violet curls, one long lock in front |
| 76 | Igarashi | Full-back | medium | black buzz cut, thick eyebrows, round eyes |
| 99 | Gagamaru | Goalkeeper | medium | white topknot with a red ribbon, black roots, two long front locks |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.munchen sheets b00 b10
```

```bash
.mm/env/bin/python -m duel.munchen team
```

The new players are named `b00`, `b01`, `b02` and so on in `code/duel/munchen.py`. The hair system they share is `code/duel/hair.py`. To change a shirt number, edit the first value in that player's `new(...)` line. Numbers 11, 23 and 50 come from `ace.py` and `mates.py`.

Names and positions are in `code/duel/roster.py`, and the goalkeeper kits in `code/duel/keeper.py`.
