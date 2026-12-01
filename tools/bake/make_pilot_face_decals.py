#!/usr/bin/env python3
"""Author the #200 pilot face-decal PNGs + decals.json for thief_remake / thief_sengoku_remake.

Side decals are painted at bake texel resolution (1 voxel = 1 px) using colours
sampled from a no-decal idle bake, in the style of the design-sheet SIDE face
(bangs, skin band, mask) plus a profile eye taken from the FRONT eye (the sheet
SIDE itself follows the exposure rule and has no side eye).

  python3 tools/bake/make_pilot_face_decals.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "godot" / "game" / "art" / "src" / "face_decals"


def _img(pixels: dict[tuple[int, int], tuple], w: int, h: int) -> Image.Image:
    a = np.zeros((h, w, 4), np.uint8)
    for (x, y), c in pixels.items():
        if 0 <= x < w and 0 <= y < h:
            if len(c) == 3:
                c = (*c, 255)
            a[y, x] = c
    return Image.fromarray(a, "RGBA")


# Colours sampled from idle k=0 / k=3 baked sprites (already lit).
THIEF = dict(
    W=(212, 202, 197),
    rim=(91, 84, 80),
    I=(31, 25, 21),
    lid=(50, 40, 34),
    brow=(73, 46, 34),
    hair=(67, 42, 31),
    hair_lit=(90, 59, 45),
    skin=(152, 118, 97),
    skin_lit=(213, 164, 135),
    skin_hi=(220, 169, 139),
    skin_sh=(126, 91, 71),
)
SENGOKU = dict(
    W=(213, 199, 195),
    rim=(135, 120, 115),
    I=(34, 27, 24),
    I2=(55, 45, 41),
    lid=(55, 45, 41),
    brow=(49, 35, 28),
    hair=(49, 35, 28),
    hair_lit=(60, 43, 34),
    skin=(153, 120, 100),
    skin_lit=(213, 167, 138),
    skin_hi=(220, 173, 143),
    skin_sh=(146, 106, 83),
)


def profile_eye(C, wide=False):
    """A left-facing profile / almost-profile eye.

    Layout (wide=False, 6x7):
        x 0 1 2 3 4 5
      y0   b b b b      brow
      y1   l l l l      lid
      y2 W r I I I l    eye
      y3 W r I I I l
      y4 W r I I I l
      y5   s s s s      skin under
    Pivot at the iris (3, 3).
    """
    b, l, W, r, I, s = C["brow"], C["lid"], C["W"], C["rim"], C["I"], C["skin"]
    px = {}
    # brow
    for x in range(1, 5 + int(wide)):
        px[x, 0] = b
    # lid
    for x in range(1, 5 + int(wide)):
        px[x, 1] = l
    xs_iris = (2, 3, 4) if not wide else (2, 3, 4, 5)
    for y in (2, 3, 4):
        px[0, y] = W
        px[1, y] = r
        for x in xs_iris:
            px[x, y] = I
        px[xs_iris[-1] + 1, y] = l
    # tiny highlight on the iris, toward the front
    px[2, 3] = (min(255, I[0] + 40), min(255, I[1] + 35), min(255, I[2] + 30), 255)
    # skin under the eye, so the eye has a landing pad if the band is thin
    for x in range(0, 5 + int(wide)):
        px[x, 5] = s if x > 0 else C["skin_sh"]
    w = 7 if not wide else 8
    return _img(px, w, 7), (3, 3)


def three_quarter_eye(C):
    """Wider 3/4 near-side eye (more sclera) plus a short brow. Pivot (3, 3)."""
    b, l, W, r, I, s = C["brow"], C["lid"], C["W"], C["rim"], C["I"], C["skin"]
    px = {}
    for x in range(0, 7):
        px[x, 0] = b
        px[x, 1] = l
    for y in (2, 3, 4):
        px[0, y] = W
        px[1, y] = W
        px[2, y] = r
        px[3, y] = I
        px[4, y] = I
        px[5, y] = I
        px[6, y] = l
    px[3, 3] = (min(255, I[0] + 40), min(255, I[1] + 35), min(255, I[2] + 30), 255)
    for x in range(0, 7):
        px[x, 5] = s
    return _img(px, 8, 7), (3, 3)


def front_eyes(C, pair):
    """A pair of front eyes matching the baked thief / sengoku layout.

    `pair` is ('thief' or 'sengoku'). Pivot at the between-eyes anchor (14, 2)
    on a 29x8 image, so ox=oy=0 places it on head_anchor for k=0.
    """
    W, r, I, s = C["W"], C["rim"], C["I"], C["skin"]
    # thief: whites at x=±10, y=2..4 relative to anchor; iris at -8..-6 and +6..+8? 
    # From samples, left white at -10, rim at -9, iris at -8,-7,-6, y=2..4.
    # sengoku: white at -10, rim at -9, mid at -8, iris at -7,-6, y=0..3 (and y=4 blend)
    px = {}
    w, h = 29, 8
    origin = 14  # x of the anchor in the image
    if pair == "thief":
        rows = (2, 3, 4)
        # left
        for y in rows:
            px[origin - 10, y] = W
            px[origin - 9, y] = r
            for x in (-8, -7, -6):
                px[origin + x, y] = I
        # right (mirror)
        for y in rows:
            px[origin + 9, y] = W
            px[origin + 8, y] = r
            for x in (7, 6, 5):
                px[origin + x, y] = I
        pivot = (14, 3)
    else:
        rows = (0, 1, 2, 3)
        for y in rows:
            px[origin - 10, y] = W
            px[origin - 9, y] = r
            px[origin - 8, y] = C["I2"]
            px[origin - 7, y] = I
            px[origin - 6, y] = I
            px[origin + 10, y] = W
            px[origin + 9, y] = r
            px[origin + 8, y] = C["I2"]
            px[origin + 7, y] = I
            px[origin + 6, y] = I
        pivot = (14, 2)
    return _img(px, w, h), pivot


def touchup_side(C):
    """Reusable 2D silhouette: a hair lock (sideburn) along the left profile.

    The actual placement is via stamps in decals.json; this PNG is an extra
    hair-edge / bangs reinforcement derived from the sheet SIDE.
    Pivot (3, 2).
    """
    h, hl = C["hair"], C["hair_lit"]
    px = {}
    for y in range(0, 6):
        px[2, y] = h
        px[3, y] = hl if y in (2, 3) else h
    for y in range(1, 5):
        px[1, y] = h
    return _img(px, 6, 8), (3, 2)


def write_char(cid: str, C: dict, kind: str, facings: dict, stamps: list) -> None:
    d = ROOT / cid
    d.mkdir(parents=True, exist_ok=True)
    front, fp = front_eyes(C, kind)
    tq, tp = three_quarter_eye(C)
    side, sp = profile_eye(C, wide=True)
    side_n, sn = profile_eye(C, wide=False)
    tu, tup = touchup_side(C)
    front.save(d / "front.png")
    tq.save(d / "three_quarter.png")
    side.save(d / "side.png")
    side_n.save(d / "side_narrow.png")
    tu.save(d / "touchup_side.png")
    cfg = {
        "id": cid,
        "note": (
            "Pilot face decals for issue #200. Side views (k=3-5, 11-13) get a "
            "profile eye painted from the design-sheet FRONT eye colours, placed "
            "on the baked SIDE skin band. The design sheet SIDE has no side eye "
            "(VOX exposure rule); the decal adds one. Nose/chin stamps are omitted "
            "because the mask covers them."
        ),
        "head_anchor": facings.pop("_anchor"),
        "clip": "alpha",
        "facings": facings,
        "touchup": {
            "facings": {},
            "stamps": stamps,
        },
    }
    (d / "decals.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", d)


def main():
    # Offsets were measured from idle k=3/4/5 skin bands vs the projected anchor.
    # side.png / side_narrow.png are left-facing (eye on the left); flip_x for the right profile.
    thief_facings = {
        "_anchor": [29.5, 38.0, 83.0],
        # front.png / three_quarter.png live in the folder for the format, but are
        # not mapped: the VOX already shows those eyes, and a k=0/2 overlay was easy to misalign.
        "3":  {"image": "side.png", "pivot": [3, 3], "ox": -6, "oy": 8},
        "4":  {"image": "side_narrow.png", "pivot": [3, 3], "ox": -6, "oy": 9},
        "5":  {"image": "side_narrow.png", "pivot": [3, 3], "ox": 5, "oy": 8, "flip_x": True},
        "13": {"image": "side.png", "pivot": [3, 3], "ox": 6, "oy": 8, "flip_x": True},
        "12": {"image": "side_narrow.png", "pivot": [3, 3], "ox": 6, "oy": 9, "flip_x": True},
        "11": {"image": "side_narrow.png", "pivot": [3, 3], "ox": -5, "oy": 8},
    }
    sengoku_facings = {
        "_anchor": [29.5, 35.0, 86.0],
        "3":  {"image": "side.png", "pivot": [3, 3], "ox": -6, "oy": 7},
        "4":  {"image": "side_narrow.png", "pivot": [3, 3], "ox": -6, "oy": 8},
        "5":  {"image": "side_narrow.png", "pivot": [3, 3], "ox": 5, "oy": 12, "flip_x": True},
        "13": {"image": "side.png", "pivot": [3, 3], "ox": 6, "oy": 7, "flip_x": True},
        "12": {"image": "side_narrow.png", "pivot": [3, 3], "ox": 6, "oy": 8, "flip_x": True},
        "11": {"image": "side_narrow.png", "pivot": [3, 3], "ox": -5, "oy": 12},
    }
    thief_stamps = [
        {"kind": "sideburn", "facings": [3, 4], "color": [73, 46, 34], "ox": -8, "oy": 4},
        {"kind": "sideburn", "facings": [12, 13], "color": [73, 46, 34], "ox": -8, "oy": 4},
        {"kind": "sideburn", "facings": [5], "color": [73, 46, 34], "ox": -7, "oy": 4, "flip_x": True},
        {"kind": "sideburn", "facings": [11], "color": [73, 46, 34], "ox": -7, "oy": 4, "flip_x": False},
    ]
    sengoku_stamps = [
        {"kind": "sideburn", "facings": [3, 4], "color": [49, 35, 28], "ox": -7, "oy": 3},
        {"kind": "sideburn", "facings": [12, 13], "color": [49, 35, 28], "ox": -7, "oy": 3},
        {"kind": "sideburn", "facings": [5], "color": [49, 35, 28], "ox": -6, "oy": 8, "flip_x": True},
        {"kind": "sideburn", "facings": [11], "color": [49, 35, 28], "ox": -6, "oy": 8, "flip_x": False},
    ]
    write_char("thief_remake", THIEF, "thief", thief_facings, thief_stamps)
    write_char("thief_sengoku_remake", SENGOKU, "sengoku", sengoku_facings, sengoku_stamps)


if __name__ == "__main__":
    main()
