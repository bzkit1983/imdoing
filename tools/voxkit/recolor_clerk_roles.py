#!/usr/bin/env python3
"""Recolor accepted clerk_base.vox into the four live role ids.

Geometry (occupancy and coordinates) is copied byte-for-voxel from
godot/game/art/src/clerk_base.vox.  Only cobalt polo / cap voxels are
remapped, preserving the accepted lighting by scaling the target colour
with (voxel luminance / base luminance).  Skin, hair, face, khaki pants,
white collar / cuffs / placket / nametag / cap logo, shoes and soles are
left unchanged.

Usage (from repo root):
  python3 tools/voxkit/recolor_clerk_roles.py --out godot/game/art/src
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from voxkit.characters.clerk_roles import (  # noqa: E402
    BASE_CAP,
    BASE_CAP_DK,
    BASE_POLO,
    ROLES,
)
from voxkit.vox_io import grid_from_vox, write_vox_indexed  # noqa: E402

BASE_VOX = ROOT / "godot" / "game" / "art" / "src" / "clerk_base.vox"


def _is_strict_blue(rgb: np.ndarray) -> np.ndarray:
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    return (b > r + 20) & (r < 140) & (b > 80)


def _is_cap_underside(rgb: np.ndarray, zs: np.ndarray) -> np.ndarray:
    """Dark blue-ish voxels on the cap brim / hole (z 89-95)."""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    lum = rgb.mean(axis=1)
    return (zs >= 89) & (lum < 55) & (b > r + 8) & (r < 50)


def _remap(rgb: np.ndarray, src_base: tuple[int, int, int], dst_base: tuple[int, int, int]) -> np.ndarray:
    src = np.array(src_base, dtype=np.float64)
    dst = np.array(dst_base, dtype=np.float64)
    src_lum = float(src.mean())
    scale = rgb.mean(axis=1, keepdims=True) / max(src_lum, 1.0)
    return np.clip(np.round(dst * scale), 0, 255).astype(np.uint8)


def recolor_role(grid, palette, role_id: str):
    cfg = ROLES[role_id]
    xs, ys, zs = np.nonzero(grid)
    idx = grid[xs, ys, zs].astype(int)
    rgb = np.array([palette[i - 1] for i in idx], dtype=np.int16)

    strict = _is_strict_blue(rgb)
    underside = _is_cap_underside(rgb, zs)
    garment = strict | underside
    # z >= 90 is the cap (brim starts ~90; body 93-109). Remaining blues are polo.
    cap = garment & (zs >= 90)
    polo = garment & ~cap

    out_rgb = rgb.copy().astype(np.uint8)
    if polo.any():
        out_rgb[polo] = _remap(rgb[polo], BASE_POLO, cfg["polo"])
    if cap.any():
        out_rgb[cap] = _remap(rgb[cap], BASE_CAP, cfg["cap"])

    # Rebuild an indexed grid. Occupancy stays identical.
    uniq, inv = np.unique(out_rgb, axis=0, return_inverse=True)
    if len(uniq) > 255:
        raise SystemExit(f"{role_id}: too many unique colours ({len(uniq)})")
    new_grid = np.zeros_like(grid)
    new_grid[xs, ys, zs] = inv + 1
    stats = {
        "voxels": int(xs.size),
        "polo": int(polo.sum()),
        "cap": int(cap.sum()),
        "unchanged": int((~garment).sum()),
        "unique_in": int(len({tuple(c) for c in map(tuple, rgb)})),
        "unique_out": int(len(uniq)),
        "occupancy_ok": int(xs.size) == int(np.count_nonzero(grid)),
    }
    return new_grid, [tuple(int(v) for v in c) for c in uniq], stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, default=BASE_VOX)
    ap.add_argument("--out", type=Path, default=ROOT / "godot" / "game" / "art" / "src")
    ap.add_argument("--ids", nargs="*", default=list(ROLES))
    args = ap.parse_args()

    grid, pal = grid_from_vox(args.base)
    args.out.mkdir(parents=True, exist_ok=True)
    for role_id in args.ids:
        g2, pal2, stats = recolor_role(grid, pal, role_id)
        # occupancy identity
        if not np.array_equal((grid != 0), (g2 != 0)):
            raise SystemExit(f"{role_id}: occupancy changed")
        path = args.out / f"{role_id}.vox"
        n = write_vox_indexed(path, g2, pal2)
        print(f"{role_id}: wrote {path} voxels={n} {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
