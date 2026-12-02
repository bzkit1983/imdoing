"""Compose baked raw renders into runtime layers for ONE facing (PIL/numpy; no Blender).

  python3 compose_layers.py <raw_dir> <out_root> <facing 0..3>

Writes <out_root>/shelf_dry/f<k>/{shelf_base,occluder_board0..2}.png + slots.json and <out_root>/goods/f<k>/<sku>.png
(game size; x4 copies in x4/ subfolders). Also writes <out_root>/_check/f<k>_*.png and f<k>_stats.json (2D composite vs 3D render).
All crops/offsets are multiples of 4 px at x4, so game size is an exact nearest-neighbour 1/4 of x4 (no sub-pixel drift)."""
import sys, os, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shelf_layout import *
RAW, OUT, F = sys.argv[1], sys.argv[2], int(sys.argv[3])
GOODS = ['can', 'snack', 'soda', 'icecream', 'cup', 'drink', 'milk', 'rice', 'meat']
TH = math.radians(90 * F); C, S = round(math.cos(TH)), round(math.sin(TH))
def rot(x, y): return (x * C - y * S, x * S + y * C)
P = json.load(open(f'{RAW}/goods_params.json'))

def sq(im): return im.resize((round(im.width * 0.70710678), im.height), Image.LANCZOS)   # 960 -> 679 (x4 game projection)
def load(n): return Image.open(f'{RAW}/{n}.png').convert('RGBA')
def game(im): return im.resize((im.width // 4, im.height // 4), Image.NEAREST)
def dil(m): return np.pad(m, 1)[:-2, 1:-1] | np.pad(m, 1)[2:, 1:-1] | np.pad(m, 1)[1:-1, :-2] | np.pad(m, 1)[1:-1, 2:] | m
def clean(im):
    a = np.array(im); a[..., 3] = np.where(a[..., 3] < 12, 0, a[..., 3]); a[a[..., 3] == 0] = 0; return Image.fromarray(a)

# ---- occluders: ONE per board, valid for any goods on that board (union of front + back rows).
# d_<sku><b> = depth of <sku> on all 8 slots of board b, so the nearest good per pixel already accounts for both rows.
# A shelf pixel belongs to the occluder iff the shelf is nearer than the goods there.  'any' = nearer than at least one covering SKU,
# 'all' = nearer than every covering SKU.  The shipped occluder is 'all' (never paints shelf over a good); disagreement is reported.
ds = np.load(f'{RAW}/d_shelf_depth.npy'); sh = ds[..., 1] > 0.5; base = load('base'); base_a = np.array(base)
def occ_img(m):
    a = base_a.copy(); a[..., 3] = np.where(m, a[..., 3], 0); a[..., :3] = np.where(m[..., None], a[..., :3], 0); return Image.fromarray(a)
any_m, all_m, dis_px, dis_by_sku = [], [], [], {}
for b in range(3):
    cov, near = [], []
    for n in GOODS:
        dg = np.load(f'{RAW}/d_{n}{b}_depth.npy'); c = dg[..., 1] > 0.5; cov.append(c); near.append(c & (ds[..., 0] < dg[..., 0] - 0.3))
        dis_by_sku[(b, n)] = int((dil(sh & near[-1]) & sh).sum())
    ma = dil(sh & np.any(near, 0)) & sh
    mall = dil(sh & np.any(cov, 0) & np.all([(~c) | n_ for c, n_ in zip(cov, near)], 0)) & sh
    dis_px.append(int((ma ^ mall).sum())); any_m.append(ma); all_m.append(mall)
def pick(use): return any_m if use == 'any' else all_m
OCC_USE = os.environ.get('OCC_USE', 'all')
occ = [sq(occ_img(m)) for m in pick(OCC_USE)]
B = sq(base); bb = B.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
bx0, by0 = 4 * (bb[0] // 4), 4 * (bb[1] // 4); bx1, by1 = 4 * math.ceil(bb[2] / 4), 4 * math.ceil(bb[3] / 4); bcrop = (bx0, by0, bx1, by1)

# ---- goods sprites share one anchor (= projection of the nominal slot centre at the board top); one sprite serves every slot/row
sp = {n: sq(clean(load('spr_' + n))) for n in GOODS}
bbs = {n: sp[n].getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox() for n in GOODS}
AX = max(math.ceil((340 - bbs[n][0]) / 4) for n in GOODS) + 1; AY = max(math.ceil((684 - bbs[n][1]) / 4) for n in GOODS) + 1
gx0, gy0 = 340 - 4 * AX, 684 - 4 * AY
gcrop = {n: (gx0, gy0, gx0 + 4 * math.ceil((bbs[n][2] - gx0) / 4), 4 * math.ceil(bbs[n][3] / 4)) for n in GOODS}
L = {'x4': {'base': B.crop(bcrop), 'occ': [o.crop(bcrop) for o in occ], 'g': {n: sp[n].crop(gcrop[n]) for n in GOODS}}}
L['game'] = {'base': game(L['x4']['base']), 'occ': [game(o) for o in L['x4']['occ']], 'g': {n: game(im) for n, im in L['x4']['g'].items()}}
sd, gd = f'{OUT}/shelf_dry/f{F}', f'{OUT}/goods/f{F}'
for d in (sd, gd, sd + '/x4', gd + '/x4', f'{OUT}/_check'): os.makedirs(d, exist_ok=True)
for sc, sub in (('game', ''), ('x4', '/x4')):
    L[sc]['base'].save(f'{sd}{sub}/shelf_base.png')
    for b in range(3): L[sc]['occ'][b].save(f'{sd}{sub}/occluder_board{b}.png')
    for n in GOODS: L[sc]['g'][n].save(f'{gd}{sub}/{n}.png')

# ---- slots. The sprite of <sku> already contains the depth offset of its front slot (y_center - GY), so a slot at shelf-local (x,y)
# is placed with the NOMINAL point rot(x, GY + y - y_center): sprite top-left = anchor - goods.anchor.
def nominal(n, x, y): return rot(x, GY + y - P[n]['y_center'])
def anchor4(n, b, x, y):
    xw, yw = nominal(n, x, y); a, c = 340 + 2 * xw - bx0, 624 - 2 * (ZB[b] + yw) - by0; assert abs(a - round(a)) < 1e-6 and abs(c - round(c)) < 1e-6; return (int(round(a)), int(round(c)))
def depth_key(x, y): return rot(x, y)[1]            # world depth: larger = farther from the camera
def slot_entries(n, b):
    es = []
    for r, i, x, y in P[n]['layout'][b]:
        ax4, ay4 = anchor4(n, b, x, y); wx, wy = rot(x, y); wx, wy = float(wx), float(wy)
        es.append({'row': r, 'slot': i, 'local_xy': [x, y], 'world_xy': [wx, wy], 'depth': wy, 'anchor': [ax4 // 4, ay4 // 4], 'anchor_x4': [ax4, ay4]})
    return sorted(es, key=lambda e: (-e['depth'], e['world_xy'][0]))   # far -> near (stable tie-break by world x)
gw, gh = L['game']['base'].size
sj = {'schema': 2, 'category': 'shelf_dry', 'facing_k': F,
      'units': 'sprite px at game size (x4 files are 4x). 0.5 px per voxel. Draw a sprite with its top-left at (slot.anchor - goods.anchor). anchor = floor(anchor_x4/4); x4 files use anchor_x4.',
      'shelf': {'base': 'shelf_base.png', 'size': [gw, gh], 'ground_origin': [round((339.5 - bx0) / 4, 2), round((624 - by0) / 4, 2)],
                'ground_origin_note': 'projection of the shelf footprint centre at floor level; same meaning as anchors.json ax/ay'},
      'boards': [{'board': b, 'z_base_voxel': ZB[b], 'occluder': f'occluder_board{b}.png'} for b in range(3)],
      'capacities': CAPACITIES,
      'fill_order': [{'n': k + 1, 'board': b, 'row': r, 'slot': i} for k, (b, r, i) in enumerate(FILL_ORDER)],
      'fill_rule': 'count c shows the first min(c, capacity) entries of fill_order (c>24 clamps to 24). Selling removes from the END of fill_order (last filled empties first). No per-slot state needed.',
      'goods': {n: {'file': f'../../goods/f{F}/{n}.png', 'size': [(gcrop[n][2] - gx0) // 4, (gcrop[n][3] - gy0) // 4], 'anchor': [AX, AY],
                    **{k: (round(v, 1) if k == 'back_edge_max_y' else v) for k, v in P[n].items() if k != 'layout'}} for n in GOODS},
      'draw_order': 'shelf_base; then for board 0,1,2 (bottom to top): all goods of that board sorted far->near by slot.depth (back row before front row on f0; the order flips by facing), then occluder_board<board>',
      'layouts_note': 'layouts[sku]["board<b>"] = the 8 slots (4 front + 4 back) of that board for that SKU, already in far->near draw order for this facing. Positions differ per SKU (back-row depth/x depend on the goods footprint).'}
def fmt(v): return json.dumps(v, separators=(',', ':'))
txt = '{\n' + ',\n'.join(f' {json.dumps(k)}: ' + (json.dumps(v, indent=1).replace('\n', '\n ') if k not in ('fill_order',) else '[\n  ' + ',\n  '.join(fmt(e) for e in v) + '\n ]') for k, v in sj.items()) + ',\n "layouts": {\n' \
      + ',\n'.join(f'  {json.dumps(n)}: {{\n' + ',\n'.join(f'   "board{b}": [\n    ' + ',\n    '.join(fmt(e) for e in slot_entries(n, b)) + '\n   ]' for b in range(3)) + '\n  }' for n in GOODS) + '\n }\n}\n'
json.loads(txt); open(f'{sd}/slots.json', 'w').write(txt)

# ---- composite (check images + validation against the 3D renders)
def comp(sc, cases):
    s = 1 if sc == 'x4' else 4; l = L[sc]; im = l['base'].copy()
    for b in range(3):
        items = []
        for (bi, r, i), n in cases.items():
            if bi != b or not n: continue
            e = next(e for e in slot_entries(n, b) if e['row'] == r and e['slot'] == i); items.append((e['depth'], e['world_xy'][0], n, e))
        for _, _, n, e in sorted(items, key=lambda t: (-t[0], t[1])):
            ax4, ay4 = e['anchor_x4']
            pos = (ax4 - 4 * AX, ay4 - 4 * AY) if s == 1 else (ax4 // 4 - AX, ay4 // 4 - AY)   # = floor(anchor/4) - goods.anchor at game size
            im.alpha_composite(l['g'][n], pos)
        im.alpha_composite(l['occ'][b])
    return im
def seq(sk, k): return {FILL_ORDER[j]: sk[j % len(sk)] for j in range(k)}
def onbg(im, bg=(232, 232, 236)):
    o = Image.new('RGB', im.size, bg); o.paste(im, mask=im.getchannel('A')); return o
def ref(n, sc):
    r = sq(load(n)).crop(bcrop); return r if sc == 'x4' else game(r)
NARROW = [n for n in GOODS if P[n]['back_layout_lower_boards'] == 'gap']
for k in CAPACITIES: onbg(comp('game', seq(['can'], k))).save(f'{OUT}/_check/f{F}_can_n{k}.png')
stats = {'occluder_any_vs_all_pixel_disagreement_per_board': dis_px, 'occluder_shipped': OCC_USE}
if os.path.exists(f'{RAW}/ref_mix24.png'):
    tests = [(f'can_n{k}', seq(['can'], k)) for k in CAPACITIES] + [('mix24', seq(NARROW, 24)), ('mix12', seq(GOODS, 12)), ('rice24', seq(['rice'], 24)), ('meat24', seq(['meat'], 24))]
    for nm, cs in tests:
        A_, R_ = np.array(onbg(comp('game', cs))).astype(int), np.array(onbg(ref(f'ref_{nm}', 'game'))).astype(int)
        e = np.abs(A_ - R_).max(-1); stats[nm] = {'mean_abs_err': round(float(e.mean()), 2), 'pct_px_err_gt40': round(float((e > 40).mean() * 100), 2)}
        if nm in ('mix24', 'can_n24'): onbg(ref(f'ref_{nm}', 'game')).save(f'{OUT}/_check/f{F}_{nm}_3d.png'); onbg(comp('game', cs)).save(f'{OUT}/_check/f{F}_{nm}_2d.png')
json.dump(stats, open(f'{OUT}/_check/f{F}_stats.json', 'w'), indent=1); print(F, gw, gh, 'anchor', AX, AY, stats)
