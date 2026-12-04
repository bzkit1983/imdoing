extends CanvasLayer
## Title screen & start menu.
## Full-screen background (art/ui/title_bg.jpg) with centered PauseChrome pill buttons:
## - No save: Start New Game
## - Has save: Continue Game, Clear Save (with confirmation)

const UiFont = preload("res://scripts/ui_font.gd")
const PauseChrome = preload("res://scripts/pause/pause_chrome.gd")

const BG_PATH := "res://art/ui/title_bg.jpg"
const STICK_DEAD := 0.55

var host: Node = null
var _open: bool = false
var _has_save: bool = false
var _confirming_clear: bool = false
var _focus: int = 0
var _stick_armed: bool = true

var _bg: TextureRect
var _menu_box: VBoxContainer
var _confirm_panel: PanelContainer
var _confirm_title: Label
var _confirm_body: Label
var _confirm_box: VBoxContainer
var _hint: Label
var _btns: Array[Button] = []
var _actions: Array[String] = []


func setup(day_host: Node, has_save: bool) -> void:
	host = day_host
	_has_save = has_save
	layer = 70
	_build_ui()
	open_title(has_save)


func is_open() -> bool:
	return _open


func open_title(has_save: bool) -> void:
	_has_save = has_save
	_confirming_clear = false
	_focus = 0
	_stick_armed = true
	_open = true
	visible = true
	_rebuild_view()


func close_title() -> void:
	_open = false
	visible = false


func _load_bg_texture() -> Texture2D:
	if ResourceLoader.exists(BG_PATH):
		var res := load(BG_PATH)
		if res is Texture2D:
			return res
	var img := Image.new()
	if img.load(ProjectSettings.globalize_path(BG_PATH)) == OK:
		return ImageTexture.create_from_image(img)
	return null


func _build_ui() -> void:
	_bg = TextureRect.new()
	_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_bg.texture = _load_bg_texture()
	add_child(_bg)

	var shade := ColorRect.new()
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.color = Color(0.04, 0.03, 0.02, 0.28)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)

	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)

	_menu_box = VBoxContainer.new()
	_menu_box.custom_minimum_size = Vector2(340, 0)
	_menu_box.add_theme_constant_override("separation", 14)
	center.add_child(_menu_box)

	_confirm_panel = PanelContainer.new()
	_confirm_panel.custom_minimum_size = Vector2(460, 0)
	_confirm_panel.visible = false
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("faf3e3")
	sb.border_color = PauseChrome.COL_COCOA
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(16)
	sb.set_content_margin_all(24)
	_confirm_panel.add_theme_stylebox_override("panel", sb)
	center.add_child(_confirm_panel)

	var cv := VBoxContainer.new()
	cv.add_theme_constant_override("separation", 12)
	_confirm_panel.add_child(cv)

	_confirm_title = Label.new()
	UiFont.apply_title_bold(_confirm_title, 26)
	_confirm_title.add_theme_color_override("font_color", PauseChrome.COL_COCOA)
	cv.add_child(_confirm_title)

	_confirm_body = Label.new()
	_confirm_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiFont.apply_label(_confirm_body, 19)
	_confirm_body.add_theme_color_override("font_color", PauseChrome.COL_TAUPE)
	cv.add_child(_confirm_body)

	_confirm_box = VBoxContainer.new()
	_confirm_box.add_theme_constant_override("separation", 10)
	cv.add_child(_confirm_box)

	_hint = Label.new()
	_hint.visible = false
	add_child(_hint)


func _rebuild_view() -> void:
	for c in _menu_box.get_children():
		c.queue_free()
	for c in _confirm_box.get_children():
		c.queue_free()
	_btns.clear()
	_actions.clear()

	if _confirming_clear:
		_menu_box.visible = false
		_confirm_panel.visible = true
		_confirm_title.text = Loc.t("title.clear_confirm_title")
		_confirm_body.text = Loc.t("title.clear_confirm_body")
		_add_pill(_confirm_box, Loc.t("prep.world.confirm_yes"), "confirm_clear_yes")
		_add_pill(_confirm_box, Loc.t("prep.world.confirm_no"), "confirm_clear_no")
		_focus = 1
	else:
		_menu_box.visible = true
		_confirm_panel.visible = false
		if _has_save:
			_add_pill(_menu_box, Loc.t("title.continue"), "continue")
			_add_pill(_menu_box, Loc.t("title.clear_save"), "clear_save")
		else:
			_add_pill(_menu_box, Loc.t("title.new_game"), "new_game")
		_focus = 0
	_refresh_focus()


