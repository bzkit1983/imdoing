extends RefCounted
## Interactive Prep Phase world coordinator.
## Builds the closed shop + 10x10 staff lounge (west wall central auto-door),
## 9 placeholder-graphic lounge props, Closed door sign, idle NPCs, and
## routes interactions to PauseChrome-style overlays or real-time layout mode.

const StateScript = preload("res://scripts/game_state.gd")
const ProductVersion = preload("res://scripts/product_version.gd")
const StoreDoorScript = preload("res://scripts/store_door.gd")
const FloorTilesScript = preload("res://scripts/floor_tiles.gd")
const View3DMirror = preload("res://scripts/view3d/view3d_mirror.gd")
const SouthWallFadeScript = preload("res://scripts/south_wall_fade.gd")
const PlaceShell = preload("res://scripts/session/place_shell.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const EliteClerkCatalog = preload("res://scripts/session/elite_clerk_catalog.gd")
const PlayerScript = preload("res://scripts/player.gd")
const OverlayShellScript = preload("res://scripts/prep/prep_overlay_shell.gd")
const LayoutCtrlScript = preload("res://scripts/host/prep_layout_controller.gd")

const LOUNGE_W := 10
const LOUNGE_H := 10
const STAFF_DOOR_W := 90.0
const INTERACT_RANGE := 86.0

var host: Node
var active: bool = false
var overlay: CanvasLayer = null
var layout_ctrl: RefCounted = null

var _interactables: Array[Dictionary] = []
var _npcs: Array[Node2D] = []
var _prompt_label: Label = null
var _status_layer: CanvasLayer = null
var _design_hint_label: Label = null
var _focused_item: Dictionary = {}
var _overlay_page_active: bool = false


func bind(day_host: Node) -> void:
	host = day_host
	layout_ctrl = LayoutCtrlScript.new()
	layout_ctrl.bind(host, self)


func is_active() -> bool:
	return active


func is_modal_open() -> bool:
	if overlay != null and is_instance_valid(overlay) and overlay.is_open():
		return true
	if _overlay_page_active:
		return true
	return false


func enter() -> void:
	if host == null or host.state == null:
		return
	active = true
	_overlay_page_active = false
	host.phase = "prep"
	if host._prep != null:
		host._prep.visible = false
		host._prep.set_process_unhandled_input(false)
	_ensure_overlay()
	_ensure_status_banner()
	_build_prep_world(Vector2.INF, Vector2.ZERO)


func exit_to_ops() -> void:
	active = false
	_overlay_page_active = false
	if layout_ctrl != null:
		layout_ctrl.cleanup()
	if overlay != null and is_instance_valid(overlay):
		overlay.close_overlay()
	if _status_layer != null and is_instance_valid(_status_layer):
		_status_layer.queue_free()
	_status_layer = null
	_design_hint_label = null
	_interactables.clear()
	_npcs.clear()


func open_legacy_prep_page(page: String = "home", as_overlay: bool = false) -> void:
	if host == null or host._prep == null:
		return
	_overlay_page_active = as_overlay
	if host._prep.has_method("open_from_interactive_prep"):
		host._prep.call("open_from_interactive_prep", page, as_overlay)
	else:
		host._prep.visible = true
		host._prep.set_process_unhandled_input(true)
		host._prep._show_page(page)


func on_legacy_prep_closed() -> void:
	_overlay_page_active = false
	if active and host != null and host._prep != null:
		host._prep.visible = false
		host._prep.set_process_unhandled_input(false)
		rebuild_shop_area()


func rebuild_shop_area() -> void:
	if not active or host == null:
		return
	var saved_pos := Vector2.INF
	var saved_facing := Vector2.ZERO
	if host._player != null and is_instance_valid(host._player):
		saved_pos = host._player.global_position
		if host._player.get("facing") is Vector2:
			saved_facing = host._player.get("facing")
	var saved_npcs: Dictionary = {}
	for it in _interactables:
		if String(it.get("kind", "")) == "npc":
			var n = it.get("node", null)
			if n != null and is_instance_valid(n) and n is Node2D:
				saved_npcs[String(it.get("id", ""))] = {
					"pos": (n as Node2D).global_position,
					"facing": n.get("_facing") if n.get("_facing") is Vector2 else Vector2.DOWN,
				}
	var was_layout: bool = layout_ctrl != null and layout_ctrl.is_active()
	_build_prep_world(saved_pos, saved_facing, saved_npcs)
	if was_layout:
		set_npcs_visible(false)


func set_npcs_visible(vis: bool) -> void:
	for n in _npcs:
		if is_instance_valid(n):
			n.visible = vis


func _ensure_overlay() -> void:
	if overlay != null and is_instance_valid(overlay):
		return
	overlay = OverlayShellScript.new()
	overlay.name = "PrepOverlayShell"
	host.add_child(overlay)
	overlay.setup(host)


func _ensure_status_banner() -> void:
	if _status_layer != null and is_instance_valid(_status_layer):
		return
	_status_layer = CanvasLayer.new()
	_status_layer.name = "PrepStatusBanner"
	_status_layer.layer = 35
	host.add_child(_status_layer)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)
	center.offset_top = 14
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_status_layer.add_child(center)
	var pill := PanelContainer.new()
	pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.12, 0.10, 0.08, 0.80)
	sb.border_color = Color("f6d55c")
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(12)
	sb.content_margin_left = 20
	sb.content_margin_right = 20
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	pill.add_theme_stylebox_override("panel", sb)
	center.add_child(pill)
	var lab := Label.new()
	lab.text = Loc.t("prep.world.status_banner")
	UiFont.apply_title_bold(lab, 24)
	lab.add_theme_color_override("font_color", Color("fff4c2"))
	pill.add_child(lab)
	var tr_box := MarginContainer.new()
	tr_box.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	tr_box.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	tr_box.offset_top = 14
	tr_box.offset_right = -18
	tr_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_status_layer.add_child(tr_box)
	var hint_pill := PanelContainer.new()
	hint_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var hsb := StyleBoxFlat.new()
	hsb.bg_color = Color(0.12, 0.10, 0.08, 0.78)
	hsb.border_color = Color("cbbca0")
	hsb.set_border_width_all(1)
	hsb.set_corner_radius_all(10)
	hsb.content_margin_left = 14
	hsb.content_margin_right = 14
	hsb.content_margin_top = 6
	hsb.content_margin_bottom = 6
	hint_pill.add_theme_stylebox_override("panel", hsb)
	tr_box.add_child(hint_pill)
	_design_hint_label = Label.new()
	UiFont.apply_label(_design_hint_label, 18)
	_design_hint_label.add_theme_color_override("font_color", Color("fff4c2"))
	hint_pill.add_child(_design_hint_label)
	refresh_design_hint()


