"""Character config: clerk_base (一般店員基礎款).

Sheet: docs/concepts/elite-apose/9_clerk_apose.jpg.

Grid from the sheet face texel (eyes 23 px ≈ 6 voxels → 3.833) and
figure height cap-tip y=49 to ground line y=476: S = 427/111 = 3.847.
Canonical uncolored source for the four live role recolors
(see tools/voxkit/recolor_clerk_roles.py). Do not overwrite this file when
rebuilding role variants.

#195: smaller cap crown (z96-105 + button, inside the hair silhouette) and a
short crescent visor that hugs the crown front and tilts down at the tip, so
the 45-degree bake no longer shows the visor as an upright slab. The cap top
is now z106 (was z110); the grid stays 60x48x111.
"""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'clerk_base', ''
SHEET = sheet_path('9_clerk_apose.jpg')

# Cap tip y=49, ground line y=476, height 427 px. H=111 (37 hair cubes).
# Eye height 23 px ≈ 6 cells; 23/6=3.833, close to S=3.847.
S = 427.0 / 111.0
GRID = (60, 48, 111)             # 20 x 16 x 37 hair cubes
W, D, H = GRID
CXV = 30.0
CX = 30
MIRROR_SUM = 59
FRONT = dict(cx=220.0, ground=476.0)
BACK = dict(cx=575.0, ground=476.0)
SIDE = dict(front=844.16, yoff=6.0, ground=476.0)
HEAD_Z = 66
TORSO_Z = (32, 66)
SLEEVE = dict(half=16.0, y0=18, y1=34, cuff_y=(18, 34), hand_y=(18, 33))
BUN = None
PIN = None
YF = 12
CHEEK_BACK = 24
SMOOTH = 1.2
FACE_HALF = 14
FACE_X = (15, 44)
FACE_X0 = 15
FACE_ZR = (68, 90)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0),
         ('right', -90, 0), ('three_quarter', -35, 20)]
PROP_ZONE = dict(y_max=15, z=(50, 56))  # nametag on the left chest; rebuilt by hand
BOW = None
CROWN = dict(cz=90.0, p=2.4)
BANG_Y = ((90, 9), (86, 10), (83, 11))
FOREHEAD_Z = 90
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 68
BANG_CLEAR_Y = 9
EARS = dict(z=(0, 0), y=(24, 30))      # pipeline ears off (placed on hair sides)
PROFILE_EARS = dict(z=(72, 82), y=(24, 30))  # mid-depth, eye-to-mouth
PROTECT = []
COMPARE = dict(x=(14, 46), z=(64, 110), y=(0, 47))
HEAD_CUT_Z = 64
TITLE_ZH = '一般店員 Clerk'
SHEET_CROP = (60, 15, 1090, 520)
SANITIZE = dict(soft_z=(70, 88), side_zone=(70, 90, 30), wood_z0=200)
HAIR_SNAP_Z0 = 66
HAIR_FINAL_Z0 = 66
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'BbLIHhi'
SOFT_CH = 'PpMm'
FEATURE_CH = 'BbLWIHpPMm'
RIM_LOCK_ROWS = ()
JAW_Y = {}
NECK_HALF = 4
COMPARE_CROPS = {'front': (95, 15, 350, 500), 'back': (450, 15, 710, 500),
                 'left': (800, 15, 1040, 500)}
COMPARE_NOTE = '一般店員基礎款（鈷藍 polo 制服＋棒球帽）；現役崗位變體只改 polo／帽色，不加拖把／徽章／圍裙。'

# Flat garment colours from sheet medians (no baked lighting).
POLO_C = (35, 73, 157)
KHAKI_C = (197, 174, 144)
WHITE_C = (236, 232, 228)
SHOE_C = (236, 234, 232)
SOLE_C = (196, 190, 186)
CAP_C = (36, 78, 168)
CAP_DK = (28, 62, 140)
LOGO_C = (236, 232, 228)
HOLE_C = (22, 22, 24)

FACE_COL = {
    's': (228, 186, 156), 't': (196, 160, 134), 'u': (166, 136, 114),
    'B': (48, 24, 14), 'b': (90, 50, 36), 'L': (40, 22, 14),
    'W': (235, 230, 225), 'I': (42, 24, 16), 'i': (70, 40, 26),
    'H': (235, 230, 225), 'h': (130, 110, 100),
    'P': (235, 160, 144), 'p': (234, 175, 155),
    'M': (140, 78, 58), 'm': (180, 120, 100),
    'N': (214, 170, 140), 'c': (220, 210, 205),
    'g': (202, 185, 175),
    'e': (105, 70, 50),
    # Smile (sheet medians) and soft upturned corners (stay <= 10.3 front diff).
    'A': (132, 81, 59), 'C': (120, 70, 46), 'D': (115, 62, 40),
    'F': (121, 68, 46), 'G': (120, 74, 49), 'q': (192, 155, 128),
}
HAIR_C = (64, 38, 25)
SKIN = FACE_COL['s']

