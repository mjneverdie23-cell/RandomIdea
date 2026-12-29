#!/usr/bin/env bash
# Fetches the drawing engine from its own project and puts the football code next to it.  Run it again after an update: your own films in engine/duel/ stay.
# The engine is not part of this repository: it belongs to its author and has no licence file.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; engine="$here/engine"
commit=edd3b89753d8f17353ec17f8738b39a781667c6b
[ -d "$engine/.git" ] || git clone https://github.com/ChetasLua/noroi-iwai "$engine"
git -C "$engine" checkout -q "$commit"
mkdir -p "$engine/duel" "$engine/out" "$engine/qa/duel" "$engine/cache"
cp "$here"/duel/*.py "$here"/duel/*.mjs "$engine/duel/"
if [ ! -x "$engine/.mm/env/bin/python" ]; then
  mamba="$(command -v micromamba || true)"
  if [ -z "$mamba" ]; then                                      # a single program that installs Python and the rest inside the engine folder only
    case "$(uname -s)-$(uname -m)" in
      Linux-x86_64) kind=linux-64;; Linux-aarch64) kind=linux-aarch64;; Darwin-arm64) kind=osx-arm64;; Darwin-x86_64) kind=osx-64;;
      *) echo "Install micromamba, then run this script again: https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html"; exit 1;;
    esac
    mamba="$engine/.mm/micromamba"; mkdir -p "$engine/.mm"
    curl -fL --retry 3 -o "$mamba.part" "https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-$kind"
    chmod +x "$mamba.part"; mv "$mamba.part" "$mamba"
  fi
  (cd "$engine" && MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$engine/.mm/root}" "$mamba" create -y -p .mm/env -c conda-forge python=3.12 numpy opencv pycairo scipy pillow numba ffmpeg pysoundfile)
fi
[ -f /usr/share/fonts/opentype/inter/InterDisplay-Black.otf ] || echo "One thing is missing, the font for numbers and titles. Install it with:  sudo apt install -y fonts-inter"
echo "Ready. Next: cd $engine"
