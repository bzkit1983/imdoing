extends Node3D
## Shader 預熱（3D 流暢度計畫 PR 4 拆出的獨立項目；docs/alpha/art-route-d-3d-view.md「流暢度」）。
## GL Compatibility 第一次畫到某種材質組合時才現場編譯 shader，造成「第一次出現就卡一下」：
## 新上架商品、補貨紙箱、後來擺的傢俬、骨架角色與 X-ray 透視、南牆變半透明、看板與地貼。
## 3D 場景建好後，把這些模型縮到很小、放在地板正下方（被地板擋住、但仍在鏡頭與陰影範圍內）畫幾幀，
## 讓 shader 先編好，然後整個釋放。一個執行階段只做一次（shader 快取跨天有效）。
## 只影響載入時間（多一瞬間），不改畫面、不改玩法。

const Props = preload("res://scripts/view3d/view3d_props.gd")
const Actors = preload("res://scripts/view3d/view3d_actors.gd")
const Goods = preload("res://scripts/view3d/view3d_goods.gd")
const Cartons = preload("res://scripts/view3d/view3d_cartons.gd")
const Walls = preload("res://scripts/view3d/view3d_walls.gd")
const XRay = preload("res://scripts/view3d/view3d_xray.gd")

## 留在場上的幀數（第 1 幀送出繪製，之後幾幀給驅動完成編譯）。
const FRAMES := 4
## 預熱物件的大小（米）。
const SIZE := 0.05
## 地板下多深（米）。
const DEPTH := 0.3

static var done := false

var _left := FRAMES


## `at`: a floor point in view (the camera's look-at). `fade_mat`: a south-wall material to warm in its faded
## (alpha) form; null when there is no south wall. Returns null when this run already warmed up.
static func start(parent: Node3D, at: Vector3, fade_mat: Material) -> Node3D:
	if done:
		return null
	done = true
	var w: Node3D = load("res://scripts/view3d/view3d_warmup.gd").new()
	w.name = "ShaderWarmup"
	parent.add_child(w)
	w.position = at + Vector3(0.0, -DEPTH, 0.0)
	w.call("_fill", fade_mat)
	return w


func _fill(fade_mat: Material) -> void:
	var paths: Array[String] = []
	for id in Props.GLB_BY_ID:
		paths.append(String(Props.GLB_BY_ID[id]["glb"]))
	paths.append(Props.DOOR_GLB)
	paths.append(Walls.STRAIGHT_GLB)
	paths.append(Walls.CORNER_GLB)
	for sku in Goods.GLB_BY_SKU:
		paths.append(String(Goods.GLB_BY_SKU[sku]))
	for base in Cartons.LAYOUT:
		paths.append(String(Cartons.LAYOUT[base]["glb"]))
	paths.append(Actors.CARTON_GLB)
	var seen := {}
	var i := 0
	for p in paths:
		if seen.has(p):
			continue
		seen[p] = true
		if _add_model(p, false, i):
			i += 1
	## Skeletal characters: skinning variant + the X-ray see-through pass.
	for id in Actors.GLB_BY_MODEL:
		if _add_model(String(Actors.GLB_BY_MODEL[id]["glb"]), true, i):
			i += 1
	_add_fade_wall(fade_mat, i)
	_add_sprites(i + 1)


func _slot(i: int) -> Vector3:
	return Vector3(float(i % 8) * SIZE * 1.5, 0.0, float(floori(i / 8.0)) * SIZE * 1.5)


func _add_model(path: String, xray: bool, i: int) -> bool:
	var ps := Props.load_scene(path)
	if ps == null:
		return false
	var m := ps.instantiate() as Node3D
	if m == null:
		return false
	add_child(m)
	var box: AABB = Props.merged_aabb(m)
	var s := SIZE / maxf(maxf(box.size.x, maxf(box.size.y, box.size.z)), 0.0001)
	m.scale = Vector3.ONE * s
	m.position = _slot(i)
	if xray:
		XRay.apply_to_model(m)
		## Play a clip so the skinned path is the one that gets drawn.
		var ap := m.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap != null and not ap.get_animation_list().is_empty():
			ap.play(ap.get_animation_list()[0])
	return true


func _add_fade_wall(fade_mat: Material, i: int) -> void:
	if not (fade_mat is StandardMaterial3D):
		return
	var m := (fade_mat as StandardMaterial3D).duplicate() as StandardMaterial3D
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color.a = 0.5
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3.ONE * SIZE
	mi.mesh = bm
	mi.material_override = m
	mi.position = _slot(i)
	add_child(mi)


## Billboard proxy (shaded, casts shadow), its X-ray ghost, and a flat floor decal.
func _add_sprites(i: int) -> void:
	var img := Image.create(4, 4, false, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0.5))
	var tex := ImageTexture.create_from_image(img)
	var bb := Sprite3D.new()
	bb.texture = tex
	bb.pixel_size = SIZE / 4.0
	bb.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	bb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	bb.position = _slot(i)
	add_child(bb)
	XRay.add_sprite_ghost(bb)
	XRay.sync_sprite_ghost(bb)
	var flat := Sprite3D.new()
	flat.texture = tex
	flat.pixel_size = SIZE / 4.0
	flat.axis = Vector3.AXIS_Y
	flat.position = _slot(i + 1)
	add_child(flat)


func _process(_delta: float) -> void:
	_left -= 1
	if _left <= 0:
		queue_free()
