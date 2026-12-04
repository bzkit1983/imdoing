extends RefCounted
## Furniture / shell world construction peeled out of demo.gd (tech-review F1).
## Instance bound to the day host; mutates host arrays and `_world`.

const Tuning = preload("res://scripts/tuning.gd")
const StateScript = preload("res://scripts/game_state.gd")
const RestockScript = preload("res://scripts/restock_point.gd")
const ShelfScript = preload("res://scripts/shelf.gd")
const CashierScript = preload("res://scripts/cashier.gd")
const SelfCashierScript = preload("res://scripts/self_cashier.gd")
const PortalScript = preload("res://scripts/portal.gd")
const CookedStallScript = preload("res://scripts/cooked_stall.gd")
const FishTankScript = preload("res://scripts/fish_tank.gd")
const ClerkScript = preload("res://scripts/clerk.gd")
const FloorTilesScript = preload("res://scripts/floor_tiles.gd")
const PlaceShell = preload("res://scripts/session/place_shell.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const StoreDoorScript = preload("res://scripts/store_door.gd")
const SouthWallFadeScript = preload("res://scripts/south_wall_fade.gd")
const WorldTagLabelScript = preload("res://scripts/ui/world_tag_label.gd")
## Cashier counter sprite id (GLB bake, 2x1 tiles). Set to "register" to go back to the VOX counter (files kept).
const CASHIER_MODEL_ID := "register_glb"

var host: Node
var _wall_model_id: String = "wall"


func bind(day_host: Node) -> void:
	host = day_host

func facing(rot: int) -> Vector2:
	match posmod(rot, 4):
		1:
			return Vector2.RIGHT
		2:
			return Vector2.DOWN
		3:
			return Vector2.LEFT
		_:
			return Vector2.UP

func caption(pos: Vector2, text: String) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.z_index = 3
	UiFont.apply_label(l, UiFont.WORLD)
	l.add_theme_color_override("font_color", Color("fff4c2"))
	l.add_theme_color_override("font_outline_color", Color("121212"))
	l.add_theme_constant_override("outline_size", 5)
	host._world.add_child(l)
	return l

func caption_tag(anchor_center: Vector2, text: String) -> Label:
	var tag: Label = WorldTagLabelScript.new()
	tag.call("setup_tag", anchor_center, text)
	host._world.add_child(tag)
	return tag

func solid(r: Rect2) -> void:
	host._obstacles.append(r)
	var body := StaticBody2D.new()
	body.collision_layer = 1
	body.collision_mask = 0
	body.position = r.position + r.size * 0.5
	var col := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = r.size
	col.shape = shape
	body.add_child(col)
	host._world.add_child(body)

func fit_body(body: StaticBody2D, r: Rect2, model_id: String, rot: int, layer: int = 1) -> void:
	body.collision_layer = layer
	body.collision_mask = 0
	body.position = r.position + r.size * 0.5
	var spr := Vox.sprite(model_id, Vox.k_from_rot(rot))
	spr.name = "Body"
	Vox.fit(spr, r.size)
	body.add_child(spr)
	var col := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = r.size
	col.shape = shape
	body.add_child(col)

## Lays 1-cell wall sprites along a→b. Back walls go straight into `_world` (z_index -5).
## `parent` (the y-sorted SouthWalls layer) keeps the sprites at the default z so they sort with actors.
func run_wall(a: Vector2, b: Vector2, k: int, parent: Node2D = null) -> Array[Sprite2D]:
	var segs: Array[Sprite2D] = []
	var delta := b - a
	var length := delta.length()
	if length < 8.0:
		return segs
	var dir := delta / length
	var count := maxi(1, int(round(length / 64.0)))
	var each := length / float(count)
	var wall_id := _wall_model_id if _wall_model_id != "" else "wall"
	if Vox.texture(wall_id, k) == null:
		wall_id = "wall"
	for i in count:
		var spr := Vox.sprite(wall_id, k)
		if parent == null:
			spr.z_index = -5
			host._world.add_child(spr)
		else:
			parent.add_child(spr)
		spr.position = a + dir * (each * (float(i) + 0.5))
		## The north runs next to the door are not a multiple of 64 px: stretch slightly so the
		## 64 px wall sprites touch instead of leaving a few px of dark gap between them.
		if absf(dir.x) > 0.5 and each > 64.5:
			spr.scale.x = each / 64.0
		segs.append(spr)
	return segs

func build_floor() -> void:
	## One canvas item that draws tiled floor (avoids 100–400 Sprite2D nodes).
	var floor: Node2D = FloorTilesScript.new()
	floor.name = "Floor"
	floor.z_index = -8
	host._world.add_child(floor)
	var floor_id := PlaceShell.floor_model_id(host.state)
	floor.call("setup", host.FLOOR_ORIGIN, host.FLOOR_SIZE, StateScript.CELL, floor_id)

func walls_and_door() -> void:
	_wall_model_id = PlaceShell.wall_model_id(host.state)
	var t := 18.0
	## `host` is typed Node — annotate Vector2 so `:=` can infer north_y / mid / etc.
	var o: Vector2 = host.FLOOR_ORIGIN
	var s: Vector2 = host.FLOOR_SIZE
	var door_w := 90.0
	var mid := o.x + s.x * 0.5
	solid(Rect2(o.x - t, o.y - t, mid - door_w * 0.5 - (o.x - t), t))
	solid(Rect2(mid + door_w * 0.5, o.y - t, (o.x + s.x + t) - (mid + door_w * 0.5), t))
	solid(Rect2(o.x - t, o.y + s.y, s.x + t * 2.0, t))
	solid(Rect2(o.x - t, o.y, t, s.y))
	solid(Rect2(o.x + s.x, o.y, t, s.y))
	var north_y := o.y - t * 0.5
	var south_y := o.y + s.y + t * 0.5
	var west_x := o.x - t * 0.5
	var east_x := o.x + s.x + t * 0.5
	run_wall(Vector2(o.x, north_y), Vector2(mid - door_w * 0.5, north_y), 0)
	run_wall(Vector2(mid + door_w * 0.5, north_y), Vector2(o.x + s.x, north_y), 0)
	## South wall: full height, y-sorted with actors / fixtures, and each segment fades locally
	## while it covers somebody (south_wall_fade.gd). Collision above is unchanged.
	var south: Node2D = SouthWallFadeScript.new()
	south.name = "SouthWalls"
	south.y_sort_enabled = true
	host._world.add_child(south)
	var south_segs := run_wall(Vector2(o.x, south_y), Vector2(o.x + s.x, south_y), 2, south)
	south.call("setup", host, south_segs, o.y + s.y)
	run_wall(Vector2(west_x, o.y), Vector2(west_x, o.y + s.y), 1)
	run_wall(Vector2(east_x, o.y), Vector2(east_x, o.y + s.y), 3)
	## Sliding glass door: opens while someone stands in the doorway (store_door.gd).
	var door: Node2D = StoreDoorScript.new()
	door.name = "StoreDoor"
	door.z_index = -4
	door.position = Vector2(mid, north_y)
	host._world.add_child(door)
	door.call("setup", host)
	var door_lab := caption(Vector2(mid - 28, o.y + 6), Loc.t("world.door"))
	door_lab.visible = PlatformServices.is_show_dev_hud()
	host._door_caption = door_lab

func restock(r: Rect2, cat: String, default_sku: String = "") -> Node2D:
	host._obstacles.append(r)
	var node: StaticBody2D = RestockScript.new()
	fit_body(node, r, "restock_" + cat, 0, 2)
	node.body = node.get_node("Body")
	node.label = caption_tag(Vector2(r.position.x + r.size.x * 0.5, r.position.y + r.size.y - 16.0), "")
	node.net_restock_id = host._next_net_restock_id
	host._next_net_restock_id += 1
	node.setup(cat)
	## Must be in-tree before apply_default_sku — skus() reads game host.state via the tree.
	host._world.add_child(node)
	node.apply_default_sku(default_sku)
	node.pull_stock()
	return node

func make_shelf(r: Rect2, cat: String, index: int, rot: int, cap: int = Tuning.SHELF_CAP) -> Node2D:
	host._obstacles.append(r)
	var node: StaticBody2D = ShelfScript.new()
	node.category = cat
	node.capacity = cap
	node.shelf_index = index
	node.net_shelf_id = host._next_net_shelf_id
	host._next_net_shelf_id += 1
	node.facing = facing(rot)
	fit_body(node, r, "shelf_" + cat, rot, 2)
	node.body = node.get_node("Body")
	var lab := Label.new()
	lab.position = Vector2(-58, -18)
	UiFont.apply_label(lab, UiFont.WORLD)
	lab.add_theme_color_override("font_color", Color("fff4c2"))
	lab.add_theme_color_override("font_outline_color", Color("121212"))
	lab.add_theme_constant_override("outline_size", 5)
	node.add_child(lab)
	node.label = lab
	host._world.add_child(node)
	node._refresh()
	register_shelf(node)
	return node

func make_cashier(r: Rect2, rot: int, index: int) -> Node2D:
	host._obstacles.append(r)
	var node: StaticBody2D = CashierScript.new()
	var model_id := CASHIER_MODEL_ID
	if Vox.texture(model_id, 0) == null:
		model_id = "register"
	fit_body(node, r, model_id, rot, 2)
	node.register_index = index
	node.set_facing(facing(rot))
	node.label = caption(r.position + Vector2(8, 4), "")
	host._world.add_child(node)
	host.cashiers.append(node)
	return node

func make_self_cashier(r: Rect2, rot: int, index: int) -> Node2D:
	host._obstacles.append(r)
	var node: StaticBody2D = SelfCashierScript.new()
	fit_body(node, r, "self_cashier", rot, 2)
	node.register_index = index
	node.set_facing(facing(rot))
	node.label = caption(r.position + Vector2(8, 4), "")
	if node.has_method("bind_host"):
		node.bind_host(host)
	host._world.add_child(node)
	## Separate from ordinary `cashiers` so clerk／SCO／Dark Side indexes stay clean.
	host.self_cashiers.append(node)
	return node

func make_portal(r: Rect2, rot: int, pair_id: String, tint: Color) -> Node2D:
	host._obstacles.append(r)
	var node: StaticBody2D = PortalScript.new()
	fit_body(node, r, "portal", rot, 2)
	node.pair_id = pair_id
	node.set_facing(facing(rot))
	node.net_portal_id = host._next_net_portal_id
	host._next_net_portal_id += 1
	node.apply_pair_tint(tint)
	host._world.add_child(node)
	host.portals.append(node)
	return node

func _portal_tint(pair_id: String) -> Color:
	var idx := 0
	if host.state != null and host.state.has_method("portal_pair_color_index"):
		idx = int(host.state.portal_pair_color_index(pair_id))
	match idx:
		0:
			return Color("e74c3c")
		1:
			return Color("3498db")
		_:
			return Color("95a5a6")

func _link_portal_partners() -> void:
	var by_pair: Dictionary = {}
	for p in host.portals:
		if p == null or not is_instance_valid(p):
			continue
		var pid := String(p.get("pair_id"))
		if pid == "":
			p.partner = null
			continue
		if not by_pair.has(pid):
			by_pair[pid] = []
		(by_pair[pid] as Array).append(p)
	for pid in by_pair.keys():
		var group: Array = by_pair[pid]
		if group.size() == 2:
			group[0].partner = group[1]
			group[1].partner = group[0]
		else:
			for p in group:
				p.partner = null

func build_furniture(nodes: Array[Node2D]) -> void:
	var shelf_i := 1
	var reg_i := 0
	var origin: Vector2 = host.FLOOR_ORIGIN
	for it in host.state.placed:
		var cell := StateScript.CELL
		var r := Rect2(origin + Vector2(int(it["x"]), int(it["y"])) * cell, Vector2(int(it["w"]), int(it["h"])) * cell)
		var t := String(it["type"])
		var rot := int(it["rot"])
		if t.begins_with("restock"):
			var cat := Tuning.CAT_DRY
			if t.ends_with("frozen"):
				cat = Tuning.CAT_FROZEN
			elif t.ends_with("ice"):
				cat = Tuning.CAT_ICE
			nodes.append(restock(r, cat, String(it.get("default_sku", ""))))
		elif t.begins_with("shelf"):
			var cat := Tuning.CAT_DRY
			if t.contains("frozen"):
				cat = Tuning.CAT_FROZEN
			elif t.contains("ice"):
				cat = Tuning.CAT_ICE
			nodes.append(make_shelf(r, cat, shelf_i, rot, host.state.shelf_capacity(t)))
			shelf_i += 1
		elif t == "cashier":
			var node := make_cashier(r, rot, reg_i)
			nodes.append(node)
			reg_i += 1
		elif t == "self_cashier":
			var node := make_self_cashier(r, rot, reg_i)
			nodes.append(node)
			reg_i += 1
		elif t == "portal":
			var pid := String(it.get("pair_id", ""))
			var node := make_portal(r, rot, pid, _portal_tint(pid))
			nodes.append(node)
		elif t == "cooked_stall":
			nodes.append(make_cooked_stall(r, rot, host.state.shelf_capacity(t)))
		elif t == "fish_tank":
			nodes.append(make_fish_tank(r, rot))
	_link_portal_partners()
	if not host.cashiers.is_empty():
		host.cashier = host.cashiers[0]


func _fit_color_body(body: StaticBody2D, r: Rect2, color: Color) -> void:
	host._obstacles.append(r)
	body.collision_layer = 1
	body.collision_mask = 0
	body.position = r.position + r.size * 0.5
	var rect := ColorRect.new()
	rect.color = color
	rect.size = r.size
	rect.position = -r.size * 0.5
	body.add_child(rect)
	var col := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = r.size
	col.shape = shape
	body.add_child(col)
	host._world.add_child(body)


func make_cooked_stall(r: Rect2, rot: int, cap: int) -> Node2D:
	host._obstacles.append(r)
	var node: StaticBody2D = CookedStallScript.new()
	node.capacity_total = maxi(1, cap)
	node.set_facing(facing(rot))
	fit_body(node, r, "cooked_stall", rot, 2)
	node.label = caption_tag(Vector2(r.position.x + r.size.x * 0.5, r.position.y + r.size.y - 18.0), Loc.t("furniture.cooked_stall"))
	node.setup_overlay()
	node._refresh_label()
	host._world.add_child(node)
	if host.get("cooked_stalls") is Array:
		host.cooked_stalls.append(node)
	return node


func make_fish_tank(r: Rect2, rot: int) -> Node2D:
	host._obstacles.append(r)
	var node: StaticBody2D = FishTankScript.new()
	fit_body(node, r, "fish_tank", rot, 2)
	node.label = caption_tag(Vector2(r.position.x + r.size.x * 0.5, r.position.y + r.size.y - 10.0), Loc.t("furniture.fish_tank"))
	host._world.add_child(node)
	node.setup_default_fish(host.state)
	return node

func spawn_clerks() -> void:
	var i := 0
	var skip_cashier := false
	if host.has_method("boss_skip_cashier_clerks"):
		skip_cashier = bool(host.call("boss_skip_cashier_clerks"))
	elif host.get("_boss_world") != null and host._boss_world.has_method("should_skip_cashier_clerks"):
		skip_cashier = bool(host._boss_world.should_skip_cashier_clerks())
	for c in host.state.clerks:
		if host.state.merchant.away("clerk", String(c.get("merchant_id", ""))):
			continue
		var role := String(c["role"])
		## Boss day: stow cashier clerks (config kept in prep／save).
		if skip_cashier and role == "cashier":
			continue
		var clerk: CharacterBody2D = ClerkScript.new()
		var reg: Node2D = null
		if role == "cashier" and not host.cashiers.is_empty():
			reg = host.cashiers[mini(int(c["register"]), host.cashiers.size() - 1)]
		host._world.add_child(clerk)
		var origin: Vector2 = host.FLOOR_ORIGIN
		var floor_size: Vector2 = host.FLOOR_SIZE
		clerk.setup(host, origin + Vector2(80 + i * 36, floor_size.y - 120), role, reg)
		host._clerks.append(clerk)
		host._register_net_agent(clerk, "clerk", {
			"role": role,
		})
		i += 1
	_spawn_elite_clerks(i, skip_cashier)


func _spawn_elite_clerks(start_i: int, skip_cashier: bool) -> void:
	var EliteClerkCatalog = load("res://scripts/session/elite_clerk_catalog.gd")
	var Skills = load("res://scripts/skills.gd")
	var i := start_i
	var origin: Vector2 = host.FLOOR_ORIGIN
	var floor_size: Vector2 = host.FLOOR_SIZE
	## Assignment filter lives solely in GameState.on_duty_elite_clerks() — do not re-check here.
	for row in host.state.on_duty_elite_clerks():
		var eid := String(row.get("id", ""))
		if eid == "" or EliteClerkCatalog == null or not EliteClerkCatalog.exists(eid):
			continue
		var raw_roles = row.get("roles", [])
		var job_roles: Array = []
		if raw_roles is Array:
			for r in raw_roles:
				var rs := String(r)
				if skip_cashier and rs == "cashier":
					continue
				job_roles.append(rs)
		if job_roles.is_empty():
			continue
		var reg: Node2D = null
		if job_roles.has("cashier") and not host.cashiers.is_empty():
			reg = host.cashiers[mini(int(row.get("register", 0)), host.cashiers.size() - 1)]
		var stats: Dictionary = host.state.elite_stats(eid)
		var skill_tags: Dictionary = {}
		var sid := String(EliteClerkCatalog.skill_id(eid))
		if sid != "":
			var def: Dictionary = EliteClerkCatalog.skill_def(sid)
			if def.is_empty() and Skills != null and Skills.has_method("by_id"):
				def = Skills.by_id(sid)
			if not def.is_empty():
				if def.has("restock_pct"):
					skill_tags["restock_pct"] = float(def.get("restock_pct", 0.0))
				if def.has("move_pct"):
					skill_tags["move_pct"] = float(def.get("move_pct", 0.0))
		var clerk: CharacterBody2D = ClerkScript.new()
		host._world.add_child(clerk)
		clerk.setup_elite(
			host,
			origin + Vector2(80 + i * 36, floor_size.y - 120),
			job_roles,
			reg,
			eid,
			stats,
			skill_tags,
			EliteClerkCatalog.model_id(eid)
		)
		host._clerks.append(clerk)
		host._register_net_agent(clerk, "clerk", {
			"role": String(job_roles[0]),
			"elite_id": eid,
		})
		i += 1

func index_shelf_sku(sku: String, shelf: Node) -> void:
	if sku == "" or shelf == null:
		return
	var list: Array = host._shelves_by_sku.get(sku, [])
	if not list.has(shelf):
		list.append(shelf)
	host._shelves_by_sku[sku] = list

func unindex_shelf_sku(sku: String, shelf: Node) -> void:
	if sku == "" or not host._shelves_by_sku.has(sku):
		return
	var list: Array = host._shelves_by_sku[sku]
	list.erase(shelf)
	if list.is_empty():
		host._shelves_by_sku.erase(sku)
	else:
		host._shelves_by_sku[sku] = list

func index_empty_shelf(shelf: Node) -> void:
	if shelf == null:
		return
	var cat := String(shelf.get("category"))
	var list: Array = host._empty_by_cat.get(cat, [])
	if not list.has(shelf):
		list.append(shelf)
	host._empty_by_cat[cat] = list

func unindex_empty_shelf(shelf: Node) -> void:
	if shelf == null:
		return
	var cat := String(shelf.get("category"))
	if not host._empty_by_cat.has(cat):
		return
	var list: Array = host._empty_by_cat[cat]
	list.erase(shelf)
	if list.is_empty():
		host._empty_by_cat.erase(cat)
	else:
		host._empty_by_cat[cat] = list

func on_shelf_stock_sku_changed(shelf: Node, old_sku: String, new_sku: String) -> void:
	if old_sku != "":
		unindex_shelf_sku(old_sku, shelf)
	if new_sku != "":
		index_shelf_sku(new_sku, shelf)
		unindex_empty_shelf(shelf)
	else:
		index_empty_shelf(shelf)

func register_shelf(node: Node2D) -> void:
	host.shelves.append(node)
	var nid := int(node.get("net_shelf_id")) if node.get("net_shelf_id") != null else -1
	if nid >= 0:
		host._shelves_by_net_id[nid] = node
	if node.has_signal("stock_sku_changed"):
		node.connect("stock_sku_changed", on_shelf_stock_sku_changed)
	if node.has_signal("stock_changed"):
		node.connect("stock_changed", host._on_shelf_stock_changed)
	var sku := ""
	if node.has_method("occupied_sku"):
		sku = String(node.call("occupied_sku"))
	elif int(node.get("count")) > 0:
		sku = String(node.get("sku"))
	if sku != "":
		index_shelf_sku(sku, node)
	else:
		index_empty_shelf(node)

