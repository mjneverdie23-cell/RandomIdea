# Paris X Gen

The squad in the blue kit with the red and white cross. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with names and numbers
- `numberNN_sheet.png`: one sheet per player

All 15 players have the same medium build.

Goalkeeper Renoir (1) wears an all-yellow kit with long sleeves and gloves, and only the crest and the maker's mark in front. Every shirt has the player's name over the number.

| Number | Name | Position | Look |
|---|---|---|---|
| 1 | Renoir | Goalkeeper | black cornrows tied up high, thick twisted locks bursting out of the knot, shaved sides |
| 3 | Gabon | Centre-back | tight cream curls on top, black shaved sides cut in a straight line |
| 4 | Michelin | Centre-back | big rough head of black curls |
| 6 | Charles | Attacking midfielder | blond bob with rose-grey ends and one long pale blue strand curling off the crown |
| 8 | Chapa | Centre-back | fat woolly cream locks standing out like a sunburst |
| 9 | Rin | Striker | dark green bob, the long side hiding one eye |
| 10 | Loki | Striker | dark buzz cut, sharp pointed hairline, lighter temples, gold eyes |
| 20 | Tokimitsu | Defensive midfielder | short brown hair standing on end, high forehead, very big eyes |
| 27 | Karasu | Defensive midfielder | dark violet mane blown back in spikes with bright purple tips, ragged fringe |
| 29 | Zantetsu | Right wing-back | black swept-up hair, four loose strands on the brow, grey glasses |
| 33 | Cho | Left winger | black hair combed flat from a high forehead, one loose hook of hair, heavy eyebrows |
| 59 | Endoji | Forward | black spikes, orange flame above the brow, orange eyelids, a star in each eye |
| 77 | Nanase | Left wing-back | dark centre-parted bob over a white headband with a blue cherry blossom |
| 98 | Yuzu | Forward | blunt cream bob with straight green ends |
| 99 | Shidou | Striker | blond mane swept back in flames, pink tips with white edges, two long strands in front |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.pxg sheets p09 p27
```

```bash
.mm/env/bin/python -m duel.pxg team
```

The players are named `p01`, `p03`, `p04` and so on in `code/duel/pxg.py`. To change a shirt number, edit the first value in that player's `new(...)` line. Number 99 is named `m9` and comes from `nine.py`. The kit also comes from `nine.py`, and the hair system from `hair.py`.

Names and positions are in `code/duel/roster.py`, and the goalkeeper kits in `code/duel/keeper.py`.
