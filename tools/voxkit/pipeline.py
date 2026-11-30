"""voxkit.pipeline - the shared character-VOX pipeline (generalised from build_yayoi_v4.py).

configure(cfg) copies every UPPERCASE field of a character config into this module (one character per
process) and derives FACE_COLS / FACE_X.  build(log) returns (occ, col); build_all() writes the .vox.

Stages
  1  view_maps()          FRONT/BACK/SIDE silhouettes + material classes sampled on the voxel grid
  2  build_occupancy()    visual hull, props dropped, superellipse rounding, head/crown rounding, bow, bun
  3  face_geometry()      one flat face plane, bangs flush, jaw/profile strip   (authored FACE_MAP / SIDE_MAP)
  4  cuffs_hands()        character hook (arms/hands are character specific)
  5  colour()             best-view colour sampling from the de-lit sheet + despeckle
  6  snap_hair()          hair -> 3x3x3 cubes
  7  paint_face()         authored face / profile colours (reserved palette entries)
  8  cfg.paint_body()     character hook: cuffs, hands, footwear, bun rim ...
  9  cfg.props(), ears(), neck_core(), final_snap(), hair_blocks(), sanitize_head()
 10  quantise_reserved()  <=255 colours, authored colours kept exactly
 11  exposure_report()    feature colours may only be visible from the front (must be 0 elsewhere)
"""
import os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage as nd

from . import core as B
from .vox_io import write_vox_indexed, read_vox, grid_from_vox

CFG = None
RESERVED = None
RIM_LOCKS = []


def configure(cfg):
    global CFG, RESERVED, FACE_COLS, FACE_X, SKIN
    CFG = cfg
    B.configure(cfg)
    g = globals()
    for k in dir(cfg):
        if k.isupper():
            g[k] = getattr(cfg, k)
    g['W'], g['D'], g['H'] = cfg.GRID
    g['FACE_COLS'] = {(FACE_X0 + i, z): ch for z, r in cfg.FACE_MAP.items() for i, ch in enumerate(r) if ch != '.'}
    g['FACE_X'] = getattr(cfg, 'FACE_X', None) or (cfg.CX - cfg.FACE_HALF, cfg.CX + cfg.FACE_HALF)
    # optional generalisations (defaults reproduce Yayoi v4 exactly)
    g['MIRROR_SUM'] = getattr(cfg, 'MIRROR_SUM', 2 * cfg.CX)          # mirror column pair sum (odd = face symmetric about a boundary)
    g['HAIR_SNAP_Z0'] = getattr(cfg, 'HAIR_SNAP_Z0', cfg.HEAD_Z - 6)   # hair above this z is snapped to 3x3x3 cubes / blocks
    g['HAIR_FINAL_Z0'] = getattr(cfg, 'HAIR_FINAL_Z0', cfg.HEAD_Z)
    g['SKIP_CLASSES'] = tuple(getattr(cfg, 'SKIP_CLASSES', ()))        # sheet classes never sampled onto voxels (props drawn by hand)
    g['HAIR_K'] = getattr(cfg, 'HAIR_K', 3)                            # hair cube size in voxels (grid dims must divide by it)
    g['HAIR_BACK'] = getattr(cfg, 'HAIR_BACK', None)                   # long hair behind the body (see build_occupancy)
    g['PROP_ZONE'] = getattr(cfg, 'PROP_ZONE', None)
    g['BOW'] = getattr(cfg, 'BOW', None)
    g['NUDGE_COLLISIONS'] = getattr(cfg, 'NUDGE_COLLISIONS', False)
    g['DARK_CH'] = getattr(cfg, 'DARK_CH', 'BbLgIi')
    g['SOFT_CH'] = getattr(cfg, 'SOFT_CH', 'PpM')
    g['SKIN'] = cfg.FACE_COL['s']
    g['STEM'] = cfg.NAME + ('_' + cfg.VERSION if cfg.VERSION else '')
    RESERVED = np.zeros(cfg.GRID, bool)
    del RIM_LOCKS[:]


def mir(x):
    return MIRROR_SUM - x


def bun_ymin():
    return BUN['ymin'] if BUN else D


def bun_mask(X, Y, Z, grow, ycut):
    """hair-bun ellipsoid (optional: BUN = None for characters without one); grow = extra radius,
    ycut = also cut away y < ymin - ycut."""
    if not BUN:
        return np.zeros(X.shape, bool)
    m = (((X + 0.5 - BUN['cx']) / (BUN['rx'] + grow)) ** 2 + ((Y + 0.5 - BUN['cy']) / (BUN['ry'] + grow)) ** 2 +
         ((Z + 0.5 - BUN['cz']) / (BUN['rz'] + grow)) ** 2) <= 1.0
    if ycut is not None:
        m &= Y >= BUN['ymin'] - ycut
    return m


