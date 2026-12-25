#!/bin/bash
# stills, cover and the 360 degree GIF from out/gif
cd "$(dirname "$0")"; V=../dravens_blade/view/shot.js; I=release/images; C='"persp":26,"floor":0,"bg":11062763,"fog":1.35,"N":16'
node $V out/scene.json "$I/front.png={\"ang\":27,\"el\":11,\"at\":[40,6,-31],\"h\":60,\"W\":2000,\"H\":1060,$C}" "$I/back.png={\"ang\":-148,\"el\":22,\"at\":[40,6,-32],\"h\":62,\"W\":2000,\"H\":1125,$C}" &
node $V out/scene.json "$I/foyer.png={\"ang\":16,\"el\":9,\"at\":[43,7,-28],\"h\":21,\"W\":2000,\"H\":1125,$C}" "$I/left.png={\"ang\":-42,\"el\":26,\"at\":[40,5,-32],\"h\":62,\"W\":2000,\"H\":1125,$C}" &
node $V out/scene.json "out/cover.png={\"ang\":27,\"el\":20,\"at\":[40,9,-32],\"h\":76,\"W\":2000,\"H\":1414,$C}" & wait
python3 -c "from PIL import Image; Image.open('out/cover.png').convert('RGB').save('out/cover.jpg', quality=88)"
ffmpeg -y -loglevel error -framerate 15 -i out/gif/%03d.png -vf "split[a][b];[a]palettegen=max_colors=200:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 $I/oslo_opera_360.gif; ls -la $I
