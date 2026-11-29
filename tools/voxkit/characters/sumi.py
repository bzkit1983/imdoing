"""Character config: Sumi (墨) - elite staff 3, the shrine sweeper (VOX built per docs/systemdesign/character-vox-spec.md).

Grid derived from the sheet's FACE texel (see GRID_NOTES), not fixed at 120.
"""
import numpy as np
from scipy import ndimage as nd
from voxkit.paths import sheet_path

NAME, VERSION = 'sumi', ''
SHEET = sheet_path('3_sumi_apose.jpg')

# ------------------------------------------------------------------ grid / calibration
# face texel on the sheet: eye = 5 cells = 20.3 px (sclera 2 cells = 8.3 px, iris 3 cells = 12 px) -> 4.0-4.05 px / cell;
# figure height 447 px -> H = 447 / 4.027 = 111 voxels (37 hair cubes of 3).  W = 66 (22 cubes, even: the face is symmetric
# about a cell boundary), D = 60 (20 cubes).
S = 447.0 / 111.0
GRID = (66, 60, 111)
W, D, H = GRID
CXV = 33.0                       # x voxel boundary on the figure centre line (the face is symmetric about it)
CX = 33
MIRROR_SUM = 65                  # mirror column of x is 65 - x
FRONT = dict(cx=219.2, ground=492.5)
BACK = dict(cx=591.0, ground=492.5)
SIDE = dict(front=866.0, yoff=3.0, ground=493.0)
HEAD_Z = 75
TORSO_Z = (20, 75)
SLEEVE = dict(half=14.0, y0=16, y1=28, cuff_y=(18, 27), hand_y=(20, 25))
BUN = None
PIN = None
YF = 8
CHEEK_BACK = 16
SMOOTH = 1.8
FACE_HALF = 12
FACE_X = (20, 45)
FACE_ZR = (75, 96)
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]

# ------------------------------------------------------------------ shape rules
PROP_ZONE = dict(y_max=7, z=(28, 68))
BOW = None
CROWN = dict(cz=90.0, p=2.4)
BANG_Y = ((96, 4), (91, 5))
FOREHEAD_Z = 94
NECK_OFF = 2
COLLAR_DEPTH = 7
CHIN_CLEAR_TOP = 75
BANG_CLEAR_Y = 5
EARS = dict(z=(82, 88), y=(20, 24))
PROTECT = []
COMPARE = dict(x=(18, 48), z=(72, 108), y=(2, 36))
HEAD_CUT_Z = 68
TITLE_ZH = '墨 Sumi'
SHEET_CROP = (60, 15, 1090, 505)
SANITIZE = dict(soft_z=(80, 92), side_zone=(80, 92, 30), wood_z0=200)
HAIR_SNAP_Z0 = 42
HAIR_FINAL_Z0 = 42
HAIR_BACK = dict(y_min=12, z0=44, z1=75, p=2.6, ignore=(1, 9))
SKIP_CLASSES = (9,)
NUDGE_COLLISIONS = True
DARK_CH = 'BbLIHh'
SOFT_CH = 'PpMmq'

