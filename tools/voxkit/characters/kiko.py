"""Character config: Kiko (紀子) - elite staff 8, restock / cleaning clerk (VOX art test, see character-vox-spec.md).

Grid derived from the sheet's face texel / hair cube / body block pitch (see GRID_NOTES)."""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'kiko', ''
SHEET = sheet_path('8_kiko_apose.jpg')

GRID_NOTES = """pitch measured by FFT on the sheet: hair cube 12.5 px (3 cells), body blocks 8.2 px (2 cells), eye 22 px  ->  4.1 px / cell.
Figure 469 px (ponytail top y 19 .. shoe sole y 488)  ->  469 / 4.114 = 114 voxels (38 hair cubes).  W = 66, D = 60
(SIDE spans the face .. ponytail tip = 50 cells + headband)."""
S = 469.0 / 114.0
GRID = (66, 60, 114)
W, D, H = GRID
CXV = 32.0
CX = 32
MIRROR_SUM = 63
FRONT = dict(cx=202.5, ground=488.0)
BACK = dict(cx=578.5, ground=488.0)
SIDE = dict(front=864.0, yoff=8.0, ground=488.0)
HEAD_Z = 70
TORSO_Z = (46, 70)
SLEEVE = dict(half=17.0, y0=16, y1=29, cuff_y=(18, 28), hand_y=(18, 28))
BUN = None
PIN = None
YF = 8
CHEEK_BACK = 16
SMOOTH = 1.5
FACE_HALF = 13
FACE_X = (18, 42)
FACE_X0 = 18
FACE_ZR = (74, 93)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]
PROP_ZONE = None
BOW = None
CROWN = dict(cz=104.0, p=2.4)
BANG_Y = ((93, 5), (91, 6), (90, 7))
FOREHEAD_Z = 90
NECK_OFF = 2
COLLAR_DEPTH = 6
CHIN_CLEAR_TOP = 74
BANG_CLEAR_Y = 5
EARS = dict(z=(0, 0), y=(21, 27))
PROTECT = []
COMPARE = dict(x=(10, 52), z=(66, 114), y=(0, 46))
HEAD_CUT_Z = 66
TITLE_ZH = '紀子 Kiko'
SHEET_CROP = (60, 10, 1090, 520)
SANITIZE = dict(soft_z=(78, 90), side_zone=(78, 90, 34), wood_z0=400)
HAIR_SNAP_Z0 = 72
HAIR_FINAL_Z0 = 72
HAIR_BACK = None
SKIP_CLASSES = ()
NUDGE_COLLISIONS = True
DARK_CH = 'BbLIHhieg'
SOFT_CH = 'PpMm'
NECK_SAMPLE = False
_LIFT = 1.03
FACE_COL = {
    's': (244, 192, 152), 't': (220, 168, 130), 'u': (184, 130, 98),
    'B': (74, 40, 22), 'b': (124, 69, 54), 'L': (68, 38, 21),
    'W': (233, 223, 216), 'I': (58, 36, 26), 'i': (93, 58, 29),
    'H': (250, 248, 246), 'h': (150, 132, 120),
    'P': (238, 155, 131), 'p': (230, 170, 146),
    'M': (100, 42, 30), 'm': (188, 88, 76),
    'N': (214, 164, 130), 'c': (200, 100, 85),
    'g': (202, 185, 175), 'v': (216, 154, 116), 'w': (150, 107, 77), 'e': (112, 96, 84),
}
FACE_COL = {k_: tuple(int(round(min(255, v / _LIFT))) for v in c) for k_, c in FACE_COL.items()}
HAIR_C = (92, 59, 39)
SKIN = FACE_COL['s']
FACE_X0 = 18
FACE_MAP = {
    93: "kkkkkkkkkkkkkkkkkkkkkkkkk",
    92: "kkkkkkkkkkkkkkkkkkkkkkkkk",
    91: "kkkkkvvvwkkkkkkkvvvkkkkkk",
    90: "kkkkkvvvvkkkkkkkvtvkkkkkk",
    89: "kkkBBBBttkkkkkkkBBBBBBkkk",
    88: "kkkkkuuttkkkkkkwuttukkkkk",
    87: "kkkutttttkkkkuuuttttukkkk",
    86: "kLLLLLLttkkkkttttLLLLLLkk",
    85: "kkhgIIItsttuttttuIIIggkkk",
    84: "kkgWeIItsstttssstIIIWWukk",
    83: "uuWWeIItsssssssstIIIWWtuk",
    82: "ttWWeIItsssssssstIIIWWttu",
    81: "ttWWtiissssssssstiiiWWttu",
    80: "tsWWtiissssssssssiiiWWPPu",
    79: "PPPPssssssssssssssssPPPPu",
    78: "PPPPsssssuMMMMtsssssPPPPu",
    77: "PPPPsssssuMmmmtsssssPPPPu",
    76: "ssssssssssmmmmssssssssttu",
    75: "sssssssssssttsssssssssttu",
    74: "utssssssssssssssssssssttu",
}
SIDE_Y0 = 6
SIDE_MAP = {
    93:  "..sssssss",
    92:  "..sssssss",
    91:  "..sssssss",
    90:  "..sssssss",
    89:  "..sssssss",
    88:  "..sssssss",
    87:  "..sssssss",
    86:  "..sssssss",
    85:  "..sssssss",
    84:  "..sssssss",
    83:  "..sssssss",
    82:  "..sssssss",
    81:  "..sssssss",
    80:  "..sssssss",
    79:  "..sssssss",
    78:  "..sssssss",
    77:  "..sssssss",
    76:  "..sssssss",
    75:  "..sssssss",
    74:  "..sssssss",
}
RIM_LOCK_ROWS = ()
FEATURE_CH = 'BbLWIHpPMm'
JAW_Y = {}
NECK_HALF = 4


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1)
    bg = np.array([223., 218., 215.])
    mask = (np.abs(a - bg).sum(-1) > 70) | ((lum > 195) & (r - b >= 17) & (g - b >= 8))     # + the cream shoes (barely off the warm-grey bg)
    mask = nd.binary_opening(mask, structure=np.ones((6, 1)))                                # thin dashed / solid guide lines
    mask = nd.binary_opening(mask, structure=np.ones((1, 3)))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    brown = (r > b + 10) & (r > g + 8) & (lum < 125)
    c[mask & brown] = 1                                                        # hair / straps / pouches / backpack (brown)
    c[mask & (lum < 62) & ((mx - mn) < 24)] = 1                                # black holsters
    c[mask & (r > 190) & (r - b > 60) & (g > 135) & (b > 95) & (lum > 150)] = 4   # skin
    c[mask & (r > 190) & (g >= 80) & (g < 135) & (b >= 70) & (b < 125) & (r - g > 60)] = 3   # salmon shirt
    c[mask & (r > 160) & (g > 150) & (b < 105) & (g > b + 70)] = 7             # yellow-green headband
    c[mask & (lum > 195) & ((mx - mn) < 40)] = 5                               # cream shoes
    c[mask & (b >= r - 5) & (g > r) & (lum < 170)] = 2                         # teal pouch
    return mask, c


