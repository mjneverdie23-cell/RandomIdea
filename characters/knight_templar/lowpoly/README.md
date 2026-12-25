# Knight Templar, light version

A retopologised copy of [`../realistic`](../realistic): the same knight laid out again as a clean, light mesh
for games, animation and phones. Built in Sculta.

![Detailed, light, and light with its faces drawn](out/comparison.png)

| | Detailed | Light |
|---|---|---|
| Triangles | 3,410,056 | 24,824 |
| GLB size | 27.8 MB | 0.7 MB |

About three quarters of the light mesh is four-sided faces (9,262 quads). The rest are triangles, mainly on the
hands, the crosses, the eye slits and the stones.

## How it was made

Sculta has no tool for snapping planes onto a surface by hand, as retopology is done in Blender. The knight's
cloth, limbs, helm and shield are defined as grids of points, so the light version evaluates those same
surfaces on much coarser grids. Loops run round the limbs and along the pleats, with extra ones at the elbows
and ankles. The hands are the exception: they are fused, then reduced with `decimate`, so they are triangles.

## How close it is

Distance from the detailed surface, at life size (the knight is 1.8 m tall). From `compare.py measure`.

| Part | Typical | 95% within |
|---|---|---|
| Coat | 0.5 mm | 1.7 mm |
| Mantle | 0.6 mm | 2.1 mm |
| Mail arms | 1.0 mm | 3.6 mm |
| Mail legs | 0.9 mm | 3.3 mm |
| Helm | 0.3 mm | 1.7 mm |
| Hands | 0.1 mm | 0.5 mm |

## Files

- `templar_low.sculta`: the model
- `out/templar_low.glb`: triangles, with plain colours, in metres
- `out/templar_low.obj`: keeps the four-sided faces, no colours, in millimetres. In Blender's OBJ import set
  Scale 0.001, Forward Y, Up Z.
- `compare.py`: measures it against the detailed model and draws the pictures

```bash
sculta eval --strict --scene --unit mm --out out/templar_low.obj --out out/templar_low.glb templar_low.sculta
```

## Limits

- Mail is a smooth skin. Rings, rivets, breathing holes and stitches are gone. Baking the detailed model into
  a normal map would bring back their look, and has not been done.
- It has no UV layout and no skeleton. The parts are separate closed shells, not one joined skin.
