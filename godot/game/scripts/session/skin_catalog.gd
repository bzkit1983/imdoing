extends RefCounted
## Player appearance skins for prep Look page + runtime spawn.
## unlocked_skins empty ⇒ all catalog entries are unlocked (BETA).
## Add a baked id with one line in ENTRIES plus a strings.csv name_key.
## Move a PENDING_ENTRIES row into ENTRIES after that id is baked with idle.

const DEFAULT_SKIN := "player"
## Cached once. Safe: voxel_sprite.gd does not preload this script or player_view.gd
## (player_view preloads both, which is a diamond, not a cycle).
const Vox = preload("res://scripts/voxel_sprite.gd")

## Locomotion that may fall back to walk; everything else falls back to idle.
const LOCOMOTION_ANIMS: Array[String] = ["run", "dash", "walk_carry"]
const PLAYER_ANIMS: Array[String] = [
	"idle", "walk", "walk_carry", "run", "dash", "clean", "fight",
	"checkout", "slip", "down", "restock", "cast", "deliver",
]
## Look ids allowed to miss some PLAYER_ANIMS (resolve_player_anim falls back). Empty: all must be complete.
const FALLBACK_OK_IDS: Array[String] = []

const ENTRIES: Array[Dictionary] = [
	{"id": "player", "name_key": "skin.player", "fallback": "標準"},
	{"id": "player_alt1", "name_key": "skin.player_alt1", "fallback": "外星人"},
	{"id": "player_alt2", "name_key": "skin.player_alt2", "fallback": "維京人"},
	{"id": "player_alt3", "name_key": "skin.player_alt3", "fallback": "學生"},
	{"id": "player_yayoi", "name_key": "skin.player_yayoi", "fallback": "彌生"},
	{"id": "player_alt3_remake", "name_key": "skin.player_alt3_remake", "fallback": "學生（重做）"},
	## Elite clerk models (BETA look preview; same rig packs as elite_clerk_catalog).
	{"id": "alan", "name_key": "skin.alan", "fallback": "阿蘭"},
	{"id": "alan_glb", "name_key": "skin.alan_glb", "fallback": "阿蘭（GLB 預覽）"},
	{"id": "sumi", "name_key": "skin.sumi", "fallback": "墨"},
	{"id": "griffin", "name_key": "skin.griffin", "fallback": "格里芬"},
	{"id": "nul", "name_key": "skin.nul", "fallback": "NUL"},
	{"id": "ran", "name_key": "skin.ran", "fallback": "嵐"},
	{"id": "mirror_you", "name_key": "skin.mirror_you", "fallback": "你？"},
	{"id": "kiko", "name_key": "skin.kiko", "fallback": "紀子"},
	## New baked packs (rig bake, full player anim set). Live NPC ids stay unchanged.
	{"id": "thief_remake", "name_key": "skin.thief_remake", "fallback": "小偷（重做）"},
	{"id": "thief_sengoku_remake", "name_key": "skin.thief_sengoku_remake", "fallback": "安桃山小偷（重做）"},
	{"id": "clerk_cashier", "name_key": "skin.clerk_cashier", "fallback": "收銀店員"},
	{"id": "clerk_restock", "name_key": "skin.clerk_restock", "fallback": "補貨店員"},
	{"id": "clerk_security", "name_key": "skin.clerk_security", "fallback": "保安員"},
	{"id": "clerk_cleaner", "name_key": "skin.clerk_cleaner", "fallback": "清潔工"},
	{"id": "player_remake", "name_key": "skin.player_remake", "fallback": "新主角（預覽）"},
	{"id": "player_glb", "name_key": "skin.player_glb", "fallback": "新主角（GLB 預覽）"},
	{"id": "yummy_truck_glb", "name_key": "skin.yummy_truck_glb", "fallback": "Yummy 貨車（GLB 預覽）"},
	{"id": "customer_remake", "name_key": "skin.customer_remake", "fallback": "普通客人（重做）"},
	{"id": "customer_sengoku_samurai_remake", "name_key": "skin.customer_sengoku_samurai_remake", "fallback": "安桃山武士（重做）"},
	{"id": "customer_sengoku_civilian_remake", "name_key": "skin.customer_sengoku_civilian_remake", "fallback": "安桃山平民（重做）"},
	{"id": "customer_sengoku_merchant_remake", "name_key": "skin.customer_sengoku_merchant_remake", "fallback": "安桃山商人（重做）"},
]