# ------------------------------------------------------------------ face (sheet FRONT cells at 4.027 px)
FACE_COL = {
    's': (217, 171, 142), 't': (204, 158, 128), 'u': (165, 123, 97),
    'B': (68, 45, 30), 'b': (118, 87, 66), 'L': (33, 23, 17),
    'W': (211, 200, 194), 'I': (35, 24, 19), 'H': (112, 100, 94), 'h': (180, 173, 167),
    'P': (212, 143, 119), 'p': (212, 153, 128),
    'M': (202, 139, 119), 'm': (177, 119, 96), 'q': (214, 161, 135),
    'N': (129, 87, 56), 'c': (255, 255, 255),
}
HAIR_C = (35, 31, 29)
SKIN = FACE_COL['s']
FACE_X0 = 20
FACE_MAP = {
    103: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    102: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    101: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    100: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    99: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    98: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    97: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    96: "kkkkkkkkkkkkkkkkkkkkkkkkkk",
    95: "kkkkkkkkkkkkkkkkktukkkkkkk",
    94: "kkkkkkkkkkkkkkkkuttukkkkkk",
    93: "kkkkkkkkuukkkkkutstukkkkkk",
    92: "kkkkkkkutukkkkutssstukkkkk",
    91: "kkkkkkuttukkkktsssstuukkkk",
    90: "kkkkkuuttukkkutssssuukukkk",
    89: "kkkBBBBBttkkutsssuBBBBbkkk",
    88: "kkkuttubbtuutssssBbtttukkk",
    87: "kkuuttttttttsssssssttttukk",
    86: "kkuLLLLLssssssssstLLLLLukk",
    85: "kutWWIHHsssssssssshIIWWtuk",
    84: "kutWWIIIssssssssssIIIWWtuk",
    83: "kttWWIIIssssssssssIIIWWtuk",
    82: "ktsWWIIIssssssssssIIIWWstk",
    81: "ktsssssssssssssssssstststk",
    80: "ktpPPpsssssssssssssspPPptk",
    79: "ktpPPpsssssssssssssspPPptk",
    78: "kkttsssssssmMMmssssssssskk",
    77: "kkktssssssssqqssssssssskkk",
    76: "kkkktssssssssssssssssskkkk",
    75: "kkkkkuussssssssssssttukkkk",
    74: "kkkkkkkkkNNNNNNNNkkkkkkkkk",
    73: "kkkkkkkkkNNNNNNNNkkkkkkkkk",
}
SIDE_Y0 = 8
SIDE_MAP = {
    92: "uukkkkkk", 91: "uuukkkkk", 90: "uuuukkkk", 89: "uuuukkkk",
    88: "uuuuuukk", 87: "uutuuukk", 86: "uttttukk", 85: "uttttuuk", 84: "tttsttuk", 83: "tttsttuu",
    82: "ttuttttu", 81: "tttutttu", 80: "tttutttu", 79: "tttttttu", 78: ".tttttuu", 77: ".tttttuu",
    76: ".ttttuuu", 75: ".ttuukkk",
}
RIM_LOCK_ROWS = ()
FEATURE_CH = 'BbLWIHhPpMmq'
JAW_Y = {75: 12, 76: 14}
NECK_HALF = 4


# ------------------------------------------------------------------ sheet classification (Sumi palette)
def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1)
    bg = np.array([221, 219, 222.])
    d = np.abs(a - bg).sum(-1)
    warm = (r - b >= 7) & (lum > 140)                    # warm cream / white haori vs the neutral lavender-grey background
    mask = (d > 34) | warm
    mask &= ~((d <= 34) & ~warm)
    yy = np.arange(a.shape[0])[:, None] * np.ones(a.shape[:2])
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8
    c[mask & (lum < 78) & (np.abs(r - g) < 11) & (b <= g + 8)] = 1       # hair (neutral dark)
    c[mask & (r - g >= 11) & (b - g >= 3) & (lum < 150)] = 2               # plum: apron / hakama / obi
    c[mask & (lum >= 150) & (r - g >= 8) & (b - g >= 2) & (r - b < 40)] = 2 if False else c[mask & (lum >= 150) & (r - g >= 8) & (b - g >= 2) & (r - b < 40)]
    c[mask & (lum > 165) & (r - b >= 5) & (r - b < 45) & (r - g < 24)] = 5  # cream / white
    c[mask & (r > 150) & (g > 100) & (r - b >= 40) & (r - g >= 24) & (lum > 130)] = 4     # skin
    c[mask & (r > 190) & (r - g > 52) & (g > 110) & (r - b >= 55)] = 7      # blush
    c[mask & (r - g > 45) & (g < 100) & (r > 80)] = 3                      # red (collar, stamp, strap)
    c[(c == 1) & (yy > 405)] = 2                                           # dark shadow under the apron / hem = hakama
    c[(c == 2) & (yy > 413)] = 10                                           # hakama (own class: its tone differs from the apron's)
    xx = np.arange(a.shape[1])[None, :] * np.ones(a.shape[:2])
    reg = (xx < 350) & (((xx < 178) & (yy > 310) & (yy < 405)) | ((xx > 258) & (yy > 110) & (yy < 215)))        # FRONT broom bits
    reg |= (xx > 440) & (xx < 720) & ~((yy < 235) & (xx < 668)) & (yy < 420)                                    # BACK: whole broom
    reg |= (xx > 972) & (yy < 420) | ((xx > 1020) & (yy < 330))                                                  # SIDE
    brown = mask & reg & (r > g) & (g >= b) & (r - b >= 26) & (lum < 215) & ~np.isin(c, (1, 2, 3, 7))
    brown &= ~((c == 4) & (r > 205))
    c[brown] = 9
    sandal = mask & (yy >= 455) & (r > g) & (g >= b) & (r - b >= 26) & (lum < 130) & (c != 4)
    c[sandal] = 6
    return mask, c


