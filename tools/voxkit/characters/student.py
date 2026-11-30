"""Character config: student (player_alt3).

Sheet: Jackson's T-pose turnaround converted to a 1152x864 elite-template narrow A-pose
(docs/concepts/elite-apose/15_student_apose.jpg). Grid from the sheet face texel / figure height.
"""
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from voxkit.paths import sheet_path

NAME, VERSION = 'student', ''
SHEET = sheet_path('15_student_apose.jpg')

# Hair tip y=43, sole / ground line y=497, height 454 px.
# Eye height ~19 px, width ~9-10 px. S = 454/117 = 3.880, close to Yayoi's 3.883 face texel.
# H=117 (39 hair cubes). W=60, D=48 (20 x 16 x 39 cubes).
S = 454.0 / 117.0
GRID = (60, 48, 117)
W, D, H = GRID
CXV = 30.0
CX = 30
MIRROR_SUM = 59
FRONT = dict(cx=222.0, ground=497.0)
BACK = dict(cx=597.0, ground=497.0)
SIDE = dict(front=912.0, yoff=6.0, ground=497.0)
HEAD_Z = 72
TORSO_Z = (16, 72)
SLEEVE = dict(half=16.0, y0=16, y1=32, cuff_y=(18, 30), hand_y=(18, 28))
BUN = None
PIN = None
YF = 8
CHEEK_BACK = 18
SMOOTH = 1.2
FACE_HALF = 14
FACE_X = (15, 44)
FACE_X0 = 15
FACE_ZR = (74, 102)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]
# Cut the front bow, lanyard and badge out of the hull; they are rebuilt by hand.
PROP_ZONE = dict(y_max=7, z=(36, 70))
BOW = None
CROWN = dict(cz=96.0, p=2.4)
BANG_Y = ((100, 5), (96, 6), (94, 7))
FOREHEAD_Z = 96
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 74
BANG_CLEAR_Y = 5
EARS = dict(z=(80, 89), y=(18, 23))  # mid-depth, just behind the cheek, eye-to-mouth height
PROTECT = []
COMPARE = dict(x=(14, 46), z=(70, 114), y=(5, 39))
HEAD_CUT_Z = 70
TITLE_ZH = '學生 Student'
SHEET_CROP = (60, 15, 1090, 520)
SANITIZE = dict(soft_z=(78, 96), side_zone=(78, 96, 30), wood_z0=200)
HAIR_SNAP_Z0 = 72
HAIR_FINAL_Z0 = 72
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'BbLIHhi'
SOFT_CH = 'PpMm'
FEATURE_CH = 'BbLWIHpPMm'
RIM_LOCK_ROWS = ()
JAW_Y = {}
NECK_HALF = 4
COMPARE_CROPS = {'front': (95, 20, 350, 510), 'back': (470, 20, 730, 510), 'left': (850, 20, 1070, 510)}
COMPARE_NOTE = '窄 A-pose 由 Jackson 的 T-pose 設計圖改姿勢；頭／髮／臉／識別證取自原圖。'

FACE_COL = {
    's': (210, 174, 145), 't': (188, 148, 122), 'u': (155, 115, 92),
    'B': (48, 24, 14), 'b': (90, 50, 36), 'L': (40, 22, 14),
    'W': (224, 210, 198), 'I': (50, 26, 16), 'i': (70, 36, 22),
    'H': (230, 220, 210), 'h': (130, 110, 100),
    'P': (220, 155, 135), 'p': (214, 165, 145),
    'M': (185, 140, 115), 'm': (160, 100, 90),
    'N': (200, 160, 130), 'c': (220, 210, 205),
    'g': (200, 180, 165),
    'e': (105, 78, 62),
}
HAIR_C = (28, 24, 18)
SKIN = FACE_COL['s']

