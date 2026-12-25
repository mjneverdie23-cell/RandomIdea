#!/bin/bash
# Builds the light ronin with Sculta only: each section, then the drawn lines and ink pressed onto it, then the whole figure.
# out/ronin_low.glb has triangles and colours. out/ronin_low.obj keeps the four-sided faces: the sections' own OBJ files, joined end to end.
set -e
cd "$(dirname "$0")"; mkdir -p out/parts
make_part() { sculta eval --scene --fs-root . --out "out/parts/${1:0:2}.glb" --out "out/parts/${1:0:2}.obj" "$1" > "out/parts/${1:0:2}.log" 2>&1 || { echo "FAILED: $1"; cat "out/parts/${1:0:2}.log"; return 1; }; }
run() { local jobs=() f p; for f in "$@"; do make_part "$f" & jobs+=($!); done; for p in "${jobs[@]}"; do wait "$p"; done; }
run 01*.sculta 0[3-9]*.sculta 1[0-7]*.sculta 2[12]*.sculta
run 02*.sculta 18*.sculta 19*.sculta 20*.sculta
sculta eval --scene --fs-root . --out out/ronin_low.glb ronin_low.sculta > out/build.log 2>&1 || { cat out/build.log; exit 1; }
awk 'FNR == 1 {v += nv; t += nt; n += nn; nv = nt = nn = 0} /^v / {nv++} /^vt / {nt++} /^vn / {nn++}
  /^f / {s = "f"; for (i = 2; i <= NF; i++) {split($i, a, "/"); s = s " " a[1] + v (a[2] a[3] == "" ? "" : "/" (a[2] == "" ? "" : a[2] + t) (a[3] == "" ? "" : "/" a[3] + n))} print s; next}
  /^(v|vt|vn|o|g) / {print}' out/parts/*.obj > out/ronin_low.obj
echo "out/ronin_low.glb and out/ronin_low.obj are ready"
