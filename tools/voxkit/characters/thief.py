"""Character config: thief (現代小偷).

Sheet: docs/concepts/elite-apose/16_thief_apose.jpg (1152x864 narrow A-pose, commit a30e144).

Grid height from the sheet face texel: hood top y=48, sole bottom / ground y=480 -> 432 px.
Eye 21 px tall, iris 14 px wide; brow 10 px.  432 / 111 = 3.892 px per voxel, i.e. the same
~3.88 px face texel as Yayoi (3.883) / student (3.880) / clerk_base (3.847), so H = 111
(37 hood cubes) and the thief ends up clerk_base height (both 111).  W=60, D=48 like clerk_base.

Build: the hood / head is the visual hull of the sheet (z >= HEAD_Z) with the authored face map;
everything below the hood (hoodie, A-pose arms, trousers, trainers, the black drawstring bag on the
back) is built by hand from sheet measurements and painted with flat sheet colours.
FRONT calibration cx=218.0 centres the face (eyes symmetric about x=29); the body is
symmetric about CXV=30 (sheet body centre ~220 px), a 0.5 voxel offset that is inherent to the sheet.
"""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'thief', ''
SHEET = sheet_path('16_thief_apose.jpg')

S = 432.0 / 111.0
GRID = (60, 48, 111)             # 20 x 16 x 37 hood cubes
W, D, H = GRID
CXV = 30.0
CX = 30
MIRROR_SUM = 59
FRONT = dict(cx=218.0, ground=480.0)
BACK = dict(cx=574.0, ground=480.0)
SIDE = dict(front=861.0, yoff=6.0, ground=480.0)
HEAD_Z = 73                      # hood hull from here up; below is built by hand
TORSO_Z = (33, 73)
SLEEVE = dict(half=15.5, y0=18, y1=30, cuff_y=(17, 31), hand_y=(19, 29))
BUN = None
PIN = None
YF = 7                           # face plane (SIDE: skin front at y 7)
CHEEK_BACK = 14                  # hood starts at y 14 beside the face (SIDE)
SMOOTH = 1.2
FACE_HALF = 16
FACE_X = (14, 45)
FACE_X0 = 14
FACE_ZR = (71, 102)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0),
         ('right', -90, 0), ('three_quarter', -35, 20)]
PROP_ZONE = None
BOW = None
CROWN = dict(cz=96.0, p=2.4)
BANG_Y = ((94, 4), (87, 5))      # brown bangs stand out of the hood (SIDE: hair front y 3-4 at the crown, y 5 over the forehead)
FOREHEAD_Z = 89
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 72
BANG_CLEAR_Y = 6
EARS = dict(z=(0, 0), y=(0, 0))  # ears are inside the hood (sheet SIDE shows none)
PROTECT = []
COMPARE = dict(x=(8, 52), z=(64, 111), y=(3, 47))
HEAD_CUT_Z = 64
TITLE_ZH = '小偷 Thief'
SHEET_CROP = (60, 15, 1090, 500)
SANITIZE = dict(soft_z=(79, 93), side_zone=(72, 102, 30), wood_z0=200)
HAIR_SNAP_Z0 = 73
HAIR_FINAL_Z0 = 73
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'Ii'
SOFT_CH = 'W'
FEATURE_CH = 'WIi'
RIM_LOCK_ROWS = ()
JAW_Y = {}
NECK_HALF = 4
NECK_SAMPLE = False
ROUND_P = (3.0, 3.2)
COMPARE_CROPS = {'front': (95, 30, 345, 492), 'back': (450, 30, 700, 492),
                 'left': (830, 30, 1070, 492)}
COMPARE_NOTE = '黑色連帽衫帽兜＋黑口罩、酒紅連帽衫、灰褲、黑白球鞋、背後黑色束口袋；側面只露半臉、無側眼。'

# Flat colours = sheet medians / ~1.056 (front-face render gain of voxkit.core.render).
HOODIE_C = (68, 39, 44)
HEM_C = (60, 34, 39)
CUFF_C = (38, 36, 36)
PANTS_C = (147, 139, 137)
PCUFF_C = (136, 129, 127)
SHOE_C = (36, 36, 36)
SHOE_HI = (52, 52, 52)
SOLE_C = (194, 185, 183)
HOOD_C = (40, 40, 40)
CHIN_C = (94, 61, 43)
POCKET_C = (64, 36, 41)
POCKET_ED = (46, 26, 30)
STRING_C = (171, 165, 163)
AGLET_C = (150, 145, 143)
BAG_C = (40, 40, 40)
BAG_DK = (29, 29, 29)
BAG_HI = (50, 50, 50)
STRAP_C = (33, 33, 33)

