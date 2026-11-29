"""Character config: Ran (嵐) - elite staff 6, former disaster-rescue clerk (VOX per docs/systemdesign/character-vox-spec.md).

Grid derived from the sheet's FACE texel (see GRID_NOTES), not fixed at 120.
"""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'ran', ''
SHEET = sheet_path('6_ran_apose.jpg')

GRID_NOTES = """face texel: eye = 6 cells (sclera 2 + iris 4) = 21.5 px, highlight 1 cell = 3.6 px, brow 2 cells = 7.5 px,
eye-to-eye 22 cells = 79.5 px  ->  3.6 px / cell.  Figure 452 px (hair top y 35 .. boot sole y 487)  ->  452 / 3.587 = 126 voxels
(42 hair cubes).  W = 66 (22 cubes; the face is symmetric about the cell boundary x=32, MIRROR_SUM 63), D = 57 (19 cubes:
SIDE spans the lamp .. blanket roll = 52 cells)."""
S = 452.0 / 126.0
GRID = (66, 57, 126)
W, D, H = GRID
CXV = 32.0
CX = 32
MIRROR_SUM = 63
FRONT = dict(cx=203.0, ground=487.0)
BACK = dict(cx=586.0, ground=487.0)
SIDE = dict(front=871.8, yoff=6.0, ground=487.0)
HEAD_Z = 82
TORSO_Z = (40, 82)
SLEEVE = dict(half=18.5, y0=14, y1=44, cuff_y=(18, 40), hand_y=(18, 40))
BUN = None
PIN = None
YF = 8
CHEEK_BACK = 16
SMOOTH = 1.5
FACE_HALF = 13
FACE_X = (19, 44)
FACE_ZR = (85, 109)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]

PROP_ZONE = None
BOW = None
CROWN = dict(cz=112.0, p=2.4)
BANG_Y = ((106, 5), (100, 6), (99, 7))
FOREHEAD_Z = 100
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 85
BANG_CLEAR_Y = 5
EARS = dict(z=(0, 0), y=(26, 31))
PROTECT = []
COMPARE = dict(x=(14, 50), z=(76, 126), y=(0, 42))
HEAD_CUT_Z = 76
TITLE_ZH = '嵐 Ran'
SHEET_CROP = (60, 15, 1090, 520)
SANITIZE = dict(soft_z=(88, 100), side_zone=(88, 100, 34), wood_z0=400)
HAIR_SNAP_Z0 = 80
HAIR_FINAL_Z0 = 80
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'BbLIHhi'
SOFT_CH = 'PpMm'
NECK_SAMPLE = False

