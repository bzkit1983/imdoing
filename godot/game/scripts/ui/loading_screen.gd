extends CanvasLayer
## Full-screen Loading overlay with random image pool (res://art/ui/loading/)
## and bottom PauseChrome-styled progress bar + percentage.

const UiFont = preload("res://scripts/ui_font.gd")
const PauseChrome = preload("res://scripts/pause/pause_chrome.gd")

const LOADING_DIR := "res://art/ui/loading"
const VALID_EXTS: Array[String] = ["jpg", "jpeg", "png", "webp"]

var _root: Control
var _bg: TextureRect
var _label: Label
var _pct_label: Label
var _bar: ProgressBar
var _busy: bool = false


func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	_build_ui()


func is_busy() -> bool:
	return _busy


func _build_ui() -> void:
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_root)

	_bg = TextureRect.new()
	_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_root.add_child(_bg)

	var bottom_band := ColorRect.new()
	bottom_band.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	bottom_band.offset_top = -124
	bottom_band.offset_bottom = 0
	bottom_band.color = Color(0.05, 0.04, 0.03, 0.68)
	_root.add_child(bottom_band)

	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	margin.offset_top = -108
	margin.offset_bottom = -18
	margin.offset_left = 72
	margin.offset_right = -72
	_root.add_child(margin)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 8)
	margin.add_child(vbox)

	var row := HBoxContainer.new()
	vbox.add_child(row)

	_label = Label.new()
	_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiFont.apply_title_bold(_label, 22)
	_label.add_theme_color_override("font_color", Color("fff4c2"))
	row.add_child(_label)

	_pct_label = Label.new()
	_pct_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	UiFont.apply_title_bold(_pct_label, 22)
	_pct_label.add_theme_color_override("font_color", Color("f6d55c"))
	row.add_child(_pct_label)

	_bar = ProgressBar.new()
	_bar.custom_minimum_size = Vector2(0, 22)
	_bar.min_value = 0.0
	_bar.max_value = 100.0
	_bar.value = 0.0
	_bar.show_percentage = false
	var bg_sb := StyleBoxFlat.new()
	bg_sb.bg_color = Color("faf3e3")
	bg_sb.border_color = PauseChrome.COL_COCOA
	bg_sb.set_border_width_all(2)
	bg_sb.set_corner_radius_all(11)
	var fill_sb := StyleBoxFlat.new()
	fill_sb.bg_color = Color("f6d55c")
	fill_sb.set_corner_radius_all(9)
	_bar.add_theme_stylebox_override("background", bg_sb)
	_bar.add_theme_stylebox_override("fill", fill_sb)
	vbox.add_child(_bar)


func _collect_image_paths() -> Array[String]:
	var out: Array[String] = []
	var dir := DirAccess.open(LOADING_DIR)
	if dir != null:
		dir.list_dir_begin()
		var fname := dir.get_next()
		while fname != "":
			if not dir.current_is_dir() and not fname.ends_with(".import"):
				var ext := fname.get_extension().to_lower()
				if VALID_EXTS.has(ext):
					out.append(LOADING_DIR + "/" + fname)
			fname = dir.get_next()
		dir.list_dir_end()
	if out.is_empty():
		out.append(LOADING_DIR + "/loading_01.jpg")
	return out


func _pick_random_texture() -> Texture2D:
	var paths := _collect_image_paths()
	if paths.is_empty():
		return null
	var chosen := paths[randi() % paths.size()]
	if ResourceLoader.exists(chosen):
		var res := load(chosen)
		if res is Texture2D:
			return res
	var img := Image.new()
	if img.load(ProjectSettings.globalize_path(chosen)) == OK:
		return ImageTexture.create_from_image(img)
	return null


func _set_progress(pct: float) -> void:
	var v := clampf(pct, 0.0, 100.0)
	if _bar != null:
		_bar.value = v
	if _pct_label != null:
		_pct_label.text = "%d%%" % int(round(v))


func run_transition(work: Callable, min_duration: float = 0.45) -> void:
	if _busy:
		if work.is_valid():
			work.call()
		return
	_busy = true
	_bg.texture = _pick_random_texture()
	_label.text = Loc.t("loading.label")
	_set_progress(0.0)
	_root.modulate = Color(1, 1, 1, 1)
	visible = true

	var tree := get_tree()
	if tree == null:
		if work.is_valid():
			work.call()
		visible = false
		_busy = false
		return

	## Phase 1: show loading screen and advance to ~35%
	var t1 := create_tween()
	t1.tween_method(_set_progress, 0.0, 35.0, min_duration * 0.35)
	await t1.finished

	## Phase 2: perform the actual world / phase transition
	if work.is_valid():
		work.call()
	_set_progress(75.0)
	await tree.process_frame

	## Phase 3: finish progress bar to 100% and fade out cleanly
	var t2 := create_tween()
	t2.tween_method(_set_progress, 75.0, 100.0, min_duration * 0.45)
	await t2.finished

	var fade := create_tween()
	fade.tween_property(_root, "modulate:a", 0.0, 0.18)
	await fade.finished

	visible = false
	_root.modulate = Color(1, 1, 1, 1)
	_busy = false
