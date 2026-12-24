# Maris Tidebreak, the Harbour Knight

A statue for 3D printing in one piece: long blonde hair, blue eyes, navy coat, floor-length cape, tall boots and a longsword, on a round piece of jetty. The head is large (she is about 3.5 heads tall), the finish is realistic: sculpted face, combed hair, folded cloth. She is an original character.

- One closed solid. Nothing to assemble, no joints.
- Height: 191 mm with the stand. The stand is 74 mm wide, the whole figure 80 x 80 mm.
- Printers with 180 mm height (such as the A1 mini): scale to 93 %.

**For personal, non-commercial use only.** Please do not sell the files or prints.

Status: checked on the computer and test-sliced in PrusaSlicer. Nobody has printed it yet.

## Print files

| File in `release/print/` | For |
|---|---|
| `maris_one_piece.stl` | one colour, also for painting by hand and for resin |
| `maris_one_piece_4_colours.3mf` | one AMS: skin, blonde, navy, brown. The trim, sash and sword are blonde (gold), shirt and trousers brown |
| `maris_one_piece_8_colours.3mf` | two AMS: skin, blonde, navy, brown, white, silver, coral red, light blue |

`release/maris.glb` is the coloured model for looking at.

| Version (0.2 mm layers) | Filament | Time |
|---|---|---|
| One colour | 160 g with supports | 16.5 hours |
| 4 colours | plus waste | plus about 1,700 colour changes |
| 8 colours | plus waste | plus about 2,700 colour changes |

A standing figure in one piece has several colours in nearly every layer, so the printer changes colour thousands of times. That adds days and a lot of waste. Check the estimate in your slicer before you start. Printing in one colour and painting by hand is much quicker and gives the most realistic result.

Settings: 0.4 mm nozzle, 0.12 to 0.2 mm layers, 3 walls, 15 % infill, 4 mm brim, supports on, style "Snug" (normal supports). With "Organic" (tree) supports PrusaSlicer reported a branch that may be lost, so look at the preview first. A 0.2 mm nozzle or resin shows the face and hair much better. Some hair tips run out thinner than 0.4 mm; a 0.4 mm nozzle leaves those last bits away.

Take the supports off carefully around the sword, the fingers and the hair tips.

Not for children under three: small, breakable parts.

## Building it from source

`./build.sh` needs [Sculta](https://github.com/wrong-nebula/sculta) and Python with numpy, scipy, scikit-image, trimesh and manifold3d. `python3 make_print.py` then melts everything into one solid and writes `release/`.

- `dims.sculta` holds the colours and the lengths of body, arms, legs and sword; change them there and everything follows.
- `sculpt/*.py` make the fine surfaces (face, hair strands, cloth folds, hands). Sculta limits one formula to about 8,000 points, too few for this level of detail. `sculpt/frames.py` holds the pose.
- `NN_*.sculta` make the coloured parts with Sculta, among them the eye openings, eyes, lashes and lips.
- `check.py` tests that every part is a closed solid, `thin.py` looks for walls that are too thin, `studio.py` makes the pictures with Blender.
