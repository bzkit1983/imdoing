extends RefCounted
## D 路線 Phase 2：骨架 GLB 角色沒有內建片段的動作，在同一套 Mixamo 骨骼上用姿勢表生成 Animation。
## 姿勢數值照抄 tools/glbkit/constants.py 的 POSES（烘焙 16 向精靈用的同一套），旋轉規則照
## tools/glbkit/skinned.py 的 apply_authored_pose：每個旋轉都是繞骨架空間的軸、穿過該骨頭的關節，
## 依次疊上去（子骨頭跟著父骨頭）。Blender 骨架空間（Z 上、角色面向 −Y）的 +X 軸 = Godot +X，
## +Y 軸 = Godot −Z。

## 每秒幀數（ANIMS_FPS）與各動作姿勢（只列骨架 GLB 沒有片段的動作；walk_carry／idle_carry 只取手臂，
## 其餘用走路／站立片段）。
const FPS := {"clean": 8.0, "checkout": 6.0, "cast": 8.0, "restock": 6.0, "deliver": 6.0, "walk_carry": 8.0, "idle_carry": 8.0}
const POSES := {
	"clean": [
		{"lean": 6, "arm_r": -28, "arm_l": -8, "abd_r": 12, "abd_l": 4, "elb_r": -70, "elb_l": -24, "knee_l": 4, "knee_r": 4},
		{"lean": 8, "arm_r": -34, "arm_l": -8, "abd_r": 14, "abd_l": 4, "elb_r": -62, "elb_l": -24, "knee_l": 4, "knee_r": 4},
		{"lean": 7, "arm_r": -30, "arm_l": -8, "abd_r": 10, "abd_l": 4, "elb_r": -74, "elb_l": -24, "knee_l": 4, "knee_r": 4},
		{"lean": 8, "arm_r": -36, "arm_l": -8, "abd_r": 16, "abd_l": 4, "elb_r": -58, "elb_l": -24, "knee_l": 4, "knee_r": 4},
	],
	"checkout": [
		{"arm_r": -28, "abd_r": 8, "elb_r": -55, "arm_l": -6, "abd_l": 4, "elb_l": -22, "knee_l": 4, "knee_r": 4},
		{"arm_r": -34, "abd_r": 10, "elb_r": -45, "arm_l": -6, "abd_l": 4, "elb_l": -22, "knee_l": 4, "knee_r": 4},
		{"arm_r": -30, "abd_r": 8, "elb_r": -50, "arm_l": -6, "abd_l": 4, "elb_l": -22, "knee_l": 4, "knee_r": 4},
	],
	"cast": [
		{"arm_l": -14, "arm_r": -14, "abd_l": 22, "abd_r": 22, "elb_l": -42, "elb_r": -42, "lean": -2, "knee_l": 6, "knee_r": 6},
		{"arm_l": -18, "arm_r": -18, "abd_l": 28, "abd_r": 28, "elb_l": -36, "elb_r": -36, "lean": -4, "knee_l": 8, "knee_r": 8},
		{"arm_l": -16, "arm_r": -16, "abd_l": 24, "abd_r": 24, "elb_l": -40, "elb_r": -40, "lean": -2, "knee_l": 6, "knee_r": 6},
	],
	"restock": [
		{"lean": 4, "arm_l": -16, "arm_r": -16, "abd_l": 10, "abd_r": 10, "elb_l": -85, "elb_r": -85, "knee_l": 4, "knee_r": 4},
		{"lean": 6, "arm_l": -12, "arm_r": -28, "abd_l": 8, "abd_r": 8, "elb_l": -70, "elb_r": -60, "knee_l": 4, "knee_r": 4},
		{"lean": 5, "arm_l": -16, "arm_r": -18, "abd_l": 10, "abd_r": 10, "elb_l": -80, "elb_r": -80, "knee_l": 4, "knee_r": 4},
	],
	"deliver": [
		{"lean": 6, "arm_l": -12, "arm_r": -28, "abd_l": 6, "abd_r": 8, "elb_l": -50, "elb_r": -35, "knee_l": 4, "knee_r": 4},
		{"lean": 8, "arm_l": -14, "arm_r": -32, "abd_l": 6, "abd_r": 8, "elb_l": -46, "elb_r": -28, "knee_l": 4, "knee_r": 4},
	],
	"walk_carry": [
		{"arm_l": -16, "arm_r": -16, "abd_l": 10, "abd_r": 10, "elb_l": -85, "elb_r": -85},
	],
	"idle_carry": [
		{"arm_l": -16, "arm_r": -16, "abd_l": 10, "abd_r": 10, "elb_l": -85, "elb_r": -85},
	],
}
## Arm-only poses laid over a body clip: action → which clip (walk or idle).
const OVERLAY_ON := {"walk_carry": "walk", "idle_carry": "idle"}
const ARM_BONES := ["LeftArm", "RightArm", "LeftForeArm", "RightForeArm"]


