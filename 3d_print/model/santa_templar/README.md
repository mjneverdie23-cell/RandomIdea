# Santa Templar

A Christmas copy of the retopologised knight in [`characters/knight_templar/lowpoly`](../../../characters/knight_templar/lowpoly), made for 3D printing. Built in Sculta.

![Coloured model](out/views.png)

- The armour is covered by a red Santa coat with white fur trim, a wide black belt, boots and a red cape.
- One plain white cross on the chest and one on the back of the cape, raised about 1 mm so they show in print.
- The great helm stays, with a Santa hat over the top of it.
- The sword, scabbard and shield are gone. The right hand holds a gift sack by the neck; the left rests at the side.
- Two wrapped presents and a little snow are on the base.

## Printing

![The one-piece print file](out/print_solid.png)

| | |
|---|---|
| Size | 118 x 118 x 211 mm |
| Pieces | 1 watertight solid, flat base |
| Triangles | 174,344 |
| Thinnest wall measured | about 0.9 mm |

- Needs supports under the coat hem, the boot tops, the left hand, the right cuff, the hat brim and the pom-pom.
  The cape and the sack stand on the base, so they hold themselves up.
- The breathing holes in the helm are about 0.8 mm across. A resin printer shows them; a 0.4 mm nozzle may fill them.
- Scaling below about 90% takes the thinnest parts under 0.8 mm.
- The colour version slices in PrusaSlicer. It has not been test-printed.

## Files

- `out/santa_templar.stl`, `out/santa_templar.3mf`: for printing, in millimetres, one colour
- `out/santa_templar.glb`: coloured, life size, for viewing or as a painting guide
- `1_coat` to `6_base`: the parts. `santa_templar.sculta` joins them in colour, `santa_templar_print.sculta` as one solid
- `./build.sh` rebuilds everything

## Release pack

`release/` holds the version for sharing, and `santa_templar.zip` is the same folder zipped:

- `print/`: colour 3MF files with 4 colours (one AMS) and 8 colours, and a one-colour STL
- `images/`: renders, plus a turntable as GIF and MP4
- `README.txt` and `LICENSE.txt`: print notes, and the non-commercial licence (CC BY-NC 4.0)

![Turntable](release/images/santa_templar_turntable.gif)

`make_color_3mf.py` makes the colour files after `./build.sh`. It needs `numpy`, `scipy`, `trimesh` and `embreex`.
It only assigns colours; the shape still comes from Sculta.