CLASSIFY = classify


def HULL_MASK(mask, cls, img):
    m = mask.copy()
    # the ponytail: it is rebuilt by hand (late_props) from the sheet -> cut from the FRONT and SIDE silhouettes
    m[:42, 50:340] = False                       # pony top above the head (front)
    m[:205, 263:340] = False                     # pony visible right of the head (front)
    m[:190, 994:1100] = False                    # pony in the SIDE view
    # contact shadows under the shoes are neutral grey; the cream shoes are warm -> drop neutral pixels near the ground
    lum = img.mean(-1); sat = img.max(-1) - img.min(-1)
    low = np.zeros(m.shape, bool); low[452:, :] = True
    m &= ~(low & (sat <= 17))
    m[491:, :] = False
    return nd.binary_opening(m, structure=np.ones((3, 3)))


LIGHT = 1.0 / 1.045


def cuffs_hands(P, occ, Fc):
    # forearm + hand: the sheet's side view shows them ~10 cells deep (y 19..28), narrower than the sleeve and the torso
    for x in range(W):
        if abs(x + 0.5 - CXV) >= 17.0:
            occ[x, :19, 30:53] = False
            occ[x, 29:, 30:53] = False
    # shins + shoes: the F x S hull rounds the legs into stair-stepped superellipses (stripes in the back / side views);
    # fill each leg cross-section (z < 23, where the legs are still separate) to its bounding rectangle with a 1-cell chamfer
    for z in range(0, 23):
        cols = np.nonzero(occ[:, :, z].any(1))[0]
        if not len(cols):
            continue
        groups = np.split(cols, np.nonzero(np.diff(cols) > 1)[0] + 1)
        for gp in groups:
            x0, x1 = int(gp.min()), int(gp.max())
            ys = np.nonzero(occ[x0:x1 + 1, :, z].any(0))[0]
            y0, y1 = int(ys.min()), int(ys.max())
            occ[x0:x1 + 1, y0:y1 + 1, z] = True
            for xx, yy in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
                occ[xx, yy, z] = False
    return occ, np.zeros((W, H), bool), np.zeros((W, H), bool)


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    """the generic class-gated sampling leaves the legs / shorts / sleeves blotchy (brown strap class bleeding into skin, knee pads,
    shoes).  Every exposed body voxel below the head takes the median of its own sheet cell instead: front-exposed from the FRONT view,
    else side-exposed from the SIDE view, else back-exposed from the BACK view (cells that straddle the figure edge use the next
    cell inward)."""
    ref = _raw()
    bg = np.array((223., 218., 215.))
    pad = np.pad(occ, 1)
    fe = ~pad[1:-1, :-2, 1:-1]; be = ~pad[1:-1, 2:, 1:-1]
    xe = ~pad[2:, 1:-1, 1:-1]; xm = ~pad[:-2, 1:-1, 1:-1]
    h = S * 0.3

    def samp(fn, u, v, du):
        for i in range(4):
            cx, cy = fn(u + i * du, v)
            c = np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
            if np.abs(c - bg).sum() > 40 or i == 3:
                return c
    for x in range(W):
        du_f = 1 if x < 32 else -1
        for z in range(0, 72):
            for y in np.nonzero(occ[x, :, z])[0]:
                if fe[x, y, z]:
                    c = samp(P.B.px_front, x, z, du_f) if False else None
                    cx, cy = P.B.px_front(x, z)
                    c = np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
                    if np.abs(c - bg).sum() <= 40:
                        c = samp(P.B.px_front, x, z, du_f)
                elif xe[x, y, z] or xm[x, y, z]:
                    c = samp(P.B.px_side, y, z, 1)
                elif be[x, y, z]:
                    cx, cy = P.B.px_back(x, z)
                    c = np.median(ref[int(cy - h):int(cy + h) + 1, int(cx - h):int(cx + h) + 1].reshape(-1, 3), 0)
                    if np.abs(c - bg).sum() <= 40:
                        c = samp(P.B.px_back, x, z, -du_f)
                else:
                    continue
                col[x, y, z] = c
    # background that leaked into edge cells (above the shoes): replace by the mean of the clean neighbours
    for _ in range(4):
        l = col.mean(-1)
        bad = occ & (np.abs(col - bg).sum(-1) < 36)
        bad[:, :, :15] = False; bad[:, :, 72:] = False
        if not bad.any():
            break
        good = occ & ~bad
        good[:, :, 72:] = False
        for x, y, z in zip(*np.nonzero(bad)):
            sl = (slice(max(x - 1, 0), x + 2), slice(max(y - 1, 0), y + 2), slice(max(z - 1, 0), z + 2))
            g = good[sl]
            if g.any():
                col[x, y, z] = col[sl][g].mean(0)
    flatten(occ, col)


