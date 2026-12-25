#!/bin/sh
# Builds every numbered script with Sculta: out/NAME.glb (another folder: O=...). ./build.sh [NAME ...]; SCULTA = the program (see README for the raised limits), Q = density
set -e; cd "$(dirname "$0")"; O=${O:-out}; mkdir -p "$O"; S=${SCULTA:-sculta}; export S Q O
one() { n=$1; w=$(sed -n 's/^# with: //p' "$n.sculta"); a=; b=; for f in $w; do case $f in fore|hind|wing|trunk|spine|body|beam|skull|digits|leg|foot) a="$a $f.sculta";; *) b="$b $f.sculta";; esac; done
  cat lib.sculta $a "$n.sculta" $b | sed "s/^Q = .*/Q = ${Q:-1.2}/" > "$O/$n.all"; t=$(date +%s); "$S" eval --strict --unit mm --scene --out "$O/$n.glb" "$O/$n.all" > "$O/$n.txt" 2>&1 || { tail -3 "$O/$n.txt"; exit 1; }; echo "$n: $(grep -c WT=ok "$O/$n.txt") closed part(s), $(($(date +%s) - t)) s"; rm "$O/$n.all"; }
if [ "$1" = -one ]; then one "$2"; exit; fi
[ $# -gt 0 ] || set -- $(ls -r [0-9][0-9]_*.sculta | sed 's/.sculta//')
printf '%s\n' "$@" | xargs -P4 -I{} sh "$0" -one {}
