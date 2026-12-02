extends Node
## Headless: store door slides open for people in the doorway and closes after.
## Launched as its own scene so project autoloads exist.

const DoorScript = preload("res://scripts/store_door.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")


func _ready() -> void:
	print("store door check start")
	call_deferred("_run")


func _run() -> void:
	var errors: PackedStringArray = []
	var root := get_tree().root
	var host := Node.new()
	host.set_script(_host_script())
	root.add_child(host)
	var custs := Node2D.new()
	host.set("_customers", custs)
	host.add_child(custs)
	var door: Node2D = DoorScript.new()
	root.add_child(door)
	door.global_position = Vector2(600, 100)
	door.call("setup", host)

	## Every frame has art for all 4 facings and the 2-tile anchor.
	for id in DoorScript.FRAMES:
		for k in 4:
			if Vox.texture(id, k) == null:
				errors.append("missing texture %s_%d" % [id, k])
		var info: Dictionary = Vox.anchor_info(id, 0)
		if float(info.get("fw", 0.0)) != 128.0:
			errors.append("%s_0 fw expected 128 got %s" % [id, str(info.get("fw"))])

	## Nobody near: stays closed.
	door.call("step", 1.0, false)
	if door.get("open_t") != 0.0 or door.call("frame_index") != 0:
		errors.append("closed door moved with nobody near")

	## Zone geometry.
	if not door.call("in_zone", Vector2(600, 100)):
		errors.append("door origin not in zone")
	if not door.call("in_zone", Vector2(600 + 60, 100 + 50)):
		errors.append("doorway edge not in zone")
	if door.call("in_zone", Vector2(600 + 200, 100)):
		errors.append("far side counted as in zone")
	if door.call("in_zone", Vector2(600, 100 + 150)):
		errors.append("far inside counted as in zone")

	## Player in the doorway: slides through the sliding frames and fully opens.
	var p := Node2D.new()
	root.add_child(p)
	p.global_position = Vector2(610, 90)
	host.set("_players", [p])
	door.call("step", 0.1, door.call("_anyone_near"))
	var mid_frame: int = door.call("frame_index")
	if mid_frame < 1 or mid_frame > 2:
		errors.append("expected an intermediate sliding frame after 0.1s, got %d" % mid_frame)
	door.call("step", 0.5, door.call("_anyone_near"))
	if door.call("frame_index") != 3 or not is_equal_approx(door.get("open_t"), 1.0):
		errors.append("door not fully open with a player in the doorway")

	## Player leaves: holds open briefly, then closes.
	p.global_position = Vector2(610, 400)
	door.call("step", 0.3, door.call("_anyone_near"))
	if door.call("frame_index") != 3:
		errors.append("door closed before the hold time ended")
	door.call("step", 2.0, door.call("_anyone_near"))
	if door.call("frame_index") != 0 or door.get("open_t") != 0.0:
		errors.append("door did not close after the player left")

	## A customer (child of _customers) opens it; one far away does not.
	var far := Node2D.new()
	custs.add_child(far)
	far.global_position = Vector2(0, 0)
	door.call("step", 1.0, door.call("_anyone_near"))
	if door.call("frame_index") != 0:
		errors.append("far customer opened the door")
	var c := Node2D.new()
	custs.add_child(c)
	c.global_position = Vector2(590, 70)
	door.call("step", 1.0, door.call("_anyone_near"))
	if door.call("frame_index") != 3:
		errors.append("customer in the doorway did not open the door")

	## Freed customers must not crash the scan.
	c.free()
	far.free()
	door.call("step", 0.1, door.call("_anyone_near"))

	if errors.is_empty():
		print("OK store door")
		get_tree().quit(0)
	else:
		for e in errors:
			printerr("FAIL: ", e)
		get_tree().quit(1)


func _host_script() -> GDScript:
	var scr := GDScript.new()
	scr.source_code = "extends Node\nvar _players: Array = []\nvar _clerks: Array = []\nvar _thieves: Array = []\nvar _customers: Node2D = null\n"
	scr.reload()
	return scr
