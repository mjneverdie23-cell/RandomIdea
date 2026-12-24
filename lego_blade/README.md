# Draven's Blade in LEGO bricks (992 pieces)

A fan-made brick model of one of Draven's blades from League of Legends, after a concept picture by another artist (not included here). About 50 cm tall on its stand, 33 cm wide, 13 cm deep, roughly 650 g.

| File in `release/` | What it is |
|---|---|
| `instructions.pdf` | 31 pages: every step with new pieces outlined and a parts box, parts list at the end |
| `dravens_blade.mpd` | the model with building steps, LDraw format: open in BrickLink Studio or LeoCAD |
| `bricklink_wanted_list.xml` | BrickLink: Want > Upload > "Upload BrickLink XML format" |
| `parts_list.csv` | parts, colours, quantities |
| `images/` | pictures and a short build GIF |

**Colours:** black 489, dark bluish gray, light bluish gray, white. Only four, so pieces are easy to gather.

**How it was made:** outline traced (`shape.py`) → 3D concept in Sculta (`make_concept.py`, `concept.sculta`) → real LDraw parts laid out by a solver (`solve.py`, `build.py`, `model.py`, `stand.py`) → checks and export (`finish.py`, `weak.py`, `export.py`) → pictures and booklet (`instructions.py`, `make_pdf.py`, `view/`). `build.sh` runs it all.

**Checked by computer:** all pieces hang together by studs, no pieces overlap, no stud runs into plastic, the feathers use a 3-4-5 triangle so both ends land on studs, the stand grips the blade with 14 studs, it tips over only beyond about 13°. LeoCAD opens the file without missing parts.

**Not checked:** it has not been built from real bricks yet, and whether every part is sold in its colour. Studio marks part/colour pairs that do not exist; swap those for a neighbouring gray or smaller pieces.

Not an official LEGO® set. Not made, approved or sponsored by the LEGO Group or Riot Games. For private, non-commercial use. Part shapes: LDraw.org Parts Library (CC BY 4.0).
