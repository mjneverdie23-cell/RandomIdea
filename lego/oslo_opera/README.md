# Oslo Opera House in LEGO bricks (2,732 pieces)

A fan-made brick model of the Oslo Opera House with its sloping marble roofs, glass foyer, leaning columns, oak wall and fly tower, standing in the fjord. 64 × 51 cm, 22 cm high, roughly 4 kg (estimate).

![360 degree view](release/images/oslo_opera_360.gif)

| File in `release/` | What it is |
|---|---|
| `instructions.pdf` | every step with new pieces outlined and a parts box, parts list at the end (92 steps) |
| `oslo_opera.mpd` | the model with building steps, LDraw format: open in BrickLink Studio or LeoCAD |
| `bricklink_wanted_list.xml` | BrickLink: Want > Upload > "Upload BrickLink XML format" |
| `parts_list.csv` | parts, colours, quantities |
| `images/` | the 360° GIF and pictures |

**Details:** walkable roofs made of 18° slopes, foyer behind real glass panels, four leaning columns, wavy oak wall in brown and nougat, tinted glass under the roof edges, windows at the back, café with umbrellas, visitors on the marble, a boat, the yellow marker pole and a small version of the floating glass sculpture.

**Simplified:** the real slopes meet at odd angles; here they rise straight and widen one stud per row, so their outer edges are stepped. The buildings around the opera are left out.

**How it was made:** `opera.py` lays out real LDraw parts on the stud grid with the small engine in `engine.py`; `export.py` works out the building order and writes the files; `instructions.py`, `render.sh` and `make_pdf.py` make pictures and booklet. Part loader and picture page are shared with `../dravens_blade`. `build.sh` runs it all.

**Checked by computer:** 2,732 pieces, all in one connected assembly, no two pieces overlap, no stud runs into solid plastic, and in the building order every piece has something to hold on to and room to be put in place. LeoCAD opens the file.

**Not checked:** it has not been built from real bricks, and whether every part is sold in its colour. Studio marks part/colour pairs that do not exist; swap those for smaller pieces or a neighbouring colour.

Not an official LEGO® set. Not made, approved or sponsored by the LEGO Group, the Norwegian National Opera & Ballet or Snøhetta. For private, non-commercial use. Part shapes: LDraw.org Parts Library (CC BY 4.0).
