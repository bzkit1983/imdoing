extends Node2D
## South (camera-facing) wall layer. The segments are y-sorted with actors and fixtures (they are
## NOT on the old z_index -5 back layer), so a segment can hide a person or shelf standing just
## inside it. Each segment locally fades (modulate.a -> FADE_ALPHA over FADE_SECS) while an actor
## or placed fixture overlaps it on screen, then returns to 1.0. Cosmetic only: collision lives in
## world_build.gd `solid()` and is not touched here.

const Vox = preload("res://scripts/voxel_sprite.gd")

const FADE_ALPHA := 0.3
const FADE_SECS := 0.15
## Actor (feet at global_position) screen box: x +/- ACTOR_HALF_W, ACTOR_HEIGHT up, ACTOR_FOOT_PAD down.
const ACTOR_HALF_W := 22.0
const ACTOR_HEIGHT := 80.0
const ACTOR_FOOT_PAD := 4.0
## Fixture (ground rect from host._obstacles) also draws FIXTURE_HEIGHT px above its ground rect.
const FIXTURE_HEIGHT := 80.0
const ACTOR_FIELDS: Array[String] = ["_players", "_clerks", "_thieves"]

var host: Node = null
var floor_bottom_y: float = 0.0
var segments: Array[Sprite2D] = []
var _rects: Array[Rect2] = []


func setup(day_host: Node, segs: Array[Sprite2D], floor_bottom: float) -> void:
	host = day_host
	floor_bottom_y = floor_bottom
	segments = segs
	_rects.clear()
	for s in segments:
		_rects.append(segment_rect(s))


## Visible wall body of a segment sprite in world px (from its baked anchor + texture size).
static func segment_rect(spr: Sprite2D) -> Rect2:
	var id := String(spr.get_meta("vox_id", "wall"))
	var k := int(spr.get_meta("vox_k", 2))
	var info: Dictionary = Vox.anchor_info(id, k)
	var tex_size := Vector2(64, 80)
	if spr.texture != null:
		tex_size = spr.texture.get_size()
	var sx := spr.scale.x
	var top_left := spr.position - Vector2(float(info.get("ax", 32.0)) * sx, float(info.get("ay", 72.0)))
	return Rect2(top_left, Vector2(tex_size.x * sx, tex_size.y))


static func actor_rect(feet: Vector2) -> Rect2:
	return Rect2(feet.x - ACTOR_HALF_W, feet.y - ACTOR_HEIGHT, ACTOR_HALF_W * 2.0, ACTOR_HEIGHT + ACTOR_FOOT_PAD)


static func fixture_rect(ground: Rect2) -> Rect2:
	return Rect2(ground.position.x, ground.position.y - FIXTURE_HEIGHT, ground.size.x, ground.size.y + FIXTURE_HEIGHT)


static func overlaps(seg: Rect2, occluded: Array[Rect2]) -> bool:
	for r in occluded:
		if seg.intersects(r):
			return true
	return false


func _process(delta: float) -> void:
	step(delta, collect_occluded())


## One fade step; `occluded` = screen boxes of everything that should stay visible.
func step(delta: float, occluded: Array[Rect2]) -> void:
	var rate := (1.0 - FADE_ALPHA) / FADE_SECS
	for i in segments.size():
		var s := segments[i]
		if not is_instance_valid(s):
			continue
		var want := FADE_ALPHA if overlaps(_rects[i], occluded) else 1.0
		s.modulate.a = move_toward(s.modulate.a, want, rate * delta)


func collect_occluded() -> Array[Rect2]:
	var out: Array[Rect2] = []
	if host == null or not is_instance_valid(host):
		return out
	for field in ACTOR_FIELDS:
		var list: Variant = host.get(field)
		if list is Array:
			for n in list:
				if is_instance_valid(n) and n is Node2D:
					out.append(actor_rect((n as Node2D).global_position))
	var custs: Variant = host.get("_customers")
	if custs is Node:
		for n in (custs as Node).get_children():
			if is_instance_valid(n) and n is Node2D:
				out.append(actor_rect((n as Node2D).global_position))
	var obs: Variant = host.get("_obstacles")
	if obs is Array:
		for r in obs:
			## Perimeter wall colliders sit outside the floor; only placed fixtures count.
			if r is Rect2 and (r as Rect2).end.y <= floor_bottom_y + 1.0:
				out.append(fixture_rect(r))
	return out