func refresh_design_hint() -> void:
	if _design_hint_label == null or not is_instance_valid(_design_hint_label):
		return
	var in_design: bool = layout_ctrl != null and layout_ctrl.is_active()
	_design_hint_label.text = Loc.t("prep.world.design_hint_exit") if in_design else Loc.t("prep.world.design_hint_enter")


func _build_prep_world(keep_player_pos: Vector2, keep_player_facing: Vector2 = Vector2.ZERO, keep_npcs: Dictionary = {}) -> void:
	host._clear_world()
	_interactables.clear()
	_npcs.clear()
	_focused_item = {}

	var cs := float(StateScript.CELL)
	host.FLOOR_SIZE = Vector2(float(host.state.grid_w) * cs, float(host.state.grid_h) * cs)
	var world := Node2D.new()
	world.name = "World"
	world.y_sort_enabled = true
	host.add_child(world)
	host._world = world

	## 1. Shop floor + walls (with central west staff door) + Closed north door
	host._world_build.build_floor()
	_build_shop_walls_and_doors()

	## 2. 10x10 Staff Lounge to the west of the shop
	_build_staff_lounge()

	## 3. Shop furniture (read-only in normal prep, editable in layout mode)
	var nodes: Array[Node2D] = []
	host._world_build.build_furniture(nodes)

	## 4. Spawn local player with visuals + Camera2D tracking
	const SkinCatalog = preload("res://scripts/session/skin_catalog.gd")
	var skin := "player"
	if host.state != null and host.state.has_method("appearance_skin_id"):
		skin = String(host.state.appearance_skin_id())
	var p: CharacterBody2D = host._make_player(SkinCatalog.normalize(skin))
	p.seat_id = 0
	p.stats = host.state
	var spawn_pos := keep_player_pos
	if spawn_pos == Vector2.INF:
		spawn_pos = host.FLOOR_ORIGIN + Vector2(host.FLOOR_SIZE.x * 0.5, host.FLOOR_SIZE.y * 0.5)
	p.position = spawn_pos
	world.add_child(p)
	if keep_player_facing.length_squared() > 0.01:
		p.facing = keep_player_facing
		if p.has_method("_update_visuals"):
			p.call("_update_visuals")
	var cam := Camera2D.new()
	cam.enabled = true
	p.add_child(cam)
	cam.make_current()
	p.camera = cam
	host._player = p
	host._players.clear()
	host._players.append(p)
	if host.has_method("apply_camera_view"):
		host.apply_camera_view()
	## D 路線 3D 呈現（docs/alpha/art-route-d-3d-view.md）：Prep 世界也用 3D 畫面。
	View3DMirror.attach_if_enabled(host)

	## 5. Spawn idle NPCs / clerks in lounge (no restock AI)
	_spawn_prep_npcs(keep_npcs)

	## 6. Floating interact prompt
	_prompt_label = Label.new()
	_prompt_label.z_index = 30
	_prompt_label.visible = false
	UiFont.apply_label(_prompt_label, 20)
	_prompt_label.add_theme_color_override("font_color", Color("fff4c2"))
	_prompt_label.add_theme_color_override("font_outline_color", Color("121212"))
	_prompt_label.add_theme_constant_override("outline_size", 5)
	world.add_child(_prompt_label)


