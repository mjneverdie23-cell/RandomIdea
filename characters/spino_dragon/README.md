# Spinosaurus dragon

A dragon made from a copy of [the light Spinosaurus](../../dinosaurs/spinosaurus/lowpoly/). The original is not changed.

![Spinosaurus dragon](release/images/main.jpg)

![Turning once](release/turntable.gif)

| | |
|---|---|
| ![Back](release/images/back.jpg) | ![Head](release/images/head.jpg) |
| ![Tail](release/images/tail.jpg) | ![Hide](release/images/hide.jpg) |

- **Wings**: pulled straight out of the faces on the shoulders, so body, wing arms, hands and fingers are one closed skin. The thin wing skin between the
  fingers is separate.
- **Dragon hide**: large overlapping scales, broad plates under throat and belly, and rows of keeled scutes on the flanks. This is real
  relief, not a texture, and the whole hide is thicker than that of the original.
- **Pentagon plates**: 37 of them in two rows, left and right of the round sail, taking turns like on a Stegosaurus.
- **Tail spikes**: two pairs near the end of the tail, up to 31 mm long.

299 × 313 × 164 mm, 131 closed parts, 1.88 million triangles. File: [`release/spino_dragon.glb`](release/spino_dragon.glb), coloured.
It is made for pictures and films, not checked for 3D printing. For games, animation and phones there is a [light version](lowpoly/) with
23,504 triangles, and a [rigged one](rigged/) that roars, flies and breathes fire.

## Build it again

Sculta needs the changes in [`tools/retopology/sculta.patch`](../../tools/retopology/).

```bash
python3 make.py
SCULTA=/path/to/patched/sculta ./build.sh
python3 check.py
python3 combine.py release/spino_dragon.glb out/model.npz
python3 ../../dinosaurs/spinosaurus/studio.py main.png '{"npz": "out/model.npz", "view": [-38, 20], "at": [4, 0, 80], "h": 222}'
```

- `make.py`: copies the light model, pulls out the wings, finds the places for plates and spikes
- `dragonskin.sculta`: the relief of the hide · `plate.sculta`: plates and spikes · `wing.sculta`: the skin of the wings
- `paint.py`: the colours
- `light.py`: the [light version](lowpoly/)
- `rigged/`: the [skeleton and the motions](rigged/)
