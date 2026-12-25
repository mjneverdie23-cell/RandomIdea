# Samurai titan, light version

A retopologised copy of [the detailed titan](..): the same figure laid out again as a clean, light mesh for games,
animation and phones. Built in Sculta.

![Detailed, light, and light with its faces drawn](out/comparison.png)

| | Detailed | Light |
|---|---|---|
| Triangles | 739,710 | 32,980 |
| GLB size | 16.3 MB | 1.4 MB |
| Parts | 286 | 232, all joined to the body |

83% of the light mesh is four-sided faces (13,908 of 16,798). The rest are mostly triangles on the neck guard, and the
flat ends of each part.

## How it was made

`retopo.py` reads the detailed Sculta scripts and runs lines along each part's surface: along every muscle strand, and
along every ridge and groove of the bark plates. It cuts those lines with flat slices, trying many slice directions and
keeping the closest fit. Sculta's `loft` then builds a solid part through the slices. Python finds the points; Sculta
makes every surface. The mask uses its own script with fewer columns and rings.

## How close it is

Distance from the visible detailed surface. He stands about 11 m tall. From `compare.py`.

| Part | Typical | 95% within |
|---|---|---|
| Helmet, mask | 1 mm | 10 mm |
| Feet, toes | 4 mm | 18 mm |
| Fists | 5 mm | 20 mm |
| Shields | 6 mm | 22 mm |
| Front plates | 8 mm | 28 mm |
| Grooved plates | 10 mm | 31 mm |
| Muscle | 19 mm | 60 mm |

The largest single gap is 133 mm, on the muscle.

## Build

```bash
python retopo.py
```

```bash
sculta eval --strict --scene --out out/titan_low.glb --out out/titan_low.obj titan_low.sculta
```

`out/titan_low.glb` has triangles and colours. `out/titan_low.obj` keeps the four-sided faces but has no colours; in
Blender's OBJ import set Forward Y, Up Z. Both are in metres.

## Limits

- Crack lines, the dark layer inside the grooves, and the finest muscle fibres are gone. Baking the detailed model into
  a normal map would bring back their look, and has not been done.
- No UV layout and no skeleton. The parts are separate closed shells, not one joined skin.
