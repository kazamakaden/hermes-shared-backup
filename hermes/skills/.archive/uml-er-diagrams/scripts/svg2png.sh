#!/usr/bin/env bash
# Rasterize every SVG in a directory to a 2x PNG and report sizes/contrast.
# Usage: svg2png.sh [dir]   (default: docs/uml)
set -euo pipefail

DIR="${1:-docs/uml}"
command -v rsvg-convert >/dev/null || { echo "installing librsvg2-bin"; apt-get install -y librsvg2-bin; }
shopt -s nullglob
for svg in "$DIR"/*.svg; do
  out="${svg%.svg}.png"
  rsvg-convert -z 2 -o "$out" "$svg"
  echo "$out"
done

python3 - "$DIR" <<'PY'
import glob, os, sys
from PIL import Image
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.png'))):
    im = Image.open(f)
    lo, hi = im.convert('L').getextrema()
    print(f'{os.path.basename(f):40s} {im.size[0]:>5}x{im.size[1]:<5} {os.path.getsize(f)//1024:>5} KB  contrast={lo}-{hi}')
    if hi - lo < 40:
        print('  !! nearly blank image — check the SVG render')
PY

echo
echo "Now look at each PNG with vision_analyze before claiming the diagrams are done."
