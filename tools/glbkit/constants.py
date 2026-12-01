"""Shared bake contract for GLB → sprite (same numbers as tools/voxel_rig_bake.py)."""
from __future__ import annotations

import math

FACINGS = 16
SIDE_CARDINAL_BIAS_DEG = 20.0
CANVAS_R = 96
CANVAS_TOP = 185
CANVAS_W = 2 * CANVAS_R
CANVAS_H = CANVAS_TOP + CANVAS_R  # 281
DISP = 0.542
# Alan live pack is 60×48×117; stand height ≈ 117 * disp = 63.414 px.
ALAN_GRID_H = 117
ALAN_GRID_W = 60
ALAN_GRID_D = 48
# player_remake live pack is 128 voxels tall; stand height ≈ 128 * disp = 69.376 px.
PLAYER_GRID_H = 128
SUPERSAMPLE = 3

# Game / Blender-after-glTF-import: X right-of-facing-you is character's left,
# +Y forward, +Z up. Camera ray into the scene:
VIEW = (0.0, -1.0, -1.0)
LIGHT = (-0.25, 0.55, 0.80)  # matches voxel_rig_bake.LIGHT before normalize

# Mild X/Y shrink of the hair volume only (height unchanged) to tighten the
# idle silhouette. 1.0 = off.
HAIR_XZ_SCALE = 0.88

ANIMS_FPS = {
    "idle": 2,
    "walk": 8,
    "run": 12,
    "dash": 14,
    "clean": 8,
    "fight": 12,
    "checkout": 6,
    "slip": 6,
    "down": 1,
    "restock": 6,
    "walk_carry": 8,
    "cast": 8,
    "deliver": 6,
}

# Pose keys (degrees; bob in texels), relative to the GLB A-pose rest:
#   arm_l/r, abd_l/r  — upper-arm pitch (rx) and abduction (ry; right is negated)
#   elb_l/r           — elbow flex (local rx on the forearm)
#   leg_l/r           — thigh pitch (rx)
#   knee_l/r          — knee flex (local rx on the shin)
#   lean, fall, bob   — waist lean, root fall, vertical bob
#   prop              — "box" to show the held-item cube
#   prop_loc          — (x,y,z) of the box in the body empty's local space


def _P(**kw):
    return kw


def _walk(leg, arm, bob, lean=0.0, elb=-28, knee_pass=32, knee_stand=6):
    """4-frame walk/run. Elbow flex is negative so hands come forward (face is -Y).
    When the left leg is forward, the left arm goes back (positive pitch) and the
    right arm comes forward (negative pitch).
    """
    return [
        _P(leg_l=leg, leg_r=-leg, knee_l=knee_stand, knee_r=knee_pass,
           arm_l=arm, arm_r=-arm, elb_l=elb, elb_r=elb, abd_l=4, abd_r=4,
           bob=0, lean=lean),
        _P(leg_l=0, leg_r=0, knee_l=int(knee_pass * 0.55), knee_r=int(knee_pass * 0.55),
           arm_l=0, arm_r=0, elb_l=elb, elb_r=elb, abd_l=4, abd_r=4,
           bob=bob, lean=lean),
        _P(leg_l=-leg, leg_r=leg, knee_l=knee_pass, knee_r=knee_stand,
           arm_l=-arm, arm_r=arm, elb_l=elb, elb_r=elb, abd_l=4, abd_r=4,
           bob=0, lean=lean),
        _P(leg_l=0, leg_r=0, knee_l=int(knee_pass * 0.55), knee_r=int(knee_pass * 0.55),
           arm_l=0, arm_r=0, elb_l=elb, elb_r=elb, abd_l=4, abd_r=4,
           bob=bob, lean=lean),
    ]


def _carry():
    # Both hands hold a box in front of the chest; legs still walk.
    frames = []
    for f in _walk(16, 0, 2, lean=4, elb=-85, knee_pass=26, knee_stand=8):
        g = dict(f)
        g.update(arm_l=-16, arm_r=-16, abd_l=10, abd_r=10, elb_l=-85, elb_r=-85,
                 prop="box", prop_loc=(0.0, -10.0, 30.0))
        frames.append(g)
    return frames