def HULL_MASK(mask, cls, img):
    """silhouette for the visual hull: the broom is rebuilt by hand, so it is cut out of the three views
    (the gap its handle leaves inside the body is closed again)."""
    br = nd.binary_dilation(cls == 9, iterations=2)
    m = mask & ~br
    closed = nd.binary_closing(m, structure=np.ones((25, 25)))
    m = m | (closed & br & nd.binary_dilation(m, iterations=6))
    return nd.binary_opening(m, structure=np.ones((3, 3)))


CLASSIFY = classify


# ------------------------------------------------------------------ hooks (character anatomy)
LIGHT = 1.0 / 1.045          # the soft renderer lifts front-facing colours by ~4.5 %: authored / hand-placed colours are pre-divided


def _raw():
    from PIL import Image
    return np.asarray(Image.open(SHEET).convert('RGB')).astype(float)


def _cell_px(P, view, u, v):
    """(x0, x1, y0, y1) sheet pixel box of voxel cell (u, v) in a view."""
    cx, cy = {'front': P.B.px_front, 'back': P.B.px_back, 'side': P.B.px_side}[view](u, v)
    h = S * 0.5
    return int(round(cx - h)), int(round(cx + h)), int(round(cy - h)), int(round(cy + h))


def cuffs_hands(P, occ, Fc):
    """hand-authored sleeve ends: nothing hangs below the lowest cream sleeve cell of a column (the sheet FRONT cuff),
    and a clean skin block (SIDE: y 21..28) stands under it where the FRONT shows skin."""
    B = P.B
    cuff = np.zeros((W, H), bool); hand = np.zeros((W, H), bool)
    skin = (B.CLS == 4) & B.MASK
    for cols, hbox in ((range(0, 16), (95, 135, 305, 352)), (range(51, W), (298, 345, 305, 352))):
        hx = hbox
        for x in cols:
            cz = [z for z in range(28, 64) if Fc[x, z] == 5]
            if not cz:
                continue
            lo = min(cz)
            occ[x, :, 28:lo] = False
            cuff[x, lo:lo + 2] = True
        for x in cols:
            for z in range(30, 50):
                x0, x1, ya, yb = _cell_px(P, 'front', x, z)
                if not (hx[0] <= (x0 + x1) / 2 <= hx[1] and hx[2] <= (ya + yb) / 2 <= hx[3]):
                    continue
                if skin[ya:yb, x0:x1].mean() >= 0.45:
                    hand[x, z] = True
    for x, z in zip(*np.nonzero(hand)):
        occ[x, :, z] = False
        occ[x, 21:29, z] = True
    return occ, cuff, hand


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    """hands: one clean skin tone per cell column from the sheet hand cells (x LIGHT); feet are plain sampled."""
    img = _raw()
    for x, z in zip(*np.nonzero(hand)):
        x0, x1, ya, yb = _cell_px(P, 'front', x, z)
        blk = img[ya:yb, x0:x1].reshape(-1, 3)
        c = np.median(blk, 0) * LIGHT
        if c[0] - c[2] < 30:
            c = np.array((222, 184, 161.)) * LIGHT
        for y in np.nonzero(occ[x, :, z])[0]:
            col[x, y, z] = P.jitter(c, x, y, z, 0.015); cls[x, y, z] = 4


def _front_y(occ, x, z):
    ys = np.nonzero(occ[x, :, z])[0]
    return int(ys[0]) if len(ys) else None


