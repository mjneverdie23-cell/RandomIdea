# Elf warrior, detailed version

The high-detail version of the low-poly elf in `../`, built from the same measurements with Sculta only.

![Views](out/views.png)
![Details](out/details.png)

| | Low-poly | Detailed |
|---|---|---|
| Triangles | 16,754 | 671,904 |
| Parts (all watertight) | 86 | 106 |
| Height | 178 cm | 178 cm |
| File | `../out/elf.glb` | `out/elf_detailed.glb` (13 MB) |

## Build

```bash
./build.sh
```

Each numbered script builds one section at the same time; `elf_detailed.sculta` joins them and sets the shading.

| Script | Content |
|---|---|
| `01_head` | smooth face, sharp chin and jaw, eyelids, eyes, lashes, brows, lips, ears |
| `02_hair`, `03_fringe` | long hair and fringe with strands running along the flat planes |
| `04_body` | neck, shoulders and bare arm as one skin, dark sleeve, thigh, shorts |
| `05_hands` | hands with joints and nails, gloves |
| `06_bodice` | faceted breastplate, leather corset with folds, seams and piping, back straps |
| `07_collar` | collar with rim, yoke, halter straps, brooch, leather over the right shoulder |
| `08_arm_armour` | pauldron, arm bands, bracers with framed plate and raised diamond |
| `09_belts` | belts with raised edges, studs, buckle, hanging clasp |
| `10_skirt` | tabard with raised chevrons, back tail, hip panels |
| `11_boots` | thigh boots with folds, knee plates, shin bands, straps, layered shoes |

## How the detail is made

- **Skin, cloth, leather, hair:** more rows between the measured ones, then subdivision. Folds, strands and chevrons are part of the surface itself. Some tables of in-between rows were filled in by a small text script; all geometry comes from Sculta.
- **Shoulders and hands:** solids joined, turned into one skin with `remesh`, then subdivided.
- **Metal plates:** kept faceted as on the sheet, with rounded edges from `bevel`.
- **Shading:** loading a part drops its soft shading, so `elf_detailed.sculta` sets it again: soft for skin, hair and leather, crisp for plates and stones.
