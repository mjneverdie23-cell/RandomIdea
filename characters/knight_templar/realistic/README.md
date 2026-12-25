# Knight Templar, realistic version

A life-size (1.8 m) Templar knight brother of about 1250, modelled in
[Sculta](https://github.com/wrong-nebula/sculta).

![Knight Templar](out/hero.png)

| | |
|---|---|
| ![Helm](out/helm.png) | ![Hand and sword](out/hand.png) |
| ![Left side](out/left.png) | ![Back](out/back.png) |
| ![Shield arm](out/shield_arm.png) | ![Feet](out/feet.png) |

## What is in it

- **Mail**: 14,170 separate rings in the European 4-in-1 pattern, on the sleeves, coif and leg mail.
- **Great helm**: flat-topped, with lapped plates, rivets, a brass cross, sights and drilled breaths.
- **Cloth**: a belted white surcoat split for riding, and a mantle on a cord. Pleats vary in depth and
  spacing. The red crosses are cut from the same surface, so they follow the folds.
- **Arms**: broad cutting sword with fuller and wheel pommel, a bowed heater shield strapped to the forearm, and a scabbard hung at the left side.
- **Leather**: gloves with jointed fingers, belt, garters, soles, and prick-spur straps.

## Files

| File | Part | Main technique |
|---|---|---|
| `1_mail.sculta` | sleeves, leg mail, coif, spurs | rows of `torus` rings placed along each limb with `inst` |
| `2_helm.sculta` | great helm | curved `sheet` plates, `cut` for the sights and breaths |
| `3_surcoat.sculta` | surcoat, cross, belt | folded `sheet` smoothed with `subsurf` |
| `4_mantle.sculta` | mantle, cross, cord | the same, plus a twisted `sweep` cord |
| `5_gear.sculta` | sword, shield, scabbard, hands, flagstones | `loft`, `sweep`, and `remesh` to fuse the hands |
| `combine.py` | joins the five exports into one file | Blender |
| `check.py` | measures that parts touch or clear each other as they should | Blender |
| `render.py` | lights, camera and surface materials | Blender Cycles |

`out/templar_realistic.glb` is the finished model. It draws about 3.41 million triangles. The work is split
into five scripts because Sculta limits loop steps per script.

## What Sculta did and what Blender did

All the shapes come from Sculta. Blender only joins the files, measures contacts and takes the pictures. The wool weave, leather
grain, rust and staining in the images are Blender materials from `render.py`. The GLB carries plain colours
and metalness, so it looks cleaner in an ordinary viewer than in the images above.

## Build

```bash
for f in 1_mail 2_helm 3_surcoat 4_mantle 5_gear; do sculta eval --strict --scene --unit mm --out out/$f.glb $f.sculta; done
```

```bash
pip install bpy
```

```bash
python combine.py "$PWD/out/templar_realistic.glb" out/[1-5]_*.glb
```

```bash
python check.py out/1_mail.glb out/3_surcoat.glb out/4_mantle.glb out/5_gear.glb
```

```bash
python render.py --cam hero --px 1400 --spp 28 --out out/hero.png out/templar_realistic.glb
```

## Limits

- This is a display model, not a print file. The mail rings are loose and under 2 mm thick at life size, so
  they would vanish at figurine scale. The [knight at vigil](../../../3d_print/model/knight_templar/) is the 3D-printable version.
- There is no face or body under the helm and cloth.
- The dress is based on general knowledge of the period, not copied from one surviving piece.
