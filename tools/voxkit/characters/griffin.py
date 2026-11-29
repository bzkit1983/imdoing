"""Character config: Griffin (格里芬) - elite staff 4 (VOX art test, see character-vox-spec.md).

Grid derived from the sheet (see GRID_NOTES).  Garments are flat-shaded from the start (paint_body: material labels +
one base / shadow / highlight per material).  Horns, tail and the ears are built by hand from the sheet silhouettes."""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'griffin', ''
SHEET = sheet_path('4_griffin_apose.jpg')

GRID_NOTES = """sheet 1152 x 864.  Pitch measured by FFT: fine lattice 4.1-4.2 px, body blocks 8.9 px (2 cells), hair cubes 11.8 px (3 cells), blush / eye-white
squares ~ 3 cells.  Figure: horn tip y 52 .. boot sole y 498 = 446 px.  Hair cubes are 3 cells so the grid must be a multiple of 3:
446 / 105 = 4.248 px per cell (body block 8.9 px = 2.1 cells, hair cube 11.8 px = 2.8 cells) -> H = 105 (35 hair cubes).
W = 72: the arms reach +-120 px (+-28 cells) and the tail swings 34 cells out to +X; D = 63: the side view spans toe (y 855) .. tail tip (y 1115) = 61 cells."""
S = 446.0 / 105.0
GRID = (72, 63, 105)
W, D, H = GRID
CXV = 36.0
CX = 36
MIRROR_SUM = 71
FRONT = dict(cx=215.0, ground=498.0)
BACK = dict(cx=584.5, ground=497.0)
SIDE = dict(front=854.0, yoff=0.0, ground=500.0)
HEAD_Z = 73
TORSO_Z = (30, 73)
SLEEVE = dict(half=15.0, y0=20, y1=33, cuff_y=(20, 33), hand_y=(20, 33))
BUN = None
PIN = None
YF = 5
CHEEK_BACK = 20
SMOOTH = 1.2
FACE_HALF = 16
FACE_X = (20, 51)
FACE_X0 = 20
FACE_ZR = (73, 91)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]
PROP_ZONE = None
BOW = None
CROWN = dict(cz=96.0, p=2.4)
BANG_Y = ((91, 2), (88, 3), (85, 4))
FOREHEAD_Z = 99
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 73
BANG_CLEAR_Y = 2
EARS = dict(z=(0, 0), y=(20, 26))     # default ears() is a no-op; ears are built by hand in late_props from the sheet SIDE
PROTECT = []
COMPARE = dict(x=(0, 72), z=(62, 105), y=(0, 63))
HEAD_CUT_Z = 66
TITLE_ZH = '格里芬 Griffin'
SHEET_CROP = (60, 15, 1090, 520)
SANITIZE = dict(soft_z=(75, 90), side_zone=(75, 90, 34), wood_z0=400)
HAIR_SNAP_Z0 = 72
HAIR_FINAL_Z0 = 72
HAIR_K = 3
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'BLIg'
SOFT_CH = 'PMm'
NECK_SAMPLE = False
_LIFT = 1.03
FEATURE_CH = 'BLWIHPmgG'
JAW_Y = {}
NECK_HALF = 4
RIM_LOCK_ROWS = ()


