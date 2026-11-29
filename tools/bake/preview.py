#!/usr/bin/env python3
"""Quick previews for rig bake.

  python3 tools/bake/preview.py <id> parts [--out DIR]
  python3 tools/bake/preview.py <id> views [--out DIR]
  python3 tools/bake/preview.py <id> anim ANIM[,ANIM2] [k0,k1,...] [--out DIR]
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


def sheet(ims, scale=3, labels=None, bg=(60, 60, 60, 255)):
    W = sum(i.width for i in ims) + 6 * len(ims)
    H = max(i.height for i in ims) + 12
    s = Image.new('RGBA', (W, H), bg)
    x = 0
    d = ImageDraw.Draw(s)
    for n, i in enumerate(ims):
        s.alpha_composite(i, (x, H - i.height))
        if labels:
            d.text((x + 2, 0), str(labels[n]), fill=(255, 255, 0, 255))
        x += i.width + 6
    return s.resize((s.width * scale, s.height * scale), Image.NEAREST)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cid')
    ap.add_argument('mode', choices=('parts', 'views', 'anim'))
    ap.add_argument('anim_args', nargs='*', help='for anim: ANIM[,ANIM2] [k0,k1,...]')
    ap.add_argument('--out', default=None, help='output directory (default: $BAKE_OUT or current directory)')
    a = ap.parse_args(argv)
    out = Path(a.out or os.environ.get('BAKE_OUT', os.getcwd()))
    out.mkdir(parents=True, exist_ok=True)
    cid = a.cid
    mode = a.mode
    if mode == 'parts':
        rb.preview_parts(cid, out / f'{cid}_parts.png')
    elif mode == 'views':
        ks = [0, 2, 4, 6, 8, 10, 12, 14]
        ims = [rb.render_frame(cid, {}, k)[0] for k in ks]
        sheet(ims, 3, ks).save(out / f'{cid}_views.png')
    elif mode == 'anim':
        if not a.anim_args:
            raise SystemExit('anim mode needs ANIM[,ANIM2] and optional k list')
        anims = a.anim_args[0].split(',')
        ks = [int(x) for x in (a.anim_args[1] if len(a.anim_args) > 1 else '0,4,8,12').split(',')]
        rows = []
        for anim in anims:
            for k in ks:
                ims = [rb.render_frame(cid, p, k)[0] for p in rb.POSES[anim]]
                rows.append(sheet(ims, 1, [f'{anim} k{k} f{i}' for i in range(len(ims))]))
        W = max(r.width for r in rows)
        H = sum(r.height for r in rows)
        s = Image.new('RGBA', (W, H), (60, 60, 60, 255))
        y = 0
        for r in rows:
            s.alpha_composite(r, (0, y))
            y += r.height
        s = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
        s.save(out / f'{cid}_anim_{"_".join(anims)}.png')


if __name__ == '__main__':
    main()