## Adds authored animations to `lib` for the skeleton under `model`. `walk_clip` / `idle_clip` are
## copied into walk_carry / idle_carry with their arm tracks replaced by the carry pose.
static func add_to(lib: AnimationLibrary, model: Node, walk_clip: String, idle_clip := "") -> void:
	var sk := _skeleton(model)
	if sk == null:
		return
	## Model axes in skeleton space.
	var b_inv := _rel_basis(model, sk).inverse()
	var sk_path := _skeleton_path(lib, model, sk)
	var ax := (b_inv * Vector3.RIGHT).normalized()
	var az := (b_inv * Vector3.BACK).normalized()
	for anim in POSES.keys():
		var frames: Array = POSES[anim]
		var fps := float(FPS[anim])
		var a: Animation
		var only: Array = []
		if OVERLAY_ON.has(anim):
			var base_clip := walk_clip if OVERLAY_ON[anim] == "walk" else idle_clip
			if base_clip == "" or not lib.has_animation(base_clip):
				continue
			a = lib.get_animation(base_clip).duplicate(true)
			only = ARM_BONES
			_drop_tracks(a, sk, only)
		else:
			a = Animation.new()
			a.length = float(frames.size()) / fps
		a.loop_mode = Animation.LOOP_LINEAR
		var tracks := {}
		for fi in frames.size():
			var locals := _pose_locals(sk, frames[fi], ax, az)
			for bi in locals.keys():
				var bname := sk.get_bone_name(bi)
				if not only.is_empty() and not _short(bname) in only:
					continue
				if not tracks.has(bi):
					var t := a.add_track(Animation.TYPE_ROTATION_3D)
					a.track_set_path(t, NodePath("%s:%s" % [sk_path, bname]))
					a.track_set_interpolation_type(t, Animation.INTERPOLATION_LINEAR)
					tracks[bi] = t
				if OVERLAY_ON.has(anim):
					a.rotation_track_insert_key(tracks[bi], 0.0, locals[bi])
				else:
					a.rotation_track_insert_key(tracks[bi], float(fi) / fps, locals[bi])
		if lib.has_animation(anim):
			lib.remove_animation(anim)
		lib.add_animation(anim, a)


