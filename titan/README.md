# Samurai titan

A 3D model of a samurai version of the Armored Titan, built from one reference picture.
A fan design inspired by *Attack on Titan*.

![From the picture's camera](out/hero.png)

| | |
|---|---|
| Model | `out/samurai_titan.glb`, 43 MB, metres, about 11 m to the horn tips as posed |
| Triangles | about 1.55 million |
| Pieces | 349: one fused muscle skin and 348 pieces of armour, helmet, face, hands and toes |
| Colours | stored on the vertices, no image textures |

![Whole figure](out/full.png)
![Back](out/back.png)
![Head](out/head.png)

## How it was made

1. `body.py` sets a camera that matches the picture and poses the limbs along rays from it.
2. `muscle.py` fuses the limbs into one skin and carves the strands and fibres.
3. `armour.py` holds the bone plates traced on the picture, projects them onto the body and gives them thickness,
   bevelled edges and cracks.
4. `head.py` builds the helmet and face. The horns and crest are traced as well.
5. The same file lays out plates where the picture shows nothing: back, far sides, shins and feet. These are
   invented in the picture's style, with the Armored Titan's back and legs as a guide from general knowledge,
   not traced from a frame of the show.

## Build

Python, with Blender's `bpy` module and numpy.

```bash
python export.py out/samurai_titan.glb 0.021 0.024
```

```bash
python render.py out/samurai_titan.glb out/hero.png ref 1672 24
```

`check.py` tests that every piece touches the body or a neighbour, and that the feet reach the ground.

## Limits

- Pieces overlap rather than being fused, so it needs a voxel remesh before 3D printing.
- No skeleton and no UV layout.
- The camera distance and depth are estimates, since one picture does not fix them.
