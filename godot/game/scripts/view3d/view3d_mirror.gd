extends Node3D
## D 路線 Phase 0：2D 模擬＋3D 呈現（docs/alpha/art-route-d-3d-view.md）。
## 只讀 host._world（2D 權威／複本狀態），自己建 3D 畫面；不寫回任何玩法或網路狀態。
## 被 3D 取代的 2D 畫面節點只設 visibility_layer = 0（不畫；物理與 _process 照跑）。
## 開關：啟動參數 `-- --view3d` 或環境變數 IMDOING_VIEW3D=1 一開始就顯示 3D；開發版（編輯器執行／debug 匯出）
## 不加參數也會掛上，先顯示 2D，按 F9 或 Ctrl＋9 切 2D／3D，選擇保留到下一天。F10 或 Ctrl＋0 換鏡頭預設。

const StateScript = preload("res://scripts/game_state.gd")
const Props = preload("res://scripts/view3d/view3d_props.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const Goods = preload("res://scripts/view3d/view3d_goods.gd")
const Overlays = preload("res://scripts/view3d/view3d_overlays.gd")
const Walls = preload("res://scripts/view3d/view3d_walls.gd")
const Cartons = preload("res://scripts/view3d/view3d_cartons.gd")
const Actors = preload("res://scripts/view3d/view3d_actors.gd")
const XRay = preload("res://scripts/view3d/view3d_xray.gd")
const Layout = preload("res://scripts/view3d/view3d_layout.gd")
const Perf = preload("res://scripts/view3d/view3d_perf.gd")
const Smooth = preload("res://scripts/view3d/view3d_smooth.gd")
const Warmup = preload("res://scripts/view3d/view3d_warmup.gd")

const PX := 64.0 ## 1 格 = 64 px = 1 m
const RESCAN_SEC := 0.25
const WALL_H := 1.5
## South wall is full height and fades per 1 m segment while it hides someone (Jackson 12/5).
const SOUTH_FADE_ALPHA := 0.25
## Billboards lifted more than this above their ground point (head icons, bubbles) cast no shadow.
const SHADOW_MAX_LIFT_PX := 24.0
const SOUTH_FADE_SPEED := 6.0
const WALL_T := 18.0 / PX
const DOOR_W := 90.0 / PX
## 鏡頭預設：[俯角°, 垂直 FOV°]。F10 循環。
const CAMERA_PRESETS := [[55.0, 32.0], [50.0, 28.0], [60.0, 36.0], [45.0, 24.0]]
## 右搖桿上下調俯角（Jackson 12/6）：上推升高、下推調低，限在 PITCH_MIN..PITCH_MAX。
const PITCH_MIN := 35.0
const PITCH_MAX := 75.0
const PITCH_STICK_RATE := 45.0 ## 搖桿推盡時每秒幾度
const PITCH_STICK_DEAD := 0.25
## 3D 鏡頭目標一幀跳超過這個距離（換場景、切 Overview、傳送）就直接到位，不平滑。
const CAMERA_SNAP_PX := 640.0
## 鏡像在所有角色移動之後才跑（物理格記位置、畫面幀先放角色再放鏡頭）；遊戲內最大的是砲台 110。
const LATE_PRIORITY := 1000

## Compatibility renderer: the sun is much stronger than its number suggests; tuned against the 2D floor colour.
const AMBIENT_ENERGY := 0.45
const SUN_ENERGY := 0.1

static var enabled_flag := -1 ## -1 未讀、0 關、1 開
static var camera_preset := 1 ## B 組（Jackson 12/5）
## 右搖桿加在預設俯角上的度數；跨天保留，F10 換預設時歸零。
static var pitch_adjust := 0.0
## F9 的選擇跨天保留：-1 未切過（依 is_enabled()）、0 2D、1 3D。
static var show_pref := -1

var host: Node
var _world: Node2D
var _cam: Camera3D
var _props_root: Node3D
var _sprites_root: Node3D
var _rescan_in := 0.0
## 2D 節點 instance id → 3D 代理
var _sprite_proxies: Dictionary = {}
var _prop_proxies: Dictionary = {}
## shelf body instance id → goods signature (rebuild goods only when stock changes)
var _goods_sig: Dictionary = {}
var _no_glb_logged: Dictionary = {}
## 2D overlay roots (labels, rings, prompts) re-placed over their 3D position each frame.
var _overlay_nodes: Array = []
var _overlays = Overlays.new()
## Front door 2D StoreDoor (shop entrance).
var _door_2d: Node
## Sliding doors: [{"src": 2D StoreDoor (open_t), "leaves": [[mesh, rest position, sign], …]}]
var _doors: Array = []
## 被隱藏的 2D CanvasItem instance id → 原本的 visibility_layer
var _hidden: Dictionary = {}
var _showing_3d := false
var _built := false
## 2D shell nodes (floor, walls, door) replaced by static 3D geometry; re-hidden on F9 back to 3D.
var _shell_2d: Array[Node] = []
## South wall segments: [{x, z, mats: [StandardMaterial3D], alpha}]
var _south_segs: Array[Dictionary] = []
## 2D AnimatedSprite2D id → GLB actor holder (characters with a GLB; others stay billboards).
var _actor_proxies: Dictionary = {}
## Prep layout mode grid / ghost in 3D.
var _layout: Node3D
## Bodies whose own drawing is hidden via self_modulate → original self_modulate.
var _self_mod: Dictionary = {}
## Height used for the south-wall fade reach (GLB walls are taller than the box fallback).
var _wall_h := WALL_H
## 角色位置物理插值（view3d_smooth.gd）與 F11 量測（view3d_perf.gd）。
var _smooth = Smooth.new()
var _perf = Perf.new()
## 3D 鏡頭自己平滑後的注視點（2D px）與它跟的 Camera2D；id 0 = 下一幀直接到位。
var _cam_center := Vector2.ZERO
var _cam_follow_id := 0


## Phase 2: 3D is the default view. `-- --view2d` or IMDOING_VIEW3D=0 keeps the old 2D view;
## headless runs (CI checks, servers) stay 2D unless asked with `-- --view3d` / IMDOING_VIEW3D=1.
static func is_enabled() -> bool:
	if enabled_flag < 0:
		var args := OS.get_cmdline_user_args()
		var env := OS.get_environment("IMDOING_VIEW3D")
		var on := true
		if args.has("--view2d") or env == "0":
			on = false
		elif args.has("--view3d") or env == "1":
			on = true
		elif DisplayServer.get_name() == "headless":
			on = false
		enabled_flag = 1 if on else 0
	return enabled_flag == 1


## Called from host/day_begin.gd after the 2D world and Camera2D exist.
## Attaches when 3D is on (the default); debug builds also attach in 2D so F9 can switch.
static func attach_if_enabled(day_host: Node) -> Node3D:
	if not is_enabled() and not OS.is_debug_build():
		return null
	var m: Node3D = load("res://scripts/view3d/view3d_mirror.gd").new()
	m.name = "View3D"
	day_host.add_child(m)
	m.call("setup", day_host)
	return m


func setup(day_host: Node) -> void:
	host = day_host
	_world = host._world
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = LATE_PRIORITY
	process_physics_priority = LATE_PRIORITY
	print("[view3d] attached — F9 or Ctrl+9 toggles 2D/3D, F10 or Ctrl+0 cycles camera presets, F11, ` or Ctrl+8 shows fps")
	var want := show_pref == 1 if show_pref >= 0 else is_enabled()
	if want:
		_set_showing_3d(true)


## Builds the 3D scene the first time 3D is shown (debug builds that stay in 2D pay nothing).
func _build() -> void:
	_built = true
	_build_environment()
	_build_shell()
	_props_root = Node3D.new()
	_props_root.name = "Props"
	add_child(_props_root)
	_sprites_root = Node3D.new()
	_sprites_root.name = "Sprites"
	add_child(_sprites_root)
	_layout = Layout.new()
	add_child(_layout)
	_cam = Camera3D.new()
	_cam.name = "Camera3D"
	add_child(_cam)
	_rescan()
	_sync_camera()
	## Compile shaders for everything that may appear later, once per run (view3d_warmup.gd).
	var fade_mat: Material = null
	if not _south_segs.is_empty() and not (_south_segs[0]["mats"] as Array).is_empty():
		fade_mat = _south_segs[0]["mats"][0]
	## Look-at point on the floor: camera position along its forward (−basis.z) until y = 0.
	var back := _cam.global_transform.basis.z
	var look := _cam.global_position - back * (_cam.global_position.y / maxf(back.y, 0.1))
	Warmup.start(self, look, fade_mat)


func _exit_tree() -> void:
	_overlays.restore()
	_restore_2d()


func _physics_process(_delta: float) -> void:
	if _showing_3d:
		_smooth.physics_tick()


## Section names shown on the F11 panel, in the order _process runs them.
const PERF_SECTIONS := ["rescan", "sprites", "actors", "wall", "camera", "overlays", "door+layout"]


func _process(delta: float) -> void:
	_poll_dev_keys()
	if _world == null or not is_instance_valid(_world) or not _world.is_inside_tree():
		return
	if not _showing_3d:
		return
	_perf.begin()
	_rescan_in -= delta
	if _rescan_in <= 0.0:
		_rescan_in = RESCAN_SEC
		_rescan()
	_perf.lap("rescan")
	_sync_sprites()
	_perf.lap("sprites")
	_sync_actors()
	_perf.lap("actors")
	_fade_south_wall(delta)
	_perf.lap("wall")
	_tick_pitch_stick(delta)
	_sync_camera()
	_perf.lap("camera")
	_overlays.sync(_overlay_nodes, _cam, get_viewport(), _ground_of, _shift_of)
	_perf.lap("overlays")
	_sync_door()
	_layout.sync(host)
	_perf.lap("door+layout")


## Polled, not _input: gameplay / HUD input handlers mark key events handled before they reach us.
## F9 or Ctrl+9 toggles 2D／3D; F10 or Ctrl+0 cycles camera presets (Ctrl+ works on Mac laptops without fn).
var _dev_keys_down := {}


func _poll_dev_keys() -> void:
	var ctrl := Input.is_key_pressed(KEY_CTRL)
	if _key_edge("toggle", Input.is_physical_key_pressed(KEY_F9) or (ctrl and Input.is_physical_key_pressed(KEY_9))):
		_set_showing_3d(not _showing_3d)
		show_pref = 1 if _showing_3d else 0
		print("[view3d] %s" % ("3D" if _showing_3d else "2D"))
	## ` (backtick, left of 1) also toggles it: Mac keyboards send F11 to the system (Show Desktop).
	if _key_edge("fps", Input.is_physical_key_pressed(KEY_F11) or Input.is_physical_key_pressed(KEY_QUOTELEFT) or (ctrl and Input.is_physical_key_pressed(KEY_8))):
		_toggle_fps()
	if _fps_label != null and _perf.frame(get_process_delta_time()):
		var counts := "proxies: %d sprite · %d actor · %d prop · %d overlay" % [_sprite_proxies.size(), _actor_proxies.size(), _prop_proxies.size(), _overlay_nodes.size()]
		_fps_label.text = _perf.text("3D" if _showing_3d else "2D", PERF_SECTIONS, counts, get_viewport())
	if _key_edge("preset", Input.is_physical_key_pressed(KEY_F10) or (ctrl and Input.is_physical_key_pressed(KEY_0))):
		camera_preset = (camera_preset + 1) % CAMERA_PRESETS.size()
		pitch_adjust = 0.0
		print("[view3d] camera preset %d pitch=%.0f fov=%.0f" % [camera_preset, CAMERA_PRESETS[camera_preset][0], CAMERA_PRESETS[camera_preset][1]])


## Dev frame-rate readout (F11 or Ctrl+8): frame times, 1% low, CPU per View3D section, GPU counts
## (view3d_perf.gd); for measuring on a desktop GPU. Screenshot the panel to compare builds.
var _fps_label: Label


func _toggle_fps() -> void:
	if _fps_label != null:
		_fps_label.get_parent().queue_free()
		_fps_label = null
		_perf.set_active(false)
		return
	var layer := CanvasLayer.new()
	layer.layer = 99
	add_child(layer)
	_fps_label = Label.new()
	_fps_label.position = Vector2(12, 72)
	_fps_label.add_theme_color_override("font_color", Color("fff4c2"))
	_fps_label.add_theme_color_override("font_outline_color", Color("121212"))
	_fps_label.add_theme_constant_override("outline_size", 4)
	layer.add_child(_fps_label)
	_fps_label.text = "…"
	_perf.set_active(true)


func _key_edge(id: String, down: bool) -> bool:
	var was := bool(_dev_keys_down.get(id, false))
	_dev_keys_down[id] = down
	return down and not was


func _set_showing_3d(on: bool) -> void:
	if on and not _built:
		_build()
	_showing_3d = on
	visible = on
	if not _built:
		return
	if on:
		_smooth.clear()
		_cam_follow_id = 0
		_cam.make_current()
		for n in _shell_2d:
			if is_instance_valid(n):
				_hide_tree(n)
		_rescan()
	else:
		_cam.clear_current(false)
		_overlays.restore()
		_restore_2d()


static func _env_f(key: String, fallback: float) -> float:
	var raw := OS.get_environment(key)
	return float(raw) if raw.is_valid_float() else fallback


# --- coordinates -------------------------------------------------------------

static func to3(p: Vector2, h: float = 0.0) -> Vector3:
	return Vector3(p.x / PX, h, p.y / PX)


# --- static scene -------------------------------------------------------------

func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("2b2622")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("ffffff")
	env.ambient_light_energy = _env_f("IMDOING_VIEW3D_AMB", AMBIENT_ENERGY)
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.light_energy = _env_f("IMDOING_VIEW3D_SUN", SUN_ENERGY)
	sun.light_color = Color("fff8ee")
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 40.0
	sun.rotation_degrees = Vector3(-58.0, -28.0, 0.0)
	add_child(sun)


func _build_shell() -> void:
	var o: Vector2 = host.FLOOR_ORIGIN
	var s: Vector2 = host.FLOOR_SIZE
	var o3 := to3(o)
	var w := s.x / PX
	var d := s.y / PX
	## Street / outside ground so the shop does not float in a void.
	var ground := MeshInstance3D.new()
	var gm := PlaneMesh.new()
	gm.size = Vector2(w + 40.0, d + 40.0)
	ground.mesh = gm
	ground.position = o3 + Vector3(w * 0.5, -0.02, d * 0.5)
	ground.material_override = _flat_mat(Color("5a534c"))
	add_child(ground)
	## Floor: one plane, current floor tile cropped to its top face and tiled per cell.
	var floor := MeshInstance3D.new()
	floor.name = "Floor"
	var pm := PlaneMesh.new()
	pm.size = Vector2(w, d)
	floor.mesh = pm
	floor.position = o3 + Vector3(w * 0.5, 0.0, d * 0.5)
	var fmat := StandardMaterial3D.new()
	var ftex := _floor_texture()
	if ftex != null:
		fmat.albedo_texture = ftex
		fmat.uv1_scale = Vector3(w, d, 1.0)
		fmat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	else:
		fmat.albedo_color = Color("e8dcc4")
	fmat.roughness = 1.0
	fmat.metallic_specular = 0.0
	floor.material_override = fmat
	add_child(floor)
	_hide_named("Floor")
	## Walls: GLB modules (box fallback) on the grid edges; north keeps a door gap, south fades.
	var mid := w * 0.5
	var t := WALL_T
	## Prep world: staff door in the west wall and the staff lounge west of the shop.
	var staff := _world.get_node_or_null("StaffDoor") as Node2D
	var lounge := _world.get_node_or_null("LoungeFloor") as Node2D
	if Walls.available():
		## Jackson's wall GLB modules (2026-12-06); the gap matches the door GLB's width.
		var opts := {}
		if staff != null:
			opts["west_gap"] = [to3(staff.global_position).z, DOOR_W * 1.25]
		_south_segs.assign(Walls.build(self, o3, w, d, DOOR_W * 1.25, opts))
		_wall_h = Walls.HEIGHT
		if lounge != null:
			_build_lounge(lounge, o3, d)
	else:
		_build_box_walls(o3, w, d, mid, t)
	## Hide the 2D wall sprites / door / south wall layer.
	_hide_2d_shell(o3, mid, t)
	if staff != null:
		_shell_2d.append(staff)
		_hide_tree(staff)
		var sd := Props.place_glb(Props.DOOR_GLB, to3(staff.global_position), Vector2(DOOR_W * 1.25, t * 2.0), 1, Props.DOOR_YAW)
		if sd != null:
			sd.name = "StaffDoor"
			add_child(sd)
			_doors.append({"src": staff, "leaves": _door_leaves_of(sd)})


## Prep staff lounge: floor plane + its own walls; the east side joins the shop's west wall.
func _build_lounge(lounge: Node2D, shop_o3: Vector3, shop_d: float) -> void:
	var lo := to3(lounge.get("_origin") as Vector2)
	var ls: Vector2 = (lounge.get("_size") as Vector2) / PX
	var f := MeshInstance3D.new()
	f.name = "LoungeFloor"
	var pm := PlaneMesh.new()
	pm.size = ls
	f.mesh = pm
	f.position = lo + Vector3(ls.x * 0.5, 0.0, ls.y * 0.5)
	var shop_floor := get_node_or_null("Floor") as MeshInstance3D
	var mat: StandardMaterial3D = (shop_floor.material_override as StandardMaterial3D).duplicate() if shop_floor != null else _flat_mat(Color("e8dcc4"))
	mat.uv1_scale = Vector3(ls.x, ls.y, 1.0)
	mat.albedo_color = Color(0.92, 0.90, 0.86)
	f.material_override = mat
	add_child(f)
	_shell_2d.append(lounge)
	_hide_tree(lounge)
	var segs := Walls.build(self, lo, ls.x, ls.y, 0.0, {"north_gap": 0.0, "east_skip": [shop_o3.z, shop_o3.z + shop_d]})
	for seg in segs:
		_south_segs.append(seg)


func _build_box_walls(o3: Vector3, w: float, d: float, mid: float, t: float) -> void:
	var wall_mat := _flat_mat(Color("efe4d2"))
	var trim_mat := _flat_mat(Color("8c6f55"))
	_wall_run(Vector3(o3.x, 0, o3.z - t * 0.5), Vector3(o3.x + mid - DOOR_W * 0.5, 0, o3.z - t * 0.5), WALL_H, wall_mat, trim_mat)
	_wall_run(Vector3(o3.x + mid + DOOR_W * 0.5, 0, o3.z - t * 0.5), Vector3(o3.x + w, 0, o3.z - t * 0.5), WALL_H, wall_mat, trim_mat)
	_wall_run(Vector3(o3.x - t * 0.5, 0, o3.z - t), Vector3(o3.x - t * 0.5, 0, o3.z + d + t), WALL_H, wall_mat, trim_mat)
	_wall_run(Vector3(o3.x + w + t * 0.5, 0, o3.z - t), Vector3(o3.x + w + t * 0.5, 0, o3.z + d + t), WALL_H, wall_mat, trim_mat)
	var south := _wall_run(Vector3(o3.x, 0, o3.z + d + t * 0.5), Vector3(o3.x + w, 0, o3.z + d + t * 0.5), WALL_H, wall_mat, trim_mat, true)
	for seg in south:
		_south_segs.append({"x": seg[0].position.x, "z": seg[0].position.z, "mats": [seg[0].material_override, seg[1].material_override], "alpha": 1.0})


func _hide_2d_shell(o3: Vector3, mid: float, t: float) -> void:
	for c in _world.get_children():
		if (c is Sprite2D and String(c.get_meta("vox_id", "")).begins_with("wall")) or c.name == "SouthWalls" or c.name == "StoreDoor":
			_shell_2d.append(c)
			_hide_tree(c)
		if c.name == "StoreDoor":
			_door_2d = c
	## Door GLB in the gap.
	var door := Props.place_glb(Props.DOOR_GLB, Vector3(o3.x + mid, 0, o3.z - t * 0.5), Vector2(DOOR_W * 1.25, t * 2.0), 0, Props.DOOR_YAW)
	if door != null:
		door.name = "Door"
		add_child(door)
		if _door_2d != null:
			_doors.append({"src": _door_2d, "leaves": _door_leaves_of(door)})


## [[leaf, rest position, slide sign], …] — leaves slide in their own model space, so any yaw works.
func _door_leaves_of(root: Node) -> Array:
	var out: Array = []
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is Node3D:
			for prefix in Props.DOOR_LEAF_PREFIX.keys():
				if String(n.name).begins_with(prefix):
					out.append([n, (n as Node3D).position, float(Props.DOOR_LEAF_PREFIX[prefix])])
		for c in n.get_children():
			stack.append(c)
	return out


func _sync_door() -> void:
	for door in _doors:
		var src: Node = door["src"]
		if src == null or not is_instance_valid(src):
			continue
		var t := clampf(float(src.get("open_t")), 0.0, 1.0)
		for leaf in door["leaves"]:
			var n := leaf[0] as Node3D
			if is_instance_valid(n):
				n.position = (leaf[1] as Vector3) + Vector3(float(leaf[2]) * t * Props.DOOR_SLIDE, 0.0, 0.0)


## Returns [[segment, cap], …]. `own_mats` gives every segment its own materials (for fading).
func _wall_run(a: Vector3, b: Vector3, h: float, mat: Material, trim: Material, own_mats: bool = false) -> Array:
	var out := []
	var delta := b - a
	var length := delta.length()
	if length < 0.05:
		return out
	var along_x := absf(delta.x) > absf(delta.z)
	var count := maxi(1, int(round(length)))
	var each := length / float(count)
	var dir := delta / length
	var bm := BoxMesh.new()
	bm.size = Vector3(each if along_x else WALL_T, h, WALL_T if along_x else each)
	var cap := BoxMesh.new()
	cap.size = Vector3((each if along_x else WALL_T) + 0.02, 0.06, (WALL_T if along_x else each) + 0.02)
	for i in count:
		var p := a + dir * (each * (float(i) + 0.5))
		var seg := MeshInstance3D.new()
		seg.mesh = bm
		seg.material_override = mat.duplicate() if own_mats else mat
		seg.position = p + Vector3(0, h * 0.5, 0)
		add_child(seg)
		var top := MeshInstance3D.new()
		top.mesh = cap
		top.material_override = trim.duplicate() if own_mats else trim
		top.position = p + Vector3(0, h + 0.03, 0)
		add_child(top)
		out.append([seg, top])
	return out


## Fade each south wall segment while an actor stands in the strip it hides from the camera.
func _fade_south_wall(delta: float) -> void:
	if _south_segs.is_empty():
		return
	var pitch := deg_to_rad(pitch_deg())
	## Floor depth hidden behind a WALL_H wall, plus a body height of margin.
	var reach := (_wall_h + 1.2) / maxf(tan(pitch), 0.2)
	var feet: Array[Vector3] = []
	for id in _sprite_proxies.keys() + _actor_proxies.keys():
		var src := instance_from_id(id) as Node2D
		if src == null or not is_instance_valid(src):
			continue
		var body := src.get_parent()
		while body != null and body != _world and not (body is CharacterBody2D):
			body = body.get_parent()
		if body is CharacterBody2D:
			feet.append(to3((body as Node2D).global_position))
	for seg in _south_segs:
		var hide := false
		for f in feet:
			if absf(f.x - float(seg["x"])) < 0.9 and f.z < float(seg["z"]) and f.z > float(seg["z"]) - reach:
				hide = true
				break
		var target := SOUTH_FADE_ALPHA if hide else 1.0
		var a := move_toward(float(seg["alpha"]), target, delta * SOUTH_FADE_SPEED)
		if is_equal_approx(a, float(seg["alpha"])):
			continue
		seg["alpha"] = a
		for m in seg["mats"]:
			var sm := m as StandardMaterial3D
			sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA if a < 0.99 else BaseMaterial3D.TRANSPARENCY_DISABLED
			sm.albedo_color.a = a


func _floor_texture() -> Texture2D:
	var id := "floor_tile"
	for c in _world.get_children():
		if c.name == "Floor" and c.get("_tex") != null:
			var tex: Texture2D = c.get("_tex")
			var ax := float(c.get("_tile_ax"))
			var ay := float(c.get("_tile_ay"))
			return _crop_tile(tex, ax, ay)
	var t := Vox.texture(id, 0)
	if t == null:
		return null
	var info := Vox.anchor_info(id, 0)
	return _crop_tile(t, float(info.get("ax", 32.0)), float(info.get("ay", 36.0)))


func _crop_tile(tex: Texture2D, ax: float, ay: float) -> Texture2D:
	var img := tex.get_image()
	if img == null:
		return tex
	if img.is_compressed():
		img.decompress()
	var r := Rect2i(int(ax - PX * 0.5), int(ay - PX * 0.5), int(PX), int(PX))
	r = r.intersection(Rect2i(Vector2i.ZERO, img.get_size()))
	if r.size.x < 8 or r.size.y < 8:
		return tex
	var sub := img.get_region(r)
	sub.generate_mipmaps()
	return ImageTexture.create_from_image(sub)


func _flat_mat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 1.0
	m.metallic_specular = 0.1
	return m


# --- 2D visibility bookkeeping ------------------------------------------------

func _hide_named(n: String) -> void:
	var node := _world.get_node_or_null(n)
	if node != null:
		_shell_2d.append(node)
		_hide_tree(node)


func _hide_tree(n: Node) -> void:
	if n is CanvasItem:
		_hide_item(n as CanvasItem)
	for c in n.get_children():
		_hide_tree(c)


func _hide_item(ci: CanvasItem) -> void:
	var id := ci.get_instance_id()
	if _hidden.has(id):
		if ci.visibility_layer != 0:
			ci.visibility_layer = 0
		return
	_hidden[id] = ci.visibility_layer
	ci.visibility_layer = 0


func _restore_2d() -> void:
	for id in _self_mod.keys():
		var b := instance_from_id(id) as CanvasItem
		if b != null and is_instance_valid(b):
			b.self_modulate = _self_mod[id]
	_self_mod.clear()
	for id in _hidden.keys():
		var ci := instance_from_id(id) as CanvasItem
		if ci != null and is_instance_valid(ci):
			ci.visibility_layer = int(_hidden[id])
	_hidden.clear()


# --- dynamic mirroring ----------------------------------------------------------

func _rescan() -> void:
	if _world == null or not is_instance_valid(_world):
		return
	var seen: Dictionary = {}
	var shell: Dictionary = {}
	for n in _shell_2d:
		if is_instance_valid(n):
			shell[n.get_instance_id()] = true
	_overlay_nodes.clear()
	## [node, inside a GLB prop]
	var stack: Array = [[_world, false]]
	while not stack.is_empty():
		var top: Array = stack.pop_back()
		var n: Node = top[0]
		var in_prop: bool = top[1]
		if n is CanvasItem and not (n as CanvasItem).visible:
			continue
		if shell.has(n.get_instance_id()):
			continue
		if n.name == "PrepLayoutGrid" or n.name == "PrepLayoutGhost":
			_hide_tree(n) ## drawn in 3D by view3d_layout.gd
			continue
		if not in_prop and n is StaticBody2D and n.get_node_or_null("Body") is Sprite2D:
			in_prop = _try_prop(n as StaticBody2D, seen)
		elif n is StaticBody2D and n.get("shape") is String and n.get("color") is Color:
			_try_placeholder(n as StaticBody2D, seen)
		if n is Sprite2D or n is AnimatedSprite2D:
			var ci := n as Node2D
			if in_prop:
				_hide_item(ci) ## drawn by the GLB (body, layered goods, occluders)
			else:
				seen[ci.get_instance_id()] = true
				var sid := ci.get_instance_id()
				if not _sprite_proxies.has(sid) and not _actor_proxies.has(sid):
					if Actors.has_glb(ci):
						_actor_proxies[sid] = Actors.make(ci as AnimatedSprite2D, _sprites_root)
					else:
						_sprite_proxies[sid] = _make_sprite_proxy(ci)
						if ci is AnimatedSprite2D and ci.get_parent() is CharacterBody2D:
							XRay.add_sprite_ghost(_sprite_proxies[sid])
				_hide_item(ci)
		elif n != _world and n is CanvasItem and not (n is CollisionObject2D) and not _is_logic_node(n) and not _has_body_child(n) and not _has_sprite_below(n):
			## Labels, rings, prompts: keep them 2D but follow the 3D position.
			_overlay_nodes.append(n)
			continue
		for c in n.get_children():
			stack.append([c, in_prop])
	## Drop proxies whose 2D node is gone or hidden.
	for id in _sprite_proxies.keys():
		if not seen.has(id):
			var p: Node = _sprite_proxies[id]
			if is_instance_valid(p):
				p.queue_free()
			_sprite_proxies.erase(id)
	for id in _actor_proxies.keys():
		if not seen.has(id):
			var pa: Node = _actor_proxies[id]
			if is_instance_valid(pa):
				pa.queue_free()
			_actor_proxies.erase(id)
	for id in _goods_sig.keys():
		if not seen.has(id):
			_goods_sig.erase(id)
	for id in _prop_proxies.keys():
		if not seen.has(id):
			var p2: Node = _prop_proxies[id]
			if is_instance_valid(p2):
				p2.queue_free()
			_prop_proxies.erase(id)


## Prep lounge props (computer, gacha, …) are drawn as flat 2D shapes: stand in a coloured
## box / cylinder of the same footprint until they get GLBs. Their labels stay overlays.
func _try_placeholder(body: StaticBody2D, seen: Dictionary) -> void:
	var id := body.get_instance_id()
	seen[id] = true
	## self_modulate hides only the body's own _draw (visibility_layer would hide the label child too).
	if not _self_mod.has(id):
		_self_mod[id] = body.self_modulate
	body.self_modulate = Color(1, 1, 1, 0)
	if not _prop_proxies.has(id):
		var mi := MeshInstance3D.new()
		var round := String(body.get("shape")) in ["orb", "plant", "gacha"]
		if round:
			var cm := CylinderMesh.new()
			cm.top_radius = 0.34
			cm.bottom_radius = 0.34
			cm.height = 0.7
			mi.mesh = cm
		else:
			var bm := BoxMesh.new()
			bm.size = Vector3(0.69, 0.9, 0.69)
			mi.mesh = bm
		mi.material_override = _flat_mat(body.get("color") as Color)
		var h := Node3D.new()
		h.add_child(mi)
		mi.position.y = (mi.mesh.get_aabb().size.y) * 0.5
		_props_root.add_child(h)
		_prop_proxies[id] = h
	(_prop_proxies[id] as Node3D).position = to3(body.global_position)


## Furniture with a GLB: replace the whole 2D subtree with the model. Returns true when handled.
func _try_prop(body: StaticBody2D, seen: Dictionary) -> bool:
	var spr := body.get_node("Body") as Sprite2D
	var vox_id := String(spr.get_meta("vox_id", ""))
	var entry := Props.glb_for(vox_id)
	if entry.is_empty():
		if OS.is_debug_build() and not _no_glb_logged.has(vox_id):
			_no_glb_logged[vox_id] = true
			print("[view3d] no GLB for '%s' — billboard fallback" % vox_id)
		return false
	var id := body.get_instance_id()
	seen[id] = true
	if not _prop_proxies.has(id):
		var size := Vector2(PX, PX)
		for c in body.get_children():
			if c is CollisionShape2D and (c as CollisionShape2D).shape is RectangleShape2D:
				size = ((c as CollisionShape2D).shape as RectangleShape2D).size
		var k := int(spr.get_meta("vox_k", 0))
		var model := Props.place_glb(String(entry["glb"]), to3(body.global_position), size / PX, k, float(entry.get("yaw", 0.0)), float(entry.get("height", 1.0)))
		if model == null:
			_prop_proxies[id] = null
			return false
		_props_root.add_child(model)
		_prop_proxies[id] = model
	elif _prop_proxies[id] == null:
		return false
	else:
		(_prop_proxies[id] as Node3D).position = to3(body.global_position)
	if entry.has("boards") and body.get("sku") != null:
		_sync_goods(body, _prop_proxies[id] as Node3D, entry, int(spr.get_meta("vox_k", 0)))
	elif body.has_node("LayeredRestock"):
		_sync_cartons(body, _prop_proxies[id] as Node3D, int(spr.get_meta("vox_k", 0)))
	return true


## Rebuild the restock rack's 3D cartons when the 2D rack shows a different count.
func _sync_cartons(body: Node, holder: Node3D, k: int) -> void:
	var id := body.get_instance_id()
	var sig := Cartons.signature(body, k)
	if String(_goods_sig.get(id, "")) == sig:
		return
	_goods_sig[id] = sig
	var pivot := holder.get_node_or_null("Pivot") as Node3D
	if pivot == null or pivot.get_child_count() == 0:
		return
	var root := pivot.get_node_or_null("Cartons") as Node3D
	if root == null:
		root = Node3D.new()
		root.name = "Cartons"
		pivot.add_child(root)
	Cartons.rebuild(root, body, (pivot.get_child(0) as Node3D).scale)


## Rebuild the shelf's 3D goods when its stock changes.
func _sync_goods(body: Node, holder: Node3D, entry: Dictionary, k: int) -> void:
	var id := body.get_instance_id()
	var sig := Goods.signature(body, k)
	if String(_goods_sig.get(id, "")) == sig:
		return
	_goods_sig[id] = sig
	var pivot := holder.get_node_or_null("Pivot") as Node3D
	if pivot == null or pivot.get_child_count() == 0:
		return
	var root := pivot.get_node_or_null("Goods") as Node3D
	if root == null:
		root = Node3D.new()
		root.name = "Goods"
		pivot.add_child(root)
	var sc := (pivot.get_child(0) as Node3D).scale
	var boards_m: Array = []
	var boards_flat: Array = []
	for h in entry["boards"]:
		boards_m.append(float(h) * sc.y)
		boards_flat.append(float(h) * sc.x)
	Goods.rebuild(root, body, String(entry.get("model_base", "")), boards_m, float(entry.get("goods_ratio", 0.0)), boards_flat)


## Containers of sprites (LayeredShelf, LayeredRestock, actor visual groups) are walked, not treated as
## overlays: their sprites must be mirrored or hidden, never left drawn in 2D.
func _has_sprite_below(n: Node) -> bool:
	for c in n.get_children():
		if c is Sprite2D or c is AnimatedSprite2D or _has_sprite_below(c):
			return true
	return false


func _has_body_child(n: Node) -> bool:
	for c in n.get_children():
		if c is CollisionObject2D:
			return true
	return false


func _make_sprite_proxy(src: Node2D) -> Sprite3D:
	var s := Sprite3D.new()
	s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	s.shaded = false
	s.double_sided = true
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	s.centered = true
	_sprites_root.add_child(s)
	return s


func _sync_sprites() -> void:
	var cam_back := _cam.global_transform.basis.z
	for id in _sprite_proxies.keys():
		var src := instance_from_id(id) as Node2D
		var s: Sprite3D = _sprite_proxies[id]
		if src == null or not is_instance_valid(src) or not is_instance_valid(s):
			continue
		_copy_sprite(src, s, cam_back)
		XRay.sync_sprite_ghost(s)


func _sync_actors() -> void:
	var dt := get_process_delta_time()
	for id in _actor_proxies.keys():
		var a := instance_from_id(id) as AnimatedSprite2D
		var h: Node3D = _actor_proxies[id]
		if a == null or not is_instance_valid(a) or not is_instance_valid(h):
			continue
		if Actors.model_id_of(a) != String(h.get_meta("model_id", "")):
			## Skin changed: rebuild on the next rescan (GLB or billboard).
			h.queue_free()
			_actor_proxies.erase(id)
			continue
		Actors.sync(h, a, to3(_ground_of(a)), dt)


func _copy_sprite(src: Node2D, s: Sprite3D, cam_back: Vector3) -> void:
	var tex: Texture2D = null
	var offset := Vector2.ZERO
	var centered := false
	var flip_h := false
	var region := Rect2()
	var use_region := false
	var hf := 1
	var vf := 1
	var fr := 0
	if src is AnimatedSprite2D:
		var a := src as AnimatedSprite2D
		if a.sprite_frames != null and a.sprite_frames.has_animation(a.animation):
			var fc := a.sprite_frames.get_frame_count(a.animation)
			if fc > 0:
				tex = a.sprite_frames.get_frame_texture(a.animation, clampi(a.frame, 0, fc - 1))
		offset = a.offset
		centered = a.centered
		flip_h = a.flip_h
	else:
		var sp := src as Sprite2D
		tex = sp.texture
		offset = sp.offset
		centered = sp.centered
		flip_h = sp.flip_h
		use_region = sp.region_enabled
		region = sp.region_rect
		hf = sp.hframes
		vf = sp.vframes
		fr = sp.frame
	if tex == null:
		s.visible = false
		return
	s.visible = true
	if s.texture != tex:
		s.texture = tex
	s.region_enabled = use_region
	if use_region:
		s.region_rect = region
	s.hframes = hf
	s.vframes = vf
	s.frame = clampi(fr, 0, hf * vf - 1)
	s.flip_h = flip_h
	## Frame size in texels.
	var fsize := region.size if use_region else tex.get_size() / Vector2(hf, vf)
	## Centre of the drawn rect in the sprite's local px (2D: +y down).
	var local_c := offset + (Vector2.ZERO if centered else fsize * 0.5)
	var gscale := src.global_transform.get_scale()
	## Ground point: nearest physics body (actor / fixture), else the sprite's own origin.
	var ground := _ground_of(src)
	## Interpolated between physics ticks (view3d_smooth.gd): the sprite rides along with its body.
	var origin := src.global_position + _shift_of(src)
	## Oblique contract v = y − z: px above the ground point = height.
	var lift_px := ground.y - origin.y
	var flat := _effective_z(src) < 0
	s.pixel_size = absf(gscale.y) / PX
	s.modulate = _global_modulate(src)
	if flat:
		## Floor decal (dirt, puddles, markers): lie on the floor, no billboard.
		s.billboard = BaseMaterial3D.BILLBOARD_DISABLED
		s.axis = Vector3.AXIS_Y
		s.rotation = Vector3.ZERO
		s.offset = Vector2(local_c.x, -local_c.y)
		s.scale = Vector3(absf(gscale.x) / absf(gscale.y), 1.0, 1.0)
		s.position = to3(origin, 0.01)
		## AXIS_Y maps texture +y to -Z, which matches 2D +y → +Z after the offset flip.
		return
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	## Icons and bubbles above heads cast no shadow (Jackson 12/6); bodies on the floor do.
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if lift_px > SHADOW_MAX_LIFT_PX else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	s.axis = Vector3.AXIS_Z
	s.offset = Vector2(local_c.x, -local_c.y)
	s.scale = Vector3(absf(gscale.x) / absf(gscale.y), 1.0, 1.0)
	var p := to3(Vector2(origin.x, ground.y), lift_px / PX)
	## Small nudge toward the camera by draw order so stacked parts (carried boxes, bubbles) do not z-fight.
	p += cam_back * (0.004 * float(_effective_z(src) + src.get_index() % 8))
	s.position = p


## Node2D types that carry game logic, not visuals: never moved as overlays (moving a
## customer's CollisionShape2D left its collider ~700 px away, so guests wedged at the door).
static func _is_logic_node(n: Node) -> bool:
	return n is CollisionShape2D or n is CollisionPolygon2D or n is Camera2D or n is RayCast2D \
		or n is ShapeCast2D or n is Marker2D or n is RemoteTransform2D or n is AudioListener2D \
		or n is AudioStreamPlayer2D or n is VisibleOnScreenNotifier2D or n is Path2D \
		or n is PathFollow2D or n is NavigationObstacle2D or n is NavigationRegion2D \
		or n is NavigationLink2D or n is Skeleton2D or n is Joint2D


## Nearest physics body above `n` (actor / fixture), or null.
func _body_of(n: Node) -> Node2D:
	var cur := n.get_parent()
	while cur != null and cur != _world:
		if cur is CollisionObject2D:
			return cur as Node2D
		cur = cur.get_parent()
	return null


## Floor point of `n` for this rendered frame; moving characters are interpolated between physics ticks.
func _ground_of(n: Node) -> Vector2:
	var body := _body_of(n)
	if body is CharacterBody2D:
		return _smooth.pos(body)
	if body != null:
		return body.global_position
	if n is CanvasItem:
		return (n as CanvasItem).get_global_transform().origin
	return Vector2.ZERO


## Drawn minus real position of the character `n` rides on (zero for fixtures and loose nodes).
func _shift_of(n: Node) -> Vector2:
	var body := _body_of(n)
	if body is CharacterBody2D:
		return _smooth.shift(body)
	return Vector2.ZERO


func _effective_z(n: Node) -> int:
	var z := 0
	var cur: Node = n
	while cur != null and cur is CanvasItem:
		if cur is Node2D:
			var nd := cur as Node2D
			z += nd.z_index
			if not nd.z_as_relative:
				break
		cur = cur.get_parent()
	return z


func _global_modulate(n: Node) -> Color:
	var c := Color.WHITE
	if n is CanvasItem:
		c = (n as CanvasItem).self_modulate
	var cur: Node = n
	while cur != null and cur is CanvasItem:
		c *= (cur as CanvasItem).modulate
		cur = cur.get_parent()
	return c


# --- camera -------------------------------------------------------------------

## Preset pitch plus the right-stick adjustment, clamped.
static func pitch_deg() -> float:
	return clampf(float(CAMERA_PRESETS[camera_preset][0]) + pitch_adjust, PITCH_MIN, PITCH_MAX)


## Right stick up raises the view, down lowers it. Skipped while the right stick
## belongs to something else: pause, Prep pages, the skill wheel.
func _tick_pitch_stick(delta: float) -> void:
	if get_tree().paused or _right_stick_busy():
		return
	var y := Controls.right_stick_vector().y
	if absf(y) < PITCH_STICK_DEAD:
		return
	var amount := (absf(y) - PITCH_STICK_DEAD) / (1.0 - PITCH_STICK_DEAD)
	var base := float(CAMERA_PRESETS[camera_preset][0])
	## Stick up is negative y.
	pitch_adjust -= signf(y) * amount * PITCH_STICK_RATE * delta
	pitch_adjust = clampf(base + pitch_adjust, PITCH_MIN, PITCH_MAX) - base


func _right_stick_busy() -> bool:
	var pw = host.get("_prep_world")
	if pw != null and is_instance_valid(pw) and pw.has_method("is_modal_open") and pw.is_modal_open():
		return true
	var players = host.get("_players")
	if players is Array:
		for p in players:
			if is_instance_valid(p) and bool(p.get("skill_menu_open")):
				return true
	return false


func _sync_camera() -> void:
	var cam2 := get_viewport().get_camera_2d()
	var center := Vector2.ZERO
	var zoom := 1.0
	if cam2 != null:
		center = _camera_center(cam2)
		zoom = maxf(cam2.zoom.y, 0.05)
	else:
		center = host.FLOOR_ORIGIN + host.FLOOR_SIZE * 0.5
	var view_h := get_viewport().get_visible_rect().size.y / zoom / PX
	var preset: Array = CAMERA_PRESETS[camera_preset]
	var pitch := deg_to_rad(pitch_deg())
	_cam.fov = float(preset[1])
	## Same floor width in frame as the 2D camera at the look-at point.
	var dist := view_h / (2.0 * tan(deg_to_rad(_cam.fov) * 0.5))
	var target := to3(center)
	var eye := target + Vector3(0.0, sin(pitch), cos(pitch)) * dist
	_cam.global_position = eye
	_cam.look_at(target, Vector3.UP)


## Where the 3D camera looks (2D px). Not Camera2D's own smoothed centre: that chases a target which
## jumps once per physics tick, so camera and player moved on different beats and jittered against
## each other. Here the target is the interpolated player (when the camera rides on a character) and
## the smoothing is frame-rate independent, with the same speed as the 2D camera.
func _camera_center(cam2: Camera2D) -> Vector2:
	var target := cam2.get_target_position()
	var parent := cam2.get_parent()
	if not cam2.top_level and parent is CharacterBody2D:
		target += _smooth.shift(parent as Node2D)
	var id := cam2.get_instance_id()
	if id != _cam_follow_id or not cam2.position_smoothing_enabled or target.distance_to(_cam_center) > CAMERA_SNAP_PX:
		_cam_center = target
		_cam_follow_id = id
	else:
		var k := 1.0 - exp(-cam2.position_smoothing_speed * get_process_delta_time())
		_cam_center = _cam_center.lerp(target, k)
	## offset = screen shake; Camera2D also adds it after smoothing.
	return _cam_center + cam2.offset
