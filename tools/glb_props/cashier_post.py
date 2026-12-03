"""python3 cashier_post.py <out_dir> [id]  -> <id>_{0..3}_x4.png, <id>_{0..3}.png (game px), <id>_anchors.json
Squash x by 1/sqrt2 (45deg game projection), crop the old-sprite-style canvas, NEAREST 4x down to game px.
Canvas convention = old register sprites: width = footprint W px, height = (footprint depth + model height)/2,
anchor (ax, ay) = footprint centre inside the canvas, fw/fh = footprint px (Vox.fit scales to the cell rect)."""
import sys, json, math
from PIL import Image
D = sys.argv[1]; ID = sys.argv[2] if len(sys.argv) > 2 else 'register_glb'
FOOT = (256, 128); HZ = 140                      # footprint voxels (2x1 tiles), model height voxels
GX, GY = 340, 624                                # ground centre of the render after squash (x4 px)
anchors = {}
for f in range(4):
    im = Image.open(f'{D}/raw_cashier_f{f}_x4.png').convert('RGBA')
    im = im.resize((round(im.width*0.70710678), im.height), Image.LANCZOS)
    fx, fy = FOOT if f % 2 == 0 else FOOT[::-1]  # footprint voxels for this facing
    fw, fh = fx/2, fy/2                          # px
    ay = HZ/2 + fh/2; h = (fy + HZ)/2; w = fw
    x0 = GX - int(w*2); y0 = GY - int(ay*4)
    c = im.crop((x0, y0, x0+int(w*4), y0+int(h*4)))
    a = c.getchannel('A').point(lambda v: 0 if v < 12 else v); c.putalpha(a)
    px = c.load()
    for yy in range(c.height):
        for xx in range(c.width):
            if px[xx, yy][3] == 0: px[xx, yy] = (0, 0, 0, 0)
    c.save(f'{D}/{ID}_{f}_x4.png')
    g = c.resize((c.width//4, c.height//4), Image.NEAREST)
    g.save(f'{D}/{ID}_{f}.png'); anchors[f'{ID}_{f}'] = {'ax': w/2, 'ay': ay, 'fw': fw, 'fh': fh, 'hires': True}
    print(f, g.size, g.getbbox())
json.dump(anchors, open(f'{D}/{ID}_anchors.json', 'w'), indent=1)