def pin_mask(shape, pad):
    """hairpin / hair-stick box (optional: PIN = None)."""
    m = np.zeros(shape, bool)
    if PIN:
        m[PIN['x0'] - pad:PIN['x1'] + 1 + pad, PIN['y0'] - pad:PIN['y1'] + 1 + pad, PIN['z0'] - pad:PIN['z1'] + 1 + pad] = True
    return m


def row_edge(z):
    """outermost non-empty face-map columns of row z (lock or skin)."""
    xs = [x for (x, zz), ch in FACE_COLS.items() if zz == z and ch not in 'cN' and FACE_X[0] <= x <= FACE_X[1]]
    return (min(xs), max(xs)) if xs else None


def sheet_front_cells(zs, xs):
    """median colour of each sheet FRONT cell (x, z) on the voxel grid."""
    ref = np.asarray(Image.open(B.REF).convert('RGB')).astype(float)
    out = {}
    for z in zs:
        for x in xs:
            x0 = B.FRONT['cx'] + (x - CXV) * S; y1 = B.FRONT['ground'] - z * S
            a = ref[int(round(y1 - S)):int(round(y1)), int(round(x0)):int(round(x0 + S))].reshape(-1, 3)
            out[(x, z)] = np.median(a, 0)
    return out


def sheet_side_cells(zs, ys):
    ref = np.asarray(Image.open(B.REF).convert('RGB')).astype(float)
    out = {}
    for z in zs:
        for y in ys:
            x0 = B.SIDE['front'] + (y - B.SIDE['yoff']) * S; y1 = B.SIDE['ground'] - z * S
            a = ref[int(round(y1 - S)):int(round(y1)), int(round(x0)):int(round(x0 + S))].reshape(-1, 3)
            out[(y, z)] = np.median(a, 0)
    return out


def build_occupancy(F, Bk, Sd, Fc, Bc, Sc, Bl, log):
    occ = F[:, None, :] & Sd[None, :, :]
    X, Y, Z = np.meshgrid(np.arange(W), np.arange(D), np.arange(H), indexing='ij')
    torso = (Z >= TORSO_Z[0]) & (Z < TORSO_Z[1])
    # front protrusions are rebuilt by hand (props) -> drop them from the hull
    if PROP_ZONE:
        occ &= ~(torso & (Y <= PROP_ZONE['y_max']) & (Z >= PROP_ZONE['z'][0]) & (Z <= PROP_ZONE['z'][1]))
    hairzone = np.zeros(occ.shape, bool)
    if HAIR_BACK:                       # long hair behind the body: beyond the body's back edge only BACK-view hair cells stay
        yb = np.zeros(H, int)
        for z in range(H):
            ys = np.nonzero((Sc[:, z] > 0) & ~np.isin(Sc[:, z], HAIR_BACK.get('ignore', (1,))))[0]
            yb[z] = ys.max() if len(ys) else 0
        yb = np.maximum.accumulate(yb[::-1])[::-1] if False else yb
        ybz = np.array([max(yb[max(0, z - 1):z + 2].max(), HAIR_BACK['y_min']) for z in range(H)])
        hair_b = (Bc == 1)[:, None, :] & (Y > ybz[None, None, :]) & (Z < HAIR_BACK['z1']) & (Z >= HAIR_BACK['z0'])
        beyond = (Y > ybz[None, None, :]) & (Z < HAIR_BACK['z1']) & (Z >= HAIR_BACK['z0'])
        occ = (occ & ~beyond) | (hair_b & F[:, None, :] & Sd[None, :, :])
        hairzone = beyond & occ
    # bow: puffy depth from distance-to-edge of the BACK red area, creases split the loops
    # BOW (optional): back-pack / obi bow = BACK-view red (class 3) with a distance-to-edge dome depth
    if BOW:
        red = nd.binary_closing(Bc == 3, iterations=1) | ((Bc == 1) & nd.binary_dilation(Bc == 3, iterations=1))
        zz = np.arange(H)[None, :]
        red &= (zz >= BOW['red_z'][0]) & (zz <= BOW['red_z'][1])
        core = red & (Bc != 1)
        edt = nd.distance_transform_edt(core)
        crease = Bl < nd.uniform_filter(Bl, 5) - 10
        depth = np.clip(np.ceil(edt * BOW['depth_gain']), 1, BOW['max_depth']) - crease * 1
        back_zone = (Y >= BOW['y0']) & (Z >= BOW['zone_z'][0]) & (Z <= BOW['zone_z'][1])
    else:
        red = np.zeros((W, H), bool); back_zone = np.zeros(occ.shape, bool)
    body = occ & ~back_zone & ~((Z >= HEAD_Z) & (Y >= bun_ymin())) & ~hairzone
    sleeve = (np.abs(X + 0.5 - CXV) >= SLEEVE['half']) & (Z < HEAD_Z - 3)
    body &= ~(sleeve & ((Y < SLEEVE['y0']) | (Y > SLEEVE['y1'])))
    log(f'hull {occ.sum()}  body {body.sum()}')
    rp = getattr(CFG, 'ROUND_P', (3.0, 3.2))                      # optional: superellipse exponents (legs, torso)
    body = B.superellipse_round(body, range(0, TORSO_Z[0]), rp[0])
    body = B.superellipse_round(body, range(*TORSO_Z), rp[1])
    if HAIR_BACK:                       # the long hair mass is rounded on its own and merged back in
        hz = B.superellipse_round(hairzone, range(HAIR_BACK['z0'], min(HAIR_BACK['z1'], HEAD_Z)), HAIR_BACK.get('p', 2.6))
        body = body | (hz & (Z < HEAD_Z))
    body = head_round(body)
    sm = nd.gaussian_filter(body.astype(float), SMOOTH)
    body = (sm > 0.5) | (body & (Z < 5))
    body = crown_round(body)
    # bow (not limited by the SIDE silhouette any more)
    if BOW:
        bow = red[:, None, :] & (Y >= BOW['y0']) & ((Y - (BOW['y0'] - 1)) <= depth[:, None, :]) & \
            (Z >= BOW['zone_z'][0]) & (Z <= BOW['zone_z'][1])
        bow &= (Y <= BOW['y0'] - 1 + BOW['max_depth'])
    else:
        bow = np.zeros(occ.shape, bool)
    # bun
    bun = bun_mask(X, Y, Z, 0, 4)
    final = body | bow | bun
    return final, bow, bun


