extends Node
## Dev tool (not a CI check): boot the live demo into a day with the D-route 3D view on,
## let it run a few seconds, and save screenshots. Needs a real display (xvfb-run), not --headless.
## Run via tools/view3d_shot.py.

const OUT_DIR := "user://view3d_shots"
var _game: Node
var _t := 0.0
## [time, file, camera preset, 3D on, camera view, player y (fraction of floor depth)]
var _shots := [
	[6.0, "3d_normal_p1", 1, true, "normal", 0.45],
	[6.1, "2d_normal", 1, false, "normal", 0.45],
	[6.6, "3d_overview_p1", 1, true, "overview", 0.45],
	[6.7, "2d_overview", 1, false, "overview", 0.45],
	[7.2, "3d_overview_p0", 0, true, "overview", 0.45],
	[7.6, "3d_overview_p2", 2, true, "overview", 0.45],
	[8.0, "3d_overview_p3", 3, true, "overview", 0.45],
	[9.0, "3d_south_wall_fade", 1, true, "normal", 0.97],
	[10.0, "3d_south_wall_solid", 1, true, "normal", 0.6],
	[11.0, "3d_door_open", 1, true, "normal", 0.02],
	[12.0, "2d_door_open", 1, false, "normal", 0.02],
	## 7th field "pitch:<deg>": right-stick pitch adjustment (limits 35°–75°).
	[12.6, "3d_pitch_min", 1, true, "normal", 0.45, "pitch:-30"],
	[13.2, "3d_pitch_max", 1, true, "normal", 0.45, "pitch:40"],
	[13.8, "3d_corner_nw", 1, true, "normal", 0.0, "at:0.04,0.06"],
	[14.4, "3d_corner_ne", 1, true, "normal", 0.0, "at:0.96,0.06"],
	[15.0, "3d_corner_sw", 1, true, "normal", 0.0, "at:0.04,0.9"],
	[15.6, "3d_corner_se", 1, true, "normal", 0.0, "at:0.96,0.9"],
	## Behind the dry shelves (x-ray: hidden parts show through faintly).
	[16.2, "3d_behind_shelf", 1, true, "normal", 0.0, "at:0.42,0.385"],
	[16.8, "3d_behind_shelf_b", 1, true, "normal", 0.0, "at:0.42,0.40"],
	[17.4, "3d_behind_cold_a", 1, true, "normal", 0.0, "at:0.12,0.155"],
	[18.0, "3d_behind_cold_b", 1, true, "normal", 0.0, "at:0.12,0.175"],
	[18.6, "3d_behind_cold_c", 1, true, "normal", 0.0, "at:0.12,0.195"],
]
## `-- --prep`: Prep world (staff lounge, layout mode 3D grid / ghost). 7th field: action before the shot.
var _prep_shots := [
	[3.0, "prep_3d_overview", 1, true, "overview", 0.5, ""],
	[3.2, "prep_2d_overview", 1, false, "overview", 0.5, ""],
	[3.8, "prep_3d_normal", 1, true, "normal", 0.5, ""],
	[4.6, "prep_layout_3d", 1, true, "normal", 0.5, "layout"],
	[5.0, "prep_layout_2d", 1, false, "normal", 0.5, ""],
	[5.6, "prep_layout_3d_b", 1, true, "normal", 0.25, ""],
	[6.4, "prep_lounge_3d", 1, true, "normal", 0.5, "west"],
	[6.6, "prep_lounge_2d", 1, false, "normal", 0.5, "west"],
	## Overview follows the player into the lounge.
	[8.0, "prep_lounge_overview_3d", 1, true, "overview", 0.5, "west_nolayout"],
	[8.4, "prep_lounge_overview_2d", 1, false, "overview", 0.5, "west_nolayout"],
]
var _i := 0
var _started := false
var _busy := false


func _ready() -> void:
	var mirror = load("res://scripts/view3d/view3d_mirror.gd")
	## `--start2d`: like a plain debug run (3D layer attached but hidden until toggled).
	mirror.enabled_flag = 0 if OS.get_cmdline_user_args().has("--start2d") else 1
	_game = load("res://scenes/demo.tscn").instantiate()
	get_tree().root.call_deferred("add_child", _game)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))