def _horn(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1)
    yy = np.arange(a.shape[0])[:, None] * np.ones(lum.shape)
    xx = np.arange(a.shape[1])[None, :] * np.ones(lum.shape)
    zone = ((xx < 168) | ((xx > 255) & (xx < 400))) | ((xx > 440) & ((xx < 500) | (xx > 668)) & (xx < 720)) | (xx >= 928)
    return zone & (yy < 136) & (r > 100) & (r - b > 36) & (lum > 62) & (lum < 178)


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); sat = a.max(-1) - a.min(-1)
    bg = np.array([216., 212., 211.])
    mask = np.abs(a - bg).sum(-1) > 55
    yy = np.arange(a.shape[0])[:, None] * np.ones(lum.shape)
    mask &= ~((yy > 468) & (sat <= 9) & (lum > 140))                    # floor contact shadow
    mask = nd.binary_opening(mask, structure=np.ones((6, 1)))
    mask = nd.binary_opening(mask, structure=np.ones((1, 3)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (yy < 215) & (lum < 100) & (r - b >= 12)] = 1               # dark brown hair (head rows only)
    c[mask & (r > 185) & (g > 120) & (b > 85) & (r - b > 45) & (lum < 246)] = 4    # skin
    c[mask & _horn(a) & (c != 4)] = 7                                    # horns
    return mask, c


CLASSIFY = classify


def _tail_boxes():
    # (x0, y0, x1, y1) in sheet px.
    # FRONT is cut only (FRONT shows the tail on the character's left; BACK/SIDE/TOP agree on the right).
    # BACK: hanging tail under the backpack, swinging to the viewer's right (character's right).
    # SIDE: tail behind the pelvis, extending backward.
    return (282, 342, 372, 446), (598, 338, 720, 480), (1000, 322, 1130, 446)


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    hn = nd.binary_dilation(_horn(img) & mask, iterations=2)             # horns are rebuilt by hand
    m &= ~hn
    (fx0, fy0, fx1, fy1), (bx0, by0, bx1, by1), (sx0, sy0, sx1, sy1) = _tail_boxes()
    m[fy0:fy1, fx0:fx1] = False
    m[by0:by1, bx0:bx1] = False
    m[sy0:sy1, sx0:sx1] = False
    gz = int(FRONT['ground'] - 34 * S)                                      # the legs are parted by a 2-cell gap below the crotch
    m[gz:501, int(FRONT['cx'] - S + 0.5):int(FRONT['cx'] + S + 0.5)] = False
    m[gz:501, int(BACK['cx'] - S + 0.5):int(BACK['cx'] + S + 0.5)] = False
    m[470:, :] &= mask[470:, :]
    m[501:, :] = False
    return nd.binary_opening(m, structure=np.ones((3, 3)))


FACE_COL = {
    's': (233, 181, 145), 't': (208, 152, 118), 'u': (178, 122, 92), 'v': (142, 96, 66),
    'B': (60, 38, 26), 'L': (34, 21, 14),
    'W': (240, 236, 232), 'I': (48, 28, 20),
    'H': (246, 243, 240),
    'P': (224, 150, 125), 'M': (150, 92, 66), 'm': (190, 130, 100),
    'N': (200, 150, 118), 'c': (110, 100, 70), 'g': (82, 68, 60), 'G': (195, 181, 173),
}
FACE_COL = {k_: tuple(int(round(min(255, v / _LIFT))) for v in c) for k_, c in FACE_COL.items()}
HAIR_C = (64, 43, 34)
SKIN = FACE_COL['s']
FACE_MAP = {
    91: "kkkkkkkkkkkkkkkktsskkkkkkkkkkkkk",
    90: "kkkkkkkkkkkkkkssssttuukkkkkkkkkk",
    89: "kkkkkksskkkkkustssstttkkkkkkkkkk",
    88: "kkkkuttskkkkutsssstssskkkkkkkkkk",
    87: "kkktttuukkkkstttuuukkkkkkkkkkkkk",
    86: "kkkBBBBBBuutstttBBBBBButkkkkkkkk",
    85: "kuuBBBBBBuutttttBBBBBBttkkkkkkkk",
    84: "kuututtuttttttsttvvvttttvkkkkkkk",
    83: "kuttWGLggttssssssLLGWWttukkkkkvv",
    82: "kttsWWIIIssssssssIIIWWsttkkkkkvu",
    81: "kttsWWIIIssssssssIIIWWsttvkkkkvu",
    80: "kttsWWIIIssssssssIIIWWsttuvkkvuu",
    79: "kttsWWIIIssssssssIIIWWsstuvkkvuu",
    78: "tuuPPPssssssssssssstPPPuuvvvvuuu",
    77: "PuuPPPssssssssssssssPPuuuvvvvkkk",
    76: "tuuPPPssssssssssssssPPuuuvvvvkkk",
    75: "tuuPPPsssssMMMssssssPPuvvvvvvkkk",
    74: "suuPPPssssssssssssstuuuvvvvvvkkk",
    73: "suuPPPssssssssssssstPPuvvvvvvkks",
}
SIDE_Y0 = 3
SIDE_MAP = {z: "..sssssssssssssss" for z in range(73, 86)}


def _raw():
    from PIL import Image
    return np.asarray(Image.open(SHEET).convert('RGB')).astype(float)


def cuffs_hands(P, occ, Fc):
    """arm clamp (checklist item): the hull keeps the TORSO depth (y 9..33) in the columns beside the torso, which made a wide skin slab
    in the side view.  The sheet SIDE view: forearm / hand y 21..33 (13 deep, centred at 27.5), sleeve + shoulder pad y 20..34.  The arm's
    inner edge in the FRONT view is at |dx| ~ 13.5 below the shoulder, so every column with |dx| >= 13.5 (z 30..56) is the arm."""
    for x in range(W):
        a = abs(x + 0.5 - CXV)
        if a >= 13.5:
            occ[x, :21, 30:56] = False
            occ[x, 34:, 30:56] = False
        if a >= 15.0:
            occ[x, :20, 56:HEAD_Z] = False
            occ[x, 35:, 56:HEAD_Z] = False
    return occ, np.zeros((W, H), bool), np.zeros((W, H), bool)


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    ref = _raw()
    bg = np.array((216., 212., 211.))
    pad = np.pad(occ, 1)
    fe = ~pad[1:-1, :-2, 1:-1]; be = ~pad[1:-1, 2:, 1:-1]
    xe = ~pad[2:, 1:-1, 1:-1]; xm = ~pad[:-2, 1:-1, 1:-1]
    h = S * 0.3

    def med(fn, u, v):
        cx, cy = fn(u, v)
        return np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)

    def samp(fn, u, v, du):
        for i in range(4):
            c = med(fn, u + i * du, v)
            if np.abs(c - bg).sum() > 40 or i == 3:
                return c
    for x in range(W):
        du_f = 1 if x < CX else -1
        for z in range(0, HEAD_Z):
            for y in np.nonzero(occ[x, :, z])[0]:
                if fe[x, y, z]:
                    c = med(P.B.px_front, x, z)
                    if np.abs(c - bg).sum() <= 25:
                        c = samp(P.B.px_front, x, z, du_f)
                elif be[x, y, z]:
                    c = med(P.B.px_back, x, z)
                    if np.abs(c - bg).sum() <= 25:
                        c = samp(P.B.px_back, x, z, -du_f)
                elif xe[x, y, z] or xm[x, y, z]:
                    c = samp(P.B.px_side, y, z, 1)
                else:
                    continue
                col[x, y, z] = c


