# Samurai titan

A samurai take on the Armored Titan, modelled in [Sculta](https://github.com/wrong-nebula/sculta).
A fan design inspired by *Attack on Titan*.

![From the picture's camera](out/hero.png)

| | |
|---|---|
| Model | `out/samurai_titan.glb`, 16 MB, metres, about 11 m to the horn tips as posed |
| Triangles | 739,710 |
| Parts | 286, from 15 Sculta scripts, all passing strict mode |

| Mask | Back | Shield | Whole figure |
|---|---|---|---|
| ![](out/mask.png) | ![](out/back.png) | ![](out/shield.png) | ![](out/full.png) |

## How it was made

Every surface is built by Sculta, from the macros in `lib.sculta`:

- `plate`: chiselled bone plate between two edges
- `hug`: grooved plate wrapped round a limb
- `limb` and `panel`: fibrous muscle
- `digit` and `strap`: fingers, toes and bindings

`mask.sculta` is the helmet and face, written by hand from an enlarged view of the reference picture.

Python does the measuring. `trace.py` turns plate outlines traced on the picture into edge points on the posed body, and
writes the numbered scripts. `hidden.py` lays out what the picture does not show, after two photos of an Armored Titan
figure: shoulder bricks, fan plates that narrow into straps, grooved shins with bare calves, ankle bands and toes.

Blender only joins the 15 files (`combine.py`), checks that they touch (`check.py`) and renders the pictures.

## Build

The numbered scripts are included, so tracing can be skipped. Needs `sculta`, and Python with Blender's `bpy`.

```bash
python trace.py
```

```bash
./build.sh python
```

A lighter version, with about 33,000 triangles, is in [`lowpoly`](lowpoly).

## Limits

- Parts overlap rather than being fused, so 3D printing needs a voxel remesh first.
- No skeleton and no UV layout.