func _add_pill(parent: Control, label_text: String, action_id: String) -> void:
	var btn := Button.new()
	btn.text = label_text
	btn.custom_minimum_size = Vector2(320, 52)
	btn.alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiFont.apply_button(btn, 24)
	var idx := _btns.size()
	btn.pressed.connect(func() -> void: _activate(idx))
	parent.add_child(btn)
	_btns.append(btn)
	_actions.append(action_id)


func _refresh_focus() -> void:
	if _btns.is_empty():
		return
	_focus = clampi(_focus, 0, _btns.size() - 1)
	for i in _btns.size():
		var b := _btns[i]
		var sb := StyleBoxFlat.new()
		sb.set_corner_radius_all(26)
		sb.set_content_margin_all(10)
		if i == _focus:
			sb.bg_color = Color("f6d55c")
			sb.border_color = PauseChrome.COL_COCOA
			sb.set_border_width_all(3)
		else:
			sb.bg_color = Color("faf3e3")
			sb.border_color = PauseChrome.COL_COCOA
			sb.set_border_width_all(2)
		b.add_theme_stylebox_override("normal", sb)
		b.add_theme_stylebox_override("hover", sb)
		b.add_theme_stylebox_override("pressed", sb)
		b.add_theme_stylebox_override("focus", sb)
		b.add_theme_color_override("font_color", PauseChrome.COL_COCOA)


func _activate(idx: int) -> void:
	if idx < 0 or idx >= _actions.size():
		return
	var act := _actions[idx]
	SfxBus.play("sfx_ui_confirm")
	match act:
		"continue":
			close_title()
			if host != null and host.has_method("on_title_continue"):
				host.call("on_title_continue")
		"new_game":
			close_title()
			if host != null and host.has_method("on_title_new_game"):
				host.call("on_title_new_game")
		"clear_save":
			_confirming_clear = true
			_rebuild_view()
		"confirm_clear_yes":
			if host != null and host.state != null and host.state.has_method("delete_save"):
				host.state.delete_save()
			_has_save = false
			_confirming_clear = false
			_rebuild_view()
		"confirm_clear_no":
			_confirming_clear = false
			_rebuild_view()


func _process(_delta: float) -> void:
	if not _open or _btns.is_empty():
		return
	var ay := Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)
	if absf(ay) < 0.25:
		_stick_armed = true
	elif _stick_armed and absf(ay) >= STICK_DEAD:
		_stick_armed = false
		_step_focus(1 if ay > 0.0 else -1)


func _step_focus(delta: int) -> void:
	if _btns.is_empty():
		return
	_focus = posmod(_focus + delta, _btns.size())
	SfxBus.play("sfx_ui_move")
	_refresh_focus()


func _unhandled_input(event: InputEvent) -> void:
	if not _open:
		return
	if event is InputEventJoypadMotion:
		get_viewport().set_input_as_handled()
		return
	if not event.is_pressed() or event.is_echo():
		return
	if event.is_action_pressed(Controls.MOVE_UP) or event.is_action_pressed(Controls.BAG_SLOT_UP) or event.is_action_pressed("ui_up"):
		_step_focus(-1)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed(Controls.MOVE_DOWN) or event.is_action_pressed(Controls.BAG_SLOT_DOWN) or event.is_action_pressed("ui_down"):
		_step_focus(1)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed(Controls.INTERACT) or event.is_action_pressed("ui_accept"):
		_activate(_focus)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed(Controls.CANCEL) or event.is_action_pressed("ui_cancel"):
		if _confirming_clear:
			SfxBus.play("sfx_ui_cancel")
			_confirming_clear = false
			_rebuild_view()
		get_viewport().set_input_as_handled()
