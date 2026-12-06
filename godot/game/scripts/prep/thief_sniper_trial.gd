extends CanvasLayer

signal exited

const Store := preload("res://scripts/prep/thief_sniper_store.gd")
const Reticle := preload("res://scripts/prep/thief_sniper_reticle.gd")
const Aisles := preload("res://scripts/prep/thief_sniper_aisles.gd")
const UiFont := preload("res://scripts/ui_font.gd")
const AMMO := 8
const PASS_SCORE := 550
const ROUND_SECONDS := 180.0
const PRACTICE_SECONDS := 20.0
const PAD_DEAD_ZONE := 0.18
const PAD_AIM_SPEED := 1.9
const PAD_ZOOM_SPEED := 0.65
const TRIGGER_THRESHOLD := 0.55
const SCOPE_SWAY_LIMIT := Vector2(14.0, 11.0)
const SCOPE_SWAY_RESPONSE := 5.0
const THIEF_STARTS := [2.0, 26.0, 56.0, 75.0, 96.0, 124.0, 149.0]
const THIEF_DURATIONS := [17.0, 16.0, 15.0, 14.0, 14.0, 15.0, 28.0]
const GUEST_STARTS := [4, 6, 8, 1, 9, 11, 0, 2]
const GUEST_SPEEDS := [0.58, 0.58, 0.58, 1.05, 1.05, 1.05, 1.9, 1.9]
const TURN_PAUSE := 0.65
const QUEUE_SPEED := 1.45

enum Phase { INTRO, PRACTICE, ROUND, RESULTS }
enum Clue { TUCK = 1, LOOK = 2, DROP = 4 }

class Shopper:
	var body: AnimatableBody3D
	var route: PackedVector3Array
	var duration: float
	var age := 0.0
	var is_thief := false
	var finale := false
	var clues := 0
	var next_drop := 0.0
	var loot: Node3D
	var rest_left := 0.0
	var speed := 0.0
	var route_step := 0
	var turn_look := 0.0
	var turn_cooldown := 0.0
	var first_turn := false
	var queue_slot := -1

var _phase := Phase.INTRO
var _paused := false
var _previous_mouse_mode := Input.MOUSE_MODE_VISIBLE
var _viewport: SubViewport
var _store: Store
var _camera: Camera3D
var _practice_target: StaticBody3D
var _hud: Label
var _feedback: Label
var _reticle: Reticle
var _panel: PanelContainer
var _panel_title: Label
var _panel_details: Label
var _primary: Button
var _leave: Button
var _sound: AudioStreamPlayer
var _shopper_list: Array[Shopper] = []
var _elapsed := 0.0
var _feedback_left := 0.0
var _next_thief := 0
var _rng := RandomNumberGenerator.new()
var _aisles := Aisles.new()
var _look_offset := 0
var _sway_rng := RandomNumberGenerator.new()
var _sway := Vector2.ZERO
var _sway_target := Vector2.ZERO
var _sway_time_left := 0.0
var _score := 0
var _ammo := AMMO
var _caught := 0
var _mistakes := 0
var _pending_shot := false
var _zoom := false
var _mouse_zoom := false
var _pad_zoom := false
var _pad_trigger_held := false


func _ready() -> void:
	_previous_mouse_mode = Input.mouse_mode
	_build_view()
	_show_panel(Loc.t("prep.thief_trial.title"), _controls_text(),
		Loc.t("prep.thief_trial.start"))


func _exit_tree() -> void:
	Input.mouse_mode = _previous_mouse_mode