## VOX-only or not yet baked — hidden from Look until moved into ENTRIES after bake.
const PENDING_ENTRIES: Array[Dictionary] = [
	{"id": "player_sengoku", "note": "安桃山主角；PR #199 VOX，未 bake"},
]


static func all_ids() -> Array[String]:
	var out: Array[String] = []
	for e in ENTRIES:
		out.append(String(e.get("id", "")))
	return out


static func pending_ids() -> Array[String]:
	var out: Array[String] = []
	for e in PENDING_ENTRIES:
		out.append(String(e.get("id", "")))
	return out


static func entry(skin_id: String) -> Dictionary:
	var id := String(skin_id)
	for e in ENTRIES:
		if String(e.get("id", "")) == id:
			return e
	return {}


static func display_name(skin_id: String) -> String:
	return id_fallback_label(skin_id)


static func id_fallback_label(skin_id: String) -> String:
	## Prefer Loc.t(name_key) so EN/JA UIs never get the Chinese fallback string.
	var e := entry(skin_id)
	var key := String(e.get("name_key", "")) if not e.is_empty() else ""
	if key == "" and (String(skin_id) == "" or String(skin_id) == "player"):
		key = "skin.player"
	if key != "" and Loc != null and Loc.has_method("t"):
		return Loc.t(key)
	if not e.is_empty():
		var fb := String(e.get("fallback", ""))
		if fb != "":
			return fb
	if String(skin_id) == "" or String(skin_id) == "player":
		return "標準"
	return String(skin_id) if skin_id != "" else DEFAULT_SKIN


static func has_idle(skin_id: String) -> bool:
	return bool(Vox.has_anim(skin_id, "idle"))


## True when the id is in ENTRIES and has a baked idle pack.
static func is_selectable(skin_id: String) -> bool:
	var id := String(skin_id).strip_edges()
	if entry(id).is_empty():
		return false
	return has_idle(id)


static func normalize(skin_id: String) -> String:
	var id := String(skin_id).strip_edges()
	if id == "" or entry(id).is_empty() or not has_idle(id):
		return DEFAULT_SKIN
	return id


static func is_unlocked(skin_id: String, unlocked_skins) -> bool:
	var id := normalize(skin_id)
	if unlocked_skins == null:
		return true
	if not (unlocked_skins is Array):
		return true
	var arr: Array = unlocked_skins
	## Empty list = all unlocked (BETA default).
	if arr.is_empty():
		return true
	for raw in arr:
		if String(raw) == id:
			return true
	return false


static func unlocked_entries(unlocked_skins) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for e in ENTRIES:
		var id := String(e.get("id", ""))
		if not is_selectable(id):
			continue
		if is_unlocked(id, unlocked_skins):
			out.append(e)
	if out.is_empty():
		out.append(ENTRIES[0])
	return out


static func parse_unlocked(raw) -> Array:
	var out: Array = []
	if raw is Array:
		for v in raw:
			var id := String(v).strip_edges()
			if id != "" and not entry(id).is_empty() and id not in out:
				out.append(id)
	return out


static func missing_player_anims(skin_id: String) -> Array[String]:
	var out: Array[String] = []
	for anim in PLAYER_ANIMS:
		if not bool(Vox.has_anim(skin_id, anim)):
			out.append(anim)
	return out


## Map a wanted player anim onto one the pack actually has (walk, then idle).
static func resolve_player_anim(skin_id: String, wanted: String) -> String:
	var id := String(skin_id)
	var anim := String(wanted)
	if anim == "":
		anim = "idle"
	if bool(Vox.has_anim(id, anim)):
		return anim
	if anim in LOCOMOTION_ANIMS and bool(Vox.has_anim(id, "walk")):
		return "walk"
	if bool(Vox.has_anim(id, "idle")):
		return "idle"
	return anim
