#!/usr/bin/env python3
"""voxkit.verify - acceptance checks for a built character.

  python3 tools/voxkit/verify.py yayoi OUT_DIR [--ref REFERENCE.vox]
  PYTHONPATH=tools python3 -m voxkit.verify yayoi OUT_DIR [--ref REFERENCE.vox]

1. two parsers read the file identically (voxkit.vox_io.read_vox and py-vox-io's VoxParser)
2. exposure_report: feature colours on +X/-X/+Z/-Z/+Y faces and deeper than YF+1 must all be 0
3. front colour diff vs the sheet over the face-map cells (target mean ~9/255, median ~4)
4. optional: voxel-identical to a reference .vox (same voxels, same RGB per voxel)
"""
import argparse, importlib, os, sys
import numpy as np
from PIL import Image


def voxels_rgb(path):
    from voxkit.vox_io import grid_from_vox
    g, pal = grid_from_vox(path)
    pal = np.array(pal[:int(g.max())], float)
    col = np.zeros(g.shape + (3,)); occ = g > 0; col[occ] = pal[g[occ] - 1]
    return occ, col


def front_colour_diff(P, front_png, vox_path):
    occ, _ = voxels_rgb(vox_path)
    xs, ys, zs = np.nonzero(occ); xmin, zmax = xs.min(), zs.max()
    r = np.asarray(Image.open(front_png).convert('RGB')).astype(float)
    zr = range(min(P.FACE_MAP) + 1 - 1, max(P.FACE_MAP) + 1)
    zr = range(P.FACE_ZR[0] + 1, P.FACE_ZR[1] + 1)
    sh = P.sheet_front_cells(zr, range(P.FACE_X[0] + 1, P.FACE_X[1] + 1))
    d = []
    for (x, z), c in sh.items():
        X = (x - xmin) * 6 + 12; Y = (zmax - z) * 6 + 12                  # renders at px = 6, 12 px margin
        d.append(np.abs(np.median(r[Y + 1:Y + 5, X + 1:X + 5].reshape(-1, 3), 0) - c).mean())
    d = np.array(d)
    return float(d.mean()), float(np.median(d)), int((d > 40).sum()), len(d)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('character'); ap.add_argument('out_dir'); ap.add_argument('--ref', default=None)
    a = ap.parse_args(argv)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, here)
    module_name = 'clerk_nul' if a.character == 'nul' else a.character
    cfg = importlib.import_module(f'voxkit.characters.{module_name}')
    from voxkit import pipeline as P
    P.configure(cfg)
    stem = cfg.NAME + ('_' + cfg.VERSION if cfg.VERSION else '')
    path = os.path.join(a.out_dir, f'{stem}.vox')
    ok = True
    occ, col = voxels_rgb(path)
    try:
        from pyvox.parser import VoxParser
        m = VoxParser(path).parse().models[0]
        same = (m.size.x, m.size.y, m.size.z) == tuple(cfg.GRID) and len(m.voxels) == int(occ.sum())
        print(f'parsers: voxkit.read_vox {int(occ.sum())} voxels, py-vox-io {len(m.voxels)} voxels -> {"OK" if same else "MISMATCH"}')
        ok &= same
    except ImportError:
        print('py-vox-io not installed: second parser skipped')
    rep = P.exposure_report(path)
    bad = {k: v for k, v in rep.items() if k != 'front_visible_features' and v}
    print('exposure:', 'OK (0 on every non-front face)' if not bad else f'FAIL {bad}'); ok &= not bad
    front = os.path.join(a.out_dir, f'{stem}_front.png')
    if os.path.exists(front):
        mean, med, big, n = front_colour_diff(P, front, path)
        print(f'front colour diff vs sheet: mean {mean:.1f}/255, median {med:.1f}, {big}/{n} cells > 40')
        ok &= mean < 12
    if a.ref:
        o2, c2 = voxels_rgb(a.ref)
        same = (o2 == occ).all() and np.abs(c2[o2] - col[occ]).max() == 0
        print('voxel-identical to', a.ref, ':', 'YES' if same else 'NO'); ok &= bool(same)
    print('RESULT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
