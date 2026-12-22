# Knight Templar, rigged: the victory salute

![victory](out/victory.gif)

He lifts his hand off the pommel, dips to take the planted sword, sweeps it across his
front and thrusts it overhead. The GIF and video show the first 2.5 seconds (frames 0 to 50, 20 per
second) and then hold; the animation in the rigged file runs 4.6 seconds, adding a second pump of the
sword and a longer hold with the cloak in the breeze.

| File | What it is |
|---|---|
| `out/victory.gif`, `out/victory.mp4` | The motion, shown on the realistic knight (3.4 million triangles) |
| `out/templar_rigged.glb` | The light knight (24,824 triangles) with skeleton, skin weights and the `victory` animation. Opens in Blender, Unity, Unreal and Godot |

## Who did what

| Step | Tool |
|---|---|
| The knight himself | Sculta (it has no skeletons or animation) |
| Skin weights for arms, right hand, legs, surcoat and coif | [BoneDry](https://github.com/wrong-nebula/bonedry), one group at a time (`bind.py`) |
| Independent read-back and lint of the finished file | BoneDry |
| Key poses, two-bone arm and leg solving, finger curls, sword grip | `motion.py`. BoneDry can aim one limb per clip and has no finger keys in 3D |
| Cloak | `cloak.py`. BoneDry only simulates flat capes it generates itself, so this simulates the sculpted pleats and hands the result to 117 cloak bones |
| Quick previews | Jolteon |
| Final frames | Blender Cycles, same studio and materials as `../realistic` |

## The skeleton

154 bones: spine, neck and head; both collarbones; right arm with three forearm twist
steps, hand and all five fingers; left arm (its fist and the shield ride on the forearm);
legs and feet; the sword; and the cloak grid. The sword is its own bone under the root
because it starts planted in the ground; from 1.18 s it moves exactly with the hand.

The rigged copy differs from the sculpted one in one way: the thighs are slimmed where the
skirt hides them, so a bent knee cannot poke through.

## Rebuild

    BONEDRY=/path/to/bonedry PYTHON=/path/to/python-with-bpy ./build.sh frames

To stop at frame 50 as the GIF here does, add `--to 50` to the `render.py` line.