def props(P, occ, col):
    flatten(occ, col)


def flatten(occ, col):
    """flat-shaded garments: shirt, skin, forearm patch, trousers, trouser cuff, boots, metal each get ONE base colour (median
    of their front-facing voxels) scaled by the face they show (front 1.0, top 1.08, +X 1.06, -X 0.86, back 0.84, bottom 0.74).
    Straps, belt, bag, badge and the shoulder pad keep their per-cell sampling."""
    Z = np.arange(occ.shape[2])[None, None, :]
    X = np.arange(occ.shape[0])[:, None, None]
    Y = np.arange(occ.shape[1])[None, :, None]
    pad = np.pad(occ, 1)
    fe = occ & ~pad[1:-1, :-2, 1:-1]; be = occ & ~pad[1:-1, 2:, 1:-1]
    xe = occ & ~pad[2:, 1:-1, 1:-1]; xm = occ & ~pad[:-2, 1:-1, 1:-1]
    te = occ & ~pad[1:-1, 1:-1, 2:]; bt = occ & ~pad[1:-1, 1:-1, :-2]
    expo = fe | be | xe | xm | te | bt
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    lum = col.mean(-1); sat = col.max(-1) - col.min(-1)
    ax = np.abs(X + 0.5 - CXV)
    low = expo & (Z < HEAD_Z)
    arm = low & (ax >= 13.5) & (Z >= 30)
    leg = low & (ax < 26) & (Z < 30)
    torso = low & (ax < 13.5) & (Z >= 30) & ~((Y >= 34) & (Z >= 41))
    green = (g > r * 1.02) & (g >= b) & (lum < 150)
    orange = (r > g * 1.45) & (r > 120) & (lum > 80)
    skin = (r > g * 1.1) & (g > b * 1.12) & (lum > 135)
    metal = (sat < 30) & (lum > 95)
    names = ['shirt', 'skin', 'patch', 'pants', 'pcuff', 'boot', 'metal', 'pad']
    lab = np.full(occ.shape, -1, int)
    L = {n: i for i, n in enumerate(names)}
    # arms: upper sleeve green, forearm skin / patch / green cuff
    lab[arm & (Z >= 56) & green] = L['shirt']
    lab[arm & (Z >= 56) & ~green & skin & (Z < 60)] = L['skin']
    lab[arm & (Z < 56) & green] = L['shirt']
    lab[arm & (Z < 56) & ~green & orange] = L['patch']
    lab[arm & (Z < 56) & ~green & ~orange & skin] = L['skin']
    # shirt on the torso (collar skin, straps / buckle left alone)
    lab[torso & (Z >= 47) & green] = L['shirt']
    lab[torso & (Z >= 56) & skin & ~green & (ax < 6)] = L['skin']
    # legs by zone
    lab[leg & (Z < 13)] = L['boot']
    lab[leg & (Z >= 13) & (Z < 18)] = L['pcuff']
    lab[leg & (Z >= 18) & (Z < 31)] = L['pants']
    lab[torso & (Z >= 30) & (Z < 41) & (ax < 14.5) & ~(metal) & (lab < 0) & (lum < 130) & (r < g * 1.45) & (r - b < 60)] = L['pants']
    lab[low & (ax < 14.5) & orange & (Z >= 30) & (Z < 50) & (lab < 0)] = L['pants']                 # the sheet's BACK view paints the tail across the seat: not ours
    lab[low & metal & (Z >= 14) & (ax < 17) & (Z < 50)] = L['metal']
    lab[low & metal & (Z >= 56) & (ax >= 12)] = L['pad']
    k3 = np.ones((3, 3, 3))
    k5 = np.ones((5, 5, 5))
    zone_arm = arm & (Z < 56) & (lab < 0)             # dark / odd arm cells (shadows, tail pixels): take the neighbours' material
    cnt5 = np.stack([nd.convolve((lab == i).astype(float), k5, mode='constant') for i in (L['skin'], L['patch'], L['shirt'])], -1)
    pick = np.array([L['skin'], L['patch'], L['shirt']])[np.argmax(cnt5, -1)]
    lab = np.where(zone_arm & (cnt5.max(-1) > 0), pick, lab)
    for _ in range(2):
        has = lab >= 0
        cnt = np.stack([nd.convolve((lab == i).astype(float), k3, mode='constant') for i in range(len(names))], -1)
        new = np.argmax(cnt, -1)
        lab = np.where(has & (cnt.max(-1) > 0), new, lab)
    kinds = [(fe, 1.0), (te, 1.08), (xe, 1.06), (xm, 0.86), (be, 0.84), (bt, 0.74)]
    for i, nm in enumerate(names):
        M = lab == i
        if M.sum() < 20:
            continue
        ref = M & fe
        v = col[ref if ref.sum() > 10 else M]
        base = np.median(v, 0)
        if nm == 'pcuff':
            base = base * 1.12
        print('  flat', nm, int(M.sum()), base.round(0))
        done = np.zeros(occ.shape, bool)
        for fm, f in kinds:
            sel = M & fm & ~done
            col[sel] = np.clip(base * f, 0, 255)
            done |= fm


