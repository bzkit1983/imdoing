"""Skinned-armature GLB bake: sample embedded clips and/or author poses on Mixamo bones."""
from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

import constants as C

# Game-anim frame sources. "clip" samples an embedded action at t in [0, 1];
# "pose" applies the same POSES language as the part-based rig, on this armature.
# Keep frame counts identical to C.POSES.
#
# Filled after inspecting the 10 embedded clips; unknown clips stay unused
# and those game anims are authored on the bones.

def _clip(action: str, t: float, **extra) -> dict:
    d = {"src": "clip", "action": action, "t": float(t)}
    d.update(extra)
    return d


def _pose(**kw) -> dict:
    d = {"src": "pose"}
    d.update(kw)
    return d


# Default: author every anim from C.POSES. Individual frames can be swapped
# to clips in SKINNED_FRAMES below (or by mutating this dict before bake).
def _from_poses() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for anim, frames in C.POSES.items():
        out[anim] = [_pose(**dict(p)) for p in frames]
    return out


SKINNED_FRAMES: dict[str, list[dict]] = _from_poses()

# Mapping decided from contact sheets (see /workspace/glb-protagonist-rig/anim_sheets):
#   human_000089 = upright walk  -> walk
#   human_000093 = subtle standing idle -> idle
#   human_000076 = front kick -> fight
#   human_000014 = knockdown, lying end -> down
# Unused: 000004 bounce, 000018 jump, 000026 bow, 000046 crouched run
#         (too low for the 45° camera), 000062 long dance, 000064 think/point.


def _apply_clip(anim: str, action: str, times: list[float], **common) -> None:
    expect = len(C.POSES[anim])
    if len(times) != expect:
        raise ValueError(f"{anim} needs {expect} frames, got {len(times)}")
    SKINNED_FRAMES[anim] = [_clip(action, t, **common) for t in times]


_apply_clip("idle", "human_000093", [0.0, 0.5])
SKINNED_FRAMES["idle"][1]["bob"] = -1.0
_apply_clip("walk", "human_000089", [0.0, 0.25, 0.50, 0.75])
_apply_clip("fight", "human_000076", [0.14, 0.35, 0.48, 0.75])
_apply_clip("down", "human_000014", [0.85], fit_canvas=True)
_apply_clip("walk_carry", "human_000089", [0.0, 0.25, 0.50, 0.75], prop="box",
            prop_off=(0.0, -13.0, -4.0))
# restock: idle clip as a stable stance, box moves from chest to a mid shelf
_apply_clip("restock", "human_000093", [0.0, 0.35, 0.7], prop="box")
SKINNED_FRAMES["restock"][0]["prop_off"] = (0.0, -13.0, -4.0)
SKINNED_FRAMES["restock"][1]["prop_off"] = (2.0, -15.0, 16.0)  # reach a mid shelf
SKINNED_FRAMES["restock"][2]["prop_off"] = (0.0, -13.0, 0.0)
_apply_clip("deliver", "human_000093", [0.15, 0.55], prop="box")
SKINNED_FRAMES["deliver"][0]["prop_off"] = (2.0, -16.0, -4.0)
SKINNED_FRAMES["deliver"][1]["prop_off"] = (2.0, -18.0, -4.0)

# Mixamo names we rotate for authored poses.
BONES = {
    "spine": ("Spine", "Spine1", "Spine2"),
    "arm_l": "LeftArm",
    "arm_r": "RightArm",
    "elb_l": "LeftForeArm",
    "elb_r": "RightForeArm",
    "leg_l": "LeftUpLeg",
    "leg_r": "RightUpLeg",
    "knee_l": "LeftLeg",
    "knee_r": "RightLeg",
    "hips": "Hips",
}


def is_skinned_scene() -> bool:
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if not arms:
        return False
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        for m in o.modifiers:
            if m.type == "ARMATURE" and m.object is not None:
                return True
    return False


def _discard_unskinned_meshes() -> None:
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        skinned = any(m.type == "ARMATURE" and m.object is not None for m in o.modifiers)
        if not skinned:
            print("DISCARD unskinned mesh", o.name, flush=True)
            bpy.data.objects.remove(o, do_unlink=True)


