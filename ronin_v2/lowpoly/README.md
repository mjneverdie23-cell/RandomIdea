# Wandering ronin, light version

A retopologised copy of [the detailed ronin](..): the same figure laid out again as a clean, light mesh for games and
animation. All modelling is done in Sculta.

![Detailed, light, and light with its faces drawn](out/comparison.png)

[Close-ups of the face, hand, foot and shoulder guard](out/comparison_details.png)

| | Detailed | Light |
|---|---|---|
| Triangles | 999,138 | 77,984 |
| GLB size | 20.6 MB | 2.5 MB |
| Parts | 157 | 394 (every hair lock and nail is its own part) |

About 18,300 of the light triangles are drawn lines: stubble, face lines, fold shadows, grime and scars. The model
without them is about 59,650 triangles, and 92% of its faces are four-sided. Leave out `02`, `18`, `19` and `20` in
`ronin_low.sculta` to drop the lines.

## How it was made

Each script lays out one section again by hand, using the same measurements as the detailed script with the same number.

- Face: one closed skin. Its rows bend round the eyelids and the lips.
- Right arm, shoulder and chest: one skin. Its rings run up the arm, turn over the shoulder and cross the chest.
- Fingers and toes: one part each, with rings on both sides of every joint.
- Cloth: the detailed model's own fold formulas on a coarse grid.
- Hair: two or four faces round each lock.
- Drawn lines: the detailed model's drawings, pressed onto the light surfaces. These are triangles.

What the clothes hide is left out, such as the left arm under the sleeve.

## How close it is

Distance from the visible detailed surface, from about 6,000 to 11,000 sample points for each row. He stands about 1.9 m
tall.

| Part | Typical | 95% within |
|---|---|---|
| Face, neck | 1.0 mm | 7.0 mm |
| Ears | 1.3 mm | 3.5 mm |
| Hair | 1.4 mm | 7.8 mm |
| Chest, right arm | 3.2 mm | 12.0 mm |
| Hands | 1.5 mm | 4.7 mm |
| Feet | 1.3 mm | 5.1 mm |
| Bandages | 1.6 mm | 5.6 mm |
| Kimono | 1.4 mm | 3.8 mm |
| Hakama, gaiters | 1.4 mm | 3.2 mm |
| Scarf | 1.2 mm | 3.0 mm |
| Shoulder guard | 1.1 mm | 2.1 mm |
| Belt, gourd | 1.3 mm | 2.7 mm |
| Sword | 1.0 mm | 2.2 mm |
| Sandals | 1.1 mm | 2.4 mm |

## Build

```bash
./build.sh
```

`out/ronin_low.glb` has triangles and colours. `out/ronin_low.obj` keeps the four-sided faces but has no colours; in
Blender's OBJ import set Forward Y, Up Z.

## Limits

- Muscle shapes, tendons, rope strands, small bandage folds and most of the stubble are gone. Baking the detailed model
  into a normal map would bring back their look, and has not been done.
- No UV layout and no skeleton.
- The parts are separate closed shells that overlap, not one joined skin. Fingers are not welded to the palm.
