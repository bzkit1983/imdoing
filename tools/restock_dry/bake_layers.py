# Smooth layered bake for restock_dry. Local Blender only (no glbkit, no s2b).
#   blender -b -P bake_layers.py -- <rack.glb> <carton.glb> <raw_out_dir>
# Hides the cream lid mesh (Recessed square field) so the top rail is open.
# Fits the rack to 256 x 256 x 144 (XY stretch, Z squash). Carton uniform-scaled to 64 voxel.
import bpy, sys, os, math, json
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]
RACK, CARTON, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
os.makedirs(OUT, exist_ok=True)

SRC_W, SRC_D, SRC_H = 2.0, 1.8, 1.65
KX, KY, KZ = 256.0 / SRC_W, 256.0 / SRC_D, 144.0 / SRC_H
CARTON_MAX = 2.042
CK = 64.0 / CARTON_MAX
ZB = [0.338 * KZ, 1.301 * KZ]
XS = [-70.0, 0.0, 70.0]
YS = {'front': -70.0, 'back': 70.0}
Y_CENTER = YS['front']
HIDE_NAMES = ('Recessed square field',)
FILL_ORDER = (
    (0, 'front', 0), (0, 'front', 1), (0, 'front', 2),
    (0, 'back', 0), (0, 'back', 1), (0, 'back', 2),
    (1, 'front', 0), (1, 'front', 1), (1, 'front', 2),
    (1, 'back', 0), (1, 'back', 1), (1, 'back', 2),
)

def flatten_shade_and_spec():
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            for p in o.data.polygons:
                p.use_smooth = False
            o.data.update()
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type != 'BSDF_PRINCIPLED':
                continue
            if 'Metallic' in n.inputs:
                n.inputs['Metallic'].default_value = 0.0
            if 'Specular IOR Level' in n.inputs:
                n.inputs['Specular IOR Level'].default_value = 0.0
            elif 'Specular' in n.inputs:
                n.inputs['Specular'].default_value = 0.0

def hide_lid():
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH' and any(s in o.name for s in HIDE_NAMES):
            o.hide_render = True
            o.hide_viewport = True
            o.hide_set(True)

def bbox_meshes(objs):
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx

def join_meshes(keep, name):
    meshes = [o for o in keep if o.type == 'MESH' and not o.hide_render]
    if len(meshes) <= 1:
        if meshes:
            meshes[0].name = name
        return meshes[0] if meshes else None
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    meshes[0].name = name
    return meshes[0]

