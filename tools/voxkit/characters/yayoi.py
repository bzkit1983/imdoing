"""Character config: Yayoi (彌生) - reproduces build_yayoi_v4.py exactly.

Everything character specific lives here: the sheet calibration, body zones, authored face / profile maps,
palette, and the hooks that need the character's anatomy (cuffs_hands, paint_body, props).
Shared code: voxkit/pipeline.py (configure(cfg) copies all UPPERCASE names of this module).
"""
import numpy as np
from voxkit.paths import sheet_path

NAME, VERSION = 'yayoi', 'v4'
SHEET = sheet_path('2_yayoi_apose.jpg')

# ------------------------------------------------------------------ grid / calibration
S = 466.0 / 120.0                # sheet px per voxel: figure height on the sheet (466 px) / 120 voxels
GRID = (75, 60, 120)             # x, y (depth, front = y 0), z up
W, D, H = GRID
CXV = 37.5                       # x voxel boundary on the figure centre line (voxel 37 is centred)
CX = 37                          # mirror column of the authored maps
FRONT = dict(cx=208.3, ground=493.0)             # sheet px: centre line / ground of the FRONT view
BACK = dict(cx=580.5, ground=493.0)
SIDE = dict(front=863.0, yoff=6.0, ground=495.0)  # SIDE view: sheet px of the front (y = yoff) / ground
HEAD_Z = 75                      # z >= this is head
TORSO_Z = (20, 75)
SLEEVE = dict(half=16.5, y0=16, y1=35, cuff_y=(19, 31), hand_y=(24, 28))
BUN = dict(cx=CXV, cy=46.0, cz=96.5, rx=10.5, ry=9.0, rz=11.5, ymin=40)     # None = no bun
PIN = dict(z0=103, z1=104, y0=45, y1=46, x0=24, x1=61)                      # None = no hairpin
YF = 9                           # face plane (SIDE: face front at sheet px 875)
CHEEK_BACK = 16                  # side locks hang behind y = 16 (SIDE: face strip y 9-15)
SMOOTH = 1.2
FACE_HALF = 12                   # face box = CX +- 12
FACE_ZR = (81, 103)              # z rows of the face box
VIEWS = [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0), ('three_quarter', -35, 20)]
# az 90 = camera on +x = the character's LEFT side (face toward image left, like the sheet SIDE)

# ------------------------------------------------------------------ shape rules (numbers used by the shared pipeline)
PROP_ZONE = dict(y_max=8, z=(28, 66))        # front protrusions dropped from the hull (props are rebuilt by hand)
BOW = dict(y0=36, red_z=(38, 62), zone_z=(36, 64), max_depth=6, depth_gain=0.75)   # obi bow (BACK red area), dome depth
CROWN = dict(cz=92.0, p=2.4)                 # superellipsoid cap of the hair crown
BANG_Y = ((99, 7), (94, 8))                  # bang cells: z >= 99 -> front y 7, z >= 94 -> y 8, else YF
FOREHEAD_Z = 99                              # skin cells at/above this z sit one voxel behind the face plane
NECK_OFF = 2                                 # neck / collar cells sit 2 voxels behind the face plane
COLLAR_DEPTH = 7
CHIN_CLEAR_TOP = 85                          # below this row nothing stands in front of the collar/neck
BANG_CLEAR_Y = 7
EARS = dict(z=(89, 96), y=(24, 29))          # ear box (SIDE: y 24-28, z 89-95)
PROTECT = [((24, 51), (0, 18), (60, 81))]    # (x, y, z) ranges kept by the despeckle (thin crossed collar)
COMPARE = dict(x=(20, 55), z=(76, 114), y=(2, 40))    # face-compare crop windows in voxels
HEAD_CUT_Z = 72                              # head close-up sheet keeps z >= this
TITLE_ZH = '彌生'
SHEET_CROP = (60, 15, 1090, 548)             # overview: crop of the turnaround sheet (px)
SANITIZE = dict(soft_z=(82, 99), side_zone=(84, 100, 30), wood_z0=95)



