#!/usr/bin/env python3
"""Blender 5.2 headless: bake the Yummy Cat Express truck (yummy_truck_glb).

The truck uses MOTION_RIG (frame, bed, gate, wheels, ears, mirrors) rather than
Mixamo, so tools/glbkit/bake.py's skinned character path does not apply. This
script reuses glbkit camera / light / render / flatten helpers and samples the
embedded clips into the 13 game actions.

Run from the repo root (or any cwd; paths may be absolute):

  blender -b -P tools/glbkit/truck_skinned_bake.py -- \\
    --glb godot/game/art/src/glb/yummy_truck_glb.glb \\
    --out /tmp/glbkit-yummy_truck_glb-soft \\
    --id yummy_truck_glb --height 78 --yaw-sign +1 --style soft

Then finalize with bake.py --finalize-only (updates sprites, anchors, manifest).

Official bake: --height 78 (stand height ≈ 42.3 px), yaw_sign +1.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
if str(_HERE.parent) not in sys.path:
    sys.path.insert(0, str(_HERE.parent))

import constants as C  # noqa: E402
import blender_bake as BB  # noqa: E402
import skinned as S  # noqa: E402

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

WHEELS = ["front_left", "front_right", "rear_left", "rear_right"]
EARS = ["left_ear", "right_ear"]
MIRRORS = ["left_mirror", "right_mirror"]


def _argv():
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1 :]
    return sys.argv[1:]


def F(clip, t, layers=(), **kw):
    d = dict(clip=clip, t=t, layers=list(layers))
    d.update(kw)
    return d


def build_frames(wheel_t):
    """Map the 13 game actions to embedded clips + light rigid motion.

    Clip names: rollout (Wheel Rollout), load (Loading Shelf),
    unload (Tip Unload), park (Fold mirrors), arrival (Arrival ear signal).
    """
    W = lambda a, **k: F("rollout", wheel_t(a), **k)
    ears_up = ("arrival", 0.25, EARS)
    fr = {
        "idle": [F("load", 0.0), F("load", 0.0, bob=-1)],
        "walk": [W(a, bob=b) for a, b in zip((0, 90, 180, 270), (0, 1, 0, 1))],
        "run": [
            W(a, bob=b, pitch=1.5)
            for a, b in zip((0, 60, 120, 180, 240, 300), (0, 1, 2, 0, 1, 2))
        ],
        "dash": [W(a, bob=b, pitch=4) for a, b in zip((0, 120, 240), (1, 2, 1))],
        "clean": [F("arrival", t) for t in (0.08, 0.17, 0.25, 0.33)],
        "fight": [
            W(0, pitch=3, fwd=-3, layers=[ears_up]),
            W(60, pitch=-5, fwd=6, layers=[ears_up]),
            W(90, pitch=-4, fwd=5, layers=[ears_up]),
            W(120, pitch=0, fwd=1),
        ],
        "checkout": [F("load", t) for t in (0.45, 0.75, 1.0)],
        "slip": [W(30, yawoff=14, roll=4), W(60, yawoff=-12, roll=-4)],
        "down": [F("park", 1.0)],
        "restock": [F("unload", t, box="bed") for t in (0.25, 0.42, 0.62)],
        "walk_carry": [W(a, bob=b, box="bed") for a, b in zip((0, 90, 180, 270), (0, 1, 0, 1))],
        "cast": [
            F("park", 0.0, layers=[("arrival", 0.17, EARS)], bob=1),
            F("park", 0.35, layers=[ears_up], bob=4),
            F("park", 0.7, layers=[("arrival", 0.33, EARS)], bob=2),
        ],
        "deliver": [F("load", 1.0, box="bed_rear"), F("load", 1.0, box="bed_end")],
    }
    for k, v in fr.items():
        if len(v) != len(C.POSES[k]):
            raise SystemExit(f"frame count mismatch for {k}: {len(v)} vs {len(C.POSES[k])}")
    return fr


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Bake yummy_truck_glb raw frames (Blender headless)")
    ap.add_argument("--glb", required=True)
    ap.add_argument("--out", required=True, help="Directory for raw frames and bake_meta.json")
    ap.add_argument("--id", default="yummy_truck_glb")
    ap.add_argument("--style", default=C.DEFAULT_STYLE, choices=C.STYLES)
    ap.add_argument("--height", type=float, default=78, help="Target texel height (official=78, ≈42.3 px)")
    ap.add_argument("--ss", type=int, default=C.SUPERSAMPLE)
    ap.add_argument("--facings", default="")
    ap.add_argument("--only", default="")
    ap.add_argument(
        "--yaw-sign",
        default="+1",
        help="Z-yaw sign; official yummy_truck_glb is +1 (cab faces movement).",
    )
    return ap.parse_args(argv if argv is not None else _argv())


def main():
    a = parse_args()
    facings = [int(s) for s in a.facings.split(",") if s.strip()] or list(range(C.FACINGS))
    only = {s for s in a.only.split(",") if s}
    out = Path(a.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path(a.glb).resolve()))
    S._discard_unskinned_meshes()
    arm = bpy.data.objects["MOTION_RIG"]
    S._mute_nla(arm)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]

    # rollout wheel-angle LUT (unwrapped, from the clip itself)
    act_roll = S._action_by_name("rollout")
    S._assign_action(arm, act_roll)
    f1 = act_roll.frame_range[1]
    samples = []
    prev = None
    acc = 0.0
    n_lut = 200
    for i in range(n_lut + 1):
        t = i / n_lut
        bpy.context.scene.frame_set(int(f1 * t), subframe=(f1 * t) % 1)
        q = arm.pose.bones["front_left"].rotation_quaternion
        ang = math.degrees(q.angle)
        if prev is not None:
            d = ang - prev
            acc += abs(d) if abs(d) < 90 else 0
        prev = ang
        samples.append((t, acc))
    total = samples[-1][1]

    def wheel_t(target):
        # Skip the slow start: sample the loop from the steady middle.
        target = target + 90.0
        for (t0, a0), (t1, a1) in zip(samples, samples[1:]):
            if a0 <= target <= a1 and a1 > a0:
                return t0 + (t1 - t0) * (target - a0) / (a1 - a0)
        return 1.0

    print("ROLLOUT total wheel deg", round(total, 1), flush=True)
    S._reset_pose(arm)

    mn, mx = S._eval_bbox(meshes)
    scale = a.height / (mx.z - mn.z)
    yaw_e = BB._make_empty("yaw", Vector((0, 0, 0)))
    lean_e = BB._make_empty("lean", Vector((0, 0, 0)), yaw_e)
    off_e = bpy.data.objects.new("offset", None)
    bpy.context.scene.collection.objects.link(off_e)
    off_e.parent = lean_e
    off_e.scale = (scale,) * 3
    off_e.location = (
        -(mn.x + mx.x) / 2 * scale,
        -(mn.y + mx.y) / 2 * scale,
        -mn.z * scale,
    )
    arm.parent = off_e
    bpy.context.view_layer.update()
    mn2, mx2 = S._eval_bbox(meshes)
    BB._flatten_materials()
    BB._setup_world_and_light(a.style)
    BB._setup_camera(a.ss)

    box = BB._make_hold_prop()
    box.scale = (2.2, 2.2, 2.2)

    def bb_of(prefix):
        sel = [o for o in meshes if o.name.startswith(prefix)]
        return S._eval_bbox(sel)

    dmn, dmx = bb_of("Cargo deck")

    def world_box(kind):
        zc = dmx.z + 4.0 * 2.2
        if kind == "bed":
            return Vector((0, (dmn.y + dmx.y) / 2, zc))
        if kind == "bed_rear":
            return Vector((0, dmx.y - 9.0, zc))
        if kind == "bed_end":
            return Vector((0, dmx.y - 1.0, zc))
        return None

    meta = dict(
        id=a.id,
        glb=str(Path(a.glb).resolve()),
        kind="skinned_vehicle",
        rig="MOTION_RIG",
        style=a.style,
        scale=scale,
        yaw_sign=a.yaw_sign,
        rollout_total_wheel_deg=total,
        source_dims_m=[round(v, 3) for v in (mx - mn)],
        texel_height=mx2.z - mn2.z,
        texel_width=mx2.x - mn2.x,
        texel_depth=mx2.y - mn2.y,
        disp=C.DISP,
        stand_height_px=(mx2.z - mn2.z) * C.DISP,
        fw=round((mx2.x - mn2.x) * C.DISP, 2),
        fh=round((mx2.y - mn2.y) * C.DISP, 2),
        ss=a.ss,
        blender=bpy.app.version_string,
        frames={},
    )
    frames_by_anim = build_frames(wheel_t)

    def pose_for(fr):
        captured = []
        for clip, t, bones in [(fr["clip"], fr["t"], None)] + [tuple(layer) for layer in fr["layers"]]:
            act = S._action_by_name(clip)
            S._assign_action(arm, act)
            ff = act.frame_range[1] * t
            bpy.context.scene.frame_set(int(ff), subframe=ff % 1)
            bpy.context.view_layer.update()
            captured.append(
                {
                    pb.name: pb.matrix_basis.copy()
                    for pb in arm.pose.bones
                    if bones is None or pb.name in bones
                }
            )
        arm.animation_data.action = None
        for cap in captured:
            for name, mat in cap.items():
                arm.pose.bones[name].matrix_basis = mat
        lean_e.location = (0, -fr.get("fwd", 0), fr.get("bob", 0))
        lean_e.rotation_quaternion = Euler(
            (
                math.radians(-fr.get("pitch", 0)) * -1,
                math.radians(fr.get("roll", 0)),
                math.radians(fr.get("yawoff", 0)),
            ),
            "XYZ",
        ).to_quaternion()
        bpy.context.view_layer.update()
        kind = fr.get("box")
        box.hide_render = kind is None
        if not kind:
            return
        box.parent = None
        box.matrix_world = Matrix.Identity(4)
        box.parent = arm
        box.parent_type = "BONE"
        box.parent_bone = "bed"
        target = world_box(kind)
        saved = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
        for pb in arm.pose.bones:
            pb.matrix_basis.identity()
        yq = yaw_e.rotation_quaternion.copy()
        lq = lean_e.rotation_quaternion.copy()
        ll = lean_e.location.copy()
        yaw_e.rotation_quaternion = (1, 0, 0, 0)
        lean_e.rotation_quaternion = (1, 0, 0, 0)
        lean_e.location = (0, 0, 0)
        bpy.context.view_layer.update()
        box.matrix_world = Matrix.LocRotScale(target, None, Vector((2.2,) * 3))
        bpy.context.view_layer.update()
        loc_local = box.matrix_local.copy()
        for name, mat in saved.items():
            arm.pose.bones[name].matrix_basis = mat
        yaw_e.rotation_quaternion = yq
        lean_e.rotation_quaternion = lq
        lean_e.location = ll
        box.matrix_local = loc_local
        bpy.context.view_layer.update()

    n = 0
    for anim, frames in frames_by_anim.items():
        meta["frames"][anim] = [
            {k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()}
            for f in frames
        ]
        if only and anim not in only:
            continue
        for fi, fr in enumerate(frames):
            for k in facings:
                yaw_e.rotation_quaternion = Quaternion(
                    (0, 0, 1), math.radians(C.applied_yaw(k, a.id, a.yaw_sign))
                )
                pose_for(fr)
                BB._render_to(out / "raw" / f"{a.id}_{anim}_{k}_{fi}.png", "EEVEE")
                n += 1
    (out / "bake_meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(
        "META",
        json.dumps(
            {k: meta[k] for k in ("scale", "texel_height", "texel_width", "texel_depth", "stand_height_px", "yaw_sign")}
        ),
        flush=True,
    )
    print("DONE", n, flush=True)


if __name__ == "__main__":
    main()
