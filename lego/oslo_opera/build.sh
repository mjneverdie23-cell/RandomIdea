#!/bin/bash
# Everything from the layout to the finished files. Needs: LDraw library in /usr/share/ldraw, python (numpy, shapely, networkx, pillow), ffmpeg, node with playwright, THREE_DIR = folder with node_modules/three
set -e; cd "$(dirname "$0")"; mkdir -p out release/images
python3 opera.py | tee out/check.txt; python3 export.py | tee -a out/check.txt; python3 instructions.py; ./render.sh; ./pictures.sh; python3 make_pdf.py
