# Spinosaurus dragon, rigged

The [light dragon](../lowpoly/) with a skeleton and three motions.

![Breathing fire](fire.gif)

![Roar](roar.gif)

![Flying](fly.gif)

| File | What it is |
|---|---|
| `spino_dragon_rigged.glb` | the light model (23,504 triangles, textures inside) with 125 bones and the motions `roar`, `fire` and `fly`. For Blender, Unity, Unreal and Godot |
| `fire.gif`, `fire.mp4` | 5 seconds: it breathes in, thrusts its head forward and sweeps a jet of fire across the ground |
| `roar.gif`, `roar.mp4` | 5 seconds: it watches, crouches, throws its wings open, beats them twice and roars, then settles |
| `fly.gif`, `fly.mp4` | one wing beat of 1.2 seconds, on the spot |

All motions end where they begin, so they can repeat without a jump.

## The fire

The flames are in the pictures, not in the GLB: the format cannot hold burning gas. The GLB has the motion and the bone `mouth_fire`, which sits in the
mouth and points along its y axis where the fire goes. In a game engine or in Blender, attach a fire effect to it and switch it on from 1.52 to 3.40 seconds.

`flames.py` computes the fire as a gas on a grid of 3 million cells: it shoots out of the mouth, grows as it burns, rises, swirls, runs along the ground
and burns out. Its light shines on the dragon and the ground.

## The skeleton

- Body: pelvis, spine, chest, three neck bones, head, jaw, two tongue bones and eight tail bones
- Each leg: thigh, shin, foot and two bones per toe. Each arm: upper arm, forearm, hand and two bones per finger
- Each wing: upper arm, forearm, hand and four fingers of three bones
- `web_...`: 17 helper bones per wing that carry the middle of the wing skins, so that they fill with air. They have their own keys. When you make a new
  motion, move them with the fingers or let `motion.py` place them

Every point follows at most four bones. Plates, spikes, claws, teeth and eyes are fixed to their bone and do not bend.

## Checked

`check.py` reads the finished file back and moves the mesh through every frame:

- last and first pose are the same to a hundred-thousandth of a millimetre
- the feet move less than 1 mm while it stands, and nothing goes below the ground
- wing skins, plates, claws and legs stay clear of each other. The skin only touches itself in the folds at hips and armpits, and the neck plates
  overlap a little more when the head goes up

The Khronos glTF validator finds no errors or warnings. The pictures come from the finished file, opened in Blender.

## Build it again

```bash
python3 rigged/rig.py rigged/spino_dragon_rigged.glb && python3 rigged/check.py rigged/spino_dragon_rigged.glb
```

```bash
BPY=/path/to/python-with-bpy rigged/film.sh out/film && BPY=/path/to/python-with-bpy rigged/fire.sh out/fire
```

- `skeleton.py`: bones and weights. The regions of the light model say which face belongs to which limb
- `flames.py`, `fire.sh`: the fire and its film; needs numba
- `motion.py`: the three motions. Feet stay planted, tail, neck and finger tips follow a little late, and the air pushes the wing skins back
- `rig.py`: puts bones and motions into the light model · `render.py`, `film.sh`: pictures

It needs the layout that `light.py` writes to `tools/retopology/out`.
