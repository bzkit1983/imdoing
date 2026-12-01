"""Character config: thief_sengoku (戰國小偷).

Sheet: docs/concepts/elite-apose/17_thief_sengoku_apose.jpg (1152x864 narrow A-pose, commit a30e144).

Grid height from the sheet face texel: hood top y=55.5, sandal bottom / ground y=505 -> 449.5 px.
The sengoku sheet draws the face ~3 % larger than the thief sheet (iris 14x20 vs 14x19 px, outer eye
span 87 vs 84 px), so the same face texel needs a taller grid: 449.5 / 114 = 3.943 px per voxel
(thief 3.892, Yayoi 3.883) -> H = 114 (38 hood cubes).  W=60, D=48 like the thief / clerk_base.

Build: the head wrap (zukin) is the visual hull of the sheet (z >= HEAD_Z) with the authored face map;
everything below it (kimono, wide sleeves, obi, hakama, leggings, waraji, the furoshiki bundle on the
back) is built by hand from sheet measurements and painted with flat sheet colours.
FRONT calibration cx=223.5 centres the face (eyes symmetric about x=29.5, MIRROR_SUM 59).
"""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'thief_sengoku', ''
SHEET = sheet_path('17_thief_sengoku_apose.jpg')

S = 449.5 / 114.0
GRID = (60, 48, 114)             # 20 x 16 x 38 cubes
W, D, H = GRID
CXV = 30.0
CX = 30
MIRROR_SUM = 59
FRONT = dict(cx=223.5, ground=505.0)
BACK = dict(cx=588.0, ground=505.0)
SIDE = dict(front=864.6, yoff=6.0, ground=505.0)
HEAD_Z = 76                      # head-wrap hull from here up; below is built by hand
TORSO_Z = (28, 76)
SLEEVE = dict(half=15.5, y0=15, y1=32, cuff_y=(15, 32), hand_y=(21, 29))
BUN = None
PIN = None
YF = 10                          # face plane (SIDE: skin front at y 10)
CHEEK_BACK = 24                  # the wrap starts at y 24 beside the eyes (SIDE)
SMOOTH = 1.2
FACE_HALF = 17
FACE_X = (13, 46)
FACE_X0 = 13
FACE_ZR = (74, 103)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0),
         ('right', -90, 0), ('three_quarter', -35, 20)]
PROP_ZONE = None
BOW = None
CROWN = dict(cz=99.0, p=2.4)
BANG_Y = ((96, 7),)              # the hair tuft sticks out of the wrap (SIDE: hair front y 7 at z 96-101); brow-level hair
                                 # stays flush with the face (y 8-9 on the sheet SIDE, but proud cells put AO on the forehead skin)
FOREHEAD_Z = 200                 # forehead windows stay in the face plane (SIDE: forehead skin at y 10)
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 74
BANG_CLEAR_Y = 9
EARS = dict(z=(0, 0), y=(0, 0))  # ears are inside the wrap
PROTECT = []
COMPARE = dict(x=(5, 55), z=(66, 114), y=(5, 47))
HEAD_CUT_Z = 66
TITLE_ZH = '戰國小偷 Sengoku Thief'
SHEET_CROP = (60, 25, 1100, 515)
SANITIZE = dict(soft_z=(83, 97), side_zone=(74, 103, 6), wood_z0=200)   # side_zone y<=6: off - the sampled brow/lock cells stand 1 voxel proud and would be repainted HAIR_C
HAIR_SNAP_Z0 = 76
HAIR_FINAL_Z0 = 76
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
COMPARE_CROPS = {'front': (90, 40, 360, 512), 'back': (455, 40, 725, 512),
                 'left': (840, 40, 1080, 512)}
COMPARE_NOTE = '深藍頭巾＋深藍面罩、深藍和服（深色交領、膚色 V 領）、灰色腰帶、深灰袴、深藍綁腿、草鞋、背後綠色唐草包袱；側面只露半臉、無側眼。'

