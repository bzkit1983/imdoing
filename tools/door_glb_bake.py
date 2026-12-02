#!/usr/bin/env python3
"""Bake the Rodin store-entrance door GLB into game sprites (door_0..3).

Local Blender only (no third-party services, not the glbkit rig path: static prop).
  python3 tools/door_glb_bake.py --glb godot/game/art/src/glb/door_glb.glb --out /tmp/door_bake \
      [--blender /tmp/blender] [--install]

Pipeline (same look as the shelf bake, look "s2b"):
 1. Blender: scale GLB into a 256 x 20 x 128 voxel envelope (design ratio 2 : 0.15 : 1; x/y/z scaled
    separately, so height and depth are squashed vs. Rodin's near-square 3.2 x 0.41 x 3.06 model),
    ray-cast at 1-voxel resolution, majority-merge 2x2x2 (thin glass/gasket kept), voxel mesh with +-14 % tint
    and dark seams, ortho 45 deg camera, 4 facings (x4 raw renders).
 2. Python/PIL: crop to the game canvas, x squash 1/sqrt2, nearest /4  ->  0.5 px per voxel
    (128 voxel = 64 px = 1 tile), write door_0..3.png + anchors.

Facing 0 = the camera (south) sees the store INTERIOR face = GLB +Y ("back", has the small indicator plate).
Facing 2 = exterior face (GLB -Y, presence detector). 1 / 3 = sides. Closed state only.
"""
import sys, os, math, json, subprocess, argparse

ENV = (256, 20, 128)          # voxel envelope W x D x H
NX, NY, NZ = 256, 24, 128     # fine grid (1 voxel); y is centred (-12..12)
S = 2                         # coarse step
TARGET_Z = 72                 # world z at the image centre (shelf bake convention)
RES = 960                     # raw render, x4 game px
ANCH_ROW = 156 + 0            # game-canvas row of world (0,0,0) in the 240 px full frame
FRONT_CANVAS = dict(w=128, h=74, ax=64, ay=69, fw=128, fh=10)   # 64 px tall wall + 10 px depth footprint
SIDE_CANVAS = dict(w=10, h=192, ax=5, ay=128, fw=10, fh=128)
# GLB material name -> thin-feature keep priority (kept if >= 2 fine voxels in a 2x2x2 cell)
THIN = ('Frosted blue glazing', 'Laminated grid', 'Glazing gasket', 'Sensor graphite')

try:
    import bpy
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False