FACE_COL = {
    's': (237, 188, 150), 't': (214, 163, 125), 'u': (170, 116, 81),
    'B': (50, 32, 20), 'b': (90, 62, 44), 'L': (34, 20, 13),
    'W': (232, 224, 217), 'I': (39, 24, 29), 'i': (58, 36, 28),
    'H': (250, 248, 246), 'h': (150, 132, 120),
    'P': (224, 145, 119), 'p': (222, 160, 135),
    'M': (190, 112, 92), 'm': (216, 150, 124),
    'N': (190, 135, 100), 'c': (60, 66, 90),
    'g': (202, 185, 175),
}
FACE_COL['d'] = (20, 14, 11)
FACE_COL['i'] = (86, 56, 37)
FACE_COL['h'] = (130, 112, 100)
FACE_COL['g'] = (176, 168, 162)
FACE_COL['u'] = (150, 104, 76)
_LIFT = 1.03          # the soft renderer lifts front-facing colours by ~3 %: authored colours are pre-divided
FACE_COL = {k: tuple(int(round(min(255, v / _LIFT))) for v in c) for k, c in FACE_COL.items()}
HAIR_C = (44, 31, 20)
SKIN = FACE_COL['s']
FACE_X0 = 19
FACE_MAP = {
    109: "ddddddddddddddddddbbdddddd",
    108: "kkkkkdddddddddddduuukkkkkk",
    107: "kkkkkkkkkkkkkkkkkuuukkkkkk",
    106: "kkkkkkkkkkkkkkkkktttukkkkk",
    105: "kkkkkkttkkkkkkkttttttkkkkk",
    104: "kkkkkkttkkkkkkkttttttuuukk",
    103: "kkkBBBbskkkkkkttsBbbbbbBkk",
    102: "kkkBBBBBkkkkkttttBBBBBBBkk",
    101: "kkttttttkkkkttttttttttttkk",
    100: "ktttttttkkktttsssttttttttt",
    99: "tuLLLLLskkktttssssLLLLLLuu",
    98: "uLLLLLLLtttttssssuLLLLLLLt",
    97: "kLggIIIHssssssssssIIIHggLL",
    96: "tLWWIIIhssssssssssIIIhWWLL",
    95: "tuWWIIIIssssssssssIIIIWWut",
    94: "ttWWIIIIssssssssssIIIIWWtt",
    93: "ttWWiiiissssssssssiiiiWWtt",
    92: "ttWWiiiissssssssssiiiiWWtt",
    91: "PPPPsssssssssssssssssPPPPt",
    90: "PPPPsssssssssssssssssPPPPt",
    89: "PPPPsssssssssssssssssPPPPt",
    88: "ttttssssssmMMMMmsssssttttu",
    87: "tttsssssssstttsssssssttttb",
    86: "ktttsssssssssssssssssstttk",
    85: "kkstssssssssssssssssttttkk",
}
SIDE_Y0 = 6
SIDE_MAP = {
    100: "..sssss.",
    99:  "..sssss.",
    98:  "..ssssss",
    97:  "..ssssss",
    96:  "..ssssss",
    95:  "..ssssss",
    94:  "..ssssss",
    93:  "..ssssss",
    92:  "..ssssss",
    91:  "..ssssss",
    90:  "..ssssss",
    89:  "..ssssss",
    88:  "..ssssss",
    87:  "..ssssss",
    86:  "..ssssss",
    85:  "..ssssss",
}
RIM_LOCK_ROWS = ()
FEATURE_CH = 'BbLWIHpPMm'
JAW_Y = {}
NECK_HALF = 4


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1)
    bg = np.array([232., 232., 231.])
    mask = np.abs(a - bg).sum(-1) > 50
    # the sheet's thin dashed guide lines (horizontal, 2-3 px): vertical opening of 6 rows drops them
    mask = nd.binary_opening(mask, structure=np.ones((6, 1)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    brown = (r > b + 8) & (lum < 100)
    c[mask & brown] = 1                                                     # hair (and dark mud / boots: harmless below the head)
    c[mask & (lum < 62) & ((mx - mn) < 22)] = 1                             # black strap / lamp / gloves
    c[mask & (b > r + 12) & (lum < 125) & (c != 1)] = 2                     # storm-navy
    c[mask & (r > 150) & (r - b > 90) & (g > 60) & (g < 150) & (r - g > 40)] = 3   # hi-vis orange
    c[mask & (r > 200) & (g > 140) & (r - b >= 40) & (r - g >= 22) & (b > 90)] = 4   # skin
    c[mask & (r > 205) & (r - g > 70) & (g > 110) & (r - b >= 70)] = 7
    c[mask & (lum > 195) & ((mx - mn) < 30) & (c == 8)] = 5                # white (pouch, lamp cross)
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    # panel dividers (vertical dashed) sit outside the grid; clip anyway
    m[:, 398:403] = False
    m[:, 766:775] = False
    # the blanket roll's right end peeks out behind the character's left shoulder in the FRONT view only: cut it from
    # the front silhouette so it is not extruded through the whole body depth (the roll stays in the BACK / SIDE views)
    w = np.zeros(m.shape, bool); w[180:290, 262:330] = True
    lum = img.mean(-1); sat = img.max(-1) - img.min(-1)
    roll = w & (lum > 60) & (lum < 215) & (sat < 28) & (img[..., 2] <= img[..., 0] + 6)
    roll = nd.binary_dilation(roll, iterations=1)
    m = m & ~(roll & w)
    m = nd.binary_opening(m, structure=np.ones((3, 3)))
    return m


LIGHT = 1.0 / 1.045


def cuffs_hands(P, occ, Fc):
    return occ, np.zeros((W, H), bool), np.zeros((W, H), bool)


ARM_COLS = list(range(3, 17)) + list(range(48, 66))


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    """forearms / gloves / hands: the side-view sheet (first-aid kit, mud) bleeds onto both arms -> colour these straight
    from the sheet FRONT cells (the arms are separate columns in the front view)."""
    cells = P.sheet_front_cells(range(34, 75), range(3, 66))
    occ0 = occ
    bg = np.array((232., 232., 231.))
    pad = np.pad(occ, 1)
    lat = (~pad[2:, 1:-1, 1:-1]) | (~pad[:-2, 1:-1, 1:-1])      # exposed to +X or -X
    for x in ARM_COLS:
        step = 1 if x < 32 else -1
        for z in range(34, 75):
            xs = np.nonzero(occ[x, :, z] & (lat[x, :, z] | (x <= 12) | (x >= 55))  & (np.arange(D) <= 38))[0]
            if not len(xs):
                continue
            if z < 44 and 52 <= x <= 56:
                continue                                   # the kit box covers this (props)
            if z >= 56:
                col[x, xs, z] = P.jitter(np.array((29., 35., 57.)), x, 0, z, 0.05); cls[x, xs, z] = 2
                continue                                   # sleeve above the cuff: one clean storm-navy
            xx = x
            while np.abs(cells[(xx, z)] - bg).sum() < 45 and 3 <= xx + step < 66:
                xx += step                                 # partial cell at the silhouette edge -> nearest inner cell
            c = cells[(xx, z)]
            col[x, xs, z] = c
            lum = c.mean()
            cls[x, xs, z] = 4 if (c[0] > c[2] + 40 and lum > 120) else (1 if lum < 70 else 2)


KIT = dict(x=(43, 56), y=(12, 26), z=(28, 41))


def props(P, occ, col):
    """first-aid kit hanging from the character's left (+X) hand: a white box, red cross on the front, back and +X faces."""
    x0, x1 = KIT['x']; y0, y1 = KIT['y']; z0, z1 = KIT['z']
    occ[x0 + 10:, :, 26:40] = False           # the old hull lump of the kit
    white = np.array((226., 224., 221.)); edge = np.array((188., 188., 187.)); red = np.array((172., 38., 38.))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                nedge = (x in (x0, x1)) + (y in (y0, y1)) + (z in (z0, z1))
                occ[x, y, z] = True
                col[x, y, z] = edge if nedge >= 2 else white
    def cross(u, v, u0, v0):                 # cross cells: 7 span, 3 thick, centred on (u0, v0)
        for a in range(-3, 4):
            for b in range(-1, 2):
                yield u0 + a, v0 + b
                yield u0 + b, v0 + a
    cxm = (x0 + x1) / 2.0; cym = (y0 + y1) / 2.0; czm = (z0 + z1) / 2.0
    # side-view sheet bleed (kit white/red) onto the legs: leg navy / mud from the front cells instead
    nav = P.sheet_front_cells(range(24, 46), range(14, 42))
    Xs, Ys, Zs = np.nonzero(occ[:, :, 22:46]); Zs = Zs + 22
    for x, y, z in zip(Xs, Ys, Zs):
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
            continue
        c = col[x, y, z]
        if (c.min() > 150) or (c[0] > c[2] + 60 and c[1] < 90):
            xx = min(max(x, 14), 41)
            col[x, y, z] = nav[(xx, z)] if z in range(24, 46) else col[x, y, z]
            if col[x, y, z].min() > 150: col[x, y, z] = (30., 38., 66.)
    for u, v in cross(0, 0, int(cxm), int(czm)):
        col[u, y0, v] = red; col[u, y1, v] = red             # front (-Y) and back (+Y) faces
    for u, v in cross(0, 0, int(cym), int(czm)):
        col[x1, u, v] = red                                   # +X face


def late_props(P, occ, col, cls):
    """headband (a one-voxel proud ring around the hair at z 108..115) with the front lamp (white cross), and the +X ear."""
    k = 1.0 / _LIFT
    band = np.array((34., 34., 37.)) * k; band_d = np.array((16., 16., 18.)) * k
    lamp = np.array((62., 62., 65.)) * k

    def put(x, y, z, c, kls=1):
        if 0 <= x < W and 0 <= y < D and 0 <= z < H:
            occ[x, y, z] = True; col[x, y, z] = c; cls[x, y, z] = kls
            P.RESERVED[x, y, z] = False

    snap = occ.copy()
    yb = int(np.nonzero(snap[:, :, 100:109].any((0, 2)))[0].max())     # back of the hair below the band: the band never goes past it
    for z in range(109, 117):
        foot = nd.binary_fill_holes(snap[:, :, z - 2:z + 1].any(2))
        ring = nd.binary_dilation(foot, structure=np.ones((3, 3), bool)) & ~foot
        ring[:, int(np.nonzero(snap[:, :, z].any(0))[0].max()) + 1:] = False      # flush with the hair at this height
        for x, y in zip(*np.nonzero(ring)):
            put(x, y, z, band_d if z <= 110 else band)
    # lamp: box x 25..35, y 1..8, z 110..119; its front face (y 1) is the sheet's own cells (white cross)
    cells = P.sheet_front_cells(range(110, 120), range(25, 36))
    for x in range(25, 36):
        for z in range(110, 120):
            for y in range(1, 9):
                put(x, y, z, lamp)
            put(x, 1, z, np.clip(cells[(x, z)] * k, 0, 255), 5 if cells[(x, z)].mean() > 150 else 1)
    # stray skin-coloured samples in the hair at the sides of the head -> hair brown
    Xs, Ys, Zs = np.nonzero(occ[:, :, 84:112]); Zs = Zs + 84
    for x, y, z in zip(Xs, Ys, Zs):
        if (x < 17 or x > 47) and not P.RESERVED[x, y, z]:
            c = col[x, y, z]
            if c[0] > c[2] + 28 and c[0] > 110:
                col[x, y, z] = P.jitter(np.array(HAIR_C, float), x, y, z, 0.12); cls[x, y, z] = 1
    # +X ear (character's left): skin box from the side view y 27..30, z 90..97, proud of the hair
    for y in range(27, 31):
        for z in range(90, 98):
            xs = np.nonzero(occ[:, y, z])[0]
            xo = int(xs.max()) if len(xs) else 58
            for x in range(xo - 1, xo + 2):
                c = FACE_COL['u'] if (y == 27 or z == 97) else FACE_COL['s']
                put(x, y, z, c, 4)


def post_sanitize(P, occ, col):
    """the lateral-feature scrub paints flat HAIR_C behind the face: give those voxels hair-cube tones."""
    flat = occ & (np.abs(col - np.array(HAIR_C, float)).max(-1) < 1.0)
    Zi = np.arange(H)[None, None, :] + np.zeros(occ.shape, int)
    flat &= Zi >= 80
    tones = [(54, 38, 28), (44, 31, 22), (62, 44, 34), (49, 35, 26), (38, 27, 19), (58, 41, 31)]
    for x, y, z in zip(*np.nonzero(flat)):
        t = tones[(x // 3 * 7 + y // 3 * 3 + z // 3 * 5) % len(tones)]
        col[x, y, z] = P.jitter(np.array(t, float), x, y, z, 0.05)


COMPARE_CROPS = {'front': (80, 25, 340, 495), 'back': (440, 25, 740, 495), 'left': (840, 25, 1070, 495)}
COMPARE_NOTE = ''
