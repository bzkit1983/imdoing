#!/usr/bin/env python3
"""Bake the Rodin store-entrance door GLB into game sprites (smooth, no voxelize).

Local Blender only (no third-party services, not the glbkit rig path: static prop).
  python3 tools/door_glb_bake.py --glb godot/game/art/src/glb/door_glb.glb --out /tmp/door_bake \
      [--blender /tmp/blender] [--install]

Pipeline (default look for all furniture since PR #222 review: smooth GLB, flat GLB materials, NO voxel/s2b cubes):
 1. Blender: scale the GLB into a 256 x 20 x 128 voxel-unit envelope (design ratio 2 : 0.15 : 1; x/y/z scaled
    separately, so height and depth are squashed vs. Rodin's near-square 3.2 x 0.41 x 3.06 model), render the
    GLB meshes directly (ortho camera, 45 deg, same sun as the shelf bakes), 4 facings, x4 raw renders.
    Open states: the separate "West |" / "East |" leaf meshes slide apart (West -x, East +x) and are clipped at the
    jamb's inner face (they slide into the wall pocket, like a real automatic sliding door).
 2. Python/PIL: crop to the game canvas, x squash 1/sqrt2, area-average /4 (premultiplied alpha)
    ->  0.5 px per unit (128 units = 64 px = 1 tile), write sprites + anchors.

Sprite ids: `door` = closed, `door_o1` / `door_o2` / `door_o3` = 1/3, 2/3, fully open. Each has facings 0..3.
Facing 0 = the camera (south) sees the store INTERIOR face = GLB +Y ("back", small indicator plate).
Facing 2 = exterior face (GLB -Y, presence detector). 1 / 3 = sides.
"""
import sys, os, math, json, subprocess, argparse

ENV = (256, 20, 128)          # envelope W x D x H (units; 0.5 px per unit in game)
TARGET_Z = 72                 # world z at the image centre (shelf bake convention)
RES = 960                     # raw render, x4 game px
ANCH_ROW = 156                # game-canvas row of world (0,0,0) in the 240 px full frame
FRONT_CANVAS = dict(w=128, h=74, ax=64, ay=69, fw=128, fh=10)   # 64 px tall wall + 10 px depth footprint
SIDE_CANVAS = dict(w=10, h=192, ax=5, ay=128, fw=10, fh=128)
OPEN_STEPS = (0.0, 1 / 3, 2 / 3, 1.0)       # closed + 3 sliding frames
OPEN_KEEP = 5.0               # units of leading stile left visible at the jamb when fully open
IDS = ('door', 'door_o1', 'door_o2', 'door_o3')

try:
    import bpy
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False


