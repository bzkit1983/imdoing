extends Node2D
## Runtime layered dry restock rack: base -> per board (0..1): cartons far->near -> occluder.
## Child tree order only (no z_index / no child y_sort) so the parent StaticBody2D sorts as one unit.

const _ROOT := "res://art/layered_restock/"
const BOARD_COUNT := 3
const SLOTS_PER_BOARD := 6
const MAX_SLOTS := 12

static var _slots_cache: Dictionary = {}
static var _tex_cache: Dictionary = {}

var _model_base: String = ""
var _facing_k: int = -1
var _slots_data: Dictionary = {}
var _ground_origin: Vector2 = Vector2.ZERO
var _board_count: int = 2
var _max_slots: int = MAX_SLOTS
var _ready_ok: bool = false
var _last_sig: String = ""

var _base_sprite: Sprite2D = null
var _board_goods: Array = []
var _occluders: Array[Sprite2D] = []


static func _load_slots(model_base: String, facing_k: int) -> Dictionary:
	var key := "%s/f%d" % [model_base, facing_k]
	if _slots_cache.has(key):
		return _slots_cache[key]
	var path := "%s%s/f%d/slots.json" % [_ROOT, model_base, facing_k]
	if not FileAccess.file_exists(path):
		_slots_cache[key] = {}
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	var out: Dictionary = parsed if parsed is Dictionary else {}
	_slots_cache[key] = out
	return out


static func _load_tex(path: String) -> Texture2D:
	if _tex_cache.has(path):
		return _tex_cache[path] as Texture2D
	if not ResourceLoader.exists(path):
		_tex_cache[path] = null
		return null
	var tex: Texture2D = load(path) as Texture2D
	_tex_cache[path] = tex
	return tex


static func can_render(model_base: String, facing_k: int) -> bool:
	var data := _load_slots(model_base, facing_k)
	if data.is_empty():
		return false
	var dir := "%s%s/f%d/" % [_ROOT, model_base, facing_k]
	if _load_tex(dir + "restock_base.png") == null:
		return false
	if _load_tex(dir + "carton.png") == null:
		return false
	return true


static func display_cartons(remaining: int, max_slots: int = MAX_SLOTS) -> int:
	## n = min(max_slots, ceil(remaining / 4)); 0 remaining -> empty rack.
	if remaining <= 0:
		return 0
	return mini(maxi(max_slots, 1), (remaining + 3) / 4)


func max_cartons() -> int:
	return _max_slots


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
			spr.name = "B%d_C%d" % [b, i]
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
	var base_name := String(shelf_info.get("base", "restock_base.png"))
	var base_tex := _load_tex(dir + base_name)
	if base_tex == null:
		_ready_ok = false
		return false
	var go_arr: Array = shelf_info.get("ground_origin", [64.0, 136.0])
	_ground_origin = Vector2(float(go_arr[0]), float(go_arr[1])) if go_arr.size() >= 2 else Vector2(64, 136)
	_base_sprite.texture = base_tex
	_base_sprite.offset = -_ground_origin
	var boards: Array = data.get("boards", [])
	_board_count = clampi(boards.size(), 1, BOARD_COUNT)
	var fo_arr: Array = data.get("fill_order", [])
	_max_slots = clampi(fo_arr.size(), 1, MAX_SLOTS) if not fo_arr.is_empty() else MAX_SLOTS
	for b in BOARD_COUNT:
		if b < _board_count:
			var occ_name := "occluder_board%d.png" % b
			if b < boards.size() and boards[b] is Dictionary:
				occ_name = String((boards[b] as Dictionary).get("occluder", occ_name))
			_occluders[b].texture = _load_tex(dir + occ_name)
			_occluders[b].offset = -_ground_origin
			_occluders[b].visible = _occluders[b].texture != null
		else:
			_occluders[b].texture = null
			_occluders[b].visible = false
	_model_base = model_base
	_facing_k = facing_k
	_slots_data = data
	_ready_ok = true
	_last_sig = ""
	return true


func update_count(n_cartons: int) -> void:
	if not _ready_ok:
		return
	var shown := mini(maxi(n_cartons, 0), _max_slots)
	var sig := "%d" % shown
	if sig == _last_sig:
		return
	_last_sig = sig
	_render_n(shown)


func _render_n(shown: int) -> void:
	var fill_order: Array = _slots_data.get("fill_order", [])
	var layouts: Dictionary = _slots_data.get("layouts", {})
	var goods_meta: Dictionary = _slots_data.get("goods", {})
	var gmeta: Dictionary = goods_meta.get("carton", {})
	var g_anchor_arr: Array = gmeta.get("anchor", [0.0, 0.0])
	var g_anchor := Vector2(float(g_anchor_arr[0]), float(g_anchor_arr[1])) if g_anchor_arr.size() >= 2 else Vector2.ZERO
	var carton_tex := _load_tex("%s%s/f%d/carton.png" % [_ROOT, _model_base, _facing_k])
	var sku_layouts: Variant = layouts.get("carton", null)
	var per_board: Array = []
	for _b in BOARD_COUNT:
		per_board.append([])
	var limit := mini(shown, fill_order.size())
	for i in limit:
		var fo: Dictionary = fill_order[i]
		var b := int(fo.get("board", 0))
		if b < 0 or b >= _board_count or not (sku_layouts is Dictionary):
			continue
		var want_row := String(fo.get("row", "front"))
		var want_slot := int(fo.get("slot", 0))
		var board_slots: Variant = (sku_layouts as Dictionary).get("board%d" % b, null)
		if not (board_slots is Array):
			continue
		var found: Dictionary = {}
		for entry in (board_slots as Array):
			if entry is Dictionary:
				var e: Dictionary = entry
				if String(e.get("row", "")) == want_row and int(e.get("slot", -1)) == want_slot:
					found = e
					break
		if found.is_empty():
			continue
		var s_anchor_arr: Array = found.get("anchor", [0.0, 0.0])
		var s_anchor := Vector2(float(s_anchor_arr[0]), float(s_anchor_arr[1])) if s_anchor_arr.size() >= 2 else Vector2.ZERO
		per_board[b].append({
			"depth": float(found.get("depth", 0.0)),
			"wx": float((found.get("world_xy", [0.0, 0.0]) as Array)[0]) if found.get("world_xy", []) is Array and (found.get("world_xy") as Array).size() >= 1 else 0.0,
			"pos": s_anchor - _ground_origin - g_anchor,
		})

	for b in BOARD_COUNT:
		var entries: Array = per_board[b]
		entries.sort_custom(func(a, b2):
			if a["depth"] == b2["depth"]:
				return a["wx"] < b2["wx"]
			return a["depth"] > b2["depth"]
		)
		var pool: Array = _board_goods[b]
		for i in pool.size():
			var spr: Sprite2D = pool[i]
			if i < entries.size() and carton_tex != null:
				spr.texture = carton_tex
				spr.position = entries[i]["pos"]
				spr.visible = true
			else:
				spr.visible = false
