extends RefCounted
## Real-time shop layout mode controller for Interactive Prep Phase.
## Handles View toggle, pickup/ghost/place, LB/RB rotate, B store, X storage picker,
## Y restock default SKU picker, and D-Pad shop width/length resize.

const StateScript = preload("res://scripts/game_state.gd")
const Tuning = preload("res://scripts/tuning.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")

var host: Node
var prep_world: RefCounted
var active: bool = false

var _held_type: String = ""
var _held_rot: int = 0
var _held_default_sku: String = ""
var _held_pair_id: String = ""
var _held_from_map: bool = false
var _held_origin := Vector2i.ZERO

var _grid_overlay: Node2D = null
var _ghost_node: Node2D = null
var _hud_layer: CanvasLayer = null
var _hud_label: Label = null
var _toast_label: Label = null
var _toast_left: float = 0.0
var _last_target_cell := Vector2i(-1, -1)


func bind(day_host: Node, p_world: RefCounted) -> void:
	host = day_host
	prep_world = p_world


func is_active() -> bool:
	return active


func is_holding() -> bool:
	return _held_type != ""


func toggle() -> void:
	if active:
		exit_mode()
	else:
		enter_mode()


func enter_mode() -> void:
	if active or host == null:
		return
	active = true
	_clear_hold_vars()
	_set_other_actors_visible(false)
	_ensure_visuals()
	_refresh_hud()
	show_toast(Loc.t("prep.layout.entered"))


func exit_mode() -> void:
	if not active:
		return
	if _held_type != "" and _held_from_map and host != null and host.state != null:
		## Restore lifted item to origin if still valid; otherwise leave in storage.
		if host.state.can_place(_held_type, _held_origin.x, _held_origin.y, _held_rot):
			host.state.place_item(_held_type, _held_origin.x, _held_origin.y, _held_rot, _held_default_sku, _held_pair_id)
			prep_world.rebuild_shop_area()
	_clear_hold_vars()
	active = false
	_destroy_visuals()
	_set_other_actors_visible(true)


func cleanup() -> void:
	_clear_hold_vars()
	active = false
	_destroy_visuals()


func _clear_hold_vars() -> void:
	_held_type = ""
	_held_rot = 0
	_held_default_sku = ""
	_held_pair_id = ""
	_held_from_map = false
	_held_origin = Vector2i.ZERO


func _set_other_actors_visible(vis: bool) -> void:
	if host == null:
		return
	for c in host._clerks:
		if is_instance_valid(c):
			c.visible = vis
	if prep_world != null:
		prep_world.set_npcs_visible(vis)


func _ensure_visuals() -> void:
	_destroy_visuals()
	if host._world == null or not is_instance_valid(host._world):
		return
	_grid_overlay = _GridOverlayNode.new()
	_grid_overlay.name = "PrepLayoutGrid"
	_grid_overlay.z_index = -3
	_grid_overlay.controller = self
	host._world.add_child(_grid_overlay)

	_ghost_node = _GhostPreviewNode.new()
	_ghost_node.name = "PrepLayoutGhost"
	_ghost_node.z_index = 20
	_ghost_node.controller = self
	host._world.add_child(_ghost_node)

	_hud_layer = CanvasLayer.new()
	_hud_layer.name = "PrepLayoutHud"
	_hud_layer.layer = 40
	host.add_child(_hud_layer)

	var bar := PanelContainer.new()
	bar.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	bar.offset_top = -64
	bar.offset_left = 24
	bar.offset_right = -24
	bar.offset_bottom = -12
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.10, 0.08, 0.06, 0.82)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(10)
	bar.add_theme_stylebox_override("panel", sb)
	_hud_layer.add_child(bar)

	_hud_label = Label.new()
	_hud_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiFont.apply_label(_hud_label, 20)
	_hud_label.add_theme_color_override("font_color", Color("fff4c2"))
	bar.add_child(_hud_label)

	_toast_label = Label.new()
	_toast_label.set_anchors_preset(Control.PRESET_TOP_WIDE)
	_toast_label.offset_top = 84
	_toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiFont.apply_label(_toast_label, 24)
	_toast_label.add_theme_color_override("font_color", Color("ffe066"))
	_toast_label.add_theme_color_override("font_outline_color", Color("121212"))
	_toast_label.add_theme_constant_override("outline_size", 5)
	_toast_label.visible = false
	_hud_layer.add_child(_toast_label)


