# Elf warrior

Low-poly elf warrior built from a character sheet (front, side, back). All modelling is done in
[Sculta](https://github.com/wrong-nebula/sculta).

![Front, side, back and two angled views](out/views.png)

[Close-ups](out/details.png)

- `out/elf.glb`: the whole figure, 178 cm tall, 13,958 triangles, 85 named parts, plain colours
- All parts are closed (watertight)
- `01` to `10`: one script for each section. Points are written in the sheet's own pixels, then scaled to cm
- `elf.sculta`: puts the parts together and shades the face softly; everything else stays faceted

Build it:

```bash
./build.sh
```

Where the sheet's views disagree, the front view was followed: her right arm has a dark sleeve (bare in the back view),
and the lower band under each knee is leather (steel in the side view).

The pictures were taken with three.js from the finished `elf.glb`.

Limits: no skeleton and no UV layout. Parts are separate closed shells that overlap, not one joined skin.
