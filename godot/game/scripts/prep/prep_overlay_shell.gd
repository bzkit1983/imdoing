extends CanvasLayer
## PauseChrome-style translucent overlay for Interactive Prep Phase.
## Keeps the live shop & actors running in the background (no SceneTree pause).

const UiFont = preload("res://scripts/ui_font.gd")
const PauseChrome = preload("res://scripts/pause/pause_chrome.gd")

signal closed

var host: Node = null
var _open: bool = false
var _mode: String = ""  ## "menu" | "confirm" | "info" | "picker"
var _items: Array = []
var _focus: int = 0
var _on_confirm: Callable = Callable()
var _on_pick: Callable = Callable()
var _stick_armed: bool = true
const STICK_DEAD := 0.55

var _shade: ColorRect
var _panel: PanelContainer
var _title: Label
var _body: Label
var _scroll: ScrollContainer
var _list_box: VBoxContainer
var _hint: Label
var _btns: Array[Button] = []


func setup(day_host: Node) -> void:
	host = day_host
	layer = 55
	visible = false
	_build_ui()


func is_open() -> bool:
	return _open


func close_overlay() -> void:
	if not _open:
		return
	_open = false
	visible = false
	_mode = ""
	_items.clear()
	_on_confirm = Callable()
	_on_pick = Callable()
	closed.emit()


func open_menu(title_text: String, body_text: String, entries: Array, on_pick: Callable) -> void:
	_mode = "menu"
	_items = entries
	_on_pick = on_pick
	_focus = 0
	_show_panel(title_text, body_text)
	_rebuild_buttons()


func open_confirm(title_text: String, body_text: String, on_confirm: Callable) -> void:
	_mode = "confirm"
	_on_confirm = on_confirm
	_items = [
		{"id": "yes", "label": Loc.t("prep.world.confirm_yes")},
		{"id": "no", "label": Loc.t("prep.world.confirm_no")},
	]
	_focus = 0
	_show_panel(title_text, body_text)
	_rebuild_buttons()


func open_info(title_text: String, body_text: String) -> void:
	_mode = "info"
	_items = [
		{"id": "ok", "label": Loc.t("prep.world.ok")},
	]
	_focus = 0
	_show_panel(title_text, body_text)
	_rebuild_buttons()


func _show_panel(title_text: String, body_text: String) -> void:
	_title.text = title_text
	_body.text = body_text
	_body.visible = body_text != ""
	_hint.text = Loc.t("prep.world.overlay_hint")
	_open = true
	visible = true


func _build_ui() -> void:
	_shade = ColorRect.new()
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.color = Color(0.05, 0.04, 0.03, 0.36)
	_shade.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_shade)

	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)

	_panel = PanelContainer.new()
	_panel.custom_minimum_size = Vector2(520, 0)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("faf3e3")
	sb.border_color = PauseChrome.COL_COCOA
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(16)
	sb.set_content_margin_all(24)
	_panel.add_theme_stylebox_override("panel", sb)
	center.add_child(_panel)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 12)
	_panel.add_child(vbox)

	_title = Label.new()
	UiFont.apply_title_bold(_title, 26)
	_title.add_theme_color_override("font_color", PauseChrome.COL_COCOA)
	vbox.add_child(_title)

	_body = Label.new()
	_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiFont.apply_label(_body, 19)
	_body.add_theme_color_override("font_color", PauseChrome.COL_TAUPE)
	vbox.add_child(_body)

	_scroll = ScrollContainer.new()
	_scroll.custom_minimum_size = Vector2(0, 260)
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.follow_focus = true
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	vbox.add_child(_scroll)

	_list_box = VBoxContainer.new()
	_list_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list_box.add_theme_constant_override("separation", 8)
	_scroll.add_child(_list_box)

	_hint = Label.new()
	UiFont.apply_label(_hint, 16)
	_hint.add_theme_color_override("font_color", PauseChrome.COL_TAUPE)
	vbox.add_child(_hint)


func _rebuild_buttons() -> void:
	for c in _list_box.get_children():
		c.queue_free()
	_btns.clear()
	for i in _items.size():
		var item: Dictionary = _items[i]
		var btn := Button.new()
		btn.text = String(item.get("label", ""))
		btn.custom_minimum_size = Vector2(0, 40)
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		UiFont.apply_button(btn, 20)
		var idx := i
		btn.pressed.connect(func() -> void: _activate(idx))
		_list_box.add_child(btn)
		_btns.append(btn)
	_refresh_focus()


func _refresh_focus() -> void:
	if _btns.is_empty():
		return
	_focus = clampi(_focus, 0, _btns.size() - 1)
	for i in _btns.size():
		var b := _btns[i]
		var sb := StyleBoxFlat.new()
		sb.set_corner_radius_all(10)
		sb.set_content_margin_all(10)
		if i == _focus:
			sb.bg_color = Color("f6d55c")
			sb.border_color = PauseChrome.COL_COCOA
			sb.set_border_width_all(2)
		else:
			sb.bg_color = Color("efe5cf")
			sb.border_color = Color("cbbca0")
			sb.set_border_width_all(1)
		b.add_theme_stylebox_override("normal", sb)
		b.add_theme_stylebox_override("hover", sb)
		b.add_theme_stylebox_override("pressed", sb)
		b.add_theme_stylebox_override("focus", sb)
		b.add_theme_color_override("font_color", PauseChrome.COL_COCOA)
	if _scroll != null and _focus >= 0 and _focus < _btns.size():
		_scroll.call_deferred("ensure_control_visible", _btns[_focus])


func _activate(idx: int) -> void:
	if idx < 0 or idx >= _items.size():
		return
	var item: Dictionary = _items[idx]
	var id := String(item.get("id", ""))
	if _mode == "info":
		close_overlay()
		return
	if _mode == "confirm":
		var cb := _on_confirm
		close_overlay()
		if id == "yes" and cb.is_valid():
			cb.call()
		return
	var pick_cb := _on_pick
	close_overlay()
	if pick_cb.is_valid():
		pick_cb.call(item)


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
	_refresh_focus()


func _unhandled_input(event: InputEvent) -> void:
	if not _open:
		return
	## Left stick is handled with recenter hysteresis in _process(); ignore JoypadMotion here
	## so one stick deflect never double-steps via MOVE_UP/DOWN or ui_up/down.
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
		close_overlay()
		get_viewport().set_input_as_handled()
