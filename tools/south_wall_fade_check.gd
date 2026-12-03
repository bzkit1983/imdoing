extends Node
## Headless: south wall is a y-sorted layer and its segments fade locally behind actors / fixtures.
## Launched as its own scene so project autoloads exist.

const WorldBuildScript = preload("res://scripts/host/world_build.gd")
const FadeScript = preload("res://scripts/south_wall_fade.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")


func _ready() -> void:
	print("south wall fade check start")
	call_deferred("_run")


func _run() -> void:
	var errors: PackedStringArray = []
	var host := Node2D.new()
	host.set_script(_host_script())
	get_tree().root.add_child(host)
	var world := Node2D.new()
	world.y_sort_enabled = true
	host.add_child(world)
	host.set("_world", world)
	host.set("FLOOR_ORIGIN", Vector2(100, 100))
	host.set("FLOOR_SIZE", Vector2(640, 384)) ## 10 x 6 cells
	var customers := Node2D.new()
	customers.y_sort_enabled = true
	world.add_child(customers)
	host.set("_customers", customers)

	var wb = WorldBuildScript.new()
	wb.bind(host)
	wb.walls_and_door()

	## Layer exists, is y-sorted and not on the old back layer.
	var south: Node = world.get_node_or_null("SouthWalls")
	if south == null:
		errors.append("SouthWalls node missing")
		_finish(errors)
		return
	if not (south as Node2D).y_sort_enabled:
		errors.append("SouthWalls must be y-sorted")
	var segs: Array = south.get("segments")
	if segs.size() != 10:
		errors.append("expected 10 south segments, got %d" % segs.size())
	for s in segs:
		if (s as Sprite2D).z_index != 0:
			errors.append("south segment must not use the z -5 back layer")
			break
		if float((s as Sprite2D).modulate.a) != 1.0:
			errors.append("south segment must start opaque")
			break
		if String((s as Sprite2D).get_meta("vox_id", "")) != "wall" or int((s as Sprite2D).get_meta("vox_k", -1)) != 2:
			errors.append("south segment must use wall_2")
			break
	## North / side walls stay on the back layer; south is not duplicated there.
	var back := 0
	var south_like := 0
	for c in world.get_children():
		if c is Sprite2D and (c as Sprite2D).z_index == -5:
			back += 1
			if int((c as Sprite2D).get_meta("vox_k", -1)) == 2:
				south_like += 1
	if south_like != 0:
		errors.append("south wall segments leaked onto the back layer")
	if back == 0:
		errors.append("north / side walls missing from the back layer")

	## Thick art contract.
	for k in 4:
		if Vox.texture("wall", k) == null:
			errors.append("missing wall_%d" % k)
	var ia: Dictionary = Vox.anchor_info("wall", 2)
	if float(ia.get("fh", 0.0)) != 16.0 or float(ia.get("ay", 0.0)) != 72.0:
		errors.append("wall_2 anchor not the thick bake")
	var door: Node = world.get_node_or_null("StoreDoor")
	if door == null or door.get_child_count() < 2:
		errors.append("StoreDoor should hold the door and its cap sprite")

	## Nobody near: all opaque. Actor in front of segment 3 (x 292..356 area): that segment fades.
	var south_y := 100.0 + 384.0 + 9.0
	south.call("step", 1.0, south.call("collect_occluded"))
	for s in segs:
		if absf((s as Sprite2D).modulate.a - 1.0) > 0.001:
			errors.append("segment faded with nobody near")
			break
	var p := Node2D.new()
	world.add_child(p)
	p.global_position = Vector2(100 + 3 * 64 + 32, 100 + 384 - 20) ## 20 px inside the floor edge
	host.set("_players", [p])
	south.call("step", 0.05, south.call("collect_occluded"))
	var a_mid := float((segs[3] as Sprite2D).modulate.a)
	if a_mid >= 1.0 or a_mid <= FadeScript.FADE_ALPHA:
		errors.append("expected a partial fade after 0.05s, got %f" % a_mid)
	south.call("step", 0.5, south.call("collect_occluded"))
	if absf(float((segs[3] as Sprite2D).modulate.a) - FadeScript.FADE_ALPHA) > 0.001:
		errors.append("segment under the player did not reach FADE_ALPHA")
	if float((segs[8] as Sprite2D).modulate.a) != 1.0 or float((segs[0] as Sprite2D).modulate.a) != 1.0:
		errors.append("far segments faded")
	## It must take about FADE_SECS to fade fully.
	var q := Node2D.new()
	world.add_child(q)
	q.global_position = Vector2(100 + 6 * 64 + 32, 100 + 384 - 10)
	host.set("_clerks", [q])
	south.call("step", FadeScript.FADE_SECS * 1.01, south.call("collect_occluded"))
	if absf(float((segs[6] as Sprite2D).modulate.a) - FadeScript.FADE_ALPHA) > 0.01:
		errors.append("fade should finish in ~FADE_SECS")
	## Actor leaves: back to 1.0.
	p.global_position = Vector2(100 + 3 * 64 + 32, 100 + 100)
	south.call("step", 0.5, south.call("collect_occluded"))
	if absf(float((segs[3] as Sprite2D).modulate.a) - 1.0) > 0.001:
		errors.append("segment did not return to opaque")
	## A customer and a placed fixture fade too; perimeter wall colliders do not.
	var c := Node2D.new()
	customers.add_child(c)
	c.global_position = Vector2(100 + 1 * 64 + 32, 100 + 384 - 30)
	var obstacles: Array = host.get("_obstacles")
	obstacles.append(Rect2(100 + 8 * 64, 100 + 384 - 64, 128, 64)) ## 2x1 fixture touching the south edge
	south.call("step", 0.5, south.call("collect_occluded"))
	if float((segs[1] as Sprite2D).modulate.a) > FadeScript.FADE_ALPHA + 0.001:
		errors.append("customer did not fade its segment")
	if float((segs[8] as Sprite2D).modulate.a) > FadeScript.FADE_ALPHA + 0.001 or float((segs[9] as Sprite2D).modulate.a) > FadeScript.FADE_ALPHA + 0.001:
		errors.append("fixture did not fade its segments")
	## Wall colliders (obstacles outside the floor) must not count as occluders.
	var occ: Array = south.call("collect_occluded")
	for r in occ:
		if (r as Rect2).position.y > 100 + 384:
			errors.append("a perimeter wall collider was treated as a fixture")
			break
	## Freed actors must not crash the scan.
	c.free()
	p.free()
	south.call("step", 0.1, south.call("collect_occluded"))

	_finish(errors)


func _finish(errors: PackedStringArray) -> void:
	if errors.is_empty():
		print("OK south wall fade")
		get_tree().quit(0)
	else:
		for e in errors:
			printerr("FAIL: ", e)
		get_tree().quit(1)


func _host_script() -> GDScript:
	var scr := GDScript.new()
	scr.source_code = "extends Node2D\nvar _world: Node2D = null\nvar FLOOR_ORIGIN: Vector2 = Vector2.ZERO\nvar FLOOR_SIZE: Vector2 = Vector2.ZERO\nvar state = null\nvar _obstacles: Array[Rect2] = []\nvar _players: Array = []\nvar _clerks: Array = []\nvar _thieves: Array = []\nvar _customers: Node2D = null\nvar _door_caption: Label = null\n"
	scr.reload()
	return scr
