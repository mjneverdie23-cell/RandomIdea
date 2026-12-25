# Ankylosaurus

A detailed, realistic Ankylosaurus at 1:24, walking on a slab of dried mud with ferns. Modelled in
[Sculta](https://github.com/wrong-nebula/sculta).

![Side view](release/images/side.jpg)

| Front | Face |
|---|---|
| ![Front](release/images/front.jpg) | ![Face](release/images/face.jpg) |
| **From behind** | **Armour** |
| ![Back](release/images/back.jpg) | ![Armour](release/images/armour.jpg) |

![Turntable](release/turntable.gif)

| | |
|---|---|
| Model | `release/ankylosaurus.glb`, 42 MB, in metres, with colour on every point |
| Size | 278 mm from beak to tail club, 100 mm wide across the spikes, 74 mm tall; about 6.7 m, 2.4 m and 1.8 m in life |
| Triangles | 1,731,964 |
| Parts | 17 Sculta scripts, all passing strict mode; 278 closed solids |

A light version for games and animation, with the same colours and scales in textures, is in [`lowpoly/`](lowpoly/).

## What is modelled

- A low, wide skull covered in flat bony tiles, with a broad beak, open nostrils, a mouth line and four corner horns
- Two collars on the neck, each with six large keeled plates
- 134 separate armour plates, collars included: keeled ovals in rows across the back and tail, and flat spikes along the flanks
- Small bony studs and many-sided scales between the plates
- A stiff tail ending in a club made of two large and two small knobs grown together
- Five hooved toes on each front foot and three on each hind foot, pressed into the mud

Nobody knows the real colours, and the exact position of the plates is only partly known. Both are a guess here.

## How it was made

It uses the method and tools of the [Triceratops](../triceratops/README.md): every surface is a formula in the Sculta
language, and Python only previews, colours, joins and photographs the parts. New here is the armour. Each plate finds its
own spot: a formula walks from the middle of the body to the skin, reads which way the skin faces, and turns the plate to match.

`check.py` compares the body, head, legs, club and ground built by Sculta with the preview. The largest difference is 0.00001 mm.

## Building it again

A normal Sculta cannot build these files, because they go past its safety limits. Use the patched version described in the
[Triceratops README](../triceratops/README.md#building-it-again), then:

```bash
SCULTA=../triceratops/sculta/target/release/sculta Q=0.8 ./build.sh
```

```bash
python3 combine.py ankylosaurus.glb ankylosaurus.npz
```

## Limits

This is a display model, not a print file. The parts overlap instead of being joined, and the ferns are too thin to print.
