"""Character config: Alan (阿蘭) - elite staff 1, the former rival-chain clerk
(VOX built per docs/systemdesign/character-vox-spec.md).

Grid derived from the sheet's FACE texel (see notes under S), not fixed at 120.
"""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'alan', ''
SHEET = sheet_path('1_alan_apose.jpg')

# ------------------------------------------------------------------ grid / calibration
# Face texel: left/right eye outers are 23 px = 6 cells (2 sclera + 4 iris) -> 3.833 px/cell.
# Hair cubes on the BACK view are ~11.5 px = 3 voxels, same texel.
# Figure top y = 51, sole y = 498, height 448 px -> H = 448 / 3.829 = 117 (39 hair cubes).
# Eyes are symmetric about sheet x = 214.0, a cell *boundary* -> even W, CXV on the centre line.
S = 448.0 / 117.0
GRID = (60, 48, 117)             # 20 x 16 x 39 hair cubes
W, D, H = GRID
CXV = 30.0
CX = 30
MIRROR_SUM = 59                  # mirror of x is 59 - x (pair 29/30 sits on the centre line)
FRONT = dict(cx=214.0, ground=499.0)
BACK = dict(cx=584.0, ground=499.0)
SIDE = dict(front=868.0, yoff=4.0, ground=499.0)
HEAD_Z = 72
TORSO_Z = (14, 72)
SLEEVE = dict(half=17.0, y0=16, y1=34, cuff_y=(18, 32), hand_y=(18, 28))
BUN = None
PIN = None
YF = 8
CHEEK_BACK = 16
SMOOTH = 1.2
FACE_HALF = 14
FACE_X = (15, 44)
FACE_ZR = (75, 104)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]

PROP_ZONE = dict(y_max=6, z=(36, 58))   # badge / notebook / zipper sit on the vest; rebuilt if needed
BOW = None
CROWN = dict(cz=98.0, p=2.4)
BANG_Y = ((104, 5), (100, 6), (98, 7))
FOREHEAD_Z = 100
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 76
BANG_CLEAR_Y = 5
EARS = dict(z=(0, 0), y=(24, 30))     # ears are built by hand in late_props (ear_box)
PROTECT = []
COMPARE = dict(x=(14, 46), z=(70, 114), y=(5, 39))
HEAD_CUT_Z = 68
TITLE_ZH = '阿蘭 Alan'
SHEET_CROP = (60, 15, 1090, 520)
SANITIZE = dict(soft_z=(78, 96), side_zone=(78, 96, 30), wood_z0=200)
HAIR_SNAP_Z0 = 72
HAIR_FINAL_Z0 = 72
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'BbLIHhi'
SOFT_CH = 'PpMm'

# ------------------------------------------------------------------ face
FACE_COL = {
    's': (223, 173, 139), 't': (198, 148, 115), 'u': (150, 107, 80),
    'B': (45, 35, 29), 'b': (110, 82, 64), 'L': (52, 32, 20),
    'W': (227, 216, 210), 'I': (49, 34, 22), 'i': (58, 38, 26),
    'H': (239, 234, 233), 'h': (130, 122, 118),
    'P': (224, 148, 126), 'p': (220, 153, 126),
    'M': (118, 67, 42), 'm': (179, 126, 98),
    'N': (214, 164, 130), 'c': (220, 210, 205),
    'g': (202, 185, 175),
}
HAIR_C = (40, 40, 40)
SKIN = FACE_COL['s']
FACE_X0 = 15
# 30 columns, x = 15..44 (sheet face edges x 14.5 / 45.5); centre boundary between 29 and 30.  Regenerated from the
# sheet cell medians (nearest authored colour) and cleaned: skin is flat 's'; 't' only as the shadow directly under hair.
FACE_MAP = {
    104: "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    103: "kkkkkkkkkkkkkkkkktttttttkkkkkk",
    102: "kkkkkkkkkkkkkkkttssssssskkkkkk",
    101: "kkkkkktttkkkkkkttssssssstkkkkk",
    100: "kkkktttttkkkkktssssssssssttkkk",
    99: "kkkkssssskkkttssssssttssssskkk",
    98: "kkktssssskktssssssssssssssstkk",
    97: "kttssssssttssssssssssssssssstk",
    96: "ktsssssssssssssssssssssssssssk",
    95: "stsbBBBBBBssssssssssBBBBBBbsst",
    94: "sssBBBBBBBbssssssssbBBBBBBBsss",
    93: "sssbbbbbbbssssssssssbbbbbbbsss",
    92: "ssssssssssssssssssssssssssssss",
    91: "ssssggIIIIssssssssssIIIIggssss",
    90: "ssssWWhHIIsssssssssshHIIWWssss",
    89: "ssssWWIhIIssssssssssIhIIWWssss",
    88: "ssssWWIIIIssssssssssIIIIWWssss",
    87: "ssssWWIIIIssssssssssIIIIWWssss",
    86: "ssssWWIIIIssssssssssIIIIWWssss",
    85: "sssPPPssssssssssssssssssPPPsss",
    84: "ssPPPPPssssssssssssssssPPPPPss",
    83: "ssPPPPPsssssssttsssssssPPPPPss",
    82: "sssPPPssssssssssssssssssPPPsss",
    81: "ssssssssssssMmmmmMssssssssssss",
    80: "ssssssssssssstttssssssssssssss",
    79: "ssssssssssssssssssssssssssssss",
    78: "ssssssssssssssssssssssssssssss",
    77: "ssssssssssssssssssssssssssssss",
    76: "tttttttsstttttttttttttsstttttt",
    75: "cccccccttNNNNNNNNNNNNttccccccc",
}