func _process(delta: float) -> void:
	_t += delta
	if not _started and _t > 1.0:
		_started = true
		var sc := 3
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--scenario="):
				sc = int(a.get_slice("=", 1))
		_game.get("state").apply_scenario(sc)
		if OS.get_cmdline_user_args().has("--prep"):
			_shots = _prep_shots
			_game.get("_prep_world").enter()
			_t = 0.0
			return
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--skin="):
				_game.get("state").set("skin_id", a.get_slice("=", 1))
		_game.call("_begin_day")
		_t = 0.0
		return
	for n in ["TitleScreen", "LoadingScreen"]:
		var layer := _game.get_node_or_null(n)
		if layer is CanvasLayer:
			(layer as CanvasLayer).visible = false
	if _game.get("_tutorial") != null and _game.get("_tutorial").has_method("close_modal_if_open"):
		_game.get("_tutorial").close_modal_if_open()
	if not _started or _busy or _i >= _shots.size():
		return
	var shot: Array = _shots[_i]
	if _t < float(shot[0]):
		return
	_busy = true
	if _i == 0:
		_stock_shelves()
		if OS.get_cmdline_user_args().has("--carry"):
			_give_boxes()
	if shot.size() > 6 and String(shot[6]) == "layout":
		var ctrl = _game.get("_prep_world").get("layout_ctrl")
		ctrl.enter_mode()
		ctrl.set("_held_type", "shelf_dry_12")
		ctrl.set("_held_rot", 0)
	var pl = _game.get("_player")
	if pl != null:
		if shot.size() > 6 and String(shot[6]) == "west_nolayout":
			var lc = _game.get("_prep_world").get("layout_ctrl")
			if lc != null and lc.is_active():
				lc.exit_mode()
		var fx := -0.12 if shot.size() > 6 and String(shot[6]).begins_with("west") else 0.5
		var fy := float(shot[5])
		## 7th field "at:<fx>,<fy>": player at that floor fraction (camera follows).
		if shot.size() > 6 and String(shot[6]).begins_with("at:"):
			var xy := String(shot[6]).trim_prefix("at:").split(",")
			fx = float(xy[0])
			fy = float(xy[1])
		pl.global_position = _game.get("FLOOR_ORIGIN") + _game.get("FLOOR_SIZE") * Vector2(fx, fy)
	PlatformServices.set_camera_view(String(shot[4]))
	var mirror = load("res://scripts/view3d/view3d_mirror.gd")
	mirror.camera_preset = int(shot[2])
	var tag := String(shot[6]) if shot.size() > 6 else ""
	mirror.pitch_adjust = float(tag.trim_prefix("pitch:")) if tag.begins_with("pitch:") else 0.0
	var v3 := _game.get_node_or_null("View3D")
	if v3 != null and bool(v3.get("_showing_3d")) != bool(shot[3]):
		if OS.get_cmdline_user_args().has("--start2d"):
			## Exercise the real dev key path (polled F9 / Ctrl+9) instead of calling the toggle directly.
			await _tap_key(KEY_F9 if _i % 2 == 0 else KEY_9, _i % 2 == 1)
			print("[view3d_shot] key toggle -> showing_3d=", v3.get("_showing_3d"), " want=", shot[3])
		else:
			v3.call("_set_showing_3d", bool(shot[3]))
	for _f in 4:
		await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var path := ProjectSettings.globalize_path(OUT_DIR + "/" + String(shot[1]) + ".png")
	img.save_png(path)
	print("[view3d_shot] saved ", path, " fps=", Engine.get_frames_per_second())
	_i += 1
	_busy = false
	if _i >= _shots.size():
		get_tree().quit()


func _tap_key(key: Key, with_ctrl: bool) -> void:
	for pressed in [true, false]:
		if with_ctrl:
			var c := InputEventKey.new()
			c.keycode = KEY_CTRL
			c.physical_keycode = KEY_CTRL
			c.pressed = pressed
			Input.parse_input_event(c)
		var e := InputEventKey.new()
		e.keycode = key
		e.physical_keycode = key
		e.ctrl_pressed = with_ctrl
		e.pressed = pressed
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		for _f in 3:
			await get_tree().process_frame


## Fill every shelf with its category's first SKU so the 3D goods show up in the shots.
## `-- --carry`: the player holds a few boxes (carry visuals on the character).
func _give_boxes() -> void:
	var T = load("res://scripts/tuning.gd")
	var pl = _game.get("_player")
	if pl == null:
		return
	for sku in [T.DRY_SKUS[0], T.DRY_SKUS[1], T.FROZEN_SKUS[0]]:
		pl.get("inventory").take_box(String(sku))
	print("[view3d_shot] carrying ", pl.get("inventory").count())


func _stock_shelves() -> void:
	var T = load("res://scripts/tuning.gd")
	var shelves: Variant = _game.get("shelves")
	if not (shelves is Array):
		return
	for sh in shelves:
		if sh == null or not is_instance_valid(sh):
			continue
		var cat := String(sh.get("category"))
		var list: Array = T.DRY_SKUS if cat == T.CAT_DRY else (T.FROZEN_SKUS if cat == T.CAT_FROZEN else T.ICE_SKUS)
		sh.set("sku", String(list[0]))
		sh.set("count", int(sh.get("capacity")))
		sh.call("_refresh")
		print("[view3d_shot] stocked ", cat, " ", list[0], " x", sh.get("count"))
	var v3 := _game.get_node_or_null("View3D")
	if v3 != null:
		var props := v3.get_node_or_null("Props")
		if props != null:
			print("[view3d_shot] GLB props: ", props.get_child_count())
