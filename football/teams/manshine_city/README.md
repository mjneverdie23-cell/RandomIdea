# Manshine City

The squad in the teal and blue kit with black piping and white shorts. Each sheet shows the player from the front, at an angle, from the side and from the back, plus two faces.

- `team.png`: the whole squad from the front
- `team_backs.png`: the whole squad from the back, with names and numbers
- `numberNN_sheet.png`: one sheet per player

17 of the 18 players have the same medium build. Number 11 is the slim, white-haired player made earlier, the only one with black gloves.

Goalkeeper Rook (1) wears an all-purple kit with long sleeves and gloves, and only the crest and the maker's mark in front. Every shirt has the player's name over the number.

Tsunzaki is number 100 on the original list and got the free number 72 here.

| Number | Name | Position | Look |
|---|---|---|---|
| 1 | Rook | Goalkeeper | cream hair brushed up and back in ragged tufts, sharp peak on the brow |
| 2 | Damon | Centre-back | cropped black hair, two lines shaved into each temple |
| 3 | Busby | Centre-back | tall red flame over dark red shaved sides |
| 4 | Young | Centre-back | thick black shag, every tuft its own way |
| 5 | Driver | Defensive midfielder | sandy mane blown back in big blades, dark sides with pale stripes |
| 6 | Swift | Right wing-back | pale grey, long feathered fringe over one eye |
| 7 | Chris | Striker | golden waves parted in the middle over brown roots, blue eyes |
| 8 | Arthur | Left wing-back | thick black crop with a ruler-straight front, three lines at each temple |
| 9 | Agi | Centre-forward | black cornrows running into one long plait over the shoulder |
| 11 | Nagi | Forward / right winger | tousled white hair, black gloves |
| 14 | Reo | Central midfielder | violet, two long curtains in front, the rest up in a small spiked tail |
| 17 | Hiiragi | Forward | black hair up in a round bun, one thin strand before the face, a wisp at the neck |
| 20 | Niou | Centre-back | midnight violet combed straight back, waves to the shoulders |
| 30 | Wanima | Forward | black spikes with silver edges, eyebrows that end in a curl, staring eyes |
| 36 | Nishioka | Forward | russet bowl cut flicking out at the ears, big red-brown eyes |
| 44 | Chigiri | Left winger | long crimson hair, fringe over one eye, a plait on one side |
| 51 | Saramadara | Forward | thick pale blue locks, half tied behind the crown, half hanging |
| 72 | Tsunzaki | Forward | yellow mullet with a jagged fringe and a feathered tail down the neck |

## Code

After `code/setup.sh`, inside the engine folder:

```bash
.mm/env/bin/python -m duel.city sheets c03 c51
```

```bash
.mm/env/bin/python -m duel.city team
```

The players are named `c01`, `c02`, `c03` and so on in `code/duel/city.py`. To change a shirt number, edit the first value in that player's `new(...)` line. Number 11 is named `m11` and comes from `snow.py`. The kit also comes from `snow.py`, and the hair system from `hair.py`.

Names and positions are in `code/duel/roster.py`, and the goalkeeper kits in `code/duel/keeper.py`.