FACE_COL = {
    's': (221, 170, 140), 't': (196, 148, 118), 'u': (150, 108, 84), 'v': (84, 60, 46),
    'W': (220, 210, 205), 'I': (33, 26, 22), 'i': (92, 74, 62),
    'K': (35, 35, 35),               # cloth mask
    'D': (40, 40, 40),               # hood inside the face box
    'r': (74, 47, 35),               # brown hair (profile strip)
    'N': (94, 61, 43), 'c': (40, 40, 40),
}
HAIR_C = (74, 47, 35)               # brown hair (pipeline fallback colour for hair-lock / sanitised cells)
SKIN = FACE_COL['s']

# 32 columns, x = 14..45, transcribed cell by cell from the sheet FRONT (cx = 218).
# k = sampled hair (brown bangs / brows / side locks), D = hood, K = mask, W/I = eye white / iris,
# i = eye rim blend, s/t/u/v = skin, shade, deep shade.
FACE_MAP = {
    102: "DDDDDDDDDDkkkkkkkkkkkkDDDDDDDDDD",
    101: "DDDDDDDkkkkkkkkkkkkkkkkkkDDDDDDD",
    100: "DDDDDDkkkkkkkkkkkkkkkkkkkkDDDDDD",
    99:  "DDDkkkkkkkkkkkkkkkkkkkkkkkkDDDDD",
    98:  "DDkkkkkkkkkkkkkkkkkkkkkkkkkkDDDD",
    97:  "DDkkkkkkkkkkkkkkkkkkkkkkkkkkkDDD",
    96:  "DkkkkkkkkkkkkkkkkkkkkkkkkkkkkkDD",
    95:  "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkDD",
    94:  "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    93:  "kkkkkkkkkkkkkkkkkkkkuuuuukkkkkkk",
    92:  "kkkkkkkkkkkkkkkkkkkuuutuukkkkkkk",
    91:  "kkkkkkkkkkkkkkkkkkuuttttukkkkkkk",
    90:  "kkkkkkkkkkkkkkkkuutttttttuukkkkk",
    89:  "kkkkkkkkkkkkkkkutttttttttuuukkkk",
    88:  "kkkkkkkkkkkkkkutttstkkkkkkkukkkk",
    87:  "kkkkkkkkkkkuuuttsssskkkkkkktkkkk",
    86:  "kkkkkkkkkkkttttsssssskkkkkktukkk",
    85:  "kkuutssiiikssssssssssiiisstttukk",
    84:  "kkuttWWIIIIssssssssssIIIWWsttukk",
    83:  "kutssWWIIIIssssssssssIIIWWstttkk",
    82:  "ktsssWWIIIIssssssssssIIIWWssstkk",
    81:  "kssssWWIIIIssssssssssIIIWWsssskk",
    80:  "kssssssiiivuKKKKKKutviiisssssskk",
    79:  "ksstvvKKKKKKKKKKKKKKKKKKKvvuttkk",
    78:  "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    77:  "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    76:  "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    75:  "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    74:  "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    73:  "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    72:  "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",
}

