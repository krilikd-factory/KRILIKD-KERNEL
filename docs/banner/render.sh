#!/bin/sh
# Rebuilds docs/assets/banner.png from build_banner.py: Chromium render, then a 256-colour
# octree palette with Floyd-Steinberg dithering (PIL). usage: sh docs/banner/render.sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cd "$HERE"
python3 build_banner.py card > "$T/b.html"; node render.js "$T/b.html" "$T/b.png" 1672 941
python3 -I - "$T/b.png" "$HERE/../assets/banner.png" <<'PY'
import sys
from PIL import Image
Image.open(sys.argv[1]).convert("RGB").quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(sys.argv[2], optimize=True)
PY
ls -l "$HERE/../assets/banner.png"
