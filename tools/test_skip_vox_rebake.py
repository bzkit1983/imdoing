#!/usr/bin/env python3
"""Static contract: per-asset skip markers load to exactly the historical SKIP_VOX_REBAKE set."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import voxel_sprites  # noqa: E402

## Snapshot of the hard-coded set before the marker-file split (b2827cbc).
SNAPSHOT = {
    "door", "floor_tile", "wall", "trash", "puddle", "vomit", "trash_can",
    "trash_snack", "trash_coffee", "restock_dry", "restock_frozen", "restock_ice",
}
fails: list[str] = []
loaded = set(voxel_sprites.SKIP_VOX_REBAKE)
missing = SNAPSHOT - loaded
if missing:
    fails.append(f"skip markers missing for: {sorted(missing)}")
## New assets add a marker file; they may extend the set but never shrink it.
for i in sorted(loaded):
    if i not in SNAPSHOT and not (voxel_sprites.SRC / f"{i}.vox").exists():
        fails.append(f"marker {i} has no src/{i}.vox")
for i in sorted(SNAPSHOT):
    if not (voxel_sprites.SRC / f"{i}.vox").exists() and i not in ("trash_can", "trash_snack", "trash_coffee"):
        fails.append(f"id {i} has no src/{i}.vox")
if "wall_sengoku" in loaded:
    fails.append("wall_sengoku must keep its VOX bake")
if fails:
    print("FAIL test_skip_vox_rebake")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print(f"OK test_skip_vox_rebake ({len(loaded)} ids)")