def head_round(occ):
    out = occ.copy()
    ex_f = getattr(CFG, 'HEAD_ROUND', (2.8, 4.5, 2.3, 2.3))        # optional: (front x, front y, back x, back y) superellipse exponents
    for z in range(HEAD_Z, H):
        lab, n = nd.label(occ[:, :, z])
        for i in range(1, n + 1):
            xs, ys = np.nonzero(lab == i)
            if len(xs) < 6:
                continue
            cx = (xs.min() + xs.max() + 1) / 2; rx = (xs.max() - xs.min() + 1) / 2
            cy = (ys.min() + ys.max() + 1) / 2; ry = (ys.max() - ys.min() + 1) / 2
            dx = np.abs((xs + 0.5 - cx) / rx); dy = np.abs((ys + 0.5 - cy) / ry)
            front = (ys + 0.5 < cy) & (z <= FACE_ZR[1] + 4)
            val = np.where(front, dx ** ex_f[0] + dy ** ex_f[1], dx ** ex_f[2] + dy ** ex_f[3])
            out[xs[val > 1], ys[val > 1], z] = False
    return out


def crown_round(occ):
    """round the top of the hair mass with a superellipsoid cap (HD crown was boxy)."""
    X, Y, Z = np.meshgrid(np.arange(W), np.arange(D), np.arange(H), indexing='ij')
    head = occ & (Z >= HEAD_Z)
    xs, ys, zs = np.nonzero(head & (Y < bun_ymin()))
    cx = (xs.min() + xs.max() + 1) / 2; rx = (xs.max() - xs.min() + 1) / 2 + 0.5
    cy = (ys.min() + ys.max() + 1) / 2; ry = (ys.max() - ys.min() + 1) / 2 + 0.5
    cz = CROWN['cz']; rz = H - cz
    v = (np.abs((X + 0.5 - cx) / rx) ** CROWN['p'] + np.abs((Y + 0.5 - cy) / ry) ** CROWN['p'] + np.abs((Z + 0.5 - cz) / rz) ** CROWN['p'])
    cut = (Z > cz) & (v > 1.0) & occ
    return occ & ~cut


