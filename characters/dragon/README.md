# Medieval dragon

A detailed, realistic medieval dragon at 1:60, roaring on the floor of a ruined castle courtyard, with a knight's sword and shield
at its feet. Modelled in [Sculta](https://github.com/wrong-nebula/sculta).

![Dragon](release/images/main.jpg)

| Side | Front |
|---|---|
| ![Side](release/images/side.jpg) | ![Front](release/images/front.jpg) |
| **From behind** | **Face** |
| ![Back](release/images/back.jpg) | ![Face](release/images/face.jpg) |
| **Wing** | **Skin** |
| ![Wing](release/images/wing.jpg) | ![Skin](release/images/skin.jpg) |

Foot:

![Foot](release/images/foot.jpg)

![Turntable](release/turntable.gif)

| | |
|---|---|
| Model | `release/dragon.glb`, 52 MB, in metres, with colour on every point |
| Size | dragon 264 mm long, 244 mm across the wings, 200 mm tall; base 260 x 172 mm |
| Triangles | 2,655,678 |
| Parts | 24 Sculta scripts, all passing strict mode; 388 closed solids |

A light version for games and animation, with the same colours and scales in textures, is in [`lowpoly/`](lowpoly/).

## What is modelled

- Four strong legs, each with three walking toes, a small rear toe and long claws; the left front foot stands on a fallen block
- Two wings with upper arm, forearm, wrist claw, four jointed fingers and thin skin with veins, creases and scalloped edges
- A long neck in an S, broad overlapping plates down the throat and belly, and scales that lie over each other like roof slates
- A narrow skull with heavy brows, slit pupils, 48 teeth, a forked tongue and 28 horns and spikes
- A row of spikes from the neck to the tail, which curls round the base and ends in a barbed spade
- Worn paving, a broken wall, fallen stones, ferns, a sword stuck between the stones and a shield with a red cross

## How it was made

It builds on the method and tools of the [Triceratops](../../dinosaurs/triceratops/README.md) and the [T. rex](../../dinosaurs/trex/README.md): every surface is a
formula in the Sculta language, and Python only previews, colours, joins and photographs the parts.

New here:

- **A body along a curve.** The earlier animals were sliced straight across. Here one line runs from the head through the neck and
  trunk to the tip of the tail, and every slice stands square to it (`spine.sculta`, `body.sculta`), so the neck can rise and the
  tail can curl.
- **Scales straight out from the skin.** They used to be pushed sideways within each slice, which smeared them on flat places.
- **Wing arms** grow out of the shoulder from the same skin formula as the chest and the front legs.
- **`make.py`** holds the pose and the proportions. It writes `spine.sculta`, `skull.sculta` and all numbered scripts.

`check.py` compares the parts built by Sculta with the preview. The largest difference is 0.00001 mm.

## Building it again

A normal Sculta cannot build these files. `sculta.patch` raises its safety limits, as for the Triceratops, and adds one feature: a
`sheet` with `closed=true` and `t=0` becomes a solid with closed ends. In this folder:

```bash
git clone https://github.com/wrong-nebula/sculta && git -C sculta checkout bdf8553 && git -C sculta apply ../sculta.patch
```

```bash
cargo build --release --manifest-path sculta/Cargo.toml -p sculta-cli
```

```bash
SCULTA=$PWD/sculta/target/release/sculta Q=0.8 ./build.sh
```

```bash
python3 combine.py dragon.glb dragon.npz
```

After changing a number in `make.py`, `head.py` or `ruins.py`, run `python3 make.py` first.

## Limits

This is a display model, not a print file. The parts overlap instead of being joined, and the wing skin and the ferns are too thin to
print.
