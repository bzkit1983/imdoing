#!/usr/bin/env python3
"""Static contract: thick smooth modern wall (v2) sprites, anchors, door cap, wiring and rebake guard."""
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

## id -> (png size, anchor). 128x32x128 voxel box at 0.5 px/voxel: 16 px deep, cap 16 voxel (8 px).
FRONT = (64, 80)
SIDE = (16, 128)
CAP = (128, 80)
WALL = {
    0: (FRONT, dict(ax=32.0, ay=72.0, fw=64.0, fh=16.0)),
    1: (SIDE, dict(ax=8.0, ay=96.0, fw=16.0, fh=64.0)),
    2: (FRONT, dict(ax=32.0, ay=72.0, fw=64.0, fh=16.0)),
    3: (SIDE, dict(ax=8.0, ay=96.0, fw=16.0, fh=64.0)),
}
DOOR_CAP = dict(ax=64.0, ay=72.0, fw=128.0, fh=16.0)


def need(ok: bool, msg: str) -> None:
    if not ok:
        fails.append(msg)


def png_size(p: Path) -> tuple[int, int]:
    d = p.read_bytes()[:24]
    return struct.unpack(">II", d[16:24])


anchors = json.loads((SPR / "anchors.json").read_text(encoding="utf-8"))

for k, (size, want) in WALL.items():
    name = f"wall_{k}"
    p = SPR / f"{name}.png"
    need(p.exists(), f"missing {name}.png")
    if p.exists():
        need(png_size(p) == size, f"{name}.png size {png_size(p)} != {size}")
    a = anchors.get(name)
    need(isinstance(a, dict) and a.get("hires") is True, f"anchors.json missing {name}")
    if isinstance(a, dict):
        for key, v in want.items():
            need(a.get(key) == v, f"{name} {key} {a.get(key)} != {v}")
    ## No stray extra facings of the modern wall.
    need(not (SPR / f"wall_{k + 4}.png").exists(), f"unexpected wall_{k + 4}.png")

for k in (0, 2):
    name = f"door_cap_{k}"
    p = SPR / f"{name}.png"
    need(p.exists(), f"missing {name}.png")
    if p.exists():
        need(png_size(p) == CAP, f"{name}.png size {png_size(p)} != {CAP}")
    a = anchors.get(name)
    need(isinstance(a, dict) and a.get("hires") is True, f"anchors.json missing {name}")
    if isinstance(a, dict):
        for key, v in DOOR_CAP.items():
            need(a.get(key) == v, f"{name} {key} {a.get(key)} != {v}")

## Sengoku wall stays on the old thin VOX bake.
for k, size in ((0, (64, 72)), (1, (8, 128)), (2, (64, 72)), (3, (8, 128))):
    p = SPR / f"wall_sengoku_{k}.png"
    need(p.exists() and png_size(p) == size, f"wall_sengoku_{k}.png must stay {size}")
a = anchors.get("wall_sengoku_0")
need(isinstance(a, dict) and a.get("fh") == 8.0 and a.get("ay") == 68.0, "wall_sengoku_0 anchor must stay unchanged")

for k in range(4):
    need(
        (SRC / "_archive" / "wall_vox_sprites" / f"wall_{k}.png").exists(),
        f"old VOX wall_{k}.png backup missing",
    )
need((SRC / "_archive" / "wall_vox_sprites" / ".gdignore").exists(), "wall archive .gdignore missing")
need((SRC / "wall.vox").exists(), "keep src/wall.vox as fallback")
for tex in ("interior", "exterior", "cap", "end"):
    need((SRC / "wall" / f"{tex}.png").exists(), f"missing art/src/wall/{tex}.png")
need((SRC / "wall" / "README.md").exists(), "missing art/src/wall/README.md")
need((SRC / "wall" / ".gdignore").exists(), "art/src/wall/.gdignore missing")
need((ROOT / "tools" / "wall_thick_bake.py").exists(), "missing tools/wall_thick_bake.py")

vs = (ROOT / "tools" / "voxel_sprites.py").read_text(encoding="utf-8")
m = re.search(r"SKIP_VOX_REBAKE\s*=\s*\{([^}]*)\}", vs, re.S)
need(m is not None and '"wall"' in m.group(1), "voxel_sprites.py must skip rebaking wall")
need(m is not None and "wall_sengoku" not in m.group(1), "wall_sengoku must keep its VOX bake")

world = (ROOT / "godot/game/scripts/host/world_build.gd").read_text(encoding="utf-8")
need("south_wall_fade.gd" in world and "SouthWalls" in world, "world_build.gd must build the SouthWalls layer")
need("y_sort_enabled = true" in world, "SouthWalls must be y-sorted")
need("run_wall(Vector2(o.x, south_y)" in world and ", 2, south)" in world, "south wall must go into SouthWalls")
need("var t := 18.0" in world, "collision thickness t must stay 18")
fade = ROOT / "godot/game/scripts/south_wall_fade.gd"
need(fade.exists(), "missing scripts/south_wall_fade.gd")
if fade.exists():
    s = fade.read_text(encoding="utf-8")
    need("FADE_ALPHA := 0.3" in s and "FADE_SECS := 0.15" in s, "fade constants changed")
    need("modulate.a" in s, "fade must drive modulate.a")
door = (ROOT / "godot/game/scripts/store_door.gd").read_text(encoding="utf-8")
need('"door_cap"' in door, "store_door.gd must add the door cap")

if fails:
    for f in fails:
        print("FAIL:", f)
    sys.exit(1)
print("OK wall thick art")
