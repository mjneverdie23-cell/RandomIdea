# Santa Ride

A hand-cranked toy you can 3D print. Turn the peppermint crank clockwise and Santa's sleigh, four reindeer and Rudolph drive round the Christmas house. Three turns make one lap. Turning it the other way is fine too.

- Size: 240 x 184 mm, 74 mm high. It needs a 256 x 256 mm print bed.
- No screws, bearings or metal parts.
- The roof lifts off. A battery tea light up to 37 mm wide fits inside and shines through the windows. Never use a real candle.

## Print files

`release/print/` has nine plates as 3MF files. Each needs at most four colours, so one AMS is enough if you change spools between plates. `release/print/stl/` has every object as a single-colour STL.

| Plate | Print once | Colours | Supports |
|---|---|---|---|
| 1 base | base | white | no |
| 2 outer deck | outer deck | white, light blue | no |
| 3 middle deck | middle deck, 4 trunks | white, light blue, brown | no |
| 4 gears | ring gear, crank gear, harness | yellow (one colour, any will do) | no |
| 5 house | house, roof, chimney, crank | red, white, green, brown | no |
| 6 trees, gifts | 4 trees, 2 candy canes, 6 presents | green, white, red, yellow | no, use a brim |
| 7 sleigh | sleigh, sack | red, white, brown, yellow | tree supports |
| 8 Santa | Santa, snowman | red, white, black, skin | tree supports |
| 9 reindeer | 2 pairs, Rudolph | brown, white, red, black | tree supports |

Settings: PLA, 0.4 mm nozzle, 0.2 mm layers, 3 walls, 15 % infill. Leave the brim on "auto". Place the prime tower in the free strip in front of plate 2. Everything is already turned the right way up for printing.

Print plates 1 and 4 first and try the gears before printing the rest.

## Putting it together

1. Lay the ring gear in the base, over the round wall in the middle, pins up.
2. Slide the crank gear over the tall axle at the narrow end so that the teeth meet. Turn it: it should run freely.
3. Press the outer deck on. The crank shaft comes up through its hole.
4. Press the middle deck on. It has three keys and fits only one way round.
5. Push the crank onto the square shaft.
6. Going anticlockwise, seen from above: the two pins that are furthest apart (21 mm) are for the sleigh. The next two pairs of pins carry the reindeer pairs, the last one Rudolph.
7. Put the sleigh on. Slide one end of the harness into its front. Set both reindeer pairs on their pins with the harness between them. Slide Rudolph onto the front end, then press him onto his pins.
8. Drop the sack behind the seat, then Santa in front of it.
9. Place the house over the raised block, then the roof and the chimney. Trees go on the trunks. Candy canes, presents and the snowman have their own holes and pockets.

The decks and figures are push fits. Use a drop of glue where one is loose, but keep glue away from the gears. A little silicone grease or candle wax under the ring gear makes it run more smoothly.

Not for children under three: small parts.

## Building it from source

`./build.sh` needs [Sculta](https://github.com/wrong-nebula/sculta) and Python with numpy, trimesh and manifold3d. All shapes are made in the Sculta files: `dims.sculta` holds the shared sizes, each numbered file is one part. `make_plates.py` only fuses the colours, lays out the plates and writes the files.

| | |
|---|---|
| Gears | module 2, 84 and 28 teeth, 20 degree involute, 7 mm thick |
| Play between teeth | about 0.46 mm |
| Play of turning parts | 0.2 to 0.8 mm |
| Push fits | 0.15 mm per side |

## Physics simulation

`simulation/santa_ride_sim.py` runs the toy in MuJoCo: a finger pushes the knob, and only contact between the parts moves the rest. The sleigh and reindeer sit loose on their pins, without glue. At 1.5 crank turns a second:

| Friction between plastic parts | Push on the knob | Result |
|---|---|---|
| 0.2 (greased) | 0.4 N | runs |
| 0.35 (normal PLA) | 0.8 N | runs |
| 0.5 (rough) | 1.5 N | runs |
| 0.7 (very rough) | 2.9 N | runs |

The first design, with a short axle and a tall knob, jammed at 0.5. That is why the axle now reaches up into the crank. The simulation assumes perfectly sized rigid parts, so it does not replace a test print.
