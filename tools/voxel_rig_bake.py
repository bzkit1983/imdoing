#!/usr/bin/env python3
"""Rigged hi-res character bake: limb-split voxel rig + oblique ray-cast with soft AO.

For characters whose MagicaVoxel model is too detailed for the region-shift poses in
voxel_character_anims.py (e.g. player_yayoi, 75x60x120). Reads

  godot/game/art/src/rig/{id}.vox        (face +Y, feet z=0; NOT in art/src root, so
                                          voxel_sprites.py never re-bakes it generically)
  godot/game/art/src/rig/{id}.rig.json   (part cuts, pivots, display scale)

and writes, in the existing naming scheme,

  art/sprites/{id}_{k}.png                    16 statics (idle frame 0)
  art/sprites/{id}_{anim}_{facing}_{frame}.png 13 player anims x 16 facings
  + anchors.json keys (ax/ay in texels, fw/fh in display px, "disp")
  + anim_manifest.json characters[id] / sources[id] = "rig_vox"

PNG are full resolution (1 voxel = 1 texel). The game shows them at `disp` scale
(voxel_sprite.gd reads anchors "disp"), so Look preview / close-ups can use the full detail.

Projection == voxel_sprites.render(): screen u = x, v(down) = y - z (Y toward the viewer).
Lighting: MagicaVoxel-like vertex AO + one soft key light. No ink outline.
Facing / yaw convention == voxel_sprites.rotate_facing (16-way, E/W biased 20 deg to south).

Optional per-facing face decals (issue #200) live in godot/game/art/src/face_decals/<id>/;
see tools/bake/face_decals.py. Characters without a decal folder bake byte-identical to before.

Requires numpy + Pillow (offline art tool; not part of CI).
Usage:  python3 tools/voxel_rig_bake.py [player_yayoi alan ...] [--jobs 4] [--only idle,walk] [--parts PATH] [--no-decals]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voxel_sprites as vs  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent / "bake"))
import face_decals  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RIG_DIR = ROOT / "godot" / "game" / "art" / "src" / "rig"
OUT = vs.OUT
FACINGS = 16
LIGHT = np.array([-0.25, 0.55, 0.80])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
VIEW = np.array([0.0, -1.0, -1.0]) / math.sqrt(2.0)  # camera ray direction (world)
CANVAS_R = 96      # horizontal half-width / max forward reach (texels); 72 clipped Kiko "down" side views
CANVAS_TOP = 185   # head-top room above the feet line (texels); 165 clipped Ran "down"
RIG_IDS = ["player_yayoi", "alan", "sumi", "griffin", "nul", "ran", "mirror_you", "kiko", "player_alt3_remake", "clerk_base", "clerk_cashier", "clerk_restock", "clerk_security", "clerk_cleaner", "thief_remake", "thief_sengoku_remake", "player_remake", "customer_remake", "customer_sengoku_samurai_remake", "customer_sengoku_civilian_remake", "customer_sengoku_merchant_remake"]

# --------------------------------------------------------------------------- poses
# Angles in degrees. Limb pitch > 0 swings the limb forward (+Y). abd = arm out sideways.
# lean > 0 = torso forward; bob = whole figure up (voxels); fall > 0 = whole body tips back.
P = dict


def _walk(leg, arm, bob, lean=0.0):
    return [
        P(leg_l=leg, leg_r=-leg, arm_l=-arm, arm_r=arm, bob=0, lean=lean),
        P(leg_l=0, leg_r=0, arm_l=0, arm_r=0, bob=bob, lean=lean),
        P(leg_l=-leg, leg_r=leg, arm_l=arm, arm_r=-arm, bob=0, lean=lean),
        P(leg_l=0, leg_r=0, arm_l=0, arm_r=0, bob=bob, lean=lean),
    ]


def _carry():
    return [dict(f, arm_l=70, arm_r=70, abd_l=-8, abd_r=-8) for f in _walk(16, 0, 2)]


POSES: dict[str, list[dict]] = {
    "idle": [P(), P(bob=-1, arm_l=2, arm_r=2, abd_l=2, abd_r=2)],
    "walk": _walk(18, 16, 2),
    "run": _walk(28, 28, 3, lean=7) + [
        P(leg_l=32, leg_r=-32, arm_l=-30, arm_r=30, lean=9, bob=1),
        P(leg_l=-32, leg_r=32, arm_l=30, arm_r=-30, lean=9, bob=3),
    ],
    "dash": [
        P(lean=16, leg_l=-14, leg_r=-14, arm_l=-35, arm_r=-35, abd_l=8, abd_r=8),
        P(lean=20, leg_l=-26, leg_r=10, arm_l=-45, arm_r=-30, abd_l=10, abd_r=10, bob=2),
        P(lean=16, leg_l=10, leg_r=-26, arm_l=-30, arm_r=-45, abd_l=8, abd_r=8),
    ],
    "clean": [
        P(lean=8, arm_r=30, arm_l=10),
        P(lean=10, arm_r=50, arm_l=14),
        P(lean=9, arm_r=38, arm_l=12, bob=1),
        P(lean=10, arm_r=55, arm_l=14),
    ],
    "fight": [
        P(lean=6, arm_l=55, arm_r=55),
        P(lean=8, arm_l=85, arm_r=30),
        P(lean=10, arm_l=30, arm_r=88),
        P(lean=6, arm_l=55, arm_r=55),
    ],
    "checkout": [
        P(arm_r=35),
        P(arm_r=58, bob=1),
        P(arm_r=48),
    ],
    "slip": [
        P(leg_l=30, leg_r=-10, lean=-10, abd_l=35, abd_r=35, arm_l=-10, arm_r=25),
        P(leg_l=40, leg_r=-18, lean=-16, abd_l=55, abd_r=50, arm_l=-15, arm_r=30, bob=-1),
    ],
    "down": [P(fall=24, leg_l=8, leg_r=8, abd_l=28, abd_r=28, arm_l=-10, arm_r=-10, bob=-2)],
    "restock": [
        P(lean=6, arm_l=55, arm_r=55),
        P(lean=8, arm_l=80, arm_r=80),
        P(lean=7, arm_l=68, arm_r=68, bob=1),
    ],
    "walk_carry": _carry(),
    "cast": [
        P(abd_l=55, abd_r=55, arm_l=10, arm_r=10),
        P(abd_l=95, abd_r=95, arm_l=15, arm_r=15, bob=2, lean=-4),
        P(abd_l=60, abd_r=60, arm_l=10, arm_r=10),
    ],
    "deliver": [
        P(lean=6, arm_r=70),
        P(lean=8, arm_r=88),
    ],
}


# --------------------------------------------------------------------------- math
def rx(deg: float) -> np.ndarray:
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def ry(deg: float) -> np.ndarray:
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rz_game(deg: float) -> np.ndarray:
    """Yaw clockwise from above, same as voxel_sprites.rotate_yaw_degrees / rotate()."""
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], float)


def h(R=None, t=None) -> np.ndarray:
    M = np.eye(4)
    if R is not None:
        M[:3, :3] = R
    if t is not None:
        M[:3, 3] = t
    return M


def about(R: np.ndarray, pivot) -> np.ndarray:
    p = np.asarray(pivot, float)
    return h(t=p) @ h(R) @ h(t=-p)


def facing_yaw(k: int) -> float:
    deg = k * 360.0 / FACINGS
    if k == FACINGS // 4:
        deg -= vs.SIDE_CARDINAL_BIAS_DEG
    elif k == 3 * FACINGS // 4:
        deg += vs.SIDE_CARDINAL_BIAS_DEG
    return deg


# --------------------------------------------------------------------------- model
class Rig:
    def __init__(self, char_id: str):
        self.id = char_id
        rig_stem = "clerk_nul" if char_id == "nul" else char_id
        self.cfg = json.loads((RIG_DIR / f"{rig_stem}.rig.json").read_text(encoding="utf-8"))
        size, cells, palette = vs.read_vox(RIG_DIR / self.cfg["source"])
        g = np.zeros(size, np.int16)
        for (x, y, z), i in cells.items():
            g[x, y, z] = i
        if self.cfg.get("mirror_y", False):
            # voxkit sources face -Y; the game convention is face +Y (rig.json coords are post-mirror).
            g = g[:, ::-1, :].copy()
        self.grid = g
        self.pal = np.array([(0, 0, 0)] + [tuple(p[:3]) for p in palette], float)
        self.disp = float(self.cfg.get("display_scale", 1.0))
        self.ss = int(self.cfg.get("supersample", 3))
        self.labels = self._segment()

    def _segment(self) -> np.ndarray:
        """0 empty, 1 body, 2 arm_l, 3 arm_r, 4 leg_l, 5 leg_r, 6 props."""
        c = self.cfg
        g = self.grid
        X, Y, Z = g.shape
        occ = g > 0
        xs, ys, zs = np.meshgrid(np.arange(X), np.arange(Y), np.arange(Z), indexing="ij")
        lab = np.where(occ, 1, 0).astype(np.int8)
        az0, az1 = c["arm_z"]
        cl, cr = c["arm_cut_x"]
        arm_z = (zs >= az0) & (zs <= az1)
        prof = c.get("arm_cut_profile")
        if prof:
            # [[z, cut_l, cut_r], ...] linearly interpolated: a slanted cut that follows A-pose arms.
            pz = [float(p[0]) for p in prof]
            zl = np.arange(Z, dtype=float)
            cut_l = np.interp(zl, pz, [float(p[1]) for p in prof])[zs]
            cut_r = np.interp(zl, pz, [float(p[2]) for p in prof])[zs]
        else:
            cut_l, cut_r = cl, cr
        lab[occ & arm_z & (xs < cut_l)] = 2
        lab[occ & arm_z & (xs > cut_r)] = 3
        legs = occ & (zs < c["hip_z"]) & (xs >= cl) & (xs <= cr)
        lab[legs & (xs < c["leg_split_x"])] = 4
        lab[legs & (xs >= c["leg_split_x"])] = 5
        rgb = self.pal[g]
        if c.get("props_exclude_blue", True):
            navy = (rgb[..., 2] > rgb[..., 0] + 12)      # player_yayoi: robe / trousers are blue-dominant
        else:
            navy = np.zeros(occ.shape, bool)
        for x0, x1, y0, y1, z0, z1 in c.get("props_boxes", []):
            box = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1) & (zs >= z0) & (zs <= z1)
            lab[occ & box & ~navy] = 6
        # body_boxes: force voxels back to the body/head part (e.g. hair or a tail that the
        # vertical arm / leg cuts would otherwise grab). Applied last.
        for x0, x1, y0, y1, z0, z1 in c.get("body_boxes", []):
            box = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1) & (zs >= z0) & (zs <= z1)
            lab[occ & box] = 1
        # part_boxes: [part, x0, x1, y0, y1, z0, z1] (part = body|arm_l|arm_r|leg_l|leg_r|props),
        # e.g. a held item that must follow the hand. Applied last.
        names = {"body": 1, "arm_l": 2, "arm_r": 3, "leg_l": 4, "leg_r": 5, "props": 6}
        lum = rgb.mean(-1)
        for pb in c.get("part_boxes", []):
            part, x0, x1, y0, y1, z0, z1 = pb[:7]
            min_lum = float(pb[7]) if len(pb) > 7 else -1.0   # optional: only voxels brighter than this
            box = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1) & (zs >= z0) & (zs <= z1)
            lab[occ & box & (lum > min_lum)] = names[part]
        return lab

    # world-from-grid 4x4 for each part, given pose + facing
    def transforms(self, pose: dict, k: int) -> dict[int, np.ndarray]:
        c = self.cfg
        fx, fy = c["feet_center"]
        F = np.array([fx, fy, 0.0])
        G = about(rx(float(pose.get("fall", 0))), F)
        bob = h(t=[0, 0, float(pose.get("bob", 0))])
        lean = about(rx(-float(pose.get("lean", 0))), c["waist"])
        body = G @ bob @ lean
        arm_l = body @ about(rx(float(pose.get("arm_l", 0))) @ ry(float(pose.get("abd_l", 0))), c["shoulder_l"])
        arm_r = body @ about(rx(float(pose.get("arm_r", 0))) @ ry(-float(pose.get("abd_r", 0))), c["shoulder_r"])
        leg_l = G @ bob @ about(rx(float(pose.get("leg_l", 0))), c["hip_l"])
        leg_r = G @ bob @ about(rx(float(pose.get("leg_r", 0))), c["hip_r"])
        W = h(rz_game(facing_yaw(k))) @ h(t=-F)
        return {1: W @ body, 2: W @ arm_l, 3: W @ arm_r, 4: W @ leg_l, 5: W @ leg_r, 6: W @ body}


# --------------------------------------------------------------------------- raycast
def raycast(occ: np.ndarray, o: np.ndarray, d: np.ndarray, maxit: int = 600):
    """3D-DDA. o (N,3) origins, d (3,) unit dir. Returns hit mask, voxel idx, entry axis."""
    N = len(o)
    shape = np.array(occ.shape)
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    inv = 1.0 / d
    t0 = np.max(np.minimum((0 - o) * inv, (shape - o) * inv), 1)
    t1 = np.min(np.maximum((0 - o) * inv, (shape - o) * inv), 1)
    t0 = np.maximum(t0, 0) + 1e-5
    p = o + d * t0[:, None]
    v = np.clip(np.floor(p).astype(np.int64), 0, shape - 1)
    step = np.sign(d).astype(np.int64)
    nxt = v + (step > 0)
    tmax = (nxt - o) * inv
    tdel = np.abs(inv)
    tent = np.minimum((0 - o) * inv, (shape - o) * inv)
    axis = np.argmax(tent, 1)
    hit = np.zeros(N, bool)
    active = t0 < t1
    vid = np.arange(N)
    for _ in range(maxit):
        a = vid[active]
        if not len(a):
            break
        vv = v[a]
        inside = np.all((vv >= 0) & (vv < shape), 1)
        active[a[~inside]] = False
        a2 = a[inside]
        vv2 = vv[inside]
        filled = occ[vv2[:, 0], vv2[:, 1], vv2[:, 2]]
        hit[a2[filled]] = True
        active[a2[filled]] = False
        a = vid[active]
        if not len(a):
            break
        tm = tmax[a]
        ax = np.argmin(tm, 1)
        rows = np.arange(len(a))
        v[a, ax] += step[ax]
        tmax[a, ax] += tdel[ax]
        axis[a] = ax
    return hit, v, axis, step


def _ao(occ_pad: np.ndarray, vv, ax, n_local, P_local):
    tang = [(1, 2), (0, 2), (0, 1)]
    out = np.zeros(len(vv))
    front = vv + n_local.astype(np.int64)
    shp = np.array(occ_pad.shape) - 1

    def occ_at(q):
        q = np.clip(q + 1, 0, shp)
        return occ_pad[q[:, 0], q[:, 1], q[:, 2]].astype(float)

    for axn in range(3):
        sel = ax == axn
        if not sel.any():
            continue
        t1, t2 = tang[axn]
        fr = front[sel]
        fu = P_local[sel, t1] - vv[sel, t1]
        fv = P_local[sel, t2] - vv[sel, t2]
        s = {}
        for du in (-1, 0, 1):
            for dv in (-1, 0, 1):
                if du or dv:
                    q = fr.copy(); q[:, t1] += du; q[:, t2] += dv
                    s[(du, dv)] = occ_at(q)

        def vert(du, dv):
            s1 = s[(du, 0)]; s2 = s[(0, dv)]; cc = s[(du, dv)]
            return np.where((s1 + s2) == 2, 0, 3 - (s1 + s2 + cc)) / 3.0

        out[sel] = (vert(-1, -1) * (1 - fu) * (1 - fv) + vert(1, -1) * fu * (1 - fv)
                    + vert(-1, 1) * (1 - fu) * fv + vert(1, 1) * fu * fv)
    return out


# --------------------------------------------------------------------------- render
_RIG_CACHE: dict = {}


def _rig(char_id: str) -> Rig:
    if char_id not in _RIG_CACHE:
        r = Rig(char_id)
        r.part_occ = {}
        r.part_pad = {}
        for lab in range(1, 7):
            o = r.labels == lab
            r.part_occ[lab] = o
            r.part_pad[lab] = np.pad(o, 1)
        _RIG_CACHE[char_id] = r
    return _RIG_CACHE[char_id]


def render_frame(char_id: str, pose: dict, k: int, hide_props: bool = False, crop: bool = True) -> tuple[Image.Image, float, float]:
    """Returns (RGBA image at 1 voxel = 1 px, ax, ay) where (ax, ay) = feet centre.
    crop=False returns the full fixed canvas (feet centre at CANVAS_R, CANVAS_TOP)."""
    rig = _rig(char_id)
    ss = rig.ss
    W_px = 2 * CANVAS_R * ss
    H_px = (CANVAS_TOP + CANVAS_R) * ss
    zbuf = np.full(W_px * H_px, np.inf)
    rgb = np.zeros((W_px * H_px, 3))
    mats = rig.transforms(pose, k)
    y0 = CANVAS_R + 40.0
    for lab, M in mats.items():
        if hide_props and lab == 6:
            continue
        occ = rig.part_occ[lab]
        if not occ.any():
            continue
        # projected bbox of this part -> pixel window
        idx = np.argwhere(occ)
        lo = idx.min(0); hi = idx.max(0) + 1
        corners = np.array([[x, y, z, 1] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float)
        wc = (M @ corners.T).T[:, :3]
        us = wc[:, 0]; vsv = wc[:, 1] - wc[:, 2]
        j0 = max(0, int(math.floor((us.min() + CANVAS_R) * ss)) - 1)
        j1 = min(W_px, int(math.ceil((us.max() + CANVAS_R) * ss)) + 1)
        i0 = max(0, int(math.floor((vsv.min() + CANVAS_TOP) * ss)) - 1)
        i1 = min(H_px, int(math.ceil((vsv.max() + CANVAS_TOP) * ss)) + 1)
        if j1 <= j0 or i1 <= i0:
            continue
        jj, ii = np.meshgrid(np.arange(j0, j1), np.arange(i0, i1))
        jj = jj.ravel(); ii = ii.ravel()
        u = -CANVAS_R + (jj + 0.5) / ss
        v = -CANVAS_TOP + (ii + 0.5) / ss
        o_w = np.stack([u, np.full_like(u, y0), y0 - v], 1)
        Minv = np.linalg.inv(M)
        R_inv = Minv[:3, :3]
        o_l = (R_inv @ o_w.T).T + Minv[:3, 3]
        d_l = R_inv @ VIEW
        hit, vv, ax, step = raycast(occ, o_l, d_l)
        hi_idx = np.nonzero(hit)[0]
        if not len(hi_idx):
            continue
        vv = vv[hi_idx]; ax = ax[hi_idx]
        n_l = np.zeros((len(hi_idx), 3)); n_l[np.arange(len(hi_idx)), ax] = -step[ax]
        plane = vv[np.arange(len(hi_idx)), ax] + (n_l[np.arange(len(hi_idx)), ax] > 0)
        t = (plane - o_l[hi_idx, ax]) / d_l[ax]
        P_l = o_l[hi_idx] + d_l[None, :] * t[:, None]
        pix = ii[hi_idx] * W_px + jj[hi_idx]
        closer = t < zbuf[pix]
        if not closer.any():
            continue
        pix = pix[closer]; vv = vv[closer]; ax = ax[closer]; n_l = n_l[closer]; P_l = P_l[closer]; t = t[closer]
        ao = _ao(rig.part_pad[lab], vv, ax, n_l, P_l)
        n_w = (M[:3, :3] @ n_l.T).T
        lam = np.clip(n_w @ LIGHT, 0, 1)
        light = 0.56 * (0.55 + 0.45 * ao) + 0.55 * lam * (0.8 + 0.2 * ao)
        base = rig.pal[rig.grid[vv[:, 0], vv[:, 1], vv[:, 2]]]
        zbuf[pix] = t
        rgb[pix] = np.clip(base * light[:, None] * 1.12, 0, 255)
    alpha = np.isfinite(zbuf).astype(float) * 255.0
    img = np.concatenate([rgb, alpha[:, None]], 1).reshape(H_px, W_px, 4).astype(np.uint8)
    im = Image.fromarray(img, "RGBA")
    if ss > 1:
        im = im.resize((W_px // ss, H_px // ss), Image.BOX)
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    a[a[..., 3] == 0] = 0
    im = Image.fromarray(a, "RGBA")
    if not crop:
        return im, float(CANVAS_R), float(CANVAS_TOP)
    bbox = im.getbbox()
    if bbox is None:
        return im.crop((0, 0, 1, 1)), 0.0, 0.0
    x0, y0c, x1, y1 = bbox
    x0 = max(0, x0 - 1); y0c = max(0, y0c - 1); x1 = min(im.width, x1 + 1); y1 = min(im.height, y1 + 1)
    return im.crop((x0, y0c, x1, y1)), float(CANVAS_R - x0), float(CANVAS_TOP - y0c)


# Set True (e.g. via --no-decals) to skip face decals for before-images / identity checks.
SKIP_FACE_DECALS = False


def _head_xy(char_id: str, pose: dict, k: int):
    """Project the character's head_anchor through the body matrix onto the fixed canvas."""
    if SKIP_FACE_DECALS:
        return None
    cfg = face_decals.load(char_id)
    if not cfg:
        return None
    rig = _rig(char_id)
    M = rig.transforms(pose, k)[1]
    a = cfg["head_anchor"]
    w = M @ np.array([float(a[0]), float(a[1]), float(a[2]), 1.0])
    return float(w[0] + CANVAS_R), float(w[1] - w[2] + CANVAS_TOP)


