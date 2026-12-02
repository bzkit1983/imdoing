"""Compose baked raw renders into runtime layers for ONE facing (PIL/numpy; no Blender).

  python3 compose_layers.py <raw_dir> <out_root> <facing 0..3>

Writes <out_root>/shelf_dry/f<k>/{shelf_base,occluder_board0..2}.png + slots.json and <out_root>/goods/f<k>/<sku>.png
(game size; x4 copies in x4/ subfolders). Also writes check data <out_root>/_check/f<k>_stats.json when ref_* renders exist.
All crops/offsets are multiples of 4 px at x4, so game size is an exact nearest-neighbour 1/4 of x4 (no sub-pixel drift)."""
import sys, os, json, math
import numpy as np
from PIL import Image
RAW, OUT, F = sys.argv[1], sys.argv[2], int(sys.argv[3])
GOODS = ['can', 'snack', 'soda', 'icecream', 'cup', 'drink', 'milk', 'rice', 'meat']
XS = [-90, -30, 30, 90]; ZB = [18, 62, 106]; GY = -30
TH = math.radians(90 * F); C, S = round(math.cos(TH)), round(math.sin(TH))
def rot(x, y): return (x * C - y * S, x * S + y * C)
P = json.load(open(f'{RAW}/goods_params.json'))