func _destroy_visuals() -> void:
	if _grid_overlay != null and is_instance_valid(_grid_overlay):
		_grid_overlay.queue_free()
	_grid_overlay = null
	if _ghost_node != null and is_instance_valid(_ghost_node):
		_ghost_node.queue_free()
	_ghost_node = null
	if _hud_layer != null and is_instance_valid(_hud_layer):
		_hud_layer.queue_free()
	_hud_layer = null
	_hud_label = null
	_toast_label = null


func show_toast(text: String, secs: float = 2.0) -> void:
	if _toast_label == null or not is_instance_valid(_toast_label):
		return
	_toast_label.text = text
	_toast_label.visible = true
	_toast_left = secs


func tick(delta: float) -> void:
	if not active:
		return
	if _toast_left > 0.0:
		_toast_left -= delta
		if _toast_left <= 0.0 and _toast_label != null and is_instance_valid(_toast_label):
			_toast_label.visible = false
	var cell := target_cell()
	if cell != _last_target_cell:
		_last_target_cell = cell
		if _grid_overlay != null and is_instance_valid(_grid_overlay):
			_grid_overlay.queue_redraw()
		if _ghost_node != null and is_instance_valid(_ghost_node):
			_ghost_node.queue_redraw()


func target_cell() -> Vector2i:
	if host == null or host._player == null or not is_instance_valid(host._player) or host.state == null:
		return Vector2i(0, 0)
	var p: Node2D = host._player
	var f: Vector2 = Vector2.DOWN
	if p.get("facing") is Vector2 and (p.get("facing") as Vector2).length_squared() > 0.01:
		f = (p.get("facing") as Vector2).normalized()
	var world_pt := p.global_position + f * float(StateScript.CELL) * 0.85
	var rel: Vector2 = world_pt - host.FLOOR_ORIGIN
	var gx := int(floor(rel.x / float(StateScript.CELL)))
	var gy := int(floor(rel.y / float(StateScript.CELL)))
	if _held_type != "":
		var fp: Vector2i = host.state.footprint(_held_type, _held_rot)
		if f.x < -0.5:
			gx -= (fp.x - 1)
		if f.y < -0.5:
			gy -= (fp.y - 1)
		gx = clampi(gx, 0, maxi(0, host.state.grid_w - fp.x))
		gy = clampi(gy, 0, maxi(0, host.state.grid_h - fp.y))
	else:
		gx = clampi(gx, 0, host.state.grid_w - 1)
		gy = clampi(gy, 0, host.state.grid_h - 1)
	return Vector2i(gx, gy)


func player_in_shop_area() -> bool:
	if host == null or host._player == null or not is_instance_valid(host._player):
		return false
	var shop_rect := Rect2(host.FLOOR_ORIGIN - Vector2(24, 24), host.FLOOR_SIZE + Vector2(48, 48))
	return shop_rect.has_point(host._player.global_position)


func handle_input(event: InputEvent) -> bool:
	if not active or host == null or host.state == null:
		return false
	if not event.is_pressed() or event.is_echo():
		return false
	## D-Pad resize shop width / length
	if event.is_action_pressed(Controls.BAG_SLOT_UP):
		_try_resize(0, 1)
		return true
	if event.is_action_pressed(Controls.BAG_SLOT_DOWN):
		_try_resize(0, -1)
		return true
	if event.is_action_pressed(Controls.BAG_SLOT_LEFT):
		_try_resize(-1, 0)
		return true
	if event.is_action_pressed(Controls.BAG_SLOT_RIGHT):
		_try_resize(1, 0)
		return true
	## Rotate while holding (LB = -90°, RB = +90°)
	if _held_type != "":
		if event.is_action_pressed(Controls.SKILL):
			_held_rot = posmod(_held_rot - 1, 4)
			_redraw_preview()
			return true
		if event.is_action_pressed(Controls.BAG_MENU):
			_held_rot = posmod(_held_rot + 1, 4)
			_redraw_preview()
			return true
		if event.is_action_pressed(Controls.CANCEL):
			_store_held_item()
			return true
		if event.is_action_pressed(Controls.INTERACT):
			_try_place_held()
			return true
		return false
	## Empty-handed actions
	if event.is_action_pressed(Controls.DASH):
		_open_storage_picker()
		return true
	if event.is_action_pressed(Controls.CARRY_MENU):
		_try_open_restock_sku_picker()
		return true
	if event.is_action_pressed(Controls.INTERACT):
		if player_in_shop_area():
			_try_pickup_at_target()
			return true
	return false


