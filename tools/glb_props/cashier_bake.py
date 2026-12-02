"""Cashier GLB -> 4-facing game sprites (voxelised s=2 'strong' look, same pipeline as the shelf).
Local Blender only:   blender -b -P cashier_bake.py -- <glb> <out_dir> [voxelize|render|all]
Needs voxelize_prop.py next to this file (voxel_mesh / make_materials / setup / render are reused).
Then run:  python3 cashier_post.py <out_dir>     (PIL: squash x, crop canvases, NEAREST down to game px, anchors json)

Units: 128 voxel = 64 px = 1 tile, 0.5 px / voxel.  Cashier is 2x1 tiles = 256 x 128 voxel footprint.
Rodin proportions (2.00 : 0.91 : 1.72) are NOT the design (2 : 1 : ~1.1), so: x,y uniform (x -> 256, so y -> 116.5),
z squashed to 140 voxel (x0.635).  Front = -Y (keypad / displays).  Facing k=0 front toward camera, k=1 front east, 2 north, 3 west.
"""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index('--')+1:]
GLB, OUT = os.path.abspath(args[0]), os.path.abspath(args[1]); MODE = args[2] if len(args) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
sys.argv = [sys.argv[0], '--', 'noop']          # voxelize_prop parses argv at import; make it a no-op
import voxelize_prop as V

SRC_W, SRC_H = 2.0, 1.723                          # Rodin bbox width / height (glTF units); depth 0.91
KXY = 256 / SRC_W                                  # 128 voxel per unit (x and y)
HEIGHT = 140.0; KZ = HEIGHT / SRC_H                # z squash (0.635 of KXY)
NX, NY, NZ = 256, 128, 144                         # fine grid: x -128..128, y -64..64, z 0..144
THIN = ('Sea glass display', 'Tangerine keycaps', 'Sand keycaps')   # kept in the s=2 majority if >=2 fine voxels
TINT, SEAM, BW = 0.14, 0.24, 0.09                  # 's2b' strong look

def srgb(c): return V.srgb(c)

def voxelize():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    sc = bpy.context.scene
    world = [o for o in sc.objects if o.name == 'WORLD'][0]; world.scale = (KXY, KXY, KZ)
    bpy.context.view_layer.update()
    lab = np.zeros((NX, NY, NZ), np.uint8); pal = [(0, 0, 0)]; names = ['']; mats = {}
    for o in sorted([o for o in sc.objects if o.type == 'MESH'], key=lambda o: o.name):
        m = o.data.materials[0]
        if m.name not in mats:
            b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
            mats[m.name] = len(pal); pal.append(srgb(b.inputs['Base Color'].default_value)); names.append(m.name)
        idx = mats[m.name]; mw = o.matrix_world
        verts = [mw @ v.co for v in o.data.vertices]
        bvh = BVHTree.FromPolygons(verts, [tuple(p.vertices) for p in o.data.polygons])
        xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
        ix0 = max(int(math.floor(min(xs)+128)), 0); ix1 = min(int(math.ceil(max(xs)+128)), NX-1)
        iy0 = max(int(math.floor(min(ys)+64)), 0);  iy1 = min(int(math.ceil(max(ys)+64)), NY-1)
        iz0 = max(int(math.floor(min(zs))), 0);     iz1 = min(int(math.ceil(max(zs))), NZ-1)
        def hits_along(org, d):
            hs = []
            while True:
                h = bvh.ray_cast(org, d)
                if h[0] is None: break
                hs.append(h[0]); org = h[0] + d*1e-4
                if len(hs) > 40: break
            return hs
        for ix in range(ix0, ix1+1):                       # +Z rays (main fill)
            for iy in range(iy0, iy1+1):
                hs = [h.z for h in hits_along(Vector((ix-128+0.5, iy-64+0.5, -5.0)), Vector((0, 0, 1)))]
                for a, b in zip(hs[0::2], hs[1::2]):
                    z0 = int(math.ceil(a-0.5)); z1 = int(math.floor(b-0.5))
                    if z1 >= z0: lab[ix, iy, max(z0, 0):min(z1, NZ-1)+1] = idx
                    elif b-a > 0.05 and 0 <= int(round((a+b)/2-0.5)) < NZ:    # sub-voxel plate: give it one cell
                        c = int(round((a+b)/2-0.5))
                        if lab[ix, iy, c] == 0: lab[ix, iy, c] = idx
        if (max(ys)-min(ys)) < 4:                          # thin plates in the XZ plane (displays): +Y rays
            for ix in range(ix0, ix1+1):
                for iz in range(iz0, iz1+1):
                    hs = [h.y for h in hits_along(Vector((ix-128+0.5, -70.0, iz+0.5)), Vector((0, 1, 0)))]
                    for a, b in zip(hs[0::2], hs[1::2]):
                        y0 = int(round((a+b)/2-0.5+64)) if int(math.floor(b-0.5))<int(math.ceil(a-0.5)) else None
                        if y0 is None:
                            for yy in range(int(math.ceil(a-0.5))+64, int(math.floor(b-0.5))+64+1):
                                if 0 <= yy < NY and lab[ix, yy, iz] == 0: lab[ix, yy, iz] = idx
                        elif 0 <= y0 < NY and lab[ix, y0, iz] == 0: lab[ix, y0, iz] = idx
    np.savez(OUT+'/fine.npz', lab=lab, pal=np.array(pal, np.uint8), names=np.array(names))
    print('FINE occupied', int((lab > 0).sum()), 'palette', list(zip(names, pal)))

def coarsen2(lab, names, thr=2):
    nx, ny, nz = lab.shape[0]//2, lab.shape[1]//2, lab.shape[2]//2
    r = lab[:nx*2, :ny*2, :nz*2].reshape(nx, 2, ny, 2, nz, 2)
    out = np.zeros((nx, ny, nz), np.uint8); best = np.zeros((nx, ny, nz), int)
    for c in range(1, int(lab.max())+1):                 # majority label with >= thr of 8 filled
        cnt = (r == c).sum(axis=(1, 3, 5)); win = (cnt >= thr) & (cnt > best)
        out[win] = c; best[win] = cnt[win]
    for c, n in enumerate(names):
        if n in THIN:
            out[(r == c).sum(axis=(1, 3, 5)) >= 2] = c
    return out

def render_all():
    d = np.load(OUT+'/fine.npz'); pal = [tuple(int(v) for v in p) for p in d['pal']]; names = list(d['names'])
    lab = coarsen2(d['lab'], names)
    for f in range(4):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
        pivot = bpy.data.objects.new('PIVOT', None); sc.collection.objects.link(pivot)
        me, fm = V.voxel_mesh(lab, pal, 2, 'cashier', origin=(-128, -64, 0))
        o = bpy.data.objects.new('cashier', me); sc.collection.objects.link(o); o.parent = pivot
        for m in V.make_materials(pal, TINT, seam=SEAM, bw=BW): me.materials.append(m)
        pivot.rotation_euler = (0, 0, math.radians(90*f))
        V.setup(960, 240/0.7071, target=(0, 0, 72))
        V.render(f'{OUT}/raw_cashier_f{f}_x4.png')
        print('rendered facing', f)

if MODE in ('voxelize', 'all'): voxelize()
if MODE in ('render', 'all'): render_all()
