extends Control
## Shop layout grid drawn inside the prep menu.

const StateScript = preload("res://scripts/game_state.gd")
const SkuIcons = preload("res://scripts/sku_icons.gd")

var host: CanvasLayer


func _gui_input(event: InputEvent) -> void:
	if host == null or host._drag_on:
		return
	if int(host.get("_sku_pick_i")) >= 0:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var cell: float = host._cell_px()
		host._cursor = Vector2i(int(event.position.x / cell), int(event.position.y / cell))
		## Mouse place/pickup/drag is owned by prep_menu._input (_press_layout /
		## _release_layout). Calling try_place here double-fired: pickup removed the
		## item then release remove_at(stale index) hit a different piece — e.g. ice
		## shelf click could surface as dry. Only place when already holding.
		if String(host.get("_hold_type")) != "":
			host.try_place()


func _draw() -> void:
	if host == null or not host.state or host._page != "layout":
		return
	var st: StateScript = host.state
	var cell: float = host._cell_px()
	for y in st.grid_h:
		for x in st.grid_w:
			var r := Rect2(Vector2(x, y) * cell, Vector2(cell - 1, cell - 1))
			draw_rect(r, Color("24302a"))
	for d in st.door_cells():
		draw_rect(Rect2(Vector2(d.x, d.y) * cell, Vector2(cell - 1, cell - 1)), Color("3a2a1e"))
	var skip := -1
	if host._drag_on and host._drag_moved:
		skip = int(host._drag_from)
	var pick_i: int = int(host.get("_sku_pick_i"))
	for i in st.placed.size():
		if i == skip:
			continue
		var it: Dictionary = st.placed[i]
		var col := Color("5c4033")
		var t := String(it["type"])
		if t.begins_with("shelf"):
			## Distinct fills: dry green · frozen deep cyan · ice pale lavender.
			if t.contains("frozen"):
				col = Color("1a7a8c")
			elif t.contains("ice"):
				col = Color("c8d4f0")
			else:
				col = Color("2f5d50")
		elif t.begins_with("restock"):
			if t.ends_with("frozen"):
				col = Color("148a9e")
			elif t.ends_with("ice"):
				col = Color("dde4f7")
			else:
				col = Color("c45c26")
		elif t == "portal":
			var pid := String(it.get("pair_id", ""))
			if pid == "":
				col = Color("7f8c8d")
			else:
				var cidx: int = int(st.portal_pair_color_index(pid))
				col = Color("e74c3c") if cidx == 0 else Color("3498db") if cidx == 1 else Color("9b59b6")
		var rect := Rect2(Vector2(int(it["x"]), int(it["y"])) * cell, Vector2(int(it["w"]), int(it["h"])) * cell - Vector2(2, 2))
		draw_rect(rect, col)
		_draw_facing_indicator(rect, int(it.get("rot", 0)), Color("fff4c2", 0.92))
		if t == "portal":
			var border := Color("f4d35e") if String(it.get("pair_id", "")) != "" else Color("95a5a6")
			draw_rect(rect, border, false, 2.0)
		if t.begins_with("restock"):
			var sku := String(it.get("default_sku", ""))
			if pick_i == i:
				var list: Array = host.call("_sku_pick_list")
				if list is Array and not list.is_empty():
					var cidx: int = clampi(int(host.get("_sku_pick_cursor")), 0, list.size() - 1)
					sku = String(list[cidx])
				draw_rect(rect, Color("f4d35e", 0.35))
			if sku != "":
				var tex: Texture2D = SkuIcons.texture(sku)
				var icon_px := mini(cell * 0.7, 28.0)
				var icon_r := Rect2(rect.position + (rect.size - Vector2(icon_px, icon_px)) * 0.5, Vector2(icon_px, icon_px))
				draw_texture_rect(tex, icon_r, false)
	var ghost := ""
	var rot := 0
	var ignore := -1
	if host._drag_on and host._drag_moved and host._drag_inside:
		ghost = host._drag_type
		rot = host._drag_rot
		ignore = host._drag_from
	elif host._hold_type != "":
		ghost = host._hold_type
		rot = host._hold_rot
	if ghost != "":
		var fp: Vector2i = st.footprint(ghost, rot)
		var ok: bool = st.can_place(ghost, host._cursor.x, host._cursor.y, rot, ignore)
		var ghost_rect := Rect2(Vector2(host._cursor) * cell, Vector2(fp) * cell - Vector2(2, 2))
		draw_rect(ghost_rect, Color("7ec8e3" if ok else "c0392b", 0.65))
		_draw_facing_indicator(ghost_rect, rot, Color("ffffff", 0.95))
	elif not host._drag_on and pick_i < 0:
		draw_rect(Rect2(Vector2(host._cursor) * cell, Vector2(cell - 1, cell - 1)), Color("f4d35e", 0.8), false, 2.0)


func _draw_facing_indicator(rect: Rect2, rot: int, col: Color) -> void:
	## rot: 0=UP, 1=RIGHT, 2=DOWN, 3=LEFT (matches world_build.facing).
	var r := posmod(rot, 4)
	var min_side := minf(rect.size.x, rect.size.y)
	var tri := clampf(min_side * 0.24, 4.0, 9.0)
	var pad := 2.0
	var cx := rect.position.x + rect.size.x * 0.5
	var cy := rect.position.y + rect.size.y * 0.5
	var pts: PackedVector2Array
	var edge_a: Vector2
	var edge_b: Vector2
	match r:
		1: ## RIGHT (East)
			var ex := rect.end.x - pad
			pts = PackedVector2Array([Vector2(ex, cy), Vector2(ex - tri, cy - tri * 0.7), Vector2(ex - tri, cy + tri * 0.7)])
			edge_a = Vector2(rect.end.x - 1.5, rect.position.y + pad)
			edge_b = Vector2(rect.end.x - 1.5, rect.end.y - pad)
		2: ## DOWN (South)
			var ey := rect.end.y - pad
			pts = PackedVector2Array([Vector2(cx, ey), Vector2(cx - tri * 0.7, ey - tri), Vector2(cx + tri * 0.7, ey - tri)])
			edge_a = Vector2(rect.position.x + pad, rect.end.y - 1.5)
			edge_b = Vector2(rect.end.x - pad, rect.end.y - 1.5)
		3: ## LEFT (West)
			var lx := rect.position.x + pad
			pts = PackedVector2Array([Vector2(lx, cy), Vector2(lx + tri, cy - tri * 0.7), Vector2(lx + tri, cy + tri * 0.7)])
			edge_a = Vector2(rect.position.x + 1.5, rect.position.y + pad)
			edge_b = Vector2(rect.position.x + 1.5, rect.end.y - pad)
		_: ## UP (North)
			var ty := rect.position.y + pad
			pts = PackedVector2Array([Vector2(cx, ty), Vector2(cx - tri * 0.7, ty + tri), Vector2(cx + tri * 0.7, ty + tri)])
			edge_a = Vector2(rect.position.x + pad, rect.position.y + 1.5)
			edge_b = Vector2(rect.end.x - pad, rect.position.y + 1.5)
	draw_line(edge_a, edge_b, Color(col.r, col.g, col.b, col.a * 0.65), 2.0)
	draw_colored_polygon(pts, col)