# ------------------------------------------------------------------ face, measured on the sheet (px, 1152-wide sheet)
FACE_PX = dict(
    skin_rows=(130, 160, 161, 255),          # full-width rows y 130-160, skin x 161..255 -> 95 px wide
    eye_lash=(166.3, 188.1, 119.4, 126.3),   # upper lash band (L eye) x0,x1,y0,y1
    eye_open=(166.3, 188.1, 126.3, 146.9),   # sclera + iris
    sclera_x=(166.3, 175.0), iris_x=(175.0, 188.1), iris_split_y=138.1,
    highlight=(183.8, 186.9, 126.3, 130.6), lash_flick=(161.9, 166.3, 124.4, 128.8),
    brow=(168.8, 186.9, 107.5, 111.3), blush=(161.9, 175.6, 147.5, 160.6),
    mouth=(202.5, 214.4, 159.0, 161.0), chin_rows={162: (166, 252), 168: (168, 250), 170: (173, 246), 174: (186, 236)},
)
# Colours: calibrated so the soft render of each class equals the sheet cell median of that class; thin features (brow, lash
# lower edge, highlight, mouth) cover only part of a 3.883-px cell on the sheet, so they use the cell's
# area-mean instead of the ink colour -> they read as thin as on the sheet.
FACE_COL = {
    's': (222, 183, 154),   # skin
    't': (206, 165, 136),   # skin in the shade of the bangs / face edge
    'u': (160, 124, 99),    # deep shade / mixed edge cells
    'B': (79, 57, 43),      # brow (1 row, ~62 % cover -> soft dark brown)
    'b': (192, 141, 111),     # brow outer tip (partial cell)
    'L': (49, 32, 20),      # upper lash line
    'g': (104, 90, 85),   # lash lower edge over the sclera (57 % lash / 43 % white)
    'W': (227, 218, 214),   # sclera (outer side of the eye)
    'I': (43, 28, 19),      # iris, upper (dark warm brown)
    'i': (82, 48, 32),      # iris, lower (lighter brown)
    'H': (229, 223, 217),   # catch-light (sheet: ~0.8 x 1.1 voxel, inner-top of the iris)
    'P': (214, 151, 132),   # blush
    'p': (220, 166, 142),   # blush edge (half cell)
    'M': (177, 133, 108),   # mouth (2-px line on a 3.9-px cell)
    'N': (129, 87, 56),     # neck in the chin shadow
    'c': (255, 255, 255),   # white under-collar beside the chin
}
HAIR_C = (40, 40, 42)
SKIN = FACE_COL['s']

# Face pixel map: every cell is the sheet FRONT cell at 3.883 px/voxel (grid origin = face centre line,
# ground), classified per pixel and then hand-checked.  Legend:
#  k hair (bang / lock in the face plane)   s t u skin / shade   B b brow   L lash   g lash edge
#  W sclera   I i iris   H catch-light   P p blush   M mouth   N neck   c collar   . not part of the face
FACE_X0 = 24
FACE_MAP = {   # x = 24 .. 50 (27 columns; centre x=37 is column 13). transcribed cell-by-cell from the sheet grid
    106: "kkkkkkkkkkkkkkkkkkkkkkkkkkk",
    105: "kkkkkkkkkkkkkkkkkkuukkkkkkk",
    104: "kkkkkkkkkkkkkkkkkkttukkkkkk",
    103: "kkkkkkkkkkkkkkkkkuttukkkkkk",
    102: "kkkkkuttkkkkkkkuutsstkkkkkk",
    101: "kkkkktttkkkkkkkssssstkkkkkk",
    100: "kkkkktttkkkkkkussssstkkkkkk",
    99: "kkkkktttkkkkuttssssstkkkkkk",
    98: "kkbBBBBBkkkuttsssstBBBBBkkk",
    97: "kkutssstkkktsssssssssstukkk",
    96: "kkutssstkkktssssssssssstkkk",
    95: "kuuLLLLLtttsssssssuLLLLLukk",
    94: "kLLggLLLtsssssssssuLLLggLLk",
    93: "kutWWIIHtssssssssstHIIWWtuk",
    92: "kssWWIIItsssssssssuIIIWWtuk",
    91: "kssWWIIItsssssssssuIIIWWtuk",
    90: "kssWWiiitsssssssssuiiiWWttk",
    89: "kssWWiiitsssssssssuiiiWWttk",
    88: "kPPPPsssssssssssssssssPPPPk",
    87: "kPPPPsssssssssssssssssPPPPk",
    86: "kPPPPsssssssssssssssssPPPPk",
    85: "kuPppsssssssMMMsssssssppPPk",
    84: "kkkssssssssssssssssssssstkk",
    83: ".cctssssssssssssssssssssuc.",
    82: ".ccccssssssssssssssssuuccc.",
    81: ".ccc...NNNNNNNNNNNNNN...cc.",
}

