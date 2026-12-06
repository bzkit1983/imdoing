extends RefCounted
## D 路線：補貨架紙箱 3D 化。讀 2D 分層補貨架（LayeredRestock）目前顯示幾箱，照 slots.json 的
## fill_order 把紙箱 GLB 放在 3D 補貨架的層板上。只讀，不改庫存。
##
## 位置用每款 GLB 自己量好的層板高度／欄／排（模型單位，正面 +Z），不直接用 slots.json 的 voxel
## 座標：冷凍／冰櫃補貨架的 2D 圖和 GLB 比例不同。

const LayeredRestock = preload("res://scripts/layered_restock.gd")

## model_base → 紙箱 GLB 與擺放（模型單位）。boards：層板頂面高度；x：3 欄；z：前／後排；size：紙箱寬。
const LAYOUT := {
	"restock_dry": {"glb": "res://art/src/glb/carton_kraft.glb", "boards": [0.338, 1.509], "x": [-0.6, 0.0, 0.6], "z": {"front": 0.45, "back": -0.45}, "size": 0.56},
	"restock_frozen": {"glb": "res://art/glb3d/carton_frozen.glb", "boards": [0.503, 0.846], "x": [-0.38, 0.0, 0.38], "z": {"front": 0.22, "back": -0.18}, "size": 0.3},
	"restock_ice": {"glb": "res://art/glb3d/carton_ice.glb", "boards": [0.346, 1.039, 1.75], "x": [-0.8, 0.0, 0.8], "z": {"front": 0.5, "back": -0.4}, "size": 0.62},
}

static var _scene_cache: Dictionary = {}


## Signature of what the 2D rack shows now; "" when it has no layered cartons.
static func signature(restock: Node, k: int) -> String:
	var lr := restock.get_node_or_null("LayeredRestock")
	if lr == null:
		return ""
	return "%s|%s|%d" % [String(lr.get("_model_base")), String(lr.get("_last_sig")), k]


## Fills `root` (child of the GLB pivot, unscaled; `model_scale` = the GLB's scale, y may be squashed) with cartons.
static func rebuild(root: Node3D, restock: Node, model_scale: Vector3) -> void:
	for c in root.get_children():
		c.queue_free()
	var lr := restock.get_node_or_null("LayeredRestock")
	if lr == null or not (lr as CanvasItem).visible:
		return
	var model_base := String(lr.get("_model_base"))
	var shown := int(String(lr.get("_last_sig"))) if String(lr.get("_last_sig")).is_valid_int() else 0
	var lay: Dictionary = LAYOUT.get(model_base, {})
	if lay.is_empty() or shown <= 0:
		return
	var ps := _scene(String(lay["glb"]))
	if ps == null:
		return
	var data: Dictionary = LayeredRestock._load_slots(model_base, 0)
	var fill_order: Array = data.get("fill_order", [])
	var boards: Array = lay["boards"]
	var xs: Array = lay["x"]
	var zs: Dictionary = lay["z"]
	for i in mini(shown, fill_order.size()):
		var fo: Dictionary = fill_order[i]
		var b := int(fo.get("board", 0))
		var slot := int(fo.get("slot", 0))
		if b < 0 or b >= boards.size() or slot < 0 or slot >= xs.size():
			continue
		var row := String(fo.get("row", "front"))
		var g := _fit(ps, float(lay["size"]) * model_scale.x)
		if g == null:
			continue
		g.position = Vector3(float(xs[slot]), float(boards[b]), float(zs.get(row, 0.0))) * model_scale
		root.add_child(g)


static func _scene(path: String) -> PackedScene:
	if not _scene_cache.has(path):
		_scene_cache[path] = load(path) as PackedScene if ResourceLoader.exists(path) else null
	return _scene_cache[path]


## Carton scaled uniformly to `width` (larger of x/z), bottom-centred at the origin.
static func _fit(ps: PackedScene, width: float) -> Node3D:
	var Props = load("res://scripts/view3d/view3d_props.gd")
	var model := ps.instantiate() as Node3D
	if model == null:
		return null
	var aabb: AABB = Props.merged_aabb(model)
	var w := maxf(aabb.size.x, aabb.size.z)
	if w < 0.0001:
		model.free()
		return null
	var s := width / w
	model.scale = Vector3.ONE * s
	var c := aabb.get_center()
	model.position = Vector3(-c.x * s, -aabb.position.y * s, -c.z * s)
	var holder := Node3D.new()
	holder.add_child(model)
	return holder
