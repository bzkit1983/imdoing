extends RefCounted
## Shared Cozy HUD chrome texture cache + 2x-Retina non-folding 9-slice & 1.5D helpers.
## Asset catalog & overwrite guide: godot/game/art/ui/hud/README.md

const COL_CREAM := Color("FFFDF2")
const COL_PARCHMENT := Color("F7EED6")
const COL_SAND := Color("DFD3B8")
const COL_SAND_DEEP := Color("CBB994")
const COL_HONEY := Color("F2A65A")
const COL_HONEY_DEEP := Color("D9843A")
const COL_GOLD := Color("FFD43B")
const COL_GOLD_BEVEL := Color("E0AC16")
const COL_MINT := Color("35B59B")
const COL_MINT_DEEP := Color("2A9A84")
const COL_CORAL := Color("F0645A")
const COL_CORAL_DEEP := Color("C9463D")
const COL_COCOA := Color("5C4938")
const COL_TAUPE := Color("9C8B7A")

## Categorized drop-in overwrite paths (replace any PNG with the same filename to reskin).
const ASSET_PATHS: Dictionary = {
	"pause_fab": "res://art/ui/hud/pause_fab.png",
	"bag_well": "res://art/ui/hud/player/bag_well.png",
	"carry_focus": "res://art/ui/hud/player/carry_focus.png",
	"carry_well": "res://art/ui/hud/player/carry_well.png",
	"skill_well": "res://art/ui/hud/player/skill_well.png",
	"skill_well_focus": "res://art/ui/hud/player/skill_well_focus.png",
	"radial_cancel": "res://art/ui/hud/player/radial_cancel.png",
	"stam_track": "res://art/ui/hud/player/stam_track.png",
	"stam_fill": "res://art/ui/hud/player/stam_fill.png",
	"stam_fill_low": "res://art/ui/hud/player/stam_fill_low.png",
	"mood_badge_pill": "res://art/ui/hud/world/mood_badge_pill.9.png",
	"world_tag_pill": "res://art/ui/hud/world/world_tag_pill.9.png",
	"world_count_chip": "res://art/ui/hud/world/world_count_chip.9.png",
	"closeout_panel": "res://art/ui/hud/panels/closeout_panel.9.png",
	"closeout_card": "res://art/ui/hud/panels/closeout_card.9.png",
}

static var _cache: Dictionary = {}
static var _pill_box_cache: Dictionary = {}
static var _nine_box_cache: Dictionary = {}


static func texture(key: String) -> Texture2D:
	if _cache.has(key):
		return _cache[key] as Texture2D
	var path := String(ASSET_PATHS.get(key, ""))
	if path == "":
		_cache[key] = null
		return null
	var tex: Texture2D = null
	if ResourceLoader.exists(path):
		var res := load(path)
		if res is Texture2D:
			tex = res
	if tex == null:
		var abs_path := ProjectSettings.globalize_path(path)
		if FileAccess.file_exists(abs_path):
			var img := Image.new()
			if img.load(abs_path) == OK:
				tex = ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


## Builds a 9-slice StyleBoxTexture for Control panels (e.g. closeout board & cards).
static func make_panel_stylebox(
	key: String,
	m_l: float,
	m_t: float,
	m_r: float,
	m_b: float,
	c_l: float = 0.0,
	c_t: float = 0.0,
	c_r: float = 0.0,
	c_b: float = 0.0,
	tint: Color = Color.WHITE,
) -> StyleBoxTexture:
	var tex := texture(key)
	if tex == null:
		return null
	var sb := StyleBoxTexture.new()
	sb.texture = tex
	sb.texture_margin_left = m_l
	sb.texture_margin_top = m_t
	sb.texture_margin_right = m_r
	sb.texture_margin_bottom = m_b
	sb.content_margin_left = c_l
	sb.content_margin_top = c_t
	sb.content_margin_right = c_r
	sb.content_margin_bottom = c_b
	sb.modulate_color = tint
	return sb


## Draws a crisp 1.5D rounded Cozy pill (solid bottom bevel + optional rim border).
static func draw_cozy_pill(
	canvas: CanvasItem,
	rect: Rect2,
	fill: Color,
	bevel: Color,
	border: Color = Color(0, 0, 0, 0),
	radius: int = 8,
	bevel_px: int = 3,
	border_px: int = 1,
) -> void:
	var key := "%s|%s|%s|%d|%d|%d" % [
		fill.to_html(true),
		bevel.to_html(true),
		border.to_html(true),
		radius,
		bevel_px,
		border_px,
	]
	var sb: StyleBoxFlat = _pill_box_cache.get(key) as StyleBoxFlat
	if sb == null:
		sb = StyleBoxFlat.new()
		sb.bg_color = fill
		sb.set_corner_radius_all(radius)
		sb.corner_detail = 8
		sb.anti_aliasing = true
		sb.anti_aliasing_size = 1.0
		if border.a > 0.01 and border_px > 0:
			sb.border_width_left = border_px
			sb.border_width_top = border_px
			sb.border_width_right = border_px
			sb.border_width_bottom = maxi(border_px, bevel_px)
			sb.border_color = border
		elif bevel_px > 0:
			sb.border_width_bottom = bevel_px
			sb.border_color = bevel
		_pill_box_cache[key] = sb
	if border.a > 0.01 and bevel.a > 0.01 and bevel != border and bevel_px > 0:
		var bevel_key := "b|%s|%d" % [bevel.to_html(true), radius]
		var bsb: StyleBoxFlat = _pill_box_cache.get(bevel_key) as StyleBoxFlat
		if bsb == null:
			bsb = StyleBoxFlat.new()
			bsb.bg_color = bevel
			bsb.set_corner_radius_all(radius)
			bsb.corner_detail = 8
			bsb.anti_aliasing = true
			_pill_box_cache[bevel_key] = bsb
		var bevel_rect := Rect2(rect.position + Vector2(0.0, float(bevel_px)), rect.size)
		canvas.draw_style_box(bsb, bevel_rect)
	canvas.draw_style_box(sb, rect)


