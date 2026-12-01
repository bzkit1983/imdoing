#!/usr/bin/env python3
"""Generate rig.json for elites + student from a few hand-picked cut numbers
(x/z are source coords; y is computed after the Y mirror).

  python3 tools/bake/gen_rigs.py <id> [--out DIR]
  python3 tools/bake/gen_rigs.py --all --out DIR
  python3 tools/bake/gen_rigs.py <id> --write-in-place
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import numpy as np
import voxel_sprites as vs

DISP = 0.542
M = {
    # id: (source, split_x, hip_z, cut_l, cut_r, arm_z0, arm_z1, extra)
    'alan': ('alan.vox', 30.0, 30, 12, 48, 33, 71, {}),
    'sumi': ('sumi.vox', 32.5, 14, 16, 49, 37, 70, {}),
    'griffin': ('griffin.vox', 35.5, 35, 16, 56, 34, 68, {}),
    'nul': ('clerk_nul.vox', 29.5, 20, 11, 48, 22, 56, {}),
    'ran': ('ran.vox', 33.0, 30, 12, 56, 40, 80, {}),
    'mirror_you': ('mirror_you.vox', 30.0, 22, 13, 46, 32, 64, {}),
    'kiko': ('kiko.vox', 31.5, 30, 12, 52, 38, 67, {}),
    'player_alt3_remake': ('../player_alt3_remake.vox', 29.5, 27, 17, 42, 37, 70, {}),
    'clerk_base': ('../clerk_base.vox', 29.5, 28, 14, 45, 28, 65, {}),
    'clerk_cashier': ('../clerk_cashier.vox', 29.5, 28, 14, 45, 28, 65, {}),
    'clerk_restock': ('../clerk_restock.vox', 29.5, 28, 14, 45, 28, 65, {}),
    'clerk_security': ('../clerk_security.vox', 29.5, 28, 14, 45, 28, 65, {}),
    'clerk_cleaner': ('../clerk_cleaner.vox', 29.5, 28, 14, 45, 28, 65, {}),
    'thief_remake': ('../thief_remake.vox', 29.5, 32, 14, 45, 33, 70, {}),
    'thief_sengoku_remake': ('../thief_sengoku_remake.vox', 29.5, 28, 14, 45, 38, 70, {}),
    'player_remake': ('../player_remake.vox', 34.5, 24, 18, 51, 36, 80, {}),
    'customer_remake': ('../customer_remake.vox', 30.0, 24, 16, 44, 33, 75, {}),
    'customer_sengoku_samurai_remake': ('../customer_sengoku_samurai_remake.vox', 33.0, 30, 17, 50, 39, 70, {}),
    'customer_sengoku_civilian_remake': ('../customer_sengoku_civilian_remake.vox', 31.5, 33, 17, 46, 39, 74, {}),
    'customer_sengoku_merchant_remake': ('../customer_sengoku_merchant_remake.vox', 32.5, 24, 13, 53, 36, 72, {}),
}
NOTE = {
    'player_alt3_remake': 'Student remake preview (PR #182 source art/src/player_alt3_remake.vox, not copied). Live player_alt3 untouched.',
    'clerk_base': 'Canonical clerk_base body (PR #191 source art/src/clerk_base.vox, not copied into rig/). Live role ids are recolors of this body. Source faces -Y; mirror_y flips it to the game convention (+Y). Coordinates are post-mirror grid coords.',
    'clerk_cashier': '收銀店員：clerk_base 體型改色為現役收銀藍。Source faces -Y; mirror_y; arm_cut_profile as clerk_base.',
    'clerk_restock': '補貨店員：clerk_base 體型改色為現役補貨綠。Source faces -Y; mirror_y; arm_cut_profile as clerk_base.',
    'clerk_security': '保安員：clerk_base 體型改色為現役保安深色。Source faces -Y; mirror_y; arm_cut_profile as clerk_base.',
    'clerk_cleaner': '清潔工：clerk_base 體型改色為現役清潔黃。Source faces -Y; mirror_y; arm_cut_profile as clerk_base.',
    'thief_remake': 'Thief remake preview (PR #198 source art/src/thief_remake.vox, not copied into rig/). Live thief.vox untouched. Source faces -Y; mirror_y flips it to the game convention (+Y). Coordinates are post-mirror grid coords. Pilot character for #200 face decals.',
    'thief_sengoku_remake': 'Sengoku thief remake preview (PR #198 source art/src/thief_sengoku_remake.vox, not copied into rig/). Live thief_sengoku.vox untouched. Source faces -Y; mirror_y. Coordinates are post-mirror grid coords. Pilot character for #200 face decals. H=114 vs thief_remake H=111.',
    'player_remake': 'New protagonist preview (PR #199 source art/src/player_remake.vox, not copied into rig/). Live player untouched. Source faces -Y; mirror_y flips it to the game convention (+Y). Coordinates are post-mirror grid coords. Side-eye face decals removed after review (bake without decals; no face_decals/ folder for this id).',
    'customer_remake': 'Ordinary customer remake preview (PR #204 source art/src/customer_remake.vox, not copied into rig/). Live customer.vox untouched. Source faces -Y; mirror_y flips it to the game convention (+Y). Coordinates are post-mirror grid coords. Side-eye face decals removed after review (bake without decals; no face_decals/ folder for this id).',
    'customer_sengoku_samurai_remake': 'Sengoku samurai customer remake preview (PR #204 source art/src/customer_sengoku_samurai_remake.vox, not copied into rig/). Live customer_sengoku_samurai.vox untouched. Source faces -Y; mirror_y. Coordinates are post-mirror grid coords. Side-eye face decals removed after review (bake without decals; no face_decals/ folder for this id). body_boxes keeps the sword/saya on the body so the right-leg cut does not grab it. arm_z ends under the kataginu so the shoulder wings stay on the body.',
    'customer_sengoku_civilian_remake': 'Sengoku civilian customer remake preview (PR #204 source art/src/customer_sengoku_civilian_remake.vox, not copied into rig/). Live customer_sengoku_civilian.vox untouched. Source faces -Y; mirror_y. Coordinates are post-mirror grid coords. Side-eye face decals removed after review (bake without decals; no face_decals/ folder for this id).',
    'customer_sengoku_merchant_remake': 'Sengoku merchant customer remake preview (PR #204 source art/src/customer_sengoku_merchant_remake.vox, not copied into rig/). Live customer_sengoku_merchant.vox untouched. Source faces -Y; mirror_y. Coordinates are post-mirror grid coords. Side-eye face decals removed after review (bake without decals; no face_decals/ folder for this id). Wide sleeves; hip_z is under the hanging abacus/pouches so they stay on the body.',
}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('ids', nargs='*', help='character ids (required unless --all)')
    ap.add_argument('--all', action='store_true', help='generate every id in the table')
    ap.add_argument('--out', type=Path, default=None,
                    help='directory for .rig.json (default: $BAKE_OUT or ./out/bake); ignored if --write-in-place')
    ap.add_argument('--write-in-place', action='store_true',
                    help='write .rig.json into --rig-dir (the live rig folder) instead of --out')
    ap.add_argument('--rig-dir', type=Path, default=None,
                    help='directory of source .vox files (default: $RIG_DIR or godot/game/art/src/rig)')
    ap.add_argument('--overrides', type=Path, default=None,
                    help='rig_overrides.json (default: $RIG_OVERRIDES or tools/bake/rig_overrides.json)')
    a = ap.parse_args(argv)
    if a.all and a.ids:
        raise SystemExit('pass either character id(s) or --all, not both')
    if a.all:
        selected = list(M)
    elif a.ids:
        selected = a.ids
    else:
        raise SystemExit('specify at least one character id, or pass --all')
    rig = a.rig_dir or Path(os.environ.get('RIG_DIR', REPO / 'godot' / 'game' / 'art' / 'src' / 'rig'))
    if a.write_in_place:
        dest = rig
    else:
        dest = a.out or Path(os.environ.get('BAKE_OUT', 'out/bake'))
        dest.mkdir(parents=True, exist_ok=True)
    over_path = a.overrides or Path(os.environ.get('RIG_OVERRIDES', Path(__file__).resolve().parent / 'rig_overrides.json'))
    over = json.loads(over_path.read_text()) if over_path.exists() else {}
    for cid in selected:
        if cid not in M:
            raise SystemExit(f'unknown id {cid!r}; known: {", ".join(M)}')
        src, sx, hz, cl, cr, az0, az1, extra = M[cid]
        size, cells, pal = vs.read_vox(rig / src)
        g = np.zeros(size, bool)
        for (x, y, z) in cells:
            g[x, y, z] = True
        g = g[:, ::-1, :]
        X, Y, Z = size
        xs, ys, zs = np.nonzero(g)
        low = zs < 4
        fx, fy = float(np.round(xs[low].mean() * 2) / 2), float(np.round(ys[low].mean() * 2) / 2)
        o = over.get(cid, {})
        sx = o.get('leg_split_x', sx)
        hz = o.get('hip_z', hz)
        cl, cr = o.get('arm_cut_x', [cl, cr])
        az0, az1 = o.get('arm_z', [az0, az1])

        def ycen(mask):
            return float(np.round(ys[mask].mean() * 2) / 2)

        top = (zs >= az1 - 8) & (zs <= az1)
        shy_l = ycen(top & (xs < cl + 4))
        shy_r = ycen(top & (xs > cr - 4))
        shz = o.get('shoulder_z', az1 - 4)
        legl = (zs < hz) & (xs < sx) & (xs >= cl)
        legr = (zs < hz) & (xs >= sx) & (xs <= cr)
        hxl = float(np.round(xs[legl].mean() * 2) / 2)
        hxr = float(np.round(xs[legr].mean() * 2) / 2)
        hy = ycen((zs < hz) & (zs > hz - 8))
        # slanted arm cut following the A-pose silhouette
        aw = o.get('arm_w', 10)
        lim = o.get('cut_limit', [cl + 8, cr - 8])
        prof = []
        occ = g
        for z in range(az0, az1 + 1):
            row = occ[:, :, z].any(1)
            xr = np.nonzero(row)[0]
            if not len(xr):
                continue
            runs = []
            st = xr[0]
            pv = xr[0]
            for x in xr[1:]:
                if x != pv + 1:
                    runs.append((st, pv))
                    st = x
                pv = x
            runs.append((st, pv))
            if len(runs) >= 2 and runs[0][1] - runs[0][0] <= aw + 4:
                l = (runs[0][1] + runs[1][0]) / 2 + 0.5
            elif xr.min() < cl - 2:
                l = xr.min() + aw
            else:
                l = cl
            if len(runs) >= 2 and runs[-1][1] - runs[-1][0] <= aw + 4:
                r = (runs[-2][1] + runs[-1][0]) / 2 - 0.5
            elif xr.max() > cr + 2:
                r = xr.max() - aw
            else:
                r = cr
            prof.append([z, float(min(max(l, cl), lim[0])), float(max(min(r, cr), lim[1]))])
        # monotonic: left cut never moves outward going up, right likewise
        for i in range(1, len(prof)):
            prof[i][1] = max(prof[i][1], prof[i - 1][1])
            prof[i][2] = min(prof[i][2], prof[i - 1][2])
        prof = [p for i, p in enumerate(prof) if i % 3 == 0 or i == len(prof) - 1]
        if 'arm_cut_profile' in o:
            prof = o['arm_cut_profile']
        cfg = {
            'id': cid, 'source': src, 'mirror_y': True, 'type': 'chibi_biped',
            'note': NOTE.get(cid, f'Elite clerk {cid} ({X}x{Y}x{Z}, voxkit, PR #183). Source faces -Y; mirror_y flips it to the game convention (+Y). Coordinates are post-mirror grid coords.'),
            'display_scale': DISP, 'supersample': 3, 'lighting': 'ao', 'outline': False,
            'feet_center': [fx, fy], 'hip_z': hz, 'leg_split_x': sx, 'arm_cut_x': [cl, cr], 'arm_z': [az0, az1],
            'arm_cut_profile': prof,
            'shoulder_l': [float(np.interp(shz, [p[0] for p in prof], [p[1] for p in prof])), shy_l, float(shz)],
            'shoulder_r': [float(np.interp(shz, [p[0] for p in prof], [p[2] for p in prof])), shy_r, float(shz)],
            'hip_l': [hxl, hy, float(hz)], 'hip_r': [hxr, hy, float(hz)], 'waist': [fx, hy, float(hz + 2)],
            'props_exclude_blue': False, 'props_boxes': [], 'body_boxes': [],
        }
        for k in ('props_boxes', 'body_boxes', 'part_boxes', 'props_hidden_in', 'shoulder_l', 'shoulder_r', 'hip_l', 'hip_r', 'waist', 'feet_center', 'note'):
            if k in o:
                cfg[k] = o[k]
        cfg.update(extra)
        rig_stem = 'clerk_nul' if cid == 'nul' else cid
        out_path = dest / f'{rig_stem}.rig.json'
        out_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        hz_top = int(zs.max()) + 1
        print(cid, size, 'feet', fx, fy, 'height', hz_top, '->', round(hz_top * DISP, 1), 'px', '->', out_path)


if __name__ == '__main__':
    main()
