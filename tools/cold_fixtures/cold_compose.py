"""Raw renders (cold_bake.py) -> runtime assets.  PIL + numpy only.
  python3 cold_compose.py <fixture> <raw_dir> <repo_godot_art_dir>
Layered (shelf_frozen, shelf_ice): art/layered_shelf/<fixture>/f<k>/{shelf_base,occluder_board<b>,overlay}.png + slots.json.
  Goods sprites are the shared art/layered_shelf/goods/f<k>/<sku>.png (smooth, already in main); only slot anchors are new.
Static (restock_*, box_*): art/sprites/<id>_<k>.png (game px) + <id>_anchors.json next to the raw dir (merged into anchors.json by cold_install.py).
Everything is cropped on multiples of 4 px so the game-size image is an exact nearest-neighbour 1/4 of the x4 render."""
import sys, os, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cold_layout as L
FX, RAW, ART = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
B = json.load(open(f'{RAW}/bake.json')); GY0 = B['gy0']; GX = 340
GDIMS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'goods_dims.json')))
GY_NOM = -30.0       # nominal slot depth the shared goods sprites were baked at (tools/layered_shelf/shelf_layout.GY)
FACINGS = [0] if FX.startswith('box_') else [0, 1, 2, 3]

def load(n): return Image.open(f'{RAW}/{n}.png').convert('RGBA')
def sq(im): return im.resize((round(im.width * 0.70710678), im.height), Image.LANCZOS)
def game(im): return im.resize((im.width // 4, im.height // 4), Image.NEAREST)
def clean(im):
    a = np.array(im); a[..., 3] = np.where(a[..., 3] < 12, 0, a[..., 3]); a[a[..., 3] == 0] = 0; return Image.fromarray(a)
def dil(m): p = np.pad(m, 1); return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | m
def bbox4(im):
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb is None: return None
    return 4 * (bb[0] // 4), 4 * (bb[1] // 4), 4 * math.ceil(bb[2] / 4), 4 * math.ceil(bb[3] / 4)
def union(*bbs):
    bbs = [b for b in bbs if b is not None]
    return (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))
def rgb(n):
    a = np.asarray(Image.open(f'{RAW}/{n}.png').convert('RGBA')).astype(int); return a

def run_static():
    spec = L.FIXTURES[FX]; DX, DY, DZ = spec['dst']; anchors = {}
    out = os.path.join(ART, 'sprites'); os.makedirs(out, exist_ok=True)
    for f in FACINGS:
      for kind in ('base', 'loaded'):
        if kind == 'loaded' and not os.path.exists(f'{RAW}/loaded_f{f}.png'): continue
        im = sq(clean(load(f'{kind}_f{f}')))
        fx, fy = (DX, DY) if f % 2 == 0 else (DY, DX)
        fw, fh = fx / 2, fy / 2; ay = DZ / 2 + fh / 2; h = (fy + DZ) / 2; w = fw
        UP = 80 if kind == 'loaded' else 0   # check render: boxes on the top board stick out above the fixture
        x0 = GX - int(w * 2); y0 = GY0 - int(ay * 4) - UP
        c = im.crop((x0, y0, x0 + int(w * 4), y0 + int(h * 4) + UP))
        lost = np.array(im.getchannel('A'))[:, :].sum() - np.array(c.getchannel('A')).sum()
        a = c.getchannel('A').point(lambda v: 0 if v < 12 else v); c.putalpha(a)
        px = np.array(c); px[px[..., 3] == 0] = 0; c = Image.fromarray(px)
        g = game(c); nm = f'{FX}_{f}' if kind == 'base' else f'{FX}_loaded_{f}'   # loaded = check-only render with boxes on the boards, never installed
        g.save(f'{RAW}/{nm}.png'); c.save(f'{RAW}/{nm}_x4.png')
        anchors[nm] = {'ax': w / 2, 'ay': ay + UP / 4, 'fw': fw, 'fh': fh, 'hires': True}
        print(FX, f, g.size, g.getbbox(), 'clipped alpha sum', int(lost))
    json.dump(anchors, open(f'{RAW}/{FX}_anchors.json', 'w'), indent=1)

def rot_fn(F):
    th = math.radians(90 * F); C, S = round(math.cos(th)), round(math.sin(th))
    return lambda x, y: (x * C - y * S, x * S + y * C)

def run_layered():
    skus = L.FROZEN_SKUS if FX == 'shelf_frozen' else L.ICE_SKUS
    zbs = L.zb(FX); nb = len(zbs); slots = L.slots(FX); stats = {}
    for F in FACINGS:
        rot = rot_fn(F)
        base_raw = load(f'base_f{F}'); ov_raw = load(f'overlay_f{F}')
        base = sq(clean(base_raw)); ov = sq(clean(ov_raw))
        bc = union(bbox4(base), bbox4(ov)); bx0, by0 = bc[0], bc[1]
        sh = np.array(base_raw)[..., 3] > 8
        occ_imgs = []; dis = []
        for b in range(nb):
            cov, near = [], []
            for s in skus:
                both = rgb(f'm_both_b{b}_{s}_f{F}'); alone = rgb(f'm_goods_b{b}_{s}_f{F}')
                red = (both[..., 0] > 128) & (both[..., 1] < 128) & (both[..., 3] > 128)
                gal = (alone[..., 1] > 128) & (alone[..., 0] < 128) & (alone[..., 3] > 128)
                cov.append(gal); near.append(red & gal)
            m = dil(dil(sh & np.any(cov, 0) & np.all([(~c) | n_ for c, n_ in zip(cov, near)], 0))) & sh
            a = np.array(base_raw).copy(); a[..., 3] = np.where(m, a[..., 3], 0); a[~m] = 0
            occ_imgs.append(sq(Image.fromarray(a))); dis.append(int(m.sum()))
        crop = (bx0, by0, bc[2], bc[3])
        d = os.path.join(ART, 'layered_shelf', FX, f'f{F}'); os.makedirs(d, exist_ok=True)
        gbase = game(base.crop(crop)); gbase.save(f'{d}/shelf_base.png')
        has_ov = bbox4(ov) is not None   # facings whose glass is fully hidden behind the body (e.g. cabinet seen from behind) have no overlay
        if has_ov: game(ov.crop(crop)).save(f'{d}/overlay.png')
        elif os.path.exists(f'{d}/overlay.png'): os.remove(f'{d}/overlay.png')
        gocc = []
        for b in range(nb):
            o = game(clean(occ_imgs[b]).crop(crop)); o.save(f'{d}/occluder_board{b}.png'); gocc.append(o)
        # goods meta copied from the dry slots.json of the same facing (same shared sprites)
        dry = json.load(open(f'{ART}/layered_shelf/shelf_dry/f{F}/slots.json'))
        AX, AY = dry['goods'][skus[0]]['anchor']
        def entries(s, b):
            es = []
            yc = GDIMS[s]['y_center']
            for bb, r, i, x, y in slots:
                if bb != b: continue
                xw, yw = rot(x, GY_NOM + y - yc); wx, wy = rot(x, y)
                a = (GX + 2 * xw - bx0, GY0 - 2 * (zbs[b] + yw) - by0); assert abs(a[0] - round(a[0])) < 1e-6 and abs(a[1] - round(a[1])) < 1e-6, (s, x, y)
                a4 = (int(round(a[0])), int(round(a[1])))
                es.append({'row': r, 'slot': i, 'local_xy': [x, y], 'world_xy': [float(wx), float(wy)], 'depth': float(wy), 'anchor': [a4[0] // 4, a4[1] // 4], 'anchor_x4': list(a4)})
            return sorted(es, key=lambda e: (-e['depth'], e['world_xy'][0]))
        sj = {'schema': 2, 'category': FX, 'facing_k': F,
              'units': dry['units'],
              'shelf': {'base': 'shelf_base.png', 'overlay': 'overlay.png' if has_ov else '', 'size': list(gbase.size),
                        'ground_origin': [round((339.5 - bx0) / 4, 2), round((GY0 - by0) / 4, 2)],
                        'ground_origin_note': 'projection of the fixture footprint centre at floor level; same meaning as anchors.json ax/ay'},
              'boards': [{'board': b, 'z_base_voxel': zbs[b], 'occluder': f'occluder_board{b}.png'} for b in range(nb)],
              'capacities': L.CAPACITIES, 'fill_order': L.fill_order(FX), 'fill_rule': dry['fill_rule'],
              'goods': {s: dry['goods'][s] for s in skus},
              'draw_order': 'shelf_base; then for board 0..' + str(nb - 1) + ' (bottom to top): goods of that board sorted far->near by slot.depth, then occluder_board<board>; finally overlay (glass ' + ('doors' if FX == 'shelf_frozen' else 'ice lid') + ', semi transparent)',
              'layouts_note': 'layouts[sku]["board<b>"] = the slots of that board for that SKU (frozen: 4 front + 4 back per board; ice: 6 front + 6 back per tray), far->near for this facing.',
              'layouts': {s: {f'board{b}': entries(s, b) for b in range(nb)} for s in skus}}
        def fmt(v): return json.dumps(v, separators=(',', ':'))
        txt = '{\n' + ',\n'.join(f' {json.dumps(k)}: ' + (json.dumps(v, indent=1).replace('\n', '\n ') if k not in ('fill_order', 'layouts') else
              ('[\n  ' + ',\n  '.join(fmt(e) for e in v) + '\n ]' if k == 'fill_order' else '{\n' + ',\n'.join(f'  {json.dumps(s)}: {{\n' + ',\n'.join(f'   "board{b}": [\n    ' + ',\n    '.join(fmt(e) for e in v[f"board{b}"]) + '\n   ]' for b in range(nb)) + '\n  }' for s, v in v.items()) + '\n }')) for k, v in sj.items()) + '\n}\n'
        json.loads(txt); open(f'{d}/slots.json', 'w').write(txt)
        stats[F] = {'base': list(gbase.size), 'occluder_px_raw': dis, 'anchor': [AX, AY], 'ground_origin': sj['shelf']['ground_origin']}
        print(FX, F, stats[F])
    json.dump(stats, open(f'{RAW}/compose_stats.json', 'w'), indent=1)

if FX in ('shelf_frozen', 'shelf_ice'): run_layered()
else: run_static()