func _build_shop_walls_and_doors() -> void:
	var wb = host._world_build
	var t := 18.0
	var o: Vector2 = host.FLOOR_ORIGIN
	var s: Vector2 = host.FLOOR_SIZE
	var door_w := 90.0
	var mid_x := o.x + s.x * 0.5
	var mid_y := o.y + s.y * 0.5

	## North wall (solid across entrance in prep so player cannot walk outside, plus door visual)
	wb.solid(Rect2(o.x - t, o.y - t, s.x + t * 2.0, t))
	## South wall
	wb.solid(Rect2(o.x - t, o.y + s.y, s.x + t * 2.0, t))
	## East wall
	wb.solid(Rect2(o.x + s.x, o.y, t, s.y))
	## West wall split at center for staff door
	var top_h := maxf(0.0, (mid_y - STAFF_DOOR_W * 0.5) - o.y)
	var bot_y := mid_y + STAFF_DOOR_W * 0.5
	var bot_h := maxf(0.0, (o.y + s.y) - bot_y)
	if top_h > 1.0:
		wb.solid(Rect2(o.x - t, o.y, t, top_h))
	if bot_h > 1.0:
		wb.solid(Rect2(o.x - t, bot_y, t, bot_h))

	var north_y := o.y - t * 0.5
	var south_y := o.y + s.y + t * 0.5
	var west_x := o.x - t * 0.5
	var east_x := o.x + s.x + t * 0.5
	wb.run_wall(Vector2(o.x, north_y), Vector2(mid_x - door_w * 0.5, north_y), 0)
	wb.run_wall(Vector2(mid_x + door_w * 0.5, north_y), Vector2(o.x + s.x, north_y), 0)
	var south: Node2D = SouthWallFadeScript.new()
	south.name = "SouthWalls"
	south.y_sort_enabled = true
	host._world.add_child(south)
	var south_segs: Array[Sprite2D] = wb.run_wall(Vector2(o.x, south_y), Vector2(o.x + s.x, south_y), 2, south)
	south.call("setup", host, south_segs, o.y + s.y)
	if top_h > 8.0:
		wb.run_wall(Vector2(west_x, o.y), Vector2(west_x, mid_y - STAFF_DOOR_W * 0.5), 1)
	if bot_h > 8.0:
		wb.run_wall(Vector2(west_x, bot_y), Vector2(west_x, o.y + s.y), 1)
	wb.run_wall(Vector2(east_x, o.y), Vector2(east_x, o.y + s.y), 3)

	## North entrance door (Closed sign, interactable to start ops)
	var door_pos := Vector2(mid_x, north_y)
	var door: Node2D = StoreDoorScript.new()
	door.name = "StoreDoor"
	door.z_index = -4
	door.position = door_pos
	host._world.add_child(door)
	door.call("setup", null)  ## null host keeps entrance door closed in prep

	var sign_node := _ClosedSignNode.new()
	sign_node.position = Vector2(mid_x, o.y + 10.0)
	sign_node.z_index = 6
	sign_node.text = Loc.t("prep.world.closed_sign")
	host._world.add_child(sign_node)

	_interactables.append({
		"id": "front_door",
		"kind": "door",
		"pos": Vector2(mid_x, o.y + 28.0),
		"label": Loc.t("prep.world.door_action"),
	})

	## Staff auto-door on west wall center
	var staff_door: Node2D = StoreDoorScript.new()
	staff_door.name = "StaffDoor"
	staff_door.z_index = -4
	staff_door.position = Vector2(west_x, mid_y)
	staff_door.rotation = PI * 0.5
	host._world.add_child(staff_door)
	staff_door.call("setup", host)