## Draws a 2x-Retina 9-slice texture at 0.5x canvas scale with safe margin clamping
## so corners NEVER fold into triangles/bowties even on compact world badges.
static func draw_nine_slice_2x(
	canvas: CanvasItem,
	key: String,
	rect: Rect2,
	tint: Color,
	m_l: float,
	m_t: float,
	m_r: float,
	m_b: float,
) -> bool:
	var tex := texture(key)
	if tex == null or rect.size.x <= 1.0 or rect.size.y <= 1.0:
		return false
	var scaled_sz := rect.size * 2.0
	var ml := minf(m_l, scaled_sz.x * 0.44)
	var mr := minf(m_r, scaled_sz.x * 0.44)
	var mt := minf(m_t, scaled_sz.y * 0.44)
	var mb := minf(m_b, scaled_sz.y * 0.44)
	var cache_key := "%s|%s|%d|%d|%d|%d" % [
		key,
		tint.to_html(true),
		int(round(ml)),
		int(round(mt)),
		int(round(mr)),
		int(round(mb)),
	]
	var sb: StyleBoxTexture = _nine_box_cache.get(cache_key) as StyleBoxTexture
	if sb == null:
		sb = StyleBoxTexture.new()
		sb.texture = tex
		sb.texture_margin_left = ml
		sb.texture_margin_top = mt
		sb.texture_margin_right = mr
		sb.texture_margin_bottom = mb
		sb.modulate_color = tint
		_nine_box_cache[cache_key] = sb
	canvas.draw_set_transform(rect.position, 0.0, Vector2(0.5, 0.5))
	canvas.draw_style_box(sb, Rect2(Vector2.ZERO, scaled_sz))
	canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	return true


## Draws the 9-slice Cozy customer mood capsule (never folds at compact sizes).
static func draw_nine_slice_pill(
	canvas: CanvasItem,
	rect: Rect2,
	tint: Color,
	fallback_bevel: Color,
	fallback_border: Color = Color(0, 0, 0, 0),
) -> void:
	if draw_nine_slice_2x(canvas, "mood_badge_pill", rect, tint, 24.0, 14.0, 24.0, 18.0):
		return
	var r := maxi(4, int(round(rect.size.y * 0.48)))
	draw_cozy_pill(canvas, rect, tint, fallback_bevel, fallback_border, r, 3, 2)


## Draws the 9-slice Cozy furniture world tag plaque (art/ui/hud/world/world_tag_pill.9.png).
static func draw_world_tag_pill(canvas: CanvasItem, rect: Rect2) -> void:
	if draw_nine_slice_2x(canvas, "world_tag_pill", rect, Color.WHITE, 26.0, 16.0, 26.0, 20.0):
		return
	var r := maxi(6, int(round(rect.size.y * 0.42)))
	draw_cozy_pill(canvas, rect, COL_CREAM, COL_HONEY_DEEP, COL_HONEY, r, 3, 2)


## Draws a compact high-contrast Cozy chip (for ×n carry counts and radial slot numbers).
static func draw_count_chip(
	canvas: CanvasItem,
	center: Vector2,
	text: String,
	font: Font,
	font_px: int,
	focus: bool = false,
) -> void:
	if font == null or text == "":
		return
	var text_sz := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_px)
	var w := maxf(text_sz.x + 12.0, float(font_px) + 8.0)
	var h := maxf(text_sz.y + 4.0, float(font_px) + 6.0)
	var rect := Rect2(center - Vector2(w, h) * 0.5, Vector2(w, h))
	var fill := COL_COCOA if focus else COL_CREAM
	var txt_col := COL_CREAM if focus else COL_COCOA
	if not draw_nine_slice_2x(canvas, "world_count_chip", rect, fill, 18.0, 11.0, 18.0, 13.0):
		var bevel := Color("3D2F23") if focus else COL_SAND_DEEP
		var border := COL_GOLD if focus else COL_HONEY
		draw_cozy_pill(canvas, rect, fill, bevel, border, int(round(h * 0.45)), 2, 1)
	var ascent := font.get_ascent(font_px)
	var baseline_y := rect.position.y + (h - text_sz.y) * 0.5 + ascent - 1.5
	var tx := rect.position.x + (w - text_sz.x) * 0.5
	canvas.draw_string(font, Vector2(tx, baseline_y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_px, txt_col)
