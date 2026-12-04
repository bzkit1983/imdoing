extends Label
## Centered Cozy world-space tag plaque for store fixtures (restock racks, cooked stall, fish tank).
## Remains a Label subclass so existing fixture scripts keep setting `label.text` / `label.visible`.
## Reskin all world tags at once by overwriting `art/ui/hud/world/world_tag_pill.9.png`.

const UiFont = preload("res://scripts/ui_font.gd")
const HudChromeArt = preload("res://scripts/ui/hud_chrome_art.gd")

var anchor_pos: Vector2 = Vector2.ZERO
var _bg: Control
var _last_text: String = "\u0001"


class _PillBackdrop extends Control:
	func _draw() -> void:
		var host := get_parent() as Label
		if host == null or host.text.strip_edges() == "":
			return
		HudChromeArt.draw_world_tag_pill(self, Rect2(Vector2.ZERO, size))


func setup_tag(p_anchor: Vector2, initial_text: String = "") -> void:
	anchor_pos = p_anchor
	z_index = 4
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiFont.apply_label(self, 15)
	add_theme_color_override("font_color", HudChromeArt.COL_COCOA)
	add_theme_color_override("font_outline_color", Color(0, 0, 0, 0))
	add_theme_constant_override("outline_size", 0)
	var pad := StyleBoxEmpty.new()
	pad.content_margin_left = 11.0
	pad.content_margin_right = 11.0
	pad.content_margin_top = 4.0
	pad.content_margin_bottom = 6.0
	add_theme_stylebox_override("normal", pad)
	if _bg == null:
		_bg = _PillBackdrop.new()
		_bg.name = "TagPillBg"
		_bg.show_behind_parent = true
		_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_bg.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(_bg)
	text = initial_text
	_sync_layout()


func _ready() -> void:
	resized.connect(_recenter)
	_sync_layout()


func _process(_delta: float) -> void:
	if text != _last_text:
		_sync_layout()


func _sync_layout() -> void:
	_last_text = text
	var empty := text.strip_edges() == ""
	if _bg != null:
		_bg.visible = not empty
		_bg.queue_redraw()
	if not empty:
		reset_size()
	_recenter()


func _recenter() -> void:
	var sz := get_combined_minimum_size()
	if sz.x > 1.0 and sz.y > 1.0:
		size = sz
	position = Vector2(
		round(anchor_pos.x - size.x * 0.5),
		round(anchor_pos.y - size.y * 0.5),
	)
	if _bg != null:
		_bg.queue_redraw()
