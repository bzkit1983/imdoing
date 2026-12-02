"""python3 check_image.py <out_root>: assemble layered_check_can_n4_8_12_24_4facings.jpg (rows = facing 0..3, cols = 4/8/12/24 can, game size x3 nearest)."""
import sys, os
from PIL import Image, ImageDraw
R = sys.argv[1]; Z = 3; NS = [4, 8, 12, 24]
cells = [[Image.open(f'{R}/_check/f{f}_can_n{n}.png') for n in NS] for f in range(4)]
cw = max(c.width for r in cells for c in r) * Z + 8; rh = [max(c.height for c in r) * Z + 22 for r in cells]
S = Image.new('RGB', (4 * cw, sum(rh) + 4), (255, 255, 255)); d = ImageDraw.Draw(S); y = 0
for f, row in enumerate(cells):
    for i, c in enumerate(row):
        S.paste(c.resize((c.width * Z, c.height * Z), Image.NEAREST), (i * cw, y + 18)); d.text((i * cw + 3, y + 3), f'facing {f}   can x{NS[i]}   (2D layers, game size x{Z})', fill=(0, 0, 0))
    y += rh[f]
S.save(f'{R}/layered_check_can_n4_8_12_24_4facings.jpg', quality=92); print(S.size)
