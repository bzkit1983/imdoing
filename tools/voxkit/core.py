"""voxkit.core - sheet reading, view maps, sampling, quantisation and the soft ray-cast renderer.

State (set once by configure(cfg), one character per process):
  S              sheet px per voxel (3.883 for the 75x60x120 grid)
  W, D, H        grid size (x, y = depth with front = y 0, z up)
  CXV            x voxel boundary that lies on the figure's centre line
  FRONT/BACK/SIDE  sheet calibration of the three turnaround views
  MASK, CLS, IMG_D  figure mask, material classes (1 hair 2 robe 3 obi 4 skin 5 cream 6 wood 7 blush 8 other),
                    de-lit sheet image
"""
import math
import numpy as np
from PIL import Image
from scipy import ndimage as nd

S = W = D = H = CXV = None
FRONT = BACK = SIDE = None
REF = None
img = IH = IW = MASK = CLS = IMG_D = MASKH = None


def classify(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(-1); mx = a.max(-1); mn = a.min(-1)
    bg = np.array([230, 228, 229.])
    mask = (np.abs(a - bg).sum(-1) > 36) & ~(((mx - mn) < 14) & (lum > 110))
    c = np.zeros(lum.shape, np.uint8)
    c[mask] = 8                                                     # other
    c[mask & (b > r + 8) & (b >= g)] = 2                            # robe / hakama (indigo)
    c[mask & (lum < 80) & ((mx - mn) < 26)] = 1                     # hair / dark case
    c[mask & (r - g > 38) & (g < 110) & (r > 80)] = 3               # obi red
    c[mask & (r > 175) & (g > 115) & (r - b >= 45)] = 4             # skin
    c[mask & (r > 190) & (r - g > 58) & (g > 110)] = 7              # blush
    c[mask & (lum > 165) & (r - b < 45) & (r - b >= 4)] = 5         # cream
    c[mask & (c == 8) & (r > g) & (g >= b) & (r - b > 20) & (lum < 170)] = 6  # wood / brown
    return mask, c


def configure(cfg):
    """load the sheet and the calibration of a character config (module with UPPERCASE fields)."""
    global S, W, D, H, CXV, FRONT, BACK, SIDE, REF, img, IH, IW, MASK, CLS, IMG_D, MASKH
    S, (W, D, H), CXV = cfg.S, cfg.GRID, cfg.CXV
    FRONT, BACK, SIDE = dict(cfg.FRONT), dict(cfg.BACK), dict(cfg.SIDE)
    REF = cfg.SHEET
    img = np.asarray(Image.open(REF).convert('RGB')).astype(float)
    IH, IW = img.shape[:2]
    MASK, CLS = getattr(cfg, 'CLASSIFY', classify)(img)
    MASK = nd.binary_opening(MASK, iterations=1)
    lab, n = nd.label(~MASK)
    small = nd.sum(np.ones_like(lab), lab, range(1, n + 1)) < 1500     # fill enclosed holes (eye whites), keep big gaps
    MASK |= np.isin(lab, 1 + np.nonzero(small)[0])
    MASKH = cfg.HULL_MASK(MASK, CLS, img) if hasattr(cfg, 'HULL_MASK') else MASK     # silhouette used for the visual hull
    IMG_D = delight(img, CLS, MASK)


def delight(a, cls, mask):
    """divide out low-frequency luminance per material class (keeps cube texture)."""
    out = a.copy()
    lum = a.mean(-1)
    for k in range(1, 11):
        m = (cls == k) & mask
        if m.sum() < 50:
            continue
        w = nd.gaussian_filter(m.astype(float), 14)
        bl = nd.gaussian_filter(lum * m, 14) / np.maximum(w, 1e-3)
        ref = np.median(lum[m])
        ratio = np.clip(ref / np.maximum(bl, 1), 0.7, 1.45)
        out[m] = a[m] * ratio[m][:, None]
    return np.clip(out, 0, 255)


def px_front(x, z):
    return FRONT['cx'] + (x + 0.5 - CXV) * S, FRONT['ground'] - (z + 0.5) * S


def px_back(x, z):
    return BACK['cx'] - (x + 0.5 - CXV) * S, BACK['ground'] - (z + 0.5) * S


def px_side(y, z):
    return SIDE['front'] + (y + 0.5 - SIDE['yoff']) * S, SIDE['ground'] - (z + 0.5) * S


def cell_stat(fn, u, v, arr, reduce='frac'):
    """sample a S x S cell around the mapped centre."""
    cx, cy = fn(u, v)
    h = S * 0.4
    x0, x1 = int(round(cx - h)), int(round(cx + h)) + 1
    y0, y1 = int(round(cy - h)), int(round(cy + h)) + 1
    if x0 < 0 or y0 < 0 or x1 > IW or y1 > IH:
        return 0 if reduce == 'frac' else None
    blk = arr[y0:y1, x0:x1]
    if reduce == 'med':
        m = MASK[y0:y1, x0:x1]
        k = CLS[y0:y1, x0:x1] * m
        vals = k[k > 0]
        if not len(vals):
            return None
        mode = np.bincount(vals, minlength=9).argmax()
        return np.median(blk[k == mode], 0)
    if reduce == 'frac':
        return blk.mean()
    if reduce == 'mode':
        vals = blk.ravel(); vals = vals[vals > 0]
        return np.bincount(vals, minlength=9).argmax() if len(vals) else 0
    return np.median(blk.reshape(-1, 3), 0)


def view_maps():
    F = np.zeros((W, H), bool); B = np.zeros((W, H), bool); Sd = np.zeros((D, H), bool)
    Fc = np.zeros((W, H), np.uint8); Bc = np.zeros((W, H), np.uint8); Sc = np.zeros((D, H), np.uint8)
    Fl = np.zeros((W, H)); Bl = np.zeros((W, H))
    m = MASKH.astype(float); lum = img.mean(-1)
    for x in range(W):
        for z in range(H):
            F[x, z] = cell_stat(px_front, x, z, m) > 0.5
            B[x, z] = cell_stat(px_back, x, z, m) > 0.5
            Fc[x, z] = cell_stat(px_front, x, z, CLS * MASK, 'mode')
            Bc[x, z] = cell_stat(px_back, x, z, CLS * MASK, 'mode')
            Bl[x, z] = cell_stat(px_back, x, z, lum)
    for y in range(D):
        for z in range(H):
            Sd[y, z] = cell_stat(px_side, y, z, m) > 0.5
            Sc[y, z] = cell_stat(px_side, y, z, CLS * MASK, 'mode')
    return F, B, Sd, Fc, Bc, Sc, Bl


def superellipse_round(occ, zrange, p, py=None):
    py = p if py is None else py
    out = occ.copy()
    for z in zrange:
        sl = occ[:, :, z]
        lab, n = nd.label(sl)
        for i in range(1, n + 1):
            xs, ys = np.nonzero(lab == i)
            if len(xs) < 6:
                continue
            cx = (xs.min() + xs.max() + 1) / 2; rx = (xs.max() - xs.min() + 1) / 2
            cy = (ys.min() + ys.max() + 1) / 2; ry = (ys.max() - ys.min() + 1) / 2
            keep = (np.abs((xs + 0.5 - cx) / rx) ** p + np.abs((ys + 0.5 - cy) / ry) ** py) <= 1.0
            out[xs[~keep], ys[~keep], z] = False
    return out


def quantise(col, occ, n=255):
    pts = col[occ].astype(np.uint8)
    im = Image.fromarray(pts.reshape(-1, 1, 3))
    q = im.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:3 * n]).reshape(-1, 3)
    ids = np.asarray(q).ravel()
    used = np.unique(ids)
    remap = np.zeros(256, np.int16); remap[used] = np.arange(1, len(used) + 1)
    grid = np.zeros(occ.shape, np.int16)
    grid[occ] = remap[ids]
    return grid, [tuple(int(v) for v in pal[u]) for u in used]


