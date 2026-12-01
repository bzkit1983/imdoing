#!/usr/bin/env python3
"""Lineup at in-game scale from baked sprites (anchors.json): rig sprites (disp<1)
are drawn at disp (bilinear, like the game), legacy sprites 1:1. Feet aligned on one baseline.

  python3 tools/bake/lineup.py [k] [out.png] [--sprites DIR]
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
DEFAULT_SPRITES = REPO / 'godot' / 'game' / 'art' / 'sprites'
FONT_CANDIDATES = [
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.otf',
]


def load_font(size):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('k', nargs='?', type=int, default=0)
    ap.add_argument('out', nargs='?', default=None)
    ap.add_argument('--sprites', default=None, help='sprite directory (default: $SPRITES_DIR or godot/game/art/sprites)')
    a = ap.parse_args(argv)
    sprites = Path(a.sprites or os.environ.get('SPRITES_DIR', DEFAULT_SPRITES))
    if a.out is None:
        dest_dir = Path(os.environ.get('BAKE_OUT', os.getcwd()))
        dest_dir.mkdir(parents=True, exist_ok=True)
        out = dest_dir / f'lineup_k{a.k}.png'
    else:
        out = Path(a.out)
        if out.suffix.lower() != '.png':
            out.mkdir(parents=True, exist_ok=True)
            out = out / f'lineup_k{a.k}.png'
        else:
            out.parent.mkdir(parents=True, exist_ok=True)

    A = json.loads((sprites / 'anchors.json').read_text())
    ids = [
        ('player_yayoi', '彌生'), ('alan', 'Alan'), ('sumi', 'Sumi'), ('griffin', 'Griffin'),
        ('nul', 'NUL'), ('ran', 'Ran'), ('mirror_you', 'Mirror You'), ('kiko', 'Kiko'),
        ('player_alt3_remake', '學生重做'), ('player_alt3', '學生(現役)'),
        ('clerk_base', '店員基礎款'),
        ('clerk_cashier', '收銀'), ('clerk_restock', '補貨'),
        ('clerk_security', '保安'), ('clerk_cleaner', '清潔'),
        ('thief', '小偷(現役)'), ('thief_remake', '小偷重做'), ('thief_sengoku_remake', '戰國小偷重做'),
    ]
    k = a.k
    items = []
    for cid, label in ids:
        key = f'{cid}_{k}'
        info = A[key]
        im = Image.open(sprites / (key + '.png')).convert('RGBA')
        d = float(info.get('disp', 1.0))
        ax, ay = info['ax'], info['ay']
        if d < 0.999:
            im = im.resize((max(1, round(im.width * d)), max(1, round(im.height * d))), Image.BILINEAR)
            ax *= d
            ay *= d
        bb = im.getbbox()
        h = ay - bb[1]
        items.append((cid, label, im, ax, ay, h))
    pad = 8
    base = max(it[4] for it in items) + 14
    W = sum(max(it[2].width, 34) + pad for it in items) + pad
    H = int(base + max(it[2].height - it[4] for it in items) + 22)
    sc = 4
    img = Image.new('RGBA', (W, H), (200, 196, 186, 255))
    x = pad
    marks = []
    for cid, label, im, ax, ay, h in items:
        cw = max(im.width, 34)
        ox = int(x + cw / 2 - ax)
        oy = int(base - ay)
        img.alpha_composite(im, (ox, oy))
        marks.append((x, cw, label, round(h, 1)))
        x += cw + pad
    big = img.resize((W * sc, H * sc), Image.NEAREST)
    dr = ImageDraw.Draw(big)
    f2 = load_font(22)
    for xx, cw, label, h in marks:
        dr.text((xx * sc, (H - 20) * sc + 2), f'{label}\n{h}px', fill=(20, 20, 20, 255), font=f2)
    dr.line([(0, base * sc), (W * sc, base * sc)], fill=(120, 60, 60, 255), width=2)
    big.save(out)
    print(out, big.size, [(m[2], m[3]) for m in marks])


if __name__ == '__main__':
    main()
