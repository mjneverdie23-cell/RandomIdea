#!/bin/bash
# build.sh : sculpts all surfaces (sculpt/*.py), cuts the joints with Sculta (NN_*.sculta) and assembles the figure
cd "$(dirname "$0")"; mkdir -p out
[ -f out/holes.pts ] || printf '[cyl(2.1, 1, segs=8) | move(0, 0, 90)]' > out/holes.pts
if [ -z "$SKIP" ]; then printf '%s\n' "torso.py coat" "torso.py trim" "hair.py" "face.py" "limbs.py boot" "limbs.py open grip" "limbs.py sleeve band strap" "limbs.py pauldron" "limbs.py forearm cufftrim linen" "limbs.py thigh stripe boottrim bootbuckle" "torso.py scarf" "torso.py sash" "torso.py shirt" "torso.py breeches" "torso.py buckle" "props.py blade guard pommel swordgrip wire" "props.py cape" "props.py lining" "props.py hem hem2" "props.py planks" "props.py rope" | xargs -P 4 -I{} sh -c 'python3 sculpt/{} 2>&1 | tail -4'; fi
ls [0-9]*.sculta | grep -v 13_ | sed 's/.sculta//' | xargs -P 4 -n 1 ./part.sh && python3 pose.py --holes > /dev/null && ./part.sh 13_stand && python3 pose.py
