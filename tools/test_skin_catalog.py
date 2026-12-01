#!/usr/bin/env python3
"""Static contracts for Look-page SkinCatalog (data-driven appearance list)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "godot/game/scripts/session/skin_catalog.gd"
PAGES = ROOT / "godot/game/scripts/prep/prep_pages.gd"
MENU = ROOT / "godot/game/scripts/prep_menu.gd"
VIEW = ROOT / "godot/game/scripts/player/player_view.gd"
GS = ROOT / "godot/game/scripts/game_state.gd"
STRINGS = ROOT / "godot/game/locale/strings.csv"
MANIFEST = ROOT / "godot/game/art/sprites/anim_manifest.json"
APPEAR = ROOT / "docs/systemdesign/appearance.md"

PLAYER_ANIMS = [
    "idle",
    "walk",
    "walk_carry",
    "run",
    "dash",
    "clean",
    "fight",
    "checkout",
    "slip",
    "down",
    "restock",
    "cast",
    "deliver",
]
REQUIRED_NEW = [
    "thief_remake",
    "thief_sengoku_remake",
    "clerk_cashier",
    "clerk_restock",
    "clerk_security",
    "clerk_cleaner",
    "player_alt3_remake",
    "player_remake",
    "customer_remake",
    "customer_sengoku_samurai_remake",
    "customer_sengoku_civilian_remake",
    "customer_sengoku_merchant_remake",
    "alan_glb",
    "player_glb",
    "yummy_truck_glb",
]
PENDING_EXPECTED = [
    "player_sengoku",
]

errs: list[str] = []
notes: list[str] = []


def need(cond: bool, msg: str) -> None:
    if not cond:
        errs.append(msg)


def parse_dict_array(src: str, const_name: str) -> list[dict[str, str]]:
    m = re.search(
        rf"const {const_name}: Array\[Dictionary\] = \[([\s\S]*?)\]",
        src,
    )
    need(m is not None, f"missing {const_name}")
    if m is None:
        return []
    rows: list[dict[str, str]] = []
    for raw in re.finditer(r"\{([^}]*)\}", m.group(1)):
        item: dict[str, str] = {}
        for km in re.finditer(r'"(\w+)":\s*"([^"]*)"', raw.group(1)):
            item[km.group(1)] = km.group(2)
        if item.get("id"):
            rows.append(item)
    return rows


def main() -> int:
    src = CATALOG.read_text(encoding="utf-8")
    pages = PAGES.read_text(encoding="utf-8")
    menu = MENU.read_text(encoding="utf-8")
    view = VIEW.read_text(encoding="utf-8")
    gs = GS.read_text(encoding="utf-8")
    appear = APPEAR.read_text(encoding="utf-8")
    strings = STRINGS.read_text(encoding="utf-8")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    chars: dict = manifest.get("characters", {})

    entries = parse_dict_array(src, "ENTRIES")
    pending = parse_dict_array(src, "PENDING_ENTRIES")
    ids = [e["id"] for e in entries]
    pending_ids = [e["id"] for e in pending]

    need(len(entries) >= 12, f"ENTRIES too short: {ids}")
    need("player" in ids and ids[0] == "player", "first ENTRIES id must be player")
    for sid in REQUIRED_NEW:
        need(sid in ids, f"ENTRIES missing baked id {sid}")
        need(sid not in pending_ids, f"{sid} should not also be PENDING")
    for sid in PENDING_EXPECTED:
        need(sid in pending_ids, f"PENDING_ENTRIES missing {sid}")
        need(sid not in ids, f"unbaked {sid} must not be in ENTRIES")
    need("clerk_base" not in ids, "clerk_base is preview/source and stays out of Look")
    need("thief" not in ids and "thief_sengoku" not in ids, "live thief ids stay off the Look list")

    keys = {line.split(",", 1)[0] for line in strings.splitlines() if line.strip()}
    for e in entries:
        need("name_key" in e and "fallback" in e, f"entry {e.get('id')} needs name_key + fallback")
        key = e.get("name_key", "")
        need(key in keys, f"strings.csv missing {key}")

    fb_m = re.search(r"const FALLBACK_OK_IDS: Array\[String\] = \[([^\]]*?)\]", src, re.S)
    need(fb_m is not None, "missing FALLBACK_OK_IDS")
    fallback_ok = set(re.findall(r'"([^"]+)"', fb_m.group(1) if fb_m else ""))

    missing_report: list[str] = []
    for e in entries:
        sid = e["id"]
        pack = chars.get(sid, {})
        need(isinstance(pack, dict) and "idle" in pack, f"{sid} has no baked idle in anim_manifest")
        missing = [a for a in PLAYER_ANIMS if a not in pack]
        if missing:
            missing_report.append(f"{sid}: missing {', '.join(missing)}")
            need(
                sid in fallback_ok,
                f"{sid} missing player anims {missing} but is not in FALLBACK_OK_IDS",
            )
            need("walk" in pack or "idle" in pack, f"{sid} allowed fallback but has neither walk nor idle")
        elif sid in fallback_ok:
            notes.append(f"{sid} is in FALLBACK_OK_IDS but now has the full player anim set")
        need("walk" in pack, f"{sid} has no walk (needed for locomotion fallback)")
    for line in missing_report:
        notes.append(line)

    for sid in pending_ids:
        pack = chars.get(sid, {})
        need("idle" not in pack, f"pending {sid} already has idle; move it to ENTRIES")

    need(
        "SkinCatalog.unlocked_entries" in pages and "set_skin" in pages,
        "prep_pages._look must iterate SkinCatalog.unlocked_entries (data-driven)",
    )
    need("_set_host_skin" in menu and "SkinCatalog.normalize" in menu, "prep_menu still writes skin_id via catalog")
    need("SkinCatalog.resolve_player_anim" in view, "player_view must resolve missing player anims")
    need(re.search(r"const SAVE_VERSION := 11\b", gs) is not None, "do not bump SAVE_VERSION for new skin ids")
    need('"skin_id": _normalized_skin_id()' in gs, "GameState.to_dict still writes existing skin_id")
    need("PENDING_ENTRIES" in appear and "不升 `SAVE_VERSION`" in appear, "appearance.md must list pending ids and no version bump")
    need("thief_remake" in appear and "player_remake" in appear, "appearance.md lists new and pending ids")
    need("player_alt3_remake" in ids, "player_alt3_remake stays selectable in Look")
    need("character_standard_id" in appear and "`player_alt3`" in appear, "appearance.md notes character_standard_id stays player_alt3")

    need("const Vox = preload(" in src and 'res://scripts/voxel_sprite.gd' in src, "Vox must be const-preloaded once")
    need(not re.search(r"\bload\(\s*\"res://scripts/voxel_sprite", src), "do not load() voxel_sprite.gd per call")
    # Loc.t(name_key) must appear before Chinese fallback in id_fallback_label.
    lab = src[src.find("static func id_fallback_label"): src.find("static func has_idle")]
    need("Loc.t(key)" in lab, "id_fallback_label must try Loc.t")
    need(lab.find("Loc.t(key)") < lab.find('e.get("fallback"'), "id_fallback_label must try Loc.t before Chinese fallback")
    need("SkinCatalog.display_name" in pages and "id_fallback_label" not in pages, "Look UI must use display_name, not id_fallback_label")
    need("id_fallback_label" not in menu, "prep_menu must not call id_fallback_label")

    if notes:
        print("missing player anims (falls back to walk/idle):")
        for n in notes:
            print(" ", n)
    else:
        print("all ENTRIES skins have the full player anim set")
    print(f"selectable={ids}")
    print(f"pending={pending_ids}")

    if errs:
        print("FAIL")
        for e in errs:
            print(" ", e)
        return 1
    print(f"OK skin catalog ({len(ids)} selectable, {len(pending_ids)} pending)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
