"""Character config: NUL (the cream service robot, elite staff 5) - VOX art test.

A boxy, hairless character: the pipeline's hair stages are idle (no class-1 pixels), the whole head front is the authored face map
(cream shades, visor band, eyes, blush, mouth), garments / limbs are flat materials (cream, mint, apron blue) labelled from the
sheet's FRONT / BACK cells.  The sheet SIDE view is a ~50 deg turned 3/4 view (the face is visible), so it is NOT used as a
silhouette: a synthetic depth profile (PROFILE) replaces it in the hull (see GRID_NOTES)."""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'clerk_nul', ''
SHEET = sheet_path('5_nul_apose.jpg')

GRID_NOTES = """sheet 1152 x 864 (smooth shaded bevelled blocks, no pixel lattice).  Pitch measured by FFT on the head / body: 4.86 - 4.93 px (every region);
figure: antenna top y 51 .. sole y 488 = 437 px.  437 / 4.88 = 89.5 cells -> H = 90 (a multiple of 3 for the pipeline's cube snap) = 4.856 px per cell.
W = 60: the arms reach +-138 px = +-28.4 cells; D = 36: no true side view exists (the SIDE sheet is turned ~50 deg), the head is modelled as
37 x 31 x 30 cells (width from the FRONT view: 36.8 cells; depth ~ 0.85 x width from the TOP view), the torso 24 deep (y 5..29, centre 17), the arms 13 deep (y 11..23, centred on the torso), the
feet 22 long centred under the torso at y 6..27 (PROFILE below; earlier y 0..21 sat too far forward)."""
S = 437.0 / 90.0
GRID = (60, 36, 90)
W, D, H = GRID
CXV = 30.0
CX = 30
MIRROR_SUM = 59
FRONT = dict(cx=224.0, ground=488.0)
BACK = dict(cx=584.5, ground=488.0)
SIDE = dict(front=860.0, yoff=0.0, ground=488.0)
PROFILE = [(0, 9, 6, 28), (9, 17, 8, 26), (17, 58, 5, 30), (58, 88, 2, 34)]      # (z0, z1, y0, y1) synthetic depth per height band; legs/feet centred on the torso (mid y ~ 17.5), not shifted forward
HEAD_Z = 58
TORSO_Z = (17, 58)
SLEEVE = dict(half=40.0, y0=0, y1=35, cuff_y=(11, 23), hand_y=(11, 23))      # arms are hand-built blocks (cuffs_hands), the hull has none
BUN = None
PIN = None
YF = 2
CHEEK_BACK = 0
SMOOTH = 0.6
HEAD_ROUND = (8.0, 8.0, 8.0, 8.0)
ROUND_P = (6.0, 6.0)
FACE_HALF = 18
FACE_X = (12, 47)
FACE_X0 = 12
FACE_ZR = (58, 87)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]
PROP_ZONE = None
BOW = None
CROWN = dict(cz=83.0, p=6.0)
BANG_Y = ((999, 2),)
FOREHEAD_Z = 999
NECK_OFF = 0
COLLAR_DEPTH = 2
CHIN_CLEAR_TOP = 52
BANG_CLEAR_Y = 0
EARS = dict(z=(0, 0), y=(14, 24))
PROTECT = []
COMPARE = dict(x=(4, 56), z=(54, 90), y=(0, 36))
HEAD_CUT_Z = 58
TITLE_ZH = '努爾 NUL'
SHEET_CROP = (60, 40, 1090, 500)
SANITIZE = dict(soft_z=(0, 0), side_zone=(200, 200, 0), wood_z0=999)
HAIR_SNAP_Z0 = 58
HAIR_FINAL_Z0 = 58
HAIR_K = 3
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'e'
SOFT_CH = 'P'
NECK_SAMPLE = False
_LIFT = 1.03
FEATURE_CH = 'VgEFefPMh'
JAW_Y = {}
NECK_HALF = 4
RIM_LOCK_ROWS = ()
COMPARE_CROPS = {'front': (60, 35, 390, 500), 'back': (430, 35, 760, 500), 'left': (840, 35, 1100, 500)}
COMPARE_NOTE = ''


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); sat = a.max(-1) - a.min(-1)
    bg = np.array([221., 219., 222.])
    mask = (np.abs(a - bg).sum(-1) > 30) & ((sat > 8) | (lum < 170))          # cream (sat >= 14) vs the grey floor shadow (sat <= 5)
    mask[:45] = False; mask[505:] = False                                     # TOP view and labels are not used
    mask = nd.binary_closing(mask, np.ones((3, 3)), iterations=2)
    mask = nd.binary_fill_holes(mask)
    mask = nd.binary_opening(mask, np.ones((3, 3)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (r >= b + 5) & (r >= g - 3) & (lum > 140)] = 4                    # cream
    c[mask & (g > r + 6) & (g >= b - 8)] = 5                                   # mint
    c[mask & (b > r + 22)] = 7                                                 # apron blue / cyan
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    m[:63, :] = False                                                     # antenna nub: built by hand
    m[90:212, :136] = False; m[90:212, 314:420] = False                   # ear pods: built by hand (front)
    m[90:212, 430:497] = False; m[90:212, 671:760] = False                # (back)
    ya = int(round(FRONT['ground'] - 57 * S)); yb = int(round(FRONT['ground'] - 21 * S))
    for cxp in (FRONT['cx'], BACK['cx']):                                  # arms: hand-built solid blocks, not part of the hull
        m[ya:yb, max(0, int(round(cxp - 17.7 * S)) - 150):int(round(cxp - 17.7 * S))] = False
        m[ya:yb, int(round(cxp + 17.7 * S)):int(round(cxp + 17.7 * S)) + 150] = False
    gy = int(round(FRONT['ground'] - 17 * S))                              # legs are parted by a 5-cell gap (sheet: 26 px)
    for cxp in (FRONT['cx'], BACK['cx']):
        m[gy:489, int(round(cxp - 2.7 * S)):int(round(cxp + 2.7 * S))] = False
        m[gy:489, int(cxp - 200):int(round(cxp - 16.6 * S))] = False; m[gy:489, int(round(cxp + 16.6 * S)):int(cxp + 200)] = False      # legs only (floor shadow)
    m[489:, :] = False
    m[:, 840:1110] = False                                                # SIDE: replaced by the synthetic depth profile
    for z0, z1, y0, y1 in PROFILE:
        xa = int(round(SIDE['front'] + y0 * S)); xb = int(round(SIDE['front'] + y1 * S))
        ya = int(round(SIDE['ground'] - z1 * S)); yb = int(round(SIDE['ground'] - z0 * S))
        m[ya:yb, xa:xb] = True
    return m


FACE_COL = {
    's': (233, 223, 211), 'w': (243, 237, 229), 't': (221, 210, 198), 'u': (205, 194, 182),
    'V': (250, 255, 253), 'v': (170, 203, 180), 'g': (222, 250, 236), 'y': (211, 216, 198),
    'E': (204, 252, 253), 'e': (77, 125, 135), 'f': (100, 150, 162), 'F': (153, 222, 227),
    'P': (240, 180, 181), 'M': (213, 255, 255), 'h': (190, 224, 220),
}
FACE_COL = {k_: tuple(int(round(min(255, v / _LIFT))) for v in c) for k_, c in FACE_COL.items()}
HAIR_C = (150, 140, 130)
SKIN = FACE_COL['s']
FACE_MAP = {
    87: "...wwwwwwwwwwwwwwwwwwwwwwwwssuuuuuuu",
    86: "..wwwwwwwwwwwwwwwwwwwwwwwwwwwswwsuu.",
    85: ".wwwwwwwwwwwwwwwwwwwwwwwwwwwwswwtuu.",
    84: "wwwwtttttttttttttttttttttttttutttuuu",
    83: "wwwttttttttttttttttttttttttttutttuuu",
    82: "sstttttttttttttttttttttttttttutttuuu",
    81: "sstttttttttttttttttttttttttttutttuuu",
    80: "sstttttttttttttttttttttttttttutttuuu",
    79: "sstttttttttttttttttttttttttttutttuuu",
    78: "sstttttttttttttttttttttttttttutttuuu",
    77: "yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy",
    76: "vvvgVVVVVVVVVVVVVVVVVVVVVVVVVVVgvvvv",
    75: "vvvgVVVVVVVVVVVVVVVVVVVVVVVVVVVgvvvv",
    74: "sssttssssssssssssssssssssssssttttuuu",
    73: "sstttttttttttttttttttttttttttttttuuu",
    72: "sstttttttttttttttttttttttttttttttuuu",
    71: "sstttttttttttttttttttttttttttttttuuu",
    70: "sstttttttttttttttttttttttttttttttuuu",
    69: "sstttttttttttttttttttttttttttttttuuu",
    68: "ssttttteeeefttttttttttttfeeeettttuuu",
    67: "ssttttufEEEfttttttttttttfEEEfttttuuu",
    66: "ssttttufEEEfttttttttttttfEEEfttttuuu",
    65: "ssttttufEEEfttttttttttttfEEEfttttuuu",
    64: "ssttttufFFFfttttttttttttfFFFfttttuuu",
    63: "ssttttuutttttttttttttttttttuuuuutuuu",
    62: "sstPPPPPtttttttttttutttttttuPPPPPuuu",
    61: "sstPPPPPttttttthMMMMhttttttuPPPPPuuu",
    60: "sstPPPPPtttttttttttttttttttuPPPPPuuu",
    59: "ssttttttttttttttttttttttttttuuuutuuu",
    58: "uutttttttttttttttttttttttttttttttuuu",
}
SIDE_Y0 = 0
SIDE_MAP = {z: '.' for z in range(58, 88)}


def _raw():
    from PIL import Image
    return np.asarray(Image.open(SHEET).convert('RGB')).astype(float)


ARM_LAB = np.zeros(GRID, np.uint8)             # 1 cream, 2 mint (hand-built arm blocks)
ARM_SEG = [(23, 27, 28.2, 1), (28, 29, 27.8, 2), (30, 37, 26.4, 1), (38, 40, 25.0, 2), (41, 47, 22.6, 1), (48, 54, 20.4, 1)]
ARM_Y = (11, 23)                                # 13 deep, centred on the torso (y 5..29)


def cuffs_hands(P, occ, Fc):
    """arms = stacked axis-aligned blocks (the sheet's arms are blocky, with mint bands at wrist and elbow): hand, wrist band, forearm,
    elbow band, upper arm low / high, each 9 cells wide with the outer edge from the FRONT silhouette (the slant becomes one step per
    block, hidden at the bands).  1-cell chamfer on the vertical edges, the top rim and the bottom rim."""
    ARM_LAB[:] = 0
    zt = max(sg[1] for sg in ARM_SEG); zb = min(sg[0] for sg in ARM_SEG)
    for z0, z1, ax_out, mat in ARM_SEG:
        xh = int(round(CXV + ax_out)) - 1
        xl = xh - 8
        for side in (1, -1):
            xs = range(xl, xh + 1) if side > 0 else range(MIRROR_SUM - xh, MIRROR_SUM - xl + 1)
            x_out = xh if side > 0 else MIRROR_SUM - xh
            for x in xs:
                for y in range(ARM_Y[0], ARM_Y[1] + 1):
                    for z in range(z0, z1 + 1):
                        ex = (x == x_out) + (x == (xl if side > 0 else MIRROR_SUM - xl))
                        ey = y in ARM_Y
                        ez = (z == zt) or (z == zb)
                        if (ex and ey) or (ez and (ex or ey)):
                            continue
                        occ[x, y, z] = True
                        ARM_LAB[x, y, z] = mat
    return occ, np.zeros((W, H), bool), np.zeros((W, H), bool)


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    ref = _raw()
    bg = np.array((221., 219., 222.))
    pad = np.pad(occ, 1)
    fe = ~pad[1:-1, :-2, 1:-1]; be = ~pad[1:-1, 2:, 1:-1]
    xe = ~pad[2:, 1:-1, 1:-1]; xm = ~pad[:-2, 1:-1, 1:-1]
    h = S * 0.3

    def med(fn, u, v):
        cx, cy = fn(u, v)
        return np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
    for x in range(W):
        for z in range(0, HEAD_Z):
            for y in np.nonzero(occ[x, :, z])[0]:
                if fe[x, y, z]:
                    col[x, y, z] = med(P.B.px_front, x, z)
                elif be[x, y, z]:
                    col[x, y, z] = med(P.B.px_back, x, z)


def props(P, occ, col):
    flatten(P, occ, col)



MAT = {}
CREAM_C = np.array((229., 219., 207.)); MINT_C = np.array((162., 196., 176.)); BLUE_C = np.array((139., 175., 207.))


def _detail_map(P, px_fn):
    """2-D map (x, z) of apron DETAIL cells (strap, badge, icons): inside the apron panel, cells that are clearly not apron blue."""
    ref = _raw(); h = S * 0.3
    det = np.zeros((W, H), bool)
    for x in range(W):
        if abs(x + 0.5 - CXV) >= 17.2:
            continue
        for z in range(18, 54):
            cx, cy = px_fn(x, z)
            r, g, b = np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
            det[x, z] = b < r + 25
    return nd.binary_opening(det, np.ones((2, 2))) | (nd.binary_dilation(det) & det)


def flatten(P, occ, col):
    """flat-shaded materials by ZONE (the sheet is a clean 3-material robot): cream (head, neck, limbs), mint (soles, knee bands, wrist /
    elbow bands, visor ends and side band, back seam, nub), apron blue (z 17..53 inside the torso).  One base each, scaled by the face
    shown (front 1.0, top 1.08, +X 1.06, -X 0.86, back 0.84, bottom 0.74).  Apron DETAIL (straps, icons) keeps the per-cell sampling."""
    pad = np.pad(occ, 1)
    fe = occ & ~pad[1:-1, :-2, 1:-1]; be = occ & ~pad[1:-1, 2:, 1:-1]
    xe = occ & ~pad[2:, 1:-1, 1:-1]; xm = occ & ~pad[:-2, 1:-1, 1:-1]
    te = occ & ~pad[1:-1, 1:-1, 2:]; bt = occ & ~pad[1:-1, 1:-1, :-2]
    expo = (fe | be | xe | xm | te | bt) & ~P.RESERVED
    X, Y, Z = np.meshgrid(np.arange(W), np.arange(D), np.arange(H), indexing='ij')
    ax = np.abs(X + 0.5 - CXV)
    lab = np.ones(occ.shape, int)                                               # cream
    leg = (Z < 17) & (ax < 17.7)
    lab[leg & ((Z < 4) | ((Z >= 12) & (Z < 14)))] = 2                         # soles + knee bands
    lab[(Z >= 17) & (Z < 54) & (ax < 17.7)] = 3                               # apron
    lab[ARM_LAB == 2] = 2
    lab[(ARM_LAB == 1)] = 1
    # shoulder cap: mint patch on the outer 3 columns of the upper arm (z 47..53)
    outer = np.zeros(occ.shape, bool)
    for z0, z1, ax_out, mat in ARM_SEG[-1:]:
        pass
    lab[(ARM_LAB == 1) & (Z >= 47) & (Z <= 53) & (ax >= 17.5)] = 2
    head = Z >= HEAD_Z
    lab[head & ((Z == 75) | (Z == 76)) & (xe | xm) & (Y <= 20)] = 2          # visor band wraps the head's front / side
    lab[head & (Z == 62) & be] = 2                                             # back seam
    det = np.zeros(occ.shape, bool)
    for fn, sel in ((P.B.px_front, ~be), (P.B.px_back, be)):
        dm = _detail_map(P, fn)
        det |= np.repeat(dm[:, None, :], D, 1) & sel
    det &= (lab == 3) & (fe | be)                                              # lateral faces of the apron stay flat blue
    kinds = [(fe, 1.0), (te, 1.08), (xe, 1.06), (xm, 0.86), (be, 0.84), (bt, 0.74)]
    MAT['cream'], MAT['mint'], MAT['blue'] = CREAM_C, MINT_C, BLUE_C
    for k, base in ((1, CREAM_C), (2, MINT_C), (3, BLUE_C)):
        M = (lab == k) & expo & ~det
        done = np.zeros(occ.shape, bool)
        for fm, f in kinds:
            sel = M & fm & ~done
            col[sel] = np.clip(base * f, 0, 255)
            done |= fm
        print('  flat', k, int(M.sum()))


def _put(P, occ, col, cls, x, y, z, c):
    if 0 <= x < W and 0 <= y < D and 0 <= z < H:
        occ[x, y, z] = True; col[x, y, z] = c; cls[x, y, z] = 4
        P.RESERVED[x, y, z] = False


def _box(P, occ, col, cls, x0, x1, y0, y1, z0, z1, base, chamfer=True):
    """flat-shaded box (x0..x1, y0..y1, z0..z1 inclusive); voxels of the 8 corners / 12 edges are dropped when chamfer."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                edges = (x in (x0, x1)) + (y in (y0, y1)) + (z in (z0, z1))
                if chamfer and edges >= 3:
                    continue
                f = 1.0
                if z == z1: f = 1.08
                elif z == z0: f = 0.74
                elif y == y1: f = 0.84
                elif x == x1: f = 1.06
                elif x == x0: f = 0.86
                _put(P, occ, col, cls, x, y, z, np.clip(np.array(base, float) * f, 0, 255))


def late_props(P, occ, col, cls):
    cream = MAT.get('cream', np.array(FACE_COL['s'], float)); mint = MAT.get('mint', np.array(FACE_COL['v'], float)); blue = MAT.get('blue', np.array((139, 175, 207.)) / _LIFT)
    _box(P, occ, col, cls, 41, 46, 22, 29, 87, 89, mint)                                     # antenna nub (mint block, +X, top-back of the head)
    _box(P, occ, col, cls, 10, 11, 14, 23, 65, 74, cream)                                    # ear pods
    _box(P, occ, col, cls, 48, 49, 14, 23, 65, 74, cream)
    # apron bow behind the waist: knot, two loops, two tails
    _box(P, occ, col, cls, 28, 31, 30, 32, 31, 36, blue * 1.04)
    _box(P, occ, col, cls, 22, 27, 30, 31, 32, 37, blue * 1.04)
    _box(P, occ, col, cls, 32, 37, 30, 31, 32, 37, blue * 1.04)
    _box(P, occ, col, cls, 26, 28, 30, 31, 24, 30, blue * 1.0, chamfer=False)
    _box(P, occ, col, cls, 31, 33, 30, 31, 24, 30, blue * 1.0, chamfer=False)
    # id badge: a card one voxel proud of the apron, per-cell front colours (QR pattern)
    ref = _raw(); h = S * 0.3
    for x in range(24, 34):
        for z in range(22, 34):
            cx, cy = P.B.px_front(x, z)
            c = np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
            ys = np.nonzero(occ[x, :, z])[0]
            if len(ys) and ys[0] > 1:
                _put(P, occ, col, cls, x, ys[0] - 1, z, c)
