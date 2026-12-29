#!/bin/sh
# fire.sh OUTDIR: the film of the fire. The gas first, then the flames as the camera sees them, then every frame in Blender with their light. BPY = the Python with Blender
cd "$(dirname "$0")/.."; D=$1; G=rigged/spino_dragon_rigged.glb; mkdir -p "$D"; [ -f "$D/lights.npy" ] || python3 rigged/flames.py sim "$D" 1.6
O='{"view":[-38,16],"at":[-95.5,-13,98],"h":258,"W":864,"H":486,"N":8,"exp":0.35,"dim":0.34,"glow":0.034,"fire":"'$D'"}'; python3 rigged/flames.py draw $G "$D" "$O"
for k in 0 2 4 6; do ${BPY:-python3} rigged/render.py $G fire "$D/film_" "$O" $(seq $k 8 124) $(seq $((k + 1)) 8 124) > "$D/$k.log" 2>&1 & done; wait