# Cleaned map (30 columns, x=15..44). k=hair, s=skin, t=shade, I=eye, B=brow, P=blush, M=mouth.
# Eyes at x 21-22 / 36-37, z 84-88; blush z 82-84; tiny mouth z 76 centre. No authored brows (bangs cover them).
FACE_MAP = {
    102: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    101: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    100: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    99:  "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    98:  "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    97:  "kkkkkkkkkkkkkkkkkkkkeekkkkkkkk",
    96:  "kkkkkkkkkkkkkkkkkkkuueekkkkkkk",
    95:  "kkkkkkkkkeekkkkkkkttuuekkkkkkk",
    94:  "kkkkkkkkeuekkkkkkttttuekkkekkk",
    93:  "kkkeekketuekkkkkuttttuueuuekkk",
    92:  "kkkuekkketekkkktttssekkkeuekkk",
    91:  "kkettuukkkueektttsskkkuutueekk",
    90:  "kettttseeuuuuuttssseeuttttuuuk",
    89:  "utttttttttttttttsssstttttttttk",
    88:  "ssssssIIussssssssssseIIssssssk",
    87:  "ssssssIIussssssssssseIIssssssk",
    86:  "ssssssIIussssssssssseIIssssssk",
    85:  "ssssssIIussssssssssseIIssssssk",
    84:  "ssPPPPIIsssssttsssssuIIPPPPsse",
    83:  "ssPPPPtssssstuutsssssstPPPPstu",
    82:  "ssPPPPtssssstttssssssstPPPPstt",
    81:  "ssssssssssssssssssssssssssssss",
    80:  "ssssssssssssssssssssssssssssss",
    79:  "ssssssssssssssssssssssssssssss",
    78:  "sssssssssssssssssssssssssssuuu",
    77:  "sttssssssssssssssssssssssssttt",
    76:  "sstsssssssssssMMssssssssssstss",
    75:  "sssuuuuuuuuuuuuuuuuuuuuuuuuuss",
    74:  "sssstttttstuuuuuuuuutttttsssss",
}