func _build_staff_lounge() -> void:
	var wb = host._world_build
	var cs := float(StateScript.CELL)
	var t := 18.0
	var shop_o: Vector2 = host.FLOOR_ORIGIN
	var shop_s: Vector2 = host.FLOOR_SIZE
	var mid_y := shop_o.y + shop_s.y * 0.5
	var l_size := Vector2(float(LOUNGE_W) * cs, float(LOUNGE_H) * cs)
	var l_origin := Vector2(shop_o.x - l_size.x - t, mid_y - l_size.y * 0.5)

	## Lounge floor
	var l_floor: Node2D = FloorTilesScript.new()
	l_floor.name = "LoungeFloor"
	l_floor.z_index = -8
	host._world.add_child(l_floor)
	l_floor.call("setup", l_origin, l_size, StateScript.CELL, PlaceShell.floor_model_id(host.state))
	l_floor.modulate = Color(0.92, 0.90, 0.86, 1.0)

	## Lounge outer walls (north, south, west) + east wall segments outside shop height
	wb.solid(Rect2(l_origin.x - t, l_origin.y - t, l_size.x + t * 2.0, t))
	wb.solid(Rect2(l_origin.x - t, l_origin.y + l_size.y, l_size.x + t * 2.0, t))
	wb.solid(Rect2(l_origin.x - t, l_origin.y, t, l_size.y))
	var north_y := l_origin.y - t * 0.5
	var south_y := l_origin.y + l_size.y + t * 0.5
	var west_x := l_origin.x - t * 0.5
	wb.run_wall(Vector2(l_origin.x, north_y), Vector2(l_origin.x + l_size.x, north_y), 0)
	wb.run_wall(Vector2(l_origin.x, south_y), Vector2(l_origin.x + l_size.x, south_y), 2)
	wb.run_wall(Vector2(west_x, l_origin.y), Vector2(west_x, l_origin.y + l_size.y), 1)
	## Seal east wall of lounge above/below shop west wall if lounge is taller than shop
	if l_origin.y < shop_o.y:
		wb.solid(Rect2(l_origin.x + l_size.x, l_origin.y, t, shop_o.y - l_origin.y))
	if l_origin.y + l_size.y > shop_o.y + shop_s.y:
		wb.solid(Rect2(l_origin.x + l_size.x, shop_o.y + shop_s.y, t, (l_origin.y + l_size.y) - (shop_o.y + shop_s.y)))

	## 9 Staff Lounge Props (simple geometric placeholder graphics for round 1)
	var props: Array[Dictionary] = [
		{"id": "computer", "cell": Vector2(1.5, 1.5), "color": Color("4a90d9"), "shape": "rect", "key": "prep.prop.computer"},
		{"id": "roster", "cell": Vector2(4.0, 1.2), "color": Color("e67e22"), "shape": "board", "key": "prep.prop.roster"},
		{"id": "phone", "cell": Vector2(6.5, 1.2), "color": Color("27ae60"), "shape": "phone", "key": "prep.prop.phone"},
		{"id": "arcade", "cell": Vector2(8.5, 1.5), "color": Color("9b59b6"), "shape": "arcade", "key": "prep.prop.arcade"},
		{"id": "dressing_room", "cell": Vector2(1.5, 5.0), "color": Color("e84393"), "shape": "closet", "key": "prep.prop.dressing"},
		{"id": "gym", "cell": Vector2(1.5, 8.2), "color": Color("c0392b"), "shape": "gym", "key": "prep.prop.gym"},
		{"id": "potted_plant", "cell": Vector2(4.5, 8.2), "color": Color("2ecc71"), "shape": "plant", "key": "prep.prop.plant"},
		{"id": "gacha", "cell": Vector2(7.5, 8.2), "color": Color("f1c40f"), "shape": "gacha", "key": "prep.prop.gacha"},
	]
	if ProductVersion.TEST_TOOLS:
		props.append({"id": "crystal_ball", "cell": Vector2(5.0, 4.8), "color": Color("00cec9"), "shape": "orb", "key": "prep.prop.crystal"})

	for pr in props:
		var c: Vector2 = pr["cell"]
		var pos := l_origin + c * cs
		var node := _LoungePropNode.new()
		node.position = pos
		node.color = pr["color"]
		node.shape = String(pr["shape"])
		node.label_text = Loc.t(String(pr["key"]))
		host._world.add_child(node)
		_interactables.append({
			"id": String(pr["id"]),
			"kind": "prop",
			"pos": pos,
			"label": node.label_text,
		})


