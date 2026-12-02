#!/usr/bin/env python3
"""Static contract: 1-tile dirt sprites, trash variants, archive, no-rebake (no Godot)."""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPR = ROOT / "godot" / "game" / "art" / "sprites"
SRC = ROOT / "godot" / "game" / "art" / "src"
ARCH = SRC / "_archive" / "dirt_vox_sprites"
fails: list[str] = []

TRASH = ("trash_can", "trash_snack", "trash_coffee")
DECALS = ("puddle", "vomit")
STAGES = ("", "_clean_0", "_clean_1", "_clean_2")  # "" = fresh stem_0


def need(ok: bool, msg: str) -> None:
    if not ok:
        fails.append(msg)


def png_size(p: Path) -> tuple[int, int]:
    d = p.read_bytes()[:24]
    return struct.unpack(">II", d[16:24])


def stem(kind: str, stage: str) -> str:
    return f"{kind}_0" if stage == "" else f"{kind}{stage}_0"


# --- gameplay sprites + anchors ---
anchors = json.loads((SPR / "anchors.json").read_text(encoding="utf-8"))
for kind in TRASH + DECALS:
    for stage in STAGES:
        key = stem(kind, stage)
        path = SPR / f"{key}.png"
        need(path.exists(), f"missing {path.relative_to(ROOT)}")
        if not path.exists():
            continue
        w, h = png_size(path)
        need(w > 0 and h > 0, f"{key} empty")
        # decals are exact 64x64; trash GLB bakes may be taller than the 64px footprint
        if kind in DECALS:
            need((w, h) == (64, 64), f"{key} must be 64x64, got {w}x{h}")
        a = anchors.get(key)
        need(isinstance(a, dict) and a.get("hires") is True, f"anchors.json missing hires {key}")
        if isinstance(a, dict):
            need(float(a.get("fw", 0)) == 64.0, f"{key} fw must be 64, got {a.get('fw')}")
            need(float(a.get("fh", 0)) == 64.0, f"{key} fh must be 64, got {a.get('fh')}")
            need("ax" in a and "ay" in a, f"{key} missing ax/ay")

# clean_0 must visually differ from fresh (never byte-identical)
for kind in TRASH + DECALS:
    fresh = SPR / f"{stem(kind, '')}.png"
    clean0 = SPR / f"{stem(kind, '_clean_0')}.png"
    if fresh.exists() and clean0.exists():
        need(
            fresh.read_bytes() != clean0.read_bytes(),
            f"{clean0.name} must not be byte-identical to {fresh.name}",
        )

# old category sprite must not remain in the live pack
need(not (SPR / "trash_0.png").exists(), "old trash_0.png should be archived, not left in sprites/")
need("trash_0" not in anchors, "anchors.json still has trash_0")

# --- archive ---
need((ARCH / ".gdignore").exists(), "archive .gdignore missing")
for name in (
    "trash_0.png",
    "trash_clean_0_0.png",
    "trash_clean_1_0.png",
    "trash_clean_2_0.png",
    "puddle_0.png",
    "vomit_0.png",
):
    need((ARCH / name).exists(), f"old VOX sprite backup missing: {name}")

need((SRC / "trash.vox").exists(), "keep src/trash.vox as fallback")
need((SRC / "puddle.vox").exists(), "keep src/puddle.vox as fallback")
need((SRC / "vomit.vox").exists(), "keep src/vomit.vox as fallback")

# --- manifest ---
man = json.loads((SPR / "props_manifest.json").read_text(encoding="utf-8"))
dirts = man.get("dirts") if isinstance(man, dict) else None
need(isinstance(dirts, dict), "props_manifest.json missing dirts")
if isinstance(dirts, dict):
    need("trash" not in dirts, "props_manifest dirts should use trash_* variants, not trash")
    for kind in TRASH + DECALS:
        need(kind in dirts, f"props_manifest dirts missing {kind}")
        if kind in dirts:
            for s in ("clean_0", "clean_1", "clean_2"):
                need(s in dirts[kind], f"props_manifest {kind} missing {s}")

# --- code contracts ---
tuning = (ROOT / "godot/game/scripts/tuning.gd").read_text(encoding="utf-8")
need(re.search(r"DIRT_SIZE\s*:=\s*Vector2\(\s*64\s*,\s*64\s*\)", tuning) is not None, "DIRT_SIZE must be 64x64")
need("DIRT_TRASH_CAN" in tuning and "DIRT_TRASH_SNACK" in tuning and "DIRT_TRASH_COFFEE" in tuning, "missing trash variant constants")
need("func is_trash_dirt" in tuning, "missing Tuning.is_trash_dirt")
need("func resolve_dirt_type" in tuning, "missing Tuning.resolve_dirt_type")
need("func roll_trash_variant" in tuning, "missing Tuning.roll_trash_variant")
need("resolve_dirt_type(" in tuning and "random_dirt_type" in tuning, "random_dirt_type should resolve trash variants")

dirt = (ROOT / "godot/game/scripts/dirt.gd").read_text(encoding="utf-8")
need("TEXTURE_FILTER_LINEAR" in dirt, "dirt.gd must use linear filtering")
need("apply_canvas_outline(_spr, 0)" in dirt, "dirt.gd must force canvas outline off")
need("DIRT_TRASH_CAN" in dirt, "dirt.gd should map trash variants to model ids")

player = (ROOT / "godot/game/scripts/player.gd").read_text(encoding="utf-8")
need("is_trash_dirt" in player, "player._has_dirt_type must treat trash variants as trash")

ops = (ROOT / "godot/game/scripts/host/ops_world.gd").read_text(encoding="utf-8")
need("resolve_dirt_type" in ops, "_spawn_dirt must resolve trash into a random variant")

vs = (ROOT / "tools/voxel_sprites.py").read_text(encoding="utf-8")
need(
    re.search(r'SKIP_VOX_REBAKE\s*=\s*\{[^}]*"trash_can"', vs, re.S) is not None,
    "voxel_sprites.py must skip rebaking trash_can",
)
need(
    re.search(r'SKIP_VOX_REBAKE\s*=\s*\{[^}]*"puddle"', vs, re.S) is not None,
    "voxel_sprites.py must skip rebaking puddle",
)
need(
    re.search(r'SKIP_VOX_REBAKE\s*=\s*\{[^}]*"vomit"', vs, re.S) is not None,
    "voxel_sprites.py must skip rebaking vomit",
)

if fails:
    for f in fails:
        print("FAIL:", f)
    sys.exit(1)
print("OK dirt art")
