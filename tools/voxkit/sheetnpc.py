"""voxkit.sheetnpc - compact sheet -> VOX builder for NPC / protagonist turnaround sheets.

Used by the 2026-11-30 batch (customer, Azuchi-Momoyama samurai / civilian / merchant, new
protagonist, Sengoku protagonist).  A character config calls ``setup(globals())`` at import time and
sets ``build_model = sheetnpc.build_model``; ``pipeline.build`` then hands the whole build to this
module (the Yayoi-tuned stages are skipped), while ``pipeline.build_all`` still quantises, writes,
runs the exposure check and renders exactly as for every other character.

Rules kept from imdoing-char-vox (Yayoi v4 spec):
  * 1 voxel = one sheet face texel (S ~ 3.85-3.9 px), grid dims multiples of 3
  * visual hull FRONT x SIDE (x BACK), A-pose arms clamped to a sleeve depth, superellipse rounding
  * one flat face plane at y = YF; face features (eyes, brows, mouth, blush) only on that plane,
    authored from the sheet FRONT cells and clustered into a small reserved palette
  * SIDE colours in the cheek box are skin (no side eyes)
  * clothes flat-coloured (k-means of the de-gained sheet colours), hair snapped to 3x3x3 cubes
  * props that cross the body (swords, staff, abacus) are erased from the sheet and built by hand
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.cluster.vq import kmeans2

GAIN = 1.056          # voxkit.core.render front-face light gain (0.58 + 0.52 * 0.651) * 1.15


# ------------------------------------------------------------------ sheet sampling
def _poly_mask(shape, polys):
    im = Image.new('L', (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        if len(p) >= 3:
            d.polygon([tuple(map(float, q)) for q in p], fill=1)
        elif len(p) == 2 and len(p[0]) == 4:          # ((x0, y0, x1, y1), width) thick segment
            (x0, y0, x1, y1), w = p
            d.line([(x0, y0), (x1, y1)], fill=1, width=int(w))
    return np.asarray(im).astype(bool)


def _sheet(g):
    img = np.asarray(Image.open(g['SHEET']).convert('RGB')).astype(float)
    bg = np.median(img[5:30, 5:300].reshape(-1, 3), 0)
    d = np.abs(img - bg).sum(-1)
    m = d > g.get('MASK_T', 40)
    for box in g.get('MASK_ADD', ()):               # low-contrast parts (white shoes) added by box
        x0, y0, x1, y1 = box
        lum = nd.gaussian_filter(img[y0:y1, x0:x1].mean(-1), 0.8)
        e = np.hypot(nd.sobel(lum, 0), nd.sobel(lum, 1)) > g.get('MASK_ADD_T', 24)   # outlines of pale parts
        e = nd.binary_closing(e, iterations=3)
        e = nd.binary_opening(nd.binary_fill_holes(e), iterations=2)
        m[y0:y1, x0:x1] |= e
    if g.get('MASK_EDGE'):                            # pale clothes close to the backdrop: closed outlines, filled
        lum = nd.gaussian_filter(img.mean(-1), 0.8)
        e = np.hypot(nd.sobel(lum, 0), nd.sobel(lum, 1)) > g.get('MASK_EDGE_T', 30)
        e[g.get('MASK_EDGE_Y1', 545):] = False
        e = nd.binary_closing(e | m, iterations=2)
        e = nd.binary_opening(nd.binary_fill_holes(e), iterations=2)
        m |= e
    m0 = nd.binary_opening(m, iterations=1)          # colour samples: raw mask (gaps stay background)
    m = nd.binary_closing(m0, iterations=g.get('MASK_CLOSE', 1)) if g.get('MASK_CLOSE', 1) > 0 else m0.copy()
    m = nd.binary_fill_holes(m)
    erase = _poly_mask(m.shape, g.get('ERASE', ()))          # props: not hull, not colour
    erase_r = _poly_mask(m.shape, g.get('ERASE_RIGHT', ()))  # left-only props: not used for the right side colours
    return img, m, m0, erase, erase_r


def _cells(g, img, valid, sil, fn, nu):
    S = g['S']; H = g['GRID'][2]; h = S * 0.42
    frac = np.zeros((nu, H)); colr = np.zeros((nu, H, 3)); have = np.zeros((nu, H), bool)
    IH, IW = valid.shape
    for u in range(nu):
        for z in range(H):
            cx, cy = fn(u, z)
            x0, x1 = int(round(cx - h)), int(round(cx + h)) + 1
            y0, y1 = int(round(cy - h)), int(round(cy + h)) + 1
            if x0 < 0 or y0 < 0 or x1 > IW or y1 > IH:
                continue
            frac[u, z] = sil[y0:y1, x0:x1].mean()
            v = valid[y0:y1, x0:x1]
            if v.sum() >= 3:
                colr[u, z] = np.median(img[y0:y1, x0:x1][v], 0); have[u, z] = True
    if have.any():
        idx = nd.distance_transform_edt(~have, return_distances=False, return_indices=True)
        colr = colr[idx[0], idx[1]]
    return frac, colr


def sample(g):
    """FRONT / BACK / SIDE silhouettes and cell colours on the voxel grid."""
    S = g['S']; W, D, H = g['GRID']; CXV = g['CXV']
    F_, B_, S_ = g['FRONT'], g['BACK'], g['SIDE']
    img, m, m0, erase, erase_r = _sheet(g)
    sil = m & ~erase
    if erase.any():                                   # a prop lying over the body leaves no hole: erased pixels
        for x0, x1 in ((0, 400), (400, 780), (780, sil.shape[1])):   # inside the row span of the rest stay body
            sub = sil[:, x0:x1]; er = (erase & m)[:, x0:x1]
            for y in np.nonzero(er.any(1))[0]:
                xs = np.nonzero(sub[y])[0]
                if len(xs):
                    er_row = er[y].copy(); er_row[:xs.min()] = False; er_row[xs.max() + 1:] = False
                    sub[y] |= er_row
    sil = nd.binary_fill_holes(sil)
    valid = m0 & ~erase
    pf = lambda x, z: (F_['cx'] + (x + 0.5 - CXV) * S, F_['ground'] - (z + 0.5) * S)
    pb = lambda x, z: (B_['cx'] - (x + 0.5 - CXV) * S, B_['ground'] - (z + 0.5) * S)
    ps = lambda y, z: (S_['front'] + (y + 0.5 - S_['yoff']) * S, S_['ground'] - (z + 0.5) * S)
    Ff, Fc = _cells(g, img, valid, sil, pf, W)
    Bf, Bc = _cells(g, img, valid, sil, pb, W)
    Sf, Sc = _cells(g, img, valid, sil, ps, D)
    _, Sr = _cells(g, img, valid & ~erase_r, sil, ps, D)
    Fm, Bm, Sm = Ff > 0.5, Bf > 0.5, Sf > 0.5
    ft = g.get('FEET')                                # pale shoes / shadows: rebuild feet from the ankle rows
    if ft:
        z1, src = ft['z1'], ft['src']
        for arr, grow, toe in ((Fm, ft.get('grow', 1), 0), (Bm, ft.get('grow', 1), 0), (Sm, ft.get('grow_y', 0), ft.get('toe', 2))):
            row = arr[:, src].copy()
            if grow:
                row = nd.binary_dilation(row, iterations=grow)
            if toe:
                ys = np.nonzero(row)[0]
                if len(ys):
                    row[max(0, ys.min() - toe):ys.min()] = True
            arr[:, :z1 + 1] = row[:, None]
            arr[:, z1 + 1:src] |= arr[:, src][:, None]
    lg = g.get('LEG_GAP')                             # (z_top, half): keep the legs apart for the rig
    if lg:
        c = int(CXV)
        Fm[c - lg[1]:c + lg[1], :lg[0]] = False
        Bm[c - lg[1]:c + lg[1], :lg[0]] = False
    sm = lambda c: np.stack([nd.median_filter(c[..., i], size=g.get('COL_MED', 3)) for i in range(3)], -1)
    return dict(F=Fm, B=Bm, Sd=Sm, Fc=Fc, Bc=Bc, Sc=Sc, Sr=Sr, img=img, pf=pf, ps=ps,
                Fs=sm(Fc), Bs=sm(Bc), Ss=sm(Sc), Srs=sm(Sr))     # median-smoothed: flat clothes, no cube-line stripes


def _dist(c, ref):
    return np.abs(np.asarray(c, float) - np.asarray(ref, float)).sum(-1)


# ------------------------------------------------------------------ import-time setup
def setup(g):
    """fill in the pipeline / verify fields from the sheet (deterministic)."""
    W, D, H = g['GRID']
    g.setdefault('VERSION', '')
    g.setdefault('W', W); g.setdefault('D', D); g.setdefault('H', H)
    g.setdefault('CX', int(g['CXV']))
    g.setdefault('MIRROR_SUM', int(2 * g['CXV'] - 1))
    g.setdefault('VIEWS', [('front', 0, 0), ('back', 180, 0), ('left', 90, 0), ('right', -90, 0),
                           ('three_quarter', -35, 20), ('three_quarter_back', 145, 20)])
    for k, v in dict(BUN=None, PIN=None, BOW=None, PROP_ZONE=None, HAIR_BACK=None, SKIP_CLASSES=(),
                     PROTECT=[], RIM_LOCK_ROWS=(), JAW_Y={}, NECK_HALF=4, SMOOTH=1.2, FACE_MAP={},
                     SIDE_MAP={}, SIDE_Y0=0, EARS=dict(z=(0, 0), y=(0, 0)), NUDGE_COLLISIONS=False,
                     SANITIZE=dict(soft_z=(0, 0), side_zone=(0, 0, 0), wood_z0=999),
                     CROWN=dict(cz=float(H - 12), p=2.4), DARK_CH='', SOFT_CH='').items():
        g.setdefault(k, v)
    g['FACE_X0'] = g['FACE_X'][0]
    if not g['FACE_MAP']:                             # verify.py reads min/max of the map keys
        g['FACE_MAP'] = {g['FACE_ZR'][0]: '.', g['FACE_ZR'][1]: '.'}
    g['FACE_HALF'] = (g['FACE_X'][1] - g['FACE_X'][0]) // 2
    g.setdefault('HEAD_CUT_Z', g['HEAD_Z'] - 4)
    # face features from the FRONT cells
    smp = sample(g)
    g['_SAMPLE'] = smp
    x0, x1 = g['FACE_X']; z0, z1 = g['FACE_ZR']
    skin = np.array(g['SKIN_REF'], float)
    box = np.zeros((W, H), bool)
    rx0, rx1 = g.get('REGION_X', (x0, x1))
    box[rx0:rx1 + 1, z0:z1 + 1] = True
    fc = smp['Fc']
    refs = np.array(g['HAIR_REFS'], float)
    hairish = np.min(np.abs(fc[:, :, None, :] - refs[None, None]).sum(-1), -1) < g.get('HAIR_T', 45)
    skin_c = box & smp['F'] & ~hairish                 # face = everything in the face box that is not hair
    region = np.zeros_like(box)
    for z in range(z0, z1 + 1):                       # row-wise span of skin cells (eyes / mouth sit between)
        xs = np.nonzero(skin_c[:, z])[0]
        if len(xs) >= 3:
            region[xs.min():xs.max() + 1, z] = True
    for (a0, a1, b0, b1) in g.get('FACE_NOT', ()):     # cells that are never face (bangs / headband rows)
        region[a0:a1 + 1, b0:b1 + 1] = False
    feat = region & (_dist(fc, skin) > g.get('FEAT_T', 70))
    for (a0, a1, b0, b1) in g.get('FEAT_NOT', ()):
        feat[a0:a1 + 1, b0:b1 + 1] = False
    pts = (fc[feat] / GAIN)
    k = min(g.get('FEAT_K', 10), max(1, len(pts)))
    face_col = {'s': tuple(int(v) for v in np.round(skin / GAIN))}
    feat_ch = ''
    cells = {}
    if len(pts):
        rng = np.random.default_rng(7)
        cen, lab = kmeans2(pts, pts[rng.choice(len(pts), k, replace=False)], iter=30, minit='matrix', seed=7)
        chars = 'ABCDEFGHJKLMN'[:k]
        for i in range(k):
            face_col[chars[i]] = tuple(int(v) for v in np.round(cen[i]))
        uniq = []
        for i in range(k):                                 # unique, >=6 apart, never equal to skin
            c = face_col[chars[i]]
            close = [u for u in uniq if np.abs(np.array(c) - np.array(face_col[u])).max() < 6]
            if close:
                face_col[chars[i]] = face_col[close[0]]
            else:
                uniq.append(chars[i])
        feat_ch = ''.join(uniq)
        for (x, z), l in zip(zip(*np.nonzero(feat)), lab):
            ch = chars[l]
            c = face_col[ch]
            cells[(int(x), int(z))] = next(u for u in uniq if face_col[u] == c)
    g['FACE_COL'] = face_col
    g['FEATURE_CH'] = feat_ch
    g['FEAT_CELLS'] = cells
    g['FACE_REGION'] = region
    g['build_model'] = build_model


# ------------------------------------------------------------------ geometry helpers
def round_slices(occ, zs, p, py=None):
    py = p if py is None else py
    out = occ.copy()
    for z in zs:
        lab, n = nd.label(occ[:, :, z])
        for i in range(1, n + 1):
            xs, ys = np.nonzero(lab == i)
            if len(xs) < 6:
                continue
            cx = (xs.min() + xs.max() + 1) / 2; rx = (xs.max() - xs.min() + 1) / 2
            cy = (ys.min() + ys.max() + 1) / 2; ry = (ys.max() - ys.min() + 1) / 2
            keep = (np.abs((xs + 0.5 - cx) / rx) ** p + np.abs((ys + 0.5 - cy) / ry) ** py) <= 1.0
            out[xs[~keep], ys[~keep], z] = False
    return out


def segment(shape, p0, p1, r):
    """voxels within r of the segment p0-p1 (voxel coords)."""
    X, Y, Z = np.meshgrid(*[np.arange(s) + 0.5 for s in shape], indexing='ij')
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0
    t = np.clip(((X - p0[0]) * d[0] + (Y - p0[1]) * d[1] + (Z - p0[2]) * d[2]) / max(d @ d, 1e-9), 0, 1)
    q = np.stack([X - p0[0] - t * d[0], Y - p0[1] - t * d[1], Z - p0[2] - t * d[2]], -1)
    return (q ** 2).sum(-1) <= r * r, t


def box(shape, x, y, z):
    m = np.zeros(shape, bool)
    m[x[0]:x[1] + 1, y[0]:y[1] + 1, z[0]:z[1] + 1] = True
    return m


# ------------------------------------------------------------------ build
def build_model(P, log):
    import sys
    cfg = P.CFG
    g = vars(cfg)
    W, D, H = cfg.GRID
    smp = cfg._SAMPLE
    F, Bk, Sd = smp['F'], smp['B'], smp['Sd']
    X, Y, Z = np.meshgrid(np.arange(W), np.arange(D), np.arange(H), indexing='ij')
    # 1 hull
    occ = F[:, None, :] & Sd[None, :, :]
    if g.get('USE_BACK', True):
        occ &= Bk[:, None, :] | (Z < g.get('BACK_Z0', 0))
    for (x0, x1, z0, z1) in g.get('HULL_CUT_X', ()):     # e.g. ears in the FRONT silhouette
        m = np.ones(W, bool); m[x0:x1 + 1] = False
        occ[m, :, z0:z1 + 1] = False
    for (x0, x1, z0, z1, ymin) in g.get('HULL_YMIN', ()):   # FRONT parts that belong to something behind the body
        occ[x0:x1 + 1, :ymin, z0:z1 + 1] = False
    # A-pose arms: FRONT components beside the torso get a sleeve depth, not the full SIDE depth
    arms = g.get('ARMS')
    if arms:
        for z in range(arms['z'][0], arms['z'][1] + 1):
            lab, n = nd.label(F[:, z])
            if n < 2:
                continue
            ctr = lab[int(cfg.CXV)]
            ys = np.nonzero(Sd[:, z])[0]
            if not len(ys):
                continue
            yc = arms.get('yc') or (ys.min() + ys.max() + 1) / 2
            for i in range(1, n + 1):
                if i == ctr:
                    continue
                xs = np.nonzero(lab == i)[0]
                r = max(arms.get('r', 4.0), (xs.max() - xs.min() + 1) / 2 * arms.get('k', 1.0))
                keepy = np.abs(np.arange(D) + 0.5 - yc) <= r
                for x in xs:
                    occ[x, ~keepy, z] = False
    log(f'hull {int(occ.sum())}')
    # 2 rounding
    rp = g.get('ROUND_P', (3.0, 3.2, 2.6))
    occ = round_slices(occ, range(0, g.get('LEG_Z', cfg.TORSO_Z[0])), rp[0])
    occ = round_slices(occ, range(g.get('LEG_Z', cfg.TORSO_Z[0]), cfg.HEAD_Z), rp[1])
    occ = round_slices(occ, range(cfg.HEAD_Z, H), rp[2])
    sm = nd.gaussian_filter(occ.astype(float), cfg.SMOOTH)
    occ = (sm > 0.5) | (occ & (Z < 4))
    cz = g.get('CROWN_Z')                             # superellipsoid cap on the crown (no flat box top)
    if cz:
        hd = occ & (Z >= cfg.HEAD_Z)
        xs, ys, zs = np.nonzero(hd)
        cx = (xs.min() + xs.max() + 1) / 2; rx = (xs.max() - xs.min() + 1) / 2 + 0.5
        cy = (ys.min() + ys.max() + 1) / 2; ry = (ys.max() - ys.min() + 1) / 2 + 0.5
        rz = H - cz; pc = g.get('CROWN_P', 2.4)
        v = np.abs((X + 0.5 - cx) / rx) ** pc + np.abs((Y + 0.5 - cy) / ry) ** pc + np.abs((Z + 0.5 - cz) / rz) ** pc
        occ &= ~((Z > cz) & (v > 1.0))
    # 3 face plane
    region = cfg.FACE_REGION
    YF = cfg.YF
    for x, z in zip(*np.nonzero(region)):
        ys = np.nonzero(occ[x, :, z])[0]
        if not len(ys):
            continue
        occ[x, :YF, z] = False
        occ[x, YF:max(ys[0], YF, g.get('FACE_FILL_Y', 0)) + 1, z] = True   # FACE_FILL_Y: flat cheek walls (no staircase)
    if g.get('CHIN_LEDGE'):                            # a 1-row ledge under the chin row: its outline cells stay
        for x in np.nonzero(region.any(1))[0]:         # face colours (an open underside would turn them to skin)
            zc = np.nonzero(region[x])[0].min()
            if zc > 0 and smp['F'][x, zc - 1]:
                occ[x, YF:YF + 2, zc - 1] = True
    fa = g.get('FLUSH_ABOVE')                          # hair / headband in front of the face plane shade the face:
    if fa:                                             # keep the face box and the rows above it flush with y = YF
        fx0, fx1 = cfg.FACE_X
        occ[fx0:fx1 + 1, :YF, cfg.FACE_ZR[0]:cfg.FACE_ZR[1] + fa + 1] = False
    for e in g.get('EARS_ADD', ()):                    # (x0, x1, y0, y1, z0, z1) - mirrored automatically
        x0, x1, y0, y1, z0, z1 = e
        occ[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = True
        occ[cfg.MIRROR_SUM - x1:cfg.MIRROR_SUM - x0 + 1, y0:y1 + 1, z0:z1 + 1] = True
    pre = occ.copy()
    if hasattr(cfg, 'shape_hook'):
        occ = cfg.shape_hook(sys.modules[__name__], occ, smp)
    hooked = occ & ~pre
    # 4 colour: best visible view per surface voxel
    col = np.zeros((W, D, H, 3)); have = np.zeros((W, D, H), bool)
    G = nd.gaussian_filter(occ.astype(float), 1.5)
    nrm = -np.stack(np.gradient(G), -1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)
    best = np.full((W, D, H), -9.0); src = np.zeros((W, D, H), np.int8)
    anyx = occ.any(1); anyy = occ.any(0)
    first_y = np.argmax(occ, 1); last_y = D - 1 - np.argmax(occ[:, ::-1, :], 1)
    first_x = np.argmax(occ, 0); last_x = W - 1 - np.argmax(occ[::-1], 0)
    def cand(xs, ys, zs, k, s):
        upd = s > best[xs, ys, zs]
        best[xs[upd], ys[upd], zs[upd]] = s[upd]; src[xs[upd], ys[upd], zs[upd]] = k
    xs, zs = np.nonzero(anyx)
    cand(xs, first_y[xs, zs], zs, 1, -nrm[xs, first_y[xs, zs], zs, 1] + 0.05)
    cand(xs, last_y[xs, zs], zs, 2, nrm[xs, last_y[xs, zs], zs, 1])
    ys, zs = np.nonzero(anyy)
    cand(last_x[ys, zs], ys, zs, 3, nrm[last_x[ys, zs], ys, zs, 0] * 0.9)
    cand(first_x[ys, zs], ys, zs, 4, -nrm[first_x[ys, zs], ys, zs, 0] * 0.9)
    sel = (src > 0) & (best > 0.1)
    for k, arr, uv in ((1, smp['Fs'], 'xz'), (2, smp['Bs'], 'xz'), (3, smp['Ss'], 'yz'), (4, smp['Srs'], 'yz')):
        m = sel & (src == k)
        a, b, c = np.nonzero(m)
        col[a, b, c] = arr[a, c] if uv == 'xz' else arr[b, c]
        have[a, b, c] = True
    col /= GAIN
    side_src = sel & ((src == 3) | (src == 4))
    # no side eyes: SIDE-sampled voxels in the cheek box are skin
    skin = np.array(cfg.FACE_COL['s'], float)
    for (y0, y1, z0, z1) in g.get('SIDE_SKIN', ()):
        m = side_src & (Y >= y0) & (Y <= y1) & (Z >= z0) & (Z <= z1)
        col[m] = skin
    raw = col.copy()
    # 5 flat clothes: k-means on the sampled surface colours
    pts = col[have]
    K = g.get('K', 22)
    rng = np.random.default_rng(3)
    cen, lab = kmeans2(pts, pts[rng.choice(len(pts), K, replace=False)], iter=25, minit='matrix', seed=3)
    labs = np.full((W, D, H), -1, int); labs[have] = lab
    # despeckle: surface voxels take the local majority label when isolated
    surf = occ & ~nd.binary_erosion(occ)
    for _ in range(2):
        cnt = np.stack([nd.uniform_filter((labs == i).astype(float), 3) for i in range(K)], -1)
        own = np.take_along_axis(cnt, np.clip(labs, 0, K - 1)[..., None], -1)[..., 0]
        maj = cnt.argmax(-1)
        flip = have & surf & (own * 27 <= g.get('DESPECKLE', 3)) & (Z < cfg.HEAD_Z - 2)
        labs[flip] = maj[flip]
    col[have] = cen[labs[have]]
    idx = nd.distance_transform_edt(~have, return_distances=False, return_indices=True)
    col = col[idx[0], idx[1], idx[2]]
    raw = raw[idx[0], idx[1], idx[2]]
    col[~occ] = 0
    ft = g.get('FEET')
    if ft and ft.get('shoe'):
        col[occ & (Z <= ft['z1'])] = np.array(ft['shoe'], float)
        if ft.get('sole'):
            col[occ & (Z <= ft.get('sole_z', 1))] = np.array(ft['sole'], float)
    # 6 hair -> 3x3x3 cubes
    refs = np.array(cfg.HAIR_REFS, float) / GAIN
    hair = occ & (Z >= cfg.HAIR_Z0) & (np.min(np.abs(raw[..., None, :] - refs[None, None, None]).sum(-1), -1) < g.get('HAIR_T', 45))
    for (x0, x1, y0, y1, z0, z1) in g.get('HAIR_NOT', ()):
        hair[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = False
    prot = np.zeros((W, D, H), bool)
    for x, z in zip(*np.nonzero(region)):
        prot[max(0, x - 1):x + 2, :YF + 3, z] = True
    for e in g.get('EARS_ADD', ()):
        x0, x1, y0, y1, z0, z1 = e
        prot[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = True
        prot[cfg.MIRROR_SUM - x1:cfg.MIRROR_SUM - x0 + 1, y0:y1 + 1, z0:z1 + 1] = True
    hair &= ~prot                                       # face-plane cells (brows, lashes) are never hair
    tones = np.array(g.get('HAIR_TONES', cfg.HAIR_REFS), float) / GAIN
    z_start = cfg.HAIR_Z0 - cfg.HAIR_Z0 % 3
    for bz in range(z_start, H - H % 3, 3):
        for bx in range(0, W - W % 3, 3):
            for by in range(0, D - D % 3, 3):
                sl = (slice(bx, bx + 3), slice(by, by + 3), slice(bz, bz + 3))
                if prot[sl].any():
                    continue
                o = occ[sl]; h = hair[sl]; nh = int(h.sum()); no = int(o.sum())
                if nh == 0:
                    continue
                c = np.median(raw[sl][h], 0)
                tone = tones[np.argmin(np.abs(tones - c).sum(-1))]
                if (nh >= 12 and no - nh <= 3) or (nh >= 8 and no - nh <= 1):
                    occ[sl] = True; col[sl] = tone; hair[sl] = True
                elif no == nh and nh < 10:
                    occ[sl] = False; col[sl] = 0; hair[sl] = False
                else:
                    sub = col[sl]; sub[h] = tone; col[sl] = sub
    # hair cubes stay inside the FRONT x SIDE silhouettes (the sheet hair outline is already cube-drawn)
    hull = F[:, None, :] & Sd[None, :, :]
    cut = occ & hair & ~hull & ~hooked & ~prot
    occ[cut] = False; col[cut] = 0
    # crown: anything above the hair line that is not hair (backdrop-blend specks on the top) becomes hair
    ht = g.get('HAIR_TOP_Z')
    if ht:
        m = occ & ~hair & ~hooked & (Z >= ht)
        if m.any():
            c = col[m]
            col[m] = tones[np.argmin(np.abs(c[:, None, :] - tones[None]).sum(-1), 1)]
            hair |= m
    # face strip seen from the side (between the face plane and CHEEK_BACK): skin, never sampled background
    for x, z in zip(*np.nonzero(region)):
        for y in range(YF + 1, cfg.CHEEK_BACK):
            if occ[x, y, z] and not hair[x, y, z] and (x == 0 or x == W - 1 or not occ[x - 1, y, z] or not occ[x + 1, y, z]):
                col[x, y, z] = skin
    # 7 face front layer: sheet cells (de-gained); features from the reserved palette
    fc = smp['Fc']
    x0, x1 = cfg.FACE_X; z0, z1 = cfg.FACE_ZR
    P.RESERVED[:] = False
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            ys = np.nonzero(occ[x, :, z])[0]
            if not len(ys):
                continue
            y = ys[0]
            if region[x, z]:
                ch = cfg.FEAT_CELLS.get((x, z))
                if ch:
                    col[x, y, z] = cfg.FACE_COL[ch]; P.RESERVED[x, y, z] = True
                else:
                    col[x, y, z] = fc[x, z] / GAIN
                    if y + 1 < D and occ[x, y + 1, z]:
                        col[x, y + 1, z] = skin
            elif smp['F'][x, z]:                       # hair locks / ears / bangs seen from the front: sheet cell
                col[x, y, z] = fc[x, z] / GAIN
    # the face-box front layer gets its own exact palette (the global median cut would merge these few cells)
    fl = np.zeros((W, D, H), bool)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            ys = np.nonzero(occ[x, :, z])[0]
            if len(ys) and not P.RESERVED[x, ys[0], z]:
                fl[x, ys[0], z] = True
    pts = col[fl]
    kf = min(g.get('FACE_K', 0), len(pts))      # off by default (quantise nudges can then hit a feature colour)
    if kf > 1:
        rng = np.random.default_rng(5)
        cen, lab = kmeans2(pts, pts[rng.choice(len(pts), kf, replace=False)], iter=20, minit='matrix', seed=5)
        col[fl] = np.round(cen[lab]); P.RESERVED[fl] = True
    for e in g.get('EARS_ADD', ()):
        x0e, x1e, y0e, y1e, z0e, z1e = e
        for xa, xb in ((x0e, x1e), (cfg.MIRROR_SUM - x1e, cfg.MIRROR_SUM - x0e)):
            col[xa:xb + 1, y0e:y1e + 1, z0e:z1e + 1] = np.array(g.get('EAR_C', cfg.SKIN_REF), float) / GAIN
    # 7b head seen from the side: sheet SIDE cells (sideburn, ear, beard, jaw) instead of front-sampled streaks
    hs = g.get('HEAD_SIDE')
    if hs:
        Sd_ = smp['Sd']
        anyy = occ.any(0)
        first_x = np.argmax(occ, 0); last_x = W - 1 - np.argmax(occ[::-1], 0)
        G2 = nd.gaussian_filter(occ.astype(float), 1.5)
        n2 = -np.stack(np.gradient(G2), -1)
        n2 /= np.maximum(np.linalg.norm(n2, axis=-1, keepdims=True), 1e-6)
        hsm = np.zeros((W, D, H), bool)
        for arr, lx in ((smp['Sc'], last_x), (smp['Sr'], first_x)):
            for y in range(D):
                for z in range(hs.get('z0', cfg.HEAD_Z), H):
                    if not (anyy[y, z] and Sd_[y, z]) or y <= YF + hs.get('dy', 0):
                        continue
                    x = lx[y, z]
                    if not occ[x, y, z] or hooked[x, y, z] or P.RESERVED[x, y, z]:
                        continue
                    if abs(n2[x, y, z, 0]) < hs.get('nmin', 0.0):       # facing the front / back more than the side
                        continue
                    infb = cfg.FACE_X[0] <= x <= cfg.FACE_X[1] and cfg.FACE_ZR[0] <= z <= cfg.FACE_ZR[1]
                    if (not occ[x, :y, z].any() and smp['F'][x, z]       # front layer (face box, ears and locks facing
                            and (infb or y <= YF + 1 or -n2[x, y, z, 1] >= abs(n2[x, y, z, 0]))):   # the front) keeps FRONT
                        continue
                    if hair[x, y, z] and not hs.get('hair', False):
                        continue
                    col[x, y, z] = arr[y, z] / GAIN; hsm[x, y, z] = True
        if hs.get('k') and hsm.sum() > hs['k']:               # few tones, so the global 255-colour cut keeps the face palette
            pts = col[hsm]
            cen, lab = kmeans2(pts, pts[np.random.default_rng(7).choice(len(pts), hs.get('k', 8), replace=False)],
                               iter=20, minit='matrix', seed=7)
            col[hsm] = np.round(cen[lab])
        for (y0, y1, z0, z1) in hs.get('skin', ()):      # no side eyes: the eye box stays skin (decals add one at bake)
            m = hsm & (Y >= y0) & (Y <= y1) & (Z >= z0) & (Z <= z1)
            col[m] = skin
    # 7c light clothes: one small k-means over the pale body colours (shirt / sleeves), then a 3x3x3 majority
    lm = g.get('LIGHT_MERGE')
    if lm:
        lum = col.mean(-1); sat = col.max(-1) - col.min(-1)
        m = occ & ~P.RESERVED & ~hooked & (Z < cfg.HEAD_Z - 1) & (lum >= lm.get('lmin', 165) / GAIN) & (sat <= lm.get('smax', 45))
        if m.sum() > lm.get('k', 3):
            pts = col[m]
            cen, lab = kmeans2(pts, pts[np.random.default_rng(11).choice(len(pts), lm.get('k', 3), replace=False)],
                               iter=20, minit='matrix', seed=11)
            L = np.full((W, D, H), -1, int); L[m] = lab
            cnt = np.stack([nd.uniform_filter((L == i).astype(float), 3) for i in range(len(cen))], -1)
            L[m] = cnt[m].argmax(-1)
            col[m] = np.round(cen[L[m]])
    # 7d grey / white specks on the crown and the back of the hair (backdrop blend) take the nearest hair tone
    if g.get('HAIR_SPECKS'):
        sat = col.max(-1) - col.min(-1)
        m = (occ & ~P.RESERVED & ~hooked & (Z >= cfg.HAIR_Z0) & (sat < 40) & (col.mean(-1) > 85)
             & ((Z >= g['HAIR_SPECKS']) | (Y > cfg.CHEEK_BACK + 4)))
        for x, z in zip(*np.nonzero(region)):
            m[x, :YF + 3, z] = False
        if m.any():
            col[m] = tones[np.argmin(np.abs(col[m][:, None, :] - tones[None]).sum(-1), 1)]
    # 8 props
    if hasattr(cfg, 'props'):
        cfg.props(sys.modules[__name__], occ, col, smp)
    # 9 feature colours only on the face plane, nowhere else
    feats = np.array([cfg.FACE_COL[c] for c in cfg.FEATURE_CH], float) if cfg.FEATURE_CH else np.zeros((0, 3))
    if len(feats):
        pad = np.pad(occ, 1)
        lat = (~pad[2:, 1:-1, 1:-1]) | (~pad[:-2, 1:-1, 1:-1]) | (~pad[1:-1, 1:-1, 2:]) | (~pad[1:-1, 1:-1, :-2]) | (~pad[1:-1, 2:, 1:-1])
        isf = occ & (np.min(np.abs(col[..., None, :] - feats[None, None, None]).max(-1), -1) <= 3)
        featvox = np.zeros_like(occ)
        for (x, z), ch in cfg.FEAT_CELLS.items():
            ys = np.nonzero(occ[x, :, z])[0]
            if len(ys):
                featvox[x, ys[0], z] = True
        bad = featvox & (lat | (Y > YF + 1))
        col[bad] = skin; P.RESERVED[bad] = False
        near = isf & ~featvox
        col[near] = np.clip(col[near] + np.where(col[near].max(-1, keepdims=True) > 8, -6.0, 6.0), 0, 255)
    # 10 single component
    lab, n = nd.label(occ)
    if n > 1:
        sizes = nd.sum(np.ones_like(lab), lab, range(1, n + 1))
        keep = 1 + int(np.argmax(sizes))
        occ &= lab == keep
    col[~occ] = 0
    col = np.round(col)
    P.RESERVED &= occ
    log(f'sheetnpc: {int(occ.sum())} voxels, features {int(P.RESERVED.sum())}')
    return occ, col