def cam_color():
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'
    cd.ortho_scale = 240 / 0.7071; cd.clip_start = 0.01; cd.clip_end = 8000
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    t = Vector((0, 0, 72)); r = 3000; el = 45.0
    d = Vector((0.0, -math.cos(math.radians(el)), math.sin(math.radians(el))))
    cam.location = t + d * r
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN'))
    sc.collection.objects.link(sun)
    L = Vector((-0.25, -0.55, 0.80)).normalized()
    sun.rotation_euler = (-L).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy = 1.7; sun.data.angle = math.radians(8)
    w = bpy.data.worlds.new('w'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.92, 0.95, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.5
    sc.world = w
    try:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        sc.render.engine = 'BLENDER_EEVEE'
    sc.render.film_transparent = True
    sc.render.resolution_x = 960; sc.render.resolution_y = 960
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'
    if hasattr(sc, 'eevee'):
        ev = sc.eevee
        for attr, val in (('taa_render_samples', 16), ('use_gtao', True), ('use_shadows', True)):
            if hasattr(ev, attr):
                setattr(ev, attr, val)

def cam_depth():
    cam_color()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    sc.cycles.device = 'CPU'
    if hasattr(sc.cycles, 'pixel_filter_type'):
        sc.cycles.pixel_filter_type = 'BOX'
    if hasattr(sc.cycles, 'filter_width'):
        sc.cycles.filter_width = 0.01
    m = bpy.data.materials.new('dz'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    cd = nt.nodes.new('ShaderNodeCameraData')
    cx = nt.nodes.new('ShaderNodeCombineXYZ')
    em = nt.nodes.new('ShaderNodeEmission')
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(cd.outputs['View Z Depth'], cx.inputs['X'])
    nt.links.new(cx.outputs[0], em.inputs['Color'])
    nt.links.new(em.outputs[0], o.inputs['Surface'])
    bpy.context.view_layer.material_override = m
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'OPEN_EXR'
    sc.render.image_settings.color_depth = '32'

def render_png(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('WROTE', path, flush=True)

def render_depth(path):
    import numpy as np
    exr = path + '.exr'
    sc = bpy.context.scene
    sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(exr)
    a = np.empty(960 * 960 * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(960, 960, 4)[::-1]
    np.save(path + '_depth.npy', np.stack([a[..., 0], a[..., 3]], -1))
    os.remove(exr)
    bpy.data.images.remove(im)
    print('WROTE', path + '_depth.npy', flush=True)

def import_rack(pivot):
    sc = bpy.context.scene
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=RACK)
    new = [o for o in sc.objects if o not in before]
    world = next((o for o in new if o.name == 'WORLD'), None)
    if world is None:
        world = next((o for o in new if o.type == 'EMPTY' and o.parent is None), None)
    if world is None:
        world = bpy.data.objects.new('WORLD', None); sc.collection.objects.link(world)
        for o in new:
            if o.parent is None:
                o.parent = world
    world.parent = pivot
    world.scale = (KX, KY, KZ)
    hide_lid()
    flatten_shade_and_spec()
    return world

def import_carton_joined():
    sc = bpy.context.scene
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=CARTON)
    new = [o for o in sc.objects if o not in before]
    root = next((o for o in new if o.name == 'WORLD'), None)
    if root is None:
        root = next((o for o in new if o.type == 'EMPTY' and o.parent is None), None)
    if root is None:
        root = bpy.data.objects.new('CARTON_WORLD', None); sc.collection.objects.link(root)
        for o in new:
            if o.parent is None:
                o.parent = root
    flatten_shade_and_spec()
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == 'MESH']
    root.scale = (CK, CK, CK)
    bpy.context.view_layer.update()
    mn, mx = bbox_meshes(meshes)
    root.location = (-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)
    bpy.context.view_layer.update()
    joined = join_meshes(meshes, 'carton_mesh')
    root.hide_render = True
    root.hide_viewport = True
    if joined:
        joined.hide_render = True
        joined.hide_viewport = True
    return root, joined

def carton_data(tmpl):
    if tmpl.children:
        return tmpl.children[0].data
    return None

def is_carton_obj(o, tmpl):
    data = carton_data(tmpl)
    if data is not None and o.type == 'MESH' and o.data == data:
        return True
    return 'carton_mesh' in o.name or o.name.startswith('CARTON')

def instance_carton(pivot, x, y, z, template_root):
    sc = bpy.context.scene
    inst = template_root.copy()
    sc.collection.objects.link(inst)
    for ch in template_root.children:
        c2 = ch.copy()
        if ch.data:
            c2.data = ch.data
        sc.collection.objects.link(c2)
        c2.parent = inst
        c2.hide_render = False
        c2.hide_viewport = False
        c2.hide_set(False)
    inst.parent = pivot
    inst.hide_render = False
    inst.hide_viewport = False
    inst.hide_set(False)
    inst.location = (x, y, z)
    return inst

def add_cartons(pivot, template, boards, n_fill=12):
    placed = 0
    insts = []
    for board, row, slot in FILL_ORDER:
        if placed >= n_fill:
            break
        if board in boards:
            insts.append(instance_carton(pivot, XS[slot], YS[row], ZB[board], template))
        placed += 1
    return insts

def set_rack_vis(sc, tmpl, vis):
    for o in sc.objects:
        if o.type != 'MESH':
            continue
        if is_carton_obj(o, tmpl):
            continue
        o.hide_render = not vis

def drop(inst):
    for ch in list(inst.children):
        bpy.data.objects.remove(ch, do_unlink=True)
    bpy.data.objects.remove(inst, do_unlink=True)

def scene(facing):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    pivot = bpy.data.objects.new('PIVOT', None)
    sc.collection.objects.link(pivot)
    pivot.rotation_euler = (0, 0, math.radians(90 * facing))
    return sc, pivot

def run_facing(f):
    sc, pivot = scene(f)
    import_rack(pivot)
    tmpl, _joined = import_carton_joined()
    cam_color(); render_png('%s/f%d_base.png' % (OUT, f))
    cam_depth(); render_depth('%s/f%d_d_rack' % (OUT, f))
    bpy.context.view_layer.material_override = None

    set_rack_vis(sc, tmpl, False)
    inst = instance_carton(pivot, 0.0, Y_CENTER, 0.0, tmpl)
    cam_color(); render_png('%s/f%d_spr_carton.png' % (OUT, f))
    drop(inst)
    set_rack_vis(sc, tmpl, True)

    for b in (0, 1):
        insts = []
        for board, row, slot in FILL_ORDER:
            if board != b:
                continue
            insts.append(instance_carton(pivot, XS[slot], YS[row], ZB[board], tmpl))
        set_rack_vis(sc, tmpl, False)
        cam_depth(); render_depth('%s/f%d_d_board%d' % (OUT, f, b))
        bpy.context.view_layer.material_override = None
        for inst in insts:
            drop(inst)
        set_rack_vis(sc, tmpl, True)

    cam_color(); render_png('%s/f%d_ref_n0.png' % (OUT, f))
    add_cartons(pivot, tmpl, (0, 1), 12)
    cam_color(); render_png('%s/f%d_ref_n12.png' % (OUT, f))
    print('facing', f, 'done', flush=True)

for f in range(4):
    run_facing(f)

params = {
    'schema': 1,
    'envelope_voxels': [256, 256, 144],
    'rack_scale': [KX, KY, KZ],
    'carton_scale_uniform': CK,
    'carton_target': 64,
    'z_board_top': ZB,
    'xs': XS,
    'ys': YS,
    'y_center': Y_CENTER,
    'fill_order': [{'n': i + 1, 'board': b, 'row': r, 'slot': s} for i, (b, r, s) in enumerate(FILL_ORDER)],
    'lid_hidden': list(HIDE_NAMES),
    'height_squash': KZ / KX,
    'depth_stretch': KY / KX,
}
json.dump(params, open(OUT + '/params.json', 'w'), indent=2)
print('ALL DONE', OUT, flush=True)