SIDE_Y0 = 6
SIDE_MAP = {           # skin / shade / hair only — no eyes, brows or blush (exposure rule)
    # y:      678901234567890     (SIDE_Y0=6 .. 20). Cheek skin through y=17; ear at y=18-22.
    102: "kkkkkkkkkkkkkkk",
    101: "kkkkkkkkkkkkkkk",
    100: "kkkkkkkkkkkkkkk",
    99:  "kkkkkkkkkkkkkkk",
    98:  "kkkkkkkkkkkkkkk",
    97:  "kkkkkkkkkkkkkkk",
    96:  "kktkkkkkkkkkkkk",
    95:  "kkttkkkkkkkkkkk",
    94:  "kttsskkkkkkkkkk",
    93:  "ktssskkkkkkkkkk",
    92:  "ksssskkkkkkkkkk",
    91:  "ksssskkkkkkkkkk",
    90:  "kssssskkkkkkkkk",
    89:  "sssssstkkkkkkkk",
    88:  "sssssskkksss...",
    87:  "sssssskkkkss...",
    86:  "sssssskkksss...",
    85:  "sssssssssssss..",
    84:  "sssssssssssss..",
    83:  "sssssssssssss..",
    82:  "sssssssssssss..",
    81:  "sssssssssssss..",
    80:  "sssssssssssst..",
    79:  "sssssssssssst..",
    78:  "sssssssssssst..",
    77:  "ssssssssssstt..",
    76:  "ssssssssssttt..",
    75:  "sssssssssstttkk",
    74:  "ttsssssttttttkk",
}


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1)
    bg = np.array([217., 215., 220.])
    d_bg = np.abs(a - bg).sum(-1)
    mask = d_bg > 28
    # white garments sit close to the grey background; keep them if they are slightly off-grey
    white = (lum > 200) & ((mx - mn) < 35) & (d_bg > 8)
    mask = mask | white
    # drop thin guide lines
    mask = nd.binary_opening(mask, structure=np.ones((3, 1)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (lum < 80) & ((mx - mn) < 40)] = 1                         # hair
    c[mask & (r > 170) & (g > 125) & (r - b >= 30) & (r - g > 10)] = 4  # skin
    c[mask & (r > 130) & (r - g > 40) & (g < 120) & (b < 120)] = 3      # red collar / bow / cuffs
    c[mask & (r > 140) & (g < 130) & (b < 110) & (r - g > 25) & (lum > 80) & (lum < 180)] = 7  # orange lanyard
    c[mask & (b > r + 8) & (b > 40) & (r < 90) & (g < 100)] = 5         # navy shorts
    c[mask & (lum > 195) & ((mx - mn) < 35)] = 2                        # white shirt / socks / shoes
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    # drop the long horizontal guide lines only (do not wipe the white shoe soles at y~490-496)
    m[34:39, :] = False
    m[497:500, :] = False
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
    """Rebuild the body as solid z-band volumes: the white shirt, socks and shoes
    disappear from the hull (they sit too close to the grey sheet background).
    A-pose arms are built by hand and clamped to sleeve depth."""
    # drop leftover hull in the limb / torso bands; we refill them explicitly
    # (keep the head: z >= HEAD_Z)
    occ[:, :, 0:HEAD_Z] = False

    # shorts z 23-40
    _fill_box(occ, 17, 42, 8, 23, 23, 40, True)
    # shirt z 41-69, widening at the shoulders so the sleeves connect
    for z in range(41, 70):
        extra = 0 if z < 60 else int(round((z - 60) / 9.0 * 2.0))
        _fill_box(occ, 18 - extra, 41 + extra, 8, 24, z, z, True)
    # neck z 70-73
    _fill_box(occ, 22, 37, 10, 22, 70, 73, True)

    # two legs: socks z 9-22
    for x0, x1 in ((18, 27), (32, 41)):
        _fill_box(occ, x0, x1, 11, 21, 9, 22, True)
        # sneaker: heel/upper under the sock, stepped toe toward the front (smaller y), grey sole
        # heel block (z 3-8)
        _fill_box(occ, x0, x1, 13, 21, 3, 8, True)
        # toe steps (front = smaller y)
        _fill_box(occ, x0, x1, 11, 13, 6, 7, True)       # first step
        _fill_box(occ, x0, x1, 10, 13, 4, 5, True)
        _fill_box(occ, x0, x1, 9, 13, 3, 3, True)
        _fill_box(occ, x0, x1, 8, 13, 2, 2, True)        # toe tip of the upper
        # sole: slightly longer and wider, z 0-1
        _fill_box(occ, x0 - 1, x1 + 1, 7, 22, 0, 1, True)

    # A-pose arms, slim in Y (sleeve depth, not torso depth) so the side view is not a slab
    def _chamfer(x0, x1, y0, y1, z, deep=1):
        for d in range(deep):
            for xx, yy in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
                if 0 <= xx < W and 0 <= yy < D:
                    # knock off a (d+1) corner
                    for i in range(d + 1):
                        if 0 <= xx + (1 if xx == x0 else -1) * (d - i) < W and 0 <= yy + (1 if yy == y0 else -1) * i < D:
                            occ[xx + (1 if xx == x0 else -1) * (d - i), yy + (1 if yy == y0 else -1) * i, z] = False

    def _arm(sign):
        for z in range(37, 71):
            t = np.clip((68 - z) / 28.0, 0.0, 1.15)
            if sign < 0:
                xc = 16.5 + (6.0 - 16.5) * t
            else:
                xc = 43.0 + (53.0 - 43.0) * t
            if z >= 58:      # white sleeve
                half, y0, y1, ch = 4.4, 12, 20, 1
            elif z >= 54:    # red cuff
                half, y0, y1, ch = 4.0, 12, 20, 1
            elif z >= 48:    # forearm
                half, y0, y1, ch = 3.4, 13, 19, 1
            elif z >= 42:    # upper hand
                half, y0, y1, ch = 3.8, 13, 19, 1
            else:            # hand taper
                half, y0, y1, ch = 3.2, 13, 19, 1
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
    """Force flat z-band materials. Arms are identified by |dx| and z, not by leftover hull colour."""
    Z = np.arange(occ.shape[2])[None, None, :]
    X = np.arange(occ.shape[0])[:, None, None]
    ax = np.abs(X + 0.5 - CXV)
    scale, expo = _face_scale(occ)
    body = occ & (Z < HEAD_Z)
    shirt_c = np.array((226., 222., 218.))
    shorts_c = np.array((37., 40., 70.))
    socks_c = np.array((230., 228., 226.))
    shoes_c = np.array((236., 234., 232.))
    skin_c = np.array((210., 174., 145.))
    red_c = np.array((150., 45., 42.))
    shoes = body & (Z <= 8) & (Z >= 2) & (ax < 16)
    soles = body & (Z <= 1) & (ax < 16)
    socks = body & (Z >= 9) & (Z <= 22) & (ax < 16)
    shorts = body & (Z >= 23) & (Z <= 40) & (ax < 16)
    shirt = body & (Z >= 41) & (Z <= 69) & (ax < 16)
    neck = body & (Z >= 70) & (Z < HEAD_Z) & (ax < 10)
    arms = body & (ax >= 14.0)
    arm_skin = arms & (Z <= 53)
    arm_cuff = arms & (Z >= 54) & (Z <= 57)
    arm_sleeve = arms & (Z >= 58) & (Z <= 70)
    collar = shirt & (Z >= 68) & (Z <= 70) & (ax < 8)
    lab = np.full(occ.shape, -1, int)
    names = [shirt_c, shorts_c, socks_c, shoes_c, skin_c, red_c]
    lab[shirt] = 0
    lab[shorts] = 1
    lab[socks] = 2
    lab[shoes] = 3
    lab[neck] = 4
    lab[arm_skin] = 4
    lab[arm_sleeve] = 0
    lab[arm_cuff] = 5
    lab[collar] = 5
    for i, base in enumerate(names):
        m = (lab == i) & expo
        if m.any():
            col[m] = np.clip(base * scale[m][..., None], 0, 255)
        m2 = (lab == i) & occ & ~expo
        if m2.any():
            col[m2] = base * 0.9
    sole_c = np.array((176., 174., 172.))
    m = soles & expo
    if m.any():
        col[m] = np.clip(sole_c * scale[m][..., None], 0, 255)
    m2 = soles & occ & ~expo
    if m2.any():
        col[m2] = sole_c * 0.9


def props(P, occ, col):
    flatten(occ, col)
    _build_bow_lanyard_badge(P, occ, col)


def _front_y(occ, x, z, fallback=8):
    ys = np.nonzero(occ[x, :, z])[0]
    return int(ys[0]) if len(ys) else fallback


def _build_bow_lanyard_badge(P, occ, col):
    """Hand-built bow (two loops + knot), orange-red lanyard, and a badge sampled from the sheet."""
    red = np.array((150., 45., 42.))
    red_d = np.array((120., 32., 30.))
    orange = np.array((200., 90., 55.))
    orange_d = np.array((170., 70., 42.))
    yf = min(_front_y(occ, 30, 50), _front_y(occ, 30, 60), _front_y(occ, 29, 55))
    yf = max(0, yf)
    # two rectangular loops + a centre knot, as on the sheet
    for z in range(64, 69):
        for x in range(26, 29):          # left loop
            y = max(0, yf - 1)
            occ[x, y, z] = True
            col[x, y, z] = red if z >= 66 else red_d
        for x in range(32, 35):          # right loop
            y = max(0, yf - 1)
            occ[x, y, z] = True
            col[x, y, z] = red if z >= 66 else red_d
    for z in range(64, 68):              # knot
        for x in range(29, 32):
            occ[x, yf, z] = True
            col[x, yf, z] = red
    for z in range(62, 64):              # short drop under the knot
        for x in range(29, 32):
            occ[x, yf, z] = True
            col[x, yf, z] = red_d
    yp = max(0, yf - 1)
    # lanyard straps from the bow down to the badge
    for z in range(47, 63):
        for sx in (28, 31):
            occ[sx, yp, z] = True
            col[sx, yp, z] = orange
            if yp + 1 < D:
                occ[sx, yp + 1, z] = True
                col[sx, yp + 1, z] = orange_d
    # badge: sample the sheet (colourful swirl + PASS box), skip bg / navy shorts
    sh = P.sheet_front_cells(range(40, 47), range(24, 35))
    bg = np.array([217., 215., 220.])
    for (x, z), c in sh.items():
        c = np.asarray(c, float)
        if np.abs(c - bg).mean() < 12:
            continue
        if c[2] > c[0] + 12 and c[0] < 90:   # navy shorts peeking through
            continue
        occ[x, yp, z] = True
        col[x, yp, z] = np.clip(c, 0, 255)
        if yp + 1 < D:
            occ[x, yp + 1, z] = True
            col[x, yp + 1, z] = np.clip(c * 0.88, 0, 255)


# Rounded skull back from the sheet SIDE (hair y_max). Peaks at y=38 around
# z=96-102, then curves in toward the crown and in toward a short nape just
# above the collar. Replaces the old flat ceiling at y=35 (z=87-104).
_HAIR_YMAX = {
    116: 20, 115: 22, 114: 26, 113: 26, 112: 27,
    111: 30, 110: 32, 109: 34, 108: 35, 107: 36,
    106: 36, 105: 37, 104: 37, 103: 37, 102: 38,
    101: 38, 100: 38,  99: 38,  98: 38,  97: 38,
     96: 38,  95: 37,  94: 37,  93: 37,  92: 37,
     91: 37,  90: 37,  89: 36,  88: 36,  87: 36,
     86: 35,  85: 35,  84: 34,  83: 34,  82: 33,
     81: 33,  80: 33,  79: 32,  78: 32,  77: 32,
     76: 30,  75: 26,  74: 22,  73: 20,  72: 19,
}


def _hair_ymax(z):
    """Back of hair: a rounded skull curve from the SIDE sheet."""
    return _HAIR_YMAX.get(z, 20)


def _sculpt_round_back(occ, col, cls):
    """Make the back-of-head silhouette a round curve in SIDE, BACK and 3/4:
    extend hair out to the sheet's y_max (the old trim cut a flat wall at y=35),
    taper the rear X width so the back is an oval, not a billboard, and tuck
    the nape in toward the neck. Cube cuts at the silhouette are OK."""
    hair_c = np.array(HAIR_C, float)
    for z in range(72, H):
        ymax = _hair_ymax(z)
        lumz = col[:, :, z].mean(-1)
        sl = occ[:, :, z] & (lumz < 90)
        if not sl.any():
            continue
        ys = np.nonzero(sl.any(0))[0]
        y_now = int(ys.max())
        # trim anything past the rounded envelope
        if ymax + 1 < D:
            occ[:, ymax + 1:, z] = False
            col[:, ymax + 1:, z] = 0
        # extend backward to the envelope (add the missing bulge)
        if y_now < ymax:
            # width at the current rear face (search a few rows in case of a ragged edge)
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
                t = (y - y_now) / float(span)          # 0 at old back, 1 at new pole
                frac = np.sqrt(max(0.18, 1.0 - t * t)) # circular taper
                half = max(5.0, half0 * frac)
                xa = max(0, int(round(cx - half)))
                xb = min(W - 1, int(round(cx + half)))
                occ[xa:xb + 1, y, z] = True
                col[xa:xb + 1, y, z] = hair_c
                cls[xa:xb + 1, y, z] = 1
        # taper the last ~8 voxels of the back so SIDE/3/4 read as a round skull,
        # not a vertical wall. Do not touch the face / ear (y < 28).
        y_tip = min(ymax, D - 1)
        y_taper0 = max(28, y_tip - 8)
        # width just inside the taper zone, as the base
        base_xs = None
        for yy in range(y_taper0, 27, -1):
            xs = np.nonzero((occ[:, yy, z]) & (col[:, yy, z].mean(-1) < 90))[0]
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
            # circular: full width at y_taper0, tip width at y_tip
            frac = np.sqrt(max(0.0, 1.0 - t * t))
            half = half_tip + (half_in - half_tip) * frac
            xa = max(0, int(round(cx - half)))
            xb = min(W - 1, int(round(cx + half)))
            # shrink only (do not grow sideways here)
            if xa > 0:
                hair_l = occ[:xa, y, z] & (col[:xa, y, z].mean(-1) < 90)
                occ[:xa, y, z][hair_l] = False
                col[:xa, y, z][hair_l] = 0
            if xb + 1 < W:
                hair_r = occ[xb + 1:, y, z] & (col[xb + 1:, y, z].mean(-1) < 90)
                occ[xb + 1:, y, z][hair_r] = False
                col[xb + 1:, y, z][hair_r] = 0



def _fix_nape_white(occ, col, cls):
    """Back of the neck (z 70-76, y>=16) had shirt-white hull voxels: flatten
    only paints neck skin for z < HEAD_Z (70-71), and leftover nape voxels at
    z 72-76 sampled the white shirt. The sheet BACK shows hair down near the
    collar with a skin neck — no white band. Recolour pale nape voxels as skin,
    or as hair when they sit in the hair mass. Do not add/remove occupancy,
    and do not touch the face plane, collar (z<=69), or existing hair."""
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
        if r - min(g, b) > 40 and r > 130:  # red collar
            return False
        # skip warm skin highlights (shirt-white is desaturated)
        if max(r, g, b) - min(r, g, b) > 45 and r > g + 8:
            return False
        return True

    # Neck width only (shoulders / sleeve tops at z=70-71 stay shirt).
    # z>=72 extends a few voxels wider to catch side-nape whites.
    for z in range(70, 77):
        x0, x1 = (16, 45) if z >= 72 else (19, 42)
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
                if n_hair >= 2 or (z >= 76 and y >= 24):
                    col[x, y, z] = hair_c
                    cls[x, y, z] = 1
                else:
                    col[x, y, z] = skin_t if y >= 20 else skin
                    cls[x, y, z] = 4


def late_props(P, occ, col, cls):
    """Rounded back-of-head / nape, then the SIDE face/ear sculpt.
    3x3x3 cubes are kept where they still fit; the silhouette cut may clip a cube."""
    _sculpt_round_back(occ, col, cls)

    # --- side profile (Jackson: face was hidden, ear too far back) ---
    fx0, fx1 = FACE_X[0], FACE_X[1]          # 15, 44
    ear_y0, ear_y1 = EARS['y']               # 18, 23
    ear_z0, ear_z1 = EARS['z']               # 80, 89
    skin = np.array(SKIN, float)
    skin_t = np.array(FACE_COL['t'], float)
    skin_u = np.array(FACE_COL['u'], float)
    hair_t = np.array(HAIR_C, float)

    def _is_hair(x, y, z):
        return occ[x, y, z] and col[x, y, z].mean() < 90

    # Below the hair cap, drop anything outside the face width in front of the ear
    # (and the lower cheek), except a short temple sideburn.
    for z in range(74, 94):
        for y in range(0, ear_y0):
            sideburn = (88 <= z <= 93) and (14 <= y <= 17)
            if sideburn:
                continue
            occ[:fx0, y, z] = False
            col[:fx0, y, z] = 0
            occ[fx1 + 1:, y, z] = False
            col[fx1 + 1:, y, z] = 0
            # face-edge voxels behind the front plane must read as skin, not a hair curtain
            # (do not touch y == YF: that is the authored front FACE_MAP column)
            if z <= 87:
                for x in (fx0, fx1):
                    if occ[x, y, z] and y > YF:
                        col[x, y, z] = skin_t if y >= ear_y0 - 2 else skin
                        cls[x, y, z] = 4

    # short sideburn tuft (hair) just in front of the ear at temple / eye level
    for z in range(88, 94):
        for y in range(14, 18):
            for x in (fx0, fx0 + 1, fx1 - 1, fx1):
                if 0 <= x < W and y < D:
                    occ[x, y, z] = True
                    shade = 1.1 if z % 3 == 2 else (0.85 if z % 3 == 0 else 1.0)
                    col[x, y, z] = np.clip(hair_t * shade, 0, 255)
                    cls[x, y, z] = 1
            # a one-voxel proud lock so the tuft reads in profile
            if occ[fx0, y, z]:
                occ[fx0 - 1, y, z] = True
                col[fx0 - 1, y, z] = hair_t
                cls[fx0 - 1, y, z] = 1
            if occ[fx1, y, z]:
                occ[fx1 + 1, y, z] = True
                col[fx1 + 1, y, z] = hair_t
                cls[fx1 + 1, y, z] = 1

    # drop leftover ear / cheek protrusions from the old back-set ear (y 22-28)
    for z in range(74, 96):
        for y in range(ear_y1, 30):
            # keep hair that is part of the back cap (inside hair width); remove skin-like ears
            for sl in (slice(0, fx0), slice(fx1 + 1, W)):
                xs = np.nonzero(occ[sl, y, z])[0]
                if sl.start == 0:
                    xs = xs
                    base = 0
                else:
                    base = fx1 + 1
                for xi in np.nonzero(occ[sl, y, z])[0]:
                    x = (xi if sl.start == 0 else fx1 + 1 + xi)
                    if occ[x, y, z] and col[x, y, z].mean() >= 90:
                        occ[x, y, z] = False
                        col[x, y, z] = 0

    # trim the ear band to face width, then rebuild a 2-voxel-proud ear
    # (the hull was still wide at y>=18, which made a 6-voxel-thick ear)
    for z in range(74, 96):
        for y in range(ear_y0, ear_y1):
            occ[:fx0, y, z] = False
            col[:fx0, y, z] = 0
            occ[fx1 + 1:, y, z] = False
            col[fx1 + 1:, y, z] = 0
    for z in range(ear_z0, ear_z1):
        for y in range(ear_y0, ear_y1):
            for i, x in enumerate((fx0 - 2, fx0 - 1)):
                if 0 <= x < W:
                    occ[x, y, z] = True
                    if y == ear_y0 or z == ear_z0 or z == ear_z1 - 1:
                        c = skin_u if i == 0 else skin_t
                    elif i == 0:
                        c = skin_t
                    else:
                        c = skin
                    col[x, y, z] = c
                    cls[x, y, z] = 4
            for i, x in enumerate((fx1 + 2, fx1 + 1)):
                if 0 <= x < W:
                    occ[x, y, z] = True
                    if y == ear_y0 or z == ear_z0 or z == ear_z1 - 1:
                        c = skin_u if i == 0 else skin_t
                    elif i == 0:
                        c = skin_t
                    else:
                        c = skin
                    col[x, y, z] = c
                    cls[x, y, z] = 4

    _fix_nape_white(occ, col, cls)


def post_sanitize(P, occ, col):
    """Flatten hair to near-black, without recolouring front-face features or hair-edge antialias cells."""
    X = np.arange(occ.shape[0])[:, None, None]
    Y = np.arange(occ.shape[1])[None, :, None]
    Z = np.arange(occ.shape[2])[None, None, :]
    lum = col.mean(-1)
    # keep the authored front face (incl. hairline 'e' cells) so colour-diff stays honest
    face = ((X >= FACE_X[0]) & (X <= FACE_X[1])
            & (Z >= FACE_ZR[0]) & (Z <= FACE_ZR[1]) & (Y <= CHEEK_BACK))
    hair = occ & (lum < 90) & (Z >= 90) & ~face
    nape = occ & (lum < 70) & (Z >= 70) & (Z < 90) & ((Y > 20) | (np.abs(X + 0.5 - CXV) > 16))
    crown = occ & (Z >= 96) & (lum > 40) & ~face
    top = occ & (Z >= 100) & ~face
    hair = hair | nape | crown | top
    if not hair.any():
        return
    scale, expo = _face_scale(occ)
    dark = np.array((20., 16., 12.))
    lit = np.array((32., 28., 22.))
    pad = np.pad(occ, 1)
    te = occ & ~pad[1:-1, 1:-1, 2:]
    fe = occ & ~pad[1:-1, :-2, 1:-1]
    m_lit = hair & (te | fe)
    m_dark = hair & ~m_lit
    col[m_lit] = np.clip(lit * np.maximum(scale[m_lit], 0.9)[..., None], 0, 255)
    col[m_dark] = dark