def _job(args):
    char_id, anim, fi, k, pose, hide, skip_decals = args
    im, _ax, _ay = render_frame(char_id, pose, k, hide, crop=False)
    if not skip_decals:
        im = face_decals.apply(char_id, im, _head_xy(char_id, pose, k), k)
    return anim, fi, k, im


def _save_group(char_id: str, anim: str, k: int, frames: dict[int, Image.Image], anchors: dict, fw: float, fh: float, disp: float) -> None:
    """One (anim, facing) shares a single crop so the AnimatedSprite2D offset (set once per
    anim/facing switch in voxel_sprite.gd) is valid for every frame."""
    boxes = [im.getbbox() for im in frames.values() if im.getbbox()]
    x0 = max(0, min(b[0] for b in boxes) - 1)
    y0 = max(0, min(b[1] for b in boxes) - 1)
    any_im = next(iter(frames.values()))
    x1 = min(any_im.width, max(b[2] for b in boxes) + 1)
    y1 = min(any_im.height, max(b[3] for b in boxes) + 1)
    if x0 == 0 or y0 == 0 or x1 == any_im.width or y1 == any_im.height:
        print(f"  WARNING {char_id} {anim} k{k}: touches the fixed canvas edge (possible clipping)", flush=True)
    for fi, im in frames.items():
        name = f"{char_id}_{anim}_{k}_{fi}"
        im.crop((x0, y0, x1, y1)).save(OUT / f"{name}.png", optimize=True)
        anchors[name] = {"ax": float(CANVAS_R - x0), "ay": float(CANVAS_TOP - y0),
                         "fw": fw, "fh": fh, "hires": True, "disp": disp}