func _build_view() -> void:
	var root := Control.new()
	add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var display := SubViewportContainer.new()
	display.mouse_filter = Control.MOUSE_FILTER_IGNORE
	display.stretch = true
	root.add_child(display)
	display.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_viewport = SubViewport.new()
	_viewport.own_world_3d = true
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	display.add_child(_viewport)
	_store = Store.new()
	_viewport.add_child(_store)
	_store.build()
	_camera = Camera3D.new()
	_store.add_child(_camera)
	_camera.position = Vector3(0, 1.55, 2.7)
	_camera.current = true
	_sound = AudioStreamPlayer.new()
	_sound.bus = &"SFX"
	add_child(_sound)

	_hud = _label(root, 22)
	_hud.position = Vector2(24, 18)
	_feedback = _label(root, 24)
	_feedback.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_feedback.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_feedback.offset_top = -84
	_feedback.offset_bottom = -42
	_reticle = Reticle.new()
	_reticle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_reticle)
	_reticle.set_anchors_and_offsets_preset(Control.PRESET_CENTER)

	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_panel = PanelContainer.new()
	center.add_child(_panel)
	var style := StyleBoxFlat.new()
	style.bg_color = Color("#342926")
	style.set_corner_radius_all(12)
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		style.set_content_margin(side, 24)
	_panel.add_theme_stylebox_override("panel", style)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 14)
	_panel.add_child(column)
	_panel_title = _label(column, 30)
	_panel_details = _label(column, 19)
	_panel_details.custom_minimum_size.x = 360
	_panel_details.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_primary = Button.new()
	_primary.add_theme_font_override("font", UiFont.font())
	column.add_child(_primary)
	_primary.pressed.connect(_primary_pressed)
	_leave = Button.new()
	_leave.add_theme_font_override("font", UiFont.font())
	_leave.text = Loc.t("prep.thief_trial.leave")
	column.add_child(_leave)
	_leave.pressed.connect(_close)


func _label(parent: Control, font_size: int) -> Label:
	var label := Label.new()
	label.add_theme_font_override("font", UiFont.font())
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", Color("#fff2d6"))
	label.add_theme_color_override("font_outline_color", Color("#342926"))
	label.add_theme_constant_override("outline_size", 5)
	parent.add_child(label)
	return label


func _show_panel(title: String, details: String, action: String) -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_pending_shot = false
	_mouse_zoom = false
	_pad_zoom = false
	_update_zoom()
	_panel_title.text = title
	_panel_details.text = details
	_primary.text = action
	_panel.show()
	_primary.grab_focus()
	_hud.hide()
	_feedback.hide()
	_reticle.hide()


func _primary_pressed() -> void:
	if _paused:
		_paused = false
		_capture()
	else:
		_start_round(_phase == Phase.INTRO)


func _capture() -> void:
	_panel.hide()
	_hud.show()
	_feedback.show()
	_reticle.show()
	_pad_trigger_held = Controls.trigger_values().y >= TRIGGER_THRESHOLD
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _start_round(practice: bool) -> void:
	_phase = Phase.PRACTICE if practice else Phase.ROUND
	_elapsed = 0
	_next_thief = 0
	_feedback_left = 0
	_feedback.text = ""
	_score = 0
	_caught = 0
	_mistakes = 0
	_ammo = AMMO
	_camera.rotation = Vector3.ZERO
	if practice:
		_practice_target = _store.practice_target()
	else:
		_look_offset = _rng.randi_range(0, Store.SHOPPER_LOOKS.size() - 1)
		for index in GUEST_STARTS.size():
			_spawn_guest(index)
	_capture()
	_update_hud()


func _close() -> void:
	Input.mouse_mode = _previous_mouse_mode
	exited.emit()
	queue_free()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready() and not _panel.visible:
		_pause_trial()


func _pause_trial() -> void:
	_paused = true
	_show_panel(Loc.t("prep.thief_trial.paused"), _controls_text(),
		Loc.t("prep.thief_trial.resume"))


func _controls_text() -> String:
	return Loc.t("prep.thief_trial.controls") + "\n\n" + Loc.t("prep.thief_trial.pad_controls")


func _input(event: InputEvent) -> void:
	var keyboard_back: bool = event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE
	var pad_back: bool = event is InputEventJoypadButton and event.pressed and event.button_index == JOY_BUTTON_B
	var pad_pause: bool = event is InputEventJoypadButton and event.pressed and event.button_index == JOY_BUTTON_START
	if keyboard_back or pad_back or pad_pause:
		get_viewport().set_input_as_handled()
		if _panel.visible:
			if _paused:
				_primary_pressed()
			elif not pad_pause:
				_close()
		else:
			_pause_trial()
		return
	if _panel.visible:
		if event is InputEventJoypadButton and event.pressed:
			_handle_pad_menu(event.button_index)
		return
	if event is InputEventMouseMotion:
		_aim(event.screen_relative * (0.0013 if _zoom else 0.0028))
	elif event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_RIGHT:
			_mouse_zoom = event.pressed
			_update_zoom()
		elif event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			_pending_shot = true
	get_viewport().set_input_as_handled()