def _eval_bbox(meshes):
    deps = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e18, 1e18, 1e18))
    mx = Vector((-1e18, -1e18, -1e18))
    for o in meshes:
        ev = o.evaluated_get(deps)
        mw = ev.matrix_world
        me = ev.to_mesh()
        for v in me.vertices:
            w = mw @ v.co
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
        ev.to_mesh_clear()
    return mn, mx


def _mute_nla(arm) -> None:
    if arm.animation_data is None:
        arm.animation_data_create()
    ad = arm.animation_data
    for t in ad.nla_tracks:
        t.mute = True
    ad.action = None
    if hasattr(ad, "use_tweak_mode"):
        try:
            ad.use_tweak_mode = False
        except Exception:
            pass


def _assign_action(arm, action) -> None:
    if arm.animation_data is None:
        arm.animation_data_create()
    ad = arm.animation_data
    ad.action = None
    ad.action = action
    if hasattr(ad, "action_slot") and getattr(action, "slots", None):
        try:
            if len(action.slots) > 0:
                ad.action_slot = action.slots[0]
        except Exception as ex:
            print("action_slot skip", ex, flush=True)


def _reset_pose(arm) -> None:
    if arm.animation_data is not None:
        arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()


def _action_by_name(name: str):
    act = bpy.data.actions.get(name)
    if act is None:
        # tolerate .001 suffix or prefix
        for a in bpy.data.actions:
            if a.name == name or a.name.startswith(name):
                return a
        raise KeyError(f"embedded action not found: {name} (have {[a.name for a in bpy.data.actions]})")
    return act


def _set_frame_frac(action, t: float) -> float:
    fr0, fr1 = float(action.frame_range[0]), float(action.frame_range[1])
    t = max(0.0, min(1.0, float(t)))
    f = fr0 + (fr1 - fr0) * t
    scene = bpy.context.scene
    # Blender 5 frame_set wants a float in recent builds; int is safe.
    scene.frame_set(int(round(f)))
    bpy.context.view_layer.update()
    return f


def _hips_world(arm) -> Vector:
    pb = arm.pose.bones["Hips"]
    return (arm.matrix_world @ pb.head).copy()


def _rotate_bone_armature_axis(arm, bone_name: str, axis, degrees: float) -> None:
    """Rotate a pose bone around an armature-space axis through its head. Children follow."""
    if abs(float(degrees)) < 1e-6:
        return
    if bone_name not in arm.pose.bones:
        print("missing bone", bone_name, flush=True)
        return
    pb = arm.pose.bones[bone_name]
    axis = Vector(axis)
    if axis.length < 1e-8:
        return
    axis.normalize()
    bpy.context.view_layer.update()
    head = pb.head.copy()
    M = pb.matrix.copy()
    T = Matrix.Translation(head)
    R = Matrix.Rotation(math.radians(float(degrees)), 4, axis)
    pb.matrix = T @ R @ T.inverted() @ M
    bpy.context.view_layer.update()


def apply_authored_pose(arm, pose: dict) -> None:
    """Apply C.POSES-style offsets on Mixamo bones. Character faces -Y (glTF import)."""
    _reset_pose(arm)
    # Torso lean: negative lean in POSES was applied as body rx = -lean.
    lean = -float(pose.get("lean", 0.0))
    if lean:
        # Spread a little across the spine so it doesn't kink.
        _rotate_bone_armature_axis(arm, "Spine", (1, 0, 0), lean * 0.45)
        _rotate_bone_armature_axis(arm, "Spine1", (1, 0, 0), lean * 0.35)
        _rotate_bone_armature_axis(arm, "Spine2", (1, 0, 0), lean * 0.20)
    # Upper legs / arms (world X = pitch, world Y = abduction).
    _rotate_bone_armature_axis(arm, "LeftUpLeg", (1, 0, 0), pose.get("leg_l", 0.0))
    _rotate_bone_armature_axis(arm, "RightUpLeg", (1, 0, 0), pose.get("leg_r", 0.0))
    _rotate_bone_armature_axis(arm, "LeftArm", (1, 0, 0), pose.get("arm_l", 0.0))
    _rotate_bone_armature_axis(arm, "RightArm", (1, 0, 0), pose.get("arm_r", 0.0))
    _rotate_bone_armature_axis(arm, "LeftArm", (0, 1, 0), pose.get("abd_l", 0.0))
    _rotate_bone_armature_axis(arm, "RightArm", (0, 1, 0), -float(pose.get("abd_r", 0.0)))
    # Elbow / knee flex (same world X as the part-based rig).
    _rotate_bone_armature_axis(arm, "LeftForeArm", (1, 0, 0), pose.get("elb_l", 0.0))
    _rotate_bone_armature_axis(arm, "RightForeArm", (1, 0, 0), pose.get("elb_r", 0.0))
    _rotate_bone_armature_axis(arm, "LeftLeg", (1, 0, 0), pose.get("knee_l", 0.0))
    _rotate_bone_armature_axis(arm, "RightLeg", (1, 0, 0), pose.get("knee_r", 0.0))
    # Optional crumple: extra hip drop via Hips translation in armature space.
    fall = float(pose.get("fall", 0.0))
    if fall:
        hips = arm.pose.bones["Hips"]
        # fall is degrees in part rig (root rx). Translate down a little too.
        _rotate_bone_armature_axis(arm, "Hips", (1, 0, 0), fall)
        hips.location.z -= 0.04 * fall  # armature-local, metres before object scale
        bpy.context.view_layer.update()