def _cells_front(P, m):
    out = np.zeros((W, H), bool)
    mf = m.astype(float)
    for x in range(W):
        for z in range(H):
            out[x, z] = P.B.cell_stat(P.B.px_front, x, z, mf) > 0.4
    return out


def _cells_side(P, m):
    out = np.zeros((D, H), bool)
    mf = m.astype(float)
    for y in range(D):
        for z in range(H):
            out[y, z] = P.B.cell_stat(P.B.px_side, y, z, mf) > 0.4
    return out


def _round_box(occ, x0, x1, y0, y1, z, p=2.4):
    """fill the superellipse inscribed in the box [x0,x1] x [y0,y1] at height z."""
    cx, cy = (x0 + x1 + 1) / 2.0, (y0 + y1 + 1) / 2.0
    rx, ry = (x1 - x0 + 1) / 2.0, (y1 - y0 + 1) / 2.0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if abs((x + 0.5 - cx) / rx) ** p + abs((y + 0.5 - cy) / ry) ** p <= 1.0:
                occ[x, y, z] = True


def late_props(P, occ, col, cls):
    img = P.B.img
    M = P.B.MASK
    hornpx = _horn(img) & M
    HORN = np.array((158., 114., 70.)) / _LIFT
    hs_c, hs_w = _centreline(_zone(hornpx, 928, 1010), (952, 108), (988, 52))
    horns = np.zeros(occ.shape, bool)
    for (x0, x1), base, tip in (((255, 330), (276, 105), (308, 54)), ((90, 170), (138, 104), (126, 54))):
        hf_c, hf_w = _centreline(_zone(hornpx, x0, x1, 136), base, tip)
        horns |= _tube(hf_c, hf_w, hs_c, hs_w, 0.5, 1.4, 2.7, 1.0, 0.75)
    new = horns & ~occ
    occ |= new
    col[new] = HORN
    cls[new] = 7
    P.RESERVED[new] = False
    print('horn voxels', int(new.sum()))
    HORNS[:] = horns
    # tail: tube along BACK (x, z, X-flipped) + SIDE (y, z). FRONT disagrees (tail on the character's
    # left); BACK, SIDE and TOP agree the tail leaves the lower back and swings to the character's right.
    (fx0, fy0, fx1, fy1), (bx0, by0, bx1, by1), (sx0, sy0, sx1, sy1) = _tail_boxes()
    tb = np.zeros(M.shape, bool); tb[by0:by1, bx0:bx1] = M[by0:by1, bx0:bx1]
    ts = np.zeros(M.shape, bool); ts[sy0:sy1, sx0:sx1] = M[sy0:sy1, sx0:sx1]
    cb, wb = _centreline(tb, (618, 348), (686, 468))
    cs, ws = _centreline(ts, (1000, 348), (1121, 448))
    tail = _tube(cb, wb, cs, ws, 0.5, 1.5, 4.2, 1.0, 0.8, x_from='back')
    tail &= ~occ
    occ |= tail
    col[tail] = np.array((176., 84., 56.)) / _LIFT
    cls[tail] = 8
    P.RESERVED[tail] = False
    print('tail voxels', int(tail.sum()))
    TAIL[:] = tail
    _ears(P, occ, col, cls)


