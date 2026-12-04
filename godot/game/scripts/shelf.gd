extends StaticBody2D
## Floor shelf. Emits stock_sku_changed when occupied SKU identity changes
## (empty↔stocked) so the game host can keep an O(1) SKU→shelf index.

const Tuning = preload("res://scripts/tuning.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const SkuIcons = preload("res://scripts/sku_icons.gd")
const LayeredShelf = preload("res://scripts/layered_shelf.gd")

## Runtime layered shelf toggle (ISSUE #221). Default ON; auto-falls back when assets are missing.
static var use_layered_shelf: bool = true

## old_sku / new_sku are "" when the shelf is empty.
signal stock_sku_changed(shelf: Node, old_sku: String, new_sku: String)
## Any count／sku mutation (including count-only). Used for M2.4 Host stock broadcast.
signal stock_changed(shelf: Node)

var kind: String = "shelf"
var category: String = Tuning.CAT_DRY
var sku: String = ""
var count: int = 0
var capacity: int = Tuning.SHELF_CAP
var shelf_index: int = 1
## Stable id across Host／Client for the same layout slot (M2.4).
var net_shelf_id: int = -1
var label: Label
var body: CanvasItem
var _goods: Sprite2D
var _layered: Node2D = null
var facing: Vector2 = Vector2.UP
var _fill_level: int = -1


func can_accept(item_sku: String) -> bool:
	## Fish are fish_stock raw materials — never shelf dry/frozen/ice (fishingtaro.md).
	if Tuning.is_fish_id(item_sku):
		return false
	if Tuning.category_of(item_sku) != category:
		return false
	if count >= capacity:
		return false
	return sku == "" or sku == item_sku


func occupied_sku() -> String:
	return sku if count > 0 and sku != "" else ""


func add_items(item_sku: String, n: int) -> int:
	## §8.2／§8.4: networked Client presentation uses absolute stock_state only.
	if SessionService.is_networked() and SessionService.is_client():
		return 0
	if not can_accept(item_sku):
		return 0
	var old_sku := occupied_sku()
	var space := capacity - count
	var placed := mini(n, space)
	sku = item_sku
	count += placed
	_after_stock_mutate(old_sku)
	return placed


func take_all() -> Array[String]:
	var out: Array[String] = []
	if sku == "" or count <= 0:
		return out
	var old_sku := occupied_sku()
	for _i in count:
		out.append(sku)
	sku = ""
	count = 0
	_after_stock_mutate(old_sku)
	return out


func take_one(want: String) -> bool:
	return take_one_and_refill(want, false)


## Customer self-service can atomically replace the purchased piece from the warehouse.
func take_one_and_refill(want: String, refill: bool) -> bool:
	if not has_sku(want):
		return false
	var old_sku := occupied_sku()
	if refill:
		## The caller has already reserved one same-SKU warehouse piece.
		count = mini(capacity, count)
	else:
		count -= 1
	if count <= 0:
		sku = ""
		count = 0
	_after_stock_mutate(old_sku)
	return true


## Remove up to `n` of the occupied SKU (any). Returns how many were taken.
func take_n(n: int) -> int:
	## Networked Client presentation uses absolute stock_state only.
	if SessionService.is_networked() and SessionService.is_client():
		return 0
	if sku == "" or count <= 0 or n <= 0:
		return 0
	var old_sku := occupied_sku()
	var taken := mini(n, count)
	count -= taken
	if count <= 0:
		sku = ""
		count = 0
	_after_stock_mutate(old_sku)
	return taken


## Client presentation: Host absolute sku/count (M2.4). Does not emit stock_changed.
func apply_net_stock(new_sku: String, new_count: int) -> void:
	var old_sku := occupied_sku()
	if new_count <= 0 or new_sku == "":
		sku = ""
		count = 0
	else:
		sku = new_sku
		count = maxi(0, new_count)
	_refresh()
	_emit_sku_change(old_sku)


## Drop a fraction of current stock (LV6 / frac≥1 → all). Returns {sku, n}.
func smash_fraction(frac: float) -> Dictionary:
	if sku == "" or count <= 0:
		return {}
	var n: int
	if frac >= 0.999:
		n = count
	else:
		n = int(floor(float(count) * frac))
		if count >= 1:
			n = maxi(1, n)
		n = mini(n, count)
	if n <= 0:
		return {}
	var item := sku
	var taken := take_n(n)
	if taken <= 0:
		return {}
	return {"sku": item, "n": taken}


func has_sku(want: String) -> bool:
	return sku == want and count > 0


func _after_stock_mutate(old_sku: String) -> void:
	_refresh()
	_emit_sku_change(old_sku)
	stock_changed.emit(self)


func _emit_sku_change(old_sku: String) -> void:
	var new_sku := occupied_sku()
	if old_sku == new_sku:
		return
	stock_sku_changed.emit(self, old_sku, new_sku)


func stand_position() -> Vector2:
	return global_position + facing * 58.0


func fill_level() -> int:
	## 0 empty · 1 low · 2 mid · 3 full (Alpha shelf fill_* art).
	if count <= 0 or capacity <= 0:
		return 0
	var ratio := float(count) / float(capacity)
	if ratio < 0.34:
		return 1
	if ratio < 0.67:
		return 2
	return 3


func _shelf_model_base() -> String:
	if category == Tuning.CAT_FROZEN:
		return "shelf_frozen"
	if category == Tuning.CAT_ICE:
		return "shelf_ice"
	return "shelf_dry"


func _refresh() -> void:
	var k := Vox.k_from_facing(facing, 4)
	var model_base := _shelf_model_base()
	var layered_active := use_layered_shelf and LayeredShelf.can_render(model_base, k, sku)
	if layered_active:
		if _layered == null:
			_layered = LayeredShelf.new()
			_layered.name = "LayeredShelf"
			add_child(_layered)
			if label != null:
				move_child(_layered, label.get_index())
		if body is Node2D:
			_layered.scale = (body as Node2D).scale
		_layered.setup(model_base, k)
		_layered.update_stock(sku, count, capacity)
		_layered.visible = true
		if body != null:
			body.visible = false
		if _goods != null:
			_goods.visible = false
	else:
		if _layered != null:
			_layered.visible = false
		if body != null:
			body.visible = true
		var level := fill_level()
		if body is Sprite2D and level != _fill_level:
			_fill_level = level
			var fill_id := "%s_fill_%d" % [model_base, level]
			var path := "res://art/sprites/%s_%d.png" % [fill_id, k]
			if ResourceLoader.exists(path):
				Vox.apply(body as Sprite2D, fill_id, k)
			else:
				Vox.apply(body as Sprite2D, model_base, k)
		if _goods == null:
			_goods = Sprite2D.new()
			_goods.centered = true
			_goods.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			_goods.z_index = 1
			add_child(_goods)
		if sku == "":
			_goods.visible = false
		else:
			_goods.visible = true
			_goods.texture = SkuIcons.texture(sku)
			## Was ~30px; double for shelf-face readability.
			var s := 60.0 / float(SkuIcons.SIZE)
			_goods.scale = Vector2(s, s)
			_goods.position = facing * -8.0 + Vector2(0, -40)
	if label:
		label.visible = false
		## Dev HUD: kind name + index. Players: fill count only (icon carries SKU).
		var show_names := PlatformServices.is_show_dev_hud()
		if sku == "":
			if show_names:
				var kind_name := Loc.t("world.shelf.dry")
				if category == Tuning.CAT_FROZEN:
					kind_name = Loc.t("world.shelf.frozen")
				elif category == Tuning.CAT_ICE:
					kind_name = Loc.t("world.shelf.ice")
				label.text = Loc.t("world.shelf.empty", [kind_name, shelf_index, capacity])
			else:
				label.text = Loc.t("world.shelf.empty_only", [capacity])
		elif show_names:
			var kind_name2 := Loc.t("world.shelf.dry")
			if category == Tuning.CAT_FROZEN:
				kind_name2 = Loc.t("world.shelf.frozen")
			elif category == Tuning.CAT_ICE:
				kind_name2 = Loc.t("world.shelf.ice")
			label.text = "%s %d\n%d/%d" % [kind_name2, shelf_index, count, capacity]
		else:
			label.text = Loc.t("world.shelf.fill", [count, capacity])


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