def sq(im): return im.resize((round(im.width * 0.70710678), im.height), Image.LANCZOS)   # 960 -> 679 (x4 game projection)
def load(n): return Image.open(f'{RAW}/{n}.png').convert('RGBA')
def game(im): return im.resize((im.width // 4, im.height // 4), Image.NEAREST)
def dil(m): return np.pad(m, 1)[:-2, 1:-1] | np.pad(m, 1)[2:, 1:-1] | np.pad(m, 1)[1:-1, :-2] | np.pad(m, 1)[1:-1, 2:] | m
def clean(im):
    a = np.array(im); a[..., 3] = np.where(a[..., 3] < 12, 0, a[..., 3]); a[a[..., 3] == 0] = 0; return Image.fromarray(a)

# ---- occluders: one per board, valid for ANY goods on that board.
# A shelf pixel belongs to the occluder iff the shelf is nearer to the camera than a goods type there; with 'any' over all 9 types
# (checked equal to 'all' = "nearer than every covering type" for the dry s2b shelf, i.e. no type disagrees).
ds = np.load(f'{RAW}/d_shelf_depth.npy'); sh = ds[..., 1] > 0.5; base = load('base'); base_a = np.array(base)
def occ_img(m):
    a = base_a.copy(); a[..., 3] = np.where(m, a[..., 3], 0); a[..., :3] = np.where(m[..., None], a[..., :3], 0); return Image.fromarray(a)
any_m, all_m, disagree = [], [], 0
for b in range(3):
    cov, near = [], []
    for n in GOODS:
        dg = np.load(f'{RAW}/d_{n}{b}_depth.npy'); c = dg[..., 1] > 0.5; cov.append(c); near.append(c & (ds[..., 0] < dg[..., 0] - 0.3))
    ma = dil(sh & np.any(near, 0)) & sh
    mall = dil(sh & np.any(cov, 0) & np.all([(~c) | n_ for c, n_ in zip(cov, near)], 0)) & sh
    disagree += int((ma ^ mall).sum()); any_m.append(ma)
occ = [sq(occ_img(m)) for m in any_m]
B = sq(base); bb = B.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
bx0, by0 = 4 * (bb[0] // 4), 4 * (bb[1] // 4); bx1, by1 = 4 * math.ceil(bb[2] / 4), 4 * math.ceil(bb[3] / 4); bcrop = (bx0, by0, bx1, by1)

# ---- goods sprites share one anchor (= projection of the slot centre at the board top)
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

# ---- slots
def slot_world(si): return rot(XS[si], GY)
slots = []
for b in range(3):
    for si in range(4):
        x, y = slot_world(si)
        ax4, ay4 = 340 + 2 * x - bx0, 624 - 2 * (ZB[b] + y) - by0   # floor-centre row 624; x4 px
        slots.append({'board': b, 'slot': si, 'local_xy': [XS[si], GY], 'world_xy': [x, y], 'z_base': ZB[b], 'anchor': [ax4 // 4, ay4 // 4]})
def order(b): return sorted(range(4), key=lambda si: -slot_world(si)[1])   # far (larger y') first
gw, gh = L['game']['base'].size
sj = {'schema': 1, 'category': 'shelf_dry', 'facing_k': F,
      'units': 'sprite px at game size (x4 files are 4x). 0.5 px per voxel. Draw a sprite with its top-left at (anchor - sprite_anchor).',
      'shelf': {'base': 'shelf_base.png', 'size': [gw, gh], 'ground_origin': [round((339.5 - bx0) / 4, 2), round((624 - by0) / 4, 2)],
                'ground_origin_note': 'projection of the shelf footprint centre at floor level; same meaning as anchors.json ax/ay'},
      'boards': [{'board': b, 'z_base_voxel': ZB[b], 'occluder': f'occluder_board{b}.png', 'draw_slots_back_to_front': order(b)} for b in range(3)],
      'slots': slots,
      'goods': {n: {'file': f'../../goods/f{F}/{n}.png', 'size': [(gcrop[n][2] - gx0) // 4, (gcrop[n][3] - gy0) // 4], 'anchor': [AX, AY], **P[n]} for n in GOODS},
      'fill_levels': {'0': [], '1': [0], '2': [0, 1], '3': [0, 1, 2]},
      'draw_order': 'shelf_base; then for board 0,1,2 (bottom to top): the goods sprites of that board (draw_slots_back_to_front), then occluder_board<board>'}
json.dump(sj, open(f'{sd}/slots.json', 'w'), indent=1)

# ---- composite (used for the check images and for validating against 3D)
def comp(sc, cases):
    s = 1 if sc == 'x4' else 4; l = L[sc]; im = l['base'].copy()
    for b in range(3):
        for si in order(b):
            n = cases.get((b, si))
            if not n: continue
            x, y = slot_world(si); gx = gcrop[n][0] + 2 * x - bx0; gy = gcrop[n][1] - 2 * (ZB[b] + y - GY) - by0
            im.alpha_composite(l['g'][n], (gx // s, gy // s))
        im.alpha_composite(l['occ'][b])
    return im
def fill_cases(n, fl): return {(b, si): n for b in range(fl) for si in range(4)}
def onbg(im, bg=(232, 232, 236)):
    o = Image.new('RGB', im.size, bg); o.paste(im, mask=im.getchannel('A')); return o
def ref(n, sc):
    r = sq(load(n)).crop(bcrop); return r if sc == 'x4' else game(r)
for fl in range(4): onbg(comp('game', fill_cases('can', fl))).save(f'{OUT}/_check/f{F}_can_fill{fl}.png')
stats = {'occluder_any_vs_all_pixel_disagreement': disagree}
if os.path.exists(f'{RAW}/ref_mix.png'):
    LAY = [['can', 'snack', 'soda', 'icecream'], ['cup', 'drink', 'milk', None], ['rice', 'meat', None, 'can']]
    tests = [('mix', {(b, si): LAY[b][si] for b in range(3) for si in range(4)})] + [(f'can_fill{fl}', fill_cases('can', fl)) for fl in (1, 2, 3)]
    for nm, cs in tests:
        for sc in ('game',):
            A_, R_ = np.array(onbg(comp(sc, cs))).astype(int), np.array(onbg(ref(f'ref_{nm}', sc))).astype(int)
            e = np.abs(A_ - R_).max(-1); stats[f'{sc}/{nm}'] = {'mean_abs_err': round(float(e.mean()), 2), 'pct_px_err_gt40': round(float((e > 40).mean() * 100), 2)}
            if nm == 'mix': onbg(ref('ref_mix', 'game')).save(f'{OUT}/_check/f{F}_mix_3d.png'); onbg(comp('game', cs)).save(f'{OUT}/_check/f{F}_mix_2d.png')
json.dump(stats, open(f'{OUT}/_check/f{F}_stats.json', 'w'), indent=1); print(F, gw, gh, 'anchor', AX, AY, stats)
