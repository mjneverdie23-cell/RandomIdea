#!/bin/sh
# Builds every numbered script with Sculta into out/. SCULTA = the program built with tools/retopology/sculta.patch. ./build.sh [script ...]
set -e; cd "$(dirname "$0")"; mkdir -p out; export S=${SCULTA:-sculta}
[ "$1" = -one ] && { n=${2%.sculta}; w=$(sed -n '1s/^# with: *//p' "$2"); f=lib.sculta; for x in $w; do f="$f $x.sculta"; done; rm -f "out/$n.glb"; cat $f "$2" > "out/$n.txt.sculta"; if "$S" eval --strict --scene --unit mm --out "out/$n.glb" "out/$n.txt.sculta" > "out/$n.txt" 2>&1; then echo "$n: $(grep -c WT=ok "out/$n.txt") closed parts"; else grep -v WT=ok "out/$n.txt" | tail -4 | cut -c1-300; exit 1; fi; exit; }
[ $# -gt 0 ] || set -- 0*.sculta
printf '%s\n' "$@" | xargs -P4 -I{} sh "$0" -one {}
