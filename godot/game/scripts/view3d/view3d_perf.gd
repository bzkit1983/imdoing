extends RefCounted
## F11／Ctrl+8 開發量測面板（3D 流暢度計畫 PR 1；docs/alpha/art-route-d-3d-view.md「效能量測」）。
## 面板關著時 begin／lap 直接返回，不計時。數字是開發用，不進 locale 表。

const WINDOW_SEC := 0.5
const FRAME_SAMPLES := 240

var active := false
var _t0 := 0
## section → [usec 總和, usec 單次最大]（目前視窗）
var _acc: Dictionary = {}
var _frames := 0
var _left := 0.0
var _frame_ms := PackedFloat32Array()
var _frame_i := 0
var _worst_ms := 0.0
## 上一個視窗的結果
var _shown: Dictionary = {}
var _shown_frames := 1
var _shown_worst := 0.0


func set_active(on: bool) -> void:
	active = on
	_acc.clear()
	_frames = 0
	_left = 0.0
	_worst_ms = 0.0
	_frame_ms.resize(0)
	_frame_i = 0


## Start timing a frame of View3D work; each lap() then charges the time since the last mark.
func begin() -> void:
	if active:
		_t0 = Time.get_ticks_usec()


func lap(section: String) -> void:
	if not active:
		return
	var now := Time.get_ticks_usec()
	var us := now - _t0
	_t0 = now
	var a: Array = _acc.get(section, [0, 0])
	a[0] = int(a[0]) + us
	a[1] = maxi(int(a[1]), us)
	_acc[section] = a


## Call once per frame. True when a new window is ready (refresh the label).
func frame(delta: float) -> bool:
	if not active:
		return false
	var ms := delta * 1000.0
	if _frame_ms.size() < FRAME_SAMPLES:
		_frame_ms.append(ms)
	else:
		_frame_ms[_frame_i] = ms
	_frame_i = (_frame_i + 1) % FRAME_SAMPLES
	_worst_ms = maxf(_worst_ms, ms)
	_frames += 1
	_left -= delta
	if _left > 0.0:
		return false
	_left = WINDOW_SEC
	_shown = _acc.duplicate(true)
	_shown_frames = maxi(_frames, 1)
	_shown_worst = _worst_ms
	_acc.clear()
	_frames = 0
	_worst_ms = 0.0
	return true


## 99th-percentile frame time over the last FRAME_SAMPLES frames, as fps ("1% low").
func one_percent_low_fps() -> float:
	if _frame_ms.is_empty():
		return 0.0
	var s := _frame_ms.duplicate()
	s.sort()
	var i := clampi(int(ceil(s.size() * 0.99)) - 1, 0, s.size() - 1)
	return 1000.0 / maxf(s[i], 0.001)


func avg_frame_ms() -> float:
	if _frame_ms.is_empty():
		return 0.0
	var t := 0.0
	for v in _frame_ms:
		t += v
	return t / float(_frame_ms.size())


## "rescan 0.12/3.40" = average per frame / worst single call, in ms.
func sections_text(order: Array) -> String:
	var parts: PackedStringArray = []
	var total := 0.0
	for sec in order:
		var a: Array = _shown.get(sec, [0, 0])
		var avg := float(a[0]) / 1000.0 / float(_shown_frames)
		total += avg
		parts.append("%s %.2f/%.2f" % [sec, avg, float(a[1]) / 1000.0])
	return "view3d %.2f ms · %s" % [total, " · ".join(parts)]


func text(view_name: String, sections: Array, counts: String, vp: Viewport) -> String:
	var lines: PackedStringArray = []
	lines.append("%d fps · 1%% low %d · avg %.1f ms · worst %.1f ms · %s" % [
		Engine.get_frames_per_second(), roundi(one_percent_low_fps()), avg_frame_ms(), _shown_worst, view_name])
	lines.append("cpu: process %.1f ms · physics %.1f ms @ %d Hz · nodes %d" % [
		Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0,
		Engine.physics_ticks_per_second,
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))])
	lines.append(sections_text(sections))
	var px := vp.get_visible_rect().size
	var win := DisplayServer.window_get_size()
	var scr := DisplayServer.window_get_current_screen()
	lines.append("gpu: %d draw · %d obj · %dk prim · window %dx%d · 3D scale %.2f · screen %d Hz ×%.1f · vsync %d" % [
		int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)),
		int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0),
		win.x, win.y, vp.scaling_3d_scale,
		roundi(DisplayServer.screen_get_refresh_rate(scr)), DisplayServer.screen_get_scale(scr),
		DisplayServer.window_get_vsync_mode()])
	lines.append("%s · canvas %dx%d" % [counts, int(px.x), int(px.y)])
	return "\n".join(lines)
