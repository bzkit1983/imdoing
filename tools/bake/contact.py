#!/usr/bin/env python3
"""Contact sheet from baked PNGs: rows = role anims, cols = facings 0/4/8/12 x frames.

  python3 tools/bake/contact.py <id> [out.png] [--sprites DIR]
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
    ap.add_argument('cid')
    ap.add_argument('out', nargs='?', default=None)
    ap.add_argument('--sprites', default=None, help='sprite directory (default: $SPRITES_DIR or godot/game/art/sprites)')
    a = ap.parse_args(argv)
    sprites = Path(a.sprites or os.environ.get('SPRITES_DIR', DEFAULT_SPRITES))
    if a.out is None:
        dest_dir = Path(os.environ.get('BAKE_OUT', os.getcwd()))
        dest_dir.mkdir(parents=True, exist_ok=True)
        out = dest_dir / f'contact_{a.cid}.png'
    else:
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
    A = json.loads((sprites / 'anchors.json').read_text())
    M = json.loads((sprites / 'anim_manifest.json').read_text())['characters']
    cid = a.cid
    anims = ['idle', 'walk', 'checkout', 'walk_carry', 'restock', 'fight', 'clean']
    ks = [0, 4, 8, 12]
    f = load_font(14)
    cells = {}
    for anim in anims:
        for k in ks:
            for fi in range(M[cid][anim]['frames']):
                key = f'{cid}_{anim}_{k}_{fi}'
                im = Image.open(sprites / (key + '.png')).convert('RGBA')
                cells[(anim, k, fi)] = (im, A[key]['ax'], A[key]['ay'])
    up = max(c[2] for c in cells.values())
    dn = max(c[0].height - c[2] for c in cells.values())
    cw = max(max(c[1] for c in cells.values()), max(c[0].width - c[1] for c in cells.values())) * 2 + 4
    ch = int(up + dn + 6)
    maxf = max(M[cid][anim]['frames'] for anim in anims)
    W = 90 + len(ks) * (maxf * int(cw) + 16)
    H = 24 + len(anims) * ch
    img = Image.new('RGBA', (int(W), int(H)), (72, 74, 84, 255))
    d = ImageDraw.Draw(img)
    for j, k in enumerate(ks):
        d.text((90 + j * (maxf * cw + 16), 2), f'facing k={k}', fill=(255, 255, 120, 255), font=f)
    for i, anim in enumerate(anims):
        y0 = 24 + i * ch
        d.text((4, y0 + ch // 2 - 8), anim, fill=(255, 255, 255, 255), font=f)
        for j, k in enumerate(ks):
            for fi in range(M[cid][anim]['frames']):
                im, ax, ay = cells[(anim, k, fi)]
                x = 90 + j * (maxf * cw + 16) + fi * cw
                img.alpha_composite(im, (int(x + cw / 2 - ax), int(y0 + up - ay + 3)))
    img.save(out)
    print(out, img.size)


if __name__ == '__main__':
    main()
