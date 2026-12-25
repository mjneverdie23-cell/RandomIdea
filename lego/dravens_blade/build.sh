#!/bin/bash
# Everything from the traced outline to the finished files. Needs: LDraw library in /usr/share/ldraw, python (shapely, ortools, scipy, networkx, pillow), node with playwright, THREE_DIR = folder with node_modules/three
set -e; cd "$(dirname "$0")"; mkdir -p out release/images
python3 model.py && python3 finish.py | tee out/check.txt && python3 weak.py && python3 export.py && python3 view/scene.py out/set.pkl out/scene.json
python3 instructions.py && node view/shot.js out/scene.json 'out/cover.png={"ang":-24,"el":9,"at":[-3.5,22.5,0],"h":71,"W":1300,"H":1500,"N":30,"persp":20,"floor":-9.4,"bg":15263976}'
python3 -c "from PIL import Image; Image.open('out/cover.png').convert('RGB').save('out/cover.jpg', quality=88)"; python3 make_pdf.py