def soften_pbr(normal_strength: float = 0.35) -> None:
    """Keep albedo; tame metal/spec/normal so the bake is closer to voxel soft lighting."""
    for mat in bpy.data.materials:
        if not getattr(mat, "use_nodes", False) or not mat.node_tree:
            continue
        nt = mat.node_tree
        for n in nt.nodes:
            if n.type == "NORMAL_MAP" and "Strength" in n.inputs:
                n.inputs["Strength"].default_value = float(normal_strength)
            if n.type != "BSDF_PRINCIPLED":
                continue
            if "Specular IOR Level" in n.inputs and not n.inputs["Specular IOR Level"].links:
                n.inputs["Specular IOR Level"].default_value = 0.12
            if "Coat Weight" in n.inputs and not n.inputs["Coat Weight"].links:
                n.inputs["Coat Weight"].default_value = 0.0
            if "Sheen Weight" in n.inputs and not n.inputs["Sheen Weight"].links:
                n.inputs["Sheen Weight"].default_value = 0.0
            if "Emission Strength" in n.inputs and not n.inputs["Emission Strength"].links:
                n.inputs["Emission Strength"].default_value = 0.0


def prepare(target_height: float, make_hold_prop) -> dict:
    """Scale the imported Mixamo character so rest-pose height is target_height (texels).

    Leaves the face toward -Y (Khronos glTF import), feet at z=0. A parent empty
    `rig_world` takes facing yaw and bob; the armature keeps a uniform object scale.
    """
    _discard_unskinned_meshes()
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if len(arms) != 1:
        raise SystemExit(f"expected 1 armature, got {[o.name for o in arms]}")
    arm = arms[0]
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        raise SystemExit("no skinned meshes")

    _mute_nla(arm)
    _reset_pose(arm)

    mn, mx = _eval_bbox(meshes)
    height = mx.z - mn.z
    if height <= 1e-6:
        raise SystemExit(f"degenerate rest height {height}")
    scale = float(target_height) / height
    print(
        f"SKINNED rest bbox min={list(mn)} max={list(mx)} height={height:.4f} scale={scale:.4f}",
        flush=True,
    )

    world = bpy.data.objects.new("rig_world", None)
    world.empty_display_type = "ARROWS"
    world.empty_display_size = 8.0
    bpy.context.scene.collection.objects.link(world)
    world.location = (0.0, 0.0, 0.0)
    world.rotation_euler = (0.0, 0.0, 0.0)
    world.scale = (1.0, 1.0, 1.0)

    # Parent armature, keep world transform, then scale the armature object.
    bpy.context.view_layer.update()
    mw = arm.matrix_world.copy()
    arm.parent = world
    arm.matrix_parent_inverse = world.matrix_world.inverted()
    arm.matrix_world = mw
    # Lift feet to z=0 in world (pre-scale), then scale about the origin.
    # If feet are already at 0 this is a no-op lift.
    arm.location = (arm.location.x, arm.location.y, arm.location.z - mn.z)
    arm.scale = (scale, scale, scale)
    bpy.context.view_layer.update()

    hold = make_hold_prop()
    # Hold is authored in texel units; parent to unscaled rig_world.
    hold.parent = world
    hold.location = (0.0, -14.0, 48.0)
    hold.scale = (1.0, 1.0, 1.0)
    hold.hide_render = True
    hold.hide_viewport = True

    _reset_pose(arm)
    bpy.context.view_layer.update()
    rest_hips = _hips_world(arm)
    mn2, mx2 = _eval_bbox(meshes)
    return {
        "arm": arm,
        "world": world,
        "hold": hold,
        "meshes": meshes,
        "arm_base_loc": arm.location.copy(),
        "scale": scale,
        "source_height": height,
        "source_min": list(mn),
        "rest_hips": rest_hips,
        "texel_bbox_min": list(mn2),
        "texel_bbox_max": list(mx2),
        "texel_height": mx2.z - mn2.z,
        "texel_width": mx2.x - mn2.x,
        "texel_depth": mx2.y - mn2.y,
        "bones": [b.name for b in arm.data.bones],
        "actions": [a.name for a in bpy.data.actions],
    }