func _try_pickup_at_target() -> void:
	var cell := target_cell()
	var idx: int = host.state.item_at(cell.x, cell.y)
	if idx < 0:
		return
	var it: Dictionary = host.state.placed[idx]
	_held_type = String(it.get("type", ""))
	_held_rot = int(it.get("rot", 0))
	_held_default_sku = String(it.get("default_sku", ""))
	_held_pair_id = String(it.get("pair_id", ""))
	_held_from_map = true
	_held_origin = Vector2i(int(it.get("x", 0)), int(it.get("y", 0)))
	host.state.remove_at(idx)
	prep_world.rebuild_shop_area()
	_ensure_visuals()
	_refresh_hud()
	_redraw_preview()


func _try_place_held() -> void:
	if _held_type == "":
		return
	var cell := target_cell()
	var err: String = host.state.place_item(_held_type, cell.x, cell.y, _held_rot, _held_default_sku, _held_pair_id)
	if err != "":
		show_toast(err)
		return
	_clear_hold_vars()
	prep_world.rebuild_shop_area()
	_ensure_visuals()
	_refresh_hud()
	_redraw_preview()


func _store_held_item() -> void:
	if _held_type == "":
		return
	_clear_hold_vars()
	_refresh_hud()
	_redraw_preview()
	show_toast(Loc.t("prep.layout.stored"))


func _open_storage_picker() -> void:
	if prep_world == null or prep_world.overlay == null:
		return
	var entries: Array[Dictionary] = []
	for t in StateScript.FURNITURE.keys():
		var cnt: int = host.state.unplaced(String(t))
		if cnt > 0:
			var label := "%s (x%d)" % [host.state.furniture_name(String(t)), cnt]
			entries.append({"id": String(t), "label": label})
	if entries.is_empty():
		prep_world.overlay.open_info(Loc.t("prep.layout.storage_title"), Loc.t("prep.layout.storage_empty"))
		return
	prep_world.overlay.open_menu(
		Loc.t("prep.layout.storage_title"),
		Loc.t("prep.layout.storage_body"),
		entries,
		func(item: Dictionary) -> void:
			_held_type = String(item.get("id", ""))
			_held_rot = 0
			_held_default_sku = ""
			_held_pair_id = ""
			_held_from_map = false
			_refresh_hud()
			_redraw_preview()
	)


func _try_open_restock_sku_picker() -> void:
	if prep_world == null or prep_world.overlay == null:
		return
	var cell := target_cell()
	var idx: int = host.state.item_at(cell.x, cell.y)
	if idx < 0:
		return
	var it: Dictionary = host.state.placed[idx]
	var t := String(it.get("type", ""))
	if not host.state.is_restock_type(t):
		return
	var cat: String = host.state.restock_category_of_type(t)
	var entries: Array[Dictionary] = [{"id": "", "label": Loc.t("prep.layout.sku_auto")}]
	for sku in host.state.sellable_of(cat):
		entries.append({"id": String(sku), "label": Tuning.sku_name(String(sku))})
	prep_world.overlay.open_menu(
		Loc.t("prep.layout.sku_title"),
		"",
		entries,
		func(item: Dictionary) -> void:
			if idx >= 0 and idx < host.state.placed.size():
				host.state.placed[idx]["default_sku"] = String(item.get("id", ""))
				prep_world.rebuild_shop_area()
				_ensure_visuals()
	)


func _try_resize(dw: int, dh: int) -> void:
	var nw: int = host.state.grid_w + dw
	var nh: int = host.state.grid_h + dh
	var err: String = host.state.set_grid(nw, nh)
	if err != "":
		show_toast(err)
		return
	prep_world.rebuild_shop_area()
	_ensure_visuals()
	_refresh_hud()
	show_toast(Loc.t("prep.layout.resized", [nw, nh]))


func _refresh_hud() -> void:
	if _hud_label == null or not is_instance_valid(_hud_label):
		return
	if _held_type != "":
		_hud_label.text = Loc.t("prep.layout.hud_holding", [host.state.furniture_name(_held_type)])
	else:
		_hud_label.text = Loc.t("prep.layout.hud_empty", [host.state.grid_w, host.state.grid_h])


func _redraw_preview() -> void:
	if _grid_overlay != null and is_instance_valid(_grid_overlay):
		_grid_overlay.queue_redraw()
	if _ghost_node != null and is_instance_valid(_ghost_node):
		_ghost_node.queue_redraw()


