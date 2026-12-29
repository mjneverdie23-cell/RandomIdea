# Light versions of the dragon and the dinosaurs

The finished models are in [`dinosaurs/NAME/lowpoly`](../../dinosaurs/) and [`characters/dragon/lowpoly`](../../characters/dragon/lowpoly/). This folder holds
the programs that make them.

The five animals laid out again as clean, light meshes for games, animation and phones. Each body is **one skin**: legs, toes, jaw,
frill, sail and wing arms grow out of the same grid of four-sided faces. The scales and colours of the detailed models are
stored in textures.

![T. rex](../../dinosaurs/trex/lowpoly/comparison.jpg)
![Spinosaurus](../../dinosaurs/spinosaurus/lowpoly/comparison.jpg)
![Triceratops](../../dinosaurs/triceratops/lowpoly/comparison.jpg)
![Ankylosaurus](../../dinosaurs/ankylosaurus/lowpoly/comparison.jpg)
![Dragon](../../characters/dragon/lowpoly/comparison.jpg)

Left: the detailed model. Middle: the light model with its textures. Right: its faces.

| | Detailed | Light | Less by | Faces of the skin | All faces | GLB | Off by |
|---|---|---|---|---|---|---|---|
| T. rex | 1,322,164 triangles | 11,816 triangles | 112 times | 3,644 | 5,908 | 5.6 MB | 0.07 mm, 95 % within 0.39 mm |
| Spinosaurus | 1,393,108 triangles | 15,104 triangles | 92 times | 4,512 | 7,552 | 6.3 MB | 0.08 mm, 95 % within 0.32 mm |
| Triceratops | 1,002,038 triangles | 9,616 triangles | 104 times | 3,080 | 4,808 | 6.5 MB | 0.10 mm, 95 % within 0.60 mm |
| Ankylosaurus | 1,347,520 triangles | 17,624 triangles | 76 times | 2,788 | 8,812 | 7.9 MB | 0.11 mm, 95 % within 0.50 mm |
| Dragon | 2,047,754 triangles | 35,612 triangles | 58 times | 5,868 | 17,806 | 7.5 MB | 0.11 mm, 95 % within 0.46 mm |
| [Spinosaurus dragon](../../characters/spino_dragon/lowpoly/) | 1,875,656 triangles | 23,504 triangles | 80 times | 5,630 | 11,752 | 7.6 MB | 0.13 mm, 95 % within 0.55 mm |

"Off by" is the distance from the light skin to the detailed one, for the middle point and for 95 % of all points. The scales
stand out more than that in places; the relief texture shows them instead.

## Files

| In `lowpoly/` of each animal | For |
|---|---|
| `ANIMAL_low.glb` | ready to use: mesh, colour and relief in one file |
| `ANIMAL_low.obj`, `.mtl` | the same mesh with its four-sided faces, for Blender and other modelling programs |
| `ANIMAL_color.jpg`, `ANIMAL_normal.jpg` | the textures of the OBJ, 4096 x 4096 |

## How it was made

1. `retopo.py` lays rings of points around the body, limbs, fingers and toes, joins them into one grid and pulls that onto the
   detailed model. `small.py` thins out teeth, claws, horns, armour and wing skins.
2. **Sculta** builds every skin from those points (`lowpoly/ANIMAL_low.sculta`) and checks it: closed, turned the right way, no part of a
   skin passing through itself. All five pass in strict mode.
3. `bake.py` unrolls the mesh Sculta made and stores the colour and fine relief of the detailed model in the textures.

Python finds where the points go; Sculta makes the meshes. `cage.py`, `fit.py` and `layout.py` hold the tools for step 1, `show.py` and
`pictures.py` take the pictures in Blender.

## Building it again

A normal Sculta cannot build these files. `sculta.patch` contains the changes used for the detailed animals. It fits commit `bdf8553` and is
under GPL-3.0-or-later like Sculta itself. It adds:

- `cage(points, faces)`: one closed skin from points and three- or four-sided faces
- `mesh | relief("f", fine)`: moves every point outwards by the height that `def f(x, y, z, nx, ny, nz)` returns; steps steeper than `fine` get
  finer faces. Used with `subsurf` for the hide of the [Spinosaurus dragon](../../characters/spino_dragon/)
- `pick(w, a, b)`: blends from a to b and skips the side that does not count
- `spl(T, h, x)`: a smooth curve through a table

In this folder:

```bash
git clone https://github.com/wrong-nebula/sculta && git -C sculta checkout bdf8553 && git -C sculta apply ../sculta.patch
```

```bash
cargo build --release --manifest-path sculta/Cargo.toml -p sculta-cli
```

```bash
python3 retopo.py trex && SCULTA=$PWD/sculta/target/release/sculta ./build.sh trex && python3 bake.py trex
```

The Spinosaurus dragon uses the faces of the light Spinosaurus, so `python3 retopo.py spinosaurus` comes first, then its own
[`light.py`](../../characters/spino_dragon/light.py) in place of `retopo.py`.

Python needs numpy, scipy, trimesh, embreex and Pillow.

## Limits

- Only the animals are here. The ground, plants, water, ruins, sword and shield of the detailed models are left out.
- Teeth, claws, horns, spikes, plates, eyes, tongue and the skins and thin bones of the wings are separate closed parts that sit in
  the body.
- There is no skeleton inside yet. The faces run in rings around limbs, neck and tail, so the model is ready for one.
- These are not print files.