func _spawn_prep_npcs(keep_npcs: Dictionary = {}) -> void:
	## Spawn all on-duty regular clerks and elite clerks currently in the store,
	## using their real animated Vox models in random stroll / idle mode (no restock AI).
	if host == null or host.state == null:
		return
	var cs := float(StateScript.CELL)
	var shop_o: Vector2 = host.FLOOR_ORIGIN
	var shop_s: Vector2 = host.FLOOR_SIZE
	var mid_y := shop_o.y + shop_s.y * 0.5
	var l_size := Vector2(float(LOUNGE_W) * cs, float(LOUNGE_H) * cs)
	var l_origin := Vector2(shop_o.x - l_size.x - 18.0, mid_y - l_size.y * 0.5)
	var lounge_rect := Rect2(l_origin + Vector2(64, 64), l_size - Vector2(128, 128))
	var shop_rect := Rect2(shop_o + Vector2(64, 64), shop_s - Vector2(128, 128))

	var idx := 0
	for c in host.state.clerks:
		if host.state.merchant != null and host.state.merchant.away("clerk", String(c.get("merchant_id", ""))):
			continue
		var role := String(c.get("role", "restock"))
		var mid := "clerk_" + role
		if not Vox.has_anim(mid, "idle"):
			mid = "clerk_restock"
		var cname := String(c.get("name", ""))
		if cname == "":
			cname = Loc.t("prep.npc.staff_name")
		var npc_id := "clerk_%d" % idx
		var bounds := lounge_rect if (idx % 2 == 0) else shop_rect
		var spawn_pos := Vector2(
			randf_range(bounds.position.x, bounds.end.x),
			randf_range(bounds.position.y, bounds.end.y)
		)
		var init_facing := Vector2.DOWN
		if keep_npcs.has(npc_id):
			spawn_pos = keep_npcs[npc_id]["pos"]
			init_facing = keep_npcs[npc_id]["facing"]
		_add_prep_npc(npc_id, cname, mid, spawn_pos, bounds, init_facing)
		idx += 1

	for row in host.state.on_duty_elite_clerks():
		var eid := String(row.get("id", ""))
		if eid == "" or not EliteClerkCatalog.exists(eid):
			continue
		var mid := EliteClerkCatalog.model_id(eid)
		if not Vox.has_anim(mid, "idle"):
			mid = "clerk_cashier"
		var ename := EliteClerkCatalog.display_name(eid)
		var npc_id := "elite_%s" % eid
		var bounds := lounge_rect if (idx % 2 == 0) else shop_rect
		var spawn_pos := Vector2(
			randf_range(bounds.position.x, bounds.end.x),
			randf_range(bounds.position.y, bounds.end.y)
		)
		var init_facing := Vector2.DOWN
		if keep_npcs.has(npc_id):
			spawn_pos = keep_npcs[npc_id]["pos"]
			init_facing = keep_npcs[npc_id]["facing"]
		_add_prep_npc(npc_id, ename, mid, spawn_pos, bounds, init_facing)
		idx += 1


