#!/bin/sh
# Turn rendered frames (20 per second) into out/victory.gif and out/victory.mp4
set -e; cd "$(dirname "$0")"; ffmpeg -y -loglevel error -framerate 20 -i "$1/%03d.png" -vf "tpad=stop_mode=clone:stop_duration=1.4" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart out/victory.mp4
ffmpeg -y -loglevel error -framerate 20 -i "$1/%03d.png" -filter_complex "scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=256:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" -final_delay 150 out/victory.gif
