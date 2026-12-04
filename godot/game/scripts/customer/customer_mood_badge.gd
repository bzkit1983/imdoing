extends Node2D
## Compact Cozy overhead status capsule for customers & thieves.
## Suppresses routine shopping/picking labels during normal ops (pictograms/bubbles carry them)
## and renders actionable/critical states in centered 1.5D capsules that never collide with icons.

const UiFont = preload("res://scripts/ui_font.gd")
const HudChromeArt = preload("res://scripts/ui/hud_chrome_art.gd")

enum Tone {
	INFO,
	ALERT,
	POSITIVE,
}

const Y_WITH_ICONS := -118.0
const Y_COMPACT := -88.0
const MAX_TEXT_W := 152.0

var _text: String = ""
var _tone: int = Tone.INFO
var _fp: String = "\u0001"

static var _cached_locale: String = "\u0001"
static var _routine_exact: Dictionary = {}
static var _routine_patterns: Array = []
static var _alert_exact: Dictionary = {}
static var _alert_patterns: Array = []
static var _positive_exact: Dictionary = {}


func _ready() -> void:
	z_index = 5
	visible = false
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func sync(
	mood_text: String,
	is_thief: bool,
	is_fighting: bool,
	is_angry: bool,
	has_icons: bool,
	has_bubble: bool,
) -> void:
	var dev_hud := PlatformServices.is_show_dev_hud()
	var fp := "%s|%d|%d|%d|%d|%d|%d" % [
		mood_text,
		int(is_thief),
		int(is_fighting),
		int(is_angry),
		int(has_icons),
		int(has_bubble),
		int(dev_hud),
	]
	if fp == _fp:
		return
	_fp = fp
	var trimmed := mood_text.strip_edges()
	if trimmed == "" or has_bubble:
		visible = false
		_text = ""
		return
	_ensure_locale_sets()
	var routine := _is_routine(trimmed)
	if not dev_hud and not is_thief and not is_fighting and not is_angry and routine:
		visible = false
		_text = ""
		return
	## Thieves browsing shelves should read as "Thief" rather than ordinary "Shopping".
	if is_thief and routine and not is_fighting:
		_text = Loc.t("mood.thief").strip_edges()
	else:
		_text = trimmed
	if is_thief or is_fighting or is_angry or _is_alert(trimmed):
		_tone = Tone.ALERT
	elif _is_positive(trimmed):
		_tone = Tone.POSITIVE
	else:
		_tone = Tone.INFO
	position = Vector2(0.0, Y_WITH_ICONS if has_icons else Y_COMPACT)
	visible = true
	queue_redraw()


func _draw() -> void:
	if not visible or _text == "":
		return
	var font := UiFont.font()
	if font == null:
		return
	var fpx := UiFont.px(13)
	var tsz := font.get_string_size(_text, HORIZONTAL_ALIGNMENT_LEFT, MAX_TEXT_W, fpx)
	var draw_w := minf(tsz.x, MAX_TEXT_W)
	var pad_x := 12.0
	var pad_y := 5.0
	var w := maxf(draw_w + pad_x * 2.0, 50.0)
	var h := maxf(tsz.y + pad_y * 2.0 + 2.0, 26.0)
	var rect := Rect2(Vector2(-w * 0.5, -h * 0.5), Vector2(w, h))

	var tint := HudChromeArt.COL_CREAM
	var bevel := HudChromeArt.COL_SAND_DEEP
	var border := HudChromeArt.COL_HONEY
	var txt_col := HudChromeArt.COL_COCOA
	if _tone == Tone.ALERT:
		tint = HudChromeArt.COL_CORAL
		bevel = HudChromeArt.COL_CORAL_DEEP
		border = HudChromeArt.COL_CREAM
		txt_col = HudChromeArt.COL_CREAM
	elif _tone == Tone.POSITIVE:
		tint = HudChromeArt.COL_MINT
		bevel = HudChromeArt.COL_MINT_DEEP
		border = HudChromeArt.COL_CREAM
		txt_col = HudChromeArt.COL_CREAM

	HudChromeArt.draw_nine_slice_pill(self, rect, tint, bevel, border)
	var ascent := font.get_ascent(fpx)
	var baseline_y := rect.position.y + (h - tsz.y) * 0.5 + ascent - 1.5
	var tx := rect.position.x + (w - draw_w) * 0.5
	draw_string(
		font,
		Vector2(tx, baseline_y),
		_text,
		HORIZONTAL_ALIGNMENT_LEFT,
		MAX_TEXT_W,
		fpx,
		txt_col,
	)


static func _ensure_locale_sets() -> void:
	var loc := TranslationServer.get_locale()
	if loc == _cached_locale:
		return
	_cached_locale = loc
	_routine_exact.clear()
	_routine_patterns.clear()
	_alert_exact.clear()
	_alert_patterns.clear()
	_positive_exact.clear()

	for k in [
		"mood.shop",
		"mood.picking",
		"mood.next_item",
		"mood.to_pay",
		"mood.leave",
		"mood.stall_queue",
	]:
		_routine_exact[Loc.t(k)] = true
	for pk in ["mood.got", "mood.stall_wait"]:
		_add_pattern(_routine_patterns, Loc.t(pk))

	for ak in [
		"mood.still_missing",
		"mood.no_register",
		"mood.leave_angry",
		"mood.stepped_dirt",
		"mood.reject_item",
		"mood.driven_off",
		"mood.basket_hit",
		"mood.chased",
		"mood.elite",
		"mood.affix.smash",
		"mood.affix.basket",
		"mood.affix.drive",
		"mood.affix.dirt",
		"mood.affix.idle",
		"mood.rush",
		"mood.caught",
		"mood.drop_loot_run",
		"mood.leave_loot",
		"mood.oof",
		"mood.dazed",
		"mood.ko_fly",
		"mood.box_fly",
		"mood.dash_fly",
	]:
		_alert_exact[Loc.t(ak)] = true
	for apk in ["mood.cant_find", "mood.stepped_on"]:
		_add_pattern(_alert_patterns, Loc.t(apk))

	for gk in [
		"mood.thanks",
		"mood.thanks_bang",
		"mood.thanks_pay",
		"mood.ops_happy",
		"mood.temp_cashier",
		"mood.temp_restock",
	]:
		_positive_exact[Loc.t(gk)] = true


static func _add_pattern(bucket: Array, tmpl: String) -> void:
	var idx := tmpl.find("%s")
	if idx < 0:
		return
	bucket.append([tmpl.substr(0, idx), tmpl.substr(idx + 2)])


static func _matches_patterns(text: String, patterns: Array) -> bool:
	for p in patterns:
		var pre := String(p[0])
		var suf := String(p[1])
		if (pre == "" or text.begins_with(pre)) and (suf == "" or text.ends_with(suf)):
			if text.length() >= pre.length() + suf.length():
				return true
	return false


static func _is_routine(text: String) -> bool:
	return _routine_exact.has(text) or _matches_patterns(text, _routine_patterns)


static func _is_alert(text: String) -> bool:
	return _alert_exact.has(text) or _matches_patterns(text, _alert_patterns)


static func _is_positive(text: String) -> bool:
	return _positive_exact.has(text)
