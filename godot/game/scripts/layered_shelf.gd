extends Node2D
## Runtime layered shelf renderer (ISSUE #221).
## Draws shelf_base -> per board (0..2): goods sorted far->near -> occluder_board<b>
## in fixed child tree order (no z_index / no child y_sort) so the parent StaticBody2D
## sorts as a single unit in World y_sort.

const _ROOT := "res://art/layered_shelf/"
const BOARD_COUNT := 3
const SLOTS_PER_BOARD := 12 ## pool per board: dry/frozen use 8 (4 front + 4 back), the ice chest uses 12 per tray
const MAX_SLOTS := 24

static var _slots_cache: Dictionary = {}
static var _tex_cache: Dictionary = {}

var _model_base: String = ""
var _facing_k: int = -1
var _slots_data: Dictionary = {}
var _ground_origin: Vector2 = Vector2.ZERO
var _ready_ok: bool = false
var _last_sig: String = ""

var _base_sprite: Sprite2D = null
var _board_goods: Array = [] ## Array of 3 Arrays, each holding 8 Sprite2D
var _occluders: Array[Sprite2D] = []
var _overlay: Sprite2D = null ## optional semi-transparent layer above everything (frozen glass doors / ice-chest lid)


static func _load_slots(model_base: String, facing_k: int) -> Dictionary:
	var key := "%s/f%d" % [model_base, facing_k]
	if _slots_cache.has(key):
		return _slots_cache[key]
	var path := "%s%s/f%d/slots.json" % [_ROOT, model_base, facing_k]
	if not FileAccess.file_exists(path):
		_slots_cache[key] = {}
		return {}
	var txt := FileAccess.get_file_as_string(path)
	var parsed: Variant = JSON.parse_string(txt)
	var out: Dictionary = parsed if parsed is Dictionary else {}
	_slots_cache[key] = out
	return out


static func _load_tex(path: String) -> Texture2D:
	if _tex_cache.has(path):
		return _tex_cache[path] as Texture2D
	if not ResourceLoader.exists(path):
		_tex_cache[path] = null
		return null
	var res := load(path)
	var tex: Texture2D = res as Texture2D
	_tex_cache[path] = tex
	return tex


static func _goods_tex(facing_k: int, sku: String) -> Texture2D:
	if sku == "":
		return null
	var path := "%sgoods/f%d/%s.png" % [_ROOT, facing_k, sku]
	return _load_tex(path)


static func can_render(model_base: String, facing_k: int, sku: String = "") -> bool:
	var data := _load_slots(model_base, facing_k)
	if data.is_empty():
		return false
	var base_path := "%s%s/f%d/shelf_base.png" % [_ROOT, model_base, facing_k]
	if _load_tex(base_path) == null:
		return false
	if sku != "":
		var goods: Variant = data.get("goods", {})
		var layouts: Variant = data.get("layouts", {})
		if not (goods is Dictionary and (goods as Dictionary).has(sku)):
			return false
		if not (layouts is Dictionary and (layouts as Dictionary).has(sku)):
			return false
		if _goods_tex(facing_k, sku) == null:
			return false
	return true


func _ensure_nodes() -> void:
	if _base_sprite != null:
		return
	_base_sprite = Sprite2D.new()
	_base_sprite.name = "Base"
	_base_sprite.centered = false
	_base_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_base_sprite)

	_board_goods.clear()
	_occluders.clear()
	for b in BOARD_COUNT:
		var pool: Array[Sprite2D] = []
		for i in SLOTS_PER_BOARD:
			var spr := Sprite2D.new()
			spr.name = "B%d_G%d" % [b, i]
			spr.centered = false
			spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			spr.visible = false
			add_child(spr)
			pool.append(spr)
		_board_goods.append(pool)

		var occ := Sprite2D.new()
		occ.name = "Occluder%d" % b
		occ.centered = false
		occ.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		add_child(occ)
		_occluders.append(occ)

	_overlay = Sprite2D.new()
	_overlay.name = "Overlay"
	_overlay.centered = false
	_overlay.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_overlay.visible = false
	add_child(_overlay)