# 30 columns, x=15..44. Eyes x 21-23 / 36-38 (mirror), z 76-81, highlight z 80.
# Blush z 73-75; smile z 72 centre. Bangs are hair 'k' down to z 83-86.
FACE_MAP = {
    92: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    91: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    90: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    89: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    88: "kkkkkkkkkkkkkkkkkkkkkkhhkkkkkk",
    87: "kkkkkkkkkkkkkkkkkkkkkhhhkkkkkk",
    86: "kkkkkkkkkkkkkkkkkkkhmmmkkkkkkk",
    85: "kkkkkkkkkmmkkkkkhmmukkkkkkkkkk",
    84: "kkkkkkkkkttmkkkkmtttkkkkkkkkkk",
    83: "kkkkmuutNNNtkkkkutNNNttumhkkkk",
    82: "kkmuttNNNsNNtmmuNNppNNNNttumkk",
    81: "kktNNNIIIssssNNNssssIIIssNNtkk",
    80: "kktpssIWIussssssssssWIIsssNNkk",
    79: "sspsssIIIussssssssssIIIssssNus",
    78: "ssssssIIIsssssssssssIIIsssssst",
    77: "ssssssIIIsssssssssssIIIsssssss",
    76: "ssssssIIIsssssssssssIIIsssssss",
    75: "sspppppssssssssssssssssPPPPsss",
    74: "ssPPPPpssssssssssssssssPPPPpss",
    73: "ssPPPPpsssssqsssqssssssPPPPpss",  # soft corners up (sheet crescent)
    72: "ssPPPPpsssssACDFGssssssPPPPpss",  # sheet-accurate 5-wide smile, darker centre
    71: "ssssssssssssssssssssssssssssss",
    70: "ssssssssssssssssssssssssssssss",
    69: "ssssssssssssssssssssssssssssss",
    68: "ssssssssssssssssssssssssssssss",
}

