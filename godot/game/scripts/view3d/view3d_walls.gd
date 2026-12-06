extends RefCounted
## Route D: shop walls from Jackson's GLB modules (straight + corner), same scale as the door GLB.
##
## wall_straight.glb: 2.2 m long (X −1.1..1.1), panelled face toward +Z, back at −Z, 2.56 m high.
## wall_corner.glb: L shape, inner corner at the origin, arms along +X and +Z (inside = +X/+Z quadrant).
## Rot Y by yaw maps the inside to the shop: N wall 0°, S 180°, W 90°, E −90°; corners NW 0°, NE −90°, SW 90°, SE 180°.

const Props = preload("res://scripts/view3d/view3d_props.gd")

const STRAIGHT_GLB := "res://art/glb3d/wall_straight.glb"
const CORNER_GLB := "res://art/glb3d/wall_corner.glb"
## Uniform model scale shared with the door GLB (door 3.2 m wide fitted to ~1.76 m).
const SCALE := 0.55
const STRAIGHT_LEN := 2.2
const STRAIGHT_FACE_Z := 0.15
const CORNER_ARM := 1.645
const HEIGHT := 2.557 * SCALE
## The two GLBs were modelled apart: the corner is lower (2.455 vs 2.557), thinner (0.26 vs
## 0.339 behind the face) and its face sits on its origin, the straight face 0.02 inside the
## module's front. Fitted in code (Jackson 12/6: no GLB change): stretch the corner to the
## straight wall's height and thickness, and push it out so both faces share one plane.
const CORNER_Y := 2.557 / 2.455
const CORNER_XZ := 0.339 / 0.26
const STRAIGHT_PANEL_Z := 0.13


static func available() -> bool:
	return Props.load_scene(STRAIGHT_GLB) != null and Props.load_scene(CORNER_GLB) != null


## Builds the walls around a floor rect (o3 = north-west floor corner, w × d metres).
## `opts` (all optional):
##   north_gap: width of a centred door gap in the north wall (default door_w).
##   west_gap: [centre z, width] — a door gap in the west wall (prep staff door).
##   east_skip: [z_from, z_to] — leave this part of the east wall out (a room joins there).
## Returns the south-side pieces as fade segments: [{"x", "z", "mats": [StandardMaterial3D], "alpha"}].
static func build(parent: Node3D, o3: Vector3, w: float, d: float, door_w: float, opts: Dictionary = {}) -> Array:
	var south: Array = []
	var out := (STRAIGHT_FACE_Z - STRAIGHT_PANEL_Z) * SCALE
	## Where the corner's arms end along the floor edge (the corner sits `out` outside it).
	var arm := CORNER_ARM * CORNER_XZ * SCALE - out
	var x0 := o3.x
	var x1 := o3.x + w
	var z0 := o3.z
	var z1 := o3.z + d
	var mid := x0 + w * 0.5
	var gap := float(opts.get("north_gap", door_w))
	## Corners.
	_corner(parent, Vector3(x0 - out, 0, z0 - out), 0.0)
	_corner(parent, Vector3(x1 + out, 0, z0 - out), -90.0)
	south.append(_seg(_corner(parent, Vector3(x0 - out, 0, z1 + out), 90.0)))
	south.append(_seg(_corner(parent, Vector3(x1 + out, 0, z1 + out), 180.0)))
	## North (door gap).
	if gap > 0.0:
		_run(parent, x0 + arm, mid - gap * 0.5, z0, true, 0.0)
		_run(parent, mid + gap * 0.5, x1 - arm, z0, true, 0.0)
	else:
		_run(parent, x0 + arm, x1 - arm, z0, true, 0.0)
	## West (optional gap).
	var wg: Array = opts.get("west_gap", [])
	if wg.size() == 2:
		_run(parent, z0 + arm, float(wg[0]) - float(wg[1]) * 0.5, x0, false, 90.0)
		_run(parent, float(wg[0]) + float(wg[1]) * 0.5, z1 - arm, x0, false, 90.0)
	else:
		_run(parent, z0 + arm, z1 - arm, x0, false, 90.0)
	## East (optional skipped span).
	var es: Array = opts.get("east_skip", [])
	if es.size() == 2:
		_run(parent, z0 + arm, maxf(z0 + arm, float(es[0])), x1, false, -90.0)
		_run(parent, minf(z1 - arm, float(es[1])), z1 - arm, x1, false, -90.0)
	else:
		_run(parent, z0 + arm, z1 - arm, x1, false, -90.0)
	## South: every module fades on its own.
	for m in _run(parent, x0 + arm, x1 - arm, z1, true, 180.0):
		south.append(_seg(m))
	return south


## Modules along one edge between a and b (x for north/south, z for west/east); `edge` is the
## floor line the panelled face sits on. Each module is stretched a little to fill the run exactly.
static func _run(parent: Node3D, a: float, b: float, edge: float, along_x: bool, yaw: float) -> Array:
	var out: Array = []
	var length := b - a
	if length < 0.05:
		return out
	var native := STRAIGHT_LEN * SCALE
	var count := maxi(1, int(round(length / native)))
	var each := length / float(count)
	var inward := Vector3(sin(deg_to_rad(yaw)), 0, cos(deg_to_rad(yaw)))
	for i in count:
		var c := a + each * (float(i) + 0.5)
		var p := Vector3(c, 0, edge) if along_x else Vector3(edge, 0, c)
		p -= inward * STRAIGHT_FACE_Z * SCALE
		var m := _instance(parent, STRAIGHT_GLB, p, yaw)
		if m != null:
			m.scale = Vector3(each / STRAIGHT_LEN, SCALE, SCALE)
			out.append(m)
	return out


static func _corner(parent: Node3D, p: Vector3, yaw: float) -> Node3D:
	var m := _instance(parent, CORNER_GLB, p, yaw)
	if m != null:
		m.scale = Vector3(CORNER_XZ, CORNER_Y, CORNER_XZ) * SCALE
	return m


static func _instance(parent: Node3D, path: String, p: Vector3, yaw: float) -> Node3D:
	var ps := Props.load_scene(path)
	if ps == null:
		return null
	var m := ps.instantiate() as Node3D
	m.position = p
	m.rotation_degrees = Vector3(0, yaw, 0)
	parent.add_child(m)
	return m


## Gives the piece its own fade-able materials and returns its fade record.
static func _seg(m: Node3D) -> Dictionary:
	var mats: Array = []
	if m != null:
		var stack: Array[Node] = [m]
		while not stack.is_empty():
			var n: Node = stack.pop_back()
			if n is MeshInstance3D:
				var mi := n as MeshInstance3D
				for s in mi.mesh.get_surface_count():
					var src := mi.get_active_material(s)
					var sm: StandardMaterial3D = src.duplicate() if src is StandardMaterial3D else StandardMaterial3D.new()
					mi.set_surface_override_material(s, sm)
					mats.append(sm)
			for c in n.get_children():
				stack.append(c)
	var pos := m.global_position if m != null and m.is_inside_tree() else Vector3.ZERO
	return {"x": pos.x, "z": pos.z, "mats": mats, "alpha": 1.0}