SIDE_Y0 = 6
SIDE_MAP = {           # skin / shade / hair only — no eyes, brows or blush (exposure rule)
    102: "kkkkkkkk",
    101: "kkkkkkkk",
    100: "kktkkkkk",
    99:  "kktkkkkk",
    98:  "kkttkkkk",
    97:  "kktsskkk",
    96:  "kktsskkk",
    95:  "kktsskkk",
    94:  "kttssskk",
    93:  "..tssskk",
    92:  "..sssstk",
    91:  "..ssssst",
    90:  "..ssssst",
    89:  "..ssssst",
    88:  ".sssssst",
    87:  ".sssssst",
    86:  ".sssssst",
    85:  "ssssssst",
    84:  "sssssstt",
    83:  "sssssstt",
    82:  "sssssttt",
    81:  ".ssssttt",
    80:  ".ssssttt",
    79:  ".ssssttt",
    78:  "..sssttt",
    77:  "..sssttN",
    76:  "...ssttN",
}
RIM_LOCK_ROWS = ()
FEATURE_CH = 'BbLgWIiHhpPMm'
JAW_Y = {}                      # the sheet's jaw underside is flat (no chin recess)
NECK_HALF = 5
NECK_SAMPLE = False


# ------------------------------------------------------------------ sheet classification
def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1)
    bg = np.array([219., 216., 221.])
    d = np.abs(a - bg).sum(-1)
    warm_white = (lum > 200) & (r - b >= 4) & ((mx - mn) < 30)
    mask = (d > 36) | warm_white
    # drop the sheet's thin horizontal guide lines (near-uniform mid grey)
    for y in range(a.shape[0]):
        if mask[y].mean() > 0.25 and ((mx[y] - mn[y]) < 16).mean() > 0.7:
            if lum[y, mask[y]].std() < 10 if mask[y].any() else True:
                mask[y] = False
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (lum < 70) & ((mx - mn) < 28) & (b - r < 20)] = 1            # hair / belt / earpiece
    c[mask & (lum < 110) & (b > r + 15) & (b >= g)] = 10                   # navy trousers / shoes
    c[mask & (g > r + 28) & (b > r + 28) & (lum > 50) & (lum < 200)] = 2    # teal vest
    c[mask & (r > 170) & (g > 110) & (r - b >= 40) & (r - g >= 20)] = 4     # skin
    c[mask & (r > 200) & (r - g > 70) & (g > 110) & (r - b >= 70)] = 7      # blush (tighter than skin)
    c[mask & (lum > 185) & (r - b < 25) & (r - b >= 0) & ((mx - mn) < 35) & ~np.isin(c, (4, 7))] = 5  # shirt
    gold = mask & (r > 120) & (r - b > 30) & (g > b + 8) & (r - g < 55) & (lum > 90) & (lum < 210) & (c != 4) & (c != 7)
    c[gold] = 3
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    """reopen only the inter-leg gap (FRONT x 205-226, BACK x 574-592, y 375-498).
    The ground line had closed it; the generic hole-fill (meant for eye whites) sealed the gap.
    Limited to those boxes so antialiased leg edges stay in the silhouette."""
    m = mask.copy()
    for x0, x1 in ((205, 226), (574, 592)):
        m[375:499, x0:x1] &= (cls[375:499, x0:x1] > 0)
    # the ground guide (y 491-497) flares out beside the soles; clip to the three shoe boxes
    keep = np.zeros(m.shape[1], bool)
    for a, b in ((140, 285), (510, 655), (890, 990)):
        keep[a:b] = True
    m[491:498] &= keep[None, :]
    # the headset wire hangs beside the jaw in FRONT/BACK (px beyond the face edge at z 73-83) and widened the hull
    # there: below the ears the head is exactly as wide as the face (x 14.5 .. 45.5)
    zt, zb = int(SIDE['ground'] - 84 * S), int(SIDE['ground'] - 73 * S)
    for cx_ in (FRONT['cx'], BACK['cx']):
        m[zt:zb, int(cx_ - 15.5 * S) - 40:int(cx_ - 15.5 * S)] = False
        m[zt:zb, int(cx_ + 15.5 * S) + 1:int(cx_ + 15.5 * S) + 40] = False
    return m


