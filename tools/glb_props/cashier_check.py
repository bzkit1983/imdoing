"""python3 cashier_check.py <old_sprite_dir> <new_dir> <out.png>: old vs new cashier, 4 facings, as the game draws them (Vox.fit into the 2x1 cell), x3."""
import sys, json
from PIL import Image, ImageDraw
OLD, NEW, OUT = sys.argv[1:4]
oa = json.load(open(OLD+'/anchors.json')); na = json.load(open(NEW+'/register_glb_anchors.json'))
CW, CH, CX, CY, S = 150, 214, 75, 144, 3
sheet = Image.new('RGBA', (CW*4*S, (CH*2+14)*S), (222, 226, 232, 255)); d = ImageDraw.Draw(sheet)
def place(row, f, im, a):
    fw, fh = a['fw'], a['fh']; rw, rh = (128, 64) if f % 2 == 0 else (64, 128)       # 2x1 tile cell
    s = min(rw/fw, rh/fh)                                                              # Vox.fit
    im = im.resize((round(im.width*s), round(im.height*s)), Image.NEAREST)
    ox = f*CW + CX - round(a['ax']*s); oy = row*(CH+14) + 14 + CY - round(a['ay']*s)
    layer = Image.new('RGBA', (CW*4, CH*2+14), (0, 0, 0, 0)); layer.alpha_composite(im, (ox, oy))
    x0 = f*CW + CX - rw//2; y0 = row*(CH+14) + 14 + CY - rh//2
    big = layer.resize((layer.width*S, layer.height*S), Image.NEAREST)
    return big, (x0*S, y0*S, (x0+rw)*S, (y0+rh)*S), s
for row, (src, an, tag) in enumerate(((OLD+'/register_%d.png', oa, 'OLD (VOX register)'), (NEW+'/register_glb_%d.png', na, 'NEW (GLB bake register_glb)'))):
    d.text((6, row*(CH+14)*S+4), tag, fill=(20, 20, 20, 255))
    for f in range(4):
        key = ('register_%d' if row == 0 else 'register_glb_%d') % f
        big, box, s = place(row, f, Image.open(src % f).convert('RGBA'), an[key])
        d.rectangle(box, outline=(220, 40, 120, 255), width=2)
        sheet.alpha_composite(big)
        d.text((box[0]+4, box[1]-14), f'k={f}  fit x{s:.2f}', fill=(20, 20, 20, 255))
d = None
sheet.convert('RGB').save(OUT)
