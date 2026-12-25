# Aurelmoor Castle — original fairytale castle (Sculta)

An original fairytale castle on a rocky hill, designed for 3D printing: ivory stone, deep-teal spires,
gold finials and crimson pennants.

![iso](out/aurelmoor_iso.png)
![views](out/aurelmoor_preview.png)

## Details modelled

- **Great tower** rising through the palace roof: corbelled crown, tall arched windows, a rose window with
  8 spokes, a 34 mm spire, gold finial and pennant.
- **Palace hall**: steep gabled roof with ridge finials and two dormers, arched windows on three sides,
  a wooden planked door, and a balcony with balusters, railing and corbels.
- **Four palace towers** (front pair lower, back pair taller with pennants) and **two slender turrets**
  clinging to the great tower.
- **Curtain wall**: octagonal, with 40 merlons, eight round towers with corbelled tops, two arched
  windows each, conical roofs and finials; the two gate towers are larger.
- **Gatehouse** with an arched gate, iron portcullis, window and pyramid roof.
- **Grounds**: rocky hill with uneven layers, boulders, ten pine trees, a 13-step grand staircase with
  sloped parapets, and an "AURELMOOR" nameplate on the plinth.

## Files

| File | What it is |
|---|---|
| `aurelmoor.sculta` | The model (Sculta-Pipe, millimetres). The last line unions everything into one solid, `castle`. |
| `out/aurelmoor.stl` | **Print file**: one watertight solid, 43k triangles, 2.0 MB |
| `out/aurelmoor.3mf` | Same solid with mm units embedded |
| `out/aurelmoor_color_preview.glb` | Coloured multi-part model for viewing / painting reference (not for printing) |
| `out/aurelmoor_*.png` | Preview renders |

## Print facts (checked)

- Size **124 × 126 × 137 mm** (plinth Ø 124 mm), volume **291 cm³** solid.
- One connected, watertight, manifold body: Sculta strict mode, `--profile print --critique` review with no
  warnings, and an independent trimesh check (1 component, watertight).

## Printing tips

- **Hollow it** (resin) or use 10–15% infill (FDM): the hill and plinth are most of the volume.
- **Resin**: smallest features are ~0.8 mm (pennant poles, balusters, portcullis bars, finial spikes).
  2–2.5 mm walls with drain holes under the plinth.
- **FDM**: 0.1–0.12 mm layers. Conical roofs, the hill and the stairs print without supports;
  the roof eaves, dormer roofs, balcony and pennants need a few. Scale to 150% for crisper windows and merlons.
- **Painting**: ivory walls, teal roofs, gold finials and ridge, crimson pennants, dark iron portcullis,
  wooden door, grey-green rock and dark green pines.

## Rebuild

```bash
sculta eval --strict --unit mm --critique --profile print --out out/aurelmoor.stl --out out/aurelmoor.3mf aurelmoor.sculta
```

```bash
sed '/^castle = union(/d' aurelmoor.sculta > /tmp/castle_scene.sculta
```

```bash
sculta eval --strict --scene --unit mm --out out/aurelmoor_color_preview.glb --render out/aurelmoor_preview.png /tmp/castle_scene.sculta
```
