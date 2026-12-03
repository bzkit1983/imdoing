extends Node2D
## Store entrance door: sliding glass leaves open when a player / customer / clerk is at the
## doorway and close again shortly after. Cosmetic only — no collision or gameplay effect.
## Frames are baked by tools/door_glb_bake.py: door (closed), door_o1, door_o2, door_o3 (open).

const Vox = preload("res://scripts/voxel_sprite.gd")

const FRAMES: Array[String] = ["door", "door_o1", "door_o2", "door_o3"]
## Seconds for a full close→open / open→close slide.
const OPEN_SECS := 0.30
const CLOSE_SECS := 0.45
## Stay open this long after the last person leaves the zone.
const HOLD_SECS := 0.6
## Doorway zone around the door sprite origin (wall centre line), world px.
const ZONE_HALF_W := 64.0
const ZONE_HALF_H := 56.0
const ACTOR_FIELDS: Array[String] = ["_players", "_clerks", "_thieves"]

var host: Node = null
var open_t: float = 0.0   ## 0 closed … 1 fully open
var _hold: float = 0.0
var _frame: int = 0
var _spr: Sprite2D = null
var _cap: Sprite2D = null


func setup(day_host: Node) -> void:
	host = day_host
	_spr = Vox.sprite("door", 0)
	add_child(_spr)
	## Continuous grey wall cap over the lintel (same height as the wall caps). Static: only
	## the leaves slide. Missing art simply leaves the old open lintel.
	if Vox.texture("door_cap", 0) != null:
		_cap = Vox.sprite("door_cap", 0)
		add_child(_cap)


func _process(delta: float) -> void:
	step(delta, _anyone_near())


## One slide step; `near` = somebody is in the doorway zone this frame.
func step(delta: float, near: bool) -> void:
	if near:
		_hold = HOLD_SECS
	else:
		_hold = maxf(0.0, _hold - delta)
	var want := 1.0 if _hold > 0.0 else 0.0
	var rate := (1.0 / OPEN_SECS) if want > open_t else (1.0 / CLOSE_SECS)
	open_t = move_toward(open_t, want, rate * delta)
	var f := clampi(int(round(open_t * float(FRAMES.size() - 1))), 0, FRAMES.size() - 1)
	if f != _frame:
		_frame = f
		if _spr != null:
			Vox.apply(_spr, FRAMES[f], 0)


func frame_index() -> int:
	return _frame


func in_zone(p: Vector2) -> bool:
	var d := p - global_position
	return absf(d.x) <= ZONE_HALF_W and absf(d.y) <= ZONE_HALF_H


func _anyone_near() -> bool:
	if host == null or not is_instance_valid(host):
		return false
	for field in ACTOR_FIELDS:
		var list: Variant = host.get(field)
		if list is Array:
			for n in list:
				if _node_in_zone(n):
					return true
	var custs: Variant = host.get("_customers")
	if custs is Node:
		for n in (custs as Node).get_children():
			if _node_in_zone(n):
				return true
	return false


func _node_in_zone(n: Variant) -> bool:
	if is_instance_valid(n) and n is Node2D:
		return in_zone((n as Node2D).global_position)
	return false