POSES: dict[str, list[dict]] = {
    # Hands slightly forward of the hips, soft knee ease, breathe.
    "idle": [
        _P(arm_l=-8, arm_r=-8, abd_l=6, abd_r=6, elb_l=-32, elb_r=-32, knee_l=4, knee_r=4),
        _P(arm_l=-10, arm_r=-10, abd_l=6, abd_r=6, elb_l=-34, elb_r=-34, knee_l=5, knee_r=5, bob=-1),
    ],
    "walk": _walk(18, 16, 2, elb=-28, knee_pass=32, knee_stand=6),
    "run": _walk(24, 20, 3, lean=7, elb=-36, knee_pass=48, knee_stand=10) + [
        _P(leg_l=28, leg_r=-28, knee_l=10, knee_r=52,
           arm_l=22, arm_r=-22, elb_l=-40, elb_r=-40, abd_l=4, abd_r=4,
           lean=9, bob=1),
        _P(leg_l=-28, leg_r=28, knee_l=52, knee_r=10,
           arm_l=-22, arm_r=22, elb_l=-40, elb_r=-40, abd_l=4, abd_r=4,
           lean=9, bob=3),
    ],
    # Arms pump back (positive pitch) with a bent elbow.
    "dash": [
        _P(lean=14, leg_l=-12, leg_r=-8, knee_l=18, knee_r=40,
           arm_l=26, arm_r=14, elb_l=-55, elb_r=-45, abd_l=6, abd_r=6, bob=0),
        _P(lean=16, leg_l=-22, leg_r=8, knee_l=14, knee_r=50,
           arm_l=30, arm_r=10, elb_l=-60, elb_r=-50, abd_l=8, abd_r=6, bob=2),
        _P(lean=14, leg_l=8, leg_r=-22, knee_l=50, knee_r=14,
           arm_l=10, arm_r=30, elb_l=-50, elb_r=-60, abd_l=6, abd_r=8, bob=0),
    ],
    # Right hand wipes in front of the chest / counter.
    "clean": [
        _P(lean=6, arm_r=-28, arm_l=-8, abd_r=12, abd_l=4, elb_r=-70, elb_l=-24,
           knee_l=4, knee_r=4),
        _P(lean=8, arm_r=-34, arm_l=-8, abd_r=14, abd_l=4, elb_r=-62, elb_l=-24,
           knee_l=4, knee_r=4),
        _P(lean=7, arm_r=-30, arm_l=-8, abd_r=10, abd_l=4, elb_r=-74, elb_l=-24,
           knee_l=4, knee_r=4, bob=1),
        _P(lean=8, arm_r=-36, arm_l=-8, abd_r=16, abd_l=4, elb_r=-58, elb_l=-24,
           knee_l=4, knee_r=4),
    ],
    # Guard then alternate jabs going FORWARD, fists at chest height.
    "fight": [
        _P(lean=4, arm_l=-22, arm_r=-22, abd_l=14, abd_r=14, elb_l=-85, elb_r=-85,
           knee_l=8, knee_r=8),
        _P(lean=8, arm_l=-40, arm_r=-18, abd_l=6, abd_r=14, elb_l=-20, elb_r=-85,
           knee_l=6, knee_r=12, bob=1),
        _P(lean=8, arm_l=-18, arm_r=-42, abd_l=14, abd_r=6, elb_l=-85, elb_r=-18,
           knee_l=12, knee_r=6, bob=1),
        _P(lean=4, arm_l=-22, arm_r=-22, abd_l=14, abd_r=14, elb_l=-85, elb_r=-85,
           knee_l=8, knee_r=8),
    ],
    # Right hand reaches forward over the counter at mid-torso.
    "checkout": [
        _P(arm_r=-28, abd_r=8, elb_r=-55, arm_l=-6, abd_l=4, elb_l=-22, knee_l=4, knee_r=4),
        _P(arm_r=-34, abd_r=10, elb_r=-45, arm_l=-6, abd_l=4, elb_l=-22, knee_l=4, knee_r=4, bob=1),
        _P(arm_r=-30, abd_r=8, elb_r=-50, arm_l=-6, abd_l=4, elb_l=-22, knee_l=4, knee_r=4),
    ],
    "slip": [
        _P(leg_l=22, leg_r=-8, knee_l=18, knee_r=28, lean=-8,
           arm_l=8, arm_r=-16, abd_l=16, abd_r=16, elb_l=-40, elb_r=-50),
        _P(leg_l=28, leg_r=-12, knee_l=20, knee_r=36, lean=-12,
           arm_l=10, arm_r=-20, abd_l=20, abd_r=18, elb_l=-44, elb_r=-52, bob=-1),
    ],
    # Squat / crumple at hips and knees, not a rigid root fold.
    "down": [
        _P(lean=28, fall=4, leg_l=20, leg_r=18, knee_l=95, knee_r=100,
           arm_l=-8, arm_r=5, abd_l=16, abd_r=20, elb_l=-55, elb_r=-70, bob=-6),
    ],
    # f0: hold item in front of the chest; f1: reach a mid/high shelf
    # (hands stay on-canvas); f2: place / settle. Box loc is raised so it
    # reads at chest height in the 45° view.
    "restock": [
        _P(lean=4, arm_l=-16, arm_r=-16, abd_l=10, abd_r=10, elb_l=-85, elb_r=-85,
           knee_l=4, knee_r=4, prop="box", prop_loc=(0.0, -10.0, 30.0)),
        _P(lean=6, arm_l=-12, arm_r=-28, abd_l=8, abd_r=8, elb_l=-70, elb_r=-60,
           knee_l=4, knee_r=4, bob=1, prop="box", prop_loc=(2.0, -9.0, 42.0)),
        _P(lean=5, arm_l=-16, arm_r=-18, abd_l=10, abd_r=10, elb_l=-80, elb_r=-80,
           knee_l=4, knee_r=4, prop="box", prop_loc=(0.0, -10.0, 34.0)),
    ],
    "walk_carry": _carry(),
    # Hands push forward at chest height, not a full T-pose.
    "cast": [
        _P(arm_l=-14, arm_r=-14, abd_l=22, abd_r=22, elb_l=-42, elb_r=-42,
           lean=-2, knee_l=6, knee_r=6),
        _P(arm_l=-18, arm_r=-18, abd_l=28, abd_r=28, elb_l=-36, elb_r=-36,
           lean=-4, knee_l=8, knee_r=8, bob=2),
        _P(arm_l=-16, arm_r=-16, abd_l=24, abd_r=24, elb_l=-40, elb_r=-40,
           lean=-2, knee_l=6, knee_r=6),
    ],
    # Hands extend FORWARD holding the item at chest height.
    "deliver": [
        _P(lean=6, arm_l=-12, arm_r=-28, abd_l=6, abd_r=8, elb_l=-50, elb_r=-35,
           knee_l=4, knee_r=4, prop="box", prop_loc=(2.0, -12.0, 32.0)),
        _P(lean=8, arm_l=-14, arm_r=-32, abd_l=6, abd_r=8, elb_l=-46, elb_r=-28,
           knee_l=4, knee_r=4, prop="box", prop_loc=(2.0, -14.0, 32.0)),
    ],
}

