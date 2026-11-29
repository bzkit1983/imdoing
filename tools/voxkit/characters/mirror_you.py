"""Character config: Mirror You (鏡中的你) - elite staff 7 (VOX art test, see character-vox-spec.md).

Grid derived from the sheet's face texel / hair cube / body block pitch (see GRID_NOTES).  Garments are flat-shaded
from the start (paint_body: material labels + one base / shadow / highlight per material)."""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'mirror_you', ''
SHEET = sheet_path('7_mirror_you_apose.jpg')

GRID_NOTES = """pitch measured by FFT on the sheet: face texel 4.24 px, hair cube 8.7 px (2 cells), body blocks 8.0 px (2 cells) -> ~4.2 px / cell.
Figure 455 px (hair top y 46 .. shoe sole y 501)  ->  455 / 4.213 = 108 voxels (54 hair cubes of 2).  W = 60, D = 48 (SIDE spans the fringe .. back of the hair = 45 cells)."""
S = 455.0 / 108.0
GRID = (60, 48, 108)
W, D, H = GRID
CXV = 30.0
CX = 30
MIRROR_SUM = 59
FRONT = dict(cx=222.5, ground=501.0)
BACK = dict(cx=589.5, ground=501.0)
SIDE = dict(front=883.5, yoff=8.0, ground=501.0)
HEAD_Z = 66
TORSO_Z = (22, 66)
SLEEVE = dict(half=14.5, y0=19, y1=33, cuff_y=(20, 30), hand_y=(20, 30))
BUN = None
PIN = None
YF = 8
CHEEK_BACK = 20
SMOOTH = 1.5
FACE_HALF = 16
FACE_X = (14, 45)
FACE_ZR = (68, 91)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]
PROP_ZONE = None
BOW = None
CROWN = dict(cz=96.0, p=2.4)
BANG_Y = ((90, 4), (86, 5), (83, 6), (81, 7))
FOREHEAD_Z = 99
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 68
BANG_CLEAR_Y = 4
EARS = dict(z=(0, 0), y=(22, 27))
PROTECT = []
COMPARE = dict(x=(4, 56), z=(62, 108), y=(0, 48))
HEAD_CUT_Z = 62
TITLE_ZH = '鏡中的你 Mirror You'
SHEET_CROP = (60, 15, 1090, 520)
SANITIZE = dict(soft_z=(70, 86), side_zone=(70, 86, 34), wood_z0=400)
HAIR_SNAP_Z0 = 66
HAIR_FINAL_Z0 = 66
HAIR_K = 2
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'BbLIHhiegG'
SOFT_CH = 'PpMm'
NECK_SAMPLE = False
_LIFT = 1.03
FACE_COL = {
    's': (233, 184, 152), 't': (195, 148, 120), 'u': (150, 112, 92),
    'B': (42, 31, 23), 'b': (88, 66, 55), 'L': (31, 24, 19),
    'W': (239, 232, 230), 'I': (33, 26, 21), 'i': (132, 107, 92),
    'H': (243, 239, 237), 'h': (150, 140, 135),
    'P': (231, 160, 136), 'p': (226, 170, 146),
    'M': (150, 90, 70), 'm': (200, 145, 115),
    'N': (214, 164, 130), 'c': (200, 190, 180),
    'g': (202, 185, 175), 'e': (112, 96, 84), 'G': (180, 178, 181), 'Q': (206, 204, 207),
}
FACE_COL = {k_: tuple(int(round(min(255, v / _LIFT))) for v in c) for k_, c in FACE_COL.items()}
HAIR_C = (36, 35, 33)
SKIN = FACE_COL['s']
FACE_X0 = 14
FACE_MAP = {
    91: "kkkkkQQQQQQkkkkkkkkuukkkkkkkkkkk",
    90: "kkkkkGGGGGQkkkkkkkutsstkkkkkkkkk",
    89: "kkuGGGGGGkkkkkkkkktssstuhkkkkkkk",
    88: "kkGGGGGGGkkkkkkkuutsssstukkkkkkk",
    87: "kkGGGGGGGkkkkkkkutsssssttkkkkkkk",
    86: "kGGGhubkkuukkkkutsssssstukkkkkkk",
    85: "kGGGuuukkstkkkbtsssssssttkkkkkkk",
    84: "kQuububkkstkkbussssssssttuukkkkk",
    83: "kkhuuBBBBBuuutsssssshBBBBBBBkkkk",
    82: "kkbuubbBBBButssssssuBBBbbiibikkk",
    81: "kkkttttttutttssssssstttttttttbkk",
    80: "kbbtubLLLLitsssssssstLLLLibttbkk",
    79: "kkuttWWIIHhssssssssssHIIIWWstukk",
    78: "kksssWWIIIissssssssssIIIIWWsstkk",
    77: "kksssWWIIIissssssssssIIIIWWsstii",
    76: "tbsssWWIIIissssssssssIIIIWWsstuu",
    75: "tisssWWIIIIssssssssssIIIIWWssttt",
    74: "tisPPPPssssssssssssssssssPPPsttt",
    73: "tksPPPPsssssssssssssssssPPPPstkk",
    72: ".kssssssssssssmmmsssssssssssstk.",
    71: ".bssssssssssssssssssssssssssstk.",
    70: "..ssssssssssssssssssssssssssstk.",
    69: "..suussssssssssssssssssssstttu..",
    68: "..uttttttttttttttttttttttttttu..",
}
SIDE_Y0 = 6
SIDE_MAP = {z: "..sssssssssss" for z in range(68, 80)}
RIM_LOCK_ROWS = ()
FEATURE_CH = 'BLWIHPm'
JAW_Y = {}
NECK_HALF = 4


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1); sat = mx - mn
    bg = np.array([219., 217., 220.])
    mask = (np.abs(a - bg).sum(-1) > 55) | ((lum > 205) & (r - b >= 8) & (sat < 90))     # + cream tabard / white shoes (barely off the grey bg)
    mask = nd.binary_opening(mask, structure=np.ones((6, 1)))                             # thin guide lines
    mask = nd.binary_opening(mask, structure=np.ones((1, 3)))
    yy = np.arange(a.shape[0])[:, None] * np.ones(lum.shape)
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (lum < 62) & (sat < 28)] = 1                                                  # black hair / jacket
    c[mask & (yy < 225) & (sat < 26) & (lum > 100) & (lum < 215)] = 1                      # grey hair streak (head rows only)
    c[mask & (lum > 190) & (r - b >= 8) & (r - b < 46)] = 5                                # cream tabard / sash / white shoes
    c[mask & (r > 185) & (r - b > 46) & (g > 120)] = 4                                     # skin
    c[mask & (r > 150) & (g > 105) & (b < 115) & (r - b > 55) & (lum < 205)] = 7           # gold trim
    c[mask & (b > r + 8) & (lum < 110)] = 2                                                # navy shorts
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    # ears are built by hand (late_props): cut them from the FRONT and BACK silhouettes (they would become slabs through the head)
    r0, r1 = int(501 - 83 * S), int(501 - 72 * S)
    for cx_ in (222.5, 589.5):
        xl = int(cx_ - 16 * S) + 1; xr = int(cx_ + 16 * S) - 1
        m[r0:r1, int(cx_ - 24 * S):xl] = False
        m[r0:r1, xr:int(cx_ + 24 * S)] = False
    # the chest badge hangs flat on the vest: cut it from the SIDE silhouette (rebuilt by hand)
    m[285:352, 880:907] = False
    # floor contact shadow / ground lines
    lum = img.mean(-1); sat = img.max(-1) - img.min(-1)
    low = np.zeros(m.shape, bool); low[470:, :] = True
    m &= ~(low & (sat <= 5) & (lum < 212))
    m[499:, :] = False
    return nd.binary_opening(m, structure=np.ones((3, 3)))