func _handle_pad_menu(button: JoyButton) -> void:
	match button:
		JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN:
			get_viewport().set_input_as_handled()
			if _primary.has_focus():
				_leave.grab_focus()
			else:
				_primary.grab_focus()
		JOY_BUTTON_A:
			get_viewport().set_input_as_handled()
			if _leave.has_focus():
				_close()
			else:
				_primary_pressed()


func _update_zoom() -> void:
	_zoom = _mouse_zoom or _pad_zoom
	_camera.fov = 34 if _zoom else 70
	_reticle.scoped = _zoom
	if not _zoom:
		_sway_target = Vector2.ZERO
		_sway_time_left = 0.0
		_set_sway(Vector2.ZERO)


func _update_sway(delta: float) -> void:
	if not _zoom:
		return
	_sway_time_left -= delta
	if _sway_time_left <= 0.0:
		_sway_time_left = _sway_rng.randf_range(0.32, 0.65)
		_sway_target = Vector2(_sway_rng.randf_range(-1, 1), _sway_rng.randf_range(-1, 1))
		_sway_target *= SCOPE_SWAY_LIMIT
	_set_sway(_sway.lerp(_sway_target, 1.0 - exp(-SCOPE_SWAY_RESPONSE * delta)))


func _set_sway(offset: Vector2) -> void:
	_sway = offset
	_reticle.offset_left = offset.x
	_reticle.offset_right = offset.x
	_reticle.offset_top = offset.y
	_reticle.offset_bottom = offset.y


func _aim(motion: Vector2) -> void:
	_camera.rotation.x = clampf(_camera.rotation.x - motion.y, -0.60, 0.46)
	_camera.rotation.y = clampf(_camera.rotation.y - motion.x, -1.10, 1.10)


func _update_pad_aim(stick: Vector2, triggers: Vector2, delta: float) -> void:
	var zoom_pressed := triggers.x >= TRIGGER_THRESHOLD
	if _pad_zoom != zoom_pressed:
		_pad_zoom = zoom_pressed
		_update_zoom()
	var stick_length := stick.length()
	if stick_length > PAD_DEAD_ZONE:
		var strength := inverse_lerp(PAD_DEAD_ZONE, 1.0, minf(stick_length, 1.0))
		var speed := PAD_ZOOM_SPEED if _zoom else PAD_AIM_SPEED
		_aim(stick.normalized() * strength * strength * speed * delta)
	var trigger_pressed := triggers.y >= TRIGGER_THRESHOLD
	if trigger_pressed and not _pad_trigger_held:
		_pending_shot = true
	_pad_trigger_held = trigger_pressed


func _physics_process(delta: float) -> void:
	if _panel.visible:
		return
	_update_pad_aim(Controls.right_stick_vector(), Controls.trigger_values(), delta)
	_elapsed += delta
	_feedback_left -= delta
	if _feedback_left <= 0:
		_feedback.text = ""
	if _phase == Phase.PRACTICE and _elapsed >= PRACTICE_SECONDS:
		_end_practice()
		return
	if _phase == Phase.ROUND:
		_advance_shoppers(delta)
		if _elapsed >= ROUND_SECONDS:
			_finish()
			return
	if _pending_shot:
		_pending_shot = false
		_shoot()
		if _phase == Phase.ROUND and (_ammo == 0 or _caught == THIEF_STARTS.size()):
			_finish()
			return
	_update_sway(delta)
	_update_hud()


func _advance_shoppers(delta: float) -> void:
	if _next_thief < THIEF_STARTS.size() and _elapsed >= THIEF_STARTS[_next_thief]:
		_spawn_thief(_next_thief)
		_next_thief += 1

	for index in range(_shopper_list.size() - 1, -1, -1):
		var shopper := _shopper_list[index]
		if not shopper.is_thief:
			_move_guest(shopper, delta)
			continue
		shopper.age += delta
		if shopper.age >= shopper.duration:
			_remove_shopper(index)
			continue
		_move_thief(shopper)


