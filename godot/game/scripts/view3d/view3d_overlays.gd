extends RefCounted
## D 路線：把 2D 世界裡的頭頂 UI（名字、價錢牌、進度圈、提示）挪到 3D 畫面上對應的位置。
## 只改這些 2D 節點的 position（加一個位移），玩法自己改 position 時會被偵測到並當成新的基準；
## 切回 2D 或 3D 層釋放時還原。不碰任何物理節點（CollisionObject2D）。

const PX := 64.0

## instance id → {"base": Vector2, "last": Vector2}
var _state: Dictionary = {}


## `nodes`: overlay roots collected by the mirror's rescan. `ground_of` maps a node to its floor point (2D px);
## `shift_of` gives how far its character is drawn from its physics position this frame (interpolation).
func sync(nodes: Array, cam: Camera3D, vp: Viewport, ground_of: Callable, shift_of: Callable) -> void:
	if cam == null or vp == null:
		return
	var canvas_inv := vp.get_canvas_transform().affine_inverse()
	var keep: Dictionary = {}
	for n in nodes:
		if not is_instance_valid(n):
			continue
		var ci := n as CanvasItem
		if ci == null or not ci.is_inside_tree():
			continue
		var id := ci.get_instance_id()
		keep[id] = true
		var cur := _get_pos(ci)
		var st: Dictionary = _state.get(id, {})
		if st.is_empty():
			st = {"base": cur, "last": cur}
		elif not cur.is_equal_approx(st["last"]):
			## The game moved it (tween, re-layout): adopt as the new base.
			st["base"] = cur
		var base: Vector2 = st["base"]
		var parent_xf := Transform2D.IDENTITY
		var parent := ci.get_parent()
		if parent is CanvasItem:
			parent_xf = (parent as CanvasItem).get_global_transform()
		var base_global := parent_xf * base
		var ground: Vector2 = ground_of.call(ci)
		var lift := ground.y - base_global.y
		var drawn_x := base_global.x + (shift_of.call(ci) as Vector2).x
		var p3 := Vector3(drawn_x / PX, lift / PX, ground.y / PX)
		var next := base
		if not cam.is_position_behind(p3):
			var want_global := canvas_inv * cam.unproject_position(p3)
			next = base + parent_xf.affine_inverse().basis_xform(want_global - base_global)
		_set_pos(ci, next)
		st["last"] = next
		_state[id] = st
	## Forget nodes no longer collected (freed or now hidden); put live ones back first.
	for id in _state.keys():
		if not keep.has(id):
			_restore_one(id)


func restore() -> void:
	for id in _state.keys():
		_restore_one(id)


func _restore_one(id: int) -> void:
	var st: Dictionary = _state.get(id, {})
	_state.erase(id)
	var ci := instance_from_id(id) as CanvasItem
	if ci == null or not is_instance_valid(ci) or st.is_empty():
		return
	## Only undo our own offset; if the game moved it since, leave its value alone.
	if _get_pos(ci).is_equal_approx(st["last"]):
		_set_pos(ci, st["base"])


static func _get_pos(ci: CanvasItem) -> Vector2:
	if ci is Node2D:
		return (ci as Node2D).position
	if ci is Control:
		return (ci as Control).position
	return Vector2.ZERO


static func _set_pos(ci: CanvasItem, p: Vector2) -> void:
	if ci is Node2D:
		(ci as Node2D).position = p
	elif ci is Control:
		(ci as Control).position = p
