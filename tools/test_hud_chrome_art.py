#!/usr/bin/env python3
"""Static contract for categorized Cozy Ops HUD chrome pack + player/world/panel wiring."""

from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD_ART_DIR = ROOT / "godot/game/art/ui/hud"
SCRIPTS = ROOT / "godot/game/scripts"

EXPECTED_PNGS: dict[str, tuple[int, int]] = {
    "pause_fab.png": (128, 128),
    "player/bag_well.png": (160, 160),
    "player/carry_focus.png": (96, 96),
    "player/carry_well.png": (96, 96),
    "player/skill_well.png": (160, 160),
    "player/skill_well_focus.png": (160, 160),
    "player/radial_cancel.png": (128, 128),
    "player/stam_track.png": (192, 32),
    "player/stam_fill.png": (192, 32),
    "player/stam_fill_low.png": (192, 32),
    "world/mood_badge_pill.9.png": (128, 48),
    "world/world_tag_pill.9.png": (160, 56),
    "world/world_count_chip.9.png": (96, 40),
    "panels/closeout_panel.9.png": (512, 320),
    "panels/closeout_card.9.png": (320, 240),
}


def inspect_png_ihdr(path: Path) -> tuple[int, int, int]:
    data = path.read_bytes()
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError(f"not a valid PNG: {path}")
    w, h, _bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    return w, h, color_type


def main() -> int:
    errors: list[str] = []

    readme = HUD_ART_DIR / "README.md"
    if not readme.exists():
        errors.append("missing art/ui/hud/README.md asset catalog")

    for rel, (ew, eh) in EXPECTED_PNGS.items():
        p = HUD_ART_DIR / rel
        if not p.exists():
            errors.append(f"missing HUD chrome asset: {p.relative_to(ROOT)}")
            continue
        try:
            w, h, color_type = inspect_png_ihdr(p)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if (w, h) != (ew, eh):
            errors.append(f"{rel}: expected {ew}x{eh}, got {w}x{h}")
        if color_type != 6:
            errors.append(f"{rel}: expected RGBA color_type=6, got {color_type}")

    wiring_checks = [
        (SCRIPTS / "ui/hud_chrome_art.gd", ['"bag_well"', '"carry_focus"', '"skill_well"', '"stam_track"', '"pause_fab"', '"mood_badge_pill"', '"world_tag_pill"', '"world_count_chip"', '"closeout_panel"', '"closeout_card"', "draw_nine_slice_2x"]),
        (SCRIPTS / "ui/world_tag_label.gd", ["HudChromeArt", "draw_world_tag_pill", "setup_tag"]),
        (SCRIPTS / "host/world_build.gd", ["WorldTagLabelScript", "caption_tag"]),
        (SCRIPTS / "player/player_bag_diamond.gd", ["HudChromeArt", '"bag_well"']),
        (SCRIPTS / "player/player_carry_strip.gd", ["HudChromeArt", '"carry_focus"', '"carry_well"', "draw_count_chip"]),
        (SCRIPTS / "player/player_floor_bars.gd", ["HudChromeArt", '"stam_track"', '"stam_fill"', '"stam_fill_low"']),
        (SCRIPTS / "player/player_skill_pips.gd", ["HudChromeArt", '"skill_well"', '"skill_well_focus"']),
        (SCRIPTS / "skill_menu.gd", ["HudChromeArt", '"radial_cancel"', '"skill_well"', '"skill_well_focus"']),
        (SCRIPTS / "hud.gd", ["HudChromeArt", '"pause_fab"', '"closeout_panel"', '"closeout_card"']),
        (SCRIPTS / "customer/customer_mood_badge.gd", ["HudChromeArt", "draw_nine_slice_pill", '"mood.shop"', '"mood.picking"', '"mood.thief"']),
        (SCRIPTS / "customer.gd", ["CustomerMoodBadge", "_mood_badge.sync"]),
    ]
    for path, needles in wiring_checks:
        if not path.exists():
            errors.append(f"missing script: {path.relative_to(ROOT)}")
            continue
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            if needle not in text:
                errors.append(f"{path.relative_to(ROOT)} missing {needle}")

    cust_lines = len((SCRIPTS / "customer.gd").read_text(encoding="utf-8").splitlines())
    if cust_lines > 2800:
        errors.append(f"customer.gd exceeds monolith ceiling 2800 ({cust_lines} lines)")

    if errors:
        print("FAIL")
        for e in errors:
            print(" ", e)
        return 1
    print(f"OK Cozy HUD chrome art ({len(EXPECTED_PNGS)} categorized RGBA PNGs + wiring; customer.gd={cust_lines}L)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
