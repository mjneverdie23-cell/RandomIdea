#!/bin/sh
# Rig, animate, check and export the knight. Needs BONEDRY (path to the bonedry program)
# and PYTHON (a Python with numpy and bpy).   ./build.sh [frames-folder] also renders the GIF.
set -e; cd "$(dirname "$0")"; mkdir -p out; PY=${PYTHON:-python3}; LOW=../lowpoly/out/templar_low.glb
$PY bind.py $LOW          # BoneDry: skin weights
$PY motion.py             # key poses, arm and leg solving, grip
$PY cloak.py              # cloth simulation -> cloak bones
$PY export.py $LOW        # out/templar_rigged.glb
$PY check.py $LOW         # nothing passes through anything
[ -z "$1" ] || { $PY render.py ../realistic/out/templar_realistic.glb --out "$1" --spp 32; ./gif.sh "$1"; }