# ------------------------------------------------------------------ blender stage
def srgb(c):
    return tuple(int(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in c[:3])


def voxelize(glb, out):
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    sc = bpy.context.scene
    world = [o for o in sc.objects if o.name == 'WORLD'][0]
    meshes = sorted([o for o in sc.objects if o.type == 'MESH'], key=lambda o: o.name)
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    sx, sy, sz = ENV[0] / (mx.x - mn.x), ENV[1] / (mx.y - mn.y), ENV[2] / (mx.z - mn.z)
    world.scale = (sx, sy, sz)
    world.location = (-(mn.x + mx.x) / 2 * sx, -(mn.y + mx.y) / 2 * sy, -mn.z * sz)
    bpy.context.view_layer.update()
    print('SCALE', sx, sy, sz, 'bbox', tuple(mn), tuple(mx))
    lab = np.zeros((NX, NY, NZ), np.uint8); pal = [(0, 0, 0)]; mats = {}; names = ['']
    for o in meshes:
        m = o.data.materials[0]; key = m.name
        if key not in mats:
            bsdf = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
            mats[key] = len(pal); pal.append(srgb(bsdf.inputs['Base Color'].default_value)); names.append(key)
        idx = mats[key]
        mw = o.matrix_world
        verts = [mw @ v.co for v in o.data.vertices]
        polys = [tuple(p.vertices) for p in o.data.polygons]
        bvh = BVHTree.FromPolygons(verts, polys)
        xs = [v.x for v in verts]; ys = [v.y for v in verts]
        ix0 = max(int(math.floor(min(xs) + NX / 2)), 0); ix1 = min(int(math.ceil(max(xs) + NX / 2)), NX - 1)
        iy0 = max(int(math.floor(min(ys) + NY / 2)), 0); iy1 = min(int(math.ceil(max(ys) + NY / 2)), NY - 1)
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                px = ix - NX / 2 + 0.5; py = iy - NY / 2 + 0.5
                hits = []; org = Vector((px, py, -5.0)); d = Vector((0, 0, 1))
                while True:
                    h = bvh.ray_cast(org, d)
                    if h[0] is None: break
                    hits.append(h[0].z); org = h[0] + d * 1e-4
                    if len(hits) > 40: break
                if len(hits) < 2: continue
                for a, b in zip(hits[0::2], hits[1::2]):
                    z0 = int(math.ceil(a - 0.5)); z1 = int(math.floor(b - 0.5))
                    if z1 >= z0: lab[ix, iy, max(z0, 0):min(z1, NZ - 1) + 1] = idx
    np.savez(os.path.join(out, 'fine.npz'), lab=lab, pal=np.array(pal, np.uint8), names=np.array(names))
    print('FINE occupied', int((lab > 0).sum()), 'palette', list(zip(names, pal)))
    return lab, pal, names


def coarsen(lab, thr, thin_labels):
    import numpy as np
    nx, ny, nz = lab.shape[0] // S, lab.shape[1] // S, lab.shape[2] // S
    r = lab[:nx * S, :ny * S, :nz * S].reshape(nx, S, ny, S, nz, S)
    out = np.zeros((nx, ny, nz), np.uint8); best = np.zeros((nx, ny, nz), int)
    for c in range(1, int(lab.max()) + 1):
        cnt = (r == c).sum(axis=(1, 3, 5))
        win = (cnt >= thr) & (cnt > best)
        out[win] = c; best[win] = cnt[win]
    for c in thin_labels:
        out[(r == c).sum(axis=(1, 3, 5)) >= 2] = c
    return out


def voxel_mesh(lab, s, name, origin):
    import numpy as np
    P = np.pad(lab, 1); vs = []; fs = []; fm = []
    dirs = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
            ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]), ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
            ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)])]
    for x, y, z in zip(*np.nonzero(lab)):
        c = int(lab[x, y, z]); sh = (hash((int(x) * 73856093) ^ (int(y) * 19349663) ^ (int(z) * 83492791)) % 7)
        for (dx, dy, dz), corn in dirs:
            if P[x + 1 + dx, y + 1 + dy, z + 1 + dz] == 0:
                base = len(vs)
                for cx, cy, cz in corn:
                    vs.append((origin[0] + (x + cx) * s, origin[1] + (y + cy) * s, origin[2] + (z + cz) * s))
                fs.append([base, base + 1, base + 2, base + 3]); fm.append(c * 7 + sh)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    for i, f in enumerate(me.polygons): f.material_index = fm[i]
    uv = me.uv_layers.new(name='UVMap'); n = len(me.polygons)
    uv.data.foreach_set('uv', np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32), n))
    return me