def props(P, occ, col):
    """front reliefs: the paper ofuda on the chest, its hemp cord, the salt pouch on the apron string.
    Every cell takes the sheet FRONT cell median (x LIGHT); the object is pushed forward of the apron surface."""
    img = _raw(); B = P.B
    # ---- apron string: the sheet band y 288..302 (z 47..49) stands one voxel proud of the apron
    for x in range(19, 48):
        for z in range(47, 50):
            cx, cy = B.px_front(x, z)
            if B.CLS[int(cy), int(cx)] != 2:
                continue
            y0 = _front_y(occ, x, z)
            if y0 is None:
                continue
            x0, x1, ya, yb = _cell_px(P, 'front', x, z)
            occ[x, y0 - 1, z] = True
            col[x, y0 - 1, z] = np.clip(np.median(img[ya:yb, x0:x1].reshape(-1, 3), 0) * LIGHT, 0, 255)
    # ---- ofuda: sheet bbox x 206..229, y 268..317 -> voxel cells x 30..35, z 43..55 (one voxel proud of the apron)
    for x in range(30, 36):
        for z in range(43, 56):
            y0 = _front_y(occ, x, z)
            if y0 is None:
                continue
            x0, x1, ya, yb = _cell_px(P, 'front', x, z)
            blkp = img[ya:yb, x0:x1].reshape(-1, 3)
            redf = ((blkp[:, 0] - blkp[:, 1] > 55) & (blkp[:, 1] < 130)).mean()      # thin red stamp lines: keep them red
            c = np.median(blkp, 0)
            if redf > 0.2:
                c = np.array((226, 205, 184.)) * (1 - min(1, redf * 2.2)) + np.array((176, 64, 52.)) * min(1, redf * 2.2)
            yy = y0 - 1
            occ[x, yy, z] = True
            col[x, yy, z] = np.clip(c * LIGHT, 0, 255)
    # ---- cord: tan pixels (class 9 in the chest box) painted on the apron / collar surface
    cm = (B.CLS == 9) & B.MASK
    for x in range(24, 43):
        for z in range(44, 72):
            x0, x1, ya, yb = _cell_px(P, 'front', x, z)
            blk = cm[ya:yb, x0:x1]
            if blk.mean() < 0.22:
                continue
            y0 = _front_y(occ, x, z)
            if y0 is None:
                continue
            c = np.median(img[ya:yb, x0:x1][blk], 0)
            yy = y0 if z >= 56 or (30 <= x <= 35 and 43 <= z <= 55) else y0
            col[x, yy, z] = np.clip(c * LIGHT, 0, 255)
    # ---- salt pouch: sheet bbox x 241..267, y 313..347 -> cells x 38..44, z 36..44; hangs 2 voxels proud of the apron
    cls_f = (B.CLS == 5) & B.MASK
    for x in range(38, 45):
        for z in range(36, 46):
            x0, x1, ya, yb = _cell_px(P, 'front', x, z)
            if cls_f[ya:yb, x0:x1].mean() < 0.5:
                continue
            y0 = _front_y(occ, x, z)
            if y0 is None:
                continue
            c = np.median(img[ya:yb, x0:x1].reshape(-1, 3), 0) * LIGHT
            for yy in range(max(y0 - 3, 4), y0):
                occ[x, yy, z] = True
                edge = (x in (38, 44)) or z == 36
                col[x, yy, z] = np.clip(c * (0.82 if edge else 1.0), 0, 255)
            col[x, y0, z] = np.clip(c, 0, 255)


def late_props(P, occ, col, cls):
    # long hair behind the body follows the sheet BACK hair silhouette (the V-shaped tip): drop hair voxels outside it
    F, Bk, Sd, Fc, Bc, Sc, Bl = P.B.view_maps()
    yb = np.array([max([y for y in range(D) if Sc[y, z] not in (0, 1, 9)] or [0]) for z in range(H)])
    for z in range(HAIR_BACK['z0'], HAIR_BACK['z1']):
        for x in range(W):
            if Bc[x, z] == 1:
                continue
            ys = np.nonzero(occ[x, :, z] & (cls[x, :, z] == 1))[0]
            ys = ys[ys > yb[z] + 1]
            occ[x, ys, z] = False
    broom(P, occ, col, cls)
    hair_tag(P, occ, col, cls)


def hair_tag(P, occ, col, cls):
    """second tiny ofuda tucked into the left side of the hair: sheet FRONT x 272..292 / SIDE y 14..21, z 92..100."""
    paper = np.array((223, 208, 196.)) * LIGHT; ink = np.array((60, 52, 48.))
    for z in range(92, 101):
        for y in range(14, 22):
            xs = np.nonzero(occ[:, y, z])[0]
            if not len(xs):
                continue
            x = xs.max() + 1
            occ[x, y, z] = True
            mark = (y in (16, 17, 18)) and (z in (95, 96, 97)) and not (y == 17 and z == 96)
            col[x, y, z] = ink if mark else paper * (0.9 if (y == 14 or z == 92) else 1.0)
            cls[x, y, z] = 5


