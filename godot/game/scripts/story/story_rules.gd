extends RefCounted
## EA story_slot ids, transitions, completion kinds, pack ids (storysystem.md / #161).

const SLOT_PROLOGUE := "prologue"
const SLOT_CHAPTER_01 := "chapter_01"
const SLOT_CHAPTER_02 := "chapter_02"
const SLOT_THEME_SELECT := "theme_select"
const SLOT_CHAPTER_03 := "chapter_03"
const SLOT_DAILY_LOOP := "daily_loop"

const FLAG_PROLOGUE_BOSS_CLEARED := "prologue.boss_cleared"
const FLAG_CH01_PLACEHOLDER := "chapter_01.placeholder_clear"
const FLAG_CH02_PLACEHOLDER := "chapter_02.placeholder_clear"

const PACK_PROLOGUE_MONEY := "ST-PROLOGUE-MONEY"
const THEME_HISTORIC := "theme_historic"
const THEME_BREAK := "theme_break"

## EA selectable themes after break (only historic playable).
const EA_BINDABLE_THEMES: Array[String] = [THEME_HISTORIC]


static func is_story_active(slot: String) -> bool:
	return String(slot).strip_edges() != ""


static func next_slot(slot: String) -> String:
	match String(slot):
		SLOT_PROLOGUE:
			return SLOT_CHAPTER_01
		SLOT_CHAPTER_01:
			return SLOT_CHAPTER_02
		SLOT_CHAPTER_02:
			return SLOT_THEME_SELECT
		SLOT_CHAPTER_03:
			return SLOT_DAILY_LOOP
		_:
			return ""


static func pack_id_for_slot(slot: String) -> String:
	match String(slot):
		SLOT_PROLOGUE:
			return PACK_PROLOGUE_MONEY
		_:
			## chapter_01／02 content packs land in #162／#163.
			return ""


static func can_bind_theme(slot: String, theme_id: String) -> bool:
	if String(slot) != SLOT_THEME_SELECT:
		return false
	return EA_BINDABLE_THEMES.has(String(theme_id))


static func flag_true(flags: Dictionary, key: String) -> bool:
	if flags == null or not (flags is Dictionary):
		return false
	return bool(flags.get(key, false))


static func pack_completed(completed_packs: Array, pack_id: String) -> bool:
	var want := String(pack_id)
	if want == "":
		return false
	for p in completed_packs:
		if String(p) == want:
			return true
	return false


static func theme_cleared(themes_cleared: Array, theme_id: String) -> bool:
	var want := String(theme_id)
	if want == "":
		return false
	for t in themes_cleared:
		if String(t) == want:
			return true
	return false