def bake(char_id: str, jobs: int = 4, only: set[str] | None = None) -> None:
    import voxel_character_anims as vca
    rig = _rig(char_id)
    cfg = rig.cfg
    disp = rig.disp
    X, Y, _Z = rig.grid.shape
    hide_in = set(cfg.get("props_hidden_in", []))
    work = []
    for anim, spec in vca.ANIMS.items():
        if "player" not in vca._chars_for(spec) and "player_alt3" not in vca._chars_for(spec):
            continue
        frames = POSES[anim]
        assert len(frames) == len(spec["frames"]), f"{anim}: {len(frames)} poses vs ANIMS {len(spec['frames'])}"
        if only and anim not in only:
            continue
        for fi, pose in enumerate(frames):
            for k in range(FACINGS):
                work.append((char_id, anim, fi, k, pose, anim in hide_in, SKIP_FACE_DECALS))
    print(f"{char_id}: {len(work)} frames, disp={disp}", flush=True)
    anchors_path = OUT / "anchors.json"
    anchors = json.loads(anchors_path.read_text(encoding="utf-8"))
    fw = round(X * disp, 2)
    fh = round(Y * disp, 2)
    groups: dict[tuple[str, int], dict[int, Image.Image]] = {}
    need = {}
    for _cid, anim, fi, k, _pose, _hide, _skip in work:
        need[(anim, k)] = need.get((anim, k), 0) + 1
    done = 0
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        for anim, fi, k, im in ex.map(_job, work, chunksize=4):
            groups.setdefault((anim, k), {})[fi] = im
            if len(groups[(anim, k)]) == need[(anim, k)]:
                _save_group(char_id, anim, k, groups.pop((anim, k)), anchors, fw, fh, disp)
            done += 1
            if done % 64 == 0:
                print(f"  {done}/{len(work)}", flush=True)
    # statics {id}_{k} = idle frame 0
    for k in range(FACINGS):
        src = OUT / f"{char_id}_idle_{k}_0.png"
        if src.exists():
            (OUT / f"{char_id}_{k}.png").write_bytes(src.read_bytes())
            anchors[f"{char_id}_{k}"] = dict(anchors[f"{char_id}_idle_{k}_0"])
    anchors_path.write_text(json.dumps(anchors, indent=2) + "\n", encoding="utf-8")
    man_path = OUT / "anim_manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    ch = {}
    for anim, spec in vca.ANIMS.items():
        if anim in POSES and ("player" in vca._chars_for(spec)):
            ch[anim] = {"frames": len(spec["frames"]), "fps": int(spec["fps"]), "source": "rig_vox"}
    man.setdefault("characters", {})[char_id] = ch
    man.setdefault("sources", {})[char_id] = "rig_vox"
    man_path.write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    print(f"{char_id}: wrote {done} anim frames + {FACINGS} statics; manifest anims={len(ch)}")


