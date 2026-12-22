# Knight Templar at vigil (Sculta)

An original 3D-printable sculpt of a 12th–13th century Knight Templar standing vigil, both gauntleted hands
resting on the pommel of a longsword planted point-down. The plaque reads "NON NOBIS", from the Order's
motto (Psalm 115, "Non nobis, Domine").

![iso](out/templar_iso.png)
![views](out/templar_preview.png)

## Details modelled

- **Great helm**: flat-topped barrel helm with twin vision slits around a centre bar, 12 breathing holes on the
  right cheek, raised cross-shaped reinforcement (vertical strip + brow band), lower rim band and rivets.
- **Mail**: chausses (legs) and sleeves with raised ring bands following each limb's curve, a mail aventail
  at the neck; plate knee cops (poleyns), elbow cops (couters), sabatons and gauntlets with knuckle plates.
- **Surcoat**: long white tunic with cloth folds, split front and back so the legs show, and a cross pattée
  raised 0.8 mm that follows the curve of the chest.
- **Longsword**: diamond-section blade with fullers, crossguard with end knobs, wrapped grip, wheel pommel.
- **Belt and empty scabbard** with buckle, hanging strap end, metal bands and chape.
- **White mantle** from the shoulders to the ground with deep folds, clasps and a chest cord.
- **Heater shield** with steel rim and raised cross, leaning against the right leg.
- **Base**: round plinth with staggered flagstones, cracks, pebbles and the motto plaque.

## Files

| File | What it is |
|---|---|
| `templar.sculta` | The model (Sculta-Pipe, millimetres). The last line unions everything into one solid, `figure`. |
| `out/templar.stl` | **Print file**: one watertight solid, 79k triangles, 3.8 MB |
| `out/templar.3mf` | Same solid with mm units embedded |
| `out/templar_color_preview.glb` | Coloured multi-part model for viewing / painting reference (not for printing) |
| `out/templar_*.png` | Preview renders |

## Print facts (checked)

- Size **76 × 80 × 143 mm** (base Ø 76 mm), volume **124 cm³** solid.
- One connected, watertight, manifold body: Sculta strict mode, plus an independent trimesh check
  (1 component, watertight).
- `--profile print --critique` shows one warning, `figure<->leather` overlap: that compares the colour-preview
  part with the merged print solid that contains it, so it does not affect the STL/3MF.

## Printing tips

- **Resin** gives the best result: the smallest features are ~0.7–1 mm (mail bands, rivets, breathing holes,
  cord, letters). Hollow in the slicer (2–2.5 mm walls, drain holes under the base).
- **FDM** works well too: the pose is compact, the mantle and shield rest on the base, and the sword tip
  touches the ground. Use 0.08–0.12 mm layers; scale to 150% for crisper mail and helm details.
- **Supports**: under the arms/gauntlets, the crossguard ends, the helm brow band, and the shield's upper edge.
  Print upright with the base on the plate.
- **Painting**: white surcoat, mantle and shield; Templar red crosses; steel helm and plate; darker mail;
  brown leather belt, scabbard and grip.

## Rebuild

```bash
sculta eval --strict --unit mm --critique --profile print --out out/templar.stl --out out/templar.3mf templar.sculta
```

```bash
sed '/^figure = union(/d' templar.sculta > /tmp/templar_scene.sculta
```

```bash
sculta eval --strict --scene --unit mm --out out/templar_color_preview.glb --render out/templar_preview.png /tmp/templar_scene.sculta
```

## Realistic version

`realistic/` holds a life-size display model of the same subject, with real linked mail and draped cloth.
It is not a print file. This folder is the 3D-printable one.

`lowpoly/` holds a light, retopologised copy of the realistic one, at about 25,000 triangles.

`santa/` holds a 3D-printable Christmas version of the light copy: Santa clothes over the armour, a hat on the helm and a gift sack in place of the sword and shield.
