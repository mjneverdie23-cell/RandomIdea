#!/bin/bash
# Builds every part with Sculta (all at the same time), then the assembled model and the print plates.
cd "$(dirname "$0")"; mkdir -p out release/print; jobs=()
for f in [0-9][0-9]_*.sculta; do n=${f%.sculta}
  (cat dims.sculta "$f" > "out/$n.tmp.sculta"; sculta eval --strict --scene --unit mm --out "out/$n.glb" "out/$n.tmp.sculta" > "out/$n.log" 2>&1 || { echo "FAILED: $f"; grep ERR "out/$n.log"; exit 1; }) & jobs+=($!)
done
ok=1; for p in "${jobs[@]}"; do wait "$p" || ok=0; done; [ $ok = 1 ] || exit 1
python3 make_plates.py
