#!/usr/bin/env python3
"""Static contract: GLB-baked cold fixtures (frozen cabinet, ice chest, restock racks, boxes). No Godot needed."""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "godot" / "game" / "art"
SPR = ART / "sprites"
LAY = ART / "layered_shelf"
ARC = ART / "src" / "_archive" / "cold_vox_sprites"
DOC = ROOT / "docs" / "concepts" / "cold-fixtures"
fails: list[str] = []


def need(ok: bool, msg: str) -> None:
    if not ok:
        fails.append(msg)


def png_size(p: Path) -> tuple[int, int]:
    return struct.unpack(">II", p.read_bytes()[16:24])


anchors = json.loads((SPR / "anchors.json").read_text(encoding="utf-8"))

# ---- layered fixtures: shelf_frozen (3 boards) and shelf_ice (2 trays), 24 slots each
for fx, nboards in (("shelf_frozen", 3), ("shelf_ice", 2)):
    for k in range(4):
        d = LAY / fx / f"f{k}"
        sj_p = d / "slots.json"
        need(sj_p.exists(), f"missing {fx}/f{k}/slots.json")
        if not sj_p.exists():
            continue
        sj = json.loads(sj_p.read_text(encoding="utf-8"))
        need(len(sj["fill_order"]) == 24, f"{fx} f{k}: fill_order must have 24 entries")
        need(sj["capacities"] == [4, 8, 12, 24], f"{fx} f{k}: capacities")
        need(len(sj["boards"]) == nboards, f"{fx} f{k}: boards != {nboards}")
        need((d / "shelf_base.png").exists(), f"{fx} f{k}: shelf_base.png")
        need((d / "shelf_base.png.import").exists(), f"{fx} f{k}: shelf_base.png.import")
        ov = sj["shelf"].get("overlay", "")
        if ov:
            need((d / ov).exists() and (d / (ov + ".import")).exists(), f"{fx} f{k}: overlay png/import")
        else:
            need(not (d / "overlay.png").exists(), f"{fx} f{k}: stale overlay.png")
        for b in range(nboards):
            need((d / f"occluder_board{b}.png").exists(), f"{fx} f{k}: occluder_board{b}.png")
            need((d / f"occluder_board{b}.png.import").exists(), f"{fx} f{k}: occluder_board{b}.png.import")
            need(png_size(d / f"occluder_board{b}.png") == png_size(d / "shelf_base.png"), f"{fx} f{k}: occluder size != base size")
        for sku, g in sj["goods"].items():
            need((LAY / "goods" / f"f{k}" / f"{sku}.png").exists(), f"{fx} f{k}: goods sprite {sku}")
            for b in range(nboards):
                ents = sj["layouts"][sku][f"board{b}"]
                need(len(ents) in (8, 12), f"{fx} f{k} {sku} board{b}: {len(ents)} slots")
        w, h = png_size(d / "shelf_base.png")
        need(w in (65, 66, 129) and h > 60, f"{fx} f{k}: base size {w}x{h}")
    need(png_size(LAY / fx / "f0" / "shelf_base.png")[0] == 129, f"{fx}: facing 0 must be 2 tiles wide (129 px incl. rounding)")

# ---- the dry shelf must be untouched (same 8 slots per board) and the runtime must know the overlay + 12-slot pool
gd = (ROOT / "godot" / "game" / "scripts" / "layered_shelf.gd").read_text(encoding="utf-8")
need(re.search(r"SLOTS_PER_BOARD\s*:=\s*12", gd) is not None, "layered_shelf.gd: SLOTS_PER_BOARD must be 12")
need('"overlay"' in gd and "_overlay" in gd, "layered_shelf.gd: overlay support missing")

# ---- static sprites
for fid, w, h, n in (("restock_frozen", 128, 224, 4), ("restock_ice", 128, 224, 4), ("box_frozen", 32, 56, 1), ("box_ice", 32, 56, 1)):
    for k in range(n):
        p = SPR / f"{fid}_{k}.png"
        need(p.exists() and (SPR / f"{fid}_{k}.png.import").exists(), f"missing {fid}_{k}.png(.import)")
        a = anchors.get(f"{fid}_{k}")
        need(isinstance(a, dict) and a.get("hires") is True, f"anchors.json missing {fid}_{k}")
        if p.exists():
            sw, sh = png_size(p)
            if k % 2 == 0:
                need((sw, sh) == (w, h), f"{fid}_{k}.png must be {w}x{h}, is {sw}x{sh}")
            if isinstance(a, dict):
                need(0 < a["ax"] <= sw and 0 < a["ay"] <= sh, f"{fid}_{k}: anchor outside sprite")
for fid in ("restock_frozen", "restock_ice"):
    a0 = anchors[f"{fid}_0"]
    need((a0["fw"], a0["fh"]) == (128.0, 128.0), f"{fid}_0 footprint must stay 2x2 tiles (128x128 px)")
    need((ARC / f"{fid}_0.png").exists() and (ARC / f"{fid}_3.png").exists(), f"old VOX {fid} backup missing")
