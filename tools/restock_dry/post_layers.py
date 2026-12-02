# Compose restock_dry layered sprites + Vox fallback + anchors.
#   python3 post_layers.py <raw_dir> <out_dir>
# Writes:
#   <out>/sprites/restock_dry_{0..3}.png (+ x4) and restock_dry_anchors.json  (12-fill composite, Vox canvas)
#   <out>/layered/restock_dry/f<k>/{restock_base,occluder_board0,occluder_board1,carton}.png + slots.json
#   <out>/check/ preview composites
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAW, OUT = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(RAW, 'params.json')))
ZB = P['z_board_top']
XS = P['xs']
YS = P['ys']
Y_CENTER = P['y_center']
FOOT = (256, 256)
HZ = 144
GX, GY = 340, 624
SX = 1 / math.sqrt(2)

os.makedirs(os.path.join(OUT, 'sprites'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'check'), exist_ok=True)

def sq(im):
    return im.resize((round(im.width * SX), im.height), Image.LANCZOS)

def clean(im):
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] < 12, 0, a[..., 3])
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a)

def load(name):
    return clean(Image.open(os.path.join(RAW, name)).convert('RGBA'))

def game(im):
    return im.resize((im.width // 4, im.height // 4), Image.NEAREST)

def dil(m):
    return np.pad(m, 1)[:-2, 1:-1] | np.pad(m, 1)[2:, 1:-1] | np.pad(m, 1)[1:-1, :-2] | np.pad(m, 1)[1:-1, 2:] | m

# Standard Vox canvas for 256x256x144, all facings
fw = fh = 128.0
ay = HZ / 2 + fh / 2  # 136
h = (256 + HZ) / 2    # 200
w = fw                # 128
x0 = GX - int(w * 2)  # 84
y0 = GY - int(ay * 4) # 80
CROP = (x0, y0, x0 + int(w * 4), y0 + int(h * 4))  # 512x800
print('crop', CROP, 'canvas game', int(w), int(h), 'ay', ay)

def rot(f, x, y):
    th = math.radians(90 * f)
    c, s = math.cos(th), math.sin(th)
    # use exact 0/1 for cardinals
    c, s = round(c), round(s)
    return (x * c - y * s, x * s + y * c)

def anchor4(f, b, x, y):
    # carton sprite was baked at y=Y_CENTER, z=0; slot at (x,y) board z=ZB[b]
    xw, yw = rot(f, x, Y_CENTER + (y - Y_CENTER))
    # same as layered shelf: nominal = rot(x, y) when y_center used in sprite
    xw, yw = rot(f, x, y)
    # Wait: sprite is at (0, Y_CENTER, 0), so it already contains front-row depth.
    # Placement uses rot(x, Y_CENTER + y - Y_CENTER) = rot(x, y). Yes.
    a = GX + 2 * xw - x0
    c = GY - 2 * (ZB[b] + yw) - y0
    return int(round(a)), int(round(c))

def occ_img(base_a, mask):
    a = base_a.copy()
    a[..., 3] = np.where(mask, a[..., 3], 0)
    a[..., :3] = np.where(mask[..., None], a[..., :3], 0)
    return Image.fromarray(a)

anchors = {}
stats = {}

for f in range(4):
    base_raw = load('f%d_base.png' % f)
    base_a = np.array(base_raw)
    ds = np.load(os.path.join(RAW, 'f%d_d_rack_depth.npy' % f))
    sh = ds[..., 1] > 0.5
    occs = []
    for b in range(2):
        dg = np.load(os.path.join(RAW, 'f%d_d_board%d_depth.npy' % (f, b)))
        cov = dg[..., 1] > 0.5
        near = cov & (ds[..., 0] < dg[..., 0] - 0.3)
        mall = dil(sh & cov & near) & sh
        occs.append(sq(occ_img(base_a, mall)))
    base = sq(base_raw)

    carton = sq(load('f%d_spr_carton.png' % f))
    ref0 = sq(load('f%d_ref_n0.png' % f))
    ref12 = sq(load('f%d_ref_n12.png' % f))

    # Crop to Vox canvas
    base_c = base.crop(CROP)
    occ_c = [o.crop(CROP) for o in occs]
    carton_c = carton.crop(CROP)
    ref0_c = ref0.crop(CROP)
    ref12_c = ref12.crop(CROP)

    # Carton tight crop would change anchors; keep same canvas so carton anchor is
    # the projection of (0, Y_CENTER, 0) in this crop: GX + 2*rot(0,Y_CENTER)_x - x0, etc.
    cxw, cyw = rot(f, 0.0, Y_CENTER)
    carton_ax4 = int(round(GX + 2 * cxw - x0))
    carton_ay4 = int(round(GY - 2 * (0.0 + cyw) - y0))
    # game
    carton_ax, carton_ay = carton_ax4 // 4, carton_ay4 // 4

    ld = os.path.join(OUT, 'layered', 'restock_dry', 'f%d' % f)
    os.makedirs(ld, exist_ok=True)
    os.makedirs(ld + '/x4', exist_ok=True)
    for sc, folder, saver in (
        ('x4', 'x4/', lambda im, p: im.save(p)),
        ('game', '', lambda im, p: game(im).save(p)),
    ):
        saver(base_c, os.path.join(ld, folder + 'restock_base.png'))
        for b, o in enumerate(occ_c):
            saver(o, os.path.join(ld, folder + 'occluder_board%d.png' % b))
        saver(carton_c, os.path.join(ld, folder + 'carton.png'))

    def slot_entries(b):
        es = []
        for row, si, x, y in (
            [('front', i, XS[i], YS['front']) for i in range(3)]
            + [('back', i, XS[i], YS['back']) for i in range(3)]
        ):
            ax4, ay4 = anchor4(f, b, x, y)
            wx, wy = rot(f, x, y)
            es.append({
                'row': row, 'slot': si,
                'local_xy': [x, y],
                'world_xy': [float(wx), float(wy)],
                'depth': float(wy),
                'anchor': [ax4 // 4, ay4 // 4],
                'anchor_x4': [ax4, ay4],
            })
        return sorted(es, key=lambda e: (-e['depth'], e['world_xy'][0]))

    fill_order = P['fill_order']
    gw, gh = int(w), int(h)
    sj = {
        'schema': 2,
        'category': 'restock_dry',
        'facing_k': f,
        'units': 'sprite px at game size (x4 files are 4x). 0.5 px per voxel. Draw a sprite with its top-left at (slot.anchor - goods.anchor).',
        'shelf': {
            'base': 'restock_base.png',
            'size': [gw, gh],
            'ground_origin': [64.0, 136.0],
            'ground_origin_note': 'projection of the 2x2 footprint centre at floor level; same as anchors.json ax/ay',
        },
        'boards': [
            {'board': 0, 'z_base_voxel': ZB[0], 'occluder': 'occluder_board0.png'},
            {'board': 1, 'z_base_voxel': ZB[1], 'occluder': 'occluder_board1.png'},
        ],
        'capacities': [12],
        'fill_order': fill_order,
        'fill_rule': 'n = min(12, ceil(selected SKU remaining / 4)) shows the first n entries of fill_order. Taking a carton removes from the END.',
        'goods': {
            'carton': {
                'file': 'carton.png',
                'size': [gw, gh],
                'anchor': [carton_ax, carton_ay],
                'anchor_x4': [carton_ax4, carton_ay4],
            }
        },
        'draw_order': 'restock_base; then for board 0, 1 (bottom to top): cartons of that board far->near, then occluder_board<board>',
        'layouts': {
            'carton': {
                'board0': slot_entries(0),
                'board1': slot_entries(1),
            }
        },
        'lid_hidden': P.get('lid_hidden'),
        'envelope_voxels': [256, 256, 144],
        'height_squash': P.get('height_squash'),
        'depth_stretch': P.get('depth_stretch'),
    }
    with open(os.path.join(ld, 'slots.json'), 'w') as fh:
        json.dump(sj, fh, indent=1)

    # 2D composite of n fills
    def composite(nfill, use_game=True):
        s = 4 if use_game else 1
        im = game(base_c) if use_game else base_c.copy()
        occs_g = [game(o) if use_game else o for o in occ_c]
        cart = game(carton_c) if use_game else carton_c
        gax = carton_ax if use_game else carton_ax4
        gay = carton_ay if use_game else carton_ay4
        go = (64, 136) if use_game else (256, 544)
        layouts = {0: slot_entries(0), 1: slot_entries(1)}
        shown = fill_order[:nfill]
        for b in (0, 1):
            items = []
            for fo in shown:
                if fo['board'] != b:
                    continue
                for e in layouts[b]:
                    if e['row'] == fo['row'] and e['slot'] == fo['slot']:
                        items.append(e)
                        break
            items.sort(key=lambda e: (-e['depth'], e['world_xy'][0]))
            for e in items:
                ax4, ay4 = e['anchor_x4']
                if use_game:
                    pos = (ax4 // 4 - carton_ax, ay4 // 4 - carton_ay)
                else:
                    pos = (ax4 - carton_ax4, ay4 - carton_ay4)
                im.alpha_composite(cart, pos)
            im.alpha_composite(occs_g[b])
        return im

    # Vox fallback = 3D 12-fill render (true layout). Layered runtime uses the 2D composite.
    full = game(ref12_c)
    full_x4 = ref12_c
    spr_dir = os.path.join(OUT, 'sprites')
    full.save(os.path.join(spr_dir, 'restock_dry_%d.png' % f))
    full_x4.save(os.path.join(spr_dir, 'restock_dry_%d_x4.png' % f))
    composite(12, use_game=True)  # still build 2d checks below
    # also empty base as optional
    game(base_c).save(os.path.join(spr_dir, 'restock_dry_empty_%d.png' % f))
    anchors['restock_dry_%d' % f] = {'ax': 64.0, 'ay': 136.0, 'fw': 128.0, 'fh': 128.0, 'hires': True}

    # 2D vs 3D check
    def onbg(im, bg=(232, 232, 236)):
        o = Image.new('RGB', im.size, bg)
        o.paste(im, mask=im.getchannel('A'))
        return o
    r12 = game(ref12_c)
    c12 = full
    A_ = np.array(onbg(c12)).astype(int)
    R_ = np.array(onbg(r12)).astype(int)
    err = np.abs(A_ - R_).max(-1)
    st = {
        'mean_abs_err': round(float(err.mean()), 2),
        'pct_px_err_gt40': round(float((err > 40).mean() * 100), 2),
        'carton_anchor': [carton_ax, carton_ay],
    }
    stats['f%d' % f] = st
    chk = os.path.join(OUT, 'check')
    onbg(c12).save(os.path.join(chk, 'f%d_n12_2d.png' % f))
    onbg(r12).save(os.path.join(chk, 'f%d_n12_3d.png' % f))
    onbg(game(ref0_c)).save(os.path.join(chk, 'f%d_n0_3d.png' % f))
    for n in (0, 3, 6, 9, 12):
        onbg(composite(n, True)).save(os.path.join(chk, 'f%d_n%d_2d.png' % (f, n)))
    print('facing', f, st, 'carton anchor', carton_ax, carton_ay)

json.dump(anchors, open(os.path.join(OUT, 'sprites', 'restock_dry_anchors.json'), 'w'), indent=1)
json.dump(stats, open(os.path.join(OUT, 'check', 'stats.json'), 'w'), indent=1)
print('POST DONE', stats)