SIDE_Y0 = 12
SIDE_MAP = {           # skin / shade / hair only — no eyes, brows or blush
    # y:      222222222222222     (SIDE_Y0=12 .. 26). Cheek skin through y=23; ear at 24-29.
    #         234567890123456
    92: "kkkkkkkkkkkkkkk",
    91: "kkkkkkkkkkkkkkk",
    90: "kkkkkkkkkkkkkkk",
    89: "kkkkkkkkkkkkkkk",
    88: "sskkkkkkkkkkkkk",
    87: "ssskkkkkkkkkkkk",
    86: "sssskkkkkkkkkkk",
    85: "ssssskkkkkkkkkk",
    84: "ssssskkkkkkkkkk",
    83: "sssssskkkkkkkkk",
    82: "sssssskkkkkkkkk",
    81: "ssssssskkkkkkkk",
    80: "sssssssskkkkkkk",
    79: "ssssssssskkkkkk",
    78: "sssssssssskkkkk",
    77: "ssssssssssskkkk",
    76: "sssssssssssskkk",
    75: "sssssssssssskkk",
    74: "sssssssssssskkk",
    73: "sssssssssssskkk",
    72: "sssssssssssskkk",
    71: "ssssssssssssskk",
    70: "ssssssssssssssk",
    69: "sssssssssssssss",
    68: "sssssssssssssst",
}


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1)
    bg = np.array([224., 222., 224.])
    d_bg = np.abs(a - bg).sum(-1)
    mask = d_bg > 28
    # white collar / cuffs / shoes / logo / nametag sit close to the grey bg
    white = (lum > 200) & ((mx - mn) < 40) & (d_bg > 8)
    mask = mask | white
    # drop thin horizontal guide lines
    mask = nd.binary_opening(mask, structure=np.ones((3, 1)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (lum < 95) & (r > b + 8) & (r < 150)] = 1                 # chestnut hair
    c[mask & (r > 180) & (g > 140) & (r - b >= 30) & (r - g > 8)] = 4   # skin
    c[mask & (r > 200) & (g > 140) & (g < 190) & (r - g > 25)] = 7      # blush
    c[mask & (b > r + 20) & (b > 90) & (r < 140)] = 5                   # cobalt polo / cap
    c[mask & (r > 160) & (g > 140) & (r - b > 25) & (r < 230)
      & (b < 170) & (np.abs(r.astype(float) - g) < 45)] = 3            # khaki
    c[mask & (lum > 195) & ((mx - mn) < 40)] = 2                        # white trim
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    m[41:43, :] = False
    m[242:244, :] = False
    m[476:478, :] = False
    m[500:, :] = False
    return nd.binary_opening(m, structure=np.ones((3, 3)))


LIGHT = 1.0


def _fill_box(occ, x0, x1, y0, y1, z0, z1, round_corners=False):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(D - 1, int(y1))
    z0, z1 = max(0, int(z0)), min(H - 1, int(z1))
    if x1 < x0 or y1 < y0 or z1 < z0:
        return
    occ[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = True
    if round_corners:
        for z in range(z0, z1 + 1):
            occ[x0, y0, z] = occ[x0, y1, z] = occ[x1, y0, z] = occ[x1, y1, z] = False


def cuffs_hands(P, occ, Fc):
    """Rebuild the body as solid z-band volumes: white collar, cuffs, nametag
    and shoes sit too close to the grey sheet background to stay in the hull.
    A-pose arms are built by hand and clamped to sleeve depth."""
    occ[:, :, 0:HEAD_Z] = False

    # polo z 32-64, up to the neck so the sleeves stay attached under the hair.
    # Mid-torso ~30 voxels (x=15-44), matching the sheet; shoulders widen to
    # about x=9-50 so the short sleeves sit on the body, not in a gap.
    for z in range(32, 65):
        extra = 0 if z < 50 else int(round((z - 50) / 14.0 * 6.0))
        _fill_box(occ, 15 - extra, 44 + extra, 16, 36, z, z, True)
    # small polo collar at the front only (not a wide white bib)
    _fill_box(occ, 24, 35, 16, 20, 62, 64, True)
    # thin collar edge at the back of the neck (narrower than v1)
    _fill_box(occ, 27, 32, 28, 30, 63, 63, True)
    # neck z 65, slimmer than the shoulders
    _fill_box(occ, 22, 37, 18, 32, 65, 65, True)

    # two separate legs (leave a gap — not a skirt) + a short crotch bridge
    # outer span ~30-31 to match the sheet (was 24)
    _fill_box(occ, 18, 41, 20, 32, 28, 31, True)
    for x0, x1 in ((15, 27), (32, 44)):
        _fill_box(occ, x0, x1, 16, 35, 7, 31, True)
        # sneaker upper z 2-6, stepped toe toward the front (smaller y)
        _fill_box(occ, x0, x1, 18, 35, 3, 6, True)
        _fill_box(occ, x0, x1, 16, 18, 5, 6, True)
        _fill_box(occ, x0, x1, 15, 18, 4, 4, True)
        _fill_box(occ, x0, x1, 14, 18, 3, 3, True)
        _fill_box(occ, x0, x1, 13, 18, 2, 2, True)
        _fill_box(occ, x0 - 1, x1 + 1, 14, 37, 0, 1, True)

    def _chamfer(x0, x1, y0, y1, z, deep=1):
        for d in range(deep):
            for xx, yy in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
                if 0 <= xx < W and 0 <= yy < D:
                    for i in range(d + 1):
                        xi = xx + (1 if xx == x0 else -1) * (d - i)
                        yi = yy + (1 if yy == y0 else -1) * i
                        if 0 <= xi < W and 0 <= yi < D:
                            occ[xi, yi, z] = False

    def _arm(sign):
        for z in range(28, 66):
            t = np.clip((64 - z) / 32.0, 0.0, 1.15)
            if sign < 0:
                xc = 11.0 + (3.5 - 11.0) * t
            else:
                xc = 48.0 + (55.5 - 48.0) * t
            if z >= 52:          # blue short sleeve, attached at the shoulder
                half, y0, y1, ch = 6.5, 18, 34, 1
            elif z >= 48:        # white cuff stripe at the sleeve hem
                half, y0, y1, ch = 5.6, 18, 34, 1
            elif z >= 38:        # skin forearm
                half, y0, y1, ch = 4.0, 18, 33, 1
            elif z >= 32:        # hand
                half, y0, y1, ch = 4.2, 18, 33, 1
            else:
                half, y0, y1, ch = 3.4, 18, 32, 1
            x0, x1 = int(round(xc - half)), int(round(xc + half))
            _fill_box(occ, x0, x1, y0, y1, z, z, False)
            _chamfer(max(0, x0), min(W - 1, x1), y0, y1, z, ch)

    _arm(-1)
    _arm(1)
    return occ, np.zeros((W, H), bool), np.zeros((W, H), bool)


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    return


def _face_scale(occ):
    pad = np.pad(occ, 1)
    fe = occ & ~pad[1:-1, :-2, 1:-1]; be = occ & ~pad[1:-1, 2:, 1:-1]
    xe = occ & ~pad[2:, 1:-1, 1:-1]; xm = occ & ~pad[:-2, 1:-1, 1:-1]
    te = occ & ~pad[1:-1, 1:-1, 2:]; bt = occ & ~pad[1:-1, 1:-1, :-2]
    scale = np.ones(occ.shape)
    scale[te] = 1.08; scale[fe] = 1.00; scale[xe] = 1.05
    scale[xm] = 0.88; scale[be] = 0.84; scale[bt] = 0.74
    return scale, fe | be | xe | xm | te | bt


def flatten(occ, col):
    """Force flat z-band materials. Arms are identified by |dx| and z."""
    Z = np.arange(occ.shape[2])[None, None, :]
    X = np.arange(occ.shape[0])[:, None, None]
    ax = np.abs(X + 0.5 - CXV)
    scale, expo = _face_scale(occ)
    body = occ & (Z < HEAD_Z)
    polo = np.array(POLO_C, float)
    khaki = np.array(KHAKI_C, float)
    white = np.array(WHITE_C, float)
    shoes = np.array(SHOE_C, float)
    sole = np.array(SOLE_C, float)
    skin_c = np.array(SKIN, float)

    Y = np.arange(occ.shape[1])[None, :, None]
    soles = body & (Z <= 1)
    shoe = body & (Z >= 2) & (Z <= 6) & (ax < 18)
    pants = body & (Z >= 7) & (Z <= 31) & (ax < 18)
    # polo includes the shoulders / short sleeves up to the collar
    shirt = body & (Z >= 32) & (Z <= 64)
    collar = body & (Z >= 62) & (Z <= 64) & (ax < 6.5) & (Y >= 16) & (Y <= 20)
    collar_back = body & (Z == 63) & (ax < 3.5) & (Y >= 28) & (Y <= 30)
    neck = body & (Z >= 65) & (Z < HEAD_Z) & (ax < 9)
    # leftover arm / shoulder voxels at z=65 must stay polo, not hull-white
    shoulder_top = body & (Z == 65) & (ax >= 9)
    # arms only below the sleeve hem — shoulders stay polo
    arms = body & (ax >= 15.5) & (Z <= 51)
    arm_skin = arms & (Z <= 47)
    arm_cuff = arms & (Z >= 48) & (Z <= 51)
    arm_sleeve = np.zeros(occ.shape, bool)

    lab = np.full(occ.shape, -1, int)
    names = [polo, khaki, shoes, white, skin_c, sole]
    lab[shirt] = 0
    lab[pants] = 1
    lab[shoe] = 2
    lab[collar] = 3
    lab[collar_back] = 3
    lab[neck] = 4
    lab[shoulder_top] = 0
    lab[arm_skin] = 4
    lab[arm_sleeve] = 0
    lab[arm_cuff] = 3
    lab[soles] = 5
    # placket: a thin white strip down the polo centre
    placket = shirt & (Z >= 50) & (Z <= 64) & (ax < 2.2) & (Y >= 16) & (Y <= 19)
    lab[placket] = 3
    for i, base in enumerate(names):
        m = (lab == i) & expo
        if m.any():
            col[m] = np.clip(base * scale[m][..., None], 0, 255)
        m2 = (lab == i) & occ & ~expo
        if m2.any():
            col[m2] = base * 0.9


def _build_nametag(occ, col, cls):
    """Blank white name tag on the character's left chest (viewer's right)."""
    # x 34-39, z 52-54, on the front of the torso
    tag_c = np.array(WHITE_C, float)
    for z in range(52, 55):
        for x in range(34, 40):
            # find the front-most occupied y of the polo
            ys = np.nonzero(occ[x, :, z])[0]
            if len(ys) == 0:
                y = 16
                occ[x, y, z] = True
            else:
                y = int(ys.min())
                # sit on / just in front of the chest
                if y > 16:
                    y = max(15, y - 1)
                    occ[x, y, z] = True
            col[x, y, z] = tag_c
            cls[x, y, z] = 2


def props(P, occ, col):
    flatten(occ, col)
    # cls is not passed; colour from flatten is enough, nametag in late_props too
    # Build nametag here so it exists before hair work (it is on the torso).
    # Reconstruct a dummy cls from colours for the tag hook.
    cls = np.zeros(occ.shape, np.uint8)
    _build_nametag(occ, col, cls)


# Hair back envelope under the cap (from the SIDE sheet). Cap sits above z≈96.
_HAIR_YMAX = {
    # Flat mid-back (no bun). Just under the cap, fill out to the cap back
    # so the back view does not show a hole into the cap underside.
    # Sheet SIDE: face at y=12, hair back ~y=42-44, cap back ~y=47. No mid bun
    # (keep a smooth envelope; cap sits behind the hair, not in front of a ball).
    66: 37, 67: 39, 68: 40, 69: 41, 70: 42, 71: 42, 72: 43, 73: 43,
    74: 43, 75: 44, 76: 44, 77: 44, 78: 44, 79: 44, 80: 44, 81: 44,
    82: 44, 83: 44, 84: 44, 85: 44, 86: 44, 87: 44, 88: 44, 89: 44,
    90: 44, 91: 44, 92: 44, 93: 44, 94: 45, 95: 45,
}


def _hair_ymax(z):
    return _HAIR_YMAX.get(z, 20)


def _sculpt_round_back(occ, col, cls):
    """Rounded skull under the cap; do not touch z>=96 (the cap)."""
    hair_c = np.array(HAIR_C, float)
    for z in range(66, 96):
        ymax = _hair_ymax(z)
        lumz = col[:, :, z].mean(-1)
        sl = occ[:, :, z] & (lumz < 100) & (col[:, :, z, 0] > col[:, :, z, 2] + 5)
        if not sl.any():
            # also treat very dark as hair
            sl = occ[:, :, z] & (lumz < 90)
        if not sl.any():
            continue
        ys = np.nonzero(sl.any(0))[0]
        y_now = int(ys.max())
        if ymax + 1 < D:
            # do not cut cap-blue voxels
            # z<96: also drop leftover cap-blue, or it shows as a hole in the hair
            capish = occ[:, ymax + 1:, z] & (col[:, ymax + 1:, z, 2] > col[:, ymax + 1:, z, 0] + 20)
            drop = occ[:, ymax + 1:, z] if z < 96 else (occ[:, ymax + 1:, z] & ~capish)
            occ[:, ymax + 1:, z][drop] = False
            col[:, ymax + 1:, z][drop] = 0
        if y_now < ymax:
            x0 = x1 = None
            for yy in range(y_now, max(y_now - 3, 0) - 1, -1):
                xs = np.nonzero(sl[:, yy])[0]
                if len(xs):
                    x0, x1 = int(xs.min()), int(xs.max())
                    break
            if x0 is None:
                continue
            cx = 0.5 * (x0 + x1)
            half0 = 0.5 * (x1 - x0 + 1)
            span = max(1, ymax - y_now)
            for y in range(y_now + 1, ymax + 1):
                t = (y - y_now) / float(span)
                frac = np.sqrt(max(0.18, 1.0 - t * t))
                half = max(5.0, half0 * frac)
                xa = max(0, int(round(cx - half)))
                xb = min(W - 1, int(round(cx + half)))
                occ[xa:xb + 1, y, z] = True
                col[xa:xb + 1, y, z] = hair_c
                cls[xa:xb + 1, y, z] = 1
        y_tip = min(ymax, D - 1)
        y_taper0 = max(28, y_tip - 8)
        base_xs = None
        for yy in range(y_taper0, 27, -1):
            xs = np.nonzero((occ[:, yy, z]) & (col[:, yy, z].mean(-1) < 100)
                            & (col[:, yy, z, 0] > col[:, yy, z, 2] + 5))[0]
            if len(xs) >= 8:
                base_xs = (int(xs.min()), int(xs.max()))
                break
        if base_xs is None:
            continue
        cx = 0.5 * (base_xs[0] + base_xs[1])
        half_in = 0.5 * (base_xs[1] - base_xs[0] + 1)
        half_tip = max(5.0, min(8.0, half_in * 0.35))
        for y in range(y_taper0, y_tip + 1):
            t = (y - y_taper0) / float(max(1, y_tip - y_taper0))
            frac = np.sqrt(max(0.0, 1.0 - t * t))
            half = half_tip + (half_in - half_tip) * frac
            xa = max(0, int(round(cx - half)))
            xb = min(W - 1, int(round(cx + half)))
            if xa > 0:
                hair_l = occ[:xa, y, z] & (col[:xa, y, z].mean(-1) < 100) & (col[:xa, y, z, 0] > col[:xa, y, z, 2] + 5)
                occ[:xa, y, z][hair_l] = False
                col[:xa, y, z][hair_l] = 0
            if xb + 1 < W:
                hair_r = occ[xb + 1:, y, z] & (col[xb + 1:, y, z].mean(-1) < 100) & (col[xb + 1:, y, z, 0] > col[xb + 1:, y, z, 2] + 5)
                occ[xb + 1:, y, z][hair_r] = False
                col[xb + 1:, y, z][hair_r] = 0


def _fix_nape_white(occ, col, cls):
    """Nape above the collar may only be hair or skin, never shirt-white."""
    skin = np.array(SKIN, float)
    skin_t = np.array(FACE_COL['t'], float)
    hair_c = np.array(HAIR_C, float)
    lum = col.mean(-1)

    def is_pale(x, y, z):
        if not occ[x, y, z]:
            return False
        r, g, b = col[x, y, z]
        L = (r + g + b) / 3.0
        if L < 175:
            return False
        # skip skin (warm chroma) and the cap logo (reserved later)
        if max(r, g, b) - min(r, g, b) > 45 and r > g + 8:
            return False
        return True

    for z in range(64, 80):
        x0, x1 = (16, 45) if z >= 68 else (19, 42)
        for y in range(16, D):
            for x in range(x0, x1):
                if not is_pale(x, y, z):
                    continue
                n_hair = 0
                for dx, dy, dz in ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)):
                    xx, yy, zz = x + dx, y + dy, z + dz
                    if 0 <= xx < W and 0 <= yy < D and 0 <= zz < H and occ[xx, yy, zz]:
                        if lum[xx, yy, zz] < 90:
                            n_hair += 1
                if n_hair >= 2 or (z >= 72 and y >= 24):
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1
                else:
                    col[x, y, z] = skin_t if y >= 20 else skin
                    cls[x, y, z] = 4


