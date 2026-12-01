#!/usr/bin/env python3
"""voxkit CLI.

  python3 tools/voxkit/build.py <character> --out DIR [--norender] [--compose]
  PYTHONPATH=tools python3 -m voxkit.build <character> --out DIR

Dependencies: numpy, pillow, scipy (see tools/voxkit/README.md).
Characters live in tools/voxkit/characters/<name>.py.
"""
import argparse, importlib, os, sys, time


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('character')
    ap.add_argument('--out', default=None, help='output dir (default: ./out/<character> under the current working directory)')
    ap.add_argument('--norender', action='store_true')
    ap.add_argument('--compose', action='store_true', help='also write the face compare / face grid / head angle sheets')
    a = ap.parse_args(argv)
    tools_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if tools_root not in sys.path:
        sys.path.insert(0, tools_root)
    module_name = 'clerk_nul' if a.character == 'nul' else a.character
    cfg = importlib.import_module(f'voxkit.characters.{module_name}')
    from voxkit import pipeline as P
    P.configure(cfg)
    out = a.out or os.path.join(os.getcwd(), 'out', a.character)
    t = time.time()
    log = lambda s: print(f'[{time.time() - t:6.1f}s] {s}', flush=True)
    path, grid, pal = P.build_all(out, log, render=not a.norender)
    if a.compose:
        from voxkit import compose
        compose.all_sheets(P, out, grid, pal, log)
    return path


if __name__ == '__main__':
    main()