def raycast(occ, o, d, maxit=400):
    """o: (N,3) origins inside/outside grid, d: unit dirs (3,). returns hit voxel idx, normal axis/sign, t."""
    N = len(o)
    shape = np.array(occ.shape)
    d = np.where(np.abs(d) < 1e-7, 1e-7, d)
    # advance origins to grid bbox
    with np.errstate(divide='ignore', invalid='ignore'):
        inv = 1.0 / d
    t0 = np.max(np.minimum((0 - o) * inv, (shape - o) * inv), 1); t0 = np.maximum(t0, 0) + 1e-4
    t1 = np.min(np.maximum((0 - o) * inv, (shape - o) * inv), 1)
    p = o + d * t0[:, None]
    v = np.clip(np.floor(p).astype(int), 0, shape - 1)
    step = np.sign(d).astype(int)
    nxt = v + (step > 0)
    with np.errstate(divide='ignore', invalid='ignore'):
        tmax = np.where(d != 0, (nxt - o) * inv, np.inf)
        tdel = np.where(d != 0, np.abs(inv), np.inf)
    tmax = np.broadcast_to(tmax, (N, 3)).copy()
    hit = np.full(N, -1); axis = np.zeros(N, int); tt = np.full(N, np.inf)
    # initial axis = the bbox face entered
    with np.errstate(divide='ignore', invalid='ignore'):
        tent = np.minimum((0 - o) * inv, (shape - o) * inv)
    axis[:] = np.argmax(tent, 1)
    active = (t0 < t1)
    vid = np.arange(N)
    for _ in range(maxit):
        a = vid[active]
        if not len(a):
            break
        vv = v[a]
        inside = np.all((vv >= 0) & (vv < shape), 1)
        a2 = a[inside]; vv2 = vv[inside]
        filled = occ[vv2[:, 0], vv2[:, 1], vv2[:, 2]]
        hid = a2[filled]
        hit[hid] = 1
        tt[hid] = np.where(np.isinf(tt[hid]), 0, tt[hid])
        active[a[~inside]] = False
        active[hid] = False
        a = vid[active]
        if not len(a):
            break
        tm = tmax[a]
        ax = np.argmin(tm, 1)
        rows = np.arange(len(a))
        tt[a] = tm[rows, ax]
        v[a, ax] += step[ax]
        tmax[a, ax] += tdel[ax]
        axis[a] = ax
    return hit > 0, v, axis, step