def _build_cap(P, occ, col, cls):
    """Cobalt baseball cap: solid crown (no hair poking through), visor, button, logo, strap."""
    cap = np.array(CAP_C, float)
    cap_dk = np.array(CAP_DK, float)
    logo = np.array(LOGO_C, float)
    btn = np.array((200, 210, 230), float)
    hole = np.array(HOLE_C, float)

    def stamp(x, y, z, c, reserved=True):
        if 0 <= x < W and 0 <= y < D and 0 <= z < H:
            occ[x, y, z] = True
            col[x, y, z] = c
            cls[x, y, z] = 5
            if reserved:
                P.RESERVED[x, y, z] = True

    # Remove leftover hair / hull from the cap CROWN so nothing pokes through.
    # Visor lives at z=90-95 in front of the face (y<12); do not clear bangs.
    for z in range(96, H):
        occ[:, :, z] = False
        col[:, :, z] = 0
        cls[:, :, z] = 0
        P.RESERVED[:, :, z] = False
    occ[:, 0:12, 93:96] = False
    col[:, 0:12, 93:96] = 0

    # Crown (#195): smaller baseball-cap dome. The bake camera is a 45-degree
    # oblique (v = y - z), so every horizontal surface shows at full depth; the
    # old 13-layer crown over the full hair width (x8-50) and the 43-wide,
    # 12-deep visor read as a huge hat and an upright slab. The crown is now
    # 10 layers (z96-105, button z105-106), sits inside the hair silhouette
    # (x10-49 at the band, hair rim shows at the sides), and is shallower.
    CROWN_Z0, CROWN_Z1 = 96, 105
    span = float(CROWN_Z1 - CROWN_Z0)
    crown_back = {}
    for z in range(CROWN_Z0, CROWN_Z1 + 1):
        tt = (z - CROWN_Z0) / span
        half_x = 18.5 * (1.0 - 0.50 * tt * tt)
        # front stays on the forehead plane (y=12) through the logo rows, then rounds back
        y_front = 12 + int(round(6 * max(0.0, (z - 101) / 4.0) ** 2))
        y_back = int(round(44 - 9 * tt * tt))
        crown_back[z] = y_back
        cy = 0.5 * (y_front + y_back)
        half_y = 0.5 * (y_back - y_front) + 0.4
        cx = CXV - 0.5
        for x in range(W):
            for y in range(y_front, min(D - 1, y_back) + 1):
                nx = (x + 0.5 - cx) / max(0.5, half_x)
                ny = (y + 0.5 - cy) / max(0.5, half_y)
                if nx * nx + ny * ny <= 1.08:
                    stamp(x, y, z, cap)

    # Top button, small, slightly lighter, centred on the crown
    for z in range(CROWN_Z1, CROWN_Z1 + 2):
        for x in range(28, 32):
            for y in range(26, 31):
                if abs(x + 0.5 - CXV) <= 2 and abs(y - 28) <= 2:
                    stamp(x, y, z, btn if z == CROWN_Z1 + 1 else cap)

    # Visor (#195): short, crescent-shaped brim that hugs the crown front and
    # tilts down slightly at the front. Its inner edge follows the crown band
    # (z=96) so the corners do not float in front of the head; the outer edge
    # is an ellipse that reaches y=6 at the centre (6 voxels ahead of the
    # forehead) and closes onto the crown at the sides. Root rows (y>=9) sit at
    # z94-95, tip rows (y<=8) one layer lower at z93-94; dark underside, cap top.
    band = occ[:, :, CROWN_Z0]
    for x in range(W):
        ys_band = np.nonzero(band[x])[0]
        if len(ys_band) == 0:
            continue
        y_root = int(ys_band.min())
        for y in range(6, y_root):
            nx = (x + 0.5 - CXV) / 17.0
            ny = (y + 0.5 - 20.0) / 14.0
            if nx * nx + ny * ny > 1.0:
                continue
            z_lo = 93 if y <= 8 else 94
            for z in (z_lo, z_lo + 1):
                stamp(x, y, z, cap_dk if z == z_lo else cap)

    # Front logo: rectangular patch, one voxel deep so the SIDE is not a white slab
    for z in range(97, 102):
        for x in range(25, 35):
            if (z in (97, 101) and x in (25, 34)):
                continue
            stamp(x, 12, z, logo)

    # Back strap + three holes, only on voxels the crown already occupies
    yb = crown_back[CROWN_Z0]
    for z in range(96, 99):
        for x in range(24, 36):
            for y in range(yb - 5, yb + 1):
                if occ[x, y, z]:
                    stamp(x, y, z, cap_dk if z == 96 else cap)
    for x in (27, 29, 31):
        for z in (96, 97):
            if occ[x, yb, z]:
                stamp(x, yb, z, hole)




