extends CanvasLayer

signal exited

const Round = preload("res://scripts/prep/can_defense_round.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const PREFIX := "prep.can_defense."
const TOWER_COLORS := [Color("ca6a52"), Color("478aab"), Color("b184ca")]

class Board extends Control:
	var match_round: Round
	var cursor := Vector2(87, 117)
	var buying := false
	var purchase_kind := Round.Cannon.CAN
	var moving: Round.Tower
	var bursts: Array[Dictionary] = []

	func _draw() -> void:
		if match_round == null:
			return
		draw_set_transform(Vector2.ZERO, 0.0, size / Round.MAP.size)
		draw_rect(Round.MAP, Color("72938c"))
		for y in range(0, 320, 20):
			for x in range(0, 640, 20):
				if int((x + y) / 20.0) % 2 == 0:
					draw_rect(Rect2(x, y, 20, 20), Color("7d9e93"))
		var path := PackedVector2Array(Round.ROUTE)
		draw_polyline(path, Color("9c805b"), Round.ROAD_HALF * 2.0 + 6.0)
		for point in path:
			draw_circle(point, Round.ROAD_HALF + 3.0, Color("9c805b"))
		draw_polyline(path, Color("edd2a2"), Round.ROAD_HALF * 2.0)
		for point in path:
			draw_circle(point, Round.ROAD_HALF, Color("edd2a2"))
		var bridge := Rect2(Round.CROSSING - Vector2(24, Round.ROAD_HALF), Vector2(48, Round.ROAD_HALF * 2.0))
		draw_rect(bridge, Color("f4dfb7"))
		for rail_y in [bridge.position.y, bridge.end.y - 3.0]:
			draw_rect(Rect2(Vector2(bridge.position.x, rail_y), Vector2(bridge.size.x, 3)), Color("765646"))
		for i in range(path.size() - 1):
			var start := path[i]
			var finish := path[i + 1]
			var direction := start.direction_to(finish)
			for step in range(23, int(start.distance_to(finish)), 26):
				var tip := start + direction * step
				if is_zero_approx(direction.x) and bridge.grow(5).has_point(tip):
					continue
				draw_colored_polygon(PackedVector2Array([tip, tip - direction * 6.0 + direction.orthogonal() * 3.0,
					tip - direction * 6.0 - direction.orthogonal() * 3.0]), Color("ba996e"))
		for shelf: Rect2 in Round.SHELVES:
			draw_rect(shelf, Color("765646"))
			draw_rect(Rect2(shelf.position, Vector2(shelf.size.x, 5)), Color("d4a575"))
			for x in range(6, int(shelf.size.x) - 8, 14):
				draw_rect(Rect2(shelf.position + Vector2(x, 9), Vector2(9, 9)),
					[Color("e28c6e"), Color("e9c878"), Color("8ec5a1")][x % 3])
		draw_rect(Round.TERMINALS[0], Color("367d68"))
		draw_rect(Round.TERMINALS[1], Color("a97f56"))
		var register: Rect2 = Round.TERMINALS[1]
		draw_rect(Rect2(register.position + Vector2(12, 9), Vector2(18, 13)), Color("c9eac8"))
		for tower in match_round.towers:
			if tower != moving:
				_draw_tower(tower.point, TOWER_COLORS[tower.kind])
		for walker in match_round.walkers:
			var pixel := walker.point.round()
			var shirt := Color("775277") if walker.thief else Color("3d8974")
			if walker.troublemaker:
				shirt = Color("b54e38")
				draw_circle(pixel, 10.0, Color("ffd43b"))
			draw_rect(Rect2(pixel + Vector2(-5, -1), Vector2(10, 8)), shirt)
			draw_rect(Rect2(pixel + Vector2(-4, -6), Vector2(8, 6)), Color("ffd3a0"))
			if walker.thief:
				draw_rect(Rect2(pixel + Vector2(-5, -5), Vector2(10, 3)), shirt)
			if walker.slow_remaining > 0.0:
				draw_arc(pixel, 11.0, 0.0, TAU, 16, Color("c3efff"), 1.5)
			var bar_width := 24.0 if walker.troublemaker else 14.0
			var bar_pos := pixel + Vector2(-bar_width * 0.5, -14.0)
			draw_rect(Rect2(bar_pos, Vector2(bar_width, 3)), Color("785a52"))
			draw_rect(Rect2(bar_pos, Vector2(bar_width * float(walker.hp) / walker.max_hp, 3)), Color("fff2bb"))
		for shot in match_round.shots:
			if shot.tracked != null:
				draw_rect(Rect2(shot.point.round() - Vector2(2, 4), Vector2(4, 8)),
					Color("e2bcff") if shot.kind == Round.Cannon.ICE else Color("b3efff"))
				continue
			var t := shot.age / Round.FLIGHT
			draw_arc(shot.target, Round.BLAST, 0.0, TAU, 28, Color("a54b46"), 1.0)
			var pixel := shot.origin.lerp(shot.target, t) - Vector2(0, sin(PI * t) * 23.0)
			draw_rect(Rect2(pixel.round() - Vector2(3, 3), Vector2(6, 6)), Color("ffdb77"))
		for burst in bursts:
			var strength: float = burst.time / 0.5
			var color := Color(1.0, 0.82, 0.37, strength)
			draw_arc(burst.point, Round.BLAST * (1.0 - strength * 0.4), 0.0, TAU, 24, color, 3.0)
			if burst.dual:
				for i in range(8):
					var offset := Vector2.RIGHT.rotated(i * TAU / 8.0) * (14.0 + (1.0 - strength) * 20.0)
					draw_rect(Rect2((burst.point + offset).round(), Vector2(5, 3)), color)
		if buying or moving != null:
			var valid := match_round.can_place(cursor, moving)
			var color := Color("fff2bb") if valid else Color("b84c49")
			var kind := moving.kind if moving != null else purchase_kind
			var radius := Round.cannon_range(kind)
			draw_arc(cursor, radius, 0.0, TAU, 64, color, 1.0)
			_draw_tower(cursor, color)
		draw_arc(cursor, 4.0, 0.0, TAU, 16, Color("fffdf2"), 1.0)

	func _draw_tower(point: Vector2, paint: Color) -> void:
		draw_circle(point, Round.BASE, Color("805e4c"))
		draw_rect(Rect2(point + Vector2(-7, -7), Vector2(14, 13)), paint)
		draw_rect(Rect2(point + Vector2(-5, -8), Vector2(10, 3)), Color("fff0bc"))
		draw_rect(Rect2(point + Vector2(-5, 4), Vector2(10, 2)), Color("e6c786"))


var _round := Round.new()
var _board: Board
var _header: Label
var _notice: Label
var _start: Button
var _buy: Button
var _buy_bottle: Button
var _buy_ice: Button
var _next: Button
var _retry: Button
var _back: Button
var _celebrate := 0.0
var _exiting := false


func _ready() -> void:
	layer = 64
	var background := ColorRect.new()
	background.color = Color("f7eed6")
	add_child(background)
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var layout := VBoxContainer.new()
	layout.add_theme_constant_override("separation", 6)
	background.add_child(layout)
	layout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layout.offset_left = 18
	layout.offset_right = -18
	layout.offset_top = 10
	layout.offset_bottom = -10
	var title := _label(layout, UiFont.SIZE_HEADING)
	title.text = Loc.t(PREFIX + "title")
	_header = _label(layout, UiFont.SIZE_BODY_SM)
	var aspect := AspectRatioContainer.new()
	aspect.ratio = 2.0
	aspect.size_flags_vertical = Control.SIZE_EXPAND_FILL
	layout.add_child(aspect)
	_board = Board.new()
	_board.match_round = _round
	_board.gui_input.connect(_board_input)
	aspect.add_child(_board)
	_notice = _label(layout, UiFont.SIZE_CAPTION)
	_notice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_notice.custom_minimum_size.y = 48
	var actions := HBoxContainer.new()
	actions.alignment = BoxContainer.ALIGNMENT_CENTER
	layout.add_child(actions)
	_buy = _button(actions, "buy", _toggle_buy)
	_buy_bottle = _button(actions, "buy_bottle", _toggle_buy.bind(Round.Cannon.BOTTLE))
	_buy_ice = _button(actions, "buy_ice", _toggle_buy.bind(Round.Cannon.ICE))
	_start = _button(actions, "start", _begin)
	_next = _button(actions, "next", _next_level)
	_retry = _button(actions, "retry", _restart)
	_back = _button(actions, "back", _exit)
	_refresh()


func _label(parent: Control, font_size: int) -> Label:
	var label := Label.new()
	UiFont.apply_label(label, font_size)
	label.add_theme_color_override("font_color", Color("5c4938"))
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	parent.add_child(label)
	return label


func _button(parent: Control, key: String, action: Callable) -> Button:
	var button := Button.new()
	button.focus_mode = Control.FOCUS_NONE
	button.text = Loc.t(PREFIX + key)
	button.custom_minimum_size.y = 40
	UiFont.apply_button_literal(button, UiFont.SIZE_MICRO)
	for state: String in ["normal", "hover", "pressed", "disabled"]:
		var style := StyleBoxFlat.new()
		style.bg_color = Color({"normal": "fffdf2", "hover": "ffd43b", "pressed": "f2b824", "disabled": "eae3d2"}[state])
		style.border_color = Color("dfd3b8")
		style.set_corner_radius_all(22)
		style.border_width_bottom = 4
		style.content_margin_left = 10
		style.content_margin_right = 10
		button.add_theme_stylebox_override(state, style)
	for key_name: String in ["font_color", "font_hover_color", "font_pressed_color"]:
		button.add_theme_color_override(key_name, Color("5c4938"))
	button.add_theme_color_override("font_disabled_color", Color("685747"))
	parent.add_child(button)
	button.pressed.connect(action)
	return button


func _physics_process(delta: float) -> void:
	var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	for device in Input.get_connected_joypads():
		var stick := Vector2(Input.get_joy_axis(device, JOY_AXIS_LEFT_X), Input.get_joy_axis(device, JOY_AXIS_LEFT_Y))
		if stick.length() > 0.24:
			direction = stick.limit_length()
			break
	if not direction.is_zero_approx():
		_board.cursor = (_board.cursor + direction * 220.0 * delta).clamp(Vector2.ZERO, Round.MAP.end)
	_round.tick(delta)
	_celebrate = maxf(0.0, _celebrate - delta)
	for i in range(_board.bursts.size() - 1, -1, -1):
		_board.bursts[i].time -= delta
		if _board.bursts[i].time <= 0.0:
			_board.bursts.remove_at(i)
	for point in _round.flashes:
		var dual := _round.dual_hits.has(point)
		_board.bursts.append({"point": point, "time": 0.5, "dual": dual})
		if dual:
			_celebrate = 1.5
	if _round.phase == Round.Phase.RESULT:
		_cancel_placement()
	_refresh()
	_board.queue_redraw()


func _refresh() -> void:
	_header.text = Loc.t(PREFIX + "level", [_round.level]) + "   " + Loc.t(PREFIX + "hud", [_round.wave + 1, _round.lives, _round.cash])
	var result := _round.phase == Round.Phase.RESULT
	_start.visible = _round.phase == Round.Phase.PREP
	_start.disabled = _board.moving != null or _board.buying or _round.towers.is_empty()
	_buy.visible = not result
	_buy.disabled = not _round.can_buy(Round.Cannon.CAN) or _board.moving != null
	_buy_bottle.visible = not result
	_buy_bottle.disabled = not _round.can_buy(Round.Cannon.BOTTLE) or _board.moving != null
	_buy_ice.visible = not result
	_buy_ice.disabled = not _round.can_buy(Round.Cannon.ICE) or _board.moving != null
	_next.visible = result and _round.won and _round.level < Round.STAGES.size()
	_retry.visible = result
	if result:
		var key := "won" if _round.won else "lost_lives"
		_notice.text = Loc.t(PREFIX + key)
	elif _board.buying or _board.moving != null:
		var key := "place" if _round.can_place(_board.cursor, _board.moving) else "blocked"
		_notice.text = Loc.t(PREFIX + key)
	elif _celebrate > 0.0:
		_notice.text = Loc.t(PREFIX + "combo")
	else:
		_notice.text = Loc.t(PREFIX + "prep_hint") if _round.phase == Round.Phase.PREP else (
			Loc.t(PREFIX + "wave_hint", Round.BOUNTIES)
		)


func _board_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion or event is InputEventMouseButton:
		_board.cursor = event.position / _board.size * Round.MAP.size
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_select()
		_board.accept_event()


func _input(event: InputEvent) -> void:
	if not is_instance_valid(_board):
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed and _board.moving != null:
		_board.cursor = _board.get_local_mouse_position() / _board.size * Round.MAP.size
		_drop()
		get_viewport().set_input_as_handled()
		return
	if event.is_echo() or not event.is_pressed():
		return
	if event.is_action("ui_cancel"):
		if _board.buying or _board.moving != null:
			_cancel_placement()
		else:
			_exit()
	elif event is InputEventKey and event.physical_keycode == KEY_R:
		_retry_if_finished()
	elif event is InputEventKey and event.physical_keycode == KEY_Q:
		_toggle_buy(Round.Cannon.BOTTLE)
	elif event is InputEventJoypadButton and event.button_index == JOY_BUTTON_LEFT_SHOULDER:
		_toggle_buy(Round.Cannon.BOTTLE)
	elif event is InputEventKey and event.physical_keycode == KEY_E:
		_toggle_buy()
	elif event is InputEventJoypadButton and event.button_index == JOY_BUTTON_X:
		_toggle_buy()
	elif event is InputEventKey and event.physical_keycode == KEY_F:
		_toggle_buy(Round.Cannon.ICE)
	elif event is InputEventJoypadButton and event.button_index == JOY_BUTTON_Y:
		if _round.phase == Round.Phase.RESULT:
			_retry_if_finished()
		else:
			_toggle_buy(Round.Cannon.ICE)
	elif event is InputEventJoypadButton and event.button_index == JOY_BUTTON_RIGHT_SHOULDER:
		_begin()
	elif event is InputEventKey and event.physical_keycode == KEY_ENTER:
		_begin()
	elif event is InputEventJoypadButton and event.button_index == JOY_BUTTON_A:
		_select()
	elif event.is_action("ui_accept"):
		_select()
	else:
		return
	get_viewport().set_input_as_handled()


func _select() -> void:
	if _board.buying or _board.moving != null:
		_drop()
	elif _round.phase == Round.Phase.PREP:
		for tower in _round.towers:
			if tower.point.distance_to(_board.cursor) <= Round.BASE:
				_board.moving = tower
				break


func _drop() -> void:
	if _round.place(_board.cursor, _board.moving, _board.purchase_kind):
		_cancel_placement()
	elif _board.moving != null:
		_board.moving = null


func _toggle_buy(kind: Round.Cannon = Round.Cannon.CAN) -> void:
	if _round.can_buy(kind) and _board.moving == null:
		_board.buying = not _board.buying or _board.purchase_kind != kind
		_board.purchase_kind = kind


func _cancel_placement() -> void:
	_board.buying = false
	_board.moving = null


func _next_level() -> void:
	_cancel_placement()
	_celebrate = 0.0
	_board.bursts.clear()
	_round.next_level()


func _begin() -> void:
	if _next.visible:
		_next_level()
	elif not _board.buying and _board.moving == null:
		_round.start_wave()


func _retry_if_finished() -> void:
	if _round.phase == Round.Phase.RESULT:
		_restart()


func _restart() -> void:
	_cancel_placement()
	_celebrate = 0.0
	_board.bursts.clear()
	_round.retry()


func _exit() -> void:
	if _exiting:
		return
	_exiting = true
	hide()
	set_process_input(false)
	exited.emit()
	queue_free()
