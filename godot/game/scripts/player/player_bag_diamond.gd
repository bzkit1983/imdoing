extends Node2D
## Ambient ops-bag preview: diamond of 4 Cozy dessert-dish wells (up/right/down/left).
## Show when bag has ≥1 item; linger after last use.

const OpsItems = preload("res://scripts/ops_items.gd")
const OpsItemIcons = preload("res://scripts/ops_item_icons.gd")
const HudChromeArt = preload("res://scripts/ui/hud_chrome_art.gd")

var host: CharacterBody2D
var _linger_until: float = 0.0

const WELL := 26.0
const ARM := 25.0
## Hip / side offset (left of clerk); clear of held cartons while staying compact.
const ORIGIN := Vector2(-42.0, 2.0)
## up, right, down, left — matches bag slot indices 0–3.
const _OFF: Array[Vector2] = [
	Vector2(0.0, -ARM),
	Vector2(ARM, 0.0),
	Vector2(0.0, ARM),
	Vector2(-ARM, 0.0),
]


func setup(p_host: CharacterBody2D) -> void:
	host = p_host
	z_index = 28
	position = Vector2.ZERO
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func pulse_empty() -> void:
	## Call when last item used so diamond lingers then hides.
	_linger_until = Time.get_ticks_msec() / 1000.0 + 1.2


func _process(_delta: float) -> void:
	queue_redraw()


func _bag_ids() -> Array[String]:
	if host == null or not is_instance_valid(host):
		return OpsItems.empty_bag()
	if host.has_method("ops_bag_ids"):
		var raw: Variant = host.call("ops_bag_ids")
		if raw is Array:
			var out: Array[String] = []
			for i in mini(4, (raw as Array).size()):
				out.append(String((raw as Array)[i]))
			while out.size() < 4:
				out.append("")
			return out
	var bag: Variant = host.get("ops_bag")
	if bag is Array:
		var out2: Array[String] = []
		for i in mini(4, (bag as Array).size()):
			out2.append(String((bag as Array)[i]))
		while out2.size() < 4:
			out2.append("")
		return out2
	return OpsItems.empty_bag()


func _filled_count(ids: Array[String]) -> int:
	var n := 0
	for id in ids:
		if String(id) != "":
			n += 1
	return n


func _draw() -> void:
	if host == null or not is_instance_valid(host):
		return
	var ids := _bag_ids()
	var filled := _filled_count(ids)
	var now := Time.get_ticks_msec() / 1000.0
	if filled <= 0 and now > _linger_until:
		return
	var well_tex := HudChromeArt.texture("bag_well")
	for i in 4:
		var id := String(ids[i]) if i < ids.size() else ""
		var p := ORIGIN + _OFF[i]
		var empty := id == ""
		var sz := WELL * (0.86 if empty else 1.0)
		var r := Rect2(p - Vector2(sz, sz) * 0.5, Vector2(sz, sz))
		if well_tex != null:
			var mod := Color(1.0, 1.0, 1.0, 0.36) if empty else Color.WHITE
			draw_texture_rect(well_tex, r, false, mod)
		else:
			var fill_col := Color(HudChromeArt.COL_CREAM, 0.35) if empty else HudChromeArt.COL_CREAM
			var bev_col := Color(HudChromeArt.COL_SAND_DEEP, 0.35) if empty else HudChromeArt.COL_SAND_DEEP
			var rim_col := Color(HudChromeArt.COL_MINT, 0.35) if empty else HudChromeArt.COL_MINT
			HudChromeArt.draw_cozy_pill(self, r, fill_col, bev_col, rim_col, 7, 2, 2)
		if not empty:
			var tex := OpsItemIcons.texture(id)
			if tex != null:
				var isz := sz * 0.58
				draw_texture_rect(tex, Rect2(p - Vector2(isz, isz) * 0.5, Vector2(isz, isz)), false)
