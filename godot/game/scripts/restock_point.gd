extends StaticBody2D

const Tuning = preload("res://scripts/tuning.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const SkuIcons = preload("res://scripts/sku_icons.gd")
const LayeredRestock = preload("res://scripts/layered_restock.gd")

var kind: String = "restock"
var category: String = Tuning.CAT_DRY
var highlight: int = 0
var cursor: int = 0
var picking: bool = false
## Stable id across Host／Client for InteractLock (§11.6).
var net_restock_id: int = -1
## Seat that opened the SKU pick list — menu anchors over that clerk (not game._player).
var pick_seat: int = -1
var stock: Dictionary = {}
var label: Label
var body: CanvasItem
var _list: Node2D
var _layer: CanvasLayer
var _sku_icon: Sprite2D
var _layered: LayeredRestock
## Dry rack layered cartons; fall back to the static 12-fill sprite if assets are missing.
static var use_layered_restock: bool = true


class ListOverlay extends Node2D:
	var host: Node

	func _process(_delta: float) -> void:
		if host == null:
			return
		## Truthiness: Object.get missing → null; bool(null) crashes in Godot 4.
		visible = host.get("picking") == true
		## Anchor on the clerk. A high shelf used to draw the panel off the top of the view.
		if host.has_method("_list_anchor"):
			position = host.call("_list_anchor")
		else:
			position = host.get_global_transform_with_canvas().origin
		queue_redraw()

	func _draw() -> void:
		if host == null or host.get("picking") != true:
			return
		host.call("_draw_sku_list", self)


func setup(cat: String) -> void:
	category = cat
	pull_stock()
	if _layer == null:
		_layer = CanvasLayer.new()
		_layer.layer = 128
		add_child(_layer)
		_list = ListOverlay.new()
		_list.host = self
		_layer.add_child(_list)
	_refresh()


func skus() -> Array[String]:
	var game := get_tree().get_first_node_in_group("game") if is_inside_tree() else null
	if game != null and game.get("state") != null:
		## Ops restock pick: only SKUs marked for sale this round.
		if game.state.has_method("sellable_of"):
			return game.state.sellable_of(category)
		return game.state.developed_of(category)
	return []


func selected_sku() -> String:
	var list := skus()
	if list.is_empty():
		return ""
	return list[clampi(highlight, 0, list.size() - 1)]


func cycle(dir: int) -> void:
	if skus().is_empty():
		return
	if picking:
		move_pick(dir)
		return
	highlight = posmod(highlight + dir, skus().size())
	_refresh()


func set_highlight(index: int) -> void:
	if skus().is_empty():
		highlight = 0
		_refresh()
		return
	highlight = clampi(index, 0, skus().size() - 1)
	_refresh()


## Apply prep-layout default. Invalid / empty / not for sale → first sellable SKU.
## Caller must add this node to the tree first so skus() can resolve sellable_of via the game group.
func apply_default_sku(sku: String) -> void:
	var list := skus()
	if list.is_empty():
		highlight = 0
		_refresh()
		return
	var want := String(sku)
	var idx := list.find(want) if want != "" else -1
	highlight = idx if idx >= 0 else 0
	_refresh()


func begin_pick(seat_id: int = -1) -> void:
	picking = true
	pick_seat = seat_id
	if pick_seat < 0:
		var lock = get_node_or_null("/root/InteractLock")
		if lock != null and lock.has_method("holder_of"):
			pick_seat = int(lock.holder_of(self))
	cursor = highlight
	if label:
		label.visible = false
	if _sku_icon:
		_sku_icon.visible = false
	if _list:
		_list.queue_redraw()


func move_pick(delta_index: int) -> void:
	if skus().is_empty():
		return
	cursor = posmod(cursor + delta_index, skus().size())
	if _list:
		_list.queue_redraw()


func commit_pick() -> String:
	highlight = cursor
	picking = false
	pick_seat = -1
	if label:
		label.visible = true
	_refresh()
	if _list:
		_list.queue_redraw()
	return selected_sku()


func abort_pick() -> void:
	picking = false
	pick_seat = -1
	if label:
		label.visible = true
	_refresh()
	if _list:
		_list.queue_redraw()


func take_box() -> bool:
	## Player restock: consume 1 piece from warehouse.
	return take_pieces(1) == 1


func take_pieces(requested: int) -> int:
	## Player restock: consume up to `requested` pieces from the selected SKU.
	## §8.2: networked Client must not consume warehouse.
	if SessionService.is_networked() and SessionService.is_client():
		return 0
	if requested <= 0:
		return 0
	var sku := selected_sku()
	if sku == "":
		return 0
	var game := get_tree().get_first_node_in_group("game") if is_inside_tree() else null
	if game == null or game.get("state") == null:
		return 0
	var available := int(game.state.stock.get(sku, 0))
	var taken := mini(requested, available)
	if taken <= 0 or not bool(game.state.consume_stock(sku, taken)):
		return 0
	pull_stock()
	return taken


func pull_stock() -> void:
	stock.clear()
	var game := get_tree().get_first_node_in_group("game") if is_inside_tree() else null
	if game != null and game.get("state") != null:
		for sku in skus():
			stock[sku] = int(game.state.stock.get(sku, 0))
	_refresh()


func remaining(sku: String) -> int:
	return int(stock.get(sku, 0))


func _list_anchor() -> Vector2:
	## Screen position of the clerk who opened the list (coop: not always game._player).
	var fallback := get_global_transform_with_canvas().origin
	if not is_inside_tree():
		return fallback
	var game := get_tree().get_first_node_in_group("game")
	if game == null:
		return fallback
	var player = null
	if pick_seat >= 0 and game.has_method("_player_for_seat"):
		player = game.call("_player_for_seat", pick_seat)
	if player == null:
		var lock = get_node_or_null("/root/InteractLock")
		if lock != null and lock.has_method("holder_of"):
			var holder := int(lock.holder_of(self))
			if holder >= 0 and game.has_method("_player_for_seat"):
				player = game.call("_player_for_seat", holder)
	if player == null:
		player = game.get("_player")
	if player is Node2D and is_instance_valid(player):
		return (player as Node2D).get_global_transform_with_canvas().origin
	return fallback


func _draw_sku_list(canvas: CanvasItem) -> void:
	if not picking:
		return
	var list := skus()
	var fs := UiFont.px(UiFont.BODY)
	var icon_px := 24.0
	var w := float(maxi(300, fs * 8 + int(icon_px) + 16))
	var row := float(maxi(fs + 12, int(icon_px) + 8))
	var h := float(fs + 16) + row * float(list.size())
	## Prefer just above the clerk. Clamp into the viewport so a tall list stays visible.
	var origin := Vector2(-w * 0.5, -h - 56.0)
	var anchor := Vector2.ZERO
	if canvas is Node2D:
		anchor = (canvas as Node2D).position
	var vp := get_viewport().get_visible_rect().size
	var margin := 8.0
	var screen := anchor + origin
	if screen.y < margin:
		origin.y = 40.0
		screen = anchor + origin
	if screen.x < margin:
		origin.x += margin - screen.x
	elif screen.x + w > vp.x - margin:
		origin.x -= screen.x + w - (vp.x - margin)
	screen = anchor + origin
	if screen.y + h > vp.y - margin:
		origin.y -= screen.y + h - (vp.y - margin)
	if anchor.y + origin.y < margin:
		origin.y = margin - anchor.y
	canvas.draw_rect(Rect2(origin, Vector2(w, h)), Color(0.07, 0.08, 0.07, 0.94))
	canvas.draw_rect(Rect2(origin, Vector2(w, h)), Color("f4d35e"), false, 2.0)
	var font := UiFont.font()
	canvas.draw_string(font, origin + Vector2(12, fs + 4), Loc.t("world.restock.pick"), HORIZONTAL_ALIGNMENT_LEFT, w - 24, fs, Color("f4d35e"))
	for i in list.size():
		var sku := list[i]
		var row_y := float(fs + 8) + row * float(i)
		var col := Color("f4d35e") if i == cursor else Color("f4f1ea")
		if i == cursor:
			canvas.draw_rect(Rect2(origin + Vector2(4, row_y), Vector2(w - 8, row)), Color("f4d35e", 0.22))
		var tex: Texture2D = SkuIcons.texture(sku)
		var icon_pos := origin + Vector2(10, row_y + (row - icon_px) * 0.5)
		canvas.draw_texture_rect(tex, Rect2(icon_pos, Vector2(icon_px, icon_px)), false)
		var line := (
			Loc.t("world.restock.stock_line", [Tuning.sku_name(sku), remaining(sku)])
			if PlatformServices.is_show_dev_hud()
			else Loc.t("world.restock.stock_count", [remaining(sku)])
		)
		var text_x := 10.0 + icon_px + 8.0
		canvas.draw_string(
			font,
			origin + Vector2(text_x, row_y + row * 0.72),
			line,
			HORIZONTAL_ALIGNMENT_LEFT,
			w - text_x - 12.0,
			UiFont.px(UiFont.WORLD),
			col,
		)


func _refresh() -> void:
	var sku := selected_sku()
	var show_names := PlatformServices.is_show_dev_hud()
	var title := Loc.t("world.restock.dry")
	if category == Tuning.CAT_FROZEN:
		title = Loc.t("world.restock.frozen")
	elif category == Tuning.CAT_ICE:
		title = Loc.t("world.restock.ice")
	var layered_active := _refresh_layered()
	if _sku_icon == null:
		_sku_icon = Sprite2D.new()
		_sku_icon.name = "SkuIcon"
		_sku_icon.centered = true
		_sku_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_sku_icon.z_index = 2
		add_child(_sku_icon)
	if sku == "":
		_sku_icon.visible = false
	else:
		_sku_icon.visible = not picking
		_sku_icon.texture = SkuIcons.texture(sku)
		## Was 26px logical; double for restock-point readability.
		var s := 52.0 / float(SkuIcons.SIZE)
		_sku_icon.scale = Vector2(s, s)
		var is_cold := category == Tuning.CAT_FROZEN or category == Tuning.CAT_ICE
		if is_cold:
			_sku_icon.position = Vector2(0, -142)
		else:
			_sku_icon.position = Vector2(0, -118) if layered_active else Vector2(0, -48)
	if label:
		var g := get_tree().get_first_node_in_group("game") if get_tree() != null else null
		var in_prep := g != null and g.has_method("is_interactive_prep") and bool(g.call("is_interactive_prep"))
		label.visible = (not picking) and (not in_prep)
		if sku == "":
			label.text = (
				Loc.t("world.restock.undeveloped", [title])
				if show_names
				else Loc.t("world.restock.undeveloped_only")
			)
		elif show_names:
			## Icon shows SKU; world label is title + stock only (no control hints).
			label.text = Loc.t("world.restock.count", [title, remaining(sku)])
		else:
			label.text = Loc.t("world.restock.count_only", [remaining(sku)])
	if _list:
		_list.queue_redraw()


func _restock_model_base() -> String:
	if category == Tuning.CAT_FROZEN:
		return "restock_frozen"
	if category == Tuning.CAT_ICE:
		return "restock_ice"
	return "restock_dry"


func _refresh_layered() -> bool:
	var model_base := _restock_model_base()
	var k := 0
	if body is Sprite2D:
		## Derive facing k (0..3) from Body's vox_k metadata (set by Vox.sprite from world_build rot).
		k = clampi(int(body.get_meta("vox_k", 0)), 0, 3)
	var layered_active := (
		use_layered_restock and LayeredRestock.can_render(model_base, k)
	)
	if layered_active:
		if _layered == null:
			_layered = LayeredRestock.new()
			_layered.name = "LayeredRestock"
			add_child(_layered)
			if body != null:
				move_child(_layered, body.get_index())
		if body is Node2D:
			_layered.scale = (body as Node2D).scale
		_layered.setup(model_base, k)
		var rem := remaining(selected_sku()) if selected_sku() != "" else 0
		var n := LayeredRestock.display_cartons(rem, _layered.max_cartons())
		_layered.update_count(n)
		_layered.visible = true
		if body != null:
			body.visible = false
	else:
		if _layered != null:
			_layered.visible = false
		if body != null:
			body.visible = true
	return layered_active


func _process(delta: float) -> void:
	var occluded := false
	var tree := get_tree()
	if tree != null:
		var g := tree.get_first_node_in_group("game")
		if g != null:
			var plist: Variant = g.get("_players")
			if plist is Array:
				for p in plist:
					if is_instance_valid(p) and p is Node2D:
						var ppos := (p as Node2D).global_position
						var dy := global_position.y - ppos.y
						if dy > 4.0 and dy < 110.0 and absf(ppos.x - global_position.x) <= 72.0:
							occluded = true
							break
	var target_a := 0.42 if occluded else 1.0
	if not is_equal_approx(modulate.a, target_a):
		modulate.a = move_toward(modulate.a, target_a, delta * 5.0)