func _add_prep_npc(npc_id: String, npc_name: String, model_id: String, spawn_pos: Vector2, roam_rect: Rect2, init_facing: Vector2 = Vector2.DOWN) -> void:
	var npc := _PrepNpcNode.new()
	npc.position = spawn_pos
	npc.npc_name = npc_name
	npc.model_id = model_id
	npc.roam_rect = roam_rect
	npc._facing = init_facing
	host._world.add_child(npc)
	_npcs.append(npc)
	_interactables.append({
		"id": npc_id,
		"kind": "npc",
		"node": npc,
		"pos": spawn_pos,
		"label": npc_name,
	})


func tick(delta: float) -> void:
	if not active or host == null:
		return
	if layout_ctrl != null and layout_ctrl.is_active():
		layout_ctrl.tick(delta)
		if _prompt_label != null and is_instance_valid(_prompt_label):
			_prompt_label.visible = false
		return
	if is_modal_open():
		if _prompt_label != null and is_instance_valid(_prompt_label):
			_prompt_label.visible = false
		return
	_update_nearest_interactable()


func _update_nearest_interactable() -> void:
	_focused_item = {}
	if host._player == null or not is_instance_valid(host._player):
		return
	var ppos: Vector2 = host._player.global_position
	var best_d := INTERACT_RANGE * INTERACT_RANGE
	for it in _interactables:
		var node_ref = it.get("node", null)
		if node_ref != null and is_instance_valid(node_ref) and node_ref is Node2D:
			it["pos"] = (node_ref as Node2D).global_position
		var d := ppos.distance_squared_to(it["pos"])
		if d < best_d:
			best_d = d
			_focused_item = it
	if _prompt_label != null and is_instance_valid(_prompt_label):
		if _focused_item.is_empty():
			_prompt_label.visible = false
		else:
			var lbl := String(_focused_item.get("label", ""))
			if String(_focused_item.get("kind", "")) == "npc":
				_prompt_label.text = lbl
			else:
				_prompt_label.text = Loc.t("prep.world.interact_prompt", [lbl])
			_prompt_label.position = (_focused_item["pos"] as Vector2) + Vector2(-64, -52)
			_prompt_label.visible = true


