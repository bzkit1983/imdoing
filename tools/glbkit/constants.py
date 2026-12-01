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
SUPERSAMPLE = 3

# Game / Blender-after-glTF-import: X right-of-facing-you is character's left,
# +Y forward, +Z up. Camera ray into the scene:
VIEW = (0.0, -1.0, -1.0)
LIGHT = (-0.25, 0.55, 0.80)  # matches voxel_rig_bake.LIGHT before normalize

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

# Same poses as tools/voxel_rig_bake.py (degrees; bob in texels).
def _P(**kw):
    return kw


def _walk(leg, arm, bob, lean=0.0):
    return [
        _P(leg_l=leg, leg_r=-leg, arm_l=-arm, arm_r=arm, bob=0, lean=lean),
        _P(leg_l=0, leg_r=0, arm_l=0, arm_r=0, bob=bob, lean=lean),
        _P(leg_l=-leg, leg_r=leg, arm_l=arm, arm_r=-arm, bob=0, lean=lean),
        _P(leg_l=0, leg_r=0, arm_l=0, arm_r=0, bob=bob, lean=lean),
    ]


def _carry():
    return [dict(f, arm_l=70, arm_r=70, abd_l=-8, abd_r=-8) for f in _walk(16, 0, 2)]


POSES: dict[str, list[dict]] = {
    "idle": [_P(), _P(bob=-1, arm_l=2, arm_r=2, abd_l=2, abd_r=2)],
    "walk": _walk(18, 16, 2),
    "run": _walk(28, 28, 3, lean=7)
    + [
        _P(leg_l=32, leg_r=-32, arm_l=-30, arm_r=30, lean=9, bob=1),
        _P(leg_l=-32, leg_r=32, arm_l=30, arm_r=-30, lean=9, bob=3),
    ],
    "dash": [
        _P(lean=16, leg_l=-14, leg_r=-14, arm_l=-35, arm_r=-35, abd_l=8, abd_r=8),
        _P(lean=20, leg_l=-26, leg_r=10, arm_l=-45, arm_r=-30, abd_l=10, abd_r=10, bob=2),
        _P(lean=16, leg_l=10, leg_r=-26, arm_l=-30, arm_r=-45, abd_l=8, abd_r=8),
    ],
    "clean": [
        _P(lean=8, arm_r=30, arm_l=10),
        _P(lean=10, arm_r=50, arm_l=14),
        _P(lean=9, arm_r=38, arm_l=12, bob=1),
        _P(lean=10, arm_r=55, arm_l=14),
    ],
    "fight": [
        _P(lean=6, arm_l=55, arm_r=55),
        _P(lean=8, arm_l=85, arm_r=30),
        _P(lean=10, arm_l=30, arm_r=88),
        _P(lean=6, arm_l=55, arm_r=55),
    ],
    "checkout": [
        _P(arm_r=35),
        _P(arm_r=58, bob=1),
        _P(arm_r=48),
    ],
    "slip": [
        _P(leg_l=30, leg_r=-10, lean=-10, abd_l=35, abd_r=35, arm_l=-10, arm_r=25),
        _P(leg_l=40, leg_r=-18, lean=-16, abd_l=55, abd_r=50, arm_l=-15, arm_r=30, bob=-1),
    ],
    "down": [_P(fall=24, leg_l=8, leg_r=8, abd_l=28, abd_r=28, arm_l=-10, arm_r=-10, bob=-2)],
    "restock": [
        _P(lean=6, arm_l=55, arm_r=55),
        _P(lean=8, arm_l=80, arm_r=80),
        _P(lean=7, arm_l=68, arm_r=68, bob=1),
    ],
    "walk_carry": _carry(),
    "cast": [
        _P(abd_l=55, abd_r=55, arm_l=10, arm_r=10),
        _P(abd_l=95, abd_r=95, arm_l=15, arm_r=15, bob=2, lean=-4),
        _P(abd_l=60, abd_r=60, arm_l=10, arm_r=10),
    ],
    "deliver": [
        _P(lean=6, arm_r=70),
        _P(lean=8, arm_r=88),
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


def norm3(v):
    x, y, z = v
    n = math.sqrt(x * x + y * y + z * z) or 1.0
    return (x / n, y / n, z / n)
