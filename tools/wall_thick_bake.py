#!/usr/bin/env python3
"""Bake the smooth modern store wall (thick box, grey cap) into game sprites.

Not a GLB prop: flat seamless textures on a Blender box (local /tmp/blender only, no third-party tools).
  python3 tools/wall_thick_bake.py --out /tmp/wall_bake [--blender /tmp/blender] [--install]

1. Python: seamless interior / exterior / cap / end textures -> art/src/wall/*.png
2. Blender (same ortho 45 deg camera + sun as tools/door_glb_bake.py): 128 x 32 x 128 voxel wall box
   (cap 16 voxel, 2 voxel overhang) and a 256-wide door-lintel cap, x4 raw renders, 4 facings.
3. Python: crop to game canvas, x squash 1/sqrt2, /4 -> wall_0..3 and door_cap_0 / door_cap_2 (+ anchors).
Facing 0 = store interior (north wall), 2 = exterior (south wall), 1 / 3 = ends.
Old VOX wall sprites: art/src/_archive/wall_vox_sprites/.  Texture sources: art/src/wall/.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX_DIR = ROOT / "godot" / "game" / "art" / "src" / "wall"
SPR_DIR = ROOT / "godot" / "game" / "art" / "sprites"

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False

# Voxel units (1 unit = 1 voxel = 0.5 game px)
WALL_W, WALL_D, WALL_H = 128.0, 32.0, 128.0
CAP_H = 16.0
CAP_OVERHANG = 2.0
DOOR_CAP_W = 256.0  # 2-tile lintel cap
TARGET_Z = 72
RES = 960


def setup_camera(res, ortho, target):
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o)
    cd = bpy.data.cameras.new("c")
    cd.type = "ORTHO"
    cd.ortho_scale = ortho
    cd.clip_start = 0.01
    cd.clip_end = 8000
    cam = bpy.data.objects.new("c", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    el = 45.0
    d = Vector((0, -math.cos(math.radians(el)), math.sin(math.radians(el))))
    cam.location = Vector(target) + d * 3000
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sc.collection.objects.link(sun)
    L = Vector((-0.25, -0.55, 0.80)).normalized()
    sun.rotation_euler = (-L).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = 1.7
    sun.data.angle = math.radians(8)
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.92, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    sc.world = w
    # EEVEE is enough for a flat-textured box and matches floor trials; same sun as the door.
    sc.render.engine = "BLENDER_EEVEE"
    if hasattr(sc, "eevee"):
        try:
            sc.eevee.taa_render_samples = 32
        except Exception:
            pass
    sc.render.film_transparent = True
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"


def _image_node(nt, path):
    n = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "sRGB"
    n.image = img
    n.interpolation = "Smart"
    n.extension = "REPEAT"
    return n


def make_material(name, tex_path, roughness=0.72, bump=0.04):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = roughness
    tex = _image_node(nt, tex_path)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if bump > 0:
        bump_n = nt.nodes.new("ShaderNodeBump")
        bump_n.inputs["Strength"].default_value = bump
        nt.links.new(tex.outputs["Color"], bump_n.inputs["Height"])
        nt.links.new(bump_n.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _uv_project_cube(obj, size):
    """Simple per-face UVs: U along the longer horizontal edge, V along Z for sides; top uses XY."""
    import bmesh
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_lay = bm.loops.layers.uv.new("UVMap") if not bm.loops.layers.uv else bm.loops.layers.uv.active
    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    zmin, zmax = min(zs), max(zs)
    xspan = (xmax - xmin) or 1.0
    yspan = (ymax - ymin) or 1.0
    zspan = (zmax - zmin) or 1.0
    for face in bm.faces:
        n = face.normal
        for loop in face.loops:
            p = loop.vert.co
            if abs(n.z) > 0.7:
                # top / bottom: 1 tile in X, depth in Y
                u = (p.x - xmin) / xspan
                v = (p.y - ymin) / yspan
            elif abs(n.y) > 0.7:
                # interior / exterior: 1 tile in X, V=0 at floor, V=1 at top of this mesh
                u = (p.x - xmin) / xspan
                v = (p.z - zmin) / zspan
            else:
                # ends: U along thickness, V along height
                u = (p.y - ymin) / yspan
                v = (p.z - zmin) / zspan
            loop[uv_lay].uv = (u, v)
    bm.to_mesh(mesh)
    bm.free()


def _parent_keep(obj, pivot):
    mw = obj.matrix_world.copy()
    obj.parent = pivot
    obj.matrix_parent_inverse = pivot.matrix_world.inverted()
    obj.matrix_world = mw


def add_box(name, size, location, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # cube is 1x1x1 centered; after scale, still centered. Shift so z starts at location.z - size.z/2
    _uv_project_cube(obj, size)
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    return obj


def build_wall(tex_dir):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    interior = make_material("interior", os.path.join(tex_dir, "interior.png"), 0.68, 0.05)
    exterior = make_material("exterior", os.path.join(tex_dir, "exterior.png"), 0.70, 0.03)
    cap_mat = make_material("cap", os.path.join(tex_dir, "cap.png"), 0.55, 0.06)
    end_mat = make_material("end", os.path.join(tex_dir, "end.png"), 0.62, 0.03)

    body_h = WALL_H - CAP_H
    # Body centered on XY origin, z from 0 to body_h
    body = add_box("Body", (WALL_W, WALL_D, body_h), (0, 0, body_h / 2), interior)
    # Assign materials by face: +Y interior, -Y exterior, ±X ends, Z unused (hidden by cap)
    _assign_body_materials(body, interior, exterior, end_mat)

    cap_size = (WALL_W + 2 * CAP_OVERHANG, WALL_D + 2 * CAP_OVERHANG, CAP_H)
    cap = add_box("Cap", cap_size, (0, 0, body_h + CAP_H / 2), cap_mat)

    pivot = bpy.data.objects.new("PIVOT", None)
    sc.collection.objects.link(pivot)
    _parent_keep(body, pivot)
    _parent_keep(cap, pivot)
    return pivot


def _assign_body_materials(obj, interior, exterior, end_mat):
    import bmesh
    mesh = obj.data
    mesh.materials.clear()
    mesh.materials.append(interior)
    mesh.materials.append(exterior)
    mesh.materials.append(end_mat)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for face in bm.faces:
        n = face.normal
        if n.y > 0.5:
            face.material_index = 0
        elif n.y < -0.5:
            face.material_index = 1
        else:
            face.material_index = 2
    bm.to_mesh(mesh)
    bm.free()


def build_door_cap(tex_dir):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    cap_mat = make_material("cap", os.path.join(tex_dir, "cap.png"), 0.55, 0.06)
    cap_size = (DOOR_CAP_W + 2 * CAP_OVERHANG, WALL_D + 2 * CAP_OVERHANG, CAP_H)
    # Sit the cap so its bottom is at z = WALL_H - CAP_H, matching the wall cap elevation.
    zc = (WALL_H - CAP_H) + CAP_H / 2
    cap = add_box("DoorCap", cap_size, (0, 0, zc), cap_mat)
    pivot = bpy.data.objects.new("PIVOT", None)
    sc.collection.objects.link(pivot)
    _parent_keep(cap, pivot)
    return pivot


def render_facings(pivot, out_dir, prefix, facings=(0, 1, 2, 3)):
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    for f in facings:
        # Same convention as the door: facing 0 shows interior (+Y) with yaw 180.
        pivot.rotation_euler = (0, 0, math.radians(180 + 90 * f))
        setup_camera(RES, 240 / 0.7071, (0, 0, TARGET_Z))
        path = os.path.join(out_dir, f"raw_{prefix}_{f}_x4.png")
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("WROTE", path)




# ------------------------------------------------------------------ python stage
import numpy as np  # noqa: E402  (not available inside Blender's stage; imported lazily there)

WALL_W, WALL_D, WALL_H = 128, 32, 128
CAP_H = 16
ANCH_ROW = 156
XSQUASH = 1 / math.sqrt(2)
FRONT = dict(w=64, h=80, ax=32, ay=72, fw=64, fh=16)
SIDE = dict(w=16, h=128, ax=8, ay=96, fw=16, fh=64)
DOORCAP = dict(w=128, h=80, ax=64, ay=72, fw=128, fh=16)

CREAM = np.array([233, 215, 193], dtype=np.float64)
CREAM_HI = np.array([243, 230, 208], dtype=np.float64)
SAGE = np.array([138, 168, 144], dtype=np.float64)
SAGE_DK = np.array([118, 148, 126], dtype=np.float64)
TERRA = np.array([192, 108, 74], dtype=np.float64)
CAP = np.array([156, 152, 146], dtype=np.float64)
EXT = np.array([196, 194, 188], dtype=np.float64)
EXT_DK = np.array([168, 166, 160], dtype=np.float64)
END = np.array([172, 168, 162], dtype=np.float64)


def _fine_noise(h, w, scale=8.0, amp=6.0, seed=1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    sh, sw = max(4, h // int(scale)), max(4, w // int(scale))
    small = rng.normal(0, 1, (sh, sw)).astype(np.float64)
    img = _img().fromarray((small * 32 + 128).clip(0, 255).astype(np.uint8), "L")
    img = img.resize((w, h), _img().Resampling.BICUBIC)
    n = (np.array(img, dtype=np.float64) - 128.0) / 32.0
    return n * amp


def _seamless_noise(h, w, scale=8.0, amp=6.0, seed=1) -> np.ndarray:
    """Tileable-ish noise: generate 2x and wrap-average the edges."""
    n = _fine_noise(h, w, scale, amp, seed)
    # Blend opposite edges so the texture repeats.
    band = max(4, w // 32)
    for i in range(band):
        t = (i + 0.5) / band
        s = t * t * (3 - 2 * t)
        n[:, i] = (1 - s) * n[:, i] + s * n[:, w - 1 - i]
        n[:, w - 1 - i] = n[:, i]
    # Do not wrap V (height is not tiled). Horizontal only.
    return n


def write_interior(path: Path, size=1024) -> None:
    """Elevation texture, V=0 at floor, V=1 at top of body (under the cap)."""
    # Body is 112 voxels; wainscot 32, terracotta 8, cream the rest.
    body = WALL_H - CAP_H  # 112
    green_v = 32 / body
    terra_v = 8 / body
    arr = np.zeros((size, size, 3), dtype=np.float64)
    n = _seamless_noise(size, size, 10, 5.5, seed=11)
    n2 = _seamless_noise(size, size, 3, 2.0, seed=17)
    for y in range(size):
        v = 1.0 - (y + 0.5) / size  # top of image = top of wall (V=1)
        if v < green_v:
            t = v / green_v
            col = SAGE_DK * (1 - t) + SAGE * t
        elif v < green_v + terra_v:
            col = TERRA.copy()
        else:
            t = (v - green_v - terra_v) / max(1e-6, 1 - green_v - terra_v)
            col = CREAM * (1 - 0.25 * t) + CREAM_HI * (0.25 * t)
        arr[y] = col
    arr += n[..., None] + n2[..., None]
    # Faint vertical panel grooves at 1/3 and 2/3 (not at the tile edge, so it seams).
    gw = max(2, size // 256)
    for frac in (1 / 3, 2 / 3):
        cx = int(frac * size)
        for x in range(cx - gw, cx + gw + 1):
            fall = 1 - abs(x - cx) / (gw + 0.5)
            arr[:, x] *= 1 - 0.07 * fall
    np.clip(arr, 0, 255, out=arr)
    _img().fromarray(arr.astype(np.uint8), "RGB").save(path)
    # seam check on U
    a = arr.astype(np.int16)
    diff = np.abs(a[:, 0] - a[:, -1]).max()
    print(f"interior U-seam max diff {diff} -> {path}")


def write_exterior(path: Path, size=1024) -> None:
    arr = np.zeros((size, size, 3), dtype=np.float64)
    n = _seamless_noise(size, size, 12, 4.0, seed=21)
    skirting = 10 / (WALL_H - CAP_H)
    for y in range(size):
        v = 1.0 - (y + 0.5) / size
        if v < skirting:
            arr[y] = EXT_DK
        else:
            arr[y] = EXT
    arr += n[..., None]
    np.clip(arr, 0, 255, out=arr)
    _img().fromarray(arr.astype(np.uint8), "RGB").save(path)
    print(f"exterior -> {path}")


def write_cap(path: Path, size=512) -> None:
    arr = np.zeros((size, size, 3), dtype=np.float64)
    arr[:] = CAP
    n = _seamless_noise(size, size, 6, 4.5, seed=31)
    arr += n[..., None]
    # Soft darker rim so the lid reads after lighting
    rim = 18
    for i in range(rim):
        t = 1 - (i + 0.5) / rim
        dark = 1 - 0.18 * t
        arr[i, :] *= dark
        arr[-1 - i, :] *= dark
        arr[:, i] *= dark
        arr[:, -1 - i] *= dark
    np.clip(arr, 0, 255, out=arr)
    _img().fromarray(arr.astype(np.uint8), "RGB").save(path)
    print(f"cap -> {path}")


def write_end(path: Path, size=512) -> None:
    """Thickness / end face: grey fill with a hint of cap at the top."""
    arr = np.zeros((size, size, 3), dtype=np.float64)
    n = _seamless_noise(size, size, 8, 3.5, seed=41)
    # This UV V is 0..1 over the BODY height only (ends are on the body mesh).
    # The cap is a separate mesh, so the end is just grey plaster.
    arr[:] = END
    arr += n[..., None]
    np.clip(arr, 0, 255, out=arr)
    _img().fromarray(arr.astype(np.uint8), "RGB").save(path)
    print(f"end -> {path}")



def _img():
    from PIL import Image
    return Image


def write_textures(tex_dir: Path) -> None:
    tex_dir.mkdir(parents=True, exist_ok=True)
    write_interior(tex_dir / "interior.png")
    write_exterior(tex_dir / "exterior.png")
    write_cap(tex_dir / "cap.png")
    write_end(tex_dir / "end.png")


def _resize_premul(im: _img().Image, size, resample, box=None) -> _img().Image:
    return im.convert("RGBa").resize(size, resample, box=box).convert("RGBA")


def post_facing(raw_path: Path, canvas: dict, dest: Path) -> _img().Image:
    im = _img().open(raw_path).convert("RGBA")
    c = RES / 2
    halfw = canvas["w"] * 4 / math.sqrt(0.5) / 2
    top = ANCH_ROW * 4 - canvas["ay"] * 4
    box = (c - halfw, top, c + halfw, top + canvas["h"] * 4)
    x4 = _resize_premul(im, (canvas["w"] * 4, canvas["h"] * 4), _img().Resampling.LANCZOS, box)
    g = _resize_premul(x4, (canvas["w"], canvas["h"]), _img().Resampling.BOX)
    dest.parent.mkdir(parents=True, exist_ok=True)
    g.save(dest)
    x4.save(dest.with_name(dest.stem + "_x4.png"))
    bb = im.getchannel("A").getbbox()
    print(f"{dest.name}: canvas {canvas['w']}x{canvas['h']} raw bbox={bb} crop={tuple(round(v) for v in box)}")
    return g



def post_all(out: Path, install: bool) -> dict:
    anchors = {}
    plan = [(f"wall_{f}", out / f"raw_wall_{f}_x4.png", FRONT if f in (0, 2) else SIDE) for f in range(4)]
    plan += [(f"door_cap_{f}", out / f"raw_doorcap_{f}_x4.png", DOORCAP) for f in (0, 2)]
    for name, raw, cv in plan:
        post_facing(raw, cv, out / f"{name}.png")
        anchors[name] = {"ax": float(cv["ax"]), "ay": float(cv["ay"]), "fw": float(cv["fw"]), "fh": float(cv["fh"]), "hires": True}
    (out / "wall_anchors.json").write_text(json.dumps(anchors, indent=2) + "\n")
    if install:
        import shutil
        for name in anchors:
            shutil.copy(out / f"{name}.png", SPR_DIR / f"{name}.png")
        ap = SPR_DIR / "anchors.json"
        a = json.loads(ap.read_text(encoding="utf-8"))
        a.update(anchors)
        ap.write_text(json.dumps(a, indent=2) + "\n", encoding="utf-8")
        print("installed to", SPR_DIR)
    return anchors


def main_blender() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :]
    tex_dir, work_dir = argv[0], argv[1]
    pivot = build_wall(tex_dir)
    render_facings(pivot, work_dir, "wall")
    pivot = build_door_cap(tex_dir)
    render_facings(pivot, work_dir, "doorcap", facings=(0, 2))
    print("RAW done")


if __name__ == "__main__":
    if IN_BLENDER:
        main_blender()
    else:
        ap = argparse.ArgumentParser()
        ap.add_argument("--out", required=True)
        ap.add_argument("--blender", default="/tmp/blender")
        ap.add_argument("--install", action="store_true")
        ap.add_argument("--post-only", action="store_true")
        ns = ap.parse_args()
        outp = Path(ns.out)
        outp.mkdir(parents=True, exist_ok=True)
        if not ns.post_only:
            write_textures(TEX_DIR)
            subprocess.check_call([ns.blender, "-b", "-P", os.path.abspath(__file__), "--", str(TEX_DIR), str(outp)])
        post_all(outp, ns.install)
