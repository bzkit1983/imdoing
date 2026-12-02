"""Layered runtime shelf bake (one facing). Local Blender only.

  blender -b -P bake_layers.py -- <glb_dir> <fine.npz> <raw_out_dir> <facing 0..3> [--refs]

glb_dir  : shelf_dry_empty.glb + sku_<id>.glb for the 9 goods
fine.npz : output of  blender -b -P voxelize_prop.py -- voxelize shelf_dry_empty.glb <dir>   (fine voxel grid of the empty shelf)
Renders, in the game projection (45 deg ortho, x squashed 1/sqrt2 afterwards, 960px canvas == game x4 before squash):
  base               empty s2b voxel shelf
  d_shelf            float depth of the shelf
  d_<sku><board>     float depth of goods <sku> on all 4 slots of <board>  (occluder derivation)
  spr_<sku>          one good alone, at the slot-centre origin, rotated with the facing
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
MAXW, MAXD, FRONT = 44.0, 34.0, -41.0 # flat items: footprint caps (slot pitch is 60) + board front limit
GY = -30                              # slot centre depth (shelf-local y; front is -y)
ZB = [18, 62, 106]                    # board top z of the s2b voxel shelf (voxel units)
XS = [-90, -30, 30, 90]               # slot centres along the shelf (shelf-local x)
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

def add_good(p, name, x, zb, ybase=0.0):
    """Place good in the pivot's local frame. Height H, or footprint-limited for flat items; shifted back if too deep."""
    sc = bpy.context.scene; before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=f'{GLB_DIR}/sku_{name}.glb'); new = [o for o in sc.objects if o not in before]
    pts = [o.matrix_world @ v.co for o in new if o.type == 'MESH' for v in o.data.vertices]
    mn = Vector((min(q[i] for q in pts) for i in range(3))); mx = Vector((max(q[i] for q in pts) for i in range(3)))
    w, dd, hh = mx.x - mn.x, mx.y - mn.y, mx.z - mn.z
    s = min(H / hh, MAXW / w, MAXD / dd)
    y = float(GY)
    if y - dd * s / 2 < FRONT: y = float(2 * math.ceil((FRONT + dd * s / 2) / 2))   # even -> pixel aligned
    PARAMS[name] = {'scale_ratio': round(s, 4), 'y_center': y, 'dims_voxel': [round(w * s, 1), round(dd * s, 1), round(hh * s, 1)], 'scaled_by_footprint': bool(s < H / hh - 1e-9)}
    root = bpy.data.objects.new('r', None); sc.collection.objects.link(root); root.parent = p
    for o in new:
        if o.parent is None or o.parent not in new: o.parent = root
    root.scale = (s, s, s)
    root.location = (x - ((mn.x + mx.x) / 2) * s, y - ybase - ((mn.y + mx.y) / 2) * s, zb - mn.z * s)

def goods(p, cases, boards):
    for (bi, si), n in cases.items():
        if n and bi in boards: add_good(p, n, XS[si], ZB[bi])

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

rgba('base', add_shelf)
depth('d_shelf', add_shelf)
for n in GOODS:
    for b in range(3): depth(f'd_{n}{b}', lambda p, b=b, n=n: goods(p, {(b, si): n for si in range(4)}, [b]))
for n in GOODS: rgba(f'spr_{n}', lambda p, n=n: add_good(p, n, 0, 0, ybase=GY), pos=(0, GY, 0))   # pivot at the slot centre, rotated with the facing
if REFS:
    def ref(name, cs): rgba(name, lambda p: (add_shelf(p), goods(p, cs, [0, 1, 2])))
    LAY = [['can', 'snack', 'soda', 'icecream'], ['cup', 'drink', 'milk', None], ['rice', 'meat', None, 'can']]
    ref('ref_mix', {(b, si): LAY[b][si] for b in range(3) for si in range(4)})
    for n in ('can',):
        for fl in (1, 2, 3): ref(f'ref_{n}_fill{fl}', {(b, si): n for b in range(fl) for si in range(4)})
json.dump(PARAMS, open(OUT + '/goods_params.json', 'w'), indent=1); print('done')
