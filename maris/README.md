# Maris Tidebreak, the Harbour Knight

A jointed figure in a chibi build (about 3 heads tall) with a realistic, collectible-style finish: sculpted face, combed blonde hair, folded cloth, shell-shaped shoulder armour, worn boots and a longsword. Made for 3D printing. She is an original character.

- Height: 162 mm. The stand is 74 mm wide.
- 7 plates, never more than four colours each. A 180 x 180 mm bed is enough.
- Joints: neck, shoulders, elbows, wrists, hips, knees.
- Hair in two halves, eyes and cape are separate pieces, so faces, folds and strands print cleanly.
- About 150 g of PLA and 26 hours with 0.12 mm layers, according to PrusaSlicer. Colour changes add time and waste to that.

**For personal, non-commercial use only.** Please do not sell the files or prints.

Status: checked on the computer only. Nobody has printed it yet, so start with one arm (`upper_arm_left`, `forearm_left`, `peg_medium`) and test how the pegs fit.

## Print files

`release/print/` has the plates as coloured 3MF files. `release/print/stl/` has every object as a single-colour STL. `release/maris_assembled.glb` is the finished figure for looking at.

| Plate | Objects | Colours |
|---|---|---|
| 1 head, hands | head, sword hand, two open hands, neck peg, 2 small pegs | skin, brown, lip pink |
| 2 hair | left half, right half | blonde |
| 3 torso | torso, 6 medium pegs | navy, white, silver, coral red |
| 4 arms, cape | 2 upper arms, 2 forearms, cape | navy, white, silver, coral red |
| 5 legs, eyes | 2 thighs, 2 eyes, 2 large pegs | white, blue, brown, coral red |
| 6 boots, sword | 2 boots, sword, pommel, 2 pins | brown, silver |
| 7 stand | piece of jetty | wood brown, white |

Settings: PLA, 0.12 mm layers, 3 walls, 15 % infill, 3 mm brim, supports on. All plates were test-sliced in PrusaSlicer with the support style "Snug". With "Organic" it reported path conflicts between objects on some plates. A 0.2 mm nozzle shows the hair and the eyelids much better, and resin is better still. Some hair tips and the edges of the outer eyelids run out thinner than 0.4 mm; a 0.4 mm nozzle leaves those last bits away.

Print the pegs lying down, as they are on the plates. They are stronger that way.

## Putting it together

1. **Eyes:** push both rods into the back of the head, rib on top, until the eyeballs sit behind the lids.
2. **Hair:** push the two halves on from the left and the right. They meet in a straight line next to the parting. Glue them to each other.
3. **Pegs:** the square end goes into the square hole, with a drop of glue. The ball then snaps into the socket of the next part.
   - neck peg: square end into the torso, ball into the neck
   - medium pegs: shoulders (square end into the arm), elbows (into the forearm), knees (into the boot)
   - large pegs: square end into the thighs, ball into the hips
   - small pegs: square end into the hands
4. **Cape:** two square pegs go into the back of the coat.
5. **Sword:** slide the grip through the hand from above, then put the pommel on.
6. **Stand:** put the pins into the holes, set the boots on them, and rest the tip of the sword in the slot.

## How far the joints move

Measured on the model, one joint at a time, until two parts touch:

| Joint | Range |
|---|---|
| Elbow | bends 70 degrees and turns |
| Shoulder | 180 degrees forward, 90 back, 37 out to the side |
| Knee | 50 degrees |
| Hip | 15 degrees forward and back (the coat stops it) |
| Wrist | 10 degrees and turns |
| Head | turns and nods 10 degrees (the long hair stops it) |

On the stand she only falls over when she leans more than about 20 degrees (calculated for solid parts).

Loose joint: put a thin layer of clear nail polish on the ball. Tight joint: turn it a few times before you push harder.

Not for children under three: small parts.

## Building it from source

`./build.sh` needs [Sculta](https://github.com/wrong-nebula/sculta) and Python with numpy, scipy, scikit-image, trimesh and manifold3d. `./make_plates.py` then writes everything in `release/`.

- `sculpt/*.py` make the fine surfaces (face, hair strands, cloth folds, hands). Sculta limits one formula to about 8,000 points, too few for this level of detail.
- `NN_*.sculta` turn them into parts with Sculta: joints, eye openings, pegs, colours. `dims.sculta` holds the joint sizes and the lengths of body, arms, legs and sword; change them there and everything follows.
- `pose.py` assembles the figure and lists what runs into what. `motion.py` measures the joints. `check.py` tests that every body is a closed solid, `thin.py` looks for walls that are too thin, `balance.py` finds the centre of mass. `studio.py` makes the pictures with Blender.
