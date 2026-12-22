#!/bin/sh
# Builds every numbered Sculta script in strict mode, then joins the results. build.sh [python with bpy]
set -e; cd "$(dirname "$0")"; mkdir -p out/parts
ls [0-9][0-9]_*.sculta | xargs -P4 -I{} sculta eval --strict --scene --out out/parts/{}.glb {} > out/parts/log.txt
"${1:-python}" combine.py out/samurai_titan.glb out/parts/*.glb