def _cancel_root_xy(arm, world, rest_hips: Vector) -> None:
    """Keep the character planted: cancel Hips X/Y travel in parent space (pre-yaw)."""
    # Evaluate with world yaw at 0.
    bpy.context.view_layer.update()
    hips = _hips_world(arm)
    # Desired: hips.xy == rest_hips.xy. arm.location is in world-parent space,
    # and world is currently identity, so world == parent space.
    dx = rest_hips.x - hips.x
    dy = rest_hips.y - hips.y
    arm.location = (arm.location.x + dx, arm.location.y + dy, arm.location.z)
    bpy.context.view_layer.update()


def _set_world_yaw_bob(world, yaw_deg: float, bob: float) -> None:
    world.rotation_euler = (0.0, 0.0, math.radians(float(yaw_deg)))
    world.location = (0.0, 0.0, float(bob))
    bpy.context.view_layer.update()


def _place_hold(hold, pose: dict, arm, world) -> None:
    """Place the carton in front of the chest. Ignore part-rig prop_loc (waist-local).

    Optional pose keys (texels, character space: +X left, -Y forward, +Z up):
      prop_off  — added to the auto chest position
      prop_scale — uniform or xyz scale of the carton
    """
    use = pose.get("prop") == "box"
    hold.hide_render = not use
    hold.hide_viewport = not use
    if not use:
        return
    bpy.context.view_layer.update()
    spine = arm.pose.bones.get("Spine2") or arm.pose.bones.get("Spine1")
    head = arm.matrix_world @ spine.head
    local = world.matrix_world.inverted() @ head
    off = Vector(pose.get("prop_off", (0.0, -12.0, -2.0)))
    hold.location = Vector((local.x + off.x, local.y + off.y, local.z + off.z))
    sc = pose.get("prop_scale", (1.4, 1.15, 1.15))
    if isinstance(sc, (int, float)):
        sc = (sc, sc, sc)
    hold.scale = Vector(sc)
    bpy.context.view_layer.update()


def _ik_chain_to_target(arm, tip_name: str, target_obj, chain_count: int = 3) -> None:
    pb = arm.pose.bones[tip_name]
    for c in list(pb.constraints):
        pb.constraints.remove(c)
    c = pb.constraints.new("IK")
    c.target = target_obj
    c.chain_count = chain_count
    c.use_tail = True
    c.influence = 1.0


def _bake_and_clear_ik(arm, tip_names) -> None:
    """Collapse IK results into pose matrices, then remove the constraints."""
    bpy.context.view_layer.update()
    mats = {pb.name: pb.matrix.copy() for pb in arm.pose.bones}
    for name in tip_names:
        pb = arm.pose.bones[name]
        for c in list(pb.constraints):
            pb.constraints.remove(c)
    # Re-apply from hips downward so parent matrices exist first.
    # Pose-bone order is typically root-to-leaf already, but we use a parent walk.
    done = set()

    def apply(name):
        if name in done:
            return
        pb = arm.pose.bones[name]
        if pb.parent is not None:
            apply(pb.parent.name)
        pb.matrix = mats[name]
        done.add(name)
        bpy.context.view_layer.update()

    for name in tip_names:
        apply(name)
        # also apply every ancestor already handled; apply descendants that were captured
    for pb in arm.pose.bones:
        if pb.name not in done:
            apply(pb.name)


