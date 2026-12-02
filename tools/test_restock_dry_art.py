#!/usr/bin/env python3
"""Static contract: GLB-baked restock_dry sprites, anchors, layered assets, wiring and rebake guard."""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPR = ROOT / "godot" / "game" / "art" / "sprites"
LAY = ROOT / "godot" / "game" / "art" / "layered_restock" / "restock_dry"
fails: list[str] = []


def need(ok: bool, msg: str) -> None:
    if not ok:
        fails.append(msg)


def png_size(p: Path) -> tuple[int, int]:
    return struct.unpack(">II", p.read_bytes()[:24][16:24])


anchors = json.loads((SPR / "anchors.json").read_text(encoding="utf-8"))
for k in range(4):
    name = f"restock_dry_{k}"
    p = SPR / f"{name}.png"
    need(p.exists(), f"missing {name}.png")
    if p.exists():
        need(png_size(p) == (128, 200), f"{name}.png size {png_size(p)} != (128, 200)")
    a = anchors.get(name)
    need(isinstance(a, dict) and a.get("hires") is True, f"anchors.json missing {name}")
    if isinstance(a, dict):
        need(a.get("ax") == 64.0, f"{name} ax {a.get('ax')}")
        need(a.get("ay") == 136.0, f"{name} ay {a.get('ay')}")
        need(a.get("fw") == 128.0, f"{name} fw")
        need(a.get("fh") == 128.0, f"{name} fh")

    d = LAY / f"f{k}"
    for fn in ("restock_base.png", "occluder_board0.png", "occluder_board1.png", "carton.png", "slots.json"):
        need((d / fn).exists(), f"missing layered {d.name}/{fn}")
    if (d / "restock_base.png").exists():
        need(png_size(d / "restock_base.png") == (128, 200), f"f{k} base size")
    if (d / "slots.json").exists():
        sj = json.loads((d / "slots.json").read_text(encoding="utf-8"))
        need(sj.get("category") == "restock_dry", f"f{k} slots category")
        need(sj.get("facing_k") == k, f"f{k} slots facing")
        fo = sj.get("fill_order", [])
        need(len(fo) == 12, f"f{k} fill_order len {len(fo)}")
        layouts = sj.get("layouts", {}).get("carton", {})
        need(len(layouts.get("board0", [])) == 6, f"f{k} board0 slots")
        need(len(layouts.get("board1", [])) == 6, f"f{k} board1 slots")
        go = sj.get("shelf", {}).get("ground_origin", [])
        need(go == [64.0, 136.0], f"f{k} ground_origin {go}")

need((ROOT / "godot/game/art/src/glb/restock_dry_empty.glb").exists(), "missing restock_dry_empty.glb")
need((ROOT / "godot/game/art/src/glb/carton_kraft.glb").exists(), "missing carton_kraft.glb")
need((ROOT / "godot/game/art/src/restock_dry.vox").exists(), "restock_dry.vox must be kept")
arch = ROOT / "godot/game/art/src/_archive/restock_dry_vox_sprites"
for k in range(4):
    need((arch / f"restock_dry_{k}.png").exists(), f"archive missing restock_dry_{k}.png")
need((arch / ".gdignore").exists(), "archive .gdignore missing")

vs = (ROOT / "tools/voxel_sprites.py").read_text(encoding="utf-8")
need(re.search(r'SKIP_VOX_REBAKE\s*=\s*\{[^}]*"restock_dry"', vs) is not None, "voxel_sprites.py must skip restock_dry")

rp = (ROOT / "godot/game/scripts/restock_point.gd").read_text(encoding="utf-8")
need("layered_restock.gd" in rp and "LayeredRestock" in rp, "restock_point.gd must hook LayeredRestock")
need("use_layered_restock" in rp, "restock_point.gd missing use_layered_restock")
need("Vector2(0, -118) if layered_active else Vector2(0, -48)" in rp, "restock_point.gd must use -118 only when layered_active, else -48")
need('body.get_meta("vox_k"' in rp, "restock_point.gd must derive facing k from Body vox_k")
need((ROOT / "godot/game/scripts/layered_restock.gd").exists(), "missing layered_restock.gd")
lr = (ROOT / "godot/game/scripts/layered_restock.gd").read_text(encoding="utf-8")
need("display_cartons" in lr and "MAX_SLOTS := 12" in lr, "layered_restock.gd display helpers")

def _catalog_restock_size() -> list:
    data = json.loads((ROOT / "godot/game/art/catalog.json").read_text(encoding="utf-8"))
    found: list = []
    def walk(o):
        if isinstance(o, dict):
            if o.get("id") == "restock_dry":
                found.append(o.get("size"))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(data)
    return found[0] if found else []
need(_catalog_restock_size() == [256, 256, 144], f"catalog.json size {_catalog_restock_size()}")

# display_cartons contract (mirror the GD: min(12, ceil(n/4)))
def display_cartons(remaining: int) -> int:
    if remaining <= 0:
        return 0
    return min(12, (remaining + 3) // 4)

need(display_cartons(0) == 0, "n=0")
need(display_cartons(1) == 1 and display_cartons(4) == 1, "n=1..4 -> 1")
need(display_cartons(5) == 2 and display_cartons(24) == 6, "ceil /4 mid")
need(display_cartons(48) == 12 and display_cartons(99) == 12, "clamp 12")

if fails:
    for f in fails:
        print("FAIL:", f)
    sys.exit(1)
print("OK restock_dry art")