def _ears(P, occ, col, cls):
    """Skin-coloured ears from the sheet SIDE (and the ear visible on the FRONT at the character's left).

    Mid-depth of the head, just behind the cheek (y 20-25, CHEEK_BACK=20), vertically from mouth level
    to the top of the eye (z 76-85).  The outer two hair voxels on each side are recoloured as the ear,
    a one-voxel protrusion is added on the mid rows so it reads clearly from the side, and a one-voxel
    hair cut-out is taken around the ear so the sideburn does not cover it.  Tones are face skin only
    ('s' / 't' / 'u') so the exposure check stays clear of feature colours.
    """
    skin_s = np.array(FACE_COL['s'], float)
    skin_t = np.array(FACE_COL['t'], float)
    skin_u = np.array(FACE_COL['u'], float)
    # (z, y0, y1) inclusive.  Sheet SIDE: a rounded ear, narrower at the tip and the lobe,
    # pale highlight on the rear (y 24-25), attachment in shade at the cheek.
    ear_rows = {
        85: (22, 25),
        84: (21, 25),
        83: (20, 25),
        82: (20, 25),
        81: (20, 25),
        80: (20, 25),
        79: (20, 25),
        78: (20, 25),
        77: (20, 24),
        76: (21, 24),
    }
    ear_yz = {(y, z) for z, (y0, y1) in ear_rows.items() for y in range(y0, y1 + 1)}
    n = 0
    for z, (y0, y1) in ear_rows.items():
        for y in range(y0, y1 + 1):
            if y == y0 or z in (76, 85):
                tone = skin_t
            elif y == 23 and 80 <= z <= 82:
                tone = skin_t          # slight inner-ear shade (concha)
            elif y >= 24:
                tone = skin_s          # rear highlight, as on the sheet
            else:
                tone = skin_s
            # a darker rim voxel at the very front attachment
            if y == y0 and 78 <= z <= 83:
                tone = skin_u
            for sign, pick in ((-1, lambda xs: int(xs.min())), (1, lambda xs: int(xs.max()))):
                xs = np.nonzero(occ[:, y, z])[0]
                if not len(xs):
                    continue
                x_out = pick(xs)
                xs_ear = [x_out, x_out - sign]                 # two voxels of thickness
                # slight protrusion on the mid body of the ear (not the tip / lobe / front edge)
                if y0 + 1 <= y <= y1 - 1 and 78 <= z <= 83:
                    xs_ear.append(x_out + sign)
                for x in xs_ear:
                    if 0 <= x < W:
                        occ[x, y, z] = True
                        col[x, y, z] = tone
                        cls[x, y, z] = 2
                        P.RESERVED[x, y, z] = True
                        n += 1
    # hair cut-out: shrink the hair one voxel inward on the 4-connected ring around the ear
    # so the ear sits in a small notch and is not hooded by the sideburn.
    ring = set()
    for y, z in ear_yz:
        for dy, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            q = (y + dy, z + dz)
            if q not in ear_yz and 0 <= q[0] < D and 0 <= q[1] < H:
                ring.add(q)
    cut = 0
    for y, z in ring:
        xs = np.nonzero(occ[:, y, z])[0]
        if not len(xs):
            continue
        for sign, pick in ((-1, lambda xs: int(xs.min())), (1, lambda xs: int(xs.max()))):
            x_out = pick(xs)
            # only trim hair (class 1), never skin, horns, or reserved voxels
            if cls[x_out, y, z] == 1 and not P.RESERVED[x_out, y, z]:
                occ[x_out, y, z] = False
                cut += 1
    print('ear voxels', n, 'hair cut-out', cut)


