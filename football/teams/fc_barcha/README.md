# FC Barcha

The squad in the red and black hooped kit with the yellow collar. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with names and numbers
- `numberNN_sheet.png`: one sheet per player

All 20 players have the same medium build.

Goalkeeper Moro (1) wears an all-pink kit with long sleeves and gloves, and only the crest and the maker's mark in front. Every shirt has the player's name over the number.

| Number | Name | Position | Look |
|---|---|---|---|
| 1 | Moro | Goalkeeper | glossy black hair combed back over faded sides |
| 2 | Ruiz | Centre-back | sandy hair pulled back and bursting out at the crown in a big fan |
| 3 | Urzaiz | Centre-back | white crest, dark shaved sides with four pale stripes |
| 4 | Gomez | Central midfielder | short cream bowl of fine feathers |
| 5 | So | Left-back | shaved head with one black strip tied in a small spiky knot, white tie |
| 6 | Espesso | Defensive midfielder | messy brown hair, one cowlick on top |
| 7 | Bos | Right-back | short black curls, thin level lines cut into the sides |
| 8 | Bachira | Centre-forward | dark brown with a blunt fringe, yellow underneath at the neck |
| 9 | Lara | Left winger | black spikes brushed up, heavy brows |
| 10 | Picasso | Central midfielder | black waves thrown over one eye |
| 13 | Otoya | Right winger | pale lavender with one long green lock and green at the nape |
| 16 | Darai | Left-back | shaved head with a dark cut-in pattern, gold eyes |
| 19 | Bunny | Forward | pale lilac waves, one long curl before the face |
| 20 | Sokura | Forward | bright blue spiky shag with long pointed sideburns |
| 22 | Hayate | Defensive midfielder | cream spikes bursting from one point above the brow |
| 31 | Himizu | Forward | long lavender-grey bob, longer on one side |
| 32 | Haiji | Forward | slate blue tangle with three bright blue curls in front |
| 33 | Wakatsuki | Defensive midfielder | dark green, parted in the middle under a thin band, one curl on top |
| 35 | Kitsunezato | Right winger | orange and black knot, tiger stripes round the head, two dots for brows |
| 87 | Lavinho | Striker | yellow mane and tail, black and white chequered sides |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.barcha sheets f08 f35
```

```bash
.mm/env/bin/python -m duel.barcha team
```

The players are named `f01`, `f02`, `f03` and so on in `code/duel/barcha.py`, which also holds the kit. To change a shirt number, edit the first value in that player's `new(...)` line. The drawing tools shared with Ubers are in `squad.py`, and the hair system is in `hair.py`.

Names and positions are in `code/duel/roster.py`, and the goalkeeper kits in `code/duel/keeper.py`.
