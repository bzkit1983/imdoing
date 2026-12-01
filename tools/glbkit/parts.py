"""Name-based part classification for a multi-mesh character GLB (no skin)."""
from __future__ import annotations

import re

# Coarse groups (Phase 0) plus fine limb bones (Phase 1).
GROUPS = ("body", "head", "arm_l", "arm_r", "leg_l", "leg_r")
FINE_GROUPS = (
    "body", "head",
    "upper_l", "lower_l", "upper_r", "lower_r",
    "thigh_l", "shin_l", "foot_l", "thigh_r", "shin_r", "foot_r",
    "ignore",
)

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
_UPPER_ARM_SUB = ("short sleeve", "turned cuff")
_LOWER_ARM_SUB = ("forearm", "hand", "thumb")
_THIGH_SUB = ("trouser thigh",)
_SHIN_SUB = ("trouser shin", "trouser leg")  # unsplit leg treated as shin until split
_FOOT_SUB = ("work shoe",)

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


def _side(n: str) -> str | None:
    if n.startswith("l |") or n.startswith("l|") or n.startswith("l "):
        return "l"
    if n.startswith("r |") or n.startswith("r|") or n.startswith("r "):
        return "r"
    return None


def classify_fine(name: str) -> str:
    """Fine bone group: upper/lower arm, thigh/shin/foot, body, head, ignore."""
    n = _norm(name)
    if n in _NAME_ALIASES:
        return _NAME_ALIASES[n]
    if n == "world":
        return "ignore"
    side = _side(n)
    if side:
        if any(_has_token(n, s) for s in _UPPER_ARM_SUB):
            return f"upper_{side}"
        if any(_has_token(n, s) for s in _LOWER_ARM_SUB):
            return f"lower_{side}"
        if any(_has_token(n, s) for s in _THIGH_SUB):
            return f"thigh_{side}"
        if any(_has_token(n, s) for s in _FOOT_SUB):
            return f"foot_{side}"
        if any(_has_token(n, s) for s in _SHIN_SUB):
            return f"shin_{side}"
    if any(_has_token(n, s) for s in _HEAD_SUB):
        return "head"
    return "body"


def classify(name: str) -> str:
    """Coarse six-limb group, kept for intake / older callers."""
    g = classify_fine(name)
    if g.startswith("upper_") or g.startswith("lower_"):
        return "arm_" + g[-1]
    if g.startswith("thigh_") or g.startswith("shin_") or g.startswith("foot_"):
        return "leg_" + g[-1]
    return g


def _self_check() -> None:
    cases = {
        "L | forearm and hand_export": "lower_l",
        "R | forearm and hand": "lower_r",
        "L | short sleeve": "upper_l",
        "L | turned cuff": "upper_l",
        "L | thumb": "lower_l",
        "L | trouser thigh": "thigh_l",
        "R | trouser shin_export": "shin_r",
        "L | trouser leg": "shin_l",
        "R | work shoe": "foot_r",
        "L | ear": "head",
        "R | ear.001": "head",
        "Headset | earpiece_export": "head",
        "Headset | communication lead": "head",
        "Face": "head",
        "Poplin shirt": "body",
        "WORLD": "ignore",
        "Cylinder.001": "head",
    }
    for name, want in cases.items():
        got = classify_fine(name)
        if got != want:
            raise AssertionError(f"classify_fine({name!r}) = {got!r}, expected {want!r}")
        coarse = classify(name)
        if want in ("head", "body", "ignore"):
            assert coarse == want
        elif want.startswith("upper_") or want.startswith("lower_"):
            assert coarse == "arm_" + want[-1], (name, coarse)
        else:
            assert coarse == "leg_" + want[-1], (name, coarse)


_self_check()
