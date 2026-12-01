"""voxkit.compose - verification / presentation sheets (Traditional Chinese + English labels).

all_sheets(P, out_dir, grid, pal, log): writes
  <name>_<ver>_face_compare.png  sheet face crop vs render, FRONT + SIDE, same scale
  <name>_<ver>_face_grid.png     sheet crop + sampled voxel grid | sampled cell colours | authored map
  <name>_<ver>_head_angles.png   head close-ups 0/45/90/135/180 (+ mirror angles)
  <name>_<ver>_overview.png      whole sheet + the five renders
  <name>_<ver>_comparison.png    sheet FRONT / BACK / SIDE crop beside the same render, one pair per view
                                 (COMPARE_CROPS = {'front'|'back'|'left': (x0, y0, x1, y1) sheet px},
                                 COMPARE_NOTE = one-line Traditional Chinese note; skipped without COMPARE_CROPS)
comparison(...) builds a "sheet + versions" overview like yayoi_three_versions.png.
Needs the pipeline module P to be configured (its UPPERCASE config + helpers are bound as globals here).
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BG = (232, 232, 234)
OUT = ''


def _bind(P):
    g = globals()
    for k, v in vars(P).items():
        if not k.startswith('__') and k not in ('os', 'np', 'Image', 'nd'):
            g[k] = v


def face_compare(grid, out_path, P=6):
    X0, X1, Z0, Z1, Y0, Y1 = COMPARE['x'] + COMPARE['z'] + COMPARE['y']
    """sheet face crop beside the v3 render crop, same scale (1 voxel = 3.883 sheet px = P render px)."""
    occ = grid > 0
    ref = Image.open(B.REF).convert('RGB')
    fr = Image.open(os.path.join(OUT, f'{STEM}_front.png')); sd = Image.open(os.path.join(OUT, f'{STEM}_left.png'))
    xs, ys, zs = np.nonzero(occ); xmin, ymin, zmax = xs.min(), ys.min(), zs.max()
    crop_r = lambda im, u0, u1, umin, z0, z1: im.crop(((u0 - umin) * P + 12, (zmax + 1 - z1) * P + 12,
                                                     (u1 - umin) * P + 12, (zmax + 1 - z0) * P + 12))
    fc = FRONT['cx']
    a = ref.crop((int(fc + (X0 - CXV) * S), int(FRONT['ground'] - Z1 * S), int(fc + (X1 - CXV) * S), int(FRONT['ground'] - Z0 * S))
                 ).resize(((X1 - X0) * P, (Z1 - Z0) * P), Image.LANCZOS)
    b = crop_r(fr, X0, X1, xmin, Z0, Z1)
    c = ref.crop((int(SIDE['front'] + (Y0 - SIDE['yoff']) * S), int(SIDE['ground'] - Z1 * S), int(SIDE['front'] + (Y1 - SIDE['yoff']) * S), int(SIDE['ground'] - Z0 * S))
                 ).resize(((Y1 - Y0) * P, (Z1 - Z0) * P), Image.LANCZOS)
    d = crop_r(sd, Y0, Y1, ymin, Z0, Z1)
    f = ImageFont.truetype(CJK, 22); f2 = ImageFont.truetype(CJK, 16)
    pad = 24
    tiles = [(a, '設計圖 正面', 'Sheet FRONT'), (b, '正面 render', 'render FRONT'),
             (c, '設計圖 側面', 'Sheet SIDE'), (d, '側面 render', 'render SIDE')]
    Wt = sum(t[0].width for t in tiles) + pad * 5 + pad * 2; Ht = a.height + 110
    out = Image.new('RGB', (Wt, Ht), (244, 244, 246)); dr = ImageDraw.Draw(out); x = pad
    for i, (im, t1, t2) in enumerate(tiles):
        if i == 2:
            x += pad * 2
        dr.text((x, 12), t1, fill=(150, 20, 20), font=f); dr.text((x, 44), t2, fill=(70, 70, 70), font=f2)
        out.paste(im, (x, 76)); x += im.width + pad
    dr.text((pad, Ht - 30), f'same scale: 1 voxel = {S:.3f} sheet px = {P} render px', fill=(90, 90, 90), font=f2)
    out.save(out_path)


def face_grid(out_path, C=22):
    """sheet face crop with its voxel grid | sheet cell medians | authored map (front), same for SIDE."""
    ref = Image.open(B.REF).convert('RGB')
    f = ImageFont.truetype(CJK, 20); f2 = ImageFont.truetype(CJK, 14); fl = ImageFont.truetype(CJK, 11)
    zs = list(range(max(FACE_MAP), min(FACE_MAP) - 1, -1))

    def panel_crop(x0px, nx, ztop, nz, ground):
        y0px = ground - (ztop + 1) * S
        im = ref.crop((int(round(x0px)), int(round(y0px)), int(round(x0px + nx * S)), int(round(y0px + nz * S))))
        im = im.resize((nx * C, nz * C), Image.NEAREST)
        d = ImageDraw.Draw(im)
        for i in range(nx + 1):
            d.line((i * C, 0, i * C, nz * C), fill=(0, 200, 255), width=1)
        for j in range(nz + 1):
            d.line((0, j * C, nx * C, j * C), fill=(0, 200, 255), width=1)
        return im

    def cells(get, nx, nz, letters=None):
        im = Image.new('RGB', (nx * C, nz * C), (246, 246, 248)); d = ImageDraw.Draw(im)
        for j in range(nz):
            for i in range(nx):
                c = get(i, j)
                if c is None:
                    continue
                d.rectangle((i * C, j * C, i * C + C - 1, j * C + C - 1), fill=tuple(int(v) for v in c))
                if letters:
                    ch = letters(i, j)
                    if ch:
                        lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
                        d.text((i * C + 7, j * C + 3), ch, fill=(255, 255, 255) if lum < 120 else (0, 0, 0), font=fl)
        return im

    nx, nz = len(FACE_MAP[zs[0]]), len(zs)
    xs = range(FACE_X0, FACE_X0 + nx)
    fcells = sheet_front_cells(zs, xs)
    a = panel_crop(B.FRONT['cx'] + (FACE_X0 - CXV) * S, nx, zs[0], nz, B.FRONT['ground'])
    b = cells(lambda i, j: fcells[(FACE_X0 + i, zs[j])], nx, nz)
    colf = lambda ch: None if ch == '.' else (HAIR_C if ch == 'k' else FACE_COL[ch])
    c = cells(lambda i, j: colf(FACE_MAP[zs[j]][i]), nx, nz, lambda i, j: FACE_MAP[zs[j]][i].strip('.'))
    szs = list(range(max(SIDE_MAP), min(SIDE_MAP) - 1, -1)); ny = len(SIDE_MAP[szs[0]])
    scells = sheet_side_cells(szs, range(SIDE_Y0, SIDE_Y0 + ny))
    d_ = panel_crop(B.SIDE['front'] + (SIDE_Y0 - B.SIDE['yoff']) * S, ny, szs[0], len(szs), B.SIDE['ground'])
    e = cells(lambda i, j: scells[(SIDE_Y0 + i, szs[j])], ny, len(szs))
    g_ = cells(lambda i, j: colf(SIDE_MAP[szs[j]][i]), ny, len(szs), lambda i, j: SIDE_MAP[szs[j]][i].strip('.'))
    pad = 26; top = 92
    tiles = [(a, '設計圖 正面 + 體素網格', 'sheet FRONT + voxel grid'), (b, '取樣格色 (中位數)', 'sampled cell median'),
             (c, '輸入面部圖 FACE_MAP', 'authored map (render colours)'),
             (d_, '設計圖 側面 + 網格', 'sheet SIDE + grid'), (e, '取樣格色', 'sampled'), (g_, 'SIDE_MAP', 'authored')]
    Wt = sum(t[0].width for t in tiles) + pad * (len(tiles) + 2); Ht = top + a.height + 120
    out = Image.new('RGB', (Wt, Ht), (255, 255, 255)); dr = ImageDraw.Draw(out); x = pad
    for k, (im, t1, t2) in enumerate(tiles):
        if k == 3:
            x += pad
        dr.text((x, 14), t1, fill=(160, 20, 20), font=f); dr.text((x, 46), t2, fill=(70, 70, 70), font=f2)
        out.paste(im, (x, top))
        if k in (0, 3):                     # axis labels
            first = FACE_X0 if k == 0 else SIDE_Y0
            for i in range(0, im.width // C, 2):
                dr.text((x + i * C + 4, top - 16), str(first + i), fill=(90, 90, 90), font=fl)
            zl = zs if k == 0 else szs
            for j in range(0, len(zl), 2):
                dr.text((x - 22, top + j * C + 4), str(zl[j]), fill=(90, 90, 90), font=fl)
        x += im.width + pad
    legend = ('k hair  s/t/u skin, shade  B/b brow  L lash  g lash edge  W sclera  I/i iris  H catch-light  '
              'P/p blush  M mouth  N neck  c collar  . not face      1 voxel = %.3f sheet px; '
              'FRONT x = %d..%d, z = %d..%d; SIDE y = %d..%d' % (S, FACE_X0, FACE_X0 + nx - 1, zs[-1], zs[0],
                                                               SIDE_Y0, SIDE_Y0 + ny - 1))
    dr.text((pad, top + a.height + 30), legend, fill=(60, 60, 60), font=f2)
    dr.text((pad, top + a.height + 58), 'Authored colours are calibrated so the soft render of each class matches '
            'the sheet cell median (brow / catch-light / mouth deliberately use area-mean, thin features).',
            fill=(60, 60, 60), font=f2)
    out.save(out_path)


def surface_count(g):
    o = g > 0
    return int((o & ~nd.binary_erosion(o, border_value=0)).sum())


def head_angles(grid, pal, out_path, px=9):
    """close-up head renders (z >= 72) at 0/45/90/135/180 deg (top row) and the mirror angles (bottom row)."""
    g = grid.copy(); g[:, :, :HEAD_CUT_Z] = 0
    rows = [[0, 45, 90, 135, 180], [0, -45, -90, -135, 180]]
    names = {0: '正面 front', 45: '45°', 90: '90° 左側 left', 135: '135°', 180: '背面 back',
             -45: '-45°', -90: '-90° 右側 right', -135: '-135°'}
    ims = [[B.render(g, pal, az, 0, px=px) for az in r] for r in rows]
    # crop each render to the head region (non-background bbox)
    def crop(im):
        a = np.asarray(im).astype(int); m = np.abs(a - np.array([232, 232, 234])).sum(-1) > 6
        ys, xs = np.nonzero(m)
        return im.crop((max(0, xs.min() - 10), max(0, ys.min() - 10), xs.max() + 10, ys.max() + 10))
    ims = [[crop(i) for i in r] for r in ims]
    cw = max(i.width for r in ims for i in r); ch = max(i.height for r in ims for i in r)
    f = ImageFont.truetype(CJK, 24); f2 = ImageFont.truetype(CJK, 16)
    top = 60; lab = 40
    out = Image.new('RGB', (cw * 5 + 60, top + 2 * (ch + lab) + 50), (255, 255, 255)); dr = ImageDraw.Draw(out)
    dr.text((20, 14), f'{TITLE_ZH} {VERSION} 頭部角度 Head close-up (orthographic, az°; +90 = camera on the character\'s left)',
            fill=(160, 20, 20), font=f)
    for j, r in enumerate(rows):
        y = top + j * (ch + lab)
        for i, az in enumerate(r):
            x = 30 + i * cw
            dr.text((x + 6, y + 4), names[az], fill=(40, 40, 40), font=f2)
            im = ims[j][i]
            panel = Image.new('RGB', (cw - 10, ch), (232, 232, 234)); panel.paste(im, ((cw - 10 - im.width) // 2, ch - im.height))
            out.paste(panel, (x, y + lab - 8))
    dr.text((30, out.height - 34), 'Row 2 repeats front/back and shows the mirror angles (-45, -90, -135) to check both sides.',
            fill=(80, 80, 80), font=f2)
    out.save(out_path)


def comparison(out_path, rows, rowh=300, Wc=1700):
    """rows = [(title, subtitle, [PIL images])]; a single image is centred (the sheet), several are laid out
    in equal slots on grey panels (front, back, left, right, 3/4)."""
    f = ImageFont.truetype(CJK, 30); f2 = ImageFont.truetype(CJK, 19)
    head = 54
    out = Image.new('RGB', (Wc, len(rows) * (head + rowh + 24) + 20), (255, 255, 255)); dr = ImageDraw.Draw(out); y = 8
    for title, sub, ims in rows:
        dr.text((20, y), title, fill=(160, 20, 20), font=f)
        dr.text((40 + dr.textlength(title, font=f), y + 10), sub, fill=(60, 60, 60), font=f2)
        y += head
        if len(ims) == 1:
            im = ims[0]; sc = rowh / im.height
            im = im.resize((int(im.width * sc), rowh), Image.LANCZOS); out.paste(im, ((Wc - im.width) // 2, y))
        else:
            slot = (Wc - 80) // 5
            for i, im in enumerate(ims):
                sc = min((rowh - 10) / im.height, (slot - 30) / im.width)
                im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
                panel = Image.new('RGB', (im2.width + 20, rowh), BG); panel.paste(im2, (10, rowh - im2.height - 5))
                out.paste(panel, (40 + i * slot + (slot - panel.width) // 2, y))
        y += rowh + 12
        dr.line((0, y, Wc, y), fill=(225, 225, 228), width=4); y += 12
    out.crop((0, 0, Wc, y + 4)).save(out_path)


def comparison_views(out_path, sheet, renders, note='', title='', stats='', h=560):
    """sheet crop | render pairs at the same height, one pair per view (FRONT / BACK / SIDE)."""
    f = ImageFont.truetype(CJK, 30); f2 = ImageFont.truetype(CJK, 20)
    names = {'front': '正面 FRONT', 'back': '背面 BACK', 'left': '側面 SIDE (left)', 'right': '側面 SIDE (right)'}
    pairs = []
    for view, box in COMPARE_CROPS.items():
        if view not in renders:
            continue
        a = sheet.crop(box)
        b = renders[view]
        arr = np.asarray(b.convert('RGB')).astype(int)
        fg = np.abs(arr - np.array(BG)).sum(-1) > 12
        ys, xs = np.nonzero(fg)
        if len(xs):
            b = b.crop((max(0, xs.min() - 8), max(0, ys.min() - 8), min(b.width, xs.max() + 9), min(b.height, ys.max() + 9)))
        a = a.resize((max(1, int(a.width * h / a.height)), h), Image.LANCZOS)
        b = b.resize((max(1, int(b.width * h / b.height)), h), Image.LANCZOS)
        pairs.append((names.get(view, view), a, b))
    if not pairs:
        return False
    gap, pad, head = 14, 30, 124
    Wt = pad * 2 + sum(a.width + b.width + gap for _, a, b in pairs) + pad * (len(pairs) - 1)
    out = Image.new('RGB', (max(Wt, 900), head + h + 70), (255, 255, 255)); dr = ImageDraw.Draw(out)
    dr.text((pad, 10), title, fill=(160, 20, 20), font=f)
    dr.text((pad, 52), stats, fill=(60, 60, 60), font=f2)
    x = pad
    for name, a, b in pairs:
        dr.text((x, head - 6 - 24), f'{name}：設計圖 sheet | 模型 VOX', fill=(40, 40, 40), font=f2)
        out.paste(a, (x, head)); x += a.width + gap
        panel = Image.new('RGB', b.size, BG); panel.paste(b, (0, 0)); out.paste(panel, (x, head)); x += b.width + pad
    if note:
        dr.text((pad, head + h + 20), note, fill=(80, 80, 80), font=f2)
    out.save(out_path)
    return True


def stats_line(g, p):
    return f'{g.shape[0]} × {g.shape[1]} × {g.shape[2]} voxels  |  {int((g > 0).sum()):,} voxels ({surface_count(g):,} surface)  |  {len(p)} colours'


def all_sheets(P, out_dir, grid, pal, log=print):
    global OUT
    _bind(P)
    OUT = out_dir
    tag = f'{STEM}'
    face_compare(grid, os.path.join(out_dir, f'{tag}_face_compare.png')); log('face_compare')
    face_grid(os.path.join(out_dir, f'{tag}_face_grid.png')); log('face_grid')
    head_angles(grid, pal, os.path.join(out_dir, f'{tag}_head_angles.png')); log('head_angles')
    sheet = Image.open(B.REF).convert('RGB').crop(SHEET_CROP)
    ims = [Image.open(os.path.join(out_dir, f'{tag}_{n}.png')) for n, _, _ in VIEWS]
    comparison(os.path.join(out_dir, f'{tag}_overview.png'),
               [(f'設計圖 Reference sheet', 'FRONT / BACK / SIDE', [sheet]),
                (f'{TITLE_ZH} {VERSION}', stats_line(grid, pal), ims)])
    log('overview')
    crops = globals().get('COMPARE_CROPS')
    if crops:
        renders = {n: Image.open(os.path.join(out_dir, f'{tag}_{n}.png')) for n, _, _ in VIEWS
                   if os.path.exists(os.path.join(out_dir, f'{tag}_{n}.png'))}
        if comparison_views(os.path.join(out_dir, f'{tag}_comparison.png'), Image.open(B.REF).convert('RGB'), renders,
                            globals().get('COMPARE_NOTE', ''), f'{TITLE_ZH} {VERSION}'.strip(), stats_line(grid, pal)):
            log('comparison')
