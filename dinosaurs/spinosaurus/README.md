# Spinosaurus

A detailed, realistic Spinosaurus at 1:50, walking along the edge of the water. Modelled in
[Sculta](https://github.com/wrong-nebula/sculta).

![Side view](release/images/side.jpg)

| Front | Face |
|---|---|
| ![Front](release/images/front.jpg) | ![Face](release/images/face.jpg) |
| **From behind** | **Sail** |
| ![Back](release/images/back.jpg) | ![Sail](release/images/detail.jpg) |

Foot and hand:

![Foot](release/images/foot.jpg)
![Hand](release/images/hand.jpg)

![Turntable](release/turntable.gif)

| | |
|---|---|
| Model | `release/spinosaurus.glb`, 45 MB, in metres, with colour on every point |
| Size | 303 mm from head to tail, 54 mm wide, 121 mm tall; about 15.2 m, 2.7 m and 6.1 m in life |
| Triangles | 1,879,428 |
| Parts | 17 Sculta scripts, all passing strict mode; 216 closed solids |

A light version for games and animation, with the same colours and scales in textures, is in [`lowpoly/`](lowpoly/).

## What is modelled

- A long, narrow, crocodile-like snout with a pinched rosette of large front teeth, nostrils set far back and a low crest before the eyes
- An open mouth with palate, tongue and 60 separate cone-shaped teeth
- A sail from the shoulders to the hips, with the long bones of the spine showing as ridges that fan out
- Strong arms with three fingers and a large hooked thumb claw
- Feet with four long, webbed toes, pressed into the mud
- A shore that slopes into a strip of rippled water

The colours are a guess. The body follows the classic look, with strong legs and a slim tail. Newer finds suggest that the real
animal had shorter legs and a tall fin on its tail.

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
python3 combine.py spinosaurus.glb spinosaurus.npz
```

## Limits

This is a display model, not a print file. The parts overlap instead of being joined, and the ferns are too thin to print.
