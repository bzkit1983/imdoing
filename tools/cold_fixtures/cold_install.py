"""Install the static cold-fixture sprites into godot/game/art (run after cold_compose.py for restock_* / box_*).
  python3 cold_install.py <repo_root> <raw_bake_dir>        (raw_bake_dir holds <fixture>/<fixture>_<k>.png + _anchors.json)
 - archives the old VOX restock_frozen_*/restock_ice_* sprites under art/src/_archive/cold_vox_sprites/ (+ .gdignore) once
 - writes art/sprites/<id>_<k>.png, merges anchors.json, (.import stubs: run cold_imports.py afterwards)
 - adds restock_frozen / restock_ice to GLB_BAKED in tools/voxel_sprites.py (a full rebake must not overwrite them)"""
import sys, os, json, shutil, hashlib, random, re
ROOT, RAWD = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
SPR = f'{ROOT}/godot/game/art/sprites'; ARC = f'{ROOT}/godot/game/art/src/_archive/cold_vox_sprites'
os.makedirs(ARC, exist_ok=True); open(f'{ARC}/.gdignore', 'a').close()
anchors = json.load(open(f'{SPR}/anchors.json'))
for fx, ks in (('restock_frozen', range(4)), ('restock_ice', range(4)), ('box_frozen', [0]), ('box_ice', [0])):
    for k in ks:
        name = f'{fx}_{k}.png'; dst = f'{SPR}/{name}'
        if fx.startswith('restock') and os.path.exists(dst) and not os.path.exists(f'{ARC}/{name}'): shutil.copy(dst, f'{ARC}/{name}')
        shutil.copy(f'{RAWD}/{fx}/{name}', dst)
    anchors.update({k: v for k, v in json.load(open(f'{RAWD}/{fx}/{fx}_anchors.json')).items() if 'loaded' not in k})
json.dump(anchors, open(f'{SPR}/anchors.json', 'w'), indent=2, ensure_ascii=False); open(f'{SPR}/anchors.json', 'a').write('\n')
p = f'{ROOT}/tools/voxel_sprites.py'; s = open(p).read()
s2 = s.replace('GLB_BAKED = {"door", "floor_tile"}', 'GLB_BAKED = {"door", "floor_tile", "restock_frozen", "restock_ice"}')
if s2 != s: open(p, 'w').write(s2)
print('installed; GLB_BAKED updated' if s2 != s else 'GLB_BAKED already updated')
