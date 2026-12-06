extends RefCounted
## D 路線 Phase 2：有 GLB 的角色在 3D 畫面用即時骨架模型；沒有的照舊用 16 向看板（Jackson 2026-12-06）。
## 只讀 2D 角色精靈的 meta（vox_anim_id／vox_anim_name／vox_anim_facing），不改玩法。
## 加新角色：在 GLB_BY_MODEL 加一行（GLB 要有骨架與內建動畫），其餘自動。

## model id → { glb, height（米，站姿）, clips：遊戲動作 → [片段, 速度, 循環] }。
## 對應沿用 tools/glbkit/skinned.py（player_glb 的 10 段 human_0000xx）；沒有片段的動作（清潔、收銀、
## 施法、補貨、送貨、搬運手臂）由 view3d_poses.gd 照 POSES 生成。
const GLB_BY_MODEL := {
	"player_glb": {
		"glb": "res://art/src/glb/player_glb.glb",
		"height": 1.3,
		"clips": {
			"idle": ["human_000093", 1.0, true],
			"walk": ["human_000089", 1.0, true],
			"walk_carry": ["walk_carry", 1.0, true],
			"run": ["human_000089", 1.4, true],
			"dash": ["human_000089", 1.8, true],
			"fight": ["human_000076", 1.0, true],
			"clean": ["clean", 1.0, true],
			"checkout": ["checkout", 1.0, true],
			"cast": ["cast", 1.0, true],
			"restock": ["restock", 1.0, true],
			"deliver": ["deliver", 1.0, true],
			"down": ["human_000014", 1.0, false],
			"slip": ["human_000014", 1.4, false],
		},
	},
}
const FALLBACK_CLIP := "idle"
## Actions that show a carried carton in front of the chest (the 2D frames have it baked in).
const CARRY_ANIMS := ["walk_carry", "restock", "deliver"]
const CARTON_GLB := "res://art/src/glb/carton_kraft.glb"
const TURN_SPEED := 14.0
const Poses = preload("res://scripts/view3d/view3d_poses.gd")
const XRay = preload("res://scripts/view3d/view3d_xray.gd")

static var _scene_cache: Dictionary = {}
static var _anim_lib_cache: Dictionary = {}


static func model_id_of(spr: Node) -> String:
	return String(spr.get_meta("vox_anim_id", "")) if spr is AnimatedSprite2D else ""


static func has_glb(spr: Node) -> bool:
	var id := model_id_of(spr)
	return id != "" and GLB_BY_MODEL.has(id) and _scene(String(GLB_BY_MODEL[id]["glb"])) != null


## Builds the 3D actor: holder (yaw, position) → model (scaled to stand height) + AnimationPlayer.
static func make(spr: AnimatedSprite2D, parent: Node3D) -> Node3D:
	var id := model_id_of(spr)
	var entry: Dictionary = GLB_BY_MODEL[id]
	var model := _scene(String(entry["glb"])).instantiate() as Node3D
	var holder := Node3D.new()
	holder.name = "Actor_%s" % id
	holder.set_meta("model_id", id)
	holder.add_child(model)
	var Props = load("res://scripts/view3d/view3d_props.gd")
	var box: AABB = Props.merged_aabb(model)
	var s := float(entry["height"]) / maxf(box.size.y, 0.0001)
	model.scale = Vector3.ONE * s
	model.position = Vector3(0.0, -box.position.y * s, 0.0)
	var ap := _find_player(model)
	if ap != null:
		_lock_root_motion(ap, id)
	holder.set_meta("player", ap)
	_bind_feet(holder, model)
	## Parts hidden behind shelves etc. show through faintly.
	XRay.apply_to_model(model)
	## Carried carton (hidden unless the action carries one).
	var carton_ps := _scene(CARTON_GLB)
	if carton_ps != null:
		var carton := carton_ps.instantiate() as Node3D
		var cb: AABB = Props.merged_aabb(carton)
		var cs := 0.32 / maxf(maxf(cb.size.x, cb.size.z), 0.0001)
		carton.scale = Vector3.ONE * cs
		var c := Node3D.new()
		c.name = "Carry"
		c.add_child(carton)
		carton.position = Vector3(-cb.get_center().x * cs, -cb.position.y * cs, -cb.get_center().z * cs)
		c.position = Vector3(0.0, float(entry["height"]) * 0.42, 0.2)
		c.visible = false
		holder.add_child(c)
	parent.add_child(holder)
	return holder