def _kmeans1(v, k=3, it=12):
    q = np.quantile(v, [0.12, 0.5, 0.9])[:k]
    for _ in range(it):
        a = np.argmin(np.abs(v[:, None] - q[None]), 1)
        for i in range(k):
            if (a == i).any():
                q[i] = v[a == i].mean()
    return np.argmin(np.abs(v[:, None] - q[None]), 1)


def flatten(occ, col):
    """flat-shaded garments, one base / one shadow / one highlight per material (shirt, shorts, skin, knee pads, knee straps,
    shoes).  Each exposed voxel gets a material label from its sampled colour (3-D majority filter removes isolated
    mislabels); the colour is then the material's base (median of its front-facing voxels) scaled by the face it shows:
    front = base, top / +X side = highlight, back / -X side / underside = shadow.  Pockets, straps, the vest, the pouches and
    the backpack keep their per-cell sampling."""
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
    gr = g / np.maximum(r, 1)
    low = expo & (Z < 72)
    leg = np.abs(X + 0.5 - CXV) < 17
    teal = (g > r) & (b > r * 0.9) & (lum < 170)
    masks = {}
    masks['cream'] = low & (lum > 172) & (r - b < 58) & (gr > 0.88) & (Z < 16)
    masks['pad'] = low & (sat < 30) & (lum > 70) & (lum < 170) & ~teal & (Z >= 17) & (Z < 46) & leg
    masks['shirt'] = low & (gr < 0.68) & (r > 150) & (Z >= 44)
    masks['olive'] = low & (g >= r - 12) & (b < r * 0.72) & (lum < 150) & ~teal & (Z >= 24) & (Z < 41) & leg
    masks['strap'] = low & (r > b + 6) & (lum < 125) & (Z >= 14) & (Z < 24) & leg
    masks['skin'] = low & (r > 185) & (g > 125) & (b > 95) & (gr > 0.73) & (lum < 235) & (Z < 74) & ~((Z >= 24) & (Z < 41) & leg & (lum < 150))
    names = ['cream', 'pad', 'shirt', 'olive', 'strap', 'skin']
    lab = np.full(occ.shape, -1, int)
    for i in reversed(range(len(names))):                 # earlier names win
        lab[masks[names[i]]] = i
    # unlabelled leg / shoe voxels (shadowed or edge cells) join the nearest material by colour, unless they are real detail
    ref_c = {i: np.median(col[lab == i], 0) for i in range(len(names)) if (lab == i).sum() > 20}
    zone = low & (lab < 0) & (Z >= 1) & (Z < 27) & leg
    for x, y, z in zip(*np.nonzero(zone)):
        cand = [i for i in ref_c if (names[i] in ('skin', 'olive', 'strap', 'pad') and z >= 12) or (names[i] in ('cream', 'skin') and z < 12)]
        d = [np.abs(col[x, y, z] - ref_c[i]).sum() for i in cand]
        if d and min(d) < 90:
            lab[x, y, z] = cand[int(np.argmin(d))]
    # z-band rules for the leg (the sheet: shoe z<12, shin skin 12-16, knee pad + strap 16-24, thigh skin 24-27, shorts above)
    olivish = (g >= r - 12) & (b < r * 0.72) & (lum < 150)
    ci, si, oi = names.index('cream'), names.index('skin'), names.index('olive')
    legz = low & leg
    d_c = np.abs(col - ref_c[ci]).sum(-1) if ci in ref_c else np.full(occ.shape, 1e9)
    d_s = np.abs(col - ref_c[si]).sum(-1) if si in ref_c else np.full(occ.shape, 1e9)
    shoez = legz & (Z < 12) & ((lab == ci) | (lab == si) | ((lab < 0) & ~olivish))
    lab = np.where(shoez, ci, lab)                                          # the whole shoe is one cream material
    shin = legz & (Z >= 12) & (Z < 16) & ((lab == ci) | (lab < 0) | (lab == si) | (lab == names.index('strap')) | (lab == names.index('pad'))) & ~olivish
    lab = np.where(shin, si, lab)
    thigh = legz & (Z >= 24) & (Z < 27) & ((lab == oi) | (lab == si) | (lab < 0) | (lab == names.index('pad')) | (lab == names.index('strap')))
    lab = np.where(thigh, si, lab)
    pi_, sti = names.index('pad'), names.index('strap')
    knee = legz & fe & (Z >= 16) & (Z < 24) & ((lab == pi_) | (lab == sti) | (lab == si) | (lab < 0))
    lab = np.where(knee, pi_, lab)                                          # the plate is one flat grey block; the strap shows at the sides / back
    short = legz & (Z >= 27) & (Z < 42) & (lab == si)
    lab = np.where(short, oi, lab)
    k3 = np.ones((3, 3, 3))
    for _ in range(2):
        has = lab >= 0
        cnt = np.stack([nd.convolve((lab == i).astype(float), k3, mode='constant') for i in range(len(names))], -1)
        new = np.argmax(cnt, -1)
        lab = np.where(has, new, lab)
    kinds_cream = [(fe, 1.0), (te, 1.04), (xe, 0.97), (xm, 0.92), (be, 0.95), (bt, 0.8)]
    kinds = [(fe, 1.0), (te, 1.08), (xe, 1.06), (xm, 0.86), (be, 0.84), (bt, 0.74)]
    for i, nm in enumerate(names):
        M = lab == i
        if M.sum() < 20:
            continue
        ref = M & fe
        base = np.median(col[ref if ref.sum() > 10 else M], 0)
        if nm == 'cream':                                     # white shoes: the base is the lit tone, not the mean of shaded cells
            v = col[M & fe]; l = v.mean(-1); base = np.median(v[l >= np.percentile(l, 60)], 0)
        done = np.zeros(occ.shape, bool)
        for fm, f in (kinds_cream if nm == 'cream' else kinds):
            sel = M & fm & ~done
            col[sel] = np.clip(base * f, 0, 255)
            done |= fm


