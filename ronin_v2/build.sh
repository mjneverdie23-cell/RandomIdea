#!/bin/bash
# Builds the ronin with Sculta only: each body or costume section, then the drawn shading, then the whole figure.
set -e
cd "$(dirname "$0")"; mkdir -p out/parts
make_part() { sculta eval --scene --fs-root . --out "out/parts/${1:0:2}.glb" "$1" > "out/parts/${1:0:2}.log" 2>&1 || { echo "FAILED: $1"; cat "out/parts/${1:0:2}.log"; return 1; }; }
run() { local jobs=() f p; for f in "$@"; do make_part "$f" & jobs+=($!); done; for p in "${jobs[@]}"; do wait "$p"; done; }
run 00*.sculta 0[3-9]*.sculta 1[0-7]*.sculta 21*.sculta 22*.sculta
run 01*.sculta                           # cuts eyes and nostrils into the face form
run 02*.sculta 18*.sculta 19*.sculta 20*.sculta   # these press ink onto finished parts
sculta eval --scene --fs-root . --out out/ronin.glb ronin.sculta > out/build.log 2>&1 || { cat out/build.log; exit 1; }
echo "out/ronin.glb is ready"