STYLES = ("soft", "ao", "flat")
DEFAULT_STYLE = "soft"


def facing_yaw(k: int) -> float:
    deg = k * 360.0 / FACINGS
    if k == FACINGS // 4:
        deg -= SIDE_CARDINAL_BIAS_DEG
    elif k == 3 * FACINGS // 4:
        deg += SIDE_CARDINAL_BIAS_DEG
    return deg


# Z-yaw applied at bake time is yaw_sign * facing_yaw(k). This is a rotation,
# not a mesh mirror, so left/right laterality (scanner, badge, bats) is kept.
# Default -1 is the existing alan_glb / voxel-aligned convention (k=4 faces
# screen-left). player_glb uses +1 so the sprite faces its movement direction
# (k=4 / Vector2.RIGHT faces screen-right; k=0 front and k=8 back unchanged). yummy_truck_glb also uses +1 so the cab faces the movement direction.
DEFAULT_YAW_SIGN = -1
YAW_SIGN_BY_ID = {
    "player_glb": 1,
    "yummy_truck_glb": 1,
}


def yaw_sign_for(char_id: str, override=None) -> int:
    if override is not None and override != "":
        sign = int(override)
        if sign not in (-1, 1):
            raise ValueError(f"yaw_sign must be -1 or +1, got {override!r}")
        return sign
    return int(YAW_SIGN_BY_ID.get(str(char_id), DEFAULT_YAW_SIGN))


def applied_yaw(k: int, char_id: str = "", override=None) -> float:
    return yaw_sign_for(char_id, override) * facing_yaw(k)


def norm3(v):
    x, y, z = v
    n = math.sqrt(x * x + y * y + z * z) or 1.0
    return (x / n, y / n, z / n)
