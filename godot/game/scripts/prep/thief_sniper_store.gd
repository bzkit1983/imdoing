extends Node3D
## A self-contained shop set for the first-person minigame.

const Vox := preload("res://scripts/voxel_sprite.gd")
const Props := preload("res://scripts/view3d/view3d_props.gd")
const ShopGoods := preload("res://scripts/view3d/view3d_goods.gd")
const Walls := preload("res://scripts/view3d/view3d_walls.gd")
const SHOPPER_LOOKS := ["customer_remake", "customer", "thief_remake", "thief"]
const PRODUCTS := ["can", "milk", "snack"]
const TINTS := [Color.WHITE, Color("#fff0db"), Color("#d8ecff")]
const COAT := Color("#35616b")
const GOODS := [Color("#e4a448"), Color("#78a868"), Color("#da776c")]
var _actor_pixel_sizes: Dictionary[String, float] = {}


func build() -> void:
	var world_environment := WorldEnvironment.new()
	var lighting := Environment.new()
	lighting.background_mode = Environment.BG_COLOR
	lighting.background_color = Color("#cfddcf")
	lighting.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	lighting.ambient_light_color = Color("#fff2dc")
	lighting.ambient_light_energy = 0.85
	world_environment.environment = lighting
	add_child(world_environment)
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-50, -30, 0)
	light.light_energy = 0.65
	add_child(light)

	_build_floor()
	_build_ceiling()
	for segment in range(8):
		_wall(Vector3(-7.4375 + segment * 2.125, 1.7, -16), 2.125, 0.0)
	for segment in range(10):
		var z := -15.0 + segment * 2.0
		_wall(Vector3(-8.3, 1.7, z), 2.0, 90.0)
		_wall(Vector3(8.3, 1.7, z), 2.0, -90.0)

	for x in [-3.3, 3.3]:
		for z in [-6.6, -10.1]:
			_shelf(Vector3(x, 0, z))
		_shelf(Vector3(x, 0, -13.48), "shelf_frozen", Vector3(2.35, 1.50, 0.7))
		_shop_fixture(Vector3(x, 0, -15.55), "restock_dry", Vector3(2.3, 2.25, 0.66))
	for x in [-5.8, 5.8]:
		_shop_fixture(Vector3(x, 0, -4.4), "register_glb", Vector3(1.15, 1.16, 1.25))
	for x in [-5.55, 5.55]:
		_promo_display(Vector3(x, 0, -9.85))


func _shop_fixture(at: Vector3, id: String, size: Vector3) -> void:
	var body := _collider(at + Vector3.UP * size.y * 0.5, size)
	var spec := Props.glb_for(id)
	if _fit_model(body, spec.glb, Vector3.ZERO, size) == null:
		_box(body, Vector3.ZERO, size, Color("#be785c"))


func _build_ceiling() -> void:
	var ceiling := _box(self, Vector3(0, 3.45, -6), Vector3(16.8, 0.12, 20), Color("#dfdec9"))
	var ceiling_material := ceiling.mesh.material as StandardMaterial3D
	ceiling_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for x in [-5.0, 0.0, 5.0]:
		for z in [-3.0, -7.8, -12.7]:
			var trim := Vector3(x, 3.33, z)
			_box(self, trim, Vector3(2.7, 0.10, 0.48), Color("#a2a698"))
			var diffuser := _box(self, trim - Vector3.UP * 0.06,
				Vector3(2.52, 0.035, 0.36), Color("#fff4d0"))
			var material := diffuser.mesh.material as StandardMaterial3D
			material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED


func _promo_display(at: Vector3) -> void:
	_solid(at + Vector3.UP * 0.48, Vector3(0.92, 0.96, 0.82), Color("#52786e"))
	_box(self, at + Vector3.UP * 0.96, Vector3(1.0, 0.10, 0.9), Color("#cbb383"))
	for slot in range(3):
		_product(self, at + Vector3((slot - 1) * 0.30, 1.18, 0.10),
			Vector3(0.25, 0.34, 0.24), slot)


func _shelf(at: Vector3, id: String = "shelf_dry", size: Vector3 = Vector3(2.25, 2.2, 0.76)) -> void:
	var body := _collider(at + Vector3.UP * size.y * 0.5, size)
	var spec := Props.glb_for(id)
	var model := _fit_model(body, spec.glb, Vector3.ZERO, size)
	if model == null:
		_box(body, Vector3.ZERO, size, Color("#8c624b"))
		return
	var bounds := Props.merged_aabb(model)
	for row in range(spec.boards.size()):
		var board_y := (float(spec.boards[row]) - bounds.position.y) * model.scale.y
		var product_height := 0.22 if id == "shelf_frozen" else 0.31
		for slot in range(5):
			_product(self, at + Vector3(-0.78 + slot * 0.39, board_y + product_height * 0.5, 0.20),
				Vector3(0.22, product_height, 0.22), row)


