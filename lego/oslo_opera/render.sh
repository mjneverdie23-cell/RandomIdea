#!/bin/bash
# all pictures: the 360 degree turn, then steps and part pictures (4 browsers at a time)
cd "$(dirname "$0")"; V=../dravens_blade/view/shot.js
if [ "$1" != steps ]; then for k in 0 1 2 3; do node $V out/scene.json @out/g$k.json & done; wait; echo gif done; fi
for k in 0 1 2; do node $V out/steps_scene.json @out/j$k.json & done; node $V out/lots.json @out/jl.json & wait; echo steps done