def make_materials(pal, tint=0.14, seam=0.24, bw=0.09):
    mats = []
    for c in range(len(pal)):
        for sh in range(7):
            m = bpy.data.materials.new(f'm{c}_{sh}'); m.use_nodes = True
            nt = m.node_tree; b = nt.nodes['Principled BSDF']
            f = 1.0 + tint * (sh - 3) / 3.0
            col = [min(max((v / 255.0) ** 2.2 * f, 0), 1) for v in pal[c]]
            b.inputs['Roughness'].default_value = 0.85
            uvn = nt.nodes.new('ShaderNodeUVMap'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uvn.outputs[0], sep.inputs[0])
            def mm(op, a, bv=None, val=None):
                n = nt.nodes.new('ShaderNodeMath'); n.operation = op
                if a is not None: nt.links.new(a, n.inputs[0])
                if bv is not None: nt.links.new(bv, n.inputs[1])
                if val is not None: n.inputs[1].default_value = val
                return n.outputs[0]
            u = sep.outputs[0]; v = sep.outputs[1]
            nu = mm('SUBTRACT', None, u); nt.nodes[-1].inputs[0].default_value = 1.0
            nv = mm('SUBTRACT', None, v); nt.nodes[-1].inputs[0].default_value = 1.0
            mn = mm('MINIMUM', mm('MINIMUM', u, nu), mm('MINIMUM', v, nv))
            edge = mm('LESS_THAN', mn, None, bw)
            fac = mm('SUBTRACT', None, edge); nt.nodes[-1].inputs[0].default_value = 1.0
            fac = mm('MULTIPLY', fac, None, -seam); fac = mm('ADD', fac, None, 1.0)
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
            mix.inputs[0].default_value = 1.0; mix.inputs[6].default_value = (col[0], col[1], col[2], 1)
            comb = nt.nodes.new('ShaderNodeCombineXYZ')
            for i in range(3): nt.links.new(fac, comb.inputs[i])
            nt.links.new(comb.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
            mats.append(m)
    return mats


def setup_camera(res, ortho, target):
    from mathutils import Vector
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = ortho; cd.clip_start = 0.01; cd.clip_end = 8000
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    el = 45.0
    d = Vector((0, -math.cos(math.radians(el)), math.sin(math.radians(el))))
    cam.location = Vector(target) + d * 3000; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(sun)
    L = Vector((-0.25, -0.55, 0.80)).normalized(); sun.rotation_euler = (-L).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy = 1.7; sun.data.angle = math.radians(8)
    w = bpy.data.worlds.new('w'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.92, 0.95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.5; sc.world = w
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'
    sc.render.film_transparent = True; sc.render.resolution_x = res; sc.render.resolution_y = res
    sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'


def blender_stage(glb, out):
    import numpy as np
    os.makedirs(out, exist_ok=True)
    fine = os.path.join(out, 'fine.npz')
    lab, pal, names = voxelize(glb, out)
    thin = [i for i, n in enumerate(names) if n in THIN]
    coarse = coarsen(lab, 2, thin)
    np.save(os.path.join(out, 'coarse.npy'), coarse)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    pivot = bpy.data.objects.new('PIVOT', None); sc.collection.objects.link(pivot)
    me = voxel_mesh(coarse, S, 'door', origin=(-NX / 2, -NY / 2, 0))
    o = bpy.data.objects.new('door', me); sc.collection.objects.link(o); o.parent = pivot
    for m in make_materials(pal): me.materials.append(m)
    for f in range(4):
        # facing 0 shows the interior (+Y) face -> base yaw 180
        pivot.rotation_euler = (0, 0, math.radians(180 + 90 * f))
        setup_camera(RES, 240 / 0.7071, (0, 0, TARGET_Z))
        sc.render.filepath = os.path.join(out, f'raw_f{f}_x4.png'); bpy.ops.render.render(write_still=True)
    print('RAW done')


# ------------------------------------------------------------------ python stage
def post_stage(out, install_dir=None):
    from PIL import Image
    sprites = {}
    for f in range(4):
        cv = FRONT_CANVAS if f in (0, 2) else SIDE_CANVAS
        im = Image.open(os.path.join(out, f'raw_f{f}_x4.png')).convert('RGBA')
        c = RES / 2
        halfw = cv['w'] * 4 / math.sqrt(0.5) / 2          # raw px that become w*4 after the 1/sqrt2 x squash
        top = ANCH_ROW * 4 - cv['ay'] * 4
        box = (c - halfw, top, c + halfw, top + cv['h'] * 4)
        x4 = im.resize((cv['w'] * 4, cv['h'] * 4), Image.LANCZOS, box=box)
        g = x4.resize((cv['w'], cv['h']), Image.NEAREST)
        g.save(os.path.join(out, f'door_{f}.png')); x4.save(os.path.join(out, f'door_{f}_x4.png'))
        sprites[f] = g
        # content must not be clipped by the canvas
        full = Image.open(os.path.join(out, f'raw_f{f}_x4.png')).convert('RGBA').getchannel('A')
        bb = full.getbbox()
        print(f'door_{f}: canvas {cv["w"]}x{cv["h"]} content bbox(raw)={bb} crop box={tuple(round(v) for v in box)}')
    anchors = {f'door_{f}': {'ax': float((FRONT_CANVAS if f in (0, 2) else SIDE_CANVAS)['ax']), 'ay': float((FRONT_CANVAS if f in (0, 2) else SIDE_CANVAS)['ay']),
                              'fw': float((FRONT_CANVAS if f in (0, 2) else SIDE_CANVAS)['fw']), 'fh': float((FRONT_CANVAS if f in (0, 2) else SIDE_CANVAS)['fh']), 'hires': True} for f in range(4)}
    json.dump(anchors, open(os.path.join(out, 'door_anchors.json'), 'w'), indent=2)
    if install_dir:
        for f in range(4): sprites[f].save(os.path.join(install_dir, f'door_{f}.png'))
        ap = os.path.join(install_dir, 'anchors.json')
        a = json.load(open(ap)); a.update(anchors)
        json.dump(a, open(ap, 'w'), indent=2); open(ap, 'a').write('\n')
        print('installed to', install_dir)


if __name__ == '__main__':
    if IN_BLENDER:
        a = sys.argv[sys.argv.index('--') + 1:]
        blender_stage(a[0], a[1])
    else:
        ap = argparse.ArgumentParser()
        ap.add_argument('--glb', required=True); ap.add_argument('--out', required=True)
        ap.add_argument('--blender', default='/tmp/blender'); ap.add_argument('--install', action='store_true')
        ap.add_argument('--post-only', action='store_true')
        ns = ap.parse_args()
        if not ns.post_only:
            subprocess.check_call([ns.blender, '-b', '-P', os.path.abspath(__file__), '--', os.path.abspath(ns.glb), os.path.abspath(ns.out)])
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        post_stage(ns.out, os.path.join(root, 'godot', 'game', 'art', 'sprites') if ns.install else None)