def _clean_neck_junction(occ, col, cls):
    """z=66-67 is the first hull head layer and left a stray horizontal necklace
    plus floating tufts at the shoulders. Keep only the central neck/head mass."""
    skin = np.array(SKIN, float)
    hair_c = np.array(HAIR_C, float)
    for z in (66, 67):
        for x in range(W):
            for y in range(D):
                if not occ[x, y, z]:
                    continue
                ax = abs(x + 0.5 - CXV)
                above = occ[x, y, z + 1] if z + 1 < H else False
                # drop the wide necklace / shoulder tufts
                if ax > 14.5 and not (above and ax <= 16.5 and 16 <= y <= 40):
                    occ[x, y, z] = False
                    col[x, y, z] = 0
                    cls[x, y, z] = 0
                    continue
                # drop pale debris in front of the face plane (y=12)
                r, g, b = col[x, y, z]
                L = (float(r) + float(g) + float(b)) / 3.0
                if L > 190 and (max(r, g, b) - min(r, g, b) < 50) and y < 16:
                    occ[x, y, z] = False
                    col[x, y, z] = 0
                    cls[x, y, z] = 0
    # solid skin neck connecting the shirt to the chin
    for z in range(65, 68):
        for x in range(22, 38):
            for y in range(18, 33):
                if not occ[x, y, z]:
                    # don't fill corners already rounded off at the neck box
                    if (x in (22, 37) and y in (18, 32)):
                        continue
                    occ[x, y, z] = True
                    col[x, y, z] = skin
                    cls[x, y, z] = 4
                else:
                    r, g, b = col[x, y, z]
                    L = (float(r) + float(g) + float(b)) / 3.0
                    # leftover white / shirt on the neck becomes skin (nape hair kept)
                    if L > 175 and not (r > b + 8 and L < 120):
                        if not (r > g + 8 and L < 110):
                            col[x, y, z] = skin
                            cls[x, y, z] = 4


