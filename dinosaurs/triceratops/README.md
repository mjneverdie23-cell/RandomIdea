# Triceratops

A detailed, realistic Triceratops at 1:32, standing on a slab of dried mud with ferns. Modelled in
[Sculta](https://github.com/wrong-nebula/sculta).

![Side view](release/images/side.jpg)

| Front | Face |
|---|---|
| ![Front](release/images/front.jpg) | ![Face](release/images/face.jpg) |
| **From behind** | **Feet** |
| ![Back](release/images/back.jpg) | ![Feet](release/images/foot.jpg) |

![Turntable](release/turntable.gif)

| | |
|---|---|
| Model | `release/triceratops.glb`, 33 MB, in metres, with colour on every point |
| Size | 293 mm from horn tips to tail tip, 105 mm tall; about 9.4 m and 3.4 m in life |
| Triangles | 1,361,730 in the GLB; 3,652,312 in the denser build used for the pictures |
| Parts | 15 Sculta scripts, all passing strict mode; 162 closed solids |

A light version for games and animation, with the same colours and scales in textures, is in [`lowpoly/`](lowpoly/).

## What is modelled

- A head with a hooked beak, open nostrils, a mouth line, folded eyelids, cheek horns, a nose horn and two ridged brow horns
- A solid bony frill, scaled on both sides, with 19 separate edge bones
- Shoulder, elbow, thigh and shin muscles under the skin
- Skin made of many-sided scales with larger raised ones between them, as in Triceratops skin fossils
- Three hooves on each front foot, with two smaller toes without hooves, and four hooves on each hind foot
- Cracked mud with older footprints; the feet press into it

Nobody knows the real colours. The brown stripes and rust-red frill are a guess.

## How it was made

Every surface is a formula in the Sculta language. The body is one shared field of bones and muscles; each ring of points
is pushed outwards from the bone until it reaches the skin, and then the scales are added. The scales come from a pattern
in space, so they run across from the body to the legs without a seam.

Python does not shape anything. It does three jobs:

- `preview.py` and `look.py`: run the same `.sculta` files in numpy for quick previews
- `paint.py` and `combine.py`: colour each point and join the parts into one GLB
- `studio.py`: takes the pictures in Blender

`check.py` compares the parts built by Sculta with the preview. The largest difference is 0.00001 mm.

## Building it again

**A normal Sculta cannot build these files.** They go past its safety limits: 512 steps in a list, 2,048 macro calls and
200,000 faces per part. `sculta.patch` raises the limits and makes the formulas run about twice as fast. It fits commit
`bdf8553`, and like Sculta itself it is under GPL-3.0-or-later. Three of Sculta's own language tests fail with it, because
they check that the old list limit is enforced.

```bash
git clone https://github.com/wrong-nebula/sculta && cd sculta && git checkout bdf8553 && git apply ../sculta.patch && cargo build --release -p sculta-cli
```

```bash
SCULTA=sculta/target/release/sculta Q=0.75 ./build.sh
```

```bash
python3 combine.py triceratops.glb triceratops.npz
```

`Q` sets the density: 0.75 gives the GLB here in about 3 minutes on 4 cores, 1.3 gives the version in the pictures.

## Limits

- This is a display model, not a print file. The parts overlap instead of being joined, and the ferns are too thin to print.
- Very close up, some scale grooves on the legs look slightly stepped.
