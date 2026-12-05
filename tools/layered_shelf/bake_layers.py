"""Layered runtime shelf bake (one facing). Local Blender only.

  blender -b -P bake_layers.py -- <glb_dir> <fine.npz> <raw_out_dir> <facing 0..3> [--refs]

glb_dir  : shelf_dry_empty.glb + sku_<id>.glb for the 9 goods
fine.npz : output of  blender -b -P voxelize_prop.py -- voxelize shelf_dry_empty.glb <dir>   (fine voxel grid of the empty shelf)
Slot layout (24 slots per shelf: 3 boards x (4 front + 4 back)) comes from shelf_layout.py.
Renders, in the game projection (45 deg ortho, x squashed 1/sqrt2 afterwards, 960px canvas == game x4 before squash):
  base               empty s2b voxel shelf
  d_shelf            float depth of the shelf
  d_<sku><board>     float depth of goods <sku> on ALL 8 slots (front + back) of <board>  (occluder derivation, union of both rows)
  spr_<sku>          one good alone, at the slot-centre origin, rotated with the facing (same sprite for every slot / row)
  ref_*              (--refs) full 3D reference renders used only to validate the 2D composite
Facing f = shelf rotated f*90 deg about Z (0 front to camera/south, 1 east, 2 north, 3 west) like the baked shelf_*_<k>.png.
Compose with compose_layers.py."""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voxelize_prop as V
A = sys.argv[sys.argv.index('--') + 1:]
GLB_DIR, FINE, OUT, FACING = A[0], A[1], A[2], int(A[3]); REFS = '--refs' in A
os.makedirs(OUT, exist_ok=True)
THETA = math.radians(90 * FACING)
GOODS = ['can', 'snack', 'soda', 'icecream', 'cup', 'drink', 'milk', 'rice', 'meat']
H = 31.5                              # goods height (voxel). Board clearance: 34 (board0->1), 36 (board1->2)
MAXW, MAXD = 44.0, 34.0               # flat items: footprint caps (slot pitch is 60)
from shelf_layout import *
PARAMS = {}
d = np.load(FINE)
pal = [tuple(int(v) for v in p) for p in d['pal']]
shelf = V.coarsen(d['lab'], 2, 2)
for c in (2, 7):                      # thin features (mint clips, eucalyptus fascia) keep priority
    r = d['lab'].reshape(128, 2, 44, 2, 72, 2); shelf[(r == c).sum(axis=(1, 3, 5)) >= 2] = c

def scene(pos=(0, 0, 0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    p = bpy.data.objects.new('P', None); sc.collection.objects.link(p)
    p.location = pos; p.rotation_euler = (0, 0, THETA); return sc, p

def add_shelf(p):
    me, fm = V.voxel_mesh(shelf, pal, 2, 'shelf', origin=(-128, -44, 0))
    o = bpy.data.objects.new('shelf', me); bpy.context.scene.collection.objects.link(o); o.parent = p
    for m in V.make_materials(pal, 0.14, seam=0.24, bw=0.09): me.materials.append(m)

DIMS = {}
def measure(name):
    """Import once, return (scale, W, D, H, mn, mx) of the good scaled to H (or by footprint for flat items); fills PARAMS."""
    if name in DIMS: return DIMS[name]
    sc = bpy.context.scene; before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=f'{GLB_DIR}/sku_{name}.glb'); new = [o for o in sc.objects if o not in before]
    pts = [o.matrix_world @ v.co for o in new if o.type == 'MESH' for v in o.data.vertices]
    mn = Vector((min(q[i] for q in pts) for i in range(3))); mx = Vector((max(q[i] for q in pts) for i in range(3)))
    for o in new: bpy.data.objects.remove(o)
    w, dd, hh = mx.x - mn.x, mx.y - mn.y, mx.z - mn.z
    s = min(H / hh, MAXW / w, MAXD / dd); W, D = w * s, dd * s
    L = sku_layout(W, D)
    PARAMS[name] = {'scale_ratio': round(s, 4), 'y_center': L['yf'], 'dims_voxel': [round(W, 1), round(D, 1), round(hh * s, 1)],
                    'scaled_by_footprint': bool(s < H / hh - 1e-9), 'back_layout_lower_boards': L['back_layout_lower'],
                    'y_front': L['yf'], 'y_back_gap': L['ygap'], 'y_back_end': L['yend'], 'y_back_top': L['ytop'],
                    'back_edge_max_y': max(y for bd in L['boards'] for r, i, x, y in bd if r == 'back') + D / 2,
                    'layout': [[[r, i, x, y] for r, i, x, y in bd] for bd in L['boards']]}
    DIMS[name] = (s, W, D, hh * s, mn, mx); return DIMS[name]

def add_good(p, name, x, y, zb, ybase=0.0):
    """Place good (centre at shelf-local x,y; foot on z=zb) in the pivot's local frame."""
    s, W, D, Hs, mn, mx = measure(name)
    sc = bpy.context.scene; before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=f'{GLB_DIR}/sku_{name}.glb'); new = [o for o in sc.objects if o not in before]
    root = bpy.data.objects.new('r', None); sc.collection.objects.link(root); root.parent = p
    for o in new:
        if o.parent is None or o.parent not in new: o.parent = root
    root.scale = (s, s, s)
    root.location = (x - ((mn.x + mx.x) / 2) * s, y - ybase - ((mn.y + mx.y) / 2) * s, zb - mn.z * s)

