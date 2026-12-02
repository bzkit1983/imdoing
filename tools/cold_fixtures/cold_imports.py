"""Write Godot .import stubs (deterministic uid + md5 path hash, same params as the dry layered shelf) for the cold-fixture PNGs.
  python3 cold_imports.py <repo_root>"""
import sys, os, re, hashlib, glob
ROOT = os.path.abspath(sys.argv[1]); ART = f'{ROOT}/godot/game'
TPL = open(f'{ART}/art/layered_shelf/shelf_dry/f0/shelf_base.png.import').read()
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
def uid_for(res):
    n = int(hashlib.sha256(('cold-fixtures|' + res).encode()).hexdigest(), 16); s = ''
    for _ in range(13): n, r = divmod(n, 36); s = B36[r] + s
    return 'uid://' + s
def write(png):
    res = 'res://' + os.path.relpath(png, ART).replace(os.sep, '/'); name = os.path.basename(png); h = hashlib.md5(res.encode()).hexdigest()
    t = re.sub(r'uid="[^"]+"', f'uid="{uid_for(res)}"', TPL, count=1)
    t = t.replace('shelf_base.png-8348dd9d75a8bb11a517681ab60ba817.ctex', f'{name}-{h}.ctex')
    t = t.replace('res://art/layered_shelf/shelf_dry/f0/shelf_base.png', res); open(png + '.import', 'w').write(t)
n = 0
pngs = (
    glob.glob(f'{ART}/art/layered_shelf/shelf_frozen/f*/*.png')
    + glob.glob(f'{ART}/art/layered_shelf/shelf_ice/f*/*.png')
    + glob.glob(f'{ART}/art/layered_restock/restock_frozen/f*/*.png')
    + glob.glob(f'{ART}/art/layered_restock/restock_ice/f*/*.png')
    + [f'{ART}/art/sprites/box_frozen_0.png', f'{ART}/art/sprites/box_ice_0.png']
)
for p in sorted(pngs):
    if os.path.exists(p): write(p); n += 1
for imp in glob.glob(f'{ART}/art/layered_shelf/shelf_*/f*/*.png.import'):   # drop stale stubs (e.g. an overlay that no longer exists)
    if not os.path.exists(imp[:-7]): os.remove(imp)
print('import stubs', n)