def preview_parts(char_id: str, out: Path) -> None:
    """Debug: front view coloured by part label (for checking the cut)."""
    rig = _rig(char_id)
    cols = np.array([(0, 0, 0), (200, 200, 200), (230, 80, 80), (80, 120, 230), (240, 190, 60), (90, 200, 120), (200, 90, 220)], float)
    saved = rig.pal
    g = rig.grid
    rig.pal = cols
    rig.grid = rig.labels.astype(np.int16)
    ims = [render_frame(char_id, {}, k)[0] for k in (0, 2, 4, 8)]
    rig.pal = saved
    rig.grid = g
    W = sum(i.width for i in ims) + 10 * len(ims)
    H = max(i.height for i in ims)
    sheet = Image.new("RGBA", (W, H), (40, 40, 40, 255))
    x = 0
    for i in ims:
        sheet.alpha_composite(i, (x, H - i.height)); x += i.width + 10
    sheet = sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST)
    sheet.save(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*", default=RIG_IDS)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", default="")
    ap.add_argument("--parts", default="", help="write a part-label debug PNG to this path and exit")
    ap.add_argument("--no-decals", action="store_true",
                    help="bake without face decals / touch-up (identity / before-image)")
    a = ap.parse_args()
    global SKIP_FACE_DECALS
    SKIP_FACE_DECALS = bool(a.no_decals)
    if a.parts:
        preview_parts(a.ids[0], Path(a.parts))
        return
    only = {s for s in a.only.split(",") if s} or None
    for cid in a.ids:
        bake(cid, a.jobs, only)


if __name__ == "__main__":
    main()
