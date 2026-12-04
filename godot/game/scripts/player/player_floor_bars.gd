extends Node2D
## Under-foot Cozy stamina capsule bar (skill CD lives on the skill radial).

const HudChromeArt = preload("res://scripts/ui/hud_chrome_art.gd")

var host: CharacterBody2D
var _show_stam: bool = false
var _stam_force_until: float = 0.0

const BAR_W := 64.0
const BAR_H := 12.0
const Y0 := 24.0


func setup(p_host: CharacterBody2D) -> void:
	host = p_host
	z_index = 25
	position = Vector2.ZERO
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func note_dash() -> void:
	_show_stam = true
	_stam_force_until = Time.get_ticks_msec() / 1000.0 + 0.35


func _process(_delta: float) -> void:
	if host == null or not is_instance_valid(host):
		return
	_sync_stam()
	queue_redraw()


func _sync_stam() -> void:
	var now := Time.get_ticks_msec() / 1000.0
	var mx := 1.0
	if host.has_method("stamina_max_now"):
		mx = maxf(float(host.call("stamina_max_now")), 1.0)
	var st := float(host.get("stamina"))
	var ratio := st / mx
	if now < _stam_force_until or ratio < 0.995:
		_show_stam = true
	elif ratio >= 0.999 and not bool(host.get("_running")) and not bool(host.get("_dashing")):
		_show_stam = false


func _draw() -> void:
	if not _show_stam or host == null:
		return
	var mx := 1.0
	if host.has_method("stamina_max_now"):
		mx = maxf(float(host.call("stamina_max_now")), 1.0)
	var st := float(host.get("stamina"))
	var t := clampf(st / mx, 0.0, 1.0)
	var low := t < 0.35
	_draw_bar(Y0, t, low)


func _draw_bar(y: float, fill: float, low: bool) -> void:
	var origin := Vector2(-BAR_W * 0.5, y)
	var track_rect := Rect2(origin, Vector2(BAR_W, BAR_H))
	var track_tex := HudChromeArt.texture("stam_track")
	var fill_tex := HudChromeArt.texture("stam_fill_low" if low else "stam_fill")
	if track_tex != null:
		draw_texture_rect(track_tex, track_rect, false)
	else:
		HudChromeArt.draw_cozy_pill(
			self,
			track_rect,
			HudChromeArt.COL_PARCHMENT,
			HudChromeArt.COL_SAND_DEEP,
			HudChromeArt.COL_CREAM,
			6,
			2,
			1,
		)
	if fill <= 0.01:
		return
	var inset_x := 4.5
	var inset_y := 2.0
	var inner_w := maxf(2.0, BAR_W - inset_x * 2.0)
	var inner_h := maxf(4.0, BAR_H - inset_y * 2.0 - 0.5)
	var fill_w := inner_w * fill
	var dst := Rect2(origin + Vector2(inset_x, inset_y), Vector2(fill_w, inner_h))
	if fill_tex != null:
		var tw := float(fill_tex.get_width())
		var th := float(fill_tex.get_height())
		var src := Rect2(0.0, 0.0, maxf(1.0, tw * fill), th)
		draw_texture_rect_region(fill_tex, dst, src)
	else:
		var fill_col := HudChromeArt.COL_CORAL if low else HudChromeArt.COL_MINT
		var bev_col := HudChromeArt.COL_CORAL_DEEP if low else HudChromeArt.COL_MINT_DEEP
		HudChromeArt.draw_cozy_pill(self, dst, fill_col, bev_col, Color(0, 0, 0, 0), 4, 2, 0)
