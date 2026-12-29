#!/bin/sh
# film.sh OUTDIR: every frame of both motions, four Blender processes at a time, every second frame first. BPY = the Python with Blender
cd "$(dirname "$0")/.."; D=$1; G=rigged/spino_dragon_rigged.glb; mkdir -p "$D"
R='{"view":[-38,16],"at":[-2.5,-19.7,109.9],"h":235,"W":760,"H":520,"N":8,"exp":0.35}'; F='{"view":[-42,14],"at":[-6.9,-15.8,183.6],"h":229.3,"W":760,"H":520,"N":8,"exp":0.35}'
go() { ${BPY:-python3} rigged/render.py $G $1 "$D/$1_" "$2" $3; }
for k in 0 2 4 6; do (go roar "$R" "$(seq $k 8 124)"; go fly "$F" "$(seq $k 8 29)"; go roar "$R" "$(seq $((k + 1)) 8 124)"; go fly "$F" "$(seq $((k + 1)) 8 29)") > "$D/$k.log" 2>&1 & done; wait