func handle_input(event: InputEvent) -> bool:
	if not active or host == null:
		return false
	if is_modal_open():
		return false
	if not event.is_pressed() or event.is_echo():
		return false
	## View Button toggles real-time shop layout mode
	if event.is_action_pressed(Controls.CAMERA_VIEW):
		layout_ctrl.toggle()
		refresh_design_hint()
		return true
	if layout_ctrl != null and layout_ctrl.is_active():
		return layout_ctrl.handle_input(event)
	if event.is_action_pressed(Controls.INTERACT):
		if not _focused_item.is_empty():
			_activate_interactable(_focused_item)
			return true
	return false


func _activate_interactable(it: Dictionary) -> void:
	var id := String(it.get("id", ""))
	var kind := String(it.get("kind", ""))
	if kind == "door":
		_open_start_day_confirm()
		return
	if kind == "npc":
		overlay.open_info(String(it.get("label", "")), Loc.t("prep.npc.staff_greeting"))
		return
	match id:
		"computer":
			overlay.open_menu(
				Loc.t("prep.prop.computer"),
				"",
				[
					{"id": "branches", "label": Loc.t("prep.fn.branch")},
					{"id": "rating_history", "label": Loc.t("prep.fn.rating")},
					{"id": "furn", "label": Loc.t("prep.fn.buy_shop")},
					{"id": "expand", "label": Loc.t("prep.fn.expand")},
				],
				func(pick: Dictionary) -> void: _route_prop_page(String(pick.get("id", "")))
			)
		"roster":
			overlay.open_menu(
				Loc.t("prep.prop.roster"),
				"",
				[
					{"id": "clerks", "label": Loc.t("prep.fn.clerk")},
					{"id": "merchant", "label": Loc.t("prep.fn.merchant")},
				],
				func(pick: Dictionary) -> void: _route_prop_page(String(pick.get("id", "")))
			)
		"phone":
			overlay.open_menu(
				Loc.t("prep.prop.phone"),
				"",
				[
					{"id": "hub_goods", "label": Loc.t("prep.fn.goods")},
				],
				func(pick: Dictionary) -> void: _route_prop_page(String(pick.get("id", "")))
			)
		"arcade":
			_route_prop_page("hub_minigames")
		"dressing_room":
			_route_prop_page("look")
		"gym":
			overlay.open_menu(
				Loc.t("prep.prop.gym"),
				"",
				[
					{"id": "stats", "label": Loc.t("prep.fn.stats")},
					{"id": "skills", "label": Loc.t("prep.fn.skills")},
				],
				func(pick: Dictionary) -> void: _route_prop_page(String(pick.get("id", "")))
			)
		"potted_plant":
			_route_prop_page("cultivate")
		"gacha":
			_route_prop_page("ops_loadout")
		"crystal_ball":
			_route_prop_page("hub_sys")


func _route_prop_page(page_id: String) -> void:
	open_legacy_prep_page(page_id, true)


func _open_start_day_confirm() -> void:
	overlay.open_confirm(
		Loc.t("prep.world.open_confirm_title"),
		Loc.t("prep.world.open_confirm_body"),
		func() -> void: _try_start_day()
	)


func _try_start_day() -> void:
	if host == null or host.state == null:
		return
	var blockers: PackedStringArray = host.state.open_blockers()
	if not blockers.is_empty():
		overlay.open_info(Loc.t("prep.world.open_blocked_title"), "\n".join(blockers))
		return
	exit_to_ops()
	if host._prep != null and host._prep.has_method("trigger_open_day_from_world"):
		host._prep.call("trigger_open_day_from_world")
	else:
		host._begin_day()


