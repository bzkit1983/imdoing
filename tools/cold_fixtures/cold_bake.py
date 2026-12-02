"""Cold-chain fixture GLB -> raw x4 renders (smooth bake, NO s2b / voxelising / outlines).  Local Blender only:
   blender -b -P cold_bake.py -- <fixture> <glb> <out_dir>
fixture: shelf_frozen | shelf_ice | restock_frozen | restock_ice | box_frozen | box_ice   (see cold_layout.FIXTURES)

Layered fixtures (shelf_frozen, shelf_ice) write per facing f0..f3:
  base_f<f>.png         empty body (no glass door / lid)
  overlay_f<f>.png      glass door (frozen) or glass ice lid hood (ice), semi transparent, drawn above everything
  m_shelf_b<b>_<sku>_f<f>.png / m_goods_...   flat-colour masks used to cut the occluders (shelf nearer than the goods)
Static fixtures write base_f<f>.png only (boxes: facing 0 only).
Camera = the game projection (45 deg ortho; X squashed 1/sqrt2 afterwards in cold_compose.py).  Canvas 960 px wide (x4 game px);
ground point of the fixture origin = pixel row GY0 (960x1440, GY0 1200 for the tall cabinet, else 960x960, GY0 624).
"""
import bpy, sys, os, math, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cold_layout as L
FX, GLB, OUT = sys.argv[sys.argv.index('--')+1:][:3]
os.makedirs(OUT, exist_ok=True)
spec = L.FIXTURES[FX]; SRC = spec['src']; DST = spec['dst']
K = tuple(d / s for d, s in zip(DST, SRC))
TALL = FX == 'shelf_frozen'
RACK = FX.startswith('restock_')   # H=192 rack + boxes on top needs a taller canvas
RES = (960, 1440) if TALL else (960, 1200) if RACK else (960, 960); GY0 = 1200 if TALL else 840 if RACK else 624; ZT = (GY0 - RES[1] / 2) / 2.0
FACINGS = [0] if FX.startswith('box_') else [0, 1, 2, 3]
GOODS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'goods_dims.json')))
print('scale voxel/unit', K, 'canvas', RES, 'GY0', GY0, 'target z', ZT)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
world = [o for o in sc.objects if o.name.startswith('WORLD')][0]
pivot = bpy.data.objects.new('PIVOT', None); sc.collection.objects.link(pivot)
world.parent = pivot; world.scale = K
for o in [o for o in sc.objects if o.type == 'MESH' and any(o.name.startswith(h) for h in L.HIDE.get(FX, []))]:
    print('HIDE (removed at bake time):', o.name); bpy.data.objects.remove(o, do_unlink=True)
body = [o for o in sc.objects if o.type == 'MESH']

