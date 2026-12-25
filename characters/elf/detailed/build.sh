#!/bin/bash
# Builds the detailed elf warrior with Sculta only: each section at the same time, then the whole figure into out/elf_detailed.glb
set -e
cd "$(dirname "$0")"; mkdir -p out/parts
jobs=()
for f in [0-9]*.sculta; do
  (sculta eval --scene --smooth 0 --fs-root . --out "out/parts/${f:0:2}.glb" "$f" > "out/parts/${f:0:2}.log" 2>&1 || { echo "FAILED: $f"; cat "out/parts/${f:0:2}.log"; exit 1; }) & jobs+=($!)
done
for p in "${jobs[@]}"; do wait "$p"; done
sculta eval --scene --smooth 50 --fs-root . --out out/elf_detailed.glb elf_detailed.sculta > out/build.log 2>&1 || { cat out/build.log; exit 1; }
echo "out/elf_detailed.glb is ready"
