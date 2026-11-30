#!/usr/bin/env bash
# Stack per-character parts previews into all_parts.png
# Usage: bash tools/bake/parts_all.sh [id ...]
# Env: PYTHON (default python3), BAKE_OUT (default current directory)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PYTHON=${PYTHON:-python3}
OUT=${BAKE_OUT:-$(pwd)}
mkdir -p "$OUT"
if [ "$#" -gt 0 ]; then
  ids=("$@")
else
  ids=(alan sumi griffin nul ran mirror_you kiko player_alt3_remake)
fi
for c in "${ids[@]}"; do
  "$PYTHON" "$HERE/preview.py" "$c" parts --out "$OUT" &
done
wait
"$PYTHON" - "$OUT" "${ids[@]}" <<'P'
import sys
from pathlib import Path
from PIL import Image
out = Path(sys.argv[1])
ids = sys.argv[2:]
ims = [Image.open(out / f'{c}_parts.png') for c in ids]
W = max(i.width for i in ims)
H = sum(i.height for i in ims)
s = Image.new('RGBA', (W, H), (60, 60, 60, 255))
y = 0
for i in ims:
    s.alpha_composite(i, (0, y))
    y += i.height
f = min(1.0, 1900 / H)
s = s.resize((int(s.width * f), int(s.height * f)))
dest = out / 'all_parts.png'
s.save(dest)
print(dest, s.size)
P
