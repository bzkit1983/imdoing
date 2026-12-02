#!/usr/bin/env python3
"""Static contract: cream-vinyl floor_tile sprite, anchors, and rebake guard (no Godot needed)."""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPR = ROOT / "godot" / "game" / "art" / "sprites"
SRC = ROOT / "godot" / "game" / "art" / "src"
fails: list[str] = []


def need(ok: bool, msg: str) -> None:
    if not ok:
        fails.append(msg)


def png_size(p: Path) -> tuple[int, int]:
    d = p.read_bytes()[:24]
    return struct.unpack(">II", d[16:24])


need((SPR / "floor_tile_0.png").exists(), "missing floor_tile_0.png")
if (SPR / "floor_tile_0.png").exists():
    need(png_size(SPR / "floor_tile_0.png") == (64, 68), "floor_tile_0.png must stay 64x68")

for k in range(1, 16):
    need(not (SPR / f"floor_tile_{k}.png").exists(), f"unexpected facing floor_tile_{k}.png")

anchors = json.loads((SPR / "anchors.json").read_text(encoding="utf-8"))
a = anchors.get("floor_tile_0")
need(isinstance(a, dict) and a.get("hires") is True, "anchors.json missing floor_tile_0")
if isinstance(a, dict):
    need(a.get("ax") == 32.0, "floor_tile_0 ax must stay 32")
    need(a.get("ay") == 36.0, "floor_tile_0 ay must stay 36")
    need(a.get("fw") == 64.0, "floor_tile_0 fw must stay 64")
    need(a.get("fh") == 64.0, "floor_tile_0 fh must stay 64")

need((SRC / "floor_tile.vox").exists(), "keep src/floor_tile.vox as fallback")
need((SRC / "floor" / "floor_cream_v3_tex.png").exists(), "missing art/src/floor/floor_cream_v3_tex.png")
need((SRC / "floor" / "README.md").exists(), "missing art/src/floor/README.md")
need(
    (SRC / "_archive" / "floor_vox_sprites" / "floor_tile_0.png").exists(),
    "old VOX floor sprite backup missing",
)
need(
    (SRC / "_archive" / "floor_vox_sprites" / ".gdignore").exists(),
    "archive .gdignore missing",
)

vs = (ROOT / "tools" / "voxel_sprites.py").read_text(encoding="utf-8")
need(
    re.search(r"SKIP_VOX_REBAKE\s*=\s*\{[^}]*\"floor_tile\"", vs) is not None,
    "voxel_sprites.py must skip rebaking floor_tile",
)
need(
    not re.search(r'FOUR_WAY\s*=\s*CHAR_WAY\s*\|\s*\{[^}]*"floor_tile"', vs, re.S),
    "floor_tile must not be in FOUR_WAY",
)

if fails:
    for f in fails:
        print("FAIL:", f)
    sys.exit(1)
print("OK floor cream art")