def cuffs_hands(P, occ, Fc):
    # forearm + hand: the sheet's side view shows them ~10 cells deep (y 20..29), narrower than the sleeve (y 19..33) and the torso
    for x in range(W):
        dx = abs(x + 0.5 - CXV)
        if dx >= 14.5:
            occ[x, :20, 41:54] = False; occ[x, 31:, 41:54] = False
        if dx >= 17.5:
            occ[x, :20, 30:41] = False; occ[x, 31:, 30:41] = False
    # forearms: the hull rounds the arm into a stair-stepped section (stripes in the back view) -> fill to a solid block, 1-cell chamfer
    for z in range(33, 53):
        cols = np.nonzero(occ[:, :, z].any(1))[0]
        xa, xb = int(cols.min()), int(cols.max())
        if xa <= 12:
            occ[xa:16, 20:31, z] = True
            occ[xa, 20, z] = False; occ[xa, 30, z] = False
        if xb >= 47:
            occ[44:xb + 1, 20:31, z] = True
            occ[xb, 20, z] = False; occ[xb, 30, z] = False
    # legs + shoes by hand (the shoes are barely off the grey background, so the silhouette hull is ragged): boxes from the sheet
    occ[:, :, :17] = False
    for (xa, xb), (fa, fb) in (((18, 27), (16, 27)), ((33, 42), (33, 44))):
        occ[xa:xb + 1, 21:30, 9:17] = True                    # lower leg + ankle cuff
        occ[fa:fb + 1, 14:30, 0:7] = True                     # foot
        occ[fa:fb + 1, 14:16, 6] = False                       # toe-cap edge
        occ[fa:fb + 1, 14, 5] = False
        occ[xa:xb + 1, 21:30, 7:9] = True
    return occ, np.zeros((W, H), bool), np.zeros((W, H), bool)


