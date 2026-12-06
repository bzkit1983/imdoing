extends Node3D
## D 路線 Phase 2：Prep 擺放模式的 3D 預覽。讀 prep_layout_controller 的狀態（目標格、手上傢俬、朝向、
## 能否放），在 3D 地板畫格線、目標格與佔地框，並把手上傢俬的 GLB 半透明放在目標位置。
## 只讀，不改擺放邏輯；2D 的 PrepLayoutGrid／PrepLayoutGhost 由 view3d_mirror.gd 藏起。

const Props = preload("res://scripts/view3d/view3d_props.gd")
const StateScript = preload("res://scripts/game_state.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")

const PX := 64.0
const LIFT := 0.012
const GRID_COLOR := Color(0.36, 0.26, 0.16, 0.35)
const TARGET_COLOR := Color(1.0, 0.88, 0.25, 0.85)
const OK_COLOR := Color(0.25, 0.95, 0.50, 0.9)
const BAD_COLOR := Color(1.0, 0.30, 0.30, 0.9)

var _lines: MeshInstance3D
var _fill: MeshInstance3D
var _ghost: Node3D
var _ghost_key := ""
var _sig := ""


func _init() -> void:
	name = "PrepLayout3D"
	_lines = MeshInstance3D.new()
	_lines.mesh = ImmediateMesh.new()
	_lines.material_override = _mat(Color.WHITE, true)
	_lines.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_lines)
	_fill = MeshInstance3D.new()
	_fill.mesh = ImmediateMesh.new()
	_fill.material_override = _mat(Color.WHITE, true)
	_fill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_fill)


static func controller_of(host: Node) -> Object:
	var pw = host.get("_prep_world")
	if pw == null:
		return null
	var ctrl = pw.get("layout_ctrl")
	if ctrl == null or not ctrl.has_method("is_active") or not ctrl.is_active():
		return null
	return ctrl


## Called every frame by the mirror while 3D is shown.
func sync(host: Node) -> void:
	var ctrl := controller_of(host)
	visible = ctrl != null
	if ctrl == null:
		return
	var st = host.state
	var o: Vector2 = host.FLOOR_ORIGIN
	var gw := int(st.grid_w)
	var gh := int(st.grid_h)
	var tc: Vector2i = ctrl.target_cell()
	var held := String(ctrl.get("_held_type"))
	var rot := int(ctrl.get("_held_rot"))
	var fp := Vector2i.ONE
	var ok := true
	if held != "":
		fp = st.footprint(held, rot)
		ok = bool(st.can_place(held, tc.x, tc.y, rot))
	var sig := "%d|%d|%s|%s|%d|%s|%s" % [gw, gh, str(tc), held, rot, str(ok), str(o)]
	if sig == _sig:
		return
	_sig = sig
	var cs := float(StateScript.CELL) / PX
	var o3 := Vector3(o.x / PX, LIFT, o.y / PX)
	_draw_grid(o3, gw, gh, cs, tc, fp, held != "", ok)
	_sync_ghost(host, held, rot, o3 + Vector3((tc.x + fp.x * 0.5) * cs, -LIFT, (tc.y + fp.y * 0.5) * cs), Vector2(fp) * cs, ok)


func _draw_grid(o3: Vector3, gw: int, gh: int, cs: float, tc: Vector2i, fp: Vector2i, holding: bool, ok: bool) -> void:
	var im := _lines.mesh as ImmediateMesh
	im.clear_surfaces()
	im.surface_begin(Mesh.PRIMITIVE_LINES)
	for x in range(gw + 1):
		im.surface_set_color(GRID_COLOR)
		im.surface_add_vertex(o3 + Vector3(x * cs, 0, 0))
		im.surface_add_vertex(o3 + Vector3(x * cs, 0, gh * cs))
	for y in range(gh + 1):
		im.surface_set_color(GRID_COLOR)
		im.surface_add_vertex(o3 + Vector3(0, 0, y * cs))
		im.surface_add_vertex(o3 + Vector3(gw * cs, 0, y * cs))
	var border := (OK_COLOR if ok else BAD_COLOR) if holding else TARGET_COLOR
	var a := o3 + Vector3(tc.x * cs, 0.002, tc.y * cs)
	var size := Vector3(fp.x * cs, 0, fp.y * cs)
	var corners := [a, a + Vector3(size.x, 0, 0), a + size, a + Vector3(0, 0, size.z)]
	for i in 4:
		im.surface_set_color(border)
		im.surface_add_vertex(corners[i])
		im.surface_add_vertex(corners[(i + 1) % 4])
	im.surface_end()
	var fm := _fill.mesh as ImmediateMesh
	fm.clear_surfaces()
	fm.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	var fill := border
	fill.a = 0.28
	for idx in [0, 1, 2, 0, 2, 3]:
		fm.surface_set_color(fill)
		fm.surface_add_vertex(corners[idx])
	fm.surface_end()


func _sync_ghost(host: Node, held: String, rot: int, center: Vector3, footprint: Vector2, ok: bool) -> void:
	var mid := _model_id_for(host, held)
	var k := Vox.k_from_rot(rot)
	var key := "%s|%d|%s" % [mid, k, str(footprint)]
	if key != _ghost_key:
		_ghost_key = key
		if _ghost != null and is_instance_valid(_ghost):
			_ghost.queue_free()
		_ghost = null
		var entry := Props.glb_for(mid) if mid != "" else {}
		if not entry.is_empty():
			_ghost = Props.place_glb(String(entry["glb"]), Vector3.ZERO, footprint, k, float(entry.get("yaw", 0.0)), float(entry.get("height", 1.0)))
		if _ghost != null:
			add_child(_ghost)
	if _ghost == null:
		return
	_ghost.position = center
	_tint(_ghost, OK_COLOR if ok else BAD_COLOR)


## Same id mapping as the 2D ghost (prep_layout_controller._GhostPreviewNode).
static func _model_id_for(host: Node, typ: String) -> String:
	if typ == "":
		return ""
	var w = host.get("_world")
	var g: Node = w.get_node_or_null("PrepLayoutGhost") if w != null else null
	if g != null and g.has_method("_model_id_for"):
		return String(g.call("_model_id_for", typ))
	return typ


func _tint(root: Node, c: Color) -> void:
	var m := _mat(Color(c.r, c.g, c.b, 0.45), false)
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is GeometryInstance3D:
			(n as GeometryInstance3D).material_override = m
			(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for ch in n.get_children():
			stack.append(ch)


static func _mat(c: Color, vertex_color: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c
	m.vertex_color_use_as_albedo = vertex_color
	m.no_depth_test = false
	return m
