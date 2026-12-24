#!/bin/bash
# part.sh NAME... : builds single parts (out/NAME.glb), all at the same time
cd "$(dirname "$0")"; mkdir -p out; jobs=(); ok=0
for n in "$@"; do (python3 fill.py dims.sculta "$n.sculta" > "out/$n.tmp.sculta"; sculta eval --no-strict --scene --allow-import-dir . --unit mm --smooth 40 --out "out/$n.glb" "out/$n.tmp.sculta" > "out/$n.log" 2>&1 || { echo "FAILED: $n"; grep -m5 ERR "out/$n.log"; exit 1; }) & jobs+=($!); done
for j in "${jobs[@]}"; do wait "$j" || ok=1; done; exit $ok
