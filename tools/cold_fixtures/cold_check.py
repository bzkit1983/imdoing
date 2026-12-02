"""2D composite check of the layered cold fixtures, same draw order as scripts/layered_shelf.gd.
  python3 cold_check.py <godot/game/art dir> <out_dir>
Writes <out_dir>/<fixture>_f<k>_n<cap>.png (game px) for capacities 4/8/12/24 (mixed SKUs) and returns the composites for the combined image."""
import sys, os, json
from PIL import Image
ART = os.environ.get('COLD_ART', '')
def comp(fx, k, n, seq, overlay=True):
    R = f'{ART}/layered_shelf'; d = f'{R}/{fx}/f{k}'; sj = json.load(open(f'{d}/slots.json'))
    go = tuple(sj['shelf']['ground_origin']); im = Image.open(f'{d}/shelf_base.png').convert('RGBA')
    items = {}
    for i, fo in enumerate(sj['fill_order'][:n]): items[(fo['board'], fo['row'], fo['slot'])] = seq[i % len(seq)]
    for b in range(len(sj['boards'])):
        ents = []
        for (bb, r, s), sku in items.items():
            if bb != b: continue
            e = next(e for e in sj['layouts'][sku][f'board{b}'] if e['row'] == r and e['slot'] == s); ents.append((e['depth'], e['world_xy'][0], sku, e))
        for _, _, sku, e in sorted(ents, key=lambda t: (-t[0], t[1])):
            g = Image.open(f'{R}/goods/f{k}/{sku}.png').convert('RGBA'); ga = sj['goods'][sku]['anchor']
            im.alpha_composite(g, (e['anchor'][0] - ga[0], e['anchor'][1] - ga[1]))
        im.alpha_composite(Image.open(f'{d}/occluder_board{b}.png').convert('RGBA'))
    if overlay and sj['shelf'].get('overlay'): im.alpha_composite(Image.open(f'{d}/overlay.png').convert('RGBA'))
    return im
if __name__ == '__main__':
    import cold_layout as L
    ART, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    for fx, seq in (('shelf_frozen', L.FROZEN_SKUS), ('shelf_ice', L.ICE_SKUS)):
        for k in range(4):
            for n in L.CAPACITIES:
                im = comp(fx, k, n, seq); bg = Image.new('RGB', im.size, (232, 232, 236)); bg.paste(im, mask=im.getchannel('A')); bg.save(f'{OUT}/{fx}_f{k}_n{n}.png')
    print('ok')