# ------------------------------------------------------------------ blender stage
def build(glb, t):
    """Fresh scene with the scaled door; leaves slid by fraction t of their travel. Returns pivot."""
    import bmesh
    from mathutils import Vector, Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    sc = bpy.context.scene
    world = [o for o in sc.objects if o.name == 'WORLD'][0]
    meshes = [o for o in sc.objects if o.type == 'MESH']
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    sx, sy, sz = ENV[0] / (mx.x - mn.x), ENV[1] / (mx.y - mn.y), ENV[2] / (mx.z - mn.z)
    world.scale = (sx, sy, sz)
    world.location = (-(mn.x + mx.x) / 2 * sx, -(mn.y + mx.y) / 2 * sy, -mn.z * sz)
    bpy.context.view_layer.update()
    pivot = bpy.data.objects.new('PIVOT', None); sc.collection.objects.link(pivot)
    world.parent = pivot
    west = [o for o in meshes if o.name.startswith('West |')]
    east = [o for o in meshes if o.name.startswith('East |')]
    assert west and east, 'leaf meshes not found'
    # leaf travel = leaf width = outer x of the leaves (= jamb inner face)
    inner = max(abs((o.matrix_world @ v.co).x) for o in west + east for v in o.data.vertices)
    jamb = min(abs((o.matrix_world @ v.co).x) for o in meshes if 'jamb' in o.name for v in o.data.vertices)
    clip = max(inner, jamb) + 0.5          # jamb inner face (+0.5 so no 1-unit gap shows)
    shift = t * (inner - OPEN_KEEP)
    for objs, sgn in ((west, -1), (east, 1)):
        for o in objs:
            mw = o.matrix_world.copy()
            o.parent = pivot; o.matrix_parent_inverse = Matrix.Identity(4)
            me = o.data; me.transform(mw); o.matrix_world = Matrix.Identity(4)
            if shift > 0:
                me.transform(Matrix.Translation((sgn * shift, 0, 0)))
                bm = bmesh.new(); bm.from_mesh(me)
                # clip what slid past the jamb inner face (hidden inside the wall pocket)
                geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(sgn * clip, 0, 0), plane_no=(sgn, 0, 0), clear_outer=True)
                bm.to_mesh(me); bm.free()
    print(f'BUILD t={t:.2f} scale=({sx:.3f},{sy:.3f},{sz:.3f}) leaf_inner={inner:.2f} jamb_face={jamb:.2f} shift={shift:.2f}')
    return pivot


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
    os.makedirs(out, exist_ok=True)
    sc = None
    for sid, t in zip(IDS, OPEN_STEPS):
        pivot = build(glb, t)
        sc = bpy.context.scene
        for f in range(4):
            # facing 0 shows the interior (+Y) face -> base yaw 180
            pivot.rotation_euler = (0, 0, math.radians(180 + 90 * f))
            setup_camera(RES, 240 / 0.7071, (0, 0, TARGET_Z))
            sc.render.filepath = os.path.join(out, f'raw_{sid}_{f}_x4.png'); bpy.ops.render.render(write_still=True)
    print('RAW done')


# ------------------------------------------------------------------ python stage
def _resize_premul(im, size, resample, box=None):
    return im.convert('RGBa').resize(size, resample, box=box).convert('RGBA')


def post_stage(out, install_dir=None):
    from PIL import Image
    anchors = {}
    for sid in IDS:
        for f in range(4):
            cv = FRONT_CANVAS if f in (0, 2) else SIDE_CANVAS
            im = Image.open(os.path.join(out, f'raw_{sid}_{f}_x4.png')).convert('RGBA')
            c = RES / 2
            halfw = cv['w'] * 4 / math.sqrt(0.5) / 2          # raw px that become w*4 after the 1/sqrt2 x squash
            top = ANCH_ROW * 4 - cv['ay'] * 4
            box = (c - halfw, top, c + halfw, top + cv['h'] * 4)
            x4 = _resize_premul(im, (cv['w'] * 4, cv['h'] * 4), Image.LANCZOS, box)
            g = _resize_premul(x4, (cv['w'], cv['h']), Image.BOX)
            name = f'{sid}_{f}'
            g.save(os.path.join(out, f'{name}.png')); x4.save(os.path.join(out, f'{name}_x4.png'))
            bb = im.getchannel('A').getbbox()
            if sid == 'door' or sid == 'door_o3':
                print(f'{name}: canvas {cv["w"]}x{cv["h"]} content bbox(raw)={bb} crop box={tuple(round(v) for v in box)}')
            anchors[name] = {'ax': float(cv['ax']), 'ay': float(cv['ay']), 'fw': float(cv['fw']), 'fh': float(cv['fh']), 'hires': True}
    json.dump(anchors, open(os.path.join(out, 'door_anchors.json'), 'w'), indent=2)
    if install_dir:
        for name in anchors:
            import shutil; shutil.copy(os.path.join(out, f'{name}.png'), os.path.join(install_dir, f'{name}.png'))
        ap = os.path.join(install_dir, 'anchors.json')
        a = json.load(open(ap)); a.update(anchors)
        with open(ap, 'w') as fh:
            json.dump(a, fh, indent=2); fh.write('\n')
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