# ------------------------------------------------------------------ hooks
LIGHT = 1.0 / 1.045


ARM_LO = {}            # arm column -> lowest sleeve (white) z; filled by cuffs_hands, used by paint_body
ARM_Y = (21, 32)       # SIDE sheet: sleeve y 21-32 (12 deep), forearm/hand y 22-31 (10 deep, under the sleeve)


def arm_cols():
    return list(range(0, 13)) + list(range(W - 13, W))


def cuffs_hands(P, occ, Fc):
    """short sleeves: white sleeve + slim skin forearm.  The hull keeps the full body depth in the arm columns
    (silhouette F x Sd), which made a flat slab in the side view; here the arm columns are clamped to the
    sheet's arm depth (y 21-33 sleeve, 21-32 forearm), the cuff line is smoothed across columns."""
    cuff = np.zeros((W, H), bool); hand = np.zeros((W, H), bool)
    lo = {}
    for x in arm_cols():
        shirt_z = [z for z in range(36, 80) if Fc[x, z] == 5]
        if shirt_z:
            lo[x] = min(shirt_z)
    # smooth the cuff line (median of neighbours) and make it identical across the two arms' columns of equal reach
    ARM_LO.clear()
    # the sheet's sleeve hem is one horizontal line (SIDE z 55); per-column detection is polluted by pale hand pixels
    ref_lo = int(np.median([v for v in lo.values() if v >= 50]))
    for x in arm_cols():
        ARM_LO[x] = ref_lo
    for x in arm_cols():
        skin_z = [z for z in range(28, 64) if Fc[x, z] == 4]
        zlo = ARM_LO.get(x)
        if zlo is not None:
            cuff[x, zlo:min(zlo + 2, H)] = True
        # nothing hangs below the hand
        if skin_z:
            occ[x, :, :min(skin_z)] = False
            for z in range(min(skin_z), (zlo if zlo is not None else 64)):
                if occ[x, :, z].any():
                    hand[x, z] = True
        # clamp to the arm depth
        zc = 30
        zs_cut = zlo if zlo is not None else 64
        occ[x, :ARM_Y[0], zc:HEAD_Z - 3] = False
        occ[x, ARM_Y[1] + 1:, zc:HEAD_Z - 3] = False
        occ[x, ARM_Y[1]:, zc:zs_cut] = False       # forearm: y <= 31
        occ[x, :ARM_Y[0] + 1, zc:zs_cut] = False   # forearm: y >= 22 (10 deep, centred under the 12-deep sleeve)
    # drop 1-2-voxel-wide isolated x-islands below the head (mask specks between arm and torso)
    for z in range(0, HEAD_Z):
        xs = np.nonzero(occ[:, :, z].any(1))[0]
        if len(xs) < 3:
            continue
        s = int(xs[0])
        for i, x in enumerate(list(xs[1:]) + [int(xs[-1]) + 2]):
            x = int(x)
            prev = int(xs[i]) if i < len(xs) else x
            if x != prev + 1:
                if prev - s + 1 <= 2:
                    occ[s:prev + 1, :, z] = False
                s = x
    # nothing beside the two shoes (stray ground-guide remnants)
    for z in range(0, 14):
        occ[:12, :, z] = False
        occ[43:, :, z] = False
    return occ, cuff, hand