class _ClosedSignNode extends Node2D:
	var text: String = "Closed"

	func _ready() -> void:
		var lab := Label.new()
		lab.text = text
		lab.position = Vector2(-42, -14)
		UiFont.apply_label(lab, 18)
		lab.add_theme_color_override("font_color", Color("ffffff"))
		add_child(lab)

	func _draw() -> void:
		draw_rect(Rect2(-48, -16, 96, 30), Color("b83227"), true)
		draw_rect(Rect2(-48, -16, 96, 30), Color("fff4c2"), false, 2.0)


class _LoungePropNode extends StaticBody2D:
	var color: Color = Color.WHITE
	var shape: String = "rect"
	var label_text: String = ""

	func _ready() -> void:
		collision_layer = 2
		collision_mask = 0
		var col := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = Vector2(44, 44)
		col.shape = rect
		add_child(col)
		var lab := Label.new()
		lab.text = label_text
		lab.position = Vector2(-56, 26)
		lab.custom_minimum_size = Vector2(112, 0)
		lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		UiFont.apply_label(lab, 14)
		lab.add_theme_color_override("font_color", Color("fff4c2"))
		lab.add_theme_color_override("font_outline_color", Color("121212"))
		lab.add_theme_constant_override("outline_size", 4)
		add_child(lab)

	func _draw() -> void:
		if shape == "orb" or shape == "plant" or shape == "gacha":
			draw_circle(Vector2.ZERO, 22.0, color)
			draw_arc(Vector2.ZERO, 22.0, 0.0, TAU, 24, Color("1a1a1a"), 2.5)
		else:
			draw_rect(Rect2(-22, -22, 44, 44), color, true)
			draw_rect(Rect2(-22, -22, 44, 44), Color("1a1a1a"), false, 2.5)


class _PrepNpcNode extends CharacterBody2D:
	var npc_name: String = ""
	var model_id: String = "clerk_restock"
	var roam_rect: Rect2 = Rect2()
	var _body: AnimatedSprite2D = null
	var _facing := Vector2.DOWN
	var _state: String = "idle"
	var _timer: float = 1.5
	var _target := Vector2.ZERO
	const WALK_SPEED := 72.0

	func _ready() -> void:
		collision_layer = 0
		collision_mask = 1 | 2
		var shape := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = Vector2(24, 24)
		shape.shape = rect
		add_child(shape)
		_body = Vox.animated(model_id)
		if _body != null:
			add_child(_body)
			Vox.play_anim(_body, model_id, "idle", _facing)
		_timer = randf_range(1.0, 3.5)

	func _physics_process(delta: float) -> void:
		if not visible:
			return
		_timer -= delta
		if _state == "idle":
			velocity = Vector2.ZERO
			if _timer <= 0.0:
				_pick_next_state()
		else:
			var to_t := _target - global_position
			if to_t.length() < 12.0 or _timer <= 0.0:
				_state = "idle"
				_timer = randf_range(2.0, 4.5)
				velocity = Vector2.ZERO
			else:
				_facing = to_t.normalized()
				velocity = _facing * WALK_SPEED
				move_and_slide()
				if get_slide_collision_count() > 0:
					_state = "idle"
					_timer = randf_range(1.2, 2.5)
					velocity = Vector2.ZERO
		if _body != null:
			Vox.play_anim(_body, model_id, "walk" if velocity.length_squared() > 4.0 else "idle", _facing)

	func _pick_next_state() -> void:
		if randf() < 0.35 or roam_rect.size.x < 16.0 or roam_rect.size.y < 16.0:
			_state = "idle"
			_timer = randf_range(2.0, 4.5)
			return
		_state = "stroll"
		_target = Vector2(
			randf_range(roam_rect.position.x, roam_rect.end.x),
			randf_range(roam_rect.position.y, roam_rect.end.y)
		)
		_timer = randf_range(2.5, 5.5)