func _move_guest(shopper: Shopper, delta: float) -> void:
	shopper.age += delta
	if shopper.queue_slot >= 0:
		_move_queue_guest(shopper, delta)
		return
	shopper.turn_cooldown = maxf(0.0, shopper.turn_cooldown - delta)
	if shopper.rest_left > 0.0:
		shopper.rest_left -= delta
		_store.animate_shopper(shopper.body, Vector3.ZERO, shopper.turn_look)
		return
	if shopper.route_step >= shopper.route.size():
		shopper.route = _aisles.pick_route(shopper.body.position, _rng)
		shopper.route_step = 0
	var body := shopper.body
	var destination := shopper.route[shopper.route_step]
	var direction := body.position.direction_to(destination)
	body.position = body.position.move_toward(destination, shopper.speed * delta)
	_store.animate_shopper(body, direction, 0.0, shopper.speed)
	if not body.position.is_equal_approx(destination):
		return
	shopper.route_step += 1
	# Fast customers can turn back after crossing the front aisle. The visible look
	# and short stop give the player a chance to wait before firing.
	var can_turn := (shopper.speed >= 1.9 and shopper.turn_cooldown <= 0.0
		and destination.z > -4.0 and absf(direction.x) > 0.9)
	if can_turn and (shopper.first_turn or _rng.randf() < 0.45):
		var back_to := Vector3(-signf(direction.x) * 7.0, 0, destination.z)
		shopper.route = PackedVector3Array([back_to])
		shopper.route_step = 0
		shopper.rest_left = TURN_PAUSE
		shopper.turn_look = -signf(direction.x) * 0.95
		shopper.turn_cooldown = 13.0
		shopper.first_turn = false
	elif shopper.route_step >= shopper.route.size():
		shopper.turn_look = 0.0
		shopper.rest_left = _rng.randf_range(2.0, 6.2)


func _move_queue_guest(shopper: Shopper, delta: float) -> void:
	var offset := shopper.queue_slot * 1.22
	var start_x := 5.2 + offset
	var advance_x := 3.72 + offset
	var step := 18.0 + shopper.queue_slot * 0.32
	var leave := 22.1 + shopper.queue_slot * 0.28
	var target_x := start_x
	if shopper.age >= step and shopper.age < leave:
		target_x = advance_x
	var direction := Vector3(signf(target_x - shopper.body.position.x), 0, 0)
	shopper.body.position.x = move_toward(shopper.body.position.x, target_x, QUEUE_SPEED * delta)
	var glance := -0.8 if shopper.age >= step - TURN_PAUSE and shopper.age < step else 0.0
	_store.animate_shopper(shopper.body, direction, glance, QUEUE_SPEED)


func _move_thief(shopper: Shopper) -> void:
	var progress := shopper.age / shopper.duration
	var moving := true
	if shopper.finale:
		moving = progress < 0.57 or progress >= 0.85
		progress = progress / 0.57 * 0.75 if progress < 0.57 else 0.75 + maxf(progress - 0.85, 0.0) / 0.15 * 0.25
	var segment := minf(progress * (shopper.route.size() - 1), shopper.route.size() - 1.001)
	var start := shopper.route[int(segment)]
	var end := shopper.route[int(segment) + 1]
	shopper.body.position = start.lerp(end, fposmod(segment, 1.0))
	var glance := 0.0
	if shopper.clues & Clue.LOOK:
		var glance_time := fposmod(shopper.age, 4.5)
		if glance_time < 1.0:
			glance = sin(glance_time * TAU) * 0.95
	_store.animate_shopper(shopper.body, end - start if moving else Vector3.ZERO, glance)
	_animate_clues(shopper)


