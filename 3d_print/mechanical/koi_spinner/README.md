# Koi wind spinner (preview)

A long, thin double spiral of wire with one koi inside it. The koi's body is curled like a flying Chinese dragon. A gem hangs below it and a drop at the end. **This is a preview: there are no print files yet, and it has not been tested in wind.**

![The spinner turning](release/images/koi_spinner.gif)

- **The swimming effect**: the spinner turns counterclockwise (seen from above). The lines of the spiral then run down past the koi, and its curled body seems to wind its way up, head first.
- **The koi** is one piece, about 165 mm from nose to tail measured along its body, and turns together with the spiral. It hangs from two threads, and its fins stay at least 3.8 mm away from the wire.
- **Size**: the spiral is 470 mm high, 104 mm wide at the top and narrower towards the bottom, with two wires of 7.5 turns each. The wires are 2.2 mm thick.

| From the front | A little later |
|---|---|
| ![Front](release/images/koi_1.jpg) | ![Later](release/images/koi_2.jpg) |

| File | What it does |
|---|---|
| `koi_spinner.sculta` | the model |
| `build.sh` | builds `out/koi.glb` with Sculta's strict checks (needs the changes in `tools/retopology/sculta.patch`) |
| `film.py` | colours the koi and films the spinner in Blender |
