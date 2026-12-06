extends RefCounted
## D 路線：貨架商品 3D 化。讀分層貨架的 slots.json（f0，傢俬本地座標）與貨架現有 sku／count，
## 在 GLB 貨架的層板上放商品 GLB；沒有商品 GLB 的 SKU 不顯示（跟 2D 分層貨架缺圖時一樣回退）。
## 只讀貨架節點，不改庫存。

const LayeredShelf = preload("res://scripts/layered_shelf.gd")

const VOX_PER_M := 128.0 ## slots.json 用的 voxel：1 格 = 64 px = 128 voxel = 1 m
const MAX_SLOTS := 24
## sku → 商品 GLB（正面 +Z）
const GLB_BY_SKU := {
	"can": "res://art/glb3d/goods/sku_can.glb",
	"cup": "res://art/glb3d/goods/sku_cup.glb",
	"drink": "res://art/glb3d/goods/sku_drink.glb",
	"icecream": "res://art/glb3d/goods/sku_icecream.glb",
	"meat": "res://art/glb3d/goods/sku_meat.glb",
	"milk": "res://art/glb3d/goods/sku_milk.glb",
	"rice": "res://art/glb3d/goods/sku_rice.glb",
	"snack": "res://art/glb3d/goods/sku_snack.glb",
	"soda": "res://art/glb3d/goods/sku_soda.glb",
}

static var _scene_cache: Dictionary = {}


## Signature of what is on the shelf now; rebuild only when it changes.
static func signature(shelf: Node, k: int) -> String:
	return "%s|%d|%d|%d" % [String(shelf.get("sku")), int(shelf.get("count")), int(shelf.get("capacity")), k]


## Fills `root` (a child of the GLB pivot: shelf-local frame, front = +Z, metres) with goods.
## `boards_m`: board top heights in metres (already scaled with the model).
## `goods_ratio` > 0 overrides the board-spacing ratio (chests whose two layers sit at almost the same height).
## `boards_unsquashed_m`: the same boards before a height-only squash (SHELF_HEIGHT); goods keep
## their width / depth from it so a lower shelf does not shrink them sideways.
static func rebuild(root: Node3D, shelf: Node, model_base: String, boards_m: Array, goods_ratio: float = 0.0, boards_unsquashed_m: Array = []) -> void:
	for c in root.get_children():
		c.queue_free()
	var sku := String(shelf.get("sku"))
	var count := int(shelf.get("count"))
	var cap := int(shelf.get("capacity"))
	if sku == "" or count <= 0 or boards_m.is_empty():
		return
	var ps := _goods_scene(sku)
	if ps == null:
		return
	var data: Dictionary = LayeredShelf._load_slots(model_base, 0)
	if data.is_empty():
		return
	var layouts: Dictionary = data.get("layouts", {})
	var sku_layout: Variant = layouts.get(sku, null)
	if not (sku_layout is Dictionary):
		return
	var fill_order: Array = data.get("fill_order", [])
	var boards: Array = data.get("boards", [])
	var gmeta: Dictionary = (data.get("goods", {}) as Dictionary).get(sku, {})
	var dims: Array = gmeta.get("dims_voxel", [24.0, 24.0, 32.0])
	## 3D shelves are scaled to their footprint, so they are taller than the voxel-era boards:
	## grow goods by the same board-spacing ratio so they still fill a board.
	var ratio := goods_ratio if goods_ratio > 0.0 else _board_ratio(boards, boards_m)
	var box := Vector3(float(dims[0]), float(dims[2]), float(dims[1])) / VOX_PER_M * ratio
	if goods_ratio <= 0.0 and not boards_unsquashed_m.is_empty():
		var xz := _board_ratio(boards, boards_unsquashed_m)
		box.x = float(dims[0]) / VOX_PER_M * xz
		box.z = float(dims[1]) / VOX_PER_M * xz
	var gap := _board_gap(boards_m)
	if gap > 0.0 and goods_ratio <= 0.0:
		box.y = minf(box.y, gap * 0.85)
	var shown := mini(count, mini(maxi(cap, 0), MAX_SLOTS))
	for i in mini(shown, fill_order.size()):
		var fo: Dictionary = fill_order[i]
		var b := int(fo.get("board", 0))
		if b < 0 or b >= boards_m.size():
			continue
		var slots: Variant = (sku_layout as Dictionary).get("board%d" % b, null)
		if not (slots is Array):
			continue
		var slot := _find_slot(slots, String(fo.get("row", "front")), int(fo.get("slot", 0)))
		if slot.is_empty():
			continue
		var lxy: Array = slot.get("local_xy", [0.0, 0.0])
		## slots.json local frame is Blender's: +X right, −Y front. Godot shelf frame: +Z front.
		var pos := Vector3(float(lxy[0]) / VOX_PER_M, float(boards_m[b]), -float(lxy[1]) / VOX_PER_M)
		var g := _fit(ps, box)
		if g == null:
			continue
		g.position += pos
		root.add_child(g)


static func _find_slot(slots: Array, row: String, idx: int) -> Dictionary:
	for e in slots:
		if e is Dictionary and String((e as Dictionary).get("row", "")) == row and int((e as Dictionary).get("slot", -1)) == idx:
			return e
	return {}


static func _board_ratio(boards: Array, boards_m: Array) -> float:
	if boards.size() >= 2 and boards_m.size() >= 2:
		var vox := (float(boards[1].get("z_base_voxel", 0.0)) - float(boards[0].get("z_base_voxel", 0.0))) / VOX_PER_M
		var m := float(boards_m[1]) - float(boards_m[0])
		if vox > 0.01 and m > 0.01:
			return clampf(m / vox, 0.5, 3.0)
	return 1.0


static func _board_gap(boards_m: Array) -> float:
	if boards_m.size() < 2:
		return 0.0
	return float(boards_m[1]) - float(boards_m[0])


static func _goods_scene(sku: String) -> PackedScene:
	var path := String(GLB_BY_SKU.get(sku, ""))
	if path == "":
		return null
	if not _scene_cache.has(path):
		_scene_cache[path] = load(path) as PackedScene if ResourceLoader.exists(path) else null
	return _scene_cache[path]


## Instance the goods model scaled uniformly into `box` (x width, y height, z depth), bottom-centred at origin.
static func _fit(ps: PackedScene, box: Vector3) -> Node3D:
	var Props = load("res://scripts/view3d/view3d_props.gd")
	var model := ps.instantiate() as Node3D
	if model == null:
		return null
	var aabb: AABB = Props.merged_aabb(model)
	if aabb.size.x < 0.0001 or aabb.size.y < 0.0001:
		model.free()
		return null
	var s := minf(box.y / aabb.size.y, minf(box.x / aabb.size.x, box.z / maxf(aabb.size.z, 0.0001)))
	model.scale = Vector3.ONE * s
	var c := aabb.get_center()
	model.position = Vector3(-c.x * s, -aabb.position.y * s, -c.z * s)
	var holder := Node3D.new()
	holder.add_child(model)
	return holder