def broom(P, occ, col, cls):
    """short ritual broom slung diagonally across the back (BACK view: tan head at the character's right shoulder,
    handle running down to the left hip, flared brown bristle fan).  The sheet FRONT shows it mirrored; BACK + SIDE win.
    Colours come from the BACK view pixels of the broom (class 9) x LIGHT."""
    img = _raw(); B = P.B
    cm = (B.CLS == 9) & B.MASK
    base = np.array((137, 98, 66.)) * LIGHT
    occ0 = occ.copy()                        # the body surface the broom rests on (not the broom itself)

    def sample(x, z, default):
        x0, x1, ya, yb = _cell_px(P, 'back', x, z)
        blk = cm[ya:yb, x0:x1]
        if blk.sum() < 3:
            return default
        return np.median(img[ya:yb, x0:x1][blk], 0) * LIGHT

    def surf_y(x, z):
        x = int(np.clip(x, 0, W - 1)); z = int(np.clip(z, 0, H - 1))
        win = occ0[max(0, x - 1):x + 2, :, max(0, z - 1):z + 2]
        ys = np.nonzero(win.any((0, 2)))[0]
        return int(ys.max()) if len(ys) else 30

    def put(x, y, z, c):
        if 0 <= x < W and 0 <= y < D and 0 <= z < H:
            occ[x, y, z] = True; col[x, y, z] = np.clip(c, 0, 255); cls[x, y, z] = 6

    # polyline (x, z): top under the head, binding, fan end
    P0, P1, P2 = np.array((13.0, 69.0)), np.array((35.0, 50.0)), np.array((47.0, 26.0))
    r = 1.7
    # handle P0 -> P1
    n = 140
    for i in range(n + 1):
        t = i / n; p = P0 + (P1 - P0) * t
        yc = surf_y(p[0], p[1]) + 2.0
        c = sample(p[0], p[1], base)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    x, y, z = int(round(p[0])) + dx, int(round(yc)) + dy, int(round(p[1])) + dz
                    if (x + 0.5 - p[0]) ** 2 + (y + 0.5 - yc) ** 2 + (z + 0.5 - p[1]) ** 2 <= r * r:
                        put(x, y, z, c)
    # binding (darker wrap) around P1
    for i in range(0, 9):
        t = i / 8; p = P1 + (P2 - P1) * t * 0.12; yc = surf_y(p[0], p[1]) + 2.0
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                for dz in range(-3, 4):
                    x, y, z = int(round(p[0])) + dx, int(round(yc)) + dy, int(round(p[1])) + dz
                    if (x + 0.5 - p[0]) ** 2 + (y + 0.5 - yc) ** 2 + (z + 0.5 - p[1]) ** 2 <= (r + 0.6) ** 2:
                        put(x, y, z, base * 0.72)
    # bristle fan P1 -> P2: widens, flat (3 thick), vertical streaks
    d = P2 - P1; L = np.linalg.norm(d); u = d / L; nrm = np.array((-u[1], u[0]))
    for i in range(int(L * 2) + 1):
        t = i / (L * 2); w = 1.5 + 5.5 * t
        for j in np.arange(-w, w + 0.01, 0.5):
            p = P1 + d * t * 1.0 + nrm * j
            yc = surf_y(p[0], p[1]) + 2.0
            c = sample(p[0], p[1], base) * (0.88 if (int(round(j * 1.0)) % 2) else 1.0)
            for dy in (-1, 0, 1):
                put(int(round(p[0])), int(round(yc)) + dy, int(round(p[1])), c)
    # pale head: 3x3x3 cubes in an ellipsoid at the top (character's right shoulder), tan
    tan = np.array((192, 172, 150.)) * LIGHT
    cx0, cz0 = 8.5, 77.0
    for gx in range(3, 15, 3):
        for gz in range(70, 86, 3):
            if ((gx + 1.5 - cx0) / 6.0) ** 2 + ((gz + 1.5 - cz0) / 7.5) ** 2 > 1.0:
                continue
            yc = surf_y(gx + 1, gz + 1) + 2
            for dx in range(3):
                for dy in range(3):
                    for dz in range(3):
                        sh = (1.06 if dz == 2 else 0.84 if dz == 0 else 1.0) * (1.04 if dx == 0 else 0.93 if dx == 2 else 1.0)
                        put(gx + dx, yc - 1 + dy, gz + dz, tan * sh * (0.95 + 0.1 * (((gx * 7 + gz * 3) % 5) / 4.0)))


COMPARE_CROPS = {'front': (95, 35, 345, 500), 'back': (470, 35, 730, 500), 'left': (850, 35, 1085, 500)}
COMPARE_NOTE = '註 Note：設計圖正面與背面的掃帚方向互相矛盾；模型依背面／側面（掃帚頭在角色右肩）。 The sheet FRONT mirrors the broom of BACK; the model follows BACK/SIDE.'