def face_geometry(occ):
    """one flat face plane at y=YF (no stepped rows -> no shading bands), bangs and the cheek locks of the
    face map sit in that plane, the collar one voxel and the neck two voxels behind it; side locks stay
    behind y=CHEEK_BACK so the face strip shows in profile."""
    for (x, z), ch in FACE_COLS.items():
        if ch == 'k':                                   # bangs overhang the forehead (SIDE: hair front y 6-8)
            y0 = YF
            for zt, yt in BANG_Y:                       # ((z_threshold, y_front), ...) highest first
                if z >= zt:
                    y0 = yt; break
        elif z >= FOREHEAD_Z:
            y0 = YF - 1                                 # forehead windows between the bangs
        else:
            y0 = YF + {'N': NECK_OFF, 'c': NECK_OFF}.get(ch, 0)
        occ[x, :y0, z] = False
        yb = np.nonzero(occ[x, :, z])[0]
        yb = yb.max() if len(yb) else y0 + 10
        if ch == 'N':
            occ[x, y0, z] = True
        elif ch == 'c':                                 # collar block rising beside the jaw (not a floating plate)
            occ[x, y0:y0 + COLLAR_DEPTH, z] = True
        else:
            occ[x, y0:max(yb, y0 + 10) + 1, z] = True
    # face-box cells that are not in the map (below the chin): nothing in front of the collar/neck
    for z in range(FACE_ZR[0] - 6, CHIN_CLEAR_TOP):
        for x in range(FACE_X[0], FACE_X[1] + 1):
            if (x, z) not in FACE_COLS:
                occ[x, :YF + 2, z] = False
    # bangs above the map, flush with the face plane
    for z in range(max(FACE_MAP) + 1, min(FACE_ZR[1] + 9, H)):
        occ[FACE_X[0]:FACE_X[1] + 1, :BANG_CLEAR_Y, z] = False
    # profile: nothing outside the face edge in front of y=CHEEK_BACK
    for z in range(min(SIDE_MAP), max(SIDE_MAP) + 1):
        e = row_edge(z)
        if e is None:
            continue
        occ[:e[0], :CHEEK_BACK, z] = False
        occ[e[1] + 1:, :CHEEK_BACK, z] = False
        for x in (e[0], e[1]):
            row = SIDE_MAP[z]
            for j, ch in enumerate(row):
                y = SIDE_Y0 + j
                if ch != '.' and y >= YF:
                    lo, hi = sorted((x, CX))
                    occ[lo:hi + 1, y, z] = True
    # chin: the bottom face row sits one voxel back, the jaw curves back toward the ear in profile
    for z, yj in JAW_Y.items():
        for x in range(W):
            if abs(x - CX) > NECK_HALF:
                occ[x, yj + 1:CHEEK_BACK, z] = False
    # (a one-row chin recess was tried: the renderer's AO darkened that row by ~29 % in the front view, so the
    #  chin front stays in the face plane and the jaw recedes only at the sides, JAW_Y above)
    # hair lock voxels covering the lateral face of rim feature cells
    for z in RIM_LOCK_ROWS:
        e = row_edge(z)
        for x, xo in ((e[0], e[0] - 1), (e[1], e[1] + 1)):
            if FACE_COLS.get((x, z), 'k') in FEATURE_CH:
                occ[xo, YF - (1 if z >= BANG_Y[-1][0] else 0):YF + 2, z] = True
                RIM_LOCKS.append((xo, z))
    return occ


