#!/usr/bin/env python3
"""Blender 5.2 headless: parent named parts, apply POSES, ortho-bake sprites.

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
    else:  # soft
        bg.inputs["Color"].default_value = (0.64, 0.64, 0.62, 1)
        bg.inputs["Strength"].default_value = 0.62
        sun_energy = 2.2
        use_ao = False

    sun = bpy.data.objects.new("KeyLight", bpy.data.lights.new("KeyLight", "SUN"))
    scene.collection.objects.link(sun)
    L = Vector(C.norm3(C.LIGHT))
    # Sun direction is -forward of the sun object; we want illumination along L,
    # so the sun looks toward -L.
    sun.rotation_euler = Vector(-L).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = sun_energy
    sun.data.angle = math.radians(8.0 if style != "flat" else 25.0)
    sun.data.color = (1.0, 0.98, 0.94)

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


def _make_empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "ARROWS"
    e.empty_display_size = 2.0
    e.location = loc
    bpy.context.scene.collection.objects.link(e)
    if parent is not None:
        e.parent = parent
        # Keep world location: parent is at some loc, child loc is local.
        # We'll set world matrix after parenting.
    return e


def _parent_keep(child, parent):
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw


def _mean_top(obj, axis="z", frac=0.15):
    """Average of vertices in the top `frac` of the given axis (world)."""
    axis_i = "xyz".index(axis)
    coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
    vals = [c[axis_i] for c in coords]
    lo, hi = min(vals), max(vals)
    cut = hi - (hi - lo) * frac
    pts = [c for c, v in zip(coords, vals) if v >= cut]
    if not pts:
        pts = coords
    s = Vector((0, 0, 0))
    for p in pts:
        s += p
    return s / len(pts)


def build_rig(meshes):
    groups = {g: [] for g in P.GROUPS}
    for o in meshes:
        g = P.classify(o.name)
        if g == "ignore":
            continue
        groups[g].append(o)

    def mid_of(objs, fallback):
        if not objs:
            return Vector(fallback)
        mn, mx = _union_bbox(objs)
        return (mn + mx) * 0.5

    # Pivots in current (already scaled) world space.
    # Hip: top of trouser legs, x = leg centre, y ~ 0.
    def hip_of(leg_objs, sign):
        if not leg_objs:
            return Vector((sign * 8.0, 0.0, 35.0))
        mn, mx = _union_bbox(leg_objs)
        return Vector(((mn.x + mx.x) * 0.5, (mn.y + mx.y) * 0.5, mx.z))

    def shoulder_of(arm_objs, sign):
        # Prefer the short sleeve, inner-top (toward torso: smaller |x|).
        sleeve = [o for o in arm_objs if "sleeve" in o.name.lower() and "cuff" not in o.name.lower()]
        src = sleeve or arm_objs
        if not src:
            return Vector((sign * 14.0, 0.0, 80.0))
        mn, mx = _union_bbox(src)
        # inner x: for L (+x) use min x, for R (-x) use max x
        ix = mn.x if sign > 0 else mx.x
        return Vector((ix, (mn.y + mx.y) * 0.5, mx.z * 0.92 + mn.z * 0.08))

    waist_objs = [o for o in groups["body"] if "belt" in o.name.lower() or "trouser seat" in o.name.lower()]
    if waist_objs:
        mn, mx = _union_bbox(waist_objs)
        waist = Vector((0.0, (mn.y + mx.y) * 0.5, (mn.z + mx.z) * 0.5))
    else:
        waist = Vector((0.0, 0.0, 50.0))

    hip_l = hip_of(groups["leg_l"], +1)
    hip_r = hip_of(groups["leg_r"], -1)
    sh_l = shoulder_of(groups["arm_l"], +1)
    sh_r = shoulder_of(groups["arm_r"], -1)

    # Head pivot: base of head / neck top.
    if groups["head"]:
        mn, mx = _union_bbox(groups["head"])
        head_p = Vector((0.0, (mn.y + mx.y) * 0.5, mn.z))
    else:
        head_p = Vector((0.0, 0.0, 90.0))

    root = _make_empty("rig_root", Vector((0, 0, 0)))
    body = _make_empty("rig_body", waist, root)
    # child's location is local: we need world at waist.
    body.parent = root
    body.location = waist.copy()  # root at origin
    head = _make_empty("rig_head", Vector((0, 0, 0)))
    head.parent = body
    head.location = body.matrix_world.inverted() @ head_p
    arm_l = _make_empty("rig_arm_l", Vector((0, 0, 0)))
    arm_l.parent = body
    arm_l.location = body.matrix_world.inverted() @ sh_l
    arm_r = _make_empty("rig_arm_r", Vector((0, 0, 0)))
    arm_r.parent = body
    arm_r.location = body.matrix_world.inverted() @ sh_r
    leg_l = _make_empty("rig_leg_l", Vector((0, 0, 0)))
    leg_l.parent = root  # no lean, same as voxel rig
    leg_l.location = hip_l.copy()
    leg_r = _make_empty("rig_leg_r", Vector((0, 0, 0)))
    leg_r.parent = root
    leg_r.location = hip_r.copy()

    bpy.context.view_layer.update()
    attach = {
        "body": body,
        "head": head,
        "arm_l": arm_l,
        "arm_r": arm_r,
        "leg_l": leg_l,
        "leg_r": leg_r,
    }
    for g, objs in groups.items():
        par = attach[g]
        for o in objs:
            _parent_keep(o, par)

    pivots = {
        "waist": tuple(waist),
        "head": tuple(head_p),
        "shoulder_l": tuple(sh_l),
        "shoulder_r": tuple(sh_r),
        "hip_l": tuple(hip_l),
        "hip_r": tuple(hip_r),
        "counts": {g: len(groups[g]) for g in P.GROUPS},
    }
    return {
        "root": root,
        "body": body,
        "head": head,
        "arm_l": arm_l,
        "arm_r": arm_r,
        "leg_l": leg_l,
        "leg_r": leg_r,
        "pivots": pivots,
        "groups": {g: [o.name for o in groups[g]] for g in P.GROUPS},
    }


def _reset_pose(rig):
    for name in ("root", "body", "head", "arm_l", "arm_r", "leg_l", "leg_r"):
        rig[name].rotation_euler = (0.0, 0.0, 0.0)
    rig["root"].location = Vector((0.0, 0.0, 0.0))


def apply_pose(rig, pose: dict, yaw_deg: float):
    """Apply voxel POSES + facing yaw. Empties rotate in XYZ Euler (radians).

    Voxel: arm_l = rx(arm_l) @ ry(abd_l); arm_r = rx(arm_r) @ ry(-abd_r);
    lean = rx(-lean); fall = rx(fall); bob along +Z.
    Rotation mode: we set Euler XYZ so rx is first (X), then Y, then Z — but
    the voxel matrix is rx @ ry (ry first). Use a rotation_mode that applies Y then X,
    or assign a matrix.
    """
    _reset_pose(rig)
    bob = float(pose.get("bob", 0.0))
    fall = math.radians(float(pose.get("fall", 0.0)))
    yaw = math.radians(float(yaw_deg))
    # Root: fall about feet (origin, X), bob up Z, then yaw about Z (world).
    # Apply as a single matrix on root: Rz(yaw) @ Rx(fall) and translate bob*Z
    # after fall so bob stays world-up? Voxel: G=about(rx(fall), feet); bob = t+Z;
    # body = G @ bob @ lean; W = rz(yaw) @ (body...). bob is in un-yawed space
    # then yawed. fall then bob then yaw.
    rx_fall = Matrix.Rotation(fall, 4, "X")
    rz_yaw = Matrix.Rotation(yaw, 4, "Z")
    T_bob = Matrix.Translation((0.0, 0.0, bob))
    rig["root"].matrix_world = rz_yaw @ rx_fall @ T_bob
    # Children keep their rest local loc; update.
    bpy.context.view_layer.update()

    lean = math.radians(-float(pose.get("lean", 0.0)))
    # lean about waist: the body empty is already at waist, so local Rx is enough.
    rig["body"].rotation_euler = Euler((lean, 0.0, 0.0), "XYZ")

    def limb(obj, pitch_deg, abd_deg=0.0, abd_sign=1.0):
        # R = rx(pitch) @ ry(abd * sign)  → first Y, then X.
        # Euler 'YXZ' applies X, then Y, then Z? Blender intrinsic vs extrinsic
        # is easy to get wrong; set matrix_basis rotation part instead.
        pitch = math.radians(float(pitch_deg))
        abd = math.radians(float(abd_deg) * abd_sign)
        R = Matrix.Rotation(pitch, 3, "X") @ Matrix.Rotation(abd, 3, "Y")
        loc = obj.location.copy()
        sc = obj.scale.copy()
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = R.to_quaternion()
        obj.location = loc
        obj.scale = sc

    limb(rig["arm_l"], pose.get("arm_l", 0.0), pose.get("abd_l", 0.0), +1.0)
    limb(rig["arm_r"], pose.get("arm_r", 0.0), pose.get("abd_r", 0.0), -1.0)
    limb(rig["leg_l"], pose.get("leg_l", 0.0))
    limb(rig["leg_r"], pose.get("leg_r", 0.0))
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
    mn2, mx2 = _union_bbox(meshes)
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
                # After Khronos import the face looks toward -Y, so game yaw is negated
                # here (k=0 south/front, k=4 east with left profile, k=8 north/back).
                jobs.append((anim, fi, k, pose, -C.facing_yaw(k)))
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