func _animate_clues(shopper: Shopper) -> void:
	if shopper.clues & Clue.TUCK:
		var tuck := fposmod(shopper.age, 3.7)
		var reveal := sin(clampf(tuck / 1.5, 0.0, 1.0) * PI)
		shopper.loot.position = Vector3(-0.16, 1.05 + reveal * 0.28, 0.20 + reveal * 0.23)
		if shopper.finale and shopper.age >= 18.0:
			shopper.loot.position = Vector3(-0.16, lerpf(1.25, 0.12,
				clampf((shopper.age - 18.0) / 5.0, 0, 1)), 0.50)
	if (shopper.clues & Clue.DROP) and shopper.age >= shopper.next_drop:
		_store.drop_clue(shopper.body.position + Vector3(0.32, 1.1, 0.42))
		shopper.next_drop += _rng.randf_range(4.3, 5.8)


func _spawn_thief(index: int) -> void:
	var shopper := Shopper.new()
	shopper.is_thief = true
	shopper.duration = THIEF_DURATIONS[index]
	shopper.finale = index == THIEF_STARTS.size() - 1
	# Each nonzero bit combination is playable. The finale always has loose goods.
	shopper.clues = _rng.randi_range(1, 7)
	if shopper.finale:
		shopper.clues |= Clue.TUCK
	var look := _rng.randi_range(0, Store.SHOPPER_LOOKS.size() - 1)
	shopper.body = _store.shopper(look, _rng.randf() < 0.33)
	if shopper.clues & Clue.TUCK:
		shopper.loot = _store.tucked_loot(shopper.body)
	shopper.next_drop = _rng.randf_range(3.0, 4.4)
	if shopper.finale:
		shopper.route = PackedVector3Array([Vector3(-7.9, 0, -8.2), Vector3(-0.6, 0, -8.2),
			Vector3(-0.6, 0, -5.4), Vector3(5.1, 0, -5.4), Vector3(7.8, 0, -5.4)])
		_spawn_finale_queue()
	else:
		shopper.route = _pick_thief_route(index)
	shopper.body.position = shopper.route[0]
	_shopper_list.append(shopper)


func _pick_thief_route(index: int) -> PackedVector3Array:
	var side := -1.0 if _rng.randf() < 0.5 else 1.0
	var cover_roll := _rng.randf()
	if cover_roll < 0.55:
		var depth := _rng.randf_range(-8.9, -7.9)
		if index >= 2 and _rng.randf() < 0.4:
			depth = _rng.randf_range(-11.8, -11.15)
		var hide_at := Vector3(-side * _rng.randf_range(3.65, 4.15), 0, depth)
		if _rng.randf() < 0.5:
			hide_at.x = -hide_at.x
		return PackedVector3Array([Vector3(-side * 7.8, 0, depth), hide_at, hide_at,
			Vector3(0, 0, depth), Vector3(side * 7.8, 0, depth)])
	if cover_roll < 0.95:
		var guests: Array[Shopper] = []
		for shopper in _shopper_list:
			if not shopper.is_thief and absf(shopper.body.position.x) <= 4.2 and shopper.body.position.z > -4.75:
				guests.append(shopper)
		if not guests.is_empty():
			var guest := guests[_rng.randi_range(0, guests.size() - 1)]
			var observer := _camera.position
			var depth := _rng.randf_range(-5.75, -5.45)
			var hide_at := observer.lerp(guest.body.position,
				(depth - observer.z) / (guest.body.position.z - observer.z))
			hide_at.y = 0
			guest.rest_left = maxf(guest.rest_left, THIEF_DURATIONS[index] * 0.64)
			return PackedVector3Array([Vector3(-side * 7.8, 0, depth), hide_at, hide_at,
				Vector3(side * 6.7, 0, depth), Vector3(side * 7.8, 0, depth)])
	var depth := _rng.randf_range(-5.75, -5.38)
	return PackedVector3Array([Vector3(-side * 7.8, 0, depth),
		Vector3(_rng.randf_range(-1.5, 1.5), 0, depth), Vector3(side * 7.8, 0, depth)])


func _spawn_guest(index: int) -> void:
	var shopper := Shopper.new()
	shopper.speed = GUEST_SPEEDS[index]
	var look := posmod(index + _look_offset, Store.SHOPPER_LOOKS.size())
	shopper.body = _store.shopper(look, _rng.randf() < 0.33)
	shopper.rest_left = _rng.randf_range(1.5, 5.5)
	shopper.body.position = _aisles.waypoint(GUEST_STARTS[index])
	if index == GUEST_STARTS.size() - 1:
		shopper.first_turn = true
		shopper.rest_left = 0.5
		shopper.route = PackedVector3Array([_aisles.waypoint(1)])
	_shopper_list.append(shopper)


