"""ONE combined check image: old (main) row on top, new row below, game px x3 nearest, footprint rectangles + tile grid.
  python3 cold_check_all.py <repo_root> <out.jpg> [old_sprites_dir]   (old sprites default: <root>/godot/game/art/src/_archive/cold_vox_sprites + git HEAD sprites)"""
import sys, os, json, subprocess, io
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cold_check as C, cold_layout as L
ROOT, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]
ART = f'{ROOT}/godot/game/art'; Z = 3; C.ART = ART
anch = json.load(open(f'{ART}/sprites/anchors.json'))
def head(path):
    return Image.open(io.BytesIO(subprocess.run(['git', 'show', f'origin/main:{path}'], cwd=ROOT, capture_output=True, check=True).stdout)).convert('RGBA')
def old(name): return head(f'godot/game/art/sprites/{name}.png'), json.loads(subprocess.run(['git', 'show', 'origin/main:godot/game/art/sprites/anchors.json'], cwd=ROOT, capture_output=True, text=True).stdout)[name]
F = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
try: font = ImageFont.truetype(F, 22, index=3)
except Exception: font = ImageFont.load_default()
def layered(fx, n, seq):
    sj = json.load(open(f'{ART}/layered_shelf/{fx}/f0/slots.json')); gx, gy = sj['shelf']['ground_origin']
    im = C.comp(fx, 0, n, seq); return im, dict(ax=gx, ay=gy, fw=128, fh=64)
def static(name):
    return Image.open(f'{ART}/sprites/{name}.png').convert('RGBA'), anch[name]
dry = {'shelf_frozen': 'shelf_frozen_fill_3_0', 'shelf_ice': 'shelf_ice_fill_3_0'}
rows = [
 ('舊（main）', [('shelf_frozen 凍櫃（舊 fill3）',) + old('shelf_frozen_fill_3_0'), ('shelf_ice 冰櫃（舊 fill3）',) + old('shelf_ice_fill_3_0'), ('restock_frozen 舊',) + old('restock_frozen_0'), ('restock_ice 舊',) + old('restock_ice_0'), ('box 手持（舊）',) + old('box_0')]),
 ('新（GLB 平滑烘焙）', [('shelf_frozen 24件＋玻璃門',) + layered('shelf_frozen', 24, L.FROZEN_SKUS), ('shelf_ice 24件＋冰蓋',) + layered('shelf_ice', 24, L.ICE_SKUS), ('restock_frozen',) + static('restock_frozen_0'), ('restock_ice',) + static('restock_ice_0'), ('box_frozen（藍）',) + static('box_frozen_0'), ('box_ice（珊瑚）',) + static('box_ice_0')]),
]
def grid(d, x0, y0, gx, gy, fw, fh):
    # footprint rectangle on the ground, drawn at game px x Z
    d.rectangle([x0 + (gx - fw / 2) * Z, y0 + (gy - fh / 2) * Z, x0 + (gx + fw / 2) * Z, y0 + (gy + fh / 2) * Z], outline=(220, 40, 40), width=2)
    for k in range(1, int(fw // 64)): d.line([x0 + (gx - fw / 2 + 64 * k) * Z, y0 + (gy - fh / 2) * Z, x0 + (gx - fw / 2 + 64 * k) * Z, y0 + (gy + fh / 2) * Z], fill=(220, 40, 40), width=1)
cellw = lambda a: int(max(a['fw'], 128) + 24) * Z
imgs = []
for title, items in rows:
    h_above = max(a['ay'] for _, im, a in items); h_below = max(im.height - a['ay'] for _, im, a in items)
    imgs.append((title, items, h_above, h_below))
W = max(sum(cellw(a) if a['fw'] > 40 else 40 * Z + 24 for _, _, a in items) for _, items, _, _ in imgs) + 20
H = sum(int((ha + hb + 6) * Z) + 66 for _, _, ha, hb in imgs)
sh = Image.new('RGB', (W, H), (236, 236, 240)); d = ImageDraw.Draw(sh); y = 0
for title, items, ha, hb in imgs:
    d.text((6, y + 4), title, fill=(30, 30, 30), font=font); y0 = y + 40; x = 0
    for name, im, a in items:
        cw = cellw(a) if a['fw'] > 40 else 40 * Z + 24
        ox = x + cw / 2 - a['ax'] * Z; oy = y0 + (ha - a['ay']) * Z
        big = im.resize((im.width * Z, im.height * Z), Image.NEAREST); sh.paste(big, (int(ox), int(oy)), big)
        grid(d, ox, oy, a['ax'], a['ay'], a['fw'], a['fh'])
        d.text((x + 2, y0 + (ha + hb + 2) * Z + 4), name, fill=(60, 60, 60), font=ImageFont.truetype(F, 15, index=3) if os.path.exists(F) else font)
        x += cw
    y += int((ha + hb + 6) * Z) + 66
sh.save(OUT, quality=90); print(sh.size)
