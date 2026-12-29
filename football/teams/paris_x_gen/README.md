# Paris X Gen

The squad in the blue kit with the red and white cross. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with numbers
- `numberNN_sheet.png`: one sheet per player

All 15 players have the same medium build.

| Number | Look |
|---|---|
| 1 | black cornrows tied up high, thick twisted locks bursting out of the knot, shaved sides |
| 3 | tight cream curls on top, black shaved sides cut in a straight line |
| 4 | big rough head of black curls |
| 6 | blond bob with rose-grey ends and one long pale blue strand curling off the crown |
| 8 | fat woolly cream locks standing out like a sunburst |
| 9 | dark green bob, the long side hiding one eye |
| 10 | dark buzz cut, sharp pointed hairline, lighter temples, gold eyes |
| 20 | short brown hair standing on end, high forehead, very big eyes |
| 27 | dark violet mane blown back in spikes with bright purple tips, ragged fringe |
| 29 | black swept-up hair, four loose strands on the brow, grey glasses |
| 33 | black hair combed flat from a high forehead, one loose hook of hair, heavy eyebrows |
| 59 | black spikes, orange flame above the brow, orange eyelids, a star in each eye |
| 77 | dark centre-parted bob over a white headband with a blue cherry blossom |
| 98 | blunt cream bob with straight green ends |
| 99 | blond mane swept back in flames, pink tips with white edges, two long strands in front |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.pxg sheets p09 p27
```

```bash
.mm/env/bin/python -m duel.pxg team
```

The players are named `p01`, `p03`, `p04` and so on in `code/duel/pxg.py`. To change a shirt number, edit the first value in that player's `new(...)` line. Number 99 is named `m9` and comes from `nine.py`. The kit also comes from `nine.py`, and the hair system from `hair.py`.