def snap_hair(occ, cls, Fc, Sc, Bc, k=3):
    zmask = np.arange(H)[None, None, :] >= HAIR_SNAP_Z0
    hv = (occ & ((cls == 1) | (cls == 0))).reshape(W // k, k, D // k, k, H // k, k).mean((1, 3, 5))
    hb = (cls == 1).reshape(W // k, k, D // k, k, H // k, k).sum((1, 3, 5)) > 0
    up = lambda a: np.repeat(np.repeat(np.repeat(a, k, 0), k, 1), k, 2)
    full = up(hv >= 0.5); hbf = up(hb)
    region = hbf & zmask & ~((cls != 1) & (cls != 0) & occ)
    region[FACE_X[0] - 1:FACE_X[1] + 2, :CHEEK_BACK + 1, FACE_ZR[0] - 3:FACE_ZR[1] + 9] = False
    allowed = (Fc == 1)[:, None, :] & (Sc == 1)[None, :, :] & np.isin(Bc, [0, 1])[:, None, :]
    add = region & full & ~occ & allowed
    rem = region & ~full & occ & (cls == 1)
    return (occ | add) & ~rem


def colour(occ, protect):
    col = np.zeros((W, D, H, 3)); have = np.zeros((W, D, H), bool); cls = np.zeros((W, D, H), np.uint8)
    cm = B.CLS * B.MASK

    def take(x, y, z, fn, u, v):
        c = B.cell_stat(fn, u, v, B.IMG_D, 'med')
        k = B.cell_stat(fn, u, v, cm, 'mode')
        if c is None or k == 0 or k in SKIP_CLASSES:
            return
        col[x, y, z] = c; cls[x, y, z] = k; have[x, y, z] = True
    G = nd.gaussian_filter(occ.astype(float), 2.0)
    nrm = -np.stack(np.gradient(G), -1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)
    best = np.full((W, D, H), -9.0); src = np.zeros((W, D, H), np.int8)

    def cand(x, y, z, k, s):
        if s > best[x, y, z]:
            best[x, y, z] = s; src[x, y, z] = k
    for x in range(W):
        for z in range(H):
            ys = np.nonzero(occ[x, :, z])[0]
            if len(ys):
                cand(x, ys[0], z, 1, -nrm[x, ys[0], z, 1]); cand(x, ys[-1], z, 2, nrm[x, ys[-1], z, 1] * 0.97)
    for y in range(D):
        for z in range(H):
            xs = np.nonzero(occ[:, y, z])[0]
            if len(xs):
                cand(xs[-1], y, z, 3, nrm[xs[-1], y, z, 0]); cand(xs[0], y, z, 4, -nrm[xs[0], y, z, 0] * 0.9)
    for x, y, z in zip(*np.nonzero(src)):
        if best[x, y, z] < 0.15:
            continue
        k = src[x, y, z]
        if k == 1: take(x, y, z, B.px_front, x, z)
        elif k == 2: take(x, y, z, B.px_back, x, z)
        else: take(x, y, z, B.px_side, y, z)
    # despeckle (strong): isolated wood / cream / other voxels take the local majority
    surf = occ & ~nd.binary_erosion(occ)
    for _ in range(3):
        for x, y, z in zip(*np.nonzero(surf & have & np.isin(cls, [4, 5, 6, 7, 8]) & ~protect)):
            sl = (slice(max(0, x - 1), x + 2), slice(max(0, y - 1), y + 2), slice(max(0, z - 1), z + 2))
            kk = cls[sl][have[sl]]
            thr = 7 if z >= HEAD_Z - 8 else 4                 # hair edges: be aggressive
            if (kk == cls[x, y, z]).sum() <= thr:
                vals, cnt = np.unique(kk[kk != cls[x, y, z]], return_counts=True)
                if len(vals):
                    k = vals[cnt.argmax()]
                    m = have[sl] & (cls[sl] == k)
                    col[x, y, z] = np.median(col[sl][m], 0); cls[x, y, z] = k
    idx = nd.distance_transform_edt(~have, return_distances=False, return_indices=True)
    return col[idx[0], idx[1], idx[2]], cls[idx[0], idx[1], idx[2]]


def jitter(c, x, y, z, amt=0.035):
    h = ((int(min(x, mir(x))) * 73856093) ^ (int(y) * 19349663) ^ (int(z) * 83492791)) & 0xffff
    return np.clip(np.array(c, float) * (1 + amt * ((h / 65535.0) * 2 - 1)), 0, 255)


def paint_face(occ, col, cls):
    """authored profile strip + front face map + neck tone (generic)."""
    fc = FACE_COL
    # ---- profile strip (SIDE map) on the outermost face column of each row
    for z, row in SIDE_MAP.items():
        e = row_edge(z)
        if e is None:
            continue
        for x in e:
            for j, ch in enumerate(row):
                y = SIDE_Y0 + j
                if ch == '.' or not occ[x, y, z]:
                    continue
                col[x, y, z] = HAIR_C if ch == 'k' else FACE_COL[ch]
                cls[x, y, z] = 1 if ch == 'k' else 4
                RESERVED[x, y, z] = ch != 'k'
    # ---- front face map on the first voxel of each column (exact colours, reserved in the palette)
    for (x, z), ch in FACE_COLS.items():
        ys = np.nonzero(occ[x, :, z])[0]
        if not len(ys):
            continue
        y0 = ys[0]
        if ch == 'k':
            if col[x, y0, z].mean() > 90:       # sampled hair must not carry skin
                col[x, y0, z] = HAIR_C
            continue
        col[x, y0, z] = FACE_COL[ch]; cls[x, y0, z] = 4; RESERVED[x, y0, z] = True
    # neck (z 75-80): the sheet's own cell colours (chin shadow gradient)
    neck = sheet_front_cells(range(FACE_ZR[0] - 6, FACE_ZR[0]), range(CX - 7, CX + 8)) if getattr(CFG, 'NECK_SAMPLE', True) else {}   # False: keep the authored 'N' tone
    for (x, z), c in neck.items():
        ys = np.nonzero(occ[x, :, z])[0]
        if len(ys) and c[0] > c[2] + 25 and c.mean() > 70:
            col[x, ys[0], z] = c


def ears(occ, col):
    """ears from the sheet SIDE: y 24-28, z 89-95; front column in shade, top row in the hair shadow."""
    for side in (-1, 1):
        for z in range(*EARS['z']):
            for y in range(*EARS['y']):
                xs = np.nonzero(occ[:, y, z])[0]
                if not len(xs):
                    continue
                x = xs.min() - 1 if side < 0 else xs.max() + 1
                if 0 <= x < W:
                    occ[x, y, z] = True
                    ch = 'u' if y == EARS['y'][0] else ('t' if (y == EARS['y'][0] + 1 or z == EARS['z'][1] - 1 or z == EARS['z'][0]) else 's')
                    col[x, y, z] = FACE_COL[ch]; RESERVED[x, y, z] = True


def quantise_reserved(col, occ, res, n=255):
    """the authored face colours are kept exactly; everything else is median-cut into the rest."""
    rc = sorted({tuple(int(v) for v in np.round(c)) for c in col[res]})
    g2, p2 = B.quantise(col, occ & ~res, n - len(rc))
    if rc:                          # a sampled palette entry must never equal an authored feature colour (exposure check is by colour)
        rca = np.array(rc, float)
        for i, e in enumerate(p2):
            if np.abs(rca - np.array(e, float)).max(1).min() <= 2:
                d = -4 if max(e) > 4 else 4
                p2[i] = tuple(int(np.clip(v + d, 0, 255)) for v in e)
    grid = g2.copy()
    lut = {c: len(p2) + 1 + i for i, c in enumerate(rc)}
    for x, y, z in zip(*np.nonzero(res)):
        grid[x, y, z] = lut[tuple(int(v) for v in np.round(col[x, y, z]))]
    return grid, list(p2) + rc


def neck_core(occ, col):
    """the jaw cut reveals the neck core behind it: neck shadow tone."""
    for z, yj in JAW_Y.items():
        for y in range(yj + 1, CHEEK_BACK):
            for x in (CX - NECK_HALF, CX + NECK_HALF):
                if occ[x, y, z]:
                    col[x, y, z] = FACE_COL['N']; RESERVED[x, y, z] = True


def final_snap(occ, cls, k=3):
    """re-snap the hair to clean 3x3x3 cubes after all the face/jaw/crown edits (outside the face strip)."""
    Z = np.arange(H)[None, None, :]
    hair = occ & (cls == 1) & (Z >= HAIR_FINAL_Z0) & ~RESERVED
    other = occ & ~hair
    keep = np.zeros(occ.shape, bool)
    keep[FACE_X[0] - 2:FACE_X[1] + 3, :CHEEK_BACK + 1, 78:max(FACE_MAP) + 3] = True   # face strip + bangs
    pin = pin_mask(occ.shape, 1)
    X, Yg, Zg = np.meshgrid(np.arange(W), np.arange(D), np.arange(H), indexing='ij')
    bun = bun_mask(X, Yg, Zg, 2, None)                                   # keep the round bun silhouette
    sh = (W // k, k, D // k, k, H // k, k)
    frac = hair.reshape(sh).mean((1, 3, 5))
    blocked = (other | keep | pin | bun).reshape(sh).any((1, 3, 5))
    zb = (np.arange(H // k) * k >= HAIR_FINAL_Z0)[None, None, :]
    up = lambda a: np.repeat(np.repeat(np.repeat(a, k, 0), k, 1), k, 2)
    full = up((frac >= 0.5) & ~blocked & zb); empty = up((frac < 0.5) & ~blocked & zb)
    out = (occ | full) & ~(empty & hair)
    cls[full & ~occ] = 1
    return out


def hair_sheet_tones():
    """luminance range and tint of the sheet hair (all three views)."""
    ref = np.asarray(Image.open(B.REF).convert('RGB')).astype(float)
    m = (B.CLS == 1) & B.MASK
    px = ref[m] if m.shape == ref.shape[:2] else ref.reshape(-1, 3)[m.ravel()]
    lum = px.mean(1)
    sel = px[(lum > np.percentile(lum, 5)) & (lum < np.percentile(lum, 95))]
    tint = sel.mean(0) / sel.mean()
    return np.percentile(lum, 12), np.percentile(lum, 60), np.percentile(lum, 92), tint


def hair_blocks(occ, col, cls, k=3):
    """clean 3x3x3 hair cubes (sheet cube = 11.6 px = 3 voxels): one flat tone per cube, taken from the cube's
    sampled colour and clamped to the sheet hair range, lit top/left edge rows, darker bottom/right."""
    if not ((B.CLS == 1) & B.MASK).any():          # a character without hair (class 1): nothing to do
        return
    lo, mid, hi, tint = hair_sheet_tones()
    Z = np.arange(H)[None, None, :]
    face_box = np.zeros(occ.shape, bool)
    face_box[FACE_X[0]:FACE_X[1] + 1, :YF + 1, 81:max(FACE_MAP) + 1] = True     # face-plane bang cells keep theirs
    hair = occ & (cls == 1) & (Z >= HAIR_SNAP_Z0) & ~RESERVED & ~face_box     # face-plane bang cells keep the sampled sheet colour (front fidelity)
    for x, z in RIM_LOCKS:
        hair[x, :, z] |= occ[x, :, z]
    pin = pin_mask(occ.shape, 0)
    hair &= ~pin
    xs, ys, zs = np.nonzero(hair)
    lum = col[xs, ys, zs].mean(1)
    key = (xs // k) * 1000000 + (ys // k) * 1000 + zs // k
    order = np.argsort(key); ks = key[order]
    starts = np.r_[0, np.nonzero(np.diff(ks))[0] + 1, len(ks)]
    base = np.empty(len(xs))
    tones = np.array([44.0, 48.0, 52.0])                  # sheet cube faces ~42-47 after the render's ~0.9 gain
    for a, b in zip(starts[:-1], starts[1:]):
        idx = order[a:b]
        L = np.median(lum[idx])
        base[idx] = tones[int(np.clip(np.round((L - lo) / max(hi - lo, 1) * 2), 0, 2))]
    fx, fz = xs % k, zs % k
    shade = np.ones(len(xs))
    shade[fz == k - 1] *= 1.18; shade[fz == 0] *= 0.80          # lit top edge, dark seam at the bottom
    shade[fx == 0] *= 1.07; shade[fx == k - 1] *= 0.90          # lit left edge, darker right
    c = np.clip(base[:, None] * shade[:, None] * tint[None, :], 0, 255)
    col[xs, ys, zs] = c
    for x, z in RIM_LOCKS:                     # lock voxels beside the face: plain hair tone
        for y in np.nonzero(occ[x, :, z])[0]:
            if y < CHEEK_BACK:
                col[x, y, z] = np.array(HAIR_C, float)


def feature_mask(col, occ):
    F = np.array([FACE_COL[c] for c in FEATURE_CH], float)
    d = np.min(np.abs(col[..., None, :] - F[None, None, None]).max(-1), -1)
    return (d <= 2) & occ


def lateral_exposure(occ):
    pad = np.pad(occ, 1)
    return {'+X': ~pad[2:, 1:-1, 1:-1], '-X': ~pad[:-2, 1:-1, 1:-1], '+Z': ~pad[1:-1, 1:-1, 2:],
            '-Z': ~pad[1:-1, 1:-1, :-2], '+Y': ~pad[1:-1, 2:, 1:-1], '-Y': ~pad[1:-1, :-2, 1:-1]}


def sanitize_head(occ, col):
    """feature colours may only show on the front (-Y) face of the face plane (+ 1 voxel behind it).
    Any feature-coloured voxel exposed on +X/-X/+Z/-Z/+Y, or deeper than YF+1, becomes skin shade (inside the
    face strip) or hair."""
    ex = lateral_exposure(occ)
    lat = ex['+X'] | ex['-X'] | ex['+Z'] | ex['-Z'] | ex['+Y']
    Y = np.arange(D)[None, :, None]
    bad = feature_mask(col, occ) & (lat | (Y > YF + 1))
    xs, ys, zs = np.nonzero(bad)
    for x, y, z in zip(xs, ys, zs):
        near = lambda cs: min(np.abs(col[x, y, z] - FACE_COL[c]).max() for c in cs) <= 2
        if near(DARK_CH):                       # dark ink at the rim reads as the hair lock beside it
            col[x, y, z] = np.array(HAIR_C, float); RESERVED[x, y, z] = False
        elif y < CHEEK_BACK and FACE_X[0] - 1 <= x <= FACE_X[1] + 1 and SANITIZE['soft_z'][0] <= z <= SANITIZE['soft_z'][1]:
            col[x, y, z] = FACE_COL['s' if near(SOFT_CH) else 't']; RESERVED[x, y, z] = True
        else:
            col[x, y, z] = np.array(HAIR_C, float); RESERVED[x, y, z] = False
    # sampled (non-authored) colours on the head sides that look like eye ink / sclera / blush
    Z = np.arange(H)[None, None, :]
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    sus = ((r - b > 14) & (col.mean(-1) < 110)) | ((r - g > 55) & (r > 180)) | ((col.min(-1) > 205) & (r - b < 25))
    side = ex['+X'] | ex['-X'] | ex['+Y'] | ex['+Z']
    zone = occ & (Z >= SANITIZE['side_zone'][0]) & (Z <= SANITIZE['side_zone'][1]) & (Y <= SANITIZE['side_zone'][2]) & side & ~RESERVED
    m = zone & sus
    for x, y, z in zip(*np.nonzero(m)):
        pink = col[x, y, z][0] - col[x, y, z][1] > 55
        col[x, y, z] = np.array(FACE_COL['s'] if pink else HAIR_C, float)
    # stray wood-brown sampled specks on the hair (sheet hairpin pixels) outside the authored pin
    pin = pin_mask(occ.shape, 1)
    wood = occ & (Z >= SANITIZE['wood_z0']) & ~pin & ~RESERVED & (r - b > 30) & (col.mean(-1) < 140)
    col[wood] = np.array(HAIR_C, float)
    return len(xs) + int(m.sum()) + int(wood.sum())


def build(log):
    if hasattr(CFG, 'build_model'):              # compact builders (voxkit.sheetnpc) own the whole build
        RESERVED[:] = False
        return CFG.build_model(sys.modules[__name__], log)
    RESERVED[:] = False
    del RIM_LOCKS[:]
    F, Bk, Sd, Fc, Bc, Sc, Bl = B.view_maps(); log('view maps')
    occ, bow, bun = build_occupancy(F, Bk, Sd, Fc, Bc, Sc, Bl, log)
    occ = face_geometry(occ)
    occ, cuff, hand = CFG.cuffs_hands(sys.modules[__name__], occ, Fc)
    prot = np.zeros(occ.shape, bool)
    col, cls = colour(occ, prot)
    occ = snap_hair(occ, cls * occ, Fc, Sc, Bc, k=HAIR_K)
    occ = face_geometry(occ)
    prot = np.zeros(occ.shape, bool)
    prot[FACE_X[0] - 1:FACE_X[1] + 2, :CHEEK_BACK, FACE_ZR[0]:FACE_ZR[1] + 1] = True
    for (x0, x1), (y0, y1), (z0, z1) in PROTECT:       # e.g. the thin crossed collar
        prot[x0:x1, y0:y1, z0:z1] = True
    col, cls = colour(occ, prot)
    paint_face(occ, col, cls)
    CFG.paint_body(sys.modules[__name__], occ, col, cls, cuff, hand, bow, bun)
    CFG.props(sys.modules[__name__], occ, col)
    ears(occ, col)
    neck_core(occ, col)
    occ = final_snap(occ, cls, k=HAIR_K)
    hair_blocks(occ, col, cls, k=HAIR_K)
    if hasattr(CFG, 'late_props'):                 # props on / over the hair (after the hair cubes are final)
        CFG.late_props(sys.modules[__name__], occ, col, cls)
    if NUDGE_COLLISIONS:              # sampled (non-authored) colours that equal a feature colour would count as features
        hit = feature_mask(col, occ) & ~RESERVED
        col[hit] = np.clip(col[hit] + np.where(col[hit].max(-1, keepdims=True) > 4, -4.0, 4.0), 0, 255)
    n = sanitize_head(occ, col)
    if hasattr(CFG, 'post_sanitize'):               # optional per-character touch-up after the lateral-feature scrub
        CFG.post_sanitize(sys.modules[__name__], occ, col)
    log(f'geometry + colour (sanitised {n} lateral feature voxels)')
    return occ, col


def exposure_report(path, log=print):
    """read the written .vox back and count feature-coloured voxels (brow, lash, iris, sclera, catch-light,
    blush, mouth) that have ANY exposed face other than -Y (front), i.e. visible from +X/-X/+Z/-Z/+Y,
    including faces exposed at inner cavities and at the rim of the face plane.  Also counts feature voxels
    deeper than one voxel behind the face plane."""
    g, pal = grid_from_vox(path)
    pal = np.array(pal[:int(g.max())], float)
    occ = g > 0
    col = np.zeros(g.shape + (3,)); col[occ] = pal[g[occ] - 1]
    feat = feature_mask(col, occ)
    ex = lateral_exposure(occ)
    out = {}
    for k in ('+X', '-X', '+Z', '-Z', '+Y'):
        out[k] = int((feat & ex[k]).sum())
    Y = np.arange(D)[None, :, None]
    out['deeper_than_YF+1'] = int((feat & (Y > YF + 1)).sum())
    out['front_visible_features'] = int((feat & ex['-Y']).sum())
    log('exposure check (feature colours on non-front faces): ' + ', '.join(f'{k}={v}' for k, v in out.items()))
    return out


def build_all(out_dir, log=print, render=True, px=6):
    """build the model, write <out_dir>/<NAME>_<VERSION>.vox, run the exposure check, render the views."""
    import json
    os.makedirs(out_dir, exist_ok=True)
    occ, col = build(log)
    grid, pal = quantise_reserved(col, occ, RESERVED & occ)
    path = os.path.join(out_dir, f'{STEM}.vox')
    n = write_vox_indexed(path, grid, pal)
    v = read_vox(path)
    assert v['version'] == 150 and tuple(v['size']) == (W, D, H) and len(v['voxels']) == n
    surf = int((occ & ~nd.binary_erosion(occ, border_value=0)).sum())
    log(f'wrote {path}: {W}x{D}x{H}, {n} voxels ({surf} surface), palette {len(pal)}')
    rep = exposure_report(path, log)
    assert all(v == 0 for k, v in rep.items() if k != 'front_visible_features'), rep
    with open(os.path.join(out_dir, f'{STEM}_stats.json'), 'w') as f:
        json.dump(dict(size=[W, D, H], voxels=n, surface=surf, colours=len(pal), exposure=rep), f, indent=1)
    if render:
        for name, az, el in VIEWS:
            im = B.render(grid, pal, az, el, px=px)
            im.save(os.path.join(out_dir, f'{STEM}_{name}.png'))
            log(f'render {name} {im.size}')
    return path, grid, pal