def _zone(m, x0, x1, y1=None):
    out = np.zeros_like(m)
    out[:y1 if y1 else 136, x0:x1] = m[:y1 if y1 else 136, x0:x1]
    return out


def _tube(cf, wf, cs, ws, rscale, rmin, rmax, r0, r1, N=80, x_from='front'):
    """tube along a 3-D centre line: FRONT or BACK (x, z) + SIDE (y, z), matched by arc length. x_from='back' flips X like px_back."""
    tt = np.linspace(0, 1, N)

    def res(c):
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; d /= d[-1]
        return np.stack([np.interp(tt, d, c[:, 0]), np.interp(tt, d, c[:, 1])], 1), d
    pf, df = res(cf); ps, ds_ = res(cs)
    wfi = np.interp(tt, df, wf); wsi = np.interp(tt, ds_, ws)
    if x_from == 'back':
        xc = CXV - (pf[:, 0] - BACK['cx']) / S
        zc = ((BACK['ground'] - pf[:, 1]) / S + (SIDE['ground'] - ps[:, 1]) / S) / 2.0
    else:
        xc = (pf[:, 0] - FRONT['cx']) / S + CXV
        zc = ((FRONT['ground'] - pf[:, 1]) / S + (SIDE['ground'] - ps[:, 1]) / S) / 2.0
    yc = (ps[:, 0] - SIDE['front']) / S + SIDE['yoff']
    rad = np.clip(np.minimum(wfi, wsi) / S * rscale, rmin, rmax) * np.linspace(r0, r1, N)
    X, Y, Z = np.meshgrid(np.arange(W) + 0.5, np.arange(D) + 0.5, np.arange(H) + 0.5, indexing='ij')
    vol = np.zeros(GRID, bool)
    for i in range(N):
        sl = (slice(max(int(xc[i] - 6), 0), int(xc[i] + 7)), slice(max(int(yc[i] - 6), 0), int(yc[i] + 7)), slice(max(int(zc[i] - 6), 0), int(zc[i] + 7)))
        d2 = (X[sl] - xc[i]) ** 2 + (Y[sl] - yc[i]) ** 2 + (Z[sl] - zc[i]) ** 2
        vol[sl] |= d2 <= rad[i] ** 2
    return vol


def _centreline(mask, base, tip, nb=26):
    ys, xs = np.nonzero(mask)
    b = np.array(base, float); t = np.array(tip, float)
    d = (t - b) / np.linalg.norm(t - b); n = np.array((-d[1], d[0]))
    p = np.stack([xs, ys], 1).astype(float) - b
    u = p @ d; v = p @ n
    L = np.linalg.norm(t - b)
    edges = np.linspace(0, L, nb + 1)
    cen, wid = [], []
    for i in range(nb):
        sel = (u >= edges[i]) & (u < edges[i + 1])
        if sel.sum() < 6:
            continue
        cen.append(np.array((xs[sel].mean(), ys[sel].mean())))
        wid.append(v[sel].max() - v[sel].min())
    cen = np.array(cen); wid = np.array(wid)
    return cen, wid


TAIL = np.zeros(GRID, bool)
HORNS = np.zeros(GRID, bool)


COMPARE_CROPS = {'front': (80, 35, 380, 515), 'back': (440, 35, 740, 515), 'left': (840, 35, 1130, 515)}
COMPARE_NOTE = '尾巴依背面／側面／俯視：從後腰伸出，擺向角色右側。側面耳朵依設計圖：膚色、貼在頰後、眼與嘴之間的高度，頭髮挖一小缺口讓耳朵露出。'
