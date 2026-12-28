#!/bin/sh
# Builds koi_spinner.sculta: out/koi.glb (coloured parts). SCULTA = the program with raised limits (see tools/retopology/README.md)
cd "$(dirname "$0")"; mkdir -p out; "${SCULTA:-sculta}" eval --strict --scene --unit mm --out out/koi.glb koi_spinner.sculta > out/koi.txt 2>&1 || { grep -v "WT=ok" out/koi.txt | tail -4; exit 1; }; echo "$(grep -c WT=ok out/koi.txt) closed parts"