# Flat colours = sheet medians / ~1.056 (front-face render gain of voxkit.core.render).
KIMONO_C = (42, 64, 112)
KIMONO_SEAM = (36, 55, 97)
LAPEL_C = (27, 37, 63)
SLEEVE_HEM = (52, 66, 96)
BELT_C = (100, 96, 92)
BELT_DK = (76, 73, 74)
BELT_LT = (112, 108, 104)
HAKAMA_C = (52, 52, 52)
HAKAMA_DK = (45, 45, 45)
LEGGING_C = (34, 50, 90)
SANDAL_C = (116, 86, 58)
SANDAL_DK = (69, 50, 35)
TOE_C = (200, 162, 134)
HOOD_C = (44, 67, 114)
BUNDLE_C = (68, 83, 62)
BUNDLE_MID = (92, 107, 84)
BUNDLE_CREAM = (177, 180, 166)
BUNDLE_KNOT = (37, 53, 61)

FACE_COL = {
    's': (221, 174, 144), 't': (196, 150, 120), 'u': (152, 110, 86), 'v': (84, 60, 46),
    'W': (221, 207, 203), 'I': (36, 28, 25), 'i': (92, 74, 62),
    'K': (33, 53, 93),               # cloth mask
    'L': (26, 42, 75),               # cloth mask, shadowed lower rows (under the chin)
    'D': (44, 67, 114),              # head wrap inside the face box
    'r': (50, 36, 29),               # dark brown hair (profile strip)
    'N': (180, 134, 106), 'c': (42, 64, 112),
}
HAIR_C = (50, 36, 29)               # dark brown hair (pipeline fallback colour)
SKIN = FACE_COL['s']
HAND_C = (213, 165, 134)

# 34 columns, x = 13..46, transcribed cell by cell from the sheet FRONT (cx = 223.5).
# k = sampled hair (tuft / brows / side locks / lid lines), D = head wrap, K = mask, W/I = eye white / iris,
# s/t/u = skin, shade, deep shade, '.' = outside the silhouette.
FACE_MAP = {
    103: "D" * 16 + "k" * 4 + "D" * 14,
    102: "D" * 14 + "k" * 6 + "D" * 14,
    101: "D" * 13 + "k" * 9 + "D" * 12,
    100: "D" * 11 + "k" * 11 + "D" * 12,
    99:  "D" * 11 + "k" * 12 + "D" * 11,
    98:  "D" * 11 + "k" * 12 + "D" * 11,
    97:  "D" * 11 + "k" * 12 + "D" * 11,
    96:  "DDD" + "k" * 27 + "DDDD",
    95:  "DD" + "k" * 7 + "tttt" + "k" * 7 + "ttttt" + "k" * 7 + "DD",     # forehead windows in the tuft's shadow:
    94:  "k" * 8 + "tsssst" + "k" * 6 + "tsssst" + "k" * 7 + "D",       # one tone lighter than the sheet shade
    93:  "k" * 6 + "uut" + "ssss" + "t" + "k" * 6 + "tt" + "sss" + "ttu" + "k" * 5 + "D",
    92:  "k" * 12 + "ss" + "k" * 6 + "ts" + "k" * 11 + "D",
    91:  "k" * 12 + "sst" + "uuu" + "tt" + "ss" + "k" * 12,
    90:  "kkkk" + "ut" + "uuuuuu" + "s" * 10 + "uuuuuu" + "tt" + "kkkk",
    89:  "kkkk" + "ttttt" + "kkk" + "s" * 10 + "kkk" + "ttttt" + "kkkk",
    88:  "kkkk" + "tt" + "WW" + "kIII" + "s" * 10 + "IIII" + "WW" + "st" + "kkkk",
    87:  "kkk" + "ttt" + "WW" + "kIII" + "s" * 10 + "IIII" + "WW" + "st" + "uu" + "kk",
    86:  "kk" + "u" + "sss" + "WW" + "kIII" + "s" * 10 + "IIII" + "WW" + "sss" + "t" + "kk",
    85:  "kk" + "u" + "sss" + "WW" + "kIII" + "s" * 10 + "IIII" + "WW" + "ssss" + "kk",
    84:  "kk" + "u" + "sss" + "WW" + "kkkk" + "s" * 10 + "kkkk" + "WW" + "ssss" + "kk",
    83:  "Kk" + "u" + "sss" + "t" + "kk" + "K" * 16 + "kk" + "t" + "ssss" + "kk",
    82:  "K" * 34,
    81:  "K" * 34,
    80:  "K" * 34,
    79:  "." + "K" * 33,
    78:  ".." + "K" * 31 + ".",
    77:  ".." + "K" * 31 + ".",
    76:  "..." + "L" * 30 + ".",
    75:  "..." + "L" * 29 + "..",
    74:  "...." + "L" * 27 + "...",
}

