#!/usr/bin/env python3
"""Blender 5.2 headless: bake a character GLB to sprites.

Part-based (named meshes parented to empties) or skinned (Mixamo armature +
embedded clips / authored poses on the same bones).

Run:
  blender -b -P tools/glbkit/blender_bake.py -- --glb PATH --out DIR --id alan_glb [options]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

# Blender inserts this script's path in a way that may not include tools/.
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
if str(_HERE.parent) not in sys.path:
    sys.path.insert(0, str(_HERE.parent))

import constants as C  # noqa: E402
import parts as P  # noqa: E402

import bpy
import bmesh
from mathutils import Matrix, Vector, Euler


def _argv():
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1 :]
    return sys.argv[1:]


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="GLB sprite bake (Blender headless)")
    ap.add_argument("--glb", required=True)
    ap.add_argument("--out", required=True, help="Directory for raw (uncropped) frames or final out")
    ap.add_argument("--id", default="alan_glb")
    ap.add_argument("--style", default=C.DEFAULT_STYLE, choices=C.STYLES)
    ap.add_argument("--height", type=float, default=C.ALAN_GRID_H, help="Target texel height (Alan=117)")
    ap.add_argument("--only", default="", help="Comma anim list, empty=all")
    ap.add_argument("--facings", default="", help="Comma k list, empty=all 0..15")
    ap.add_argument("--ss", type=int, default=C.SUPERSAMPLE)
    ap.add_argument("--engine", default="EEVEE", choices=("EEVEE", "CYCLES"))
    ap.add_argument(
        "--yaw-sign",
        default="",
        help="Z-yaw sign: -1 (default / alan_glb convention) or +1 (face movement; player_glb). "
             "Empty = look up constants.YAW_SIGN_BY_ID for --id.",
    )
    return ap.parse_args(argv if argv is not None else _argv())


def _mesh_world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs, ys, zs = zip(*[(p.x, p.y, p.z) for p in pts])
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def _union_bbox(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        a, b = _mesh_world_bbox(o)
        for i in range(3):
            mn[i] = min(mn[i], a[i])
            mx[i] = max(mx[i], b[i])
    return mn, mx


def _clear_parent_keep(obj):
    mw = obj.matrix_world.copy()
    obj.parent = None
    obj.matrix_world = mw


def _apply_scale_to_meshes(meshes, scale, z_lift=0.0):
    """Scale vertex coords about origin and optional Z lift (feet to 0)."""
    S = Matrix.Scale(scale, 4)
    T = Matrix.Translation((0.0, 0.0, z_lift * scale if scale else z_lift))
    # We scale first then lift in world units after scale: z_lift is pre-scale.
    # Actually: (p + (0,0,z_lift)) * scale
    for o in meshes:
        _clear_parent_keep(o)
        mesh = o.data
        for v in mesh.vertices:
            v.co = S @ (v.co + Vector((0.0, 0.0, z_lift)))
        mesh.update()
        o.location = (0.0, 0.0, 0.0)
        o.rotation_euler = (0.0, 0.0, 0.0)
        o.scale = (1.0, 1.0, 1.0)


def _flatten_materials():
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        for n in mat.node_tree.nodes:
            if n.type != "BSDF_PRINCIPLED":
                continue
            for key, val in (
                ("Metallic", 0.0),
                ("Roughness", 0.92),
                ("Specular IOR Level", 0.0),
                ("Coat Weight", 0.0),
                ("Sheen Weight", 0.0),
                ("Emission Strength", 0.0),
            ):
                if key in n.inputs:
                    n.inputs[key].default_value = val


def _setup_world_and_light(style: str):
    scene = bpy.context.scene
    # Remove default lights/cameras
    for o in list(bpy.data.objects):
        if o.type in {"LIGHT", "CAMERA"}:
            bpy.data.objects.remove(o, do_unlink=True)

    world = bpy.data.worlds.new("BakeWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Voxel-like: ambient ~0.35, sun ~0.5 after 1.12 boost. Tuned per style.
    if style == "flat":
        bg.inputs["Color"].default_value = (0.72, 0.72, 0.70, 1)
        bg.inputs["Strength"].default_value = 0.85
        sun_energy = 1.4
        use_ao = False
    elif style == "ao":
        bg.inputs["Color"].default_value = (0.62, 0.62, 0.60, 1)
        bg.inputs["Strength"].default_value = 0.55
        sun_energy = 2.6
        use_ao = True
    else:  # soft — flatter, more even fill, closer to the voxel bake
        bg.inputs["Color"].default_value = (0.74, 0.74, 0.72, 1)
        bg.inputs["Strength"].default_value = 0.82
        sun_energy = 1.25
        use_ao = False

    sun = bpy.data.objects.new("KeyLight", bpy.data.lights.new("KeyLight", "SUN"))
    scene.collection.objects.link(sun)
    L = Vector(C.norm3(C.LIGHT))
    # Sun direction is -forward of the sun object; we want illumination along L,
    # so the sun looks toward -L.
    sun.rotation_euler = Vector(-L).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = sun_energy
    sun.data.angle = math.radians(22.0 if style == "soft" else (8.0 if style != "flat" else 25.0))
    sun.data.color = (1.0, 0.98, 0.94)

    if style == "soft":
        fill = bpy.data.objects.new("FillLight", bpy.data.lights.new("FillLight", "SUN"))
        scene.collection.objects.link(fill)
        # Camera-side fill, very dim, to flatten the 3D shading toward voxel sprites.
        fill.rotation_euler = Vector((0.0, 1.0, 0.4)).normalized().to_track_quat("-Z", "Y").to_euler()
        fill.data.energy = 0.45
        fill.data.angle = math.radians(40.0)
        fill.data.color = (0.95, 0.96, 1.0)

    eevee = getattr(scene, "eevee", None)
    if eevee is not None and use_ao:
        for attr, val in (
            ("use_gtao", True),
            ("gtao_distance", 0.8),
            ("gtao_quality", 0.6),
            ("gtao_factor", 0.55),
        ):
            if hasattr(eevee, attr):
                setattr(eevee, attr, val)
    elif eevee is not None and hasattr(eevee, "use_gtao"):
        eevee.use_gtao = False
    return use_ao


def _setup_camera(ss: int):
    """Fixed 45° ortho camera, matching voxel texel height and feet at (CANVAS_R, CANVAS_TOP).

    Blender's glTF import puts this character's face toward -Y, so the camera sits in
    the -Y +Z quadrant (front-above). ortho_scale = CANVAS_H/sqrt(2) cancels 45° foreshortening
    so a 117-unit-tall character is ~117 px plus depth (same idea as v = y - z).
    """
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("BakeCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = float(C.CANVAS_H) / math.sqrt(2.0)
    cam_data.clip_start = 0.1
    cam_data.clip_end = 2000.0
    # Empirically: looking at the feet, shift so soles land on canvas y = CANVAS_TOP (185).
    cam_data.shift_x = 0.0
    cam_data.shift_y = 0.103
    cam = bpy.data.objects.new("BakeCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    # Front-above; distance only needs to clear the clip volume (ortho).
    cam.location = Vector((0.0, -220.0, 220.0))
    direction = (Vector((0.0, 0.0, 0.0)) - cam.location).normalized()
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    scene.render.resolution_x = C.CANVAS_W * ss
    scene.render.resolution_y = C.CANVAS_H * ss
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.filter_size = 1.5
    if hasattr(scene, "view_settings"):
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = 0.0
        scene.view_settings.gamma = 1.0
    return cam



def _mean_pts(pts):
    n = len(pts) or 1
    return Vector((sum(p.x for p in pts) / n, sum(p.y for p in pts) / n, sum(p.z for p in pts) / n))


def _world_verts(obj):
    mw = obj.matrix_world
    return [mw @ v.co for v in obj.data.vertices]


def _make_empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 1.5
    e.empty_display_type = "ARROWS"
    bpy.context.scene.collection.objects.link(e)
    if parent is not None:
        e.parent = parent
        e.location = parent.matrix_world.inverted() @ loc
    else:
        e.location = loc.copy()
    e.rotation_euler = (0.0, 0.0, 0.0)
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
    return e


def _parent_keep(child, parent, parent_world=None):
    """Keep the child's current world verts/transform after parenting.

    Snapshot parent_world *before* any other parent operations in the same
    loop: assigning a sibling mesh as a child can dirty the subtree and make
    parent.matrix_world read back as identity.
    """
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    pw = parent_world.copy() if parent_world is not None else parent.matrix_world.copy()
    child.parent = parent
    # mw = pw @ inv @ local  →  inv = pw.inv @ mw @ local.inv
    # After scale-apply, local is identity and verts are in world space.
    child.location = (0.0, 0.0, 0.0)
    child.rotation_mode = "QUATERNION"
    child.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
    child.scale = (1.0, 1.0, 1.0)
    child.matrix_parent_inverse = pw.inverted() @ mw


def _hair_xz_scale(meshes, factor: float):
    """Shrink only the hair volume in X/Y about its centre; stand height unchanged."""
    if factor >= 0.999:
        return
    hairs = [o for o in meshes if "hair" in o.name.lower()]
    if not hairs:
        return
    pts = []
    for o in hairs:
        pts.extend(_world_verts(o))
    c = _mean_pts(pts)
    for o in hairs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            w.x = c.x + (w.x - c.x) * factor
            w.y = c.y + (w.y - c.y) * factor
            v.co = o.matrix_world.inverted() @ w
        o.data.update()


def _bisect_keep(obj, plane_co, plane_no, keep_positive: bool, new_name: str):
    """Duplicate obj, bisect on a world plane, keep one half and cap the cut."""
    dup = obj.copy()
    dup.data = obj.data.copy()
    dup.name = new_name
    bpy.context.scene.collection.objects.link(dup)
    # Local-space plane (mesh data is in identity world after scale apply).
    mw = dup.matrix_world
    inv = mw.inverted()
    co = inv @ plane_co
    no = (inv.to_3x3() @ plane_no).normalized()
    bm = bmesh.new()
    bm.from_mesh(dup.data)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    ret = bmesh.ops.bisect_plane(
        bm,
        geom=geom,
        dist=0.02,
        plane_co=co,
        plane_no=no,
        clear_inner=keep_positive,
        clear_outer=not keep_positive,
    )
    cut_edges = [e for e in ret.get("geom_cut", []) if isinstance(e, bmesh.types.BMEdge)]
    if cut_edges:
        try:
            bmesh.ops.edgeloop_fill(bm, edges=cut_edges)
        except Exception:
            bmesh.ops.holes_fill(bm, edges=cut_edges, sides=0)
    bm.to_mesh(dup.data)
    bm.free()
    dup.data.update()
    return dup


def split_trousers(meshes):
    """Split each 'trouser leg' into thigh + shin capped at the knee so the joint stays closed."""
    out = []
    removed = []
    for o in meshes:
        n = o.name.lower()
        if "trouser leg" not in n:
            out.append(o)
            continue
        side = "L" if n.startswith("l") else "R"
        pts = _world_verts(o)
        # Knee at mid-shin height of this low-poly leg (rings at ~5.5/10.5 and ~30/38).
        zmin = min(p.z for p in pts)
        zmax = max(p.z for p in pts)
        knee_z = zmin + 0.45 * (zmax - zmin)
        # Horizontal position: interpolate mid of the two mid-height clusters.
        lo = [p for p in pts if p.z < knee_z]
        hi = [p for p in pts if p.z >= knee_z]
        mid_lo = _mean_pts(lo) if lo else _mean_pts(pts)
        mid_hi = _mean_pts(hi) if hi else _mean_pts(pts)
        t = (knee_z - mid_lo.z) / ((mid_hi.z - mid_lo.z) or 1.0)
        knee = mid_lo.lerp(mid_hi, t)
        knee.z = knee_z
        plane_co = Vector((knee.x, knee.y, knee_z))
        plane_no = Vector((0.0, 0.0, 1.0))
        thigh = _bisect_keep(o, plane_co, plane_no, keep_positive=True, new_name=f"{side} | trouser thigh")
        shin = _bisect_keep(o, plane_co, plane_no, keep_positive=False, new_name=f"{side} | trouser shin")
        # Hide / remove the unsplit original so it is not rendered twice.
        o.hide_render = True
        o.hide_viewport = True
        bpy.data.objects.remove(o, do_unlink=True)
        removed.append(o)
        out.extend([thigh, shin])
        print(f"SPLIT {side} trouser at knee z={knee_z:.2f} xy=({knee.x:.2f},{knee.y:.2f})", flush=True)
    return out


def _make_hold_prop():
    """A small cream carton used by restock / walk_carry / deliver."""
    mesh = bpy.data.meshes.new("HoldBoxMesh")
    # 10 × 7 × 8 texel carton
    sx, sy, sz = 5.0, 3.5, 4.0
    verts = [
        Vector((x, y, z))
        for z in (-sz, sz)
        for y in (-sy, sy)
        for x in (-sx, sx)
    ]
    # correct cube corner order
    verts = [
        Vector((-sx, -sy, -sz)), Vector((sx, -sy, -sz)),
        Vector((sx, sy, -sz)), Vector((-sx, sy, -sz)),
        Vector((-sx, -sy, sz)), Vector((sx, -sy, sz)),
        Vector((sx, sy, sz)), Vector((-sx, sy, sz)),
    ]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("HoldBox", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mat = bpy.data.materials.new("HoldBoxMat")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (0.92, 0.90, 0.84, 1)
            if "Metallic" in n.inputs:
                n.inputs["Metallic"].default_value = 0.0
            if "Roughness" in n.inputs:
                n.inputs["Roughness"].default_value = 0.95
            if "Specular IOR Level" in n.inputs:
                n.inputs["Specular IOR Level"].default_value = 0.0
    obj.data.materials.append(mat)
    obj.hide_render = True
    obj.hide_viewport = True
    return obj


def build_rig(meshes):
    """Empty hierarchy with shoulder, elbow, hip, knee, ankle pivots.

    root → body (lean) → head
         → upper_l → lower_l
         → upper_r → lower_r
    root → thigh_l → shin_l   (foot mesh is parented to shin)
         → thigh_r → shin_r
    """
    groups = {g: [] for g in P.FINE_GROUPS}
    for o in meshes:
        if o.hide_render:
            continue
        groups.setdefault(P.classify_fine(o.name), []).append(o)

    def mid_of(objs, fallback):
        if not objs:
            return Vector(fallback)
        mn, mx = _union_bbox(objs)
        return (mn + mx) * 0.5

    def zone_mean(objs, pred, fallback):
        pts = []
        for o in objs:
            pts.extend([p for p in _world_verts(o) if pred(p)])
        return _mean_pts(pts) if pts else Vector(fallback)

    # Shoulders: inner-top of the short sleeve (armhole), not the sleeve centre
    # (a centre pivot opens a gap at the vest).
    def shoulder_of(upper, sign):
        sleeve = [o for o in upper if "sleeve" in o.name.lower() and "cuff" not in o.name.lower()]
        src = sleeve or upper
        pts = []
        for o in src:
            pts.extend(_world_verts(o))
        if not pts:
            return Vector((sign * 11.5, 0.0, 71.2))
        zmax = max(p.z for p in pts)
        top = [p for p in pts if p.z >= zmax - 3.0]
        # Inner edge (smallest |x|) at the top ring, Y/Z averaged.
        inner_x = min(top, key=lambda p: abs(p.x)).x
        return Vector((inner_x, sum(p.y for p in top) / len(top), sum(p.z for p in top) / len(top)))

    def elbow_of(upper, lower, sign):
        # Mid of sleeve bottom and forearm top (they already overlap; the cuff covers the hinge).
        def band(objs, lo_frac, hi_frac, axis_lo=True):
            pts = []
            for o in objs:
                pts.extend(_world_verts(o))
            if not pts:
                return []
            zs = [p.z for p in pts]
            lo, hi = min(zs), max(zs)
            span = (hi - lo) or 1.0
            a, b = lo + lo_frac * span, lo + hi_frac * span
            return [p for p in pts if a <= p.z <= b]
        bot = band(upper, 0.0, 0.3)
        top = band(lower, 0.7, 1.0)
        if bot and top:
            return (_mean_pts(bot) + _mean_pts(top)) * 0.5
        return Vector((sign * 19.6, 0.0, 54.7))

    def hip_of(thigh, sign):
        pts = []
        for o in thigh:
            pts.extend(_world_verts(o))
        if not pts:
            return Vector((sign * 7.9, 0.0, 38.4))
        zmax = max(p.z for p in pts)
        top = [p for p in pts if p.z >= zmax - 2.0]
        return _mean_pts(top)

    def knee_of(thigh, shin, sign):
        # Both caps live on the cut plane; use the shin cap (highest shin verts).
        pts = []
        for o in shin:
            pts.extend(_world_verts(o))
        if not pts:
            return Vector((sign * 8.9, 0.0, 20.5))
        zmax = max(p.z for p in pts)
        cap = [p for p in pts if p.z >= zmax - 1.0]
        return _mean_pts(cap) if cap else _mean_pts(pts)

    def ankle_of(foot, shin, sign):
        pts = []
        for o in foot or shin:
            pts.extend(_world_verts(o))
        if not pts:
            return Vector((sign * 9.7, -0.3, 6.2))
        # Top of the shoe / bottom of the shin.
        if foot:
            fpts = []
            for o in foot:
                fpts.extend(_world_verts(o))
            zmax = max(p.z for p in fpts)
            return _mean_pts([p for p in fpts if p.z >= zmax - 2.0])
        zmin = min(p.z for p in pts)
        return _mean_pts([p for p in pts if p.z <= zmin + 2.0])

    sh_l = shoulder_of(groups.get("upper_l") or [], +1)
    sh_r = shoulder_of(groups.get("upper_r") or [], -1)
    el_l = elbow_of(groups.get("upper_l") or [], groups.get("lower_l") or [], +1)
    el_r = elbow_of(groups.get("upper_r") or [], groups.get("lower_r") or [], -1)
    hip_l = hip_of(groups.get("thigh_l") or [], +1)
    hip_r = hip_of(groups.get("thigh_r") or [], -1)
    kn_l = knee_of(groups.get("thigh_l") or [], groups.get("shin_l") or [], +1)
    kn_r = knee_of(groups.get("thigh_r") or [], groups.get("shin_r") or [], -1)
    an_l = ankle_of(groups.get("foot_l") or [], groups.get("shin_l") or [], +1)
    an_r = ankle_of(groups.get("foot_r") or [], groups.get("shin_r") or [], -1)

    body_pts = []
    for o in groups.get("body") or []:
        if "belt" in o.name.lower() or "seat" in o.name.lower() or "waist" in o.name.lower():
            body_pts.extend(_world_verts(o))
    waist = _mean_pts(body_pts) if body_pts else Vector((0.0, 0.0, 36.0))
    waist.x = 0.0
    head_loc = mid_of(groups.get("head") or [], (0.0, 0.0, 90.0))
    head_loc.x = 0.0

    root = _make_empty("rig_root", Vector((0.0, 0.0, 0.0)))
    body = _make_empty("rig_body", waist)
    body.parent = root
    body.location = waist.copy()
    head = _make_empty("rig_head", head_loc)
    head.parent = body
    head.location = body.matrix_world.inverted() @ head_loc

    def chain(name, world_loc, parent):
        e = _make_empty(name, world_loc)
        e.parent = parent
        e.location = parent.matrix_world.inverted() @ world_loc
        return e

    bpy.context.view_layer.update()
    upper_l = chain("rig_upper_l", sh_l, body)
    upper_r = chain("rig_upper_r", sh_r, body)
    bpy.context.view_layer.update()
    lower_l = chain("rig_lower_l", el_l, upper_l)
    lower_r = chain("rig_lower_r", el_r, upper_r)
    thigh_l = chain("rig_thigh_l", hip_l, root)  # no lean, same as voxel
    thigh_r = chain("rig_thigh_r", hip_r, root)
    bpy.context.view_layer.update()
    shin_l = chain("rig_shin_l", kn_l, thigh_l)
    shin_r = chain("rig_shin_r", kn_r, thigh_r)

    bind = {
        "upper_l": upper_l, "lower_l": lower_l,
        "upper_r": upper_r, "lower_r": lower_r,
        "thigh_l": thigh_l, "shin_l": shin_l,
        "thigh_r": thigh_r, "shin_r": shin_r,
        "foot_l": shin_l, "foot_r": shin_r,  # shoe follows the shin
        "body": body, "head": head,
    }
    bpy.context.view_layer.update()
    parent_worlds = {id(par): par.matrix_world.copy() for par in bind.values()}
    for g, par in bind.items():
        pw = parent_worlds[id(par)]
        for o in groups.get(g) or []:
            _parent_keep(o, par, parent_world=pw)
    bpy.context.view_layer.update()

    hold = _make_hold_prop()
    _parent_keep(hold, body)
    hold.location = (0.0, -13.0, 20.0)
    hold.hide_render = True

    counts = {g: len(v) for g, v in groups.items() if v}
    print("RIG counts", counts, flush=True)
    print("PIVOTS",
          {k: [round(c, 2) for c in v]
           for k, v in dict(sh_l=sh_l, sh_r=sh_r, el_l=el_l, el_r=el_r,
                            hip_l=hip_l, hip_r=hip_r, kn_l=kn_l, kn_r=kn_r,
                            an_l=an_l, an_r=an_r, waist=waist).items()},
          flush=True)

    named = {
        "root": root, "body": body, "head": head,
        "upper_l": upper_l, "lower_l": lower_l,
        "upper_r": upper_r, "lower_r": lower_r,
        "thigh_l": thigh_l, "shin_l": shin_l,
        "thigh_r": thigh_r, "shin_r": shin_r,
        "hold": hold,
    }
    return {
        "named": named,
        **named,
        "groups": {g: [o.name for o in v] for g, v in groups.items() if v},
        "pivots": {
            "waist": tuple(waist),
            "head": tuple(head_loc),
            "shoulder_l": tuple(sh_l), "shoulder_r": tuple(sh_r),
            "elbow_l": tuple(el_l), "elbow_r": tuple(el_r),
            "hip_l": tuple(hip_l), "hip_r": tuple(hip_r),
            "knee_l": tuple(kn_l), "knee_r": tuple(kn_r),
            "ankle_l": tuple(an_l), "ankle_r": tuple(an_r),
            "counts": counts,
        },
    }


def _reset_pose(rig):
    ident = (1.0, 0.0, 0.0, 0.0)
    for name in (
        "root", "body", "head",
        "upper_l", "lower_l", "upper_r", "lower_r",
        "thigh_l", "shin_l", "thigh_r", "shin_r",
    ):
        obj = rig[name]
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = ident
    rig["root"].location = Vector((0.0, 0.0, 0.0))
    hold = rig.get("hold")
    if hold is not None:
        hold.hide_render = True
        hold.hide_viewport = True


def _set_local_rot(obj, R3):
    loc = obj.location.copy()
    sc = obj.scale.copy()
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = R3.to_quaternion()
    obj.location = loc
    obj.scale = sc


def apply_pose(rig, pose: dict, yaw_deg: float):
    """Apply POSES + facing yaw. Upper limbs use rx @ ry; elbows/knees are local rx."""
    _reset_pose(rig)
    bob = float(pose.get("bob", 0.0))
    fall = math.radians(float(pose.get("fall", 0.0)))
    yaw = math.radians(float(yaw_deg))
    rx_fall = Matrix.Rotation(fall, 4, "X")
    rz_yaw = Matrix.Rotation(yaw, 4, "Z")
    T_bob = Matrix.Translation((0.0, 0.0, bob))
    rig["root"].matrix_world = rz_yaw @ rx_fall @ T_bob
    bpy.context.view_layer.update()

    lean = math.radians(-float(pose.get("lean", 0.0)))
    rig["body"].rotation_mode = "XYZ"
    rig["body"].rotation_euler = Euler((lean, 0.0, 0.0), "XYZ")

    def limb(obj, pitch_deg, abd_deg=0.0, abd_sign=1.0):
        pitch = math.radians(float(pitch_deg))
        abd = math.radians(float(abd_deg) * abd_sign)
        R = Matrix.Rotation(pitch, 3, "X") @ Matrix.Rotation(abd, 3, "Y")
        _set_local_rot(obj, R)

    def flex(obj, deg):
        _set_local_rot(obj, Matrix.Rotation(math.radians(float(deg)), 3, "X"))

    limb(rig["upper_l"], pose.get("arm_l", 0.0), pose.get("abd_l", 0.0), +1.0)
    limb(rig["upper_r"], pose.get("arm_r", 0.0), pose.get("abd_r", 0.0), -1.0)
    flex(rig["lower_l"], pose.get("elb_l", 0.0))
    flex(rig["lower_r"], pose.get("elb_r", 0.0))
    limb(rig["thigh_l"], pose.get("leg_l", 0.0))
    limb(rig["thigh_r"], pose.get("leg_r", 0.0))
    flex(rig["shin_l"], pose.get("knee_l", 0.0))
    flex(rig["shin_r"], pose.get("knee_r", 0.0))

    hold = rig.get("hold")
    if hold is not None and pose.get("prop") == "box":
        loc = pose.get("prop_loc", (0.0, -13.0, 20.0))
        hold.location = Vector(loc)
        hold.hide_render = False
        hold.hide_viewport = False
    bpy.context.view_layer.update()


def _render_to(path: Path, engine: str):
    scene = bpy.context.scene
    if engine == "CYCLES":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 32
        scene.cycles.use_denoising = False
        scene.cycles.film_transparent = True
    else:
        # Blender 5 default may be BLENDER_EEVEE or BLENDER_EEVEE_NEXT
        engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
        if "BLENDER_EEVEE_NEXT" in engines:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        elif "BLENDER_EEVEE" in engines:
            scene.render.engine = "BLENDER_EEVEE"
        else:
            scene.render.engine = "BLENDER_EEVEE"
        if hasattr(scene, "eevee"):
            ev = scene.eevee
            if hasattr(ev, "taa_render_samples"):
                ev.taa_render_samples = 8
            if hasattr(ev, "use_shadows"):
                ev.use_shadows = False
            if hasattr(ev, "use_volumetric_shadows"):
                ev.use_volumetric_shadows = False
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    args = parse_args()
    glb = Path(args.glb).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    facings = [int(s) for s in args.facings.split(",") if s.strip()]
    if not facings:
        facings = list(range(C.FACINGS))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))

    import skinned as S  # noqa: E402
    if S.is_skinned_scene():
        S.bake(
            args, out,
            setup_world_and_light=_setup_world_and_light,
            setup_camera=_setup_camera,
            render_to=_render_to,
            make_hold_prop=_make_hold_prop,
        )
        return

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        raise SystemExit("no meshes imported from " + str(glb))

    mn, mx = _union_bbox(meshes)
    height = mx.z - mn.z
    if height <= 1e-6:
        raise SystemExit(f"degenerate height {height}")
    scale = float(args.height) / height
    z_lift = -mn.z
    _apply_scale_to_meshes(meshes, scale, z_lift=z_lift)
    bpy.context.view_layer.update()
    _hair_xz_scale(meshes, float(getattr(C, "HAIR_XZ_SCALE", 1.0)))
    bpy.context.view_layer.update()
    meshes = split_trousers(meshes)
    bpy.context.view_layer.update()
    mn2, mx2 = _union_bbox([o for o in meshes if not o.hide_render])
    width = mx2.x - mn2.x
    depth = mx2.y - mn2.y
    height2 = mx2.z - mn2.z

    _flatten_materials()
    _setup_world_and_light(args.style)
    _setup_camera(args.ss)
    rig = build_rig(meshes)

    meta = {
        "id": args.id,
        "glb": str(glb),
        "style": args.style,
        "scale": scale,
        "source_height": height,
        "texel_height": height2,
        "texel_width": width,
        "texel_depth": depth,
        "disp": C.DISP,
        "stand_height_px": height2 * C.DISP,
        "fw": round(width * C.DISP, 2),
        "fh": round(depth * C.DISP, 2),
        "ss": args.ss,
        "pivots": rig["pivots"],
        "groups": rig["groups"],
        "engine": args.engine,
        "blender": bpy.app.version_string,
    }
    (out / "bake_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("META", json.dumps({k: meta[k] for k in ("scale", "texel_height", "stand_height_px", "fw", "fh", "style")}))

    jobs = []
    for anim, frames in C.POSES.items():
        if only and anim not in only:
            continue
        for fi, pose in enumerate(frames):
            for k in facings:
                # After Khronos import the face looks toward -Y. Default yaw_sign=-1
                # keeps the alan_glb convention. player_glb uses +1 (face movement).
                jobs.append((anim, fi, k, pose, C.applied_yaw(k, args.id, getattr(args, "yaw_sign", ""))))
    print(f"RENDER {len(jobs)} frames style={args.style}", flush=True)

    raw = out / "raw"
    raw.mkdir(exist_ok=True)
    for i, (anim, fi, k, pose, yaw) in enumerate(jobs, 1):
        apply_pose(rig, pose, yaw)
        dest = raw / f"{args.id}_{anim}_{k}_{fi}.png"
        _render_to(dest, args.engine)
        if i % 8 == 0 or i == len(jobs):
            print(f"  {i}/{len(jobs)} {dest.name}", flush=True)

    print("DONE", out, flush=True)


if __name__ == "__main__":
    main()
