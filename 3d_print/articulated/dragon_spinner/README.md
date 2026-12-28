# Dragon wind spinner (preview)

A long, thin double spiral of wire with a green Chinese dragon winding its way up inside it. A golden pearl hangs below its tail and a drop at the end. **This is a preview: there are no print files yet, and it has not been tested in wind.**

![The spinner turning](release/images/dragon_spinner.gif)

- **The flying effect**: the spinner turns counterclockwise (seen from above). The lines of the spiral then run down past the dragon, and its coiled body seems to wind its way up, head first.
- **The dragon** has a scaled green body with a plated gold belly, open jaws with fangs, antlers, whiskers, a red mane and crest, and four clawed legs. It turns together with the spiral and hangs from two threads.
- **Size**: the spiral is 470 mm high, 104 mm wide at the top and narrower towards the bottom, with two wires of 7.5 turns each. The wires are 2.2 mm thick. The dragon is about 280 mm high.

| Going up | The head |
|---|---|
| ![The dragon](release/images/dragon_body.jpg) | ![The head](release/images/dragon_head.jpg) |

| File | What it does |
|---|---|
| `dragon_spinner.sculta` | the model |
| `build.sh` | builds `out/dragon.glb` with Sculta's strict checks (needs the changes in `tools/retopology/sculta.patch`) |
| `film.py` | colours the dragon and films the spinner in Blender |

The same spiral with a koi inside: [`koi_spinner`](../../mechanical/koi_spinner/).
