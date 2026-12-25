#!/usr/bin/env bash
# Fetches the drawing engine from its own project and puts the football code next to it.
# The engine is not part of this repository: it belongs to its author and has no licence file.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; engine="$here/engine"
commit=edd3b89753d8f17353ec17f8738b39a781667c6b
[ -d "$engine/.git" ] || git clone https://github.com/ChetasLua/noroi-iwai "$engine"
git -C "$engine" checkout -q "$commit"
mkdir -p "$engine/duel" "$engine/out" "$engine/qa/duel" "$engine/cache"
cp "$here"/duel/* "$engine/duel/"
if [ ! -x "$engine/.mm/env/bin/python" ]; then
  if command -v micromamba >/dev/null; then
    (cd "$engine" && micromamba create -y -p .mm/env -c conda-forge python=3.12 numpy opencv pycairo scipy pillow numba ffmpeg pysoundfile)
  else
    echo "Install micromamba, then run this script again: https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html"; exit 1
  fi
fi
echo "Ready. Next: cd $engine"