def _ensure_empty(name: str, loc_world: Vector, parent=None):
    obj = bpy.data.objects.get(name)
    if obj is None:
        obj = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(obj)
        obj.empty_display_type = "SPHERE"
        obj.empty_display_size = 2.0
    if parent is not None:
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    obj.matrix_world = Matrix.Translation(loc_world)
    return obj


def _ik_hands_to_hold(arm, world, hold) -> None:
    """Snap both hands to the carton sides so they actually hold it."""
    bpy.context.view_layer.update()
    mw = hold.matrix_world
    # Carton local half-width (mesh sx=5 * hold.scale.x)
    hx = 5.0 * hold.scale.x
    # Character's left is +X; the left hand grabs the +X side.
    left_w = mw @ Vector((hx * 0.92, 0.0, 0.2))
    right_w = mw @ Vector((-hx * 0.92, 0.0, 0.2))
    tL = _ensure_empty("ik_target_L", left_w, parent=None)
    tR = _ensure_empty("ik_target_R", right_w, parent=None)
    tL.matrix_world = Matrix.Translation(left_w)
    tR.matrix_world = Matrix.Translation(right_w)
    _ik_chain_to_target(arm, "LeftHand", tL, 3)
    _ik_chain_to_target(arm, "RightHand", tR, 3)
    _bake_and_clear_ik(arm, ("LeftHand", "RightHand"))


def _freeze_visual_pose(arm) -> None:
    """Bake the current evaluated pose (clip or constraints) into pose matrices and drop the action."""
    bpy.context.view_layer.update()
    mats = {pb.name: pb.matrix.copy() for pb in arm.pose.bones}
    if arm.animation_data is not None:
        arm.animation_data.action = None
    bpy.context.view_layer.update()
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    done = set()

    def apply(name):
        if name in done:
            return
        pb = arm.pose.bones[name]
        if pb.parent is not None:
            apply(pb.parent.name)
        pb.matrix = mats[name]
        done.add(name)
        bpy.context.view_layer.update()

    for pb in arm.pose.bones:
        apply(pb.name)


def _ndc_bbox(meshes, cam) -> tuple[float, float, float, float] | None:
    from bpy_extras.object_utils import world_to_camera_view
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for o in meshes:
        ev = o.evaluated_get(deps)
        mw = ev.matrix_world
        me = ev.to_mesh()
        for v in me.vertices:
            ndc = world_to_camera_view(scene, cam, mw @ v.co)
            xs.append(ndc.x)
            ys.append(ndc.y)
        ev.to_mesh_clear()
    if not xs:
        return None
    return (min(xs), min(ys), max(xs), max(ys))


def _fit_on_canvas(world, meshes, margin: float = 0.02) -> tuple[float, float]:
    """Translate rig_world in world X so the mesh stays inside the ortho camera.

    The bake camera is portrait (CANVAS_W x CANVAS_H). Blender's ortho_scale is the
    longer (vertical) edge, so the world width is ortho * (res_x/res_y).
    """
    cam = bpy.context.scene.camera
    if cam is None:
        return (0.0, 0.0)
    scene = bpy.context.scene
    aspect = float(scene.render.resolution_x) / float(scene.render.resolution_y)
    world_w = float(cam.data.ortho_scale) * aspect
    total = 0.0
    for _ in range(4):
        bpy.context.view_layer.update()
        bb = _ndc_bbox(meshes, cam)
        if bb is None:
            break
        # If the figure is wider than the canvas, scale about the feet (world origin)
        # then centre. Used by the lying-down clip at diagonal facings.
        span = bb[2] - bb[0]
        avail = 1.0 - 2.0 * margin
        if span >= avail - 1e-4:
            factor = (avail / max(span, 1e-6)) * 0.98
            world.scale = (world.scale.x * factor, world.scale.y * factor, world.scale.z * factor)
            bpy.context.view_layer.update()
            continue
        else:
            dx_ndc = 0.0
            if bb[0] < margin:
                dx_ndc += margin - bb[0]
            if bb[2] > 1.0 - margin:
                dx_ndc -= bb[2] - (1.0 - margin)
        if abs(dx_ndc) < 1e-4:
            break
        world.location.x += dx_ndc * world_w
        total += dx_ndc * world_w
    bpy.context.view_layer.update()
    return (total, 0.0)


