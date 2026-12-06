extends RefCounted
## 角色被貨架、補貨架等擋住時，被擋的部分以微半透明顯示（Jackson 2026-12-06）。
## 骨架 GLB 角色：stencil。主體畫的像素寫 1；第二層（不做深度測試、半透明）只畫在 stencil
## 不是 1 的地方，即角色被別的東西擋住的部分，而且每像素只畫一次（自己的手腳互擋不會透出）。
## 16 向看板：一張不做深度測試的半透明副本疊在本體上；沒被擋時和本體同色，看不出來。

const ALPHA := 0.4
const STENCIL_REF := 1


## Gives every surface of a skeletal model its own material pair (main + see-through pass).
static func apply_to_model(root: Node) -> void:
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is MeshInstance3D:
			var mi := n as MeshInstance3D
			for s in mi.mesh.get_surface_count():
				var src := mi.get_active_material(s)
				if not (src is BaseMaterial3D):
					continue
				var main := (src as BaseMaterial3D).duplicate() as BaseMaterial3D
				main.stencil_mode = BaseMaterial3D.STENCIL_MODE_CUSTOM
				main.stencil_flags = BaseMaterial3D.STENCIL_FLAG_WRITE
				main.stencil_compare = BaseMaterial3D.STENCIL_COMPARE_ALWAYS
				main.stencil_reference = STENCIL_REF
				main.next_pass = _ghost_pass(src as BaseMaterial3D)
				mi.set_surface_override_material(s, main)
		for c in n.get_children():
			stack.append(c)


static func _ghost_pass(src: BaseMaterial3D) -> BaseMaterial3D:
	var g := src.duplicate() as BaseMaterial3D
	g.next_pass = null
	g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	g.no_depth_test = true
	g.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	## Without depth testing, back faces (the far side of the body) would win: GLB materials are
	## often double-sided, which showed the character from the front while it faced away.
	g.cull_mode = BaseMaterial3D.CULL_BACK
	var c := g.albedo_color
	c.a *= ALPHA
	g.albedo_color = c
	g.stencil_mode = BaseMaterial3D.STENCIL_MODE_CUSTOM
	g.stencil_flags = BaseMaterial3D.STENCIL_FLAG_READ | BaseMaterial3D.STENCIL_FLAG_WRITE
	g.stencil_compare = BaseMaterial3D.STENCIL_COMPARE_NOT_EQUAL
	g.stencil_reference = STENCIL_REF
	return g


## Billboard characters: a see-through copy as a child of the sprite proxy.
static func add_sprite_ghost(s: Sprite3D) -> void:
	var g := Sprite3D.new()
	g.name = "XRay"
	g.no_depth_test = true
	g.shaded = false
	g.double_sided = true
	g.alpha_cut = SpriteBase3D.ALPHA_CUT_DISABLED
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.render_priority = -1
	s.add_child(g)


## Copies the proxy's current frame onto its ghost (called after the proxy is updated).
static func sync_sprite_ghost(s: Sprite3D) -> void:
	var g := s.get_node_or_null("XRay") as Sprite3D
	if g == null:
		return
	g.visible = s.visible
	if not s.visible:
		return
	if g.texture != s.texture:
		g.texture = s.texture
	g.region_enabled = s.region_enabled
	g.region_rect = s.region_rect
	g.hframes = s.hframes
	g.vframes = s.vframes
	g.frame = s.frame
	g.flip_h = s.flip_h
	g.centered = s.centered
	g.offset = s.offset
	g.pixel_size = s.pixel_size
	g.billboard = s.billboard
	g.axis = s.axis
	var m := s.modulate
	m.a *= ALPHA
	g.modulate = m
