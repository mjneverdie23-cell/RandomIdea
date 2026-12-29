# Spinosaurus dragon, light version

A light copy of [the detailed model](..): one closed skin of 5,630 four-sided faces and 130 small parts, 23,504 triangles in total instead of
1,875,656. The dragon hide and the colours are in the textures.

![Detailed, light and its faces](comparison.jpg)

- `spino_dragon_low.glb`: ready to use, with its textures inside
- `spino_dragon_low.obj`, `.mtl`, `spino_dragon_color.jpg`, `spino_dragon_normal.jpg`: the four-sided faces, for Blender and similar programs
- `spino_dragon_low.sculta`: the model as Sculta builds it

The scales stand out in the light but not in the outline: from very close, the edges of the body and the sail are smoother than on the detailed model.
There is no skeleton inside; the [rigged version](../rigged/) has one. It is not a print file.

## Build it again

In [`tools/retopology`](../../../tools/retopology/), with the Sculta described there:

```bash
python3 retopo.py spinosaurus && python3 ../../characters/spino_dragon/light.py && SCULTA=$PWD/sculta/target/release/sculta ./build.sh spino_dragon && python3 bake.py spino_dragon
```
