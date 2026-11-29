#!/usr/bin/env python3
"""Animation contact sheet from live rig renders (not baked PNGs).

  python3 tools/bake/sheet2.py <id> <k> ANIM[,ANIM2] [scale] [--out DIR]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import voxel_rig_bake as rb
from PIL import Image, ImageDraw


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cid')
    ap.add_argument('k', type=int)
    ap.add_argument('anims', help='comma-separated pose names, e.g. idle,walk,fight')
    ap.add_argument('scale', nargs='?', type=int, default=3)
    ap.add_argument('--out', default=None, help='output directory (default: $BAKE_OUT or current directory)')
    a = ap.parse_args(argv)
    out_dir = Path(a.out or os.environ.get('BAKE_OUT', os.getcwd()))
    out_dir.mkdir(parents=True, exist_ok=True)
    cid = a.cid
    k = a.k
    anims = a.anims.split(',')
    sc = a.scale
    cells = []
    for anim in anims:
        row = [rb.render_frame(cid, p, k, False, crop=False)[0] for p in rb.POSES[anim]]
        cells.append((anim, row))
    bb = [im.getbbox() for _, r in cells for im in r if im.getbbox()]
    x0 = min(b[0] for b in bb) - 2
    y0 = min(b[1] for b in bb) - 2
    x1 = max(b[2] for b in bb) + 2
    y1 = max(b[3] for b in bb) + 2
    w = x1 - x0
    h = y1 - y0
    cols = max(len(r) for _, r in cells)
    S = Image.new('RGBA', (cols * w + 60, len(cells) * h), (70, 70, 80, 255))
    d = ImageDraw.Draw(S)
    for j, (anim, r) in enumerate(cells):
        d.text((2, j * h + 4), anim[:9], fill=(255, 255, 0, 255))
        for i, im in enumerate(r):
            S.alpha_composite(im.crop((x0, y0, x1, y1)), (60 + i * w, j * h))
    S = S.resize((S.width * sc, S.height * sc), Image.NEAREST)
    dest = out_dir / f'{cid}_k{k}_{"_".join(anims)}.png'
    S.save(dest)
    print(dest, S.size, 'bbox', x0, y0, x1, y1)


if __name__ == '__main__':
    main()
