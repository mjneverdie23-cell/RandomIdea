# Rig motion

`oldgen_vs_newgen_motion.json` holds the movement of every player in the 18 shots of the storyboard, 12 pictures a second.

- `shots[].pictures[]` has `frame`, `ball` and `players`.
- Each player has `at` (place), `heading`, `mood`, `joints` (16 points in the world) and `pose` (the settings of the engine's own rig).
- `x` runs towards the goal being attacked (goal line at 0), `y` across the pitch, `z` up. Metres and radians. `ball` is empty when the ball is not in the picture.
- `L` and `R` are the player's own left and right: `sh` shoulder, `el` elbow, `wr` wrist, `hip`, `kn` knee, `an` ankle; `pel` is the pelvis.

The code that makes the movement is `code/duel/short3.py`; `python -m duel.rig3` writes this file again.
