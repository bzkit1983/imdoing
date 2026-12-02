#!/usr/bin/env python3
"""Static contract: GLB-baked store door sprites, anchors, wiring and rebake guard (no Godot needed)."""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPR = ROOT / "godot" / "game" / "art" / "sprites"
IDS = ("door", "door_o1", "door_o2", "door_o3")
FRONT = (128, 74)
SIDE = (10, 192)
fails: list[str] = []


def need(ok: bool, msg: str) -> None:
    if not ok:
        fails.append(msg)


def png_size(p: Path) -> tuple[int, int]:
    d = p.read_bytes()[:24]
    return struct.unpack(">II", d[16:24])


anchors = json.loads((SPR / "anchors.json").read_text(encoding="utf-8"))
for sid in IDS:
    for k in range(4):
        name = f"{sid}_{k}"
        p = SPR / f"{name}.png"
        need(p.exists(), f"missing {name}.png")
        if not p.exists():
            continue
        want = FRONT if k in (0, 2) else SIDE
        need(png_size(p) == want, f"{name}.png size {png_size(p)} != {want}")
        a = anchors.get(name)
        need(isinstance(a, dict) and a.get("hires") is True, f"anchors.json missing {name}")
        if isinstance(a, dict):
            need(a["ax"] == want[0] / 2, f"{name} ax")
            need(a["fw"] == (128.0 if k in (0, 2) else 10.0), f"{name} fw")

world = (ROOT / "godot/game/scripts/host/world_build.gd").read_text(encoding="utf-8")
need("store_door.gd" in world and "StoreDoorScript.new()" in world, "world_build.gd must build the StoreDoor")
need('Vox.sprite("door", 0)' not in world, "world_build.gd still uses the static door sprite")

door = (ROOT / "godot/game/scripts/store_door.gd").read_text(encoding="utf-8")
for sid in IDS:
    need(f'"{sid}"' in door, f"store_door.gd FRAMES missing {sid}")

vs = (ROOT / "tools/voxel_sprites.py").read_text(encoding="utf-8")
need(re.search(r"SKIP_VOX_REBAKE\s*=\s*\{[^}]*\"door\"", vs) is not None, "voxel_sprites.py must skip the GLB-baked door")
need(not re.search(r'FOUR_WAY\s*=\s*CHAR_WAY\s*\|\s*\{[^}]*"door"', vs, re.S), "door must not be in FOUR_WAY")
need((ROOT / "godot/game/art/src/_archive/door_vox_sprites/door_0.png").exists(), "old VOX door backup missing")

if fails:
    for f in fails:
        print("FAIL:", f)
    sys.exit(1)
print("OK store door art")