def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    handc = np.array(SKIN, float) * 0.97
    white = np.array((226., 222., 216.))
    # solid arms: one skin tone below the cuff, one white above it (no sampled speckle / checkering)
    for x, zlo in ARM_LO.items():
        for z in range(0, HEAD_Z - 3):
            ys = np.nonzero(occ[x, :, z])[0]
            if not len(ys):
                continue
            if z < zlo and z >= 28:
                col[x, ys, z] = handc; cls[x, ys, z] = 4
            elif zlo <= z < zlo + 12:
                c = col[x, ys, z]
                teal = (c[:, 1] > c[:, 0] + 25) & (c[:, 2] > c[:, 0] + 25)
                col[x, ys[~teal], z] = white; cls[x, ys[~teal], z] = 5
    # stray black specks on the vest (headset wire / guide pixels sampled from the sheet): back to vest teal
    teal_c = np.array((30., 104., 116.))
    Zi = np.arange(H)[None, None, :]
    dark = occ & (col.mean(-1) < 60) & (Zi >= 56) & (Zi < 76)
    for x, y, z in zip(*np.nonzero(dark)):
        if not P.RESERVED[x, y, z] and not (37 <= z <= 40):
            col[x, y, z] = P.jitter(teal_c, x, y, z, 0.04); cls[x, y, z] = 2
    # collar / shirt V / neck: sampled straight from the sheet FRONT cells (the generic despeckle turned the thin
    # white placket teal).  Brown chin-shadow cells -> clean skin neck; white -> two flat whites; teal untouched.
    from PIL import Image
    ref = np.asarray(Image.open(SHEET).convert('RGB')).astype(float)
    neck = np.array(FACE_COL['N'], float)
    white_l = np.array((232., 229., 226.)); white_d = np.array((208., 205., 203.))
    for z in range(54, 77):
        for x in range(17, 43):
            cxp, cyp = P.B.px_front(x, z)
            h = S * 0.3
            c = np.median(ref[int(cyp - h):int(cyp + h) + 1, int(cxp - h):int(cxp + h) + 1].reshape(-1, 3), 0)
            r, g, b_ = c; lum = c.mean()
            if lum > 150 and r - b_ < 30 and abs(g - r) < 25:                 # white shirt
                new = white_l if lum > 205 else white_d; k = 5
            elif r > b_ + 28 and r > g + 12 and z >= 66 and 24 <= x <= 36:      # skin / chin-shadow neck
                new = neck; k = 4
            else:
                continue
            ys = np.nonzero(occ[x, :, z])[0]
            for y in ys[:2]:
                if not P.RESERVED[x, y, z]:
                    col[x, y, z] = new; cls[x, y, z] = k
    # shoes: darker navy on the lowest rows (sheet soles ~ y 460-498 -> z 0-11)
    shoe = np.array((30., 38., 56.))
    shoe_d = np.array((22., 28., 40.))
    for x, y, z in zip(*np.nonzero(occ & (np.arange(H)[None, None, :] <= 11))):
        if cls[x, y, z] in (0, 1, 8, 10) or col[x, y, z].mean() < 90:
            col[x, y, z] = P.jitter(shoe_d if z <= 3 else shoe, x, y, z, 0.04)
            cls[x, y, z] = 10
    # belt: a 2-voxel black band at the waist (sheet y ~ 348-358 -> z 37-40)
    belt = np.array((24., 26., 30.))
    for x, y, z in zip(*np.nonzero(occ & (np.arange(H)[None, None, :] >= 37) & (np.arange(H)[None, None, :] <= 40))):
        if abs(x + 0.5 - CXV) < 14 and 10 <= y <= 36:
            if cls[x, y, z] in (1, 2, 8, 10) or col[x, y, z].mean() < 80:
                col[x, y, z] = P.jitter(belt, x, y, z, 0.03)
                cls[x, y, z] = 1