def _drop_stray_cap_blue(occ, col, cls):
    """Polo/cap-blue leftovers behind the hair (the floating tab in SIDE)."""
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    is_blue = occ & (b > r + 20) & (r < 140) & (b > 90)
    Y = np.arange(D)[None, :, None]
    Z = np.arange(H)[None, None, :]
    # under the cap, behind or below the hair mass — never the polo (z<=64, y<=24)
    stray = is_blue & (Z < 96) & (Z >= 66) & (Y >= 26)
    if stray.any():
        occ[stray] = False
        col[stray] = 0
        cls[stray] = 0


def _fix_brim_band(P, occ, col, cls):
    """No white sweatband under the visor, and no pale patch on the cap sides."""
    cap_dk = np.array(CAP_DK, float)
    cap = np.array(CAP_C, float)
    hair_c = np.array(HAIR_C, float)
    for z in range(91, 97):
        for y in range(0, D):
            for x in range(W):
                if not occ[x, y, z]:
                    continue
                r, g, b = col[x, y, z]
                L = (float(r) + float(g) + float(b)) / 3.0
                if not (L > 160 and (max(r, g, b) - min(r, g, b) < 55)):
                    continue
                if y <= 8 and z >= 93:
                    col[x, y, z] = cap_dk
                    cls[x, y, z] = 5
                    P.RESERVED[x, y, z] = True
                elif y >= 20:
                    # back / side of the head at brim height: hair, not a white smear
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1
                else:
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1