## Per frame: place on the 2D body's ground point, turn toward the 2D facing, play the mapped clip.
static func sync(holder: Node3D, spr: AnimatedSprite2D, ground3: Vector3, delta: float) -> void:
	holder.position = ground3
	var k := int(spr.get_meta("vox_anim_facing", 0))
	var n := 16
	var target := float(posmod(k, n)) * TAU / float(n)
	holder.rotation.y = lerp_angle(holder.rotation.y, target, clampf(delta * TURN_SPEED, 0.0, 1.0))
	var anim := String(spr.get_meta("vox_anim_name", "idle"))
	var carry := holder.get_node_or_null("Carry") as Node3D
	if carry != null:
		carry.visible = anim in CARRY_ANIMS
	_count_steps(holder, spr)
	var ap: AnimationPlayer = holder.get_meta("player", null)
	if ap == null:
		return
	var clips: Dictionary = GLB_BY_MODEL[String(holder.get_meta("model_id"))]["clips"]
	var spec: Array = clips.get(anim, clips.get(FALLBACK_CLIP, []))
	if spec.is_empty() or not ap.has_animation(String(spec[0])):
		return
	var clip := String(spec[0])
	var speed := float(spec[1]) * maxf(spr.speed_scale, 0.1)
	## Standing with boxes: the 2D body holds walk_carry still; the GLB idles with carry arms.
	if anim == "walk_carry" and spr.speed_scale < 0.01 and ap.has_animation("idle_carry"):
		clip = "idle_carry"
		speed = 1.0
	if ap.current_animation != clip or String(holder.get_meta("anim", "")) != anim:
		holder.set_meta("anim", anim)
		ap.play(clip, 0.15)
	ap.speed_scale = speed


## Foot bones for step sounds: the player's footsteps follow this skeleton while it is shown.
static func _bind_feet(holder: Node3D, model: Node) -> void:
	var sk := Poses._skeleton(model)
	if sk == null:
		return
	var lf := Poses._bone(sk, "LeftFoot")
	var rf := Poses._bone(sk, "RightFoot")
	var lu := Poses._bone(sk, "LeftUpLeg")
	if lf < 0 or rf < 0 or lu < 0:
		return
	holder.set_meta("skel", sk)
	holder.set_meta("feet", [lf, rf])
	## Hysteresis: 3 % of the leg length, in skeleton units.
	var leg := sk.get_bone_global_rest(lu).origin.distance_to(sk.get_bone_global_rest(lf).origin)
	holder.set_meta("step_eps", leg * 0.03)


## A step is each time the other foot becomes the lower (planted) one. Counted on the 2D
## sprite's meta (view3d_step_n), which player_view.gd turns into footstep sounds.
static func _count_steps(holder: Node3D, spr: AnimatedSprite2D) -> void:
	var sk: Skeleton3D = holder.get_meta("skel", null)
	if sk == null or not is_instance_valid(sk):
		return
	spr.set_meta("view3d_live_ms", Time.get_ticks_msec())
	var feet: Array = holder.get_meta("feet")
	var ly := sk.get_bone_global_pose(int(feet[0])).origin.y
	var ry := sk.get_bone_global_pose(int(feet[1])).origin.y
	var eps := float(holder.get_meta("step_eps", 0.0))
	var lower := int(holder.get_meta("lower_foot", -1))
	var now := lower
	if ly < ry - eps:
		now = 0
	elif ry < ly - eps:
		now = 1
	if now != lower:
		holder.set_meta("lower_foot", now)
		if lower >= 0:
			spr.set_meta("view3d_step_n", int(spr.get_meta("view3d_step_n", 0)) + 1)


static func _scene(path: String) -> PackedScene:
	if not _scene_cache.has(path):
		_scene_cache[path] = load(path) as PackedScene if ResourceLoader.exists(path) else null
	return _scene_cache[path]


static func _find_player(root: Node) -> AnimationPlayer:
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is AnimationPlayer:
			return n
		for c in n.get_children():
			stack.append(c)
	return null


## Keeps the character in place: zero the hips' horizontal translation (the 2D body moves it),
## and set loop modes from the clip table. Done once per model on a shared, duplicated library.
static func _lock_root_motion(ap: AnimationPlayer, id: String) -> void:
	var libs := ap.get_animation_library_list()
	if libs.is_empty():
		return
	var lib_name: StringName = libs[0]
	if not _anim_lib_cache.has(id):
		var lib := ap.get_animation_library(lib_name).duplicate(true) as AnimationLibrary
		var loops := {}
		for spec in (GLB_BY_MODEL[id]["clips"] as Dictionary).values():
			loops[String(spec[0])] = bool(spec[2]) or bool(loops.get(String(spec[0]), false))
		for an in lib.get_animation_list():
			var a := lib.get_animation(an)
			a.loop_mode = Animation.LOOP_LINEAR if bool(loops.get(String(an), true)) else Animation.LOOP_NONE
			for t in a.get_track_count():
				if a.track_get_type(t) != Animation.TYPE_POSITION_3D:
					continue
				if not String(a.track_get_path(t)).to_lower().ends_with("hips"):
					continue
				if a.track_get_key_count(t) == 0:
					continue
				var v0: Vector3 = a.track_get_key_value(t, 0)
				for i in a.track_get_key_count(t):
					var v: Vector3 = a.track_get_key_value(t, i)
					a.track_set_key_value(t, i, Vector3(v0.x, v.y, v0.z))
		## Actions without an embedded clip: authored on the same bones (view3d_poses.gd).
		var clips: Dictionary = GLB_BY_MODEL[id]["clips"]
		Poses.add_to(lib, ap.get_node(ap.root_node), String(clips["walk"][0]), String(clips["idle"][0]))
		_anim_lib_cache[id] = lib
	ap.remove_animation_library(lib_name)
	ap.add_animation_library(lib_name, _anim_lib_cache[id])
