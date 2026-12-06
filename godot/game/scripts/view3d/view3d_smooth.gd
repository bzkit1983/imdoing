extends RefCounted
## 角色位置的物理插值（3D 流暢度計畫 PR 2；docs/alpha/art-route-d-3d-view.md「流暢度」）。
## 主角、客人在 _physics_process（60 Hz）移動；畫面幀率不同時（120 Hz 螢幕、或掉到 40–50 fps）
## 直接照抄 global_position，角色每幀走的距離會忽大忽小，看起來在抖。
## 鏡像在每個物理格最後（process_physics_priority 最大）記下前一格與這一格的位置，
## 畫面幀用 Engine.get_physics_interpolation_fraction() 內插。
## 不在物理格移動的節點（tween、腳本直接放位置）偵測到「物理格之後又動過」就直接用原位置，不會比以前差。

## 一格內移動超過這個距離視為瞬移（換場景、傳送、重生）：不內插。
const SNAP_PX := 128.0

## body instance id → 前一格／這一格的 global_position
var _prev: Dictionary = {}
var _curr: Dictionary = {}


## Called from the mirror's _physics_process after every body has moved this tick.
func physics_tick() -> void:
	for id in _curr.keys():
		var b := instance_from_id(id) as Node2D
		if b == null or not is_instance_valid(b) or not b.is_inside_tree():
			_prev.erase(id)
			_curr.erase(id)
			continue
		var p := b.global_position
		var c: Vector2 = _curr[id]
		_prev[id] = p if p.distance_to(c) > SNAP_PX else c
		_curr[id] = p


## Interpolated global position of a physics-moved body for this rendered frame.
func pos(b: Node2D) -> Vector2:
	var raw := b.global_position
	var id := b.get_instance_id()
	if not _curr.has(id):
		_prev[id] = raw
		_curr[id] = raw
		return raw
	if raw != _curr[id]:
		## Moved since the last tick sample (outside physics): show it where it is.
		return raw
	var prev: Vector2 = _prev[id]
	return prev.lerp(raw, clampf(Engine.get_physics_interpolation_fraction(), 0.0, 1.0))


## How far the drawn position is from the real one this frame (add to anything that rides on the body).
func shift(b: Node2D) -> Vector2:
	return pos(b) - b.global_position


func clear() -> void:
	_prev.clear()
	_curr.clear()