def setup(res, ortho_world=240 / 0.7071, el=45.0):
    for o in list(sc.objects):
        if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = ortho_world; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = 0.01; cd.clip_end = 8000
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    t = Vector((0, 0, ZT)); d = Vector((0, -math.cos(math.radians(el)), math.sin(math.radians(el))))
    cam.location = t + d * 3000; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(sun)
    Lv = Vector((-0.25, -0.55, 0.80)).normalized(); sun.rotation_euler = (-Lv).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy = 1.7; sun.data.angle = math.radians(8)
    w = bpy.data.worlds.new('w'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.92, 0.95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.5; sc.world = w
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
def render(path, samples=32, mask=False):
    sc.cycles.samples = samples; sc.cycles.use_denoising = not mask
    sc.cycles.filter_width = 0.01 if mask else 1.5
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

def mat_rgba(name, col, alpha=1.0, rough=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough
    b.inputs['Alpha'].default_value = alpha
    if alpha < 1 and hasattr(m, 'surface_render_method'): m.surface_render_method = 'BLENDED'
    return m
def mat_flat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = col; e.inputs['Strength'].default_value = 1.0
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
def box(name, cx, cy, z0, sx, sy, sz, m):
    bpy.ops.mesh.primitive_cube_add(location=(cx, cy, z0 + sz / 2)); o = bpy.context.object; o.name = name; o.scale = (sx / 2, sy / 2, sz / 2)
    o.data.materials.append(m); o.parent = pivot; return o

# ---------------- overlay geometry (glass door / ice lid) -- not part of the GLB
def build_overlay():
    objs = []
    glass = mat_rgba('glass', (0.78, 0.90, 1.0, 1), alpha=0.16, rough=0.05)
    frame = mat_rgba('frame', (0.90, 0.80, 0.62, 1), alpha=0.9, rough=0.35)
    grey = mat_rgba('handle', (0.45, 0.50, 0.52, 1), alpha=1.0, rough=0.4)
    if FX == 'shelf_frozen':
        yf = -58.5; zlo, zhi = 47.0, 275.0; xin = 95.0
        for sgn in (-1, 1):
            x0, x1 = (1.5, xin) if sgn > 0 else (-xin, -1.5)
            cx = (x0 + x1) / 2; w = x1 - x0
            objs.append(box(f'glass{sgn}', cx, yf, zlo, w, 1.2, zhi - zlo, glass))
            for nm, (fx, fz, fsx, fsz) in {'t': (cx, zhi - 2.5, w, 5), 'b': (cx, zlo, w, 5), 'l': (x0 + 2.0, zlo, 4, zhi - zlo), 'r': (x1 - 2.0, zlo, 4, zhi - zlo)}.items():
                objs.append(box(f'fr{sgn}{nm}', fx, yf, fz, fsx, 2.2, fsz, frame))
            objs.append(box(f'handle{sgn}', sgn * 9.0, yf - 2.2, 120.0, 2.5, 2.5, 70.0, grey))
    else:
        zr = 69.0; zt = 86.0; xo = 118.0; yo = 58.0; t = 1.0
        objs.append(box('lid_top', 0, 0, zt - t, 2 * xo, 2 * yo, t, glass))
        for nm, (cx, cy, sx, sy) in {'f': (0, -yo, 2 * xo, t), 'b': (0, yo, 2 * xo, t), 'l': (-xo, 0, t, 2 * yo), 'r': (xo, 0, t, 2 * yo)}.items():
            objs.append(box('lid_' + nm, cx, cy, zr, sx, sy, zt - zr, glass))
        objs.append(box('lid_mid', 0, 0, zt - 1.6, 3.0, 2 * yo, 3.2, frame))
        for sgn in (-1, 1): objs.append(box(f'lid_rim{sgn}', sgn * xo, 0, zr, 3.0, 2 * yo + 3, 2.0, frame))
    return objs

def hide(objs, v):
    for o in objs: o.hide_render = v

setup(RES)
# ---------------- base renders
overlay = build_overlay() if FX in ('shelf_frozen', 'shelf_ice') else []
hide(overlay, True)
ONLY_OVERLAY = bool(os.environ.get('ONLY_OVERLAY'))   # re-render just the overlays (fast)
if not ONLY_OVERLAY:
  for f in FACINGS:
    pivot.rotation_euler = (0, 0, math.radians(90 * f)); render(f'{OUT}/base_f{f}.png')
if overlay:
    # the fixture is a HOLDOUT while the overlay renders: it stays invisible but still hides the parts of the glass that are behind it
    # (otherwise the front doors would show through the solid back / side of the cabinet at facings 1-3)
    hide(overlay, False)
    for o in body: o.is_holdout = True
    for f in FACINGS:
        pivot.rotation_euler = (0, 0, math.radians(90 * f)); render(f'{OUT}/overlay_f{f}.png')
    for o in body: o.is_holdout = False
    hide(overlay, True)
if ONLY_OVERLAY: print('DONE overlay only', FX); sys.exit(0)
json.dump({'scale': K, 'canvas': RES, 'gy0': GY0, 'target_z': ZT, 'dst': DST}, open(f'{OUT}/bake.json', 'w'))

# ---------------- check-only: restock racks loaded with box_* (box GLB at 64x64x48), not shipped
BOXGLB = os.environ.get('LOADED_BOX_GLB')
if BOXGLB and FX in L.RESTOCK_BOARDS:
    before = set(sc.objects); bpy.ops.import_scene.gltf(filepath=BOXGLB); new = [o for o in sc.objects if o not in before]
    bmesh_ = [o for o in new if o.type == 'MESH']; bw = [o for o in new if o.name.startswith('WORLD')][0]
    bkey = 'box_frozen' if FX == 'restock_frozen' else 'box_ice'; bsrc, bdst = L.FIXTURES[bkey]['src'], L.FIXTURES[bkey]['dst']
    bk = tuple(d / s_ for d, s_ in zip(bdst, bsrc))
    cs = [c for o in bmesh_ for c in (o.matrix_world @ Vector(v) for v in o.bound_box)]
    cx, cy, zmin = (min(c.x for c in cs) + max(c.x for c in cs)) / 2, (min(c.y for c in cs) + max(c.y for c in cs)) / 2, min(c.z for c in cs)
    bw.parent = None; bw.location = (-cx * bk[0], -cy * bk[1], -zmin * bk[2]); bw.scale = bk
    # box meshes keep their glTF-space parenting under WORLD; one holder per slot gets a linked copy of the whole hierarchy
    holder = bpy.data.objects.new('BOXHOLDER', None); sc.collection.objects.link(holder); holder.parent = pivot
    bw.parent = holder
    spec_ = L.RESTOCK_BOARDS[FX]; slots_ = []
    for lvl, rows in enumerate(L.RESTOCK_BOX_ROWS[FX]):
        for r in rows:
            for x in L.RESTOCK_BOX_X: slots_.append((x, r, spec_['top_z'][lvl]))
    first = True
    for (x, y, z) in slots_:
        if first: holder.location = (x, y, z); first = False; continue
        h2 = bpy.data.objects.new('BH', None); sc.collection.objects.link(h2); h2.parent = pivot; h2.location = (x, y, z)
        w2 = bpy.data.objects.new('BW', None); sc.collection.objects.link(w2); w2.parent = h2; w2.location = bw.location; w2.scale = bk
        for o in bmesh_:
            c = o.copy(); sc.collection.objects.link(c); c.parent = w2; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
            c.matrix_local = o.matrix_local.copy()
    for f in FACINGS:
        pivot.rotation_euler = (0, 0, math.radians(90 * f)); render(f'{OUT}/loaded_f{f}.png')
    print('DONE loaded', FX, len(slots_), 'boxes'); sys.exit(0)

# ---------------- occluder masks: red = fixture, green = goods proxy (flat emission, 1 sample)
if FX in ('shelf_frozen', 'shelf_ice'):
    red = mat_flat('mr', (1, 0, 0, 1)); green = mat_flat('mg', (0, 1, 0, 1))
    for o in body:
        for i in range(len(o.data.materials)): o.data.materials[i] = red
    skus = L.FROZEN_SKUS if FX == 'shelf_frozen' else L.ICE_SKUS
    all_slots = L.slots(FX); zbs = L.zb(FX)
    for b in range(len(zbs)):
        for sku in skus:
            g = GOODS[sku]; w, d, h = g['dims_voxel']
            PAD = 3.0   # proxies slightly larger than the smooth goods so anti-aliased sprite edges never poke out of an occluder
            prox = [box(f'p_{sku}', x, y, zbs[b] - 1.0, w + PAD, d + PAD, h + PAD, green) for (bb, r, i, x, y) in all_slots if bb == b]
            for f in FACINGS:
                pivot.rotation_euler = (0, 0, math.radians(90 * f))
                hide(body, False); render(f'{OUT}/m_both_b{b}_{sku}_f{f}.png', 1, True)
                hide(body, True); render(f'{OUT}/m_goods_b{b}_{sku}_f{f}.png', 1, True)
            hide(body, False)
            for p in prox: bpy.data.objects.remove(p)
print('DONE', FX)
