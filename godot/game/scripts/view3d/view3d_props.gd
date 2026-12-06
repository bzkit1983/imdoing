extends RefCounted
## D 路線 3D 呈現：傢俬 vox_id → GLB 對照與擺放（docs/alpha/art-route-d-3d-view.md）。
## 只讀 2D 傢俬節點（StaticBody2D＋"Body" 精靈＋矩形碰撞），不改任何玩法狀態。

## vox_id → { glb, yaw, boards }。yaw（度）把 GLB 正面轉到 +Z（南，k=0）。
## boards：分層貨架層板頂面高度（GLB 模型單位），給 view3d_goods.gd 放商品；model_base 對 art/layered_shelf/。
## height：高度比例（見 SHELF_HEIGHT）。
## goods_ratio：商品放大倍數（不填就用層板間距比；冰櫃兩層幾乎同高，要手動給）。
## 沒有列在這裡的傢俬用烘焙圖立牌回退（view3d_mirror.gd）。
## 貨架／補貨架高度比例（只改高度，不重做模型）。Jackson 2026-12-06：原比例太高。
const SHELF_HEIGHT := 0.75
const GLB_BY_ID := {
	"register_glb": {"glb": "res://art/src/glb/cashier_glb.glb", "yaw": 0.0},
	"restock_dry": {"glb": "res://art/src/glb/restock_dry_empty.glb", "yaw": 0.0, "height": SHELF_HEIGHT},
	"restock_frozen": {"glb": "res://art/glb3d/restock_frozen_empty.glb", "yaw": 0.0, "height": SHELF_HEIGHT},
	"restock_ice": {"glb": "res://art/glb3d/restock_ice_empty.glb", "yaw": 0.0, "height": SHELF_HEIGHT},
	"shelf_dry": {"glb": "res://art/glb3d/shelf_dry_empty.glb", "yaw": 0.0, "height": SHELF_HEIGHT, "model_base": "shelf_dry", "boards": [0.13, 0.48, 0.83]},
	"shelf_frozen": {"glb": "res://art/glb3d/shelf_frozen_empty.glb", "yaw": 0.0, "height": SHELF_HEIGHT, "model_base": "shelf_frozen", "boards": [0.40, 0.65, 0.89]},
	"shelf_ice": {"glb": "res://art/glb3d/shelf_ice_empty.glb", "yaw": 0.0, "height": SHELF_HEIGHT, "model_base": "shelf_ice", "boards": [0.15, 0.16], "goods_ratio": 1.6},
}
const DOOR_GLB := "res://art/src/glb/door_glb.glb"
const DOOR_YAW := 180.0
## Door leaves slide apart in model space (door_glb: leaves ~1.04 wide, East +X / West −X).
const DOOR_LEAF_PREFIX := {"East | ": 1.0, "West | ": -1.0}
const DOOR_SLIDE := 1.0

static var _scene_cache: Dictionary = {}


static func glb_for(vox_id: String) -> Dictionary:
	## Non-layered shelves swap the body to `<base>_fill_<n>`; same model.
	var i := vox_id.find("_fill_")
	var id := vox_id.substr(0, i) if i > 0 else vox_id
	return GLB_BY_ID.get(id, {})


static func load_scene(path: String) -> PackedScene:
	if _scene_cache.has(path):
		return _scene_cache[path]
	var ps: PackedScene = null
	if ResourceLoader.exists(path):
		ps = load(path) as PackedScene
	_scene_cache[path] = ps
	return ps


## k（0 南、1 東、2 北、3 西）→ 繞 Y 軸角度。
static func yaw_for_k(k: int) -> float:
	match posmod(k, 4):
		1:
			return 90.0
		2:
			return 180.0
		3:
			return -90.0
		_:
			return 0.0


## Instance `path`, then scale it uniformly to sit inside `footprint` (m, x×z in world axes),
## centered on `center` with its bottom on the floor, facing `k`. Returns null if the GLB is missing.
## `height`：只縮放高度（1 = 原比例）；寬深仍貼合佔地。Jackson 2026-12-06：貨架、補貨架太高 → 0.75。
static func place_glb(path: String, center: Vector3, footprint: Vector2, k: int, yaw_offset: float, height: float = 1.0) -> Node3D:
	var ps := load_scene(path)
	if ps == null:
		return null
	var model := ps.instantiate() as Node3D
	if model == null:
		return null
	var holder := Node3D.new()
	holder.name = "Glb"
	var pivot := Node3D.new()
	pivot.name = "Pivot"
	holder.add_child(pivot)
	pivot.add_child(model)
	var box := merged_aabb(model)
	if box.size.x < 0.0001 or box.size.z < 0.0001:
		holder.free()
		return null
	## Footprint in model space: odd k swaps the world x/z extents.
	var yaw := yaw_for_k(k) + yaw_offset
	var quarter := posmod(int(round(yaw / 90.0)), 2) == 1
	var fx := footprint.y if quarter else footprint.x
	var fz := footprint.x if quarter else footprint.y
	var s := minf(fx / box.size.x, fz / box.size.z)
	model.scale = Vector3(s, s * height, s)
	var c := box.get_center()
	model.position = Vector3(-c.x * s, -box.position.y * s * height, -c.z * s)
	pivot.rotation_degrees = Vector3(0.0, yaw, 0.0)
	holder.position = center
	return holder


static func merged_aabb(root: Node3D) -> AABB:
	var out := AABB()
	var first := true
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is VisualInstance3D:
			var vi := n as VisualInstance3D
			var xf := _local_to(root, vi)
			var b: AABB = xf * vi.get_aabb()
			if first:
				out = b
				first = false
			else:
				out = out.merge(b)
		for ch in n.get_children():
			stack.append(ch)
	return out


static func _local_to(root: Node3D, n: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var cur: Node = n
	while cur != null and cur != root:
		if cur is Node3D:
			xf = (cur as Node3D).transform * xf
		cur = cur.get_parent()
	return xf
