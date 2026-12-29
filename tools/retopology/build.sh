#!/bin/sh
# Builds ANIMAL_low.sculta with Sculta: out/ANIMAL_low.obj (four-sided faces) and out/ANIMAL_low.txt (its checks). ./build.sh [ANIMAL ...]; SCULTA = the program built with sculta.patch
set -e; cd "$(dirname "$0")"; S=${SCULTA:-sculta}; mkdir -p out; export S; H=../../dinosaurs; case "$2" in *dragon) H=../../characters;; esac
[ "$1" = -one ] && { "$S" eval --strict --unit mm --scene --out "out/$2_low.obj" "$H/$2/lowpoly/$2_low.sculta" > "out/$2_low.txt" 2>&1 || { grep -vE 'WT=ok' "out/$2_low.txt" | tail -12; exit 1; }; echo "$2: $(grep -c WT=ok "out/$2_low.txt") closed parts"; exit; }
[ $# -gt 0 ] || set -- trex spinosaurus triceratops ankylosaurus dragon
printf '%s\n' "$@" | xargs -P4 -I{} sh "$0" -one {}
