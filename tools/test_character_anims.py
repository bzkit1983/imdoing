#!/usr/bin/env python3
"""Sanity-check Alpha character anim sprites + manifest + props."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPRITES = ROOT / "godot" / "game" / "art" / "sprites"
MANIFEST = SPRITES / "anim_manifest.json"
PROPS = SPRITES / "props_manifest.json"

_PLAYER_ANIMS = [
    "idle", "walk", "walk_carry", "run", "dash", "clean", "fight",
    "checkout", "slip", "down", "restock", "cast", "deliver",
]
REQUIRED = {
    "player": _PLAYER_ANIMS,
    "player_alt1": _PLAYER_ANIMS,
    "player_alt2": _PLAYER_ANIMS,
    "player_alt3": _PLAYER_ANIMS,
    "player_yayoi": _PLAYER_ANIMS,
    # Elite clerks + student remake preview (tools/voxel_rig_bake.py, rig_vox)
    "alan": _PLAYER_ANIMS,
    # GLB preview (tools/glbkit, #210). Live alan is unchanged.
    "alan_glb": _PLAYER_ANIMS,
    "sumi": _PLAYER_ANIMS,
    "griffin": _PLAYER_ANIMS,
    "nul": _PLAYER_ANIMS,
    "ran": _PLAYER_ANIMS,
    "mirror_you": _PLAYER_ANIMS,
    "kiko": _PLAYER_ANIMS,
    "player_alt3_remake": _PLAYER_ANIMS,
    "clerk_base": _PLAYER_ANIMS,
    "clerk_cashier": _PLAYER_ANIMS,
    "clerk_restock": _PLAYER_ANIMS,
    "clerk_security": _PLAYER_ANIMS,
    "clerk_cleaner": _PLAYER_ANIMS,
    "customer": ["idle", "walk", "angry", "leave"],
    "customer_hurry": ["idle", "walk", "angry", "leave"],
    "customer_slow": ["idle", "walk", "angry", "leave"],
    "thief": ["idle", "walk", "fight", "leave", "fly"],
    # Remake previews (tools/voxel_rig_bake.py, rig_vox). Live thief is unchanged.
    "thief_remake": _PLAYER_ANIMS,
    "thief_sengoku_remake": _PLAYER_ANIMS,
    # New protagonist preview (PR #199). Live player is unchanged.
    "player_remake": _PLAYER_ANIMS,
    "player_glb": _PLAYER_ANIMS,
    # Yummy Cat Express truck GLB preview (PR #219).
    "yummy_truck_glb": _PLAYER_ANIMS,
    # Customer remake previews (art/customer-vox-bake). Live customer ids stay unchanged.
    "customer_remake": _PLAYER_ANIMS,
    "customer_sengoku_samurai_remake": _PLAYER_ANIMS,
    "customer_sengoku_civilian_remake": _PLAYER_ANIMS,
    "customer_sengoku_merchant_remake": _PLAYER_ANIMS,
}

FX_REQUIRED = ["suck", "spray", "coin", "combo", "timestop", "clean_spark", "skid"]
SHELF_CATS = ["dry", "frozen", "ice"]


def main() -> int:
    if not MANIFEST.exists():
        print("missing", MANIFEST)
        return 1
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    chars = data.get("characters", {})
    names = data.get("facing", [])
    n_face = int(data.get("facings", 0))
    if n_face < 4:
        n_face = len(names) if isinstance(names, list) and len(names) >= 4 else 16
    errors: list[str] = []
    if isinstance(names, list) and names and len(names) != n_face:
        errors.append(f"manifest facings={n_face} but facing names={len(names)}")
    for cid, anims in REQUIRED.items():
        if cid not in chars:
            errors.append(f"manifest missing character {cid}")
            continue
        for anim in anims:
            if anim not in chars[cid]:
                errors.append(f"{cid} missing anim {anim}")
                continue
            n = int(chars[cid][anim]["frames"])
            for facing in range(n_face):
                for fi in range(n):
                    path = SPRITES / f"{cid}_{anim}_{facing}_{fi}.png"
                    if not path.exists():
                        errors.append(f"missing {path.name}")
    if not PROPS.exists():
        errors.append(f"missing {PROPS.name}")
    else:
        props = json.loads(PROPS.read_text(encoding="utf-8"))
        for cat in SHELF_CATS:
            for fill in range(4):
                for facing in range(4):
                    path = SPRITES / f"shelf_{cat}_fill_{fill}_{facing}.png"
                    if not path.exists():
                        errors.append(f"missing {path.name}")
        for dirt in ("trash_can", "trash_snack", "trash_coffee", "puddle", "vomit"):
            path = SPRITES / f"{dirt}_0.png"
            if not path.exists():
                errors.append(f"missing {path.name}")
            for stage in range(3):
                path = SPRITES / f"{dirt}_clean_{stage}_0.png"
                if not path.exists():
                    errors.append(f"missing {path.name}")
        fx_meta = props.get("fx", {})
        for fx in FX_REQUIRED:
            if fx not in fx_meta:
                errors.append(f"props missing fx {fx}")
                continue
            n = int(fx_meta[fx]["frames"])
            for fi in range(n):
                path = SPRITES / f"fx_{fx}_{fi}.png"
                if not path.exists():
                    errors.append(f"missing {path.name}")
    if errors:
        print("FAIL")
        for e in errors[:40]:
            print(" ", e)
        if len(errors) > 40:
            print(f"  … +{len(errors) - 40} more")
        return 1
    print(
        "OK character anims",
        sum(len(v) for v in REQUIRED.values()),
        "anim slots + shelf fill + dirt clean + fx",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
