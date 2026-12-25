# "Ashen Wind" — anime-style ronin figure (Sculta)

An original character: a wandering ronin with ash-grey, wind-swept hair and a high ponytail,
an indigo kimono with wide hanging sleeves, a charcoal pleated hakama, a rust scarf streaming in the
wind and a straw hat slung on his back. He stands ready to draw his katana, on an octagonal rocky
base with grass tufts, cracks and an embossed "ASHEN WIND" nameplate.

![front](out/ronin_front.png)
![iso](out/ronin_iso.png)

## Files

| File | What it is |
|---|---|
| `ronin.sculta` | The model (Sculta-Pipe, millimetres). The last line unions every part into one solid, `figure`. |
| `out/ronin_ashen_wind.stl` | **Print file**: one watertight solid, 124k triangles, 5.9 MB |
| `out/ronin_ashen_wind.3mf` | Same solid with mm units embedded (opens at the right size in most slicers) |
| `out/ronin_color_preview.glb` | Coloured multi-part model for viewing / painting reference (not for printing) |
| `out/ronin_*.png` | Preview renders |

## Print facts (checked)

- Size: **74 × 79 × 152 mm** (base Ø 74 mm across flats), volume **150 cm³** solid.
- One connected, watertight, manifold body (Sculta strict mode; trimesh check: 1 component, watertight).
- Sculta `--profile print --critique` review: no warnings.

## Printing tips

- **Resin (recommended)**: details go down to ~0.8 mm (eyelashes, cords, grass, hair tips, 0.8 mm
  nameplate letters). Hollow it in your slicer (2–2.5 mm wall) with drain holes under the base to cut
  resin use from ~150 ml, and use light supports.
- **FDM**: print at 0.08–0.12 mm layers with a 0.25–0.4 mm nozzle; the fine grass and hair tips will
  soften. Scale up to 150–200% for more detail.
- **Supports needed** under the sleeves, the hat on the back, the scarf tails, the ponytail, the chin and
  the scabbards that stick out behind the left hip. Print upright, base on the plate.
- **Painting guide**: open the GLB for the colour scheme: indigo kimono, charcoal hakama, rust scarf,
  oxblood obi, ash-grey hair, amber eyes, black lacquer scabbards, bronze guards, teal hilt wrap.

## Rebuild

```bash
sculta eval --strict --unit mm --critique --profile print --out out/ronin_ashen_wind.stl --out out/ronin_ashen_wind.3mf ronin.sculta
```

```bash
sed '/^figure = union(/d' ronin.sculta > /tmp/ronin_scene.sculta
```

```bash
sculta eval --strict --scene --unit mm --out out/ronin_color_preview.glb --render out/ronin_preview.png /tmp/ronin_scene.sculta
```

`SS`, `CS` and `PS` at the top of the script set sphere segments, cross-section sides and curve samples:
raise them for an even smoother print.
