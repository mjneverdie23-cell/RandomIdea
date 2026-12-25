# Tyrannosaurus rex

A detailed, realistic Tyrannosaurus rex at 1:40, leaning forward with open jaws on a slab of dried mud with ferns. Modelled in
[Sculta](https://github.com/wrong-nebula/sculta).

![Side view](release/images/side.jpg)

| Front | Face |
|---|---|
| ![Front](release/images/front.jpg) | ![Face](release/images/face.jpg) |
| **From behind** | **Body** |
| ![Back](release/images/back.jpg) | ![Body](release/images/detail.jpg) |

Foot and hand:

![Foot](release/images/foot.jpg)
![Hand](release/images/hand.jpg)

![Turntable](release/turntable.gif)

| | |
|---|---|
| Model | `release/trex.glb`, 41 MB, in metres, with colour on every point |
| Size | 298 mm from head to tail, 53 mm wide, 102 mm tall; about 11.9 m, 2.1 m and 4.1 m in life |
| Triangles | 1,720,888 |
| Parts | 16 Sculta scripts, all passing strict mode; 208 closed solids |

A light version for games and animation, with the same colours and scales in textures, is in [`lowpoly/`](lowpoly/).

## What is modelled

- A deep, heavy skull with a blunt snout, dark knobbly plates over the eyes and along the nose, and hollows over the skull openings
- An open mouth with palate, tongue, 50 separate teeth of uneven size and soft skin stretched across the corner of the jaws
- A thick neck, a deep chest and one massive hip, thigh and tail root, with creases across the neck, belly and tail
- Fine pebbled skin in mottled tan and dark brown, with small dark spots on the hips and thighs
- Broad feet with three walking toes and a small raised inner toe, webbing, joint pads below and plates on top, pressed into the mud
- Small arms with two clawed fingers

The colours are a guess. Fossils show small pebbly scales, finer than the ones here; they are enlarged so that they can be seen at
this size. The build and the pose follow the familiar film look.

## How it was made

It uses the method and tools of the [Triceratops](../triceratops/README.md): every surface is a formula in the Sculta
language, and Python only previews, colours, joins and photographs the parts. The T. rex and the Spinosaurus are
built from the same formulas and differ in their tables of measurements.

New here are the hands and feet. Sculta cannot melt two meshes together, so `foot.sculta` describes the foot, its toes and the
web between them as one skin. The leg and each toe are cut from that same skin and meet on it without an edge. The hands work
the same way.

`check.py` compares the parts built by Sculta with the preview. The largest difference is 0.00001 mm.

## Building it again

A normal Sculta cannot build these files, because they go past its safety limits. Use the patched version described in the
[Triceratops README](../triceratops/README.md#building-it-again), then:

```bash
SCULTA=../triceratops/sculta/target/release/sculta Q=0.8 ./build.sh
```

```bash
python3 combine.py trex.glb trex.npz
```

## Limits

This is a display model, not a print file. The parts overlap instead of being joined, and the ferns are too thin to print.