SIDE_Y0 = 9
SIDE_MAP = {           # y 9..23; hair / skin / mask / wrap only - no eyes (front-only rule)
    95:  "rrDDDDDDDDDDDDD",
    94:  "rrrrDDDDDDDDDDD",
    93:  "ruuurrDDDDDDDDD",
    92:  "ruturrrrDDDDDDD",
    91:  "rrrrrrrrrrrDDDD",
    90:  "rrrrtrrrrrrrrDD",
    89:  "rtttsurrrrrrrrD",
    88:  "rtssstrrrrrrrrr",
    87:  ".tssstuurrrrrrr",
    86:  ".tsssttuurrrrrr",
    85:  ".tssssttrrrrrrr",
    84:  ".tsssssttuuurrr",
    83:  "KKKusssttttuurr",
    82:  "KKKKKKKKKKKKKKK",
    81:  "KKKKKKKKKKKKKKK",
    80:  "KKKKKKKKKKKKKKK",
    79:  "KKKKKKKKKKKKKKK",
    78:  "KKKKKKKKKKKKKKK",
    77:  ".KKKKKKKKKKKKKK",
    76:  ".KKKKKKKKKKKKKK",
    75:  ".LLLLLLLLLLLLLL",
    74:  ".LLLLLLLLLLLLLL",
}


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1); sat = mx - mn
    bg = np.array([223., 221., 224.])
    d_bg = np.abs(a - bg).sum(-1)
    mask = (d_bg > 30) | ((lum > 180) & (d_bg > 10) & (sat < 35))
    mask = nd.binary_opening(mask, structure=np.ones((3, 1)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (b - r > 35)] = 1                                          # navy wrap / mask / kimono
    c[mask & (r - b > 12) & (lum < 120) & (c != 1)] = 6                 # dark brown hair
    c[mask & (r > 150) & (r - b >= 35)] = 4                             # skin
    c[mask & (sat < 26) & (lum >= 80) & (lum < 182)] = 2                # grey obi
    c[mask & (lum >= 182) & (sat < 35)] = 5                             # eye whites
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    m[33:39, :] = False            # top guide line
    m[231:237, :] = False          # shoulder guide line (body below the head is built by hand)
    m[500:, :] = False             # ground guide line, shadow, labels
    # the sheet head is ~0.5 voxel right of the face centre (px 225 vs 223.5): mirror-AND the FRONT head
    # about the face centre, otherwise the 3x3x3 wrap cubes (aligned to MIRROR_SUM 59) snap one side out
    # and the other side in, and the wrap ends up a voxel off-centre
    fx0, fx1 = 60, 400
    xs = np.arange(fx0, fx1)
    mx = np.clip(np.round(2 * FRONT['cx'] - xs).astype(int), 0, m.shape[1] - 1)
    m[:210, fx0:fx1] &= m[:210, mx]
    return nd.binary_opening(m, structure=np.ones((3, 3)))


LIGHT = 1.0

MAT = None
(M_KIMONO, M_SEAM, M_LAPEL, M_NECK, M_SLEEVE_HEM, M_HAND, M_BELT, M_BELT_DK, M_HAKAMA, M_LEGGING,
 M_SANDAL, M_SANDAL_DK, M_TOE, M_HOOD) = range(1, 15)
MAT_COL = {M_KIMONO: KIMONO_C, M_SEAM: KIMONO_SEAM, M_LAPEL: LAPEL_C, M_NECK: FACE_COL['N'],
           M_SLEEVE_HEM: SLEEVE_HEM, M_HAND: HAND_C, M_BELT: BELT_C, M_BELT_DK: BELT_DK,
           M_HAKAMA: HAKAMA_C, M_LEGGING: LEGGING_C, M_SANDAL: SANDAL_C, M_SANDAL_DK: SANDAL_DK,
           M_TOE: TOE_C, M_HOOD: HOOD_C}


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


def _sleeve_outer(z):
    """wide kimono sleeve, character's right (image left): outer edge x 9 at the shoulder (z 74) ->
    x 3 at the sleeve hem (z 48), sheet FRONT px 130 -> 119."""
    return int(np.floor(3.0 + 6.0 * (z - 48) / 26.0 + 0.5))


def _lapels(z):
    """crossed collar on the kimono front: (left band x range, right band x range) at height z.
    The wearer's left lapel (image right) crosses over and runs down to the obi."""
    xl = 22.0 + (70.5 - z) * 1.1
    xr = 38.0 - (70.5 - z) * 0.70
    return (int(round(xl)), int(round(xl)) + 3), (int(round(xr)) - 3, int(round(xr)))


def cuffs_hands(P, occ, Fc):
    """Everything below the head wrap is rebuilt by hand (sheet FRONT / SIDE / BACK measurements)."""
    global MAT
    MAT = np.zeros(occ.shape, np.uint8)
    occ[:, :, 0:HEAD_Z] = False
    # kimono body: x 15..44 (px 164-284), y 14..34 (SIDE), z 28..74 (hem px 395 -> shoulder px 213),
    # the skirt flares one voxel below z 38
    _box(occ, MAT, M_KIMONO, 15, 44, 14, 34, 39, 74, chamfer=True)
    _box(occ, MAT, M_KIMONO, 14, 45, 14, 35, 28, 38, chamfer=True)
    # head-wrap skirt draped over the upper back / shoulders (BACK: hood hem py 215, SIDE: y up to 40)
    _box(occ, MAT, M_HOOD, 16, 43, 22, 40, 72, 75, chamfer=True)
    # wide sleeves z 47..74 (hem rows z 47-48), hanging straight, y 15..33
    for z in range(47, 75):
        x0 = _sleeve_outer(z)
        mm = M_SLEEVE_HEM if z <= 48 else M_KIMONO
        for xa, xb in ((x0, 15), (59 - 15, 59 - x0)):
            _box(occ, MAT, mm, xa, xb, 15, 33, z, z)
            for xx in (xa, xb):
                for yy in (15, 33):
                    if MAT[xx, yy, z] != M_KIMONO or xx in (x0, 59 - x0):
                        occ[xx, yy, z] = False; MAT[xx, yy, z] = 0
    # hands: x 4..12 at the wrist, z 38..46, y 21..29 (SIDE)
    hand_rows = {46: (4, 11), 45: (4, 12), 44: (4, 12), 43: (4, 12), 42: (3, 12), 41: (3, 11), 40: (3, 11),
                 39: (4, 11), 38: (8, 11)}
    for z, (a, b) in hand_rows.items():
        for xa, xb in ((a, b), (59 - b, 59 - a)):
            _box(occ, MAT, M_HAND, xa, xb, 21, 29, z, z)
            for xx in (xa, xb):
                for yy in (21, 29):
                    occ[xx, yy, z] = False; MAT[xx, yy, z] = 0
    # obi: x 15..44, one voxel proud all round (y 13..35), z 47..51, dark top edge
    _box(occ, MAT, M_BELT, 15, 44, 13, 35, 47, 51, chamfer=True)
    MAT[:, :, 51][MAT[:, :, 51] == M_BELT] = M_BELT_DK
    # hakama legs x 16..28 / 31..43 (gap x 29-30), y 16..33, z 13..27
    for a, b in ((16, 28), (31, 43)):
        _box(occ, MAT, M_HAKAMA, a, b, 16, 33, 13, 27, chamfer=True)
        _box(occ, MAT, M_LEGGING, a + 1, b - 1, 17, 30, 8, 12, chamfer=True)
    # waraji: dark ankle ties z 7, foot z 3..6 (skin toes + straps), sole z 0..2 (y 10..32)
    for a, b in ((15, 27), (32, 44)):
        _box(occ, MAT, M_SANDAL_DK, a + 1, b - 1, 15, 29, 7, 7, chamfer=True)
        _box(occ, MAT, M_TOE, a, b, 12, 30, 3, 6, chamfer=True)
        _box(occ, MAT, M_SANDAL, a - 1, b + 1, 10, 32, 0, 2, chamfer=True)
        MAT[a - 1:b + 2, 10:33, 0][MAT[a - 1:b + 2, 10:33, 0] == M_SANDAL] = M_SANDAL_DK
    return occ, MAT == M_SLEEVE_HEM, MAT == M_HAND


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    body = occ & (MAT > 0) & ~P.RESERVED
    for m, c in MAT_COL.items():
        sel = body & (MAT == m)
        col[sel] = np.array(c, float)
        cls[sel] = 4 if m in (M_HAND, M_NECK, M_TOE) else (1 if m in (M_HOOD,) else 8)
    put = lambda x, y, z, c: _put(P, occ, col, x, y, z, c)
    # sleeve / body seam on the front (sheet: darker line x 16 / 43 from the obi up to the chest)
    for z in range(52, 63):
        for x in (15, 44):
            ys = np.nonzero(occ[x, :, z])[0]
            if len(ys):
                col[x, ys[0], z] = np.array(KIMONO_SEAM, float)
    # kimono overlap edge below the obi (sheet: faint dark line x 23 from the obi to the hem)
    for z in range(29, 47):
        ys = np.nonzero(occ[23, :, z])[0]
        if len(ys):
            col[23, ys[0], z] = np.array(KIMONO_SEAM, float)
    # waraji straps over the toes: front face of the foot block
    for a, b in ((15, 27), (32, 44)):
        right = a > 30
        for z in range(3, 7):
            for x in range(a, b + 1):
                o = (44 - x) if right else (x - 15)               # mirrored pattern for the other foot
                toe = (o in range(1, 5) or o in range(8, 12)) if z <= 4 else (o in range(4, 8))
                if not toe:
                    for y in range(12, 31):
                        if occ[x, y, z]:
                            col[x, y, z] = np.array(SANDAL_C, float); cls[x, y, z] = 8
                            break
    # hakama pleats: slightly darker vertical lines on the front
    for a, b in ((16, 28), (31, 43)):
        for x in range(a + 3, b - 1, 4):
            for z in range(13, 28):
                ys = np.nonzero(occ[x, :, z])[0]
                if len(ys):
                    col[x, ys[0], z] = np.array(HAKAMA_DK, float)


def _put(P, occ, col, x, y, z, c):
    if 0 <= x < W and 0 <= y < D and 0 <= z < H:
        occ[x, y, z] = True
        col[x, y, z] = np.array(c, float)


def _bundle_cream(x, z):
    """karakusa-style cream swirls on the furoshiki: short arcs on a staggered 7 x 6 tile."""
    tz = z // 7
    sx = x + (4 if tz % 2 else 0)
    tx = sx // 8
    lx = sx % 8 - 3.5
    lz = z % 7 - 3.0
    rr = np.hypot(lx, lz)
    ang = np.degrees(np.arctan2(lz, lx)) % 360
    a0 = ((tx * 97 + tz * 57) % 4) * 90
    return 2.2 <= rr <= 3.3 and ((ang - a0) % 360) < 210


def props(P, occ, col):
    put = lambda x, y, z, c: _put(P, occ, col, x, y, z, c)
    # crossed collar: two dark lapel bands one voxel proud of the kimono front (y 13), skin V between
    for z in range(52, 75):
        (l0, l1), (r0, r1) = _lapels(z)
        cells = set(range(r0, r1 + 1))
        if l1 < r0:
            cells |= set(range(l0, l1 + 1))
        for x in cells:
            if 15 <= x <= 44:
                put(x, 13, z, LAPEL_C)
        if 66 <= z <= 72 and l1 + 1 <= r0 - 1:
            for x in range(l1 + 1, r0):
                occ[x, 14, z] = False
                put(x, 15, z, FACE_COL['N'] if z <= 67 else SKIN)
    # obi knot proud of the obi (y 11-12), tails hanging to z 40
    for z in range(46, 52):
        for x in range(25, 35):
            edge = x in (25, 34) or z in (46, 51)
            put(x, 12, z, BELT_DK if edge else BELT_C)
            if not edge:
                put(x, 11, z, BELT_LT)
    for (a, b, z0) in ((22, 26, 40), (30, 35, 41)):
        for z in range(z0, 46):
            for x in range(a, b + 1):
                put(x, 12, z, BELT_DK if x in (a, b) or z == z0 else BELT_C)
    # furoshiki bundle on the back: x 19..40, y 35..45, z 41..58, knot z 58..64
    cx, cz = 29.5, 49.5
    for z in range(41, 59):
        t = (z - cz) / 9.0
        hx = 11.0 * np.sqrt(max(0.0, 1 - (max(t, -0.92) ** 2) * 0.5))
        dep = 10.5 * np.sqrt(max(0.0, 1 - (t ** 2) * 0.55))
        for x in range(W):
            dx = abs(x + 0.5 - cx)
            if dx > hx:
                continue
            dd = dep * np.sqrt(max(0.0, 1 - (dx / max(hx, 0.5)) ** 4))
            yb = 35 + int(round(dd))
            for y in range(35, yb + 1):
                c = BUNDLE_C if (x + z) % 5 else BUNDLE_MID
                if (y == yb or dx > hx - 1.5) and _bundle_cream(x, z):
                    c = BUNDLE_CREAM
                put(x, y, z, c)
    for z in range(58, 65):
        half = 6.5 if z < 61 else 4.0
        for x in range(W):
            dx = abs(x + 0.5 - cx)
            if dx <= half:
                for y in range(35, 41 if z < 61 else 39):
                    put(x, y, z, BUNDLE_MID if z < 61 else BUNDLE_KNOT)
    for xa in ((23, 26), (33, 36)):                                   # knot ears
        for x in range(xa[0], xa[1] + 1):
            for z in (64, 65):
                for y in (36, 37):
                    put(x, y, z, BUNDLE_KNOT)


HOOD_TONES = ((40, 61, 104), (44, 67, 114), (48, 73, 122))


def _cube_tone(cx, cy, cz):
    h = (cx * 73856093) ^ (cy * 19349663) ^ (cz * 83492791)
    return HOOD_TONES[(h >> 3) % 3]


def recess_hood_rim(P, occ, col, cls, y_rim=10):
    """'D' cells (wrap inside the face box) sit back at the wrap opening (SIDE: wrap front y 9-10 above
    the brows), so the hair tuft stands in front of the wrap instead of sharing a plane."""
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


# SIDE: front of the wrap beside the brows (outside the face box) comes forward above the eyes
WRAP_FRONT = {95: 11, 94: 13, 93: 15, 92: 17}


def restore_wrap_brim(P, occ, col, cls):
    """the profile cut (y < CHEEK_BACK outside the face box) also removed the wrap brim beside the brows,
    which the sheet SIDE shows coming forward to y 11-17 at z 92-95; put it back where the sheet FRONT has
    the wrap."""
    for z, yf in WRAP_FRONT.items():
        e = P.row_edge(z)
        if e is None:
            continue
        for x in list(range(0, e[0])) + list(range(e[1] + 1, W)):
            ys = np.nonzero(occ[x, CHEEK_BACK:, z])[0]
            if not len(ys):
                continue
            for y in range(yf, CHEEK_BACK + ys[0]):
                occ[x, y, z] = True; cls[x, y, z] = 1
                col[x, y, z] = np.array(HOOD_C, float)


def snap_wrap_top(P, occ, col, cls, z0=105):
    """the pipeline leaves the face strip region (up to FACE_ZR[1] + 9) unsnapped, so above the face the wrap
    showed a one-voxel staircase next to the 3x3x3 cubes; snap the wrap there to cubes as well."""
    k = 3
    for x0 in range(0, W, k):
        for y0 in range(0, 27, k):
            for zc in range(z0, H, k):
                sl = (slice(x0, x0 + k), slice(y0, y0 + k), slice(zc, min(zc + k, H)))
                o = occ[sl]
                if not o.any() or (P.RESERVED[sl] & o).any() or (o & (cls[sl] != 1) & (cls[sl] != 0)).any():
                    continue
                if o.mean() >= 0.5:
                    occ[sl] = True; cls[sl] = 1; col[sl] = np.array(HOOD_C, float)
                else:
                    occ[sl] = False


def hood_tones(P, occ, col, cls, z0):
    """flat cloth cubes for the wrap (3x3x3 cube = one tone, soft seams) instead of the hair-style
    lit-top / dark-bottom bands, which read as horizontal stripes on cloth."""
    Z = np.arange(H)[None, None, :]
    hood = occ & (cls == 1) & (Z >= z0) & ~P.RESERVED
    xs, ys, zs = np.nonzero(hood)
    for x, y, z in zip(xs, ys, zs):
        t = np.array(_cube_tone(x // 3, y // 3, z // 3), float)
        f = 1.0
        if z % 3 == 2: f *= 1.05
        elif z % 3 == 0: f *= 0.95
        if x % 3 == 0: f *= 1.02
        elif x % 3 == 2: f *= 0.97
        col[x, y, z] = t * f


RENDER_GAIN = 1.056                # voxkit.core.render: front face of an unshadowed voxel = 1.056 x palette


def sample_hair_cells(P, occ, col):
    """front voxel of every 'k' face-map cell (tuft, brows, side locks, lid lines) takes the sheet FRONT
    cell median / render gain (the sheet hair is pixel-art cubes; mixed cells keep their own tone)."""
    cells = [(x, z) for (x, z), ch in P.FACE_COLS.items() if ch == 'k']
    ref = P.sheet_front_cells(sorted({z for _, z in cells}), sorted({x for x, _ in cells}))
    for x, z in cells:
        ys = np.nonzero(occ[x, :, z])[0]
        if len(ys):
            col[x, ys[0], z] = np.clip(ref[(x, z)] / RENDER_GAIN, 0, 255)


BROWN_TONES = ((42, 30, 24), (50, 36, 29), (58, 42, 34))


def hair_mass(P, occ, col, cls, front):
    """behind every 'k' face cell the hair is dark brown through to the wrap (tuft: y < 10 at z >= 96;
    brow locks: up to the wrap brim; side locks: up to CHEEK_BACK), so the SIDE / 3/4 views show brown
    hair, not wrap-navy, at the hair silhouette.  Front voxels keep their sampled sheet colour."""
    for (x, z), ch in P.FACE_COLS.items():
        if ch != 'k':
            continue
        ylim = 10 if z >= 96 else WRAP_FRONT.get(z, CHEEK_BACK)
        for y in np.nonzero(occ[x, :ylim, z])[0]:
            if front[x, y, z] or P.RESERVED[x, y, z]:
                continue
            col[x, y, z] = np.array(BROWN_TONES[(x + y + z) % 3], float)
            cls[x, y, z] = 6


def clear_outside(P, occ):
    """'.' face-map cells beside the mask (sheet background) carry no voxels at all."""
    for z, row in FACE_MAP.items():
        if z < 75:
            continue
        for i, ch in enumerate(row):
            if ch == '.':
                occ[FACE_X0 + i, :, z] = False


def late_props(P, occ, col, cls):
    clear_outside(P, occ)
    front = np.zeros(occ.shape, bool)
    for (x, z) in P.FACE_COLS:
        ys = np.nonzero(occ[x, :, z])[0]
        if len(ys):
            front[x, ys[0], z] = True
    sample_hair_cells(P, occ, col)
    recess_hood_rim(P, occ, col, cls)
    restore_wrap_brim(P, occ, col, cls)
    snap_wrap_top(P, occ, col, cls)
    hair_mass(P, occ, col, cls, front)
    hood_tones(P, occ, col, cls, 66)


def post_sanitize(P, occ, col):
    lab, n = nd.label(occ)
    if n > 1:
        sizes = nd.sum(np.ones_like(lab), lab, range(1, n + 1))
        keep = 1 + int(np.argmax(sizes))
        drop = occ & (lab != keep)
        occ[drop] = False
