extends Node2D
## Cozy skill radial around the clerk.
## aim -1 = center cancel (❌); 0–4 = active-only holes:
## 1 up, 2 right, 3 down, 4 left, 5 upper-right. Passives omitted.

const UiFont = preload("res://scripts/ui_font.gd")
const SkillIcons = preload("res://scripts/skill_icons.gd")
const HudChromeArt = preload("res://scripts/ui/hud_chrome_art.gd")

const AIM_CANCEL := -1
## Ring diameter tightened for Ambient Peek (was 300px / OUTER_R 150).
const OUTER_R := 105.0
const SLOT_R := 32.0
const CANCEL_R := 24.0
const CD_RING_R := 36.0
## Stick length below this → cancel aim.
const DEADZONE := 0.42

var open: bool = false
## -1 cancel; 0–4 ring hole (not raw loadout index).
var aim: int = AIM_CANCEL
var dim: Array[bool] = [false, false, false, false, false]
var names: Array[String] = ["", "", "", "", ""]
var ids: Array[String] = ["", "", "", "", ""]
var cds: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var cd_maxs: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
## Ring hole → original loadout index (−1 empty).
var loadout_idx: Array[int] = [-1, -1, -1, -1, -1]
var _cd_peak: Dictionary = {} ## skill id → peak remaining this cool cycle

## Screen offsets: up, right, down, left, UR (5th hole).
const _POS := [
	Vector2(0, -OUTER_R),
	Vector2(OUTER_R, 0),
	Vector2(0, OUTER_R),
	Vector2(-OUTER_R, 0),
	Vector2(OUTER_R * 0.85, -OUTER_R * 0.55),
]


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func set_slots(equipped: Array, cd_map: Dictionary) -> void:
	var live: Dictionary = {}
	var actives: Array = []
	for li in equipped.size():
		var sk0: Dictionary = equipped[li] if equipped[li] is Dictionary else {}
		if String(sk0.get("kind", "")) != "active":
			continue
		if String(sk0.get("id", "")) == "":
			continue
		actives.append({"sk": sk0, "li": li})
	for i in 5:
		names[i] = ""
		ids[i] = ""
		dim[i] = false
		cds[i] = 0.0
		cd_maxs[i] = 0.0
		loadout_idx[i] = -1
		if i >= actives.size():
			continue
		var sk: Dictionary = actives[i]["sk"]
		loadout_idx[i] = int(actives[i]["li"])
		names[i] = String(sk.get("name", ""))
		ids[i] = String(sk.get("id", ""))
		dim[i] = false
		var sid := ids[i]
		var left := float(cd_map.get(sid, 0.0)) if sid != "" else 0.0
		cds[i] = left
		if sid == "" or left <= 0.05:
			cd_maxs[i] = 0.0
			if sid != "":
				_cd_peak.erase(sid)
			continue
		live[sid] = true
		var peak := float(_cd_peak.get(sid, left))
		peak = maxf(peak, left)
		_cd_peak[sid] = peak
		cd_maxs[i] = peak
	for id in _cd_peak.keys():
		if not live.has(id):
			_cd_peak.erase(id)
	queue_redraw()


func loadout_index_for_aim(ring_aim: int) -> int:
	if ring_aim < 0 or ring_aim >= 5:
		return -1
	return int(loadout_idx[ring_aim])


func set_aim(slot: int) -> void:
	if slot < AIM_CANCEL:
		slot = AIM_CANCEL
	elif slot > 4:
		slot = 4
	aim = slot
	queue_redraw()


## Map stick vector → aim (-1 cancel, 0–4 hole: up/right/down/left/UR).
static func aim_from_stick(v: Vector2) -> int:
	if v.length() < DEADZONE:
		return AIM_CANCEL
	## atan2(-y, x): 0=right, +pi/2=up, ±pi=left, -pi/2=down.
	var ang := atan2(-v.y, v.x)
	## Sector centers: up, right, down, left, UR.
	var centers := [
		PI * 0.5,
		0.0,
		-PI * 0.5,
		PI,
		PI * 0.25,
	]
	var best := 0
	var best_d := 99.0
	for i in 5:
		var d := _angle_dist(ang, centers[i])
		if d < best_d:
			best_d = d
			best = i
	return best


static func _angle_dist(a: float, b: float) -> float:
	var d := absf(a - b)
	while d > PI:
		d = absf(d - TAU)
	return d


func _process(_delta: float) -> void:
	visible = open
	if open:
		queue_redraw()


func _draw() -> void:
	if not open:
		return
	## Subtle warm cream guide ring tying the 5 dessert medallions together.
	draw_arc(Vector2.ZERO, OUTER_R, 0.0, TAU, 48, Color(HudChromeArt.COL_CREAM, 0.28), 2.5, true)
	_draw_cancel()
	for i in 5:
		if i != aim:
			_draw_skill_slot(_POS[i], i)
	## Draw aimed slot last so its focus pop + title pill sit cleanly on top.
	if aim >= 0 and aim < 5:
		_draw_skill_slot(_POS[aim], aim)


