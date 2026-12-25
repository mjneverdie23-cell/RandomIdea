#!/bin/bash
# Builds the Santa Templar with Sculta only: the sections, then the coloured model and the one-piece print files.
set -e
cd "$(dirname "$0")"; mkdir -p out/parts
jobs=()
for f in [0-9]_*.sculta; do
  (sculta eval --strict --scene --unit mm --out "out/parts/${f:0:1}.glb" "$f" > "out/parts/${f:0:1}.log" 2>&1 || { echo "FAILED: $f"; grep ERR "out/parts/${f:0:1}.log"; exit 1; }) & jobs+=($!)
done
for p in "${jobs[@]}"; do wait "$p"; done
sculta eval --strict --scene --unit mm --fs-root . --out out/santa_templar.glb santa_templar.sculta > out/parts/color.log 2>&1 || { grep ERR out/parts/color.log; exit 1; }
# Print version: fuse each section by itself, all at the same time, then join the six solids.
jobs=()
for f in [0-9]_*.sculta; do
  n=${f:0:1}
  names=$(grep -oE '^[a-z][a-z_]* = ' "$f" | sed 's/ = //' | paste -sd, -)
  printf 'units("mm")\nload_scene("out/parts/%s.glb")\nsolid_%s = union([%s])\n' "$n" "$n" "$names" > "out/parts/fuse_$n.sculta"
  (sculta eval --strict --unit mm --fs-root . --out "out/parts/solid_$n.glb" "out/parts/fuse_$n.sculta" > "out/parts/fuse_$n.log" 2>&1 || { echo "FAILED fusing $f"; grep ERR "out/parts/fuse_$n.log"; exit 1; }) & jobs+=($!)
done
for p in "${jobs[@]}"; do wait "$p"; done
sculta eval --strict --unit mm --fs-root . --out out/santa_templar.stl --out out/santa_templar.3mf santa_templar_print.sculta > out/parts/print.log 2>&1 || { grep ERR out/parts/print.log; exit 1; }
echo "Built out/santa_templar.glb, .stl and .3mf"