def _raw():
    from PIL import Image
    return np.asarray(Image.open(SHEET).convert('RGB')).astype(float)


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    """every exposed body voxel below the head takes the median of its own sheet cell (front-exposed from the FRONT view, else
    side-exposed from the SIDE view, else back-exposed from the BACK view), then the garments are flat-shaded (flatten)."""
    ref = _raw()
    bg = np.array((219., 217., 220.))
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
        du_f = 1 if x < 30 else -1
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
    for _ in range(4):                              # background that leaked into edge cells -> mean of the clean neighbours
        bad = occ & (np.abs(col - bg).sum(-1) < 22)
        bad[:, :, :4] = False; bad[:, :, HEAD_Z:] = False
        if not bad.any():
            break
        good = occ & ~bad; good[:, :, HEAD_Z:] = False
        for x, y, z in zip(*np.nonzero(bad)):
            sl = (slice(max(x - 1, 0), x + 2), slice(max(y - 1, 0), y + 2), slice(max(z - 1, 0), z + 2))
            g = good[sl]
            if g.any():
                col[x, y, z] = col[sl][g].mean(0)
    flatten(occ, col)


def flatten(occ, col):
    """flat-shaded garments: one base / shadow / highlight per material.  Material labels come from the sampled colour (3-D
    majority filter kills isolated mislabels); the colour is the material's base (median of its front-facing voxels) scaled by
    the face it shows: front = base, top / +X side = highlight, back / -X side / underside = shadow.  Gold trim, the lanyard,
    the badge and the collar keep their per-cell sampling."""
    Z = np.arange(occ.shape[2])[None, None, :]
    X = np.arange(occ.shape[0])[:, None, None]
    pad = np.pad(occ, 1)
    fe = occ & ~pad[1:-1, :-2, 1:-1]; be = occ & ~pad[1:-1, 2:, 1:-1]
    xe = occ & ~pad[2:, 1:-1, 1:-1]; xm = occ & ~pad[:-2, 1:-1, 1:-1]
    te = occ & ~pad[1:-1, 1:-1, 2:]; bt = occ & ~pad[1:-1, 1:-1, :-2]
    expo = fe | be | xe | xm | te | bt
    c = col
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    lum = c.mean(-1); sat = c.max(-1) - c.min(-1)
    low = expo & (Z < HEAD_Z)
    leg = np.abs(X + 0.5 - CXV) < 14.5
    masks = {}
    masks['shoe'] = low & (lum > 185) & (sat < 46) & (Z < 10)
    masks['navy'] = low & (b > r + 6) & (lum < 110) & (Z >= 17) & (Z < 24)
    masks['black'] = low & (lum < 75) & (sat < 44) & (Z >= 22)
    masks['sash'] = low & (lum > 205) & (r - b >= 10) & (r - b < 40) & (Z >= 41) & (Z <= 46)
    masks['cream'] = low & (lum > 185) & (r - b >= 10) & (r - b < 46) & (Z >= 13)
    masks['skin'] = low & (r > 185) & (r - b > 46) & (g > 120) & (lum < 240)
    names = ['shoe', 'navy', 'sash', 'black', 'cream', 'skin']
    lab = np.full(occ.shape, -1, int)
    for i in reversed(range(len(names))):                 # earlier names win
        lab[masks[names[i]]] = i
    ref_c = {i: np.median(col[lab == i], 0) for i in range(len(names)) if (lab == i).sum() > 20}
    zone = low & (lab < 0) & (Z >= 1) & (Z < 32) & leg
    for x, y, z in zip(*np.nonzero(zone)):                # unlabelled leg / shoe voxels join the nearest material, unless real detail
        cand = [i for i in ref_c if (names[i] in ('skin', 'navy', 'black', 'cream') and z >= 12) or (names[i] in ('shoe', 'skin') and z < 12)]
        d = [np.abs(col[x, y, z] - ref_c[i]).sum() for i in cand]
        if d and min(d) < 70:
            lab[x, y, z] = cand[int(np.argmin(d))]
    lab = np.where(low & (lab < 0) & (Z < 10), names.index('shoe'), lab)           # every shoe voxel is white, whatever the sheet cell says
    k3 = np.ones((3, 3, 3))
    for _ in range(2):
        has = lab >= 0
        cnt = np.stack([nd.convolve((lab == i).astype(float), k3, mode='constant') for i in range(len(names))], -1)
        lab = np.where(has, np.argmax(cnt, -1), lab)
    # the tabard is split down the middle in every view: character's right (x < CXV) cream, left black (sheet back + side views)
    ci, bi = names.index('cream'), names.index('black')
    tab = low & (Z >= 23) & (Z < 41) & leg
    left = (X + 0.5) < CXV
    lab = np.where(tab & left & ((lab == bi) | (lab == ci)), ci, lab)
    lab = np.where(tab & ~left & ((lab == bi) | (lab == ci)), bi, lab)
    grey = low & (lab < 0) & (sat < 30) & (lum > 95) & (Z >= 17)          # background-grey leak: join the surrounding material
    has = lab >= 0
    cnt = np.stack([nd.convolve((lab == i).astype(float), k3, mode='constant') for i in range(len(names))], -1)
    lab = np.where(grey & (cnt.sum(-1) > 0), np.argmax(cnt, -1), lab)
    dark = {3: 1}                                          # black: stronger factors (a 1.06 on 25/255 is invisible)
    for i, nm in enumerate(names):
        M = lab == i
        if M.sum() < 20:
            continue
        ref = M & fe
        base = np.median(col[ref if ref.sum() > 10 else M], 0)
        if nm == 'shoe':
            base = np.array((232., 228., 224.)) / 1.03
        kinds = [(fe, 1.0), (te, 1.08), (xe, 1.06), (xm, 0.86), (be, 0.84), (bt, 0.74)]
        if nm == 'shoe':
            kinds = [(fe, 1.0), (te, 1.04), (xe, 0.97), (xm, 0.92), (be, 0.94), (bt, 0.8)]
        if nm == 'black':
            kinds = [(fe, 1.0), (te, 1.5), (xe, 1.3), (xm, 0.9), (be, 1.0), (bt, 0.8)]
        done = np.zeros(occ.shape, bool)
        for fm, f in kinds:
            sel = M & fm & ~done
            col[sel] = np.clip(base * f, 0, 255)
            done |= fm