func setup(model_base: String, facing_k: int) -> bool:
	if _ready_ok and _model_base == model_base and _facing_k == facing_k:
		return true
	_ensure_nodes()
	var data := _load_slots(model_base, facing_k)
	if data.is_empty():
		_ready_ok = false
		return false
	var dir := "%s%s/f%d/" % [_ROOT, model_base, facing_k]
	var shelf_info: Dictionary = data.get("shelf", {})
	var base_name := String(shelf_info.get("base", "shelf_base.png"))
	var base_tex := _load_tex(dir + base_name)
	if base_tex == null:
		_ready_ok = false
		return false

	var go_arr: Array = shelf_info.get("ground_origin", [0.0, 0.0])
	_ground_origin = Vector2(float(go_arr[0]), float(go_arr[1])) if go_arr.size() >= 2 else Vector2.ZERO
	_base_sprite.texture = base_tex
	_base_sprite.offset = -_ground_origin

	var boards: Array = data.get("boards", [])
	for b in BOARD_COUNT:
		var occ_name := "occluder_board%d.png" % b
		if b < boards.size() and boards[b] is Dictionary:
			occ_name = String((boards[b] as Dictionary).get("occluder", occ_name))
		_occluders[b].texture = _load_tex(dir + occ_name)
		_occluders[b].offset = -_ground_origin

	var overlay_name := String(shelf_info.get("overlay", ""))
	var overlay_tex: Texture2D = _load_tex(dir + overlay_name) if overlay_name != "" else null
	_overlay.texture = overlay_tex
	_overlay.offset = -_ground_origin
	_overlay.visible = overlay_tex != null

	_model_base = model_base
	_facing_k = facing_k
	_slots_data = data
	_ready_ok = true
	_last_sig = ""
	return true


func update_stock(sku: String, count: int, capacity: int) -> void:
	if not _ready_ok:
		return
	var sig := "%s|%d|%d" % [sku, count, capacity]
	if sig == _last_sig:
		return
	_last_sig = sig
	var shown := mini(maxi(count, 0), mini(maxi(capacity, 0), MAX_SLOTS))
	var items: Array[String] = []
	if sku != "" and shown > 0:
		items.resize(shown)
		items.fill(sku)
	_render_items(items)


func update_stock_list(items: Array[String], capacity: int) -> void:
	if not _ready_ok:
		return
	var cap := mini(maxi(capacity, 0), MAX_SLOTS)
	var shown := mini(items.size(), cap)
	var clipped: Array[String] = items.slice(0, shown)
	_last_sig = ""
	_render_items(clipped)


func _render_items(items: Array[String]) -> void:
	var fill_order: Array = _slots_data.get("fill_order", [])
	var layouts: Dictionary = _slots_data.get("layouts", {})
	var goods_meta: Dictionary = _slots_data.get("goods", {})

	var per_board: Array = [[], [], []]
	var limit := mini(items.size(), fill_order.size())
	for i in limit:
		var item_sku := items[i]
		if item_sku == "":
			continue
		var fo: Dictionary = fill_order[i]
		var b := int(fo.get("board", 0))
		if b < 0 or b >= BOARD_COUNT:
			continue
		var want_row := String(fo.get("row", "front"))
		var want_slot := int(fo.get("slot", 0))
		var sku_layouts: Variant = layouts.get(item_sku, null)
		if not (sku_layouts is Dictionary):
			continue
		var board_slots: Variant = (sku_layouts as Dictionary).get("board%d" % b, null)
		if not (board_slots is Array):
			continue
		var found: Dictionary = {}
		for entry in (board_slots as Array):
			if entry is Dictionary:
				var d: Dictionary = entry
				if String(d.get("row", "")) == want_row and int(d.get("slot", -1)) == want_slot:
					found = d
					break
		if found.is_empty():
			continue
		var gmeta: Dictionary = goods_meta.get(item_sku, {})
		var g_anchor_arr: Array = gmeta.get("anchor", [0.0, 0.0])
		var g_anchor := Vector2(float(g_anchor_arr[0]), float(g_anchor_arr[1])) if g_anchor_arr.size() >= 2 else Vector2.ZERO
		var s_anchor_arr: Array = found.get("anchor", [0.0, 0.0])
		var s_anchor := Vector2(float(s_anchor_arr[0]), float(s_anchor_arr[1])) if s_anchor_arr.size() >= 2 else Vector2.ZERO
		var world_xy: Array = found.get("world_xy", [0.0, 0.0])
		var wx := float(world_xy[0]) if world_xy.size() >= 1 else 0.0
		per_board[b].append({
			"sku": item_sku,
			"depth": float(found.get("depth", 0.0)),
			"wx": wx,
			"pos": s_anchor - _ground_origin - g_anchor,
		})

	for b in BOARD_COUNT:
		var entries: Array = per_board[b]
		entries.sort_custom(func(a: Dictionary, c: Dictionary) -> bool:
			var da := float(a["depth"])
			var dc := float(c["depth"])
			if not is_equal_approx(da, dc):
				return da > dc
			return float(a["wx"]) < float(c["wx"])
		)
		var pool: Array = _board_goods[b]
		for idx in SLOTS_PER_BOARD:
			var spr: Sprite2D = pool[idx]
			if idx < entries.size():
				var e: Dictionary = entries[idx]
				spr.texture = _goods_tex(_facing_k, String(e["sku"]))
				spr.position = e["pos"]
				spr.visible = spr.texture != null
			else:
				spr.visible = false