func _spawn_finale_queue() -> void:
	for slot in range(2):
		var guest := Shopper.new()
		guest.queue_slot = slot
		var look := _rng.randi_range(0, Store.SHOPPER_LOOKS.size() - 1)
		guest.body = _store.shopper(look, true)
		guest.body.position = Vector3(7.75, 0, -3.25 + slot * 0.46)
		_shopper_list.append(guest)


func _remove_shopper(index: int) -> void:
	var body := _shopper_list[index].body
	body.collision_layer = 0
	body.queue_free()
	_shopper_list.remove_at(index)


func _shoot() -> void:
	if _phase == Phase.ROUND:
		if _ammo <= 0:
			return
		_ammo -= 1
	var center := _shot_position()
	var origin := _camera.project_ray_origin(center)
	var end := origin + _camera.project_ray_normal(center) * 30.0
	var query := PhysicsRayQueryParameters3D.create(origin, end)
	var hit := _camera.get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		_store.impact(hit.position)
	if _phase == Phase.PRACTICE:
		if not hit.is_empty() and hit.collider == _practice_target:
			_end_practice()
			_show_feedback(Loc.t("prep.thief_trial.practice_hit"), 640.0)
		return
	if not hit.is_empty():
		for index in _shopper_list.size():
			var shopper := _shopper_list[index]
			if shopper.body != hit.collider:
				continue
			if shopper.is_thief:
				_score += 100
				_caught += 1
				_store.recover_goods(shopper.body.position)
				_remove_shopper(index)
				_show_feedback(Loc.t("prep.thief_trial.caught"), 740.0, 3 if shopper.finale else 1)
			else:
				_score -= 75
				_mistakes += 1
				_show_feedback(Loc.t("prep.thief_trial.mistake"), 225.0)
			return
	_show_feedback(Loc.t("prep.thief_trial.miss"), 340.0)


func _shot_position() -> Vector2:
	var view_size := _viewport.get_visible_rect().size
	var overlay := _reticle.get_parent() as Control
	if overlay.size.x <= 0.0 or overlay.size.y <= 0.0:
		return view_size * 0.5
	return view_size * (Vector2(0.5, 0.5) + _sway / overlay.size)


func _show_feedback(message: String, pitch: float, pulses: int = 1) -> void:
	_feedback.text = message
	_feedback_left = 1.2
	var bytes := PackedByteArray()
	bytes.resize(pulses * 4800)
	for pulse in range(pulses):
		for index in range(1100):
			var time := float(index) / 1100.0
			var wave := sin(TAU * (pitch + pulse * 90.0) * index / 22050.0) * (1.0 - time)
			bytes.encode_s16((pulse * 2400 + index) * 2, roundi(wave * 5900.0))
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 22050
	clip.data = bytes
	_sound.stream = clip
	_sound.play()


func _end_practice() -> void:
	_practice_target.collision_layer = 0
	_practice_target.queue_free()
	_start_round(false)


func _update_hud() -> void:
	if _phase == Phase.PRACTICE:
		_hud.text = Loc.t("prep.thief_trial.practice", [ceili(PRACTICE_SECONDS - _elapsed)])
	else:
		_hud.text = Loc.t("prep.thief_trial.hud",
			[ceili(ROUND_SECONDS - _elapsed), _ammo, _score, _caught, THIEF_STARTS.size()])


func _finish() -> void:
	_phase = Phase.RESULTS
	while not _shopper_list.is_empty():
		_remove_shopper(_shopper_list.size() - 1)
	var outcome := Loc.t("prep.thief_trial.pass") if _score >= PASS_SCORE else Loc.t("prep.thief_trial.fail")
	_show_panel(outcome, Loc.t("prep.thief_trial.results",
		[_score, PASS_SCORE, _caught, THIEF_STARTS.size(), _mistakes, _ammo]),
		Loc.t("prep.thief_trial.retry"))