SIDE_Y0 = 3
SIDE_MAP = {           # y 3..14; hair / skin / mask only - no eyes (front-only rule)
    102: ".rrrrrr.....",
    101: ".rrrrrrr....",
    100: ".rrrrrrr....",
    99:  "rrrrrrrrr...",
    98:  "rrrrrrrrr...",
    97:  "rrrrrrrrr...",
    96:  "rrrrrrrrrr..",
    95:  "rrrrrrrrrr..",
    94:  "rrrrrrrrrr..",
    93:  ".rrrrrrrrrr.",
    92:  ".rrrrrrrrrr.",
    91:  ".rrrrrrrrrr.",
    90:  "..rrruurrrr.",
    89:  "...rruuuurr.",
    88:  "...rrrrrurr.",
    87:  "...rrurrtrr.",
    86:  "....ututtrr.",
    85:  "....sttsttr.",
    84:  "....stssstr.",
    83:  "....stssstu.",
    82:  "....ssssstuu",
    81:  "....stssssuu",
    80:  "...KKutsssuu",
    79:  "...KKKKvvvvv",
    78:  "...KKKKKKKKK",
    77:  "...KKKKKKKKK",
    76:  "...KKKKKKKKK",
    75:  "....KKKKKKKK",
    74:  "....KKKKKKKK",
    73:  "....KKKKKKKK",
    72:  "....KKKKKKKK",
}


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1); sat = mx - mn
    bg = np.array([221., 218., 221.])
    d_bg = np.abs(a - bg).sum(-1)
    mask = (d_bg > 30) | ((lum > 180) & (d_bg > 10) & (sat < 35))
    mask = nd.binary_opening(mask, structure=np.ones((3, 1)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (sat < 26) & (lum < 80)] = 1                               # hood / mask / shoes / bag (near black)
    c[mask & (r - g > 20) & (b > g) & (lum < 120)] = 3                  # maroon hoodie
    c[mask & (r - b > 18) & (g >= b) & (lum < 135) & (c != 3)] = 6       # brown hair
    c[mask & (r > 150) & (r - b >= 35)] = 4                             # skin
    c[mask & (sat < 26) & (lum >= 100) & (lum < 182)] = 2               # grey trousers / drawstrings
    c[mask & (lum >= 182) & (sat < 35)] = 5                             # soles / eye whites
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    m[33:40, :] = False            # top guide line
    m[481:, :] = False             # ground shadow, guide line, labels
    return nd.binary_opening(m, structure=np.ones((3, 3)))


LIGHT = 1.0

# body material ids (painted flat in paint_body)
MAT = None
M_HOODIE, M_HEM, M_CUFF, M_HAND, M_PANTS, M_PCUFF, M_SHOE, M_SOLE, M_HOOD, M_CHIN = range(1, 11)
MAT_COL = {M_HOODIE: HOODIE_C, M_HEM: HEM_C, M_CUFF: CUFF_C, M_HAND: SKIN, M_PANTS: PANTS_C,
           M_PCUFF: PCUFF_C, M_SHOE: SHOE_C, M_SOLE: SOLE_C, M_HOOD: HOOD_C, M_CHIN: CHIN_C}


def _box(occ, mat, m, x0, x1, y0, y1, z0, z1, chamfer=False):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(D - 1, int(y1))
    z0, z1 = max(0, int(z0)), min(H - 1, int(z1))
    if x1 < x0 or y1 < y0 or z1 < z0:
        return
    occ[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = True
    mat[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = m
    if chamfer:
        for xx in (x0, x1):
            for yy in (y0, y1):
                occ[xx, yy, z0:z1 + 1] = False
                mat[xx, yy, z0:z1 + 1] = 0


def _arm_x(z):
    """A-pose arm (character's right = image left): outer edge x 6.4 at the shoulder -> 3.0 at the hand
    (sheet FRONT px 127 -> 114), 9 voxels wide."""
    outer = 3.0 + 3.4 * (z - 33) / 39.0
    x0 = int(np.floor(outer + 0.5)); return x0, x0 + 8


def cuffs_hands(P, occ, Fc):
    """Everything below the hood is rebuilt by hand (sheet FRONT / SIDE / BACK measurements)."""
    global MAT
    MAT = np.zeros(occ.shape, np.uint8)
    occ[:, :, 0:HEAD_Z] = False
    m = np.zeros(occ.shape, bool)
    # hoodie torso: x 15..44 (px 160-280), y 13..33 (SIDE), z 33..72 (hem px 350 -> shoulder px 198)
    _box(occ, MAT, M_HOODIE, 15, 44, 13, 33, 37, 72, chamfer=True)
    _box(occ, MAT, M_HEM, 15, 44, 13, 33, 33, 36, chamfer=True)          # ribbed hem band
    # hood collar hanging in front of the neck (SIDE: dark y 12-18 at z 66-71), chin in the V opening
    _box(occ, MAT, M_HOOD, 14, 45, 12, 18, 66, 72)
    chin_rows = {70: (24, 35), 69: (24, 35), 68: (25, 33), 67: (27, 32)}
    for z, (a, b) in chin_rows.items():
        MAT[a:b + 1, 12, z] = M_CHIN
    # arms (both sides mirrored), sleeve z 44..72, black cuff z 38..43, hand z 33..37
    for z in range(33, 73):
        x0, x1 = _arm_x(z)
        if z >= 44:
            spans = [(x0, x1, 18, 30, M_HOODIE)]
        elif z >= 38:
            spans = [(x0 - 1, x1, 17, 31, M_CUFF)]
        else:
            spans = [(x0 + 1, x1 - 1, 19, 29, M_HAND)]
        for a, b, y0, y1, mm in spans:
            for xa, xb in ((a, b), (59 - b, 59 - a)):
                _box(occ, MAT, mm, xa, xb, y0, y1, z, z)
                for xx in (xa, xb):                                      # soft vertical edges
                    for yy in (y0, y1):
                        occ[xx, yy, z] = False; MAT[xx, yy, z] = 0
    # trousers: legs x 15..28 / 31..44 (gap x 29-30), y 15..33, z 16..32; turn-up z 10..15 one voxel wider
    for a, b in ((15, 28), (31, 44)):
        _box(occ, MAT, M_PANTS, a, b, 15, 33, 16, 32, chamfer=True)
        _box(occ, MAT, M_PCUFF, a - 1, b + 1, 14, 34, 10, 15, chamfer=True)
    # trainers: black upper z 3..9 stepping up behind the toe, white sole z 0..2
    for a, b in ((14, 29), (30, 45)):
        _box(occ, MAT, M_SHOE, a, b, 10, 33, 3, 7, chamfer=True)
        _box(occ, MAT, M_SHOE, a, b, 12, 33, 8, 8, chamfer=True)
        _box(occ, MAT, M_SHOE, a + 1, b - 1, 14, 33, 9, 9, chamfer=True)
        _box(occ, MAT, M_SOLE, a, b, 9, 34, 0, 2, chamfer=True)
    return occ, MAT == M_CUFF, MAT == M_HAND


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    body = occ & (MAT > 0) & ~P.RESERVED
    for m, c in MAT_COL.items():
        sel = body & (MAT == m)
        col[sel] = np.array(c, float)
        cls[sel] = 4 if m in (M_HAND, M_CHIN) else (1 if m in (M_HOOD,) else 8)
    # trainer details: lighter lace panel on the front step, dark heel tab
    for a, b in ((14, 29), (30, 45)):
        for x in range(a + 3, b - 2):
            for z in (8, 9):
                ys = np.nonzero(occ[x, :, z])[0]
                if len(ys):
                    col[x, ys[0], z] = np.array(SHOE_HI, float)


def _put(P, occ, col, x, y, z, c):
    if 0 <= x < W and 0 <= y < D and 0 <= z < H:
        occ[x, y, z] = True
        col[x, y, z] = np.array(c, float)


def props(P, occ, col):
    put = lambda x, y, z, c: _put(P, occ, col, x, y, z, c)
    # kangaroo pocket: one voxel proud (y 12), x 20..39, z 38..49, darker opening edges
    for z in range(38, 50):
        for x in range(20, 40):
            if z >= 46 and (x <= 21 or x >= 38) and (z - 46) >= (x - 20 if x < 30 else 39 - x):
                continue                                              # slanted side openings
            edge = z == 49 or (z >= 44 and (x in (20, 21, 38, 39)))
            put(x, 12, z, POCKET_ED if edge else POCKET_C)
    # drawstrings (light grey) x 24 / 35, z 57..66, aglets z 53..56 two voxels wide
    for xs in ((24,), (35,)):
        for z in range(57, 67):
            put(xs[0], 11, z, STRING_C)
    for x0 in (23, 35):
        for z in range(53, 57):
            for x in (x0, x0 + 1):
                put(x, 11, z, AGLET_C)
    # drawstring bag on the back: sack x 20..39, y 34..44, z 36..55; gathered neck z 56..61
    cx, cz = 29.5, 45.5
    for z in range(36, 56):
        t = (z - cz) / 10.5
        hx = 10.0 * np.sqrt(max(0.0, 1 - (max(t, -0.95) ** 2) * 0.55))
        dep = 10.5 * np.sqrt(max(0.0, 1 - (t ** 2) * 0.6))
        for x in range(W):
            dx = abs(x + 0.5 - cx)
            if dx > hx:
                continue
            dd = dep * np.sqrt(max(0.0, 1 - (dx / max(hx, 0.5)) ** 4))
            for y in range(34, 34 + int(round(dd)) + 1):
                c = BAG_C
                if x in (24, 35) and z < 54:
                    c = BAG_DK                                         # two vertical cloth folds
                put(x, y, z, c)
    for z in range(56, 62):
        half = 4.5 if z in (56, 57) else 3.0
        if z == 58:
            half = 5.5                                                 # cinched ruffle
        for x in range(W):
            if abs(x + 0.5 - cx) <= half:
                for y in range(34, 39 if z < 60 else 37):
                    put(x, y, z, BAG_HI if z == 58 else BAG_DK)
    # straps from the bag neck up to the shoulders (BACK view V), one voxel proud of the back (y 34)
    for z in range(58, 73):
        f = (z - 58) / 14.0
        for xa in (int(round(27 - 11 * f)), int(round(32 + 11 * f))):
            put(xa, 34, z, STRAP_C)


HOOD_TONES = (37.0, 41.0, 45.0)     # sheet hood cubes ~ 39-48 after the render gain


def _cube_tone(cx, cy, cz):
    h = (cx * 73856093) ^ (cy * 19349663) ^ (cz * 83492791)
    return HOOD_TONES[(h >> 3) % 3]


def recess_hood_rim(P, occ, col, cls, y_rim=13):
    """'D' cells (hood inside the face box, top corners) sit back at the hood opening (SIDE: hood front
    y 8-13 at the crown), so the brown bangs stand in front of the hood instead of sharing a plane."""
    for (x, z), ch in P.FACE_COLS.items():
        if ch != 'D':
            continue
        ys = np.nonzero(occ[x, :, z])[0]
        if not len(ys) or ys[0] >= y_rim:
            continue
        occ[x, :y_rim, z] = False; P.RESERVED[x, :y_rim, z] = False
        if not occ[x, y_rim, z]:
            occ[x, y_rim, z] = True
        col[x, y_rim, z] = np.array(FACE_COL['D'], float); cls[x, y_rim, z] = 1
        P.RESERVED[x, y_rim, z] = True


def hood_tones(P, occ, col, cls, z0):
    """flat cloth cubes for the hood (3x3x3 cube = one tone, soft seams) instead of the hair-style
    lit-top / dark-bottom bands, which read as horizontal stripes on cloth."""
    Z = np.arange(H)[None, None, :]
    hood = occ & (cls == 1) & (Z >= z0) & ~P.RESERVED
    xs, ys, zs = np.nonzero(hood)
    for x, y, z in zip(xs, ys, zs):
        t = _cube_tone(x // 3, y // 3, z // 3)
        f = 1.0
        if z % 3 == 2: f *= 1.05
        elif z % 3 == 0: f *= 0.95
        if x % 3 == 0: f *= 1.02
        elif x % 3 == 2: f *= 0.97
        col[x, y, z] = np.array((t, t, t), float) * f


RENDER_GAIN = 1.056                # voxkit.core.render: front face of an unshadowed voxel = 1.056 x palette


def sample_hair_cells(P, occ, col):
    """front voxel of every 'k' face-map cell (brown bangs, brows, side locks, hairline shading) takes the
    sheet FRONT cell median / render gain: the sheet hair is pixel-art cubes, and the per-class mode
    sampling turned mixed hair / shaded-skin cells into flat dark brown."""
    cells = [(x, z) for (x, z), ch in P.FACE_COLS.items() if ch == 'k']
    ref = P.sheet_front_cells(sorted({z for _, z in cells}), sorted({x for x, _ in cells}))
    for x, z in cells:
        ys = np.nonzero(occ[x, :, z])[0]
        if len(ys):
            col[x, ys[0], z] = np.clip(ref[(x, z)] / RENDER_GAIN, 0, 255)


BROWN_TONES = ((62, 39, 28), (74, 47, 35), (86, 55, 41))


def brown_bang_mass(P, occ, col, cls, front):
    """the bang mass in front of the hood (face columns, y < CHEEK_BACK, crown to brows) is brown hair all
    the way through; mixed sheet cells had sampled hood-grey into it, which showed as grey cubes in the
    SIDE / 3/4 views.  Front voxels of the face map keep their sheet colour."""
    for x in range(FACE_X[0], FACE_X[1] + 1):
        for z in range(86, FACE_ZR[1] + 1):
            for y in np.nonzero(occ[x, :CHEEK_BACK, z])[0]:
                if front[x, y, z] or P.RESERVED[x, y, z]:
                    continue
                c = col[x, y, z]
                if c.max() - c.min() < 16 and c.mean() < 80:          # hood grey -> brown
                    col[x, y, z] = np.array(BROWN_TONES[_cube_tone(x // 3, y // 3, z // 3) == HOOD_TONES[1] and 1 or (0 if (x + z) % 2 else 2)], float)
                    cls[x, y, z] = 6


def late_props(P, occ, col, cls):
    front = np.zeros(occ.shape, bool)
    for (x, z) in P.FACE_COLS:
        ys = np.nonzero(occ[x, :, z])[0]
        if len(ys):
            front[x, ys[0], z] = True
    sample_hair_cells(P, occ, col)
    recess_hood_rim(P, occ, col, cls)
    brown_bang_mass(P, occ, col, cls, front)
    hood_tones(P, occ, col, cls, 66)


def post_sanitize(P, occ, col):
    lab, n = nd.label(occ)
    if n > 1:
        sizes = nd.sum(np.ones_like(lab), lab, range(1, n + 1))
        keep = 1 + int(np.argmax(sizes))
        drop = occ & (lab != keep)
        occ[drop] = False
