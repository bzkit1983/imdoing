"""Name-based part classification for a multi-mesh character GLB (no skin)."""
from __future__ import annotations

import re

# Pivot / deform groups, matching the voxel rig's six labels plus head.
GROUPS = ("body", "head", "arm_l", "arm_r", "leg_l", "leg_r")

_HEAD_SUB = (
    "face",
    "hair",
    "ear",
    "eyebrow",
    "cheek",
    "pupil",
    "sclera",
    "catchlight",
    "smile",
    "button nose",
    "headset | earpiece",
    "headset | communication lead",
)
_ARM_SUB = ("forearm", "hand", "thumb", "short sleeve", "turned cuff")
_LEG_SUB = ("trouser leg", "work shoe")

# Blender glTF import may uniquify names (Jackson sample earpiece → Cylinder.001).
_NAME_ALIASES = {
    "cylinder.001": "head",
    "cylinder": "head",
}


def _norm(name: str) -> str:
    n = name.strip()
    n = re.sub(r"_export$", "", n, flags=re.I)
    return n.lower()


def _has_token(n: str, token: str) -> bool:
    """Substring match with non-letter boundaries so 'ear' does not hit 'forearm'."""
    pat = r"(^|[^a-z0-9])" + re.escape(token) + r"([^a-z0-9]|$)"
    return re.search(pat, n) is not None


def classify(name: str) -> str:
    n = _norm(name)
    if n in _NAME_ALIASES:
        return _NAME_ALIASES[n]
    if n == "world":
        return "ignore"
    side = (
        "arm_l" if n.startswith("l |") or n.startswith("l|") else
        ("arm_r" if n.startswith("r |") or n.startswith("r|") else None)
    )
    # Limbs first: 'L | forearm and hand' must not fall through to head via 'ear'.
    if side:
        if any(_has_token(n, s) for s in _ARM_SUB):
            return side
        if any(_has_token(n, s) for s in _LEG_SUB):
            return "leg_l" if side.endswith("_l") else "leg_r"
    if any(_has_token(n, s) for s in _LEG_SUB) and n.startswith("l"):
        return "leg_l"
    if any(_has_token(n, s) for s in _LEG_SUB) and n.startswith("r"):
        return "leg_r"
    if any(_has_token(n, s) for s in _HEAD_SUB):
        return "head"
    return "body"


def _self_check() -> None:
    cases = {
        "L | forearm and hand_export": "arm_l",
        "R | forearm and hand": "arm_r",
        "L | ear": "head",
        "R | ear.001": "head",
        "Headset | earpiece_export": "head",
        "Headset | communication lead": "head",
        "L | short sleeve": "arm_l",
        "L | trouser leg": "leg_l",
        "R | work shoe": "leg_r",
        "Face": "head",
        "Poplin shirt": "body",
        "WORLD": "ignore",
        "Cylinder.001": "head",
    }
    for name, want in cases.items():
        got = classify(name)
        if got != want:
            raise AssertionError(f"classify({name!r}) = {got!r}, expected {want!r}")


_self_check()
