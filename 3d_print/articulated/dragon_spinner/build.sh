#!/bin/sh
# Builds dragon_spinner.sculta: out/dragon.glb (coloured parts). SCULTA = the program with raised limits (see tools/retopology/README.md)
cd "$(dirname "$0")"; mkdir -p out; "${SCULTA:-sculta}" eval --strict --scene --unit mm --out out/dragon.glb dragon_spinner.sculta > out/dragon.txt 2>&1 || { grep -v "WT=ok" out/dragon.txt | tail -4; exit 1; }; echo "$(grep -c WT=ok out/dragon.txt) closed parts"