def RESERVED_AT(P, x, y, z):
    return bool(P.RESERVED[x, y, z])


def props(P, occ, col):
    """gold zipper, name badge, pocket notebook — positions measured on FRONT."""
    img = np.asarray(__import__('PIL').Image.open(SHEET).convert('RGB')).astype(float)
    B = P.B

    def front_y(x, z):
        ys = np.nonzero(occ[x, :, z])[0]
        return int(ys[0]) if len(ys) else None

    def cell_px(x, z):
        cx, cy = B.px_front(x, z)
        h = S * 0.5
        return int(round(cx - h)), int(round(cx + h)), int(round(cy - h)), int(round(cy + h))

    def put(x, y, z, c):
        if 0 <= x < W and 0 <= y < D and 0 <= z < H:
            occ[x, y, z] = True
            col[x, y, z] = np.clip(np.array(c, float), 0, 255)

    gold = np.array((196., 162., 86.)) * LIGHT
    gold_d = gold * 0.75
    ink = np.array((40., 36., 32.))
    paper = np.array((220., 216., 210.)) * LIGHT
    # zipper: centre line x 29-30, z 42-62, 1 voxel proud of the vest
    for x in (29, 30):
        for z in range(42, 60):
            y0 = front_y(x, z)
            if y0 is None:
                continue
            put(x, y0 - 1, z, gold if (z % 2 == 0) else gold_d)
    # badge: sheet plate x 35-44, z 57-63 (+ logo bump x 38-42, z 64-65), viewer's right (character's left chest)
    for x in range(35, 45):
        for z in range(57, 66):
            if z >= 64 and not (38 <= x <= 42):        # plate x 35-44, z 57-63; the logo bump x 38-42, z 64-65
                continue
            x0, x1, ya, yb = cell_px(x, z)
            blk = img[ya:yb, x0:x1].reshape(-1, 3)
            if not len(blk):
                continue
            y0 = front_y(x, z)
            if y0 is None:
                continue
            med = np.median(blk, 0)
            # scratched-out X and the letters read darker than the gold plate
            dark = (blk.mean(-1) < 100).mean()
            c = ink if dark > 0.2 else np.array((192., 150., 88.)) * LIGHT
            put(x, y0 - 1, z, c)
            if dark > 0.2:
                put(x, y0, z, ink)
    # notebook peeking from the left-chest (viewer's right) pocket: x 37-43, z 51-53
    for x in range(37, 44):
        for z in range(51, 54):
            y0 = front_y(x, z)
            if y0 is None:
                continue
            x0, x1, ya, yb = cell_px(x, z)
            c = np.median(img[ya:yb, x0:x1].reshape(-1, 3), 0) * LIGHT
            if c.mean() > 140 or (c[0] > c[2] + 10):
                put(x, y0 - 1, z, paper if c[2] > 150 else c)


_SIDE_LAT = {}


