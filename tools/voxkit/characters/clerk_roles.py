"""Role recolors of the accepted clerk_base body.

These are NOT full voxkit rebuilds.  `clerk_base.py` detects the cap and polo
by blue-channel tests (`b > r + 20`), so rebuilding a green / yellow / dark
uniform from the cobalt sheet would change geometry.  Role VOX are produced
by `tools/voxkit/recolor_clerk_roles.py`, which remaps garment voxels in the
accepted `godot/game/art/src/clerk_base.vox` and leaves occupancy unchanged.

Do not run `python3 tools/voxkit/build.py clerk_cashier` (etc.).

Uniform colours were sampled from the live v1.5 Q models (unique-colour
counts, z-bands) on 2026-11-30:

  cashier  polo+cap  (31, 78, 121)  catalog palette "clerk"
           cap dark  (20, 52, 86)   catalog palette "clerk_dark" (live hat brim)
  restock  polo+cap  (31, 107, 74)  catalog palette "clerk_stock"
  security polo      (36, 48, 42)   live torso uniform (same RGB as live pants)
           cap       (26, 18, 20)   live hat (catalog palette "hood")
  cleaner  polo+cap  (232, 195, 106) live vest and hat

Props deliberately omitted (Jackson 2026-11-30): mop, badge, apron, name-tag
geometry, hat-shape changes.  The accepted base already has a blank white
chest tag, white collar / cuffs / placket / cap logo, khaki pants and white
sneakers; those stay.
"""

# Flat target colours for polo / cap.  Shade variation is taken from the
# accepted clerk_base lighting (luminance relative to POLO_C / CAP_C).
ROLES = {
    "clerk_cashier": {
        "title_zh": "收銀店員",
        "polo": (31, 78, 121),
        "cap": (31, 78, 121),
        "cap_dk": (20, 52, 86),
        "sampled_from": "godot/game/art/src/_archive/clerk_v1.5_q/clerk_cashier.vox",
        "sample_notes": (
            "polo+hat body (31,78,121) 22,173 voxels, z 48-129; "
            "hat brim (20,52,86) 2,695 voxels, z 114-120. "
            "Light-blue name plate (126,203,255) at z 68-74 not applied."
        ),
    },
    "clerk_restock": {
        "title_zh": "補貨店員",
        "polo": (31, 107, 74),
        "cap": (31, 107, 74),
        "cap_dk": None,  # derived from cap × (CAP_DK luminance / CAP_C)
        "sampled_from": "godot/game/art/src/_archive/clerk_v1.5_q/clerk_restock.vox",
        "sample_notes": (
            "apron+hat (31,107,74) 19,446 voxels, z 50-129; no separate dark hat. "
            "Apron geometry not added."
        ),
    },
    "clerk_security": {
        "title_zh": "保安員",
        "polo": (36, 48, 42),
        "cap": (26, 18, 20),
        "cap_dk": None,
        "sampled_from": "godot/game/art/src/_archive/clerk_v1.5_q/clerk_security.vox",
        "sample_notes": (
            "torso uniform (36,48,42) 22,108 voxels, z 40-78 (same RGB as live pants); "
            "hat (26,18,20) 13,638 voxels, z 114-129. "
            "Gold badge (232,195,106) at z 66-72 not applied. "
            "Live shirt accent (200,212,197) left as the base white collar/placket."
        ),
    },
    "clerk_cleaner": {
        "title_zh": "清潔工",
        "polo": (232, 195, 106),
        "cap": (232, 195, 106),
        "cap_dk": None,
        "sampled_from": "godot/game/art/src/_archive/clerk_v1.5_q/clerk_cleaner.vox",
        "sample_notes": (
            "vest+hat (232,195,106) 19,386 voxels, z 50-129. "
            "Mop handle (92,64,51) and mop head (200,212,197) not applied."
        ),
    },
}

# Official flat colours on the accepted clerk_base (tools/voxkit/characters/clerk_base.py).
BASE_POLO = (35, 73, 157)
BASE_CAP = (36, 78, 168)
BASE_CAP_DK = (28, 62, 140)
