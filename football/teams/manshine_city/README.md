# Manshine City

The squad in the teal and blue kit with black piping and white shorts. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with numbers
- `numberNN_sheet.png`: one sheet per player

17 of the 18 players have the same medium build. Number 11 is the slim, white-haired player made earlier, the only one with black gloves.

| Number | Look |
|---|---|
| 1 | cream hair brushed up and back in ragged tufts, sharp peak on the brow |
| 2 | cropped black hair, two lines shaved into each temple |
| 3 | tall red flame over dark red shaved sides |
| 4 | thick black shag, every tuft its own way |
| 5 | sandy mane blown back in big blades, dark sides with pale stripes |
| 6 | pale grey, long feathered fringe over one eye |
| 7 | golden waves parted in the middle over brown roots, blue eyes |
| 8 | thick black crop with a ruler-straight front, three lines at each temple |
| 9 | black cornrows running into one long plait over the shoulder |
| 11 | tousled white hair, black gloves |
| 14 | violet, two long curtains in front, the rest up in a small spiked tail |
| 17 | black hair up in a round bun, one thin strand before the face, a wisp at the neck |
| 20 | midnight violet combed straight back, waves to the shoulders |
| 30 | black spikes with silver edges, eyebrows that end in a curl, staring eyes |
| 36 | russet bowl cut flicking out at the ears, big red-brown eyes |
| 44 | long crimson hair, fringe over one eye, a plait on one side |
| 51 | thick pale blue locks, half tied behind the crown, half hanging |
| 100 | yellow mullet with a jagged fringe and a feathered tail down the neck |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.city sheets c03 c51
```

```bash
.mm/env/bin/python -m duel.city team
```

The players are named `c01`, `c02`, `c03` and so on in `code/duel/city.py`. To change a shirt number, edit the first value in that player's `new(...)` line. Number 11 is named `m11` and comes from `snow.py`. The kit also comes from `snow.py`, and the hair system from `hair.py`.