def goods(p, cases, boards):
    """cases: {(board,row,slot): sku}"""
    for (bi, row, si), n in cases.items():
        if n and bi in boards:
            r_, i_, x, y = next(e for e in PARAMS[n]['layout'][bi] if e[0] == row and e[1] == si); add_good(p, n, x, y, ZB[bi])

def full_board(n, b): return {(b, r, i): n for r in ('front', 'back') for i in range(4)}

def cam(): V.setup(960, 240 / 0.7071, target=(0, 0, 72))

def rgba(name, fn, pos=(0, 0, 0)):
    sc, p = scene(pos); fn(p); cam(); V.render(f'{OUT}/{name}.png')

def depth(name, fn):
    sc, p = scene(); fn(p); cam()
    sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = 0.01
    m = bpy.data.materials.new('dz'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    cd = nt.nodes.new('ShaderNodeCameraData'); cx = nt.nodes.new('ShaderNodeCombineXYZ'); em = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(cd.outputs['View Z Depth'], cx.inputs['X']); nt.links.new(cx.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], o.inputs['Surface'])
    bpy.context.view_layer.material_override = m
    sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
    sc.render.filepath = f'{OUT}/{name}.exr'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f'{OUT}/{name}.exr'); a = np.empty(960 * 960 * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(960, 960, 4)[::-1]; np.save(f'{OUT}/{name}_depth.npy', np.stack([a[..., 0], a[..., 3]], -1)); os.remove(f'{OUT}/{name}.exr')

REF_ONLY = [r for r in os.environ.get('LS_REFS_ONLY', '').split(',') if r]   # 試驗用：只出 base＋指定 ref（跳過深度與單件精靈）
for n in GOODS: measure(n)
rgba('base', add_shelf)
if not REF_ONLY:
    depth('d_shelf', add_shelf)
    for n in GOODS:
        for b in range(3): depth(f'd_{n}{b}', lambda p, b=b, n=n: goods(p, full_board(n, b), [b]))
    for n in GOODS: rgba(f'spr_{n}', lambda p, n=n: add_good(p, n, 0, PARAMS[n]['y_center'], 0, ybase=GY), pos=(0, GY, 0))   # pivot at the nominal slot centre, rotated with the facing
if REF_ONLY:
    _rgba = rgba
    def rgba(name, fn, pos=(0, 0, 0)):
        if name in REF_ONLY: _rgba(name, fn, pos)
if REFS:
    def ref(name, cs): rgba(name, lambda p: (add_shelf(p), goods(p, cs, [0, 1, 2])))
    NARROW = [n for n in GOODS if PARAMS[n]['back_layout_lower_boards'] == 'gap']
    def seq(sk, k): return {FILL_ORDER[j]: sk[j % len(sk)] for j in range(k)}
    for k in CAPACITIES: ref(f'ref_can_n{k}', seq(['can'], k))
    ref('ref_mix24', seq(NARROW, 24)); ref('ref_mix12', seq(GOODS, 12)); ref('ref_rice24', seq(['rice'], 24)); ref('ref_meat24', seq(['meat'], 24))
json.dump(PARAMS, open(OUT + '/goods_params.json', 'w'), indent=1); print('done')