def side_lat_map():
    """sheet SIDE head, sampled per voxel cell (y 6-40, z 76-100): 'k' hair, 's' skin; '.' = leave alone
    (earpiece / wire / background).  Used to colour the outer voxels of both head sides so that the lateral
    skin / hair boundary follows the sheet instead of the hull's sampled colours."""
    if _SIDE_LAT:
        return _SIDE_LAT
    from PIL import Image
    im = np.asarray(Image.open(SHEET).convert('RGB')).astype(float)
    for z in range(76, 101):
        for y in range(6, 41):
            cx = SIDE['front'] + (y + 0.5 - SIDE['yoff']) * S; cy = SIDE['ground'] - (z + 0.5) * S
            h = S * 0.36
            c = np.median(im[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
            r, g, b = c; l = c.mean()
            if l < 80:
                ch = 'k'
            elif r > b + 40 and r > g + 15:
                ch = 's'
            else:
                ch = '.'
            _SIDE_LAT[(y, z)] = ch
    # the earpiece / wire sit on skin: dark cells in this window are not hair
    for z in range(76, 90):
        for y in range(21, 28):
            if _SIDE_LAT[(y, z)] == 'k' and not (z >= 87 and y <= 22):
                _SIDE_LAT[(y, z)] = 's'
    return _SIDE_LAT


def lateral_surface(P, occ, col, cls):
    m = side_lat_map()
    skin = np.array(SKIN, float)
    for (y, z), ch in m.items():
        if ch == '.' or y < 6:
            continue
        for sgn in (1, -1):
            xs = np.nonzero(occ[:, y, z])[0]
            if not len(xs):
                continue
            xo = int(xs.max()) if sgn > 0 else int(xs.min())
            if P.RESERVED[xo, y, z] or (y < SIDE_Y0 + 8 and abs(xo - CX) < 18 and z >= 77 and sgn):
                if P.RESERVED[xo, y, z]:
                    continue
            if ch == 's':
                col[xo, y, z] = skin; cls[xo, y, z] = 4
            else:
                shade = 1.0 * (1.12 if z % 3 == 2 else (0.82 if z % 3 == 0 else 1.0)) * (1.05 if xo % 3 == 0 else (0.92 if xo % 3 == 2 else 1.0))
                col[xo, y, z] = np.array((46., 46., 48.)) * shade; cls[xo, y, z] = 1


def head_sides(P, occ, col, cls):
    """below the hair mass (z 84-93) the head is as wide as the face; outside the face columns only the ear box
    (x 10-14, y 24-29, z 84-92 — sheet FRONT ear x 9.5-14) and the short sideburn tuft (x 12-14, y 17-22,
    z 88-93, hair) exist.  Everything else the hull / hair snapping left there is removed."""
    hair_t = np.array((46., 46., 48.))
    skin = np.array(SKIN, float); skin_t = np.array(FACE_COL['t'], float)
    # z 76-93: the head is exactly as wide as the face (x 15-44); z 84-93 additionally carries the ear boxes
    occ[:15, :, 76:94] = False
    occ[45:, :, 76:94] = False
    for x in list(range(10, 15)) + list(range(45, 50)):
        m = (59 - x) if x >= 45 else x             # 10..14 from the outside in
        for z in range(88, 94):                    # sideburn tuft (hair)
            if m in (12, 13, 14):
                for y in range(17, 23):
                    occ[x, y, z] = True; col[x, y, z] = hair_t * (1.1 if z % 3 == 2 else 0.9); cls[x, y, z] = 1
        for z in range(84, 93):                    # ear box
            for y in range(24, 30):
                occ[x, y, z] = True
                col[x, y, z] = skin_t if (y == 24 or z == 92) else skin; cls[x, y, z] = 4
                P.RESERVED[x, y, z] = True


def late_props(P, occ, col, cls):
    """headset as on the sheet: a small black earpiece on the character's left ear (+X) and ONE 1-voxel wire
    running down and forward over the jaw to the collar.  No boom, no mic block."""
    black = np.array((28., 28., 30.))
    black_h = np.array((44., 44., 48.))

    def put(x, y, z, c, k=1):
        if 0 <= x < W and 0 <= y < D and 0 <= z < H:
            occ[x, y, z] = True
            col[x, y, z] = c
            cls[x, y, z] = k

    head_sides(P, occ, col, cls)
    lateral_surface(P, occ, col, cls)

    def outer_x(y, z):
        xs = np.nonzero(occ[:, y, z])[0]
        return int(xs.max()) if len(xs) else None

    # earpiece: 4 (y) x 4 (z) plate on the lower front of the ear, one voxel proud of it (x 50)
    for z in range(85, 89):
        for y in range(23, 27):
            for x in (48, 49, 50, 51):
                put(x, y, z, black if (y in (24, 25) and z in (86, 87)) else black_h)
    # wire: one voxel wide, from the plate bottom diagonally forward-down, lying on the surface
    pts = [(25, 84), (25, 83), (24, 82), (24, 81), (23, 80), (23, 79), (22, 78), (22, 77), (21, 76),
           (21, 75), (20, 74), (20, 73), (19, 72), (19, 71)]
    for y, z in pts:
        x = outer_x(y, z)
        if x is not None:
            put(x + 1, y, z, black)


COMPARE_CROPS = {'front': (95, 35, 345, 505), 'back': (470, 35, 720, 505), 'left': (840, 35, 1080, 505)}
COMPARE_NOTE = ''