def props(P, occ, col):
    pass


PONY_C = (100, 64, 42)
BAND_Y = 20
PONY_TOP = 108          # highest cube layer starts at z 108 -> the pony rises 3 cells above the crown (was 6)


def _raw():
    from PIL import Image
    return np.asarray(Image.open(SHEET).convert('RGB')).astype(float)


def _hash(a, b, c):
    return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 0xFFFF


def late_props(P, occ, col, cls):
    """headband (yellow-green ring, one voxel proud, flush with the hair at the back), the hand-built ponytail of 3x3x3
    hair cubes (silhouette from the sheet's SIDE view), the pony tie and the +X ear."""
    band = np.array((200., 184., 62.)) / _LIFT; band_d = np.array((168., 154., 48.)) / _LIFT

    def put(x, y, z, c, kls=1):
        if 0 <= x < W and 0 <= y < D and 0 <= z < H:
            occ[x, y, z] = True; col[x, y, z] = c; cls[x, y, z] = kls
            P.RESERVED[x, y, z] = False

    snap = occ.copy()
    for z in range(94, 102):
        foot3 = nd.binary_fill_holes(snap[:, :, z - 1:z + 2].any(2))
        ring = nd.binary_dilation(foot3, structure=np.ones((3, 3), bool)) & ~foot3
        foot = nd.binary_fill_holes(snap[:, :, z])      # behind the bangs the band stands at most 1 cell proud of the hair at its own height
        tight = nd.binary_dilation(foot, structure=np.ones((3, 3), bool)) & ~foot
        lx = np.nonzero(foot.any(1))[0]
        ring[:lx.min() - 1, :] = False; ring[lx.max() + 2:, :] = False      # never more than 1 cell proud sideways at this height
        ring |= tight
        ring[:, BAND_Y:] = False                          # behind the ears the band is painted on the outer hair voxels (flush, 0 proud)
        shell = foot & ~nd.binary_erosion(foot, structure=np.ones((3, 3), bool))
        for x, y in zip(*np.nonzero(shell)):
            if y >= BAND_Y and snap[x, y, z]:
                col[x, y, z] = band_d if z in (94, 101) else band; cls[x, y, z] = 7
        ring[:, int(np.nonzero(snap[:, :, z].any(0))[0].max()) + 1:] = False      # flush with the hair at the back
        for x, y in zip(*np.nonzero(ring)):
            put(x, y, z, band_d if z in (94, 101) else band, 7)
    # ponytail: rows from the sheet SIDE silhouette (px x >= 994, above the shoulders)
    img = _raw(); mk, _ = classify(img)
    xc = 34.0
    pony = np.zeros(occ.shape, bool)
    for z in range(72, 115):
        py = int(round(SIDE['ground'] - (z + 0.5) * S))
        cols = np.nonzero(mk[py, 990:1100])[0] + 990
        cols = cols[cols >= 993]
        if not len(cols) or py > 188:
            continue
        y0 = SIDE['yoff'] + (cols.min() - SIDE['front']) / S; y1 = SIDE['yoff'] + (cols.max() + 1 - SIDE['front']) / S
        yc, yh = (y0 + y1) / 2, (y1 - y0) / 2
        zt = (z - 72) / 42.0
        xh = 7.5 * (1 - 0.55 * max(0.0, zt - 0.75) / 0.25) * (0.55 + 0.45 * np.clip((zt) / 0.25, 0, 1))
        for x in range(W):
            for y in range(D):
                if abs((x + 0.5 - xc) / max(xh, 1)) ** 2.4 + abs((y + 0.5 - yc) / max(yh, 1)) ** 2.4 <= 1.0:
                    pony[x, y, z] = True
    # cube-snap: a 3x3x3 cube is hair when more than half of it lies inside
    k = 3
    xs_, ys_, zs_ = np.nonzero(pony)
    cubes = {}
    for x, y, z in zip(xs_, ys_, zs_):
        cubes[(x // k, y // k, (z - 72) // k)] = cubes.get((x // k, y // k, (z - 72) // k), 0) + 1
    tones = [(100, 64, 42), (92, 59, 39), (108, 70, 47), (86, 55, 36), (96, 61, 41), (112, 73, 50)]
    for (cx_, cy_, cz_), n in cubes.items():
        if n < 14 or 72 + cz_ * k > PONY_TOP:
            continue
        t = np.array(tones[_hash(cx_, cy_, cz_) % len(tones)], float)
        for fx in range(k):
            for fy in range(k):
                for fz in range(k):
                    x, y, z = cx_ * k + fx, cy_ * k + fy, 72 + cz_ * k + fz
                    sh = 1.0
                    if fz == k - 1: sh *= 1.18
                    if fz == 0: sh *= 0.80
                    if fx == 0: sh *= 1.07
                    if fx == k - 1: sh *= 0.90
                    put(x, y, z, np.clip(t * sh, 0, 255), 1)
    # pony tie: a yellow-green wrap at the base (z 103..107)
    for x, y in zip(*np.nonzero(occ[:, :, 108])):
        if y >= 36 and pony[:, :, 108][x, y] if False else (y >= 36):
            col[x, y, 108] = band_d if (x + y) % 2 else band
            cls[x, y, 108] = 7
    # +X ear (character's left): skin box, proud of the hair
    for y in range(21, 27):
        for z in range(79, 87):
            xs = np.nonzero(occ[:, y, z])[0]
            xo = int(xs.max()) if len(xs) else 46
            for x in range(xo - 1, xo + 2):
                put(x, y, z, FACE_COL['u'] if (y == 21 or z == 86) else FACE_COL['s'], 4)


COMPARE_CROPS = {'front': (60, 10, 340, 500), 'back': (440, 10, 730, 500), 'left': (830, 10, 1080, 500)}
COMPARE_NOTE = ''
