# Koi wind spinner (preview)

A hanging spiral that turns in the wind, with two koi swimming up it, one on each side. **This is a preview: there are no print files yet.**

![The spinner turning](release/images/koi_spinner.gif)

- **The climbing effect** works like a barber's pole. The spiral rises to the right and the spinner turns clockwise (seen from above), so the lines seem to run upwards. The koi lie along the spiral with their heads up, half a turn apart: as one goes round the back, the other comes to the front.
- **The blades** are cupped, which is meant to make wind from any side turn it the same way. This has not been tested or simulated.
- **The spiral wall** is 0.8 mm thick, which is two lines of a 0.4 mm nozzle.
- **The koi** are full round bodies that pass through the wall, so their backs show on the outside and their bellies on the inside.
- **Size**: the spiral is 214 mm high; with ring and bead 254 mm, and 105 mm across the fins.

| File | What it does |
|---|---|
| `koi_spinner.sculta` | the model |
| `build.sh` | builds `out/koi.glb` with Sculta's strict checks (needs the changes in `tools/retopology/sculta.patch`) |
| `film.py` | colours the koi and renders the turning preview in Blender |

| One koi from the front | The other coming round |
|---|---|
| ![Front](release/images/koi_front.jpg) | ![Side](release/images/koi_side.jpg) |