func _draw_cancel() -> void:
	var chosen := aim == AIM_CANCEL
	var r := CANCEL_R * (1.12 if chosen else 1.0)
	if chosen:
		draw_arc(Vector2.ZERO, r + 3.0, 0.0, TAU, 32, HudChromeArt.COL_GOLD, 3.0, true)
	var cancel_tex := HudChromeArt.texture("radial_cancel")
	if cancel_tex != null:
		var rect := Rect2(Vector2(-r, -r), Vector2(r * 2.0, r * 2.0))
		var mod := Color.WHITE if chosen else Color(1.0, 1.0, 1.0, 0.88)
		draw_texture_rect(cancel_tex, rect, false, mod)
		return
	var bg := HudChromeArt.COL_CORAL if chosen else Color(HudChromeArt.COL_CORAL, 0.85)
	draw_circle(Vector2.ZERO, r, bg)
	draw_arc(Vector2.ZERO, r, 0.0, TAU, 32, HudChromeArt.COL_CREAM, 3.0, true)
	var font := UiFont.font()
	draw_string(font, Vector2(-9, 7), "✕", HORIZONTAL_ALIGNMENT_LEFT, 24, UiFont.px(20), HudChromeArt.COL_CREAM)


func _draw_skill_slot(p: Vector2, slot: int) -> void:
	if names[slot] == "" or ids[slot] == "":
		return
	var cd := cds[slot]
	var cooling := cd > 0.05
	var title := names[slot]
	var chosen := slot == aim
	var sc := 1.12 if chosen else 1.0
	var r := SLOT_R * sc
	var well_tex := HudChromeArt.texture("skill_well_focus" if (chosen and not cooling) else "skill_well")
	if well_tex != null:
		var rect := Rect2(p - Vector2(r, r), Vector2(r * 2.0, r * 2.0))
		var mod := Color(0.92, 0.88, 0.84, 0.92) if cooling else Color.WHITE
		draw_texture_rect(well_tex, rect, false, mod)
	else:
		var bg := HudChromeArt.COL_GOLD if (chosen and not cooling) else HudChromeArt.COL_CREAM
		var rim := HudChromeArt.COL_HONEY_DEEP if chosen else HudChromeArt.COL_HONEY
		draw_circle(p, r, bg)
		draw_arc(p, r, 0.0, TAU, 28, rim, 3.5 if chosen else 2.0, true)
	if cooling:
		var frac := clampf(cd / maxf(cd_maxs[slot], 0.01), 0.0, 1.0)
		var start := deg_to_rad(-90.0)
		var sweep := -TAU * frac
		var w := 4.5 if chosen else 3.5
		draw_arc(p, CD_RING_R * sc, start, start + sweep, 40, HudChromeArt.COL_CORAL, w, true)
	var icon := SkillIcons.texture(ids[slot])
	if icon != null:
		var isz := 32.0 * sc
		var imod := Color(1.0, 1.0, 1.0, 0.52) if cooling else Color.WHITE
		draw_texture_rect(icon, Rect2(p - Vector2(isz, isz) * 0.5 + Vector2(0.0, -1.0), Vector2(isz, isz)), false, imod)
	var font := UiFont.font()
	var label := "%d" % (slot + 1)
	HudChromeArt.draw_count_chip(self, p + Vector2(0.0, r + 9.0), label, font, UiFont.px(12), chosen and not cooling)
	if chosen and title != "":
		var shown := title
		if cooling:
			shown = "%s  %.0fs" % [title, cd]
		_draw_title_banner(p + Vector2(0.0, -r - 18.0), shown, font, cooling)


func _draw_title_banner(center: Vector2, text: String, font: Font, cooling: bool) -> void:
	if font == null or text == "":
		return
	var fpx := UiFont.px(15)
	var tsz := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fpx)
	var pad_x := 14.0
	var pad_y := 5.0
	var w := tsz.x + pad_x * 2.0
	var h := tsz.y + pad_y * 2.0
	var rect := Rect2(center - Vector2(w, h) * 0.5, Vector2(w, h))
	var fill := HudChromeArt.COL_CORAL if cooling else HudChromeArt.COL_CREAM
	var bevel := HudChromeArt.COL_CORAL_DEEP if cooling else HudChromeArt.COL_HONEY_DEEP
	var border := HudChromeArt.COL_CREAM if cooling else HudChromeArt.COL_HONEY
	var txt_col := HudChromeArt.COL_CREAM if cooling else HudChromeArt.COL_COCOA
	HudChromeArt.draw_cozy_pill(self, rect, fill, bevel, border, int(round(h * 0.48)), 3, 2)
	var ascent := font.get_ascent(fpx)
	var baseline_y := rect.position.y + (h - tsz.y) * 0.5 + ascent - 1.0
	var tx := rect.position.x + (w - tsz.x) * 0.5
	draw_string(font, Vector2(tx, baseline_y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fpx, txt_col)