need((ARC / ".gdignore").exists(), "archive .gdignore missing")

# ---- restock racks: panels hidden at bake time (the GLBs themselves stay untouched), H = 192 voxel
sys.path.insert(0, str(ROOT / "tools" / "cold_fixtures"))
import cold_layout as L  # noqa: E402  (pure python, no Blender)

need(L.HIDE.get("restock_frozen") == ["Crown deck"], "restock_frozen must hide the crown deck at bake time")
need(set(L.HIDE.get("restock_ice", [])) == {"Rear closure", "Left end wall", "Right end wall"}, "restock_ice must hide rear closure + end walls at bake time")
for fid in ("restock_frozen", "restock_ice"):
    need(L.FIXTURES[fid]["dst"] == (256, 256, 192), f"{fid} bake height must be 192 voxel (boxes 48 voxel fit between the boards)")
    need(anchors[f"{fid}_0"]["ay"] == 160.0, f"{fid}_0 anchor ay must be 160")
    for lvl, under in enumerate(L.RESTOCK_BOARDS[fid]["under_z"]):
        if under is not None:
            gap = under - L.RESTOCK_BOARDS[fid]["top_z"][lvl - 1]
            need(gap >= L.RESTOCK_BOX[2], f"{fid} level {lvl}: gap {gap:.1f} voxel < box height")

need(L.RESTOCK_CAPACITY == {"restock_frozen": 9, "restock_ice": 12}, f"restock capacity must be frozen 9 (2 boards) / ice 12, is {L.RESTOCK_CAPACITY}")
need(len(L.RESTOCK_BOX_ROWS["restock_frozen"]) == 2 and sum(L.RESTOCK_BOARDS["restock_frozen"]["real"]) == 2, "restock_frozen keeps exactly 2 real boards")
need(len(L.RESTOCK_BOX_ROWS["restock_ice"]) == 3 and all(L.RESTOCK_BOARDS["restock_ice"]["real"]), "restock_ice keeps 3 real boards")

# ---- shelf_ice fill_order: back rows first (1..12), front rows second (13..24)
for k in range(4):
    sj = json.loads((LAY / "shelf_ice" / f"f{k}" / "slots.json").read_text(encoding="utf-8"))
    fo = sj["fill_order"]
    need(all(e["row"] == "back" for e in fo[:12]), f"shelf_ice f{k}: first 12 slots must be back row")
    need(all(e["row"] == "front" for e in fo[12:]), f"shelf_ice f{k}: last 12 slots must be front row")

# ---- layered cold restock racks: restock_frozen (2 boards, 9 cartons), restock_ice (3 boards, 12 cartons)
LAY_R = ART / "layered_restock"
for fx, nboards, cap in (("restock_frozen", 2, 9), ("restock_ice", 3, 12)):
    for k in range(4):
        d = LAY_R / fx / f"f{k}"
        sj_p = d / "slots.json"
        need(sj_p.exists(), f"missing layered_restock/{fx}/f{k}/slots.json")
        if not sj_p.exists():
            continue
        sj = json.loads(sj_p.read_text(encoding="utf-8"))
        need(len(sj["boards"]) == nboards, f"{fx} f{k}: boards != {nboards}")
        need(len(sj["fill_order"]) == cap, f"{fx} f{k}: fill_order != {cap}")
        need(sj["capacities"] == [cap], f"{fx} f{k}: capacities != [{cap}]")
        for fn in ("restock_base.png", "carton.png"):
            need((d / fn).exists() and (d / (fn + ".import")).exists(), f"{fx} f{k}: missing {fn}(.import)")
        for b in range(nboards):
            fn = f"occluder_board{b}.png"
            need((d / fn).exists() and (d / (fn + ".import")).exists(), f"{fx} f{k}: missing {fn}(.import)")
            if (d / fn).exists() and (d / "restock_base.png").exists():
                need(png_size(d / fn) == png_size(d / "restock_base.png"), f"{fx} f{k}: {fn} size != base size")

# ---- rebake guard + sources
vs = (ROOT / "tools" / "voxel_sprites.py").read_text(encoding="utf-8")
need((ROOT / "tools" / "skip_vox_rebake" / "restock_frozen").is_file() and (ROOT / "tools" / "skip_vox_rebake" / "restock_ice").is_file(), "voxel_sprites.py must skip rebaking restock_frozen / restock_ice")
for n in ("shelf_frozen_empty", "shelf_ice_empty", "restock_frozen_empty", "restock_ice_empty", "box_frozen", "box_ice"):
    need((DOC / "src_glb" / f"{n}.glb").exists(), f"missing source glb {n}.glb")
need((DOC / "README.md").exists() and (DOC / "cold_check_all.jpg").exists(), "missing docs README / check image")

if fails:
    for f in fails:
        print("FAIL:", f)
    sys.exit(1)
print("OK cold fixtures art")