## Local rotation per posed bone index for one pose (rest pose + POSES offsets).
static func _pose_locals(sk: Skeleton3D, pose: Dictionary, ax: Vector3, az: Vector3) -> Dictionary:
	var n := sk.get_bone_count()
	var extra := {}
	var lean := -float(pose.get("lean", 0.0))
	## Blender +X = Godot ax; Blender +Y = Godot −Z (az is model +Z in skeleton space).
	_add(extra, sk, "Spine", Basis(ax, deg_to_rad(lean * 0.45)))
	_add(extra, sk, "Spine1", Basis(ax, deg_to_rad(lean * 0.35)))
	_add(extra, sk, "Spine2", Basis(ax, deg_to_rad(lean * 0.20)))
	_add(extra, sk, "LeftUpLeg", Basis(ax, deg_to_rad(float(pose.get("leg_l", 0.0)))))
	_add(extra, sk, "RightUpLeg", Basis(ax, deg_to_rad(float(pose.get("leg_r", 0.0)))))
	_add(extra, sk, "LeftArm", Basis(-az, deg_to_rad(float(pose.get("abd_l", 0.0)))) * Basis(ax, deg_to_rad(float(pose.get("arm_l", 0.0)))))
	_add(extra, sk, "RightArm", Basis(-az, deg_to_rad(-float(pose.get("abd_r", 0.0)))) * Basis(ax, deg_to_rad(float(pose.get("arm_r", 0.0)))))
	_add(extra, sk, "LeftForeArm", Basis(ax, deg_to_rad(float(pose.get("elb_l", 0.0)))))
	_add(extra, sk, "RightForeArm", Basis(ax, deg_to_rad(float(pose.get("elb_r", 0.0)))))
	_add(extra, sk, "LeftLeg", Basis(ax, deg_to_rad(float(pose.get("knee_l", 0.0)))))
	_add(extra, sk, "RightLeg", Basis(ax, deg_to_rad(float(pose.get("knee_r", 0.0)))))
	## Accumulated global delta per bone (parents first).
	var delta: Array[Basis] = []
	delta.resize(n)
	var out := {}
	for i in n:
		var p := sk.get_bone_parent(i)
		var dp: Basis = delta[p] if p >= 0 else Basis.IDENTITY
		delta[i] = (extra[i] as Basis) * dp if extra.has(i) else dp
	for i in extra.keys():
		var p := sk.get_bone_parent(i)
		var gp_rest: Basis = sk.get_bone_global_rest(p).basis if p >= 0 else Basis.IDENTITY
		var dp: Basis = delta[p] if p >= 0 else Basis.IDENTITY
		var g: Basis = delta[i] * sk.get_bone_global_rest(i).basis
		var local: Basis = (dp * gp_rest).inverse() * g
		out[i] = local.orthonormalized().get_rotation_quaternion()
	return out


static func _add(extra: Dictionary, sk: Skeleton3D, short: String, b: Basis) -> void:
	var i := _bone(sk, short)
	if i >= 0:
		extra[i] = b


static func _bone(sk: Skeleton3D, short: String) -> int:
	for i in sk.get_bone_count():
		if _short(sk.get_bone_name(i)) == short:
			return i
	return -1


## "mixamorig:LeftArm" / "mixamorig_LeftArm" / "LeftArm" → "LeftArm".
static func _short(name: String) -> String:
	var s := name
	for sep in [":", "_"]:
		var k := s.rfind(sep)
		if k >= 0 and s.begins_with("mixamorig"):
			s = s.substr(k + 1)
	return s


static func _drop_tracks(a: Animation, sk: Skeleton3D, shorts: Array) -> void:
	for t in range(a.get_track_count() - 1, -1, -1):
		var path := String(a.track_get_path(t))
		var sub := path.get_slice(":", path.get_slice_count(":") - 1)
		if _short(sub) in shorts or sub in shorts:
			a.remove_track(t)


## Node part of the bone tracks the imported clips already use (e.g. "Armature/Skeleton3D").
static func _skeleton_path(lib: AnimationLibrary, model: Node, sk: Skeleton3D) -> String:
	for an in lib.get_animation_list():
		var a := lib.get_animation(an)
		for t in a.get_track_count():
			var path := String(a.track_get_path(t))
			if path.contains(":"):
				return path.get_slice(":", 0)
	return String(model.get_path_to(sk)) if model.is_inside_tree() else String(sk.name)


static func _skeleton(root: Node) -> Skeleton3D:
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is Skeleton3D:
			return n
		for c in n.get_children():
			stack.append(c)
	return null


## Basis of `sk` relative to `root` (both may be outside the tree).
static func _rel_basis(root: Node, sk: Node3D) -> Basis:
	var b := Basis.IDENTITY
	var n: Node = sk
	while n != null and n != root:
		if n is Node3D:
			b = (n as Node3D).basis * b
		n = n.get_parent()
	return b