def props(P, occ, col):
    pass


def late_props(P, occ, col, cls):
    """ears (hand-built, 2 x 4 x 8, notched top-back), the chest badge (9 x 10 grey plate, 2 deep, centre-sheet cells) and the
    grey hair streak (sheet-sampled; a 2-cell cube is streak when most of its exposed faces sample grey)."""
    FC = P.FACE_COL
    for side in (-1, 1):
        for z in range(75, 83):
            for y in range(23, 27):
                if z == 82 and y >= 25:
                    continue
                xs = np.nonzero(occ[:, y, z])[0]
                if not len(xs):
                    continue
                for k in (1, 2):
                    x = int(xs.min() - k if side < 0 else xs.max() + k)
                    if 0 <= x < W:
                        occ[x, y, z] = True
                        ch = 'u' if y == 23 else ('t' if (z == 82 or y == 24) else 's')
                        col[x, y, z] = FC[ch]; P.RESERVED[x, y, z] = True; cls[x, y, z] = 4
    ref = _raw()
    yf = int(np.nonzero(occ[29, :, 41])[0].min())
    for x in range(25, 34):
        for z in range(37, 47):
            cx, cy = P.B.px_front(x, z)
            h = S * 0.3
            c = np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
            edge = x in (25, 33) or z in (37, 46)
            for y in (yf - 2, yf - 1):
                occ[x, y, z] = True; cls[x, y, z] = 8
                col[x, y, z] = (np.array((142., 142., 146.)) if edge else c) if y == yf - 2 else np.array((128., 128., 132.))
    # grey streak
    bg = np.array((219., 217., 220.))
    pad = np.pad(occ, 1)
    top = ~pad[1:-1, 1:-1, 2:]
    yy = np.arange(D)[None, :, None] * np.ones(occ.shape)
    ex = {'f': ~pad[1:-1, :-2, 1:-1], 'b': ~pad[1:-1, 2:, 1:-1], 'r': ~pad[2:, 1:-1, 1:-1], 'l': ~pad[:-2, 1:-1, 1:-1],
          'tf': top & (yy < 24), 'tb': top & (yy >= 24)}          # the sloping crown is seen from the front / back view
    fn = {'f': P.B.px_front, 'b': P.B.px_back, 'r': P.B.px_side, 'l': P.B.px_side, 'tf': P.B.px_front, 'tb': P.B.px_back}
    h = S * 0.3
    flag = np.zeros(occ.shape, bool); seen = np.zeros(occ.shape, int); hits = np.zeros(occ.shape, int)
    hair = (cls == 1) & occ & ~P.RESERVED
    hair[:, :, :HEAD_Z] = False
    smp = []
    for x, y, z in zip(*np.nonzero(hair)):
        for k in ('f', 'b', 'r', 'tf', 'tb'):          # the sheet SIDE shows the +X side only
            if not ex[k][x, y, z]:
                continue
            u, v = (y, z) if k in 'rl' else (x, z)
            cx, cy = fn[k](u, v)
            win = ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3)
            c = np.median(win, 0)
            if (np.abs(win - bg).sum(-1) < 40).any():
                continue                                                # window touches the background: edge cell
            seen[x, y, z] += 1
            if c.max() - c.min() < 22 and 105 < c.mean() < 200:
                hits[x, y, z] += 1; smp.append(c)
    base = np.median(np.array(smp), 0) if smp else np.array((150., 150., 152.))
    flag = hair & (hits * 2 >= np.maximum(seen, 1)) & (hits > 0)
    k = 2
    out = np.zeros(occ.shape, bool)
    for x0 in range(0, W, k):
        for y0 in range(0, D, k):
            for z0 in range(HEAD_Z, H, k):
                bl = (slice(x0, x0 + k), slice(y0, y0 + k), slice(z0, z0 + k))
                m = hair[bl] & (seen[bl] > 0)
                if m.sum() and flag[bl].sum() * 2 >= m.sum():
                    out[bl] |= hair[bl] & (seen[bl] > 0)
    p2 = np.pad(occ, 1)
    for x, y, z in zip(*np.nonzero(out)):
        f = 1.0
        if not p2[x + 1, y, z + 1] if False else False:
            pass
        if not occ[x, y, min(z + 1, H - 1)] if z + 1 < H else True:
            f = 1.10
        elif not occ[x, max(y - 1, 0), z]:
            f = 1.0
        elif not occ[min(x + 1, W - 1), y, z]:
            f = 0.97
        elif not occ[max(x - 1, 0), y, z]:
            f = 0.82
        else:
            f = 0.78
        col[x, y, z] = np.clip(base * f / 1.0, 0, 255) / _LIFT_
    print('streak voxels', int(out.sum()), 'base', base.round())


_LIFT_ = 1.03
COMPARE_CROPS = {'front': (95, 35, 350, 515), 'back': (460, 35, 720, 515), 'left': (840, 35, 1060, 515)}
COMPARE_NOTE = ''