func _build_floor() -> void:
	var body := _collider(Vector3(0, -0.15, -6), Vector3(17, 0.3, 22))
	var floor_mesh := _box(body, Vector3.ZERO, Vector3(17, 0.3, 22), Color("#dac8a6"))
	var tex := Vox.texture("floor_tile")
	if tex == null:
		return
	var pixels := tex.get_image()
	if pixels.is_compressed():
		pixels.decompress()
	var anchor := Vox.anchor_info("floor_tile")
	var tile := pixels.get_region(Rect2i(int(anchor.get("ax", 32)) - 32,
		int(anchor.get("ay", 36)) - 32, 64, 64))
	tile.generate_mipmaps()
	var material := floor_mesh.mesh.material as StandardMaterial3D
	material.albedo_color = Color.WHITE
	material.albedo_texture = ImageTexture.create_from_image(tile)
	# A plane gives the same tiled UVs across the whole floor.
	var plane := PlaneMesh.new()
	plane.size = Vector2(17, 22)
	plane.material = material
	material.uv1_scale = Vector3(17, 22, 1)
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	floor_mesh.mesh = plane
	floor_mesh.position.y = 0.15


func _wall(at: Vector3, width: float, yaw: float) -> void:
	var size := Vector3(width, 3.4, 0.25)
	var body := _collider(at, size)
	body.rotation_degrees.y = yaw
	if _fit_model(body, Walls.STRAIGHT_GLB, Vector3.ZERO, size) == null:
		_box(body, Vector3.ZERO, size, Color("#ebd7b7"))


func _fit_model(parent: Node3D, path: String, at: Vector3, size: Vector3) -> Node3D:
	var scene := Props.load_scene(path)
	if scene == null:
		return null
	var model := scene.instantiate() as Node3D
	var bounds := Props.merged_aabb(model)
	if minf(bounds.size.x, minf(bounds.size.y, bounds.size.z)) < 0.001:
		model.free()
		return null
	model.scale = size / bounds.size
	model.position = at - bounds.get_center() * model.scale
	parent.add_child(model)
	return model


func _product(parent: Node3D, at: Vector3, size: Vector3, kind: int) -> Node3D:
	var holder := Node3D.new()
	parent.add_child(holder)
	holder.position = at
	if _fit_model(holder, ShopGoods.GLB_BY_SKU[PRODUCTS[kind]], Vector3.ZERO, size) == null:
		_box(holder, Vector3.ZERO, size, GOODS[kind])
	return holder


func practice_target() -> StaticBody3D:
	var target := _solid(Vector3(0, 1.5, -4), Vector3(0.9, 1.0, 0.16), Color("#bd874f"))
	_box(target, Vector3(0, 0, 0.087), Vector3(0.43, 0.43, 0.01), Color("#fff1cf"))
	_box(target, Vector3(0, 0, 0.096), Vector3(0.19, 0.19, 0.01), Color("#e47260"))
	return target


