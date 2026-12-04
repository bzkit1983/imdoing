extends Node2D
## Overhead Cozy skill medallions: passives first (always), then active CD/buff pips.

const SkillIcons = preload("res://scripts/skill_icons.gd")
const Skills = preload("res://scripts/skills.gd")
const HudChromeArt = preload("res://scripts/ui/hud_chrome_art.gd")

var host: CharacterBody2D

const ICON := 26.0
const GAP := 30.0
const Y := -112.0


func setup(p_host: CharacterBody2D) -> void:
	host = p_host
	z_index = 31
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if host == null or not is_instance_valid(host):
		return
	if not host.has_method("_loadout"):
		return
	var loadout: Array = host.call("_loadout")
	if loadout == null:
		return
	var cd_map: Dictionary = {}
	if host.get("_cd") is Dictionary:
		cd_map = host.get("_cd")
	var buffs: Dictionary = {}
	if host.get("_buffs") is Dictionary:
		buffs = host.get("_buffs")
	var entries: Array = []
	## Passives first.
	for sk in loadout:
		if not (sk is Dictionary):
			continue
		if String(sk.get("kind", "")) != "passive":
			continue
		var sid := String(sk.get("id", ""))
		if sid == "":
			continue
		entries.append({"id": sid, "passive": true, "cd": 0.0, "cd_max": 0.0, "buff": false})
	## Active CD / buff next.
	for sk in loadout:
		if not (sk is Dictionary):
			continue
		if String(sk.get("kind", "")) != "active":
			continue
		var sid2 := String(sk.get("id", ""))
		if sid2 == "":
			continue
		var left := float(cd_map.get(sid2, 0.0))
		var buff_on := buffs.has(sid2) and float(buffs.get(sid2, 0.0)) > 0.05
		if left <= 0.05 and not buff_on:
			if host.has_meta("_skill_pip_cd_peak"):
				var peaks0: Dictionary = host.get_meta("_skill_pip_cd_peak")
				peaks0.erase(sid2)
			continue
		var peaks: Dictionary = {}
		if host.has_meta("_skill_pip_cd_peak"):
			peaks = host.get_meta("_skill_pip_cd_peak")
		else:
			host.set_meta("_skill_pip_cd_peak", peaks)
		var peak := maxf(float(peaks.get(sid2, left)), left)
		peaks[sid2] = peak
		entries.append({
			"id": sid2,
			"passive": false,
			"cd": left,
			"cd_max": maxf(peak, 0.01),
			"buff": buff_on,
		})
	if entries.is_empty():
		return
	var total_w := float(entries.size() - 1) * GAP
	var x0 := -total_w * 0.5
	for i in entries.size():
		var e: Dictionary = entries[i]
		var p := Vector2(x0 + float(i) * GAP, Y)
		_draw_pip(p, e)


func _draw_pip(p: Vector2, e: Dictionary) -> void:
	var sid := String(e.get("id", ""))
	var passive: bool = bool(e.get("passive", false))
	var buff_on: bool = bool(e.get("buff", false))
	var highlight := passive or buff_on
	var r := Rect2(p - Vector2(ICON, ICON) * 0.5, Vector2(ICON, ICON))
	var well_tex := HudChromeArt.texture("skill_well_focus" if highlight else "skill_well")
	if well_tex != null:
		draw_texture_rect(well_tex, r, false)
	else:
		var fill := HudChromeArt.COL_GOLD if highlight else HudChromeArt.COL_CREAM
		var rim := HudChromeArt.COL_HONEY_DEEP if highlight else HudChromeArt.COL_HONEY
		draw_circle(p, ICON * 0.5, fill)
		draw_arc(p, ICON * 0.5, 0.0, TAU, 24, rim, 2.0, true)
	var cd := float(e.get("cd", 0.0))
	var cooling := (not passive) and (not buff_on) and cd > 0.05
	var tex := SkillIcons.texture(sid)
	if tex != null:
		var isz := ICON * 0.54
		var mod := Color(1.0, 1.0, 1.0, 0.55) if cooling else Color.WHITE
		draw_texture_rect(tex, Rect2(p - Vector2(isz, isz) * 0.5 + Vector2(0.0, -0.5), Vector2(isz, isz)), false, mod)
	if not passive:
		var cd_max := float(e.get("cd_max", 1.0))
		if cd > 0.05 and cd_max > 0.05:
			var t := clampf(cd / cd_max, 0.0, 1.0)
			## Warm coral cooldown sweep around medallion rim.
			draw_arc(p, ICON * 0.56, -PI * 0.5, -PI * 0.5 + TAU * t, 28, HudChromeArt.COL_CORAL, 3.0, true)