# SIDE map: sheet SIDE cells, columns y = 8 .. 15 (the face strip in profile), painted on the outermost
# face column of each row (both sides).  '.' = empty (background on the sheet).
SIDE_Y0 = 8
SIDE_MAP = {           # v4: skin / shade / hair only.  v3 painted brow, lash, iris, sclera and blush here,
    98: "kktttkkk",        # i.e. on the lateral planes of the head -> a second pair of eyes on the sides.
    97: "kktttkkk",
    96: "kktttkkk",
    95: "kkttttku",
    94: "kkttssku",
    93: "..ttssst",
    92: "..stssst",
    91: "..ssssst",
    90: "..ssssst",
    89: ".ssssttt",
    88: ".ssssttt",
    87: ".sssssst",
    86: ".tssssst",
    85: "..sssttt",
    84: "...ssttt",
    83: "...tstuN",
    82: ".....uuu",
}
# face-plane rim rows whose outermost front cell carries a feature colour (blush, lash flick): a hair lock
# voxel in the face plane beside them (the sheet FRONT shows hair at x=24/50 on these rows) covers the
# feature's lateral face, so the feature is visible from the front only.
RIM_LOCK_ROWS = ()        # tried hair-lock voxels here: from the side they read as dark spots -> rim cells
#                            become skin in sanitize_head() instead
FEATURE_CH = 'BbLgWIiHPpM'
JAW_Y = {82: 11, 83: 12, 84: 14, 85: 15}       # profile jaw line: skin side face only up to this y
NECK_HALF = 6



# ------------------------------------------------------------------ hooks (character anatomy)
def cuffs_hands(P, occ, Fc):
    """hand-authored sleeve ends: a 2-3 voxel cream cuff ring on the sleeve bottom (rows taken from the
    FRONT cream cells, so the diagonal follows the sheet) and a clean rectangular skin hand under it."""
    cuff = np.zeros((W, H), bool); hand = np.zeros((W, H), bool)
    y0, y1 = SLEEVE['y0'] + 1, SLEEVE['y1'] - 1
    for side in (-1, 1):
        cols = [x for x in range(W) if (x + 0.5 - CXV) * side >= SLEEVE['half'] - 1]
        hx, hz = [], []
        for x in cols:
            cz = [z for z in range(28, 56) if Fc[x, z] == 5]
            rz = [z for z in range(28, 72) if Fc[x, z] == 2]
            if not cz or not rz:
                continue
            lo, hi = min(cz), min(cz) + 2
            if occ[x, :, hi + 1:hi + 5].sum() < 20:      # cuff only under real sleeve, no flare planks
                continue
            above = np.nonzero(occ[x, :, hi + 2:hi + 5].any(1))[0]
            ya, yb = max(above.min(), y0), min(above.max(), y1)        # follow the sleeve section above
            for z in range(lo, hi + 1):
                cuff[x, z] = True
                occ[x, :, z] = False
                occ[x, ya:yb + 1, z] = True
            occ[x, :, :lo] = occ[x, :, :lo] & (np.arange(H)[None, :lo] < 20)   # nothing hangs below the cuff
            for z in range(lo - 8, lo + 1):
                if Fc[x, z] in (4, 7):
                    hx.append(x); hz.append(z)
        # below the cuffs, sleeve columns keep only robe/hakama cells (no slivers)
        for x in cols:
            for z in range(20, 56):
                if not cuff[x, z] and Fc[x, z] != 2 and occ[x, :, z].any() and z < 50:
                    occ[x, :, z] = False
        if hx:
            xa, xb = int(np.percentile(hx, 10)), int(np.percentile(hx, 90))
            za, zb = min(hz), max(hz)
            for x in range(xa, xb + 1):
                for z in range(za, zb + 1):
                    hand[x, z] = True
                    occ[x, SLEEVE['hand_y'][0]:SLEEVE['hand_y'][1] + 1, z] = True
    return occ, cuff, hand