def _keep_largest_component(occ, col, cls=None):
    """Drop every floating / disconnected voxel (6-connected)."""
    lab, n = nd.label(occ, structure=nd.generate_binary_structure(3, 1))
    if n <= 1:
        return
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    main = int(sizes.argmax())
    drop = occ & (lab != main)
    if drop.any():
        occ[drop] = False
        col[drop] = 0
        if cls is not None:
            cls[drop] = 0



def _fill_hair_interior(occ, col, cls):
    """Fill holes in the back hair envelope after stray cap-blue is dropped.

    Pulling the mid-back ymax in removes the bun's back wall and would
    otherwise leave a hollow (blue diamond in the back view). Only empty
    or cap-blue voxels inside the envelope are painted; skin/polo/hair stay.
    """
    hair_c = np.array(HAIR_C, float)
    for z in range(66, 96):
        ymax = _hair_ymax(z)
        base_xs = None
        for yy in range(27, 19, -1):
            lum = col[:, yy, z].mean(-1)
            xs = np.nonzero(occ[:, yy, z] & (lum < 100) & (col[:, yy, z, 0] > col[:, yy, z, 2] + 5))[0]
            if len(xs) >= 8:
                base_xs = (int(xs.min()), int(xs.max()))
                break
        if base_xs is None:
            for yy in range(27, 19, -1):
                xs = np.nonzero(occ[:, yy, z])[0]
                if len(xs) >= 8:
                    base_xs = (int(xs.min()), int(xs.max()))
                    break
        if base_xs is None:
            continue
        cx = 0.5 * (base_xs[0] + base_xs[1])
        half_in = 0.5 * (base_xs[1] - base_xs[0] + 1)
        y_taper0 = max(28, ymax - 8)
        half_tip = max(6.0, min(10.0, half_in * 0.45))
        for y in range(20, ymax + 1):
            if y >= y_taper0 and ymax > y_taper0:
                t = (y - y_taper0) / float(ymax - y_taper0)
                frac = np.sqrt(max(0.0, 1.0 - t * t))
                half = half_tip + (half_in - half_tip) * frac
            else:
                half = half_in
            xa = max(0, int(round(cx - half)))
            xb = min(W - 1, int(round(cx + half)))
            for x in range(xa, xb + 1):
                if not occ[x, y, z]:
                    occ[x, y, z] = True
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1
                    continue
                r, g, b = col[x, y, z]
                if b > r + 20 and r < 140:
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1



def _build_profile_ears(occ, col, cls):
    """Skin-coloured ear block at mid-depth, eye-to-mouth height, 2 voxels proud
    of the face sides (same construction as student). No side eyes."""
    fx0, fx1 = FACE_X[0], FACE_X[1]
    ear = globals().get('PROFILE_EARS', EARS)
    ear_y0, ear_y1 = ear['y']
    ear_z0, ear_z1 = ear['z']
    if ear_z1 <= ear_z0:
        return
    skin = np.array(SKIN, float)
    skin_t = np.array(FACE_COL['t'], float)
    skin_u = np.array(FACE_COL['u'], float)
    # only drop leftover SKIN (not hair) outside the face width in the ear band
    for z in range(ear_z0, ear_z1):
        for y in range(ear_y0, ear_y1):
            for sl in (range(0, fx0), range(fx1 + 1, W)):
                for x in sl:
                    if not occ[x, y, z]:
                        continue
                    r, g, b = col[x, y, z]
                    L = (float(r) + float(g) + float(b)) / 3.0
                    is_hair = r > b + 8 and L < 140
                    if not is_hair:
                        occ[x, y, z] = False
                        col[x, y, z] = 0
    for z in range(ear_z0, ear_z1):
        for y in range(ear_y0, ear_y1):
            # slightly shorter at the front column and at the top/bottom
            short = (y == ear_y0 or z == ear_z0 or z == ear_z1 - 1)
            xs_l = (fx0 - 1,) if short else (fx0 - 2, fx0 - 1)
            xs_r = (fx1 + 1,) if short else (fx1 + 2, fx1 + 1)
            for i, x in enumerate(xs_l):
                if 0 <= x < W:
                    occ[x, y, z] = True
                    col[x, y, z] = skin_u if (short or i == 0) else (skin_t if i == 0 else skin)
                    cls[x, y, z] = 4
            for i, x in enumerate(xs_r):
                if 0 <= x < W:
                    occ[x, y, z] = True
                    col[x, y, z] = skin_u if (short or i == 0) else (skin_t if i == 0 else skin)
                    cls[x, y, z] = 4