class _GridOverlayNode extends Node2D:
	var controller: RefCounted = null

	func _draw() -> void:
		if controller == null or controller.host == null or controller.host.state == null:
			return
		var o: Vector2 = controller.host.FLOOR_ORIGIN
		var w: int = controller.host.state.grid_w
		var h: int = controller.host.state.grid_h
		var cs := float(StateScript.CELL)
		var col := Color(1.0, 0.96, 0.78, 0.22)
		for x in range(w + 1):
			draw_line(o + Vector2(x * cs, 0), o + Vector2(x * cs, h * cs), col, 1.0)
		for y in range(h + 1):
			draw_line(o + Vector2(0, y * cs), o + Vector2(w * cs, y * cs), col, 1.0)
		var tc: Vector2i = controller.target_cell()
		var rect := Rect2(o + Vector2(tc.x * cs, tc.y * cs), Vector2(cs, cs))
		draw_rect(rect, Color(1.0, 0.88, 0.25, 0.25), true)
		draw_rect(rect, Color(1.0, 0.88, 0.25, 0.85), false, 2.0)


class _GhostPreviewNode extends Node2D:
	var controller: RefCounted = null
	var _spr: Sprite2D = null

	func _model_id_for(typ: String) -> String:
		if typ == "cashier":
			return "register_glb" if Vox.texture("register_glb", 0) != null else "register"
		if typ.begins_with("shelf"):
			if typ.contains("frozen"):
				return "shelf_frozen"
			if typ.contains("ice"):
				return "shelf_ice"
			return "shelf_dry"
		if typ.begins_with("restock"):
			if typ.ends_with("frozen"):
				return "restock_frozen"
			if typ.ends_with("ice"):
				return "restock_ice"
			return "restock_dry"
		return typ

	func _preview_texture(mid: String, k: int) -> Texture2D:
		if mid.begins_with("shelf_"):
			var p := "res://art/layered_shelf/%s/f%d/shelf_base.png" % [mid, k]
			if ResourceLoader.exists(p):
				var t := load(p)
				if t is Texture2D:
					return t
		elif mid.begins_with("restock_"):
			var p := "res://art/layered_restock/%s/f%d/restock_base.png" % [mid, k]
			if ResourceLoader.exists(p):
				var t := load(p)
				if t is Texture2D:
					return t
		var vt := Vox.texture(mid, k)
		if vt == null and k != 0:
			vt = Vox.texture(mid, 0)
		return vt

	func _draw() -> void:
		if controller == null or controller._held_type == "" or controller.host == null or controller.host.state == null:
			if _spr != null and is_instance_valid(_spr):
				_spr.visible = false
			return
		var tc: Vector2i = controller.target_cell()
		var fp: Vector2i = controller.host.state.footprint(controller._held_type, controller._held_rot)
		var ok: bool = controller.host.state.can_place(controller._held_type, tc.x, tc.y, controller._held_rot)
		var cs := float(StateScript.CELL)
		var o: Vector2 = controller.host.FLOOR_ORIGIN
		var rect := Rect2(o + Vector2(tc.x * cs, tc.y * cs), Vector2(fp.x * cs, fp.y * cs))
		var fill := Color(0.25, 0.85, 0.45, 0.35) if ok else Color(0.95, 0.25, 0.25, 0.35)
		var border := Color(0.25, 0.95, 0.50, 0.95) if ok else Color(1.0, 0.30, 0.30, 0.95)
		draw_rect(rect, fill, true)
		draw_rect(rect, border, false, 3.0)
		var mid := _model_id_for(controller._held_type)
		var k := Vox.k_from_rot(controller._held_rot)
		var tex := _preview_texture(mid, k)
		if _spr == null or not is_instance_valid(_spr):
			_spr = Sprite2D.new()
			add_child(_spr)
		if tex != null:
			_spr.texture = tex
			Vox.fit(_spr, rect.size)
			var sh := float(tex.get_height()) * absf(_spr.scale.y)
			_spr.position = Vector2(rect.position.x + rect.size.x * 0.5, rect.position.y + rect.size.y - sh * 0.5)
			_spr.modulate = Color(0.65, 1.0, 0.78, 0.72) if ok else Color(1.0, 0.50, 0.50, 0.72)
			_spr.visible = true
		else:
			_spr.visible = false