def render(grid, palette, az, el, px=8, ss=2, shadows=True, bg=(232, 232, 234)):
    occ = grid > 0
    pal = np.array([(0, 0, 0)] + list(palette), float)
    a, e = math.radians(az), math.radians(el)
    c = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    f = -c
    upv = np.array([0, 0, 1.0]) if abs(el) < 89 else np.array([0, 1.0, 0])
    r = np.cross(f, upv); r /= np.linalg.norm(r); u = np.cross(r, f)
    ctr = np.array(occ.shape) / 2.0
    corners = np.array([[i, j, k] for i in (0, occ.shape[0]) for j in (0, occ.shape[1]) for k in (0, occ.shape[2])]) - ctr
    pr = corners @ r; pu = corners @ u
    res = px * ss
    wpx = int((pr.max() - pr.min() + 4) * res); hpx = int((pu.max() - pu.min() + 4) * res)
    jj, ii = np.meshgrid(np.arange(wpx), np.arange(hpx))
    sx = pr.min() - 2 + (jj.ravel() + 0.5) / res
    sy = pu.max() + 2 - (ii.ravel() + 0.5) / res
    o = ctr + sx[:, None] * r + sy[:, None] * u - f * 300
    hit, v, axis, step = raycast(occ, o, f)
    out = np.tile(np.array(bg, float), (len(o), 1))
    hi = np.nonzero(hit)[0]
    vv = v[hi]; ax = axis[hi]
    n = np.zeros((len(hi), 3)); n[np.arange(len(hi)), ax] = -step[ax]
    # hit point -> local face coords for AO interpolation
    plane = vv[np.arange(len(hi)), ax] + (n[np.arange(len(hi)), ax] > 0)
    t = (plane - o[hi, ax]) / f[ax]
    P = o[hi] + f * t[:, None]
    base = pal[grid[vv[:, 0], vv[:, 1], vv[:, 2]]]
    # AO: occupancy of the 8 neighbours in the layer in front of the face
    pad = np.pad(occ, 1)
    def occ_at(q):
        q = q + 1
        q = np.clip(q, 0, np.array(pad.shape) - 1)
        return pad[q[:, 0], q[:, 1], q[:, 2]].astype(float)
    tang = [(1, 2), (0, 2), (0, 1)]
    ao = np.zeros(len(hi))
    front = vv + n.astype(int)
    for axn in range(3):
        sel = ax == axn
        if not sel.any():
            continue
        t1, t2 = tang[axn]
        fr = front[sel]; Ps = P[sel]; vs = vv[sel]
        fu = Ps[:, t1] - vs[:, t1]; fv = Ps[:, t2] - vs[:, t2]
        def nb(du, dv):
            q = fr.copy(); q[:, t1] += du; q[:, t2] += dv
            return occ_at(q)
        s = {(du, dv): nb(du, dv) for du in (-1, 0, 1) for dv in (-1, 0, 1) if (du, dv) != (0, 0)}
        def vert(du, dv):
            s1 = s[(du, 0)]; s2 = s[(0, dv)]; cc = s[(du, dv)]
            return np.where((s1 + s2) == 2, 0, 3 - (s1 + s2 + cc)) / 3.0
        a00 = vert(-1, -1); a10 = vert(1, -1); a01 = vert(-1, 1); a11 = vert(1, 1)
        ao[sel] = (a00 * (1 - fu) * (1 - fv) + a10 * fu * (1 - fv) + a01 * (1 - fu) * fv + a11 * fu * fv)
    L = -f * 0.75 + u * 0.75 - r * 0.45; L /= np.linalg.norm(L)
    lam = np.clip(n @ L, 0, 1)
    sh = np.ones(len(hi))
    if shadows:
        so = P + n * 1e-3 + L * 1e-3
        shit, _, _, _ = raycast(occ, so, L, maxit=200)
        sh = np.where(shit, 0.68, 1.0)
    light = 0.58 * (0.55 + 0.45 * ao) + 0.52 * lam * sh * (0.8 + 0.2 * ao)
    out[hi] = np.clip(base * light[:, None] * 1.15, 0, 255)
    im = Image.fromarray(out.reshape(hpx, wpx, 3).astype(np.uint8))
    im = im.resize((wpx // ss, hpx // ss), Image.LANCZOS)
    # crop to content
    arr = np.asarray(im).astype(int)
    m = np.abs(arr - np.array(bg)).sum(-1) > 6
    ys, xs = np.nonzero(m)
    return im.crop((max(0, xs.min() - 12), max(0, ys.min() - 12), min(im.width, xs.max() + 13), min(im.height, ys.max() + 13)))
