#!/bin/bash
# build.sh : sculpts all surfaces (sculpt/*.py), makes the coloured parts with Sculta (NN_*.sculta) and puts the figure together
cd "$(dirname "$0")"; mkdir -p out
if [ -z "$SKIP" ]; then printf '%s\n' "torso.py coat" "torso.py trim" "hair.py" "face.py" "limbs.py boot" "limbs.py open grip" "limbs.py sleeve_L" "limbs.py sleeve_R" "limbs.py band strap pauldron" "limbs.py cufftrim linen" "limbs.py stripe boottrim bootbuckle" "torso.py scarf" "torso.py sash" "torso.py shirt" "torso.py breeches" "torso.py buckle" "props.py blade guard pommel swordgrip wire" "props.py cape" "props.py lining" "props.py hem hem2" "props.py planks" "props.py rope" | xargs -P 4 -I{} sh -c 'python3 sculpt/{} 2>&1 | tail -4'; fi
ls [0-9]*.sculta | sed 's/.sculta//' | xargs -P 4 -n 1 ./part.sh && python3 pose.py
