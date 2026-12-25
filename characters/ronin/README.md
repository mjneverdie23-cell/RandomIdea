# Wandering ronin

Anime ronin made from a character sheet, with [Sculta](https://github.com/wrong-nebula/sculta) only: modelling, assembly and pictures.
This is the detailed sculpt. A clean, light mesh of the same figure is in [`lowpoly`](lowpoly).

- `out/ronin.glb`: the whole figure (named parts, plain colours, 1 unit = 1 cm in the scripts)
- `out/review_*.png`: pictures
- `00`: the bare sculpted face, used by `01`
- `01`, `03` to `17`, `21`, `22`: one script for each section of the body and costume
- `02`, `18` to `20`: drawn face lines, fold shadows, grime and scars, traced from the sheet and pressed onto the finished surfaces as thin coloured shapes
- `ronin.sculta`: puts all parts together

Build it:

```bash
./build.sh
```