func shopper(look: int, has_cart: bool) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false
	add_child(body)
	_shape(body, Vector3(0, 1.03, 0), Vector3(0.72, 0.91, 0.52))
	_shape(body, Vector3(0, 1.76, 0), Vector3(0.46, 0.50, 0.45))
	for side in [-1, 1]:
		_shape(body, Vector3(0.18 * side, 0.29, 0), Vector3(0.23, 0.58, 0.31))
	var model_id: String = SHOPPER_LOOKS[look]
	var driver := Vox.animated(model_id)
	driver.name = "AnimationDriver"
	driver.hide()
	body.add_child(driver)
	var art := Sprite3D.new()
	art.name = "ShopperArt"
	art.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	art.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	art.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	art.modulate = TINTS[look % TINTS.size()]
	if not _actor_pixel_sizes.has(model_id):
		var original := driver.sprite_frames.get_frame_texture("idle_0", 0)
		_actor_pixel_sizes[model_id] = 2.05 / maxf(1.0, original.get_image().get_used_rect().size.y)
	art.pixel_size = _actor_pixel_sizes[model_id]
	body.add_child(art)
	animate_shopper(body, Vector3.ZERO, 0.0)
	if has_cart:
		_box(body, Vector3(0, 0.68, 0.59), Vector3(0.66, 0.31, 0.46), Color("#82928e"))
		_shape(body, Vector3(0, 0.68, 0.59), Vector3(0.66, 0.31, 0.46))
		_box(body, Vector3(0, 0.87, 0.46), Vector3(0.69, 0.075, 0.095), Color("#bf7954"))
		_product(body, Vector3(0.13, 0.87, 0.67), Vector3(0.21, 0.22, 0.20), 1)
		for side in [-1, 1]:
			_box(body, Vector3(0.27 * side, 0.31, 0.63), Vector3(0.045, 0.55, 0.30), Color("#82928e"))
			_box(body, Vector3(0.28 * side, 0.11, 0.74), Vector3(0.13, 0.21, 0.19), Color("#594d52"))
	else:
		_box(body, Vector3(0.35, 0.87, 0.45), Vector3(0.5, 0.29, 0.42), Color("#bf7954"))
		_shape(body, Vector3(0.35, 0.87, 0.45), Vector3(0.5, 0.29, 0.42))
		_product(body, Vector3(0.43, 1.06, 0.43), Vector3(0.21, 0.19, 0.17), 1)
	return body


func animate_shopper(body: Node3D, motion: Vector3, glance: float, pace: float = 0.85) -> void:
	var driver := body.get_node("AnimationDriver") as AnimatedSprite2D
	var art := body.get_node("ShopperArt") as Sprite3D
	var walking := motion.length_squared() > 0.001
	var facing := Vector2(sin(glance), cos(glance))
	if is_zero_approx(glance) and walking:
		facing = Vector2(motion.x, motion.z)
	var model_id := String(driver.get_meta("vox_anim_id"))
	Vox.play_anim(driver, model_id, "walk" if walking else "idle", facing, pace)
	var tex := driver.sprite_frames.get_frame_texture(driver.animation, driver.frame)
	if tex != null:
		art.texture = tex
		var center := driver.offset + tex.get_size() * 0.5
		art.offset = Vector2(center.x, -center.y)


func tucked_loot(body: Node3D) -> Node3D:
	return _product(body, Vector3(-0.16, 1.33, 0.43), Vector3(0.24, 0.28, 0.17), 0)


func drop_clue(at: Vector3) -> void:
	var goods := _product(self, at, Vector3(0.24, 0.25, 0.21), 2)
	var bounce := goods.create_tween()
	bounce.set_parallel(true)
	bounce.tween_property(goods, "position", Vector3(at.x + 0.46, 0.13, at.z + 0.28), 0.40)
	bounce.tween_property(goods, "rotation_degrees:x", 105.0, 0.40)
	bounce.chain().tween_interval(2.8)
	bounce.chain().tween_callback(goods.queue_free)


func impact(at: Vector3) -> void:
	var mark := _box(self, at, Vector3.ONE * 0.105, Color("#f5e46b"))
	var fade := create_tween()
	fade.tween_property(mark, "scale", Vector3.ONE * 0.15, 0.38)
	fade.tween_callback(mark.queue_free)


func recover_goods(at: Vector3) -> void:
	var bin := _box(self, at + Vector3(0, 0.18, 0.45), Vector3(0.85, 0.36, 0.65), COAT)
	for index in range(3):
		var goods := _product(bin, Vector3((index - 1) * 0.24, 1.0, 0), Vector3.ONE * 0.2, index)
		var tumble := create_tween()
		tumble.tween_property(goods, "position:y", 0.23, 0.30 + index * 0.10)
	var cleanup := bin.create_tween()
	cleanup.tween_interval(2.8)
	cleanup.tween_callback(bin.queue_free)


func _solid(at: Vector3, size: Vector3, tint: Color) -> StaticBody3D:
	var body := _collider(at, size)
	_box(body, Vector3.ZERO, size, tint)
	return body


func _collider(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	add_child(body)
	body.position = at
	_shape(body, Vector3.ZERO, size)
	return body


func _shape(parent: CollisionObject3D, at: Vector3, size: Vector3) -> void:
	var collider := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collider.shape = shape
	parent.add_child(collider)
	collider.position = at


func _box(parent: Node3D, at: Vector3, size: Vector3, tint: Color) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	var material := StandardMaterial3D.new()
	material.albedo_color = tint
	mesh.material = material
	instance.mesh = mesh
	parent.add_child(instance)
	instance.position = at
	return instance
