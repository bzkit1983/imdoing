#!/usr/bin/env python3
"""Static contracts for story_slot state machine (#161) + SAVE_VERSION 11 (#165)."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
errs: list[str] = []


def need(cond: bool, msg: str) -> None:
    if not cond:
        errs.append(msg)


GS = (ROOT / "godot/game/scripts/game_state.gd").read_text(encoding="utf-8")
RULES = (ROOT / "godot/game/scripts/story/story_rules.gd").read_text(encoding="utf-8")
STATE = (ROOT / "godot/game/scripts/story/story_state.gd").read_text(encoding="utf-8")
DEMO = (ROOT / "godot/game/scripts/demo.gd").read_text(encoding="utf-8")
PAGES = (ROOT / "godot/game/scripts/prep/prep_pages.gd").read_text(encoding="utf-8")
DEBUG = (ROOT / "godot/game/scripts/prep/story_debug.gd").read_text(encoding="utf-8")
MENU = (ROOT / "godot/game/scripts/prep_menu.gd").read_text(encoding="utf-8")
STRINGS = (ROOT / "godot/game/locale/strings.csv").read_text(encoding="utf-8")
SAVE_DOC = (ROOT / "docs/systemdesign/savesystem.md").read_text(encoding="utf-8")
CH01 = (ROOT / "docs/systemdesign/story/chapter-01.md").read_text(encoding="utf-8")
CH02 = (ROOT / "docs/systemdesign/story/chapter-02.md").read_text(encoding="utf-8")

need(re.search(r"const SAVE_VERSION := 11\b", GS) is not None, "SAVE_VERSION must be 11")
need("story_slot" in GS and "story_flags" in GS and "theme_run_flags" in GS, "story save fields on GameState")
need("story_blocked" in GS and "completed_story_packs" in GS, "story_blocked / completed_story_packs")
need("StoryState.begin_story" in GS, "scenario prologue begins story")
need("StoryState.clear_story" in GS, "apply_scenario clears story")
need('data.get("story_slot", "")' in GS, "from_dict defaults empty story_slot")
need('"story_slot": String(story_slot)' in GS or '"story_slot": String(story_slot)' in GS, "to_dict writes story_slot")

need('SLOT_PROLOGUE := "prologue"' in RULES, "prologue slot id")
need('SLOT_THEME_SELECT := "theme_select"' in RULES, "theme_select slot")
need('SLOT_DAILY_LOOP := "daily_loop"' in RULES, "daily_loop slot")
need("FLAG_CH01_PLACEHOLDER" in RULES and "FLAG_CH02_PLACEHOLDER" in RULES, "ch1/ch2 placeholder flags")
need("EA_BINDABLE_THEMES" in RULES and "theme_historic" in RULES, "EA only historic bindable")

need("func begin_story" in STATE or "static func begin_story" in STATE, "begin_story")
need("try_advance_after_settle" in STATE, "settle advance hook")
need("bind_theme" in STATE and "can_bind_theme" in STATE, "theme bind API")
need("set_blocked" in STATE, "story_blocked setter")
need("debug_force_advance" in STATE, "TEST force advance")
need("story_blocked" in STATE and "return false" in STATE, "blocked prevents advance")

need("StoryState.try_advance_after_settle" in DEMO, "demo finish_day advances story")
need("StoryRules.pack_id_for_slot" in DEMO, "day tasks respect story pack")
need("story_slot) == StoryRules.SLOT_PROLOGUE" in GS or 'story_slot) == StoryRules.SLOT_PROLOGUE' in GS
    or 'String(story_slot) == StoryRules.SLOT_PROLOGUE' in GS,
    "prologue gates include story_slot")

need("_test_story" in PAGES and "test_story" in PAGES, "prep test_story page")
need("prep.home.test_story" in STRINGS, "i18n hub label")
need("prep.story.force_advance" in STRINGS, "i18n force advance")
need("StoryDebug.apply" in MENU, "prep_menu delegates story debug")
need("story_mark_clear" in DEBUG and "story_bind_historic" in DEBUG, "story debug actions")

need("SAVE_VERSION` **11**" in SAVE_DOC or "SAVE_VERSION = 11" in SAVE_DOC or "SAVE_VERSION` **11**" in SAVE_DOC
    or "| 11 |" in SAVE_DOC,
    "savesystem documents v11")
need("story_slot" in SAVE_DOC and "completed_story_packs" in SAVE_DOC, "savesystem lists story fields")
need("placeholder_clear" in CH01 or "佔位" in CH01, "chapter-01 notes placeholder clear")
need("placeholder_clear" in CH02 or "佔位" in CH02, "chapter-02 notes placeholder clear")

## Transition table sanity (string literals in rules).
need('SLOT_PROLOGUE:\n\t\t\treturn SLOT_CHAPTER_01' in RULES.replace("\r\n", "\n")
    or "return SLOT_CHAPTER_01" in RULES,
    "prologue → chapter_01")
need("return SLOT_THEME_SELECT" in RULES, "chapter_02 → theme_select")
need("return SLOT_DAILY_LOOP" in RULES, "chapter_03 → daily_loop")

## Bind only historic
need("can_bind_theme" in RULES, "rules can_bind_theme")
need("EA_BINDABLE_THEMES.has" in RULES or "EA_BINDABLE_THEMES" in RULES, "whitelist check")

if errs:
    print("FAIL test_story_slot")
    for e in errs:
        print(" -", e)
    raise SystemExit(1)
print("ok: story_slot / SAVE_VERSION 11 contracts")