def late_props(P, occ, col, cls):
    """Hair back, cap (after hair cubes), side cheek, nape, nametag tighten."""
    _sculpt_round_back(occ, col, cls)
    _build_cap(P, occ, col, cls)
    _build_nametag(occ, col, cls)

    # Side profile: cheek skin visible in front of hair, no side eyes.
    fx0, fx1 = FACE_X[0], FACE_X[1]
    skin = np.array(SKIN, float)
    skin_t = np.array(FACE_COL['t'], float)
    for z in range(68, 90):
        for y in range(YF + 1, CHEEK_BACK):
            for x in (fx0, fx1):
                if occ[x, y, z] and col[x, y, z].mean() >= 90:
                    # already skin-like or cap/white: leave cap alone
                    r, g, b = col[x, y, z]
                    if b > r + 20 and r < 140:
                        continue
                    col[x, y, z] = skin_t if y >= 14 else skin
                    cls[x, y, z] = 4
            # clear stray feature-coloured voxels on the sides (sheet had a side eye)
            for sl in (slice(0, fx0), slice(fx1 + 1, W)):
                for x in range(sl.start, sl.stop):
                    if not occ[x, y, z]:
                        continue
                    r, g, b = col[x, y, z]
                    # very dark on the cheek depth = leftover eye ink
                    if (r + g + b) / 3.0 < 70 and y < 18 and z <= 82:
                        col[x, y, z] = skin_t
                        cls[x, y, z] = 4
                        P.RESERVED[x, y, z] = True

    _fix_nape_white(occ, col, cls)

    _clean_neck_junction(occ, col, cls)
    _drop_stray_cap_blue(occ, col, cls)
    _fix_brim_band(P, occ, col, cls)
    _fill_hair_interior(occ, col, cls)
    _build_profile_ears(occ, col, cls)
    # pale leftovers on the hair sides / jaw become hair or skin
    hair_c = np.array(HAIR_C, float)
    skin = np.array(SKIN, float)
    for z in range(66, 96):
        for y in range(0, D):
            for x in range(W):
                if not occ[x, y, z]:
                    continue
                r, g, b = col[x, y, z]
                L = (float(r) + float(g) + float(b)) / 3.0
                if not (L > 175 and (max(r, g, b) - min(r, g, b) < 55)):
                    continue
                # keep eye highlights and the cap logo
                if 21 <= x <= 38 and 76 <= z <= 82 and y <= YF + 3:
                    continue
                if z >= 93 and y <= 14:
                    continue
                if y >= 20 or x < FACE_X[0] or x > FACE_X[1]:
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1
                elif z <= 71:
                    col[x, y, z] = skin
                    cls[x, y, z] = 4

    # Trim stray hair spikes at the neck / shoulders / nape sides
    for z in range(60, 80):
        max_half = 12.5 + 0.45 * max(0, z - 68)
        for y in range(0, D):
            for x in range(W):
                if not occ[x, y, z]:
                    continue
                if col[x, y, z].mean() >= 110 or col[x, y, z, 2] > col[x, y, z, 0] + 10:
                    continue  # not hair
                if abs(x + 0.5 - CXV) > max_half:
                    occ[x, y, z] = False
                    col[x, y, z] = 0

    # Recolour leftover pale hull on the shoulders / inside the head
    polo = np.array(POLO_C, float)
    hair_c = np.array(HAIR_C, float)
    for z in range(62, 68):
        for x in range(W):
            for y in range(D):
                if not occ[x, y, z]:
                    continue
                r, g, b = col[x, y, z]
                L = (float(r) + float(g) + float(b)) / 3.0
                if not (L > 185 and (max(r, g, b) - min(r, g, b) < 55)):
                    continue
                ax = abs(x + 0.5 - CXV)
                # keep the small front / back collar
                if z in (62, 63, 64) and ax < 6.5 and 16 <= y <= 20:
                    continue
                if z == 63 and ax < 4.5 and 28 <= y <= 30:
                    continue
                if z <= 65 and 16 <= y <= 36:
                    col[x, y, z] = polo
                    cls[x, y, z] = 5
                else:
                    occ[x, y, z] = False
                    col[x, y, z] = 0
                    cls[x, y, z] = 0
    # hollow-head interior: pale voxels deep in the skull become hair
    for z in range(80, 96):
        for y in range(16, 32):
            for x in range(W):
                if not occ[x, y, z]:
                    continue
                r, g, b = col[x, y, z]
                L = (float(r) + float(g) + float(b)) / 3.0
                if L > 185 and (max(r, g, b) - min(r, g, b) < 55) and z < 96:
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1


def post_sanitize(P, occ, col):
    """Keep cap reserved colours; flatten cap body to flat cobalt; no hair recolour
    (chestnut must stay chestnut, not near-black)."""
    cap = np.array(CAP_C, float)
    logo = np.array(LOGO_C, float)
    Z = np.arange(occ.shape[2])[None, None, :]
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    # flatten blue cap voxels (not the logo, not the button)
    is_cap = occ & (Z >= 93) & (b > r + 20) & (r < 140) & (b > 90)
    if is_cap.any():
        scale, expo = _face_scale(occ)
        m = is_cap & expo
        if m.any():
            col[m] = np.clip(cap * scale[m][..., None], 0, 255)
        m2 = is_cap & ~expo
        if m2.any():
            col[m2] = cap * 0.9
        P.RESERVED[is_cap] = True
    is_logo = occ & (Z >= 97) & (Z <= 102) & (np.arange(occ.shape[1])[None, :, None] <= 10) \
        & (r > 200) & ((np.maximum(r, np.maximum(g, b)) - np.minimum(r, np.minimum(g, b))) < 40)
    # tighter logo: x 25-34, y 8-9
    X = np.arange(occ.shape[0])[:, None, None]
    Y = np.arange(occ.shape[1])[None, :, None]
    logo_m = occ & (Z >= 97) & (Z <= 102) & (Y >= 11) & (Y <= 13) & (X >= 25) & (X <= 34) \
        & (r > 190) & ((np.maximum.reduce([r, g, b]) - np.minimum.reduce([r, g, b])) < 50)
    if logo_m.any():
        col[logo_m] = logo
        P.RESERVED[logo_m] = True
    _keep_largest_component(occ, col)
