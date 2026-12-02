#!/usr/bin/env bash
# Rebuild all layered shelf assets. Needs local Blender (4.x/5.x) + python3 with numpy+Pillow. No third-party services.
#   BLENDER=/tmp/blender tools/layered_shelf/build_all.sh [--refs]   (FACINGS="0 1" to limit)
set -euo pipefail
BL=${BLENDER:-blender}; HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd)
SRC=$ROOT/docs/concepts/layered-shelf/src_glb; OUT=$ROOT/docs/concepts/layered-shelf; TMP=${TMPDIR:-/tmp}/layered_shelf_raw
mkdir -p "$TMP"
[ -f "$TMP/fine.npz" ] || "$BL" -b -P "$HERE/voxelize_prop.py" -- voxelize "$SRC/shelf_dry_empty.glb" "$TMP"   # writes fine.npz
run() { f=$1; shift; "$BL" -b -P "$HERE/bake_layers.py" -- "$SRC" "$TMP/fine.npz" "$TMP/f$f" "$f" "$@" && python3 "$HERE/compose_layers.py" "$TMP/f$f" "$OUT" "$f"; }
FACINGS=${FACINGS:-"0 1 2 3"}
for f in $FACINGS; do run "$f" "$@" > "$TMP/log_f$f.txt" 2>&1 & done   # facings are independent: bake them in parallel
wait
tail -n 3 "$TMP"/log_f*.txt
python3 "$HERE/check_image.py" "$OUT"
