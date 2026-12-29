# FC Barcha

The squad in the red and black hooped kit with the yellow collar. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with numbers
- `numberNN_sheet.png`: one sheet per player

All 20 players have the same medium build.

| Number | Look |
|---|---|
| 1 | glossy black hair combed back over faded sides |
| 2 | sandy hair pulled back and bursting out at the crown in a big fan |
| 3 | white crest, dark shaved sides with four pale stripes |
| 4 | short cream bowl of fine feathers |
| 5 | shaved head with one black strip tied in a small spiky knot, white tie |
| 6 | messy brown hair, one cowlick on top |
| 7 | short black curls, thin level lines cut into the sides |
| 8 | dark brown with a blunt fringe, yellow underneath at the neck |
| 9 | black spikes brushed up, heavy brows |
| 10 | black waves thrown over one eye |
| 13 | pale lavender with one long green lock and green at the nape |
| 16 | shaved head with a dark cut-in pattern, gold eyes |
| 19 | pale lilac waves, one long curl before the face |
| 20 | bright blue spiky shag with long pointed sideburns |
| 22 | cream spikes bursting from one point above the brow |
| 31 | long lavender-grey bob, longer on one side |
| 32 | slate blue tangle with three bright blue curls in front |
| 33 | dark green, parted in the middle under a thin band, one curl on top |
| 35 | orange and black knot, tiger stripes round the head, two dots for brows |
| 87 | yellow mane and tail, black and white chequered sides |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.barcha sheets f08 f35
```

```bash
.mm/env/bin/python -m duel.barcha team
```

The players are named `f01`, `f02`, `f03` and so on in `code/duel/barcha.py`, which also holds the kit. To change a shirt number, edit the first value in that player's `new(...)` line. The drawing tools shared with Ubers are in `squad.py`, and the hair system is in `hair.py`.