def paint_body(P, occ, col, cls, cuff, hand, bow, bun):
    """cuffs, hands, geta / tabi, bun rim (from v4 paint())."""
    # ---- cuffs and hands: clean single tones
    cuffc = np.array((232, 214, 190.)); handc = np.array(SKIN, float) * 0.98
    for x, z in zip(*np.nonzero(cuff)):
        for y in np.nonzero(occ[x, :, z])[0]:
            col[x, y, z] = P.jitter(cuffc, x, y, z, 0.02); cls[x, y, z] = 5
    for x, z in zip(*np.nonzero(hand)):
        for y in np.nonzero(occ[x, :, z])[0]:
            col[x, y, z] = P.jitter(handc, x, y, z, 0.015); cls[x, y, z] = 4
    # ---- geta: wood only below the plate top; tabi region: no wood specks except straps
    geta = np.array((104, 70, 43.)); geta_d = np.array((52, 33, 17.)); tabi = np.array((226, 216, 205.))
    for x, y, z in zip(*np.nonzero(occ & (np.arange(H)[None, None, :] <= 6))):
        col[x, y, z] = P.jitter(geta_d if z <= 2 else geta, x, y, z, 0.05)
    for x, y, z in zip(*np.nonzero(occ & (np.arange(H)[None, None, :] >= 7) & (np.arange(H)[None, None, :] <= 15))):
        c = col[x, y, z]
        if c.mean() > 120 or z >= 10:
            col[x, y, z] = P.jitter(tabi, x, y, z, 0.03) if c.mean() > 110 or z < 12 else c
        else:
            col[x, y, z] = P.jitter((70, 45, 28), x, y, z, 0.05)      # strap
    # ---- bun: slightly lighter rim on the back so it separates from the head (sheet bun cubes read lighter)
    hair_l = np.array((50, 50, 54.))
    for x, y, z in zip(*np.nonzero(bun & occ)):
        r = ((x + 0.5 - BUN['cx']) / BUN['rx']) ** 2 + ((z + 0.5 - BUN['cz']) / BUN['rz']) ** 2
        if r > 0.62 and z > BUN['cz'] - 2 and (y + 1 >= D or not occ[x, y + 1, z]):
            col[x, y, z] = P.jitter(hair_l, x, y, z, 0.05)


def props(P, occ, col):
    """hand-authored ledger, ink case and brush (positions measured on FRONT, same screen sides)."""
    cream = np.array((236, 222, 196.)); line = np.array((196, 178, 150.)); cover = np.array((112, 74, 44.))
    cover_d = np.array((84, 54, 30.)); strap = np.array((150, 104, 62.))
    case = np.array((62, 63, 66.)); case_d = np.array((44, 45, 48.)); band = np.array((132, 92, 52.))
    wood = np.array((184, 140, 92.)); wood_d = np.array((120, 84, 50.)); tip = np.array((28, 24, 22.))

    def put(x, y, z, c):
        if 0 <= x < W and 0 <= y < D and 0 <= z < H:
            occ[x, y, z] = True; col[x, y, z] = c

    def body_front(x, z):
        ys = np.nonzero(occ[x, :, z])[0]
        return ys[0] if len(ys) else 12
    # ledger: x 18..30, z 39..56, 3 deep, in front of the robe
    for x in range(18, 31):
        for z in range(39, 57):
            bf = max(body_front(x, z), 10)
            for y in range(7, bf):
                border = x in (18, 30) or z in (39, 56)
                if y == 7:                           # front face
                    if border:
                        c = cover
                    elif x == 19 or x == 29 or z in (40, 55):
                        c = cover_d if x == 19 else cream          # spine shadow on the left
                    else:
                        c = line if (z - 41) % 3 == 0 else cream    # page lines
                else:
                    c = cover if border and z in (39, 56) else (line if x in (18, 30) and (z % 2) else cream)
                    if x == 18:
                        c = cover
                put(x, y, z, P.jitter(c, x, y, z, 0.02))
    for x in range(17, 32):                          # strap round the ledger
        for z in (45, 46):
            put(x, 6, z, P.jitter(strap, x, 6, z, 0.03))
    # ink case: x 45..53, z 37..51
    for x in range(45, 54):
        for z in range(37, 52):
            bf = max(body_front(x, z), 10)
            for y in range(7, bf):
                c = case_d if (x in (45, 53) or z in (37, 51)) else case
                if z in (44, 45, 46):
                    c = band
                put(x, y, z, P.jitter(c, x, y, z, 0.04))
    for x in range(44, 55):
        put(x, 6, 45, P.jitter(band, x, 6, 45, 0.03))
    for z in range(38, 51, 2):                       # little stitch/latch at the front
        put(49, 6, z, case_d)
    # brush: 2x2 stick from z 40 (x 49) up to z 62 (x 47), in front of the case, dark tip at the top
    for z in range(40, 63):
        xc = int(round(49 - 2 * (z - 40) / 22))
        c = tip if z >= 60 else (wood_d if z in (57, 58) else wood)
        for dx in (0, 1):
            for y in (4, 5):
                put(xc + dx, y, z, P.jitter(c, xc + dx, y, z, 0.03))
    # hairpin through the bun (FRONT: long end to the viewer's right)
    pinc = np.array((150, 100, 58.))
    for x in range(PIN['x0'], PIN['x1'] + 1):
        for y in range(PIN['y0'], PIN['y1'] + 1):
            for z in range(PIN['z0'], PIN['z1'] + 1):
                put(x, y, z, pinc * (0.82 if z == PIN['z0'] else 1.0) * (0.85 if x == PIN['x1'] else 1))
