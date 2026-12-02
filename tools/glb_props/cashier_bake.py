"""Cashier GLB -> 4-facing game sprites, smooth (mesh as-is, no voxelize).
This is the default furniture path: render the GLB with flat materials.

Local Blender only:
  blender -b -P cashier_bake.py -- <glb> <out_dir>
Then:  python3 cashier_post.py <out_dir> register_glb

Units: 128 voxel = 64 px = 1 tile, 0.5 px / voxel.  Cashier is 2x1 tiles = 256 x 128 voxel footprint.
Rodin proportions (2.00 : 0.91 : 1.72) are not the design (2 : 1 : ~1.1), so: x,y uniform (x -> 256, so y -> 116.5),
z squashed to 140 voxel (x0.635).  Front = -Y (keypad / displays).  Facing k=0 front toward camera, k=1 east, 2 north, 3 west.
"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index('--')+1:]
GLB, OUT = os.path.abspath(args[0]), os.path.abspath(args[1])
os.makedirs(OUT, exist_ok=True)
sys.argv = [sys.argv[0], '--', 'noop']          # voxelize_prop parses argv at import; make it a no-op
import voxelize_prop as V

SRC_W, SRC_H = 2.0, 1.723                          # Rodin bbox width / height (glTF units); depth 0.91
KXY = 256 / SRC_W                                  # 128 voxel per unit (x and y)
HEIGHT = 140.0; KZ = HEIGHT / SRC_H                # z squash (0.635 of KXY)

def flatten_materials():
    """Keep each part's base colour; no metal, no specular, high roughness so lighting stays matte."""
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type != 'BSDF_PRINCIPLED':
                continue
            n.inputs['Metallic'].default_value = 0.0
            n.inputs['Roughness'].default_value = 0.85
            if 'Specular IOR Level' in n.inputs:
                n.inputs['Specular IOR Level'].default_value = 0.0
            elif 'Specular' in n.inputs:
                n.inputs['Specular'].default_value = 0.0

def render_all():
    for f in range(4):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        pivot = bpy.data.objects.new('PIVOT', None)
        sc.collection.objects.link(pivot)
        bpy.ops.import_scene.gltf(filepath=GLB)
        world = [o for o in sc.objects if o.name == 'WORLD'][0]
        world.parent = pivot
        world.scale = (KXY, KXY, KZ)
        flatten_materials()
        bpy.context.view_layer.update()
        pivot.rotation_euler = (0, 0, math.radians(90 * f))
        V.setup(960, 240 / 0.7071, target=(0, 0, 72))
        V.render(f'{OUT}/raw_cashier_f{f}_x4.png')
        print('rendered facing', f, 'smooth')

render_all()