def apply_frame(ctx: dict, spec: dict, yaw_deg: float) -> dict:

    arm = ctx["arm"]
    world = ctx["world"]
    hold = ctx["hold"]
    # Reset parent so root-cancel is in identity space, then restore the
    # post-scale armature base location (cancel would otherwise accumulate).
    _set_world_yaw_bob(world, 0.0, 0.0)
    arm.location = ctx["arm_base_loc"].copy()

    info = {"src": spec.get("src"), "yaw": yaw_deg}
    src = spec.get("src", "pose")
    if src == "clip":
        act = _action_by_name(spec["action"])
        _assign_action(arm, act)
        f = _set_frame_frac(act, spec.get("t", 0.0))
        info.update({"action": act.name, "t": spec.get("t", 0.0), "frame": f})
    else:
        apply_authored_pose(arm, spec)
        info["pose"] = {k: spec[k] for k in spec if k != "src"}

    _cancel_root_xy(arm, world, ctx["rest_hips"])
    # Freeze the evaluated clip so later IK / render cannot be overwritten by the action.
    if src == "clip":
        _freeze_visual_pose(arm)
    _set_world_yaw_bob(world, yaw_deg, float(spec.get("bob", 0.0)))
    _place_hold(hold, spec, arm, world)
    if spec.get("prop") == "box" and spec.get("ik_hands", True):
        _ik_hands_to_hold(arm, world, hold)
    if spec.get("fit_canvas"):
        info["fit_shift"] = _fit_on_canvas(world, ctx["meshes"])
    return info


def frames_for(anim: str) -> list[dict]:
    if anim in SKINNED_FRAMES:
        return SKINNED_FRAMES[anim]
    return [_pose(**dict(p)) for p in C.POSES[anim]]


def bake(args, out: Path, *, setup_world_and_light, setup_camera, render_to, make_hold_prop) -> dict:
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    facings = [int(s) for s in args.facings.split(",") if s.strip()]
    if not facings:
        facings = list(range(C.FACINGS))

    soften_pbr()
    setup_world_and_light(args.style)
    setup_camera(args.ss)
    ctx = prepare(float(args.height), make_hold_prop)

    width = ctx["texel_width"]
    depth = ctx["texel_depth"]
    height2 = ctx["texel_height"]
    meta = {
        "id": args.id,
        "glb": str(Path(args.glb).resolve()),
        "style": args.style,
        "mode": "skinned",
        "scale": ctx["scale"],
        "source_height": ctx["source_height"],
        "texel_height": height2,
        "texel_width": width,
        "texel_depth": depth,
        "disp": C.DISP,
        "stand_height_px": height2 * C.DISP,
        "fw": round(width * C.DISP, 2),
        "fh": round(depth * C.DISP, 2),
        "ss": args.ss,
        "engine": args.engine,
        "blender": bpy.app.version_string,
        "bones": ctx["bones"],
        "embedded_actions": ctx["actions"],
        "anim_sources": {},
        "texel_bbox_min": ctx["texel_bbox_min"],
        "texel_bbox_max": ctx["texel_bbox_max"],
    }

    jobs = []
    sources = {}
    for anim, frames in ((a, frames_for(a)) for a in C.POSES):
        if only and anim not in only:
            continue
        sources[anim] = [
            {k: v for k, v in fr.items() if k != "src"} | {"src": fr.get("src")}
            for fr in frames
        ]
        for fi, spec in enumerate(frames):
            for k in facings:
                jobs.append((anim, fi, k, spec, C.applied_yaw(k, args.id, getattr(args, "yaw_sign", ""))))
    meta["yaw_sign"] = C.yaw_sign_for(args.id, getattr(args, "yaw_sign", ""))
    meta["anim_sources"] = sources
    (out / "bake_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(
        "META",
        json.dumps({k: meta[k] for k in ("mode", "scale", "texel_height", "stand_height_px", "fw", "fh", "style", "yaw_sign")}),
        flush=True,
    )
    print(f"RENDER {len(jobs)} skinned frames style={args.style}", flush=True)

    raw = out / "raw"
    raw.mkdir(exist_ok=True)
    for i, (anim, fi, k, spec, yaw) in enumerate(jobs, 1):
        apply_frame(ctx, spec, yaw)
        dest = raw / f"{args.id}_{anim}_{k}_{fi}.png"
        render_to(dest, args.engine)
        if i % 8 == 0 or i == len(jobs):
            print(f"  {i}/{len(jobs)} {dest.name}", flush=True)
    print("DONE", out, flush=True)
    return meta
