#!/usr/bin/env python3
"""Per-facing face decals and post-bake 2D touch-up for voxel_rig_bake.py.

Each character may have a folder:

  godot/game/art/src/face_decals/<id>/decals.json
  godot/game/art/src/face_decals/<id>/*.png

If the folder or decals.json is missing, apply() returns the input image
unchanged (same object) so a bake is byte-identical to the pre-decal renderer.

decals.json schema (see also godot/game/art/src/face_decals/README.md):

{
  "id": "thief_remake",
  "head_anchor": [x, y, z],          # post-mirror grid coords, projected with the body matrix
  "clip": "alpha",                   # "alpha" | "none"
  "facings": {
    "4": {"image": "side.png", "pivot": [px, py], "ox": 0, "oy": 0, "flip_x": false}
  },
  "touchup": {
    "facings": { "4": {"image": "touchup_side.png", "pivot": [px, py], "ox": 0, "oy": 0} },
    "stamps": [
      {"kind": "nose_tip"|"chin"|"sideburn", "facings": [3,4,5],
       "color": [r,g,b,a?], "ox": 0, "oy": 0, "flip_ox": true}
    ]
  }
}

ox/oy are texel offsets from the projected head anchor to the pivot.
Stamps are reusable procedural silhouettes (nose tip, chin, sideburn),
recoloured per character; they are not hand-painted per frame.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
DECAL_ROOT = REPO / "godot" / "game" / "art" / "src" / "face_decals"

STAMP_KINDS = ("nose_tip", "chin", "sideburn")


def decal_dir(char_id: str) -> Path:
    return DECAL_ROOT / char_id


@lru_cache(maxsize=32)
def load(char_id: str) -> dict | None:
    path = decal_dir(char_id) / "decals.json"
    if not path.is_file():
        return None
    cfg = json.loads(path.read_text(encoding="utf-8"))
    if cfg.get("id") and cfg["id"] != char_id:
        raise ValueError(f"{path}: id {cfg['id']!r} does not match folder {char_id!r}")
    return cfg


def clear_cache() -> None:
    load.cache_clear()
    _image.cache_clear()


@lru_cache(maxsize=64)
def _image(char_id: str, name: str) -> Image.Image:
    path = decal_dir(char_id) / name
    if not path.is_file():
        raise FileNotFoundError(path)
    return Image.open(path).convert("RGBA")


def _stamp_nose_tip(color: tuple[int, int, int, int]) -> Image.Image:
    """A small rounded protrusion (3x3 with a 2-px tip). Pivot at (1, 1)."""
    a = np.zeros((5, 5, 4), np.uint8)
    # column 0-1 is the tip (toward -x, the face-forward side on a right-facing profile)
    for x, y in ((0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (1, 3), (2, 1), (2, 2)):
        a[y, x] = color
    return Image.fromarray(a, "RGBA")


def _stamp_chin(color: tuple[int, int, int, int]) -> Image.Image:
    """A shallow rounded chin (5x3). Pivot at (2, 0) (top centre)."""
    a = np.zeros((4, 6, 4), np.uint8)
    for x, y in ((1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2)):
        a[y, x] = color
    return Image.fromarray(a, "RGBA")


def _stamp_sideburn(color: tuple[int, int, int, int]) -> Image.Image:
    """A vertical hair lock (2x7). Pivot at (1, 0) (top, toward the face)."""
    a = np.zeros((8, 3, 4), np.uint8)
    for y in range(7):
        a[y, 1] = color
        if y < 6:
            a[y, 0] = color
        if 1 <= y <= 4:
            a[y, 2] = color
    return Image.fromarray(a, "RGBA")


_STAMP_FN = {
    "nose_tip": _stamp_nose_tip,
    "chin": _stamp_chin,
    "sideburn": _stamp_sideburn,
}

# Default pivot of each stamp (the point that sits on the anchor + ox/oy).
_STAMP_PIVOT = {
    "nose_tip": (1, 1),
    "chin": (2, 0),
    "sideburn": (1, 0),
}


def _rgba(color) -> tuple[int, int, int, int]:
    c = list(color)
    if len(c) == 3:
        c.append(255)
    return tuple(int(v) for v in c)


def _prepare_layer(im: Image.Image, flip_x: bool) -> Image.Image:
    if flip_x:
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


def _paste(dst: Image.Image, layer: Image.Image, cx: int, cy: int, pivot, ox: int, oy: int) -> None:
    px, py = int(pivot[0]), int(pivot[1])
    x = cx + int(ox) - px
    y = cy + int(oy) - py
    tmp = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    tmp.alpha_composite(layer, (x, y))
    dst.alpha_composite(tmp)


def _clip_to_alpha(out: Image.Image, src: Image.Image) -> Image.Image:
    """Keep RGB from out, but zero any pixel that was fully transparent on src."""
    a = np.array(out)
    s = np.array(src)
    a[s[..., 3] == 0] = 0
    return Image.fromarray(a, "RGBA")


def apply(char_id: str, im: Image.Image, head_xy: tuple[float, float] | None, facing: int) -> Image.Image:
    """Composite decals + touch-up onto a full-canvas (uncropped) baked frame.

    Returns `im` itself when this character has no decal config or no layer
    for this facing, so the bake stays byte-identical.
    """
    cfg = load(char_id)
    if not cfg or head_xy is None:
        return im
    key = str(int(facing))
    facings = cfg.get("facings") or {}
    touch = cfg.get("touchup") or {}
    touch_facings = (touch.get("facings") or {})
    stamps = [s for s in (touch.get("stamps") or []) if int(facing) in {int(f) for f in s.get("facings", [])}]
    if key not in facings and key not in touch_facings and not stamps:
        return im

    cx = int(round(head_xy[0]))
    cy = int(round(head_xy[1]))
    out = im.copy()

    def place(spec: dict) -> None:
        layer = _image(char_id, spec["image"])
        flip = bool(spec.get("flip_x", False))
        layer = _prepare_layer(layer, flip)
        pivot = spec.get("pivot")
        if pivot is None:
            pivot = (layer.width // 2, layer.height // 2)
        else:
            pivot = list(pivot)
            if flip:
                pivot[0] = layer.width - 1 - int(spec["pivot"][0])
        _paste(out, layer, cx, cy, pivot, spec.get("ox", 0), spec.get("oy", 0))

    if key in facings:
        place(facings[key])
    if key in touch_facings:
        place(touch_facings[key])

    # k >= 8 are the mirrored (character's right) profile: flip stamp ox unless told not to.
    mirror_side = int(facing) >= 8
    for s in stamps:
        kind = s["kind"]
        if kind not in _STAMP_FN:
            raise ValueError(f"unknown touch-up stamp kind {kind!r}")
        color = _rgba(s["color"])
        layer = _STAMP_FN[kind](color)
        flip = bool(s.get("flip_x", mirror_side))
        layer = _prepare_layer(layer, flip)
        pivot = list(s.get("pivot", _STAMP_PIVOT[kind]))
        if flip:
            # default pivots are authored for a left-edge (screen-left) profile tip
            pivot[0] = layer.width - 1 - pivot[0]
        ox = int(s.get("ox", 0))
        if s.get("flip_ox", True) and flip:
            ox = -ox
        _paste(out, layer, cx, cy, pivot, ox, int(s.get("oy", 0)))

    clip = cfg.get("clip", "alpha")
    if clip == "alpha":
        out = _clip_to_alpha(out, im)
    elif clip not in ("none", None, ""):
        raise ValueError(f"unknown clip mode {clip!r}")
    return out
