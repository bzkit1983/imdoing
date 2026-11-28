extends RefCounted

const Loadout = preload("res://scripts/session/ops_loadout.gd")
const Items = preload("res://scripts/ops_items.gd")
const Icons = preload("res://scripts/ops_item_icons.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const Tasks = preload("res://scripts/session/task_catalog.gd")
const Story = preload("res://scripts/story/story_rules.gd")

var selection := Loadout.new()
var _seat_owners: Dictionary = {}
var _list_colors: Dictionary = {}


func seats(menu: CanvasLayer) -> Array:
	if SessionService.keeps_room_after_settle():
		return SeatTable.seat_ids().filter(func(seat: int) -> bool: return not SeatTable.is_frozen(seat))
	return [0, 1] if not OS.has_feature("web") and menu._local_seats > 1 else [0]


func reconcile_seats(menu: CanvasLayer) -> void:
	var active_seats := seats(menu)
	selection.keep_seats(active_seats)
	var owners := {}
	if SessionService.is_networked():
		for seat in active_seats:
			var owner := Vector2i(SeatTable.owner_peer_of(seat), SeatTable.local_index_of(seat))
			if _seat_owners.has(seat) and _seat_owners[seat] != owner:
				selection.bags.erase(seat)
			owners[seat] = owner
	_seat_owners = owners


func available(menu: CanvasLayer) -> bool:
	return (
		(not SessionService.is_networked() or SessionService.is_server())
		and not menu.tutorial_prep_restricts()
		and not menu.state.is_boss_test_scenario()
		and not (menu.demo != null and menu.demo.elite_test_active)
	)


func no_elite_available(menu: CanvasLayer) -> bool:
	var state = menu.state
	var pack_id := String(state.task_test_pack_id) if state.task_test_mode == "pack" else (
		Story.pack_id_for_slot(String(state.story_slot)) if state.task_test_mode == "off" else ""
	)
	for task in Tasks.pack_by_id(pack_id).get("tasks", []):
		if bool(task.get("requires_elite_guests", false)):
			return false
	for rows in state.active_tasks_by_seat.values():
		for row in rows:
			if row.get("status") == "active" and bool(row.get("task", {}).get("requires_elite_guests", false)):
				return false
	return true


func style_list(list: ItemList, active: bool) -> void:
	if active == (not _list_colors.is_empty()):
		return
	var colors := ["font_color", "font_hovered_color", "font_selected_color"]
	if not active:
		for name in colors:
			list.add_theme_color_override(name, _list_colors[name])
		for name in ["panel", "selected", "selected_focus"]:
			list.remove_theme_stylebox_override(name)
		_list_colors.clear()
		return
	for name in colors:
		_list_colors[name] = list.get_theme_color(name)
		list.add_theme_color_override(name, Color("5c4938"))
	var panel := StyleBoxFlat.new()
	panel.bg_color = Color("fffdf2")
	panel.border_color = Color("dfd3b8")
	panel.set_border_width_all(2)
	panel.set_corner_radius_all(20)
	panel.set_content_margin_all(12.0)
	list.add_theme_stylebox_override("panel", panel)
	var selected := StyleBoxFlat.new()
	selected.bg_color = Color("ffd43b")
	selected.set_corner_radius_all(12)
	list.add_theme_stylebox_override("selected", selected)
	list.add_theme_stylebox_override("selected_focus", selected)


func fill(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.ops_loadout.title")
	menu._info.text = Loc.t("prep.ops_loadout.hint")
	if not selection.bags.is_empty() or not selection.sodas.is_empty():
		menu._add(Loc.t("prep.ops_loadout.clear"), "ops_loadout_clear")
	if not available(menu):
		menu._info.text = Loc.t("prep.ops_loadout.unavailable")
		return
	reconcile_seats(menu)
	var active_seats := seats(menu)
	menu._add(Loc.t("prep.ops_loadout.bag"), "noop")
	for id in Items.IDS:
		_add_item(menu, id)
		for seat in active_seats:
			_add_actions(menu, id, int(seat))
	menu._add(Loc.t("prep.ops_loadout.effects"), "noop")
	for id in Loadout.SODAS:
		_add_item(menu, id)
		if id == Loadout.NO_ELITE and not no_elite_available(menu):
			menu._add(Loc.t("prep.ops_loadout.no_elite_unavailable"), "noop")
		else:
			_add_actions(menu, id, -1)


func _add_item(menu: CanvasLayer, id: String) -> void:
	menu._add(Loc.t("prep.ops_loadout.item", [
		Loc.t("ops_item.%s.name" % id), int(menu.state.ops_item_stock.get(id, 0)),
		selection.selected(id),
	]), "noop", null, Icons.texture(id) if Items.is_known(id) else null)
	menu._add(Loc.t("ops_item.%s.blurb" % id), "noop")


func _add_actions(menu: CanvasLayer, id: String, seat: int) -> void:
	var count: int = selection.selected(id) if seat < 0 else selection.bags.get(seat, []).count(id)
	var target := Loc.t("prep.ops_loadout.store") if seat < 0 else Loc.t("prep.ops_loadout.seat", [seat + 1])
	var can_add: bool = selection.selected(id) < int(menu.state.ops_item_stock.get(id, 0))
	can_add = can_add and (count == 0 if seat < 0 else selection.bags.get(seat, []).size() < Items.unlocked_count())
	if can_add:
		menu._add(Loc.t("prep.ops_loadout.add", [target, count]), "ops_loadout_change", [id, seat, 1])
	if count > 0:
		menu._add(Loc.t("prep.ops_loadout.remove", [target, count]), "ops_loadout_change", [id, seat, -1])


func change(menu: CanvasLayer, arg: Array) -> void:
	if available(menu) and (arg[1] == -1 or arg[1] in seats(menu)):
		selection.change(arg[0], arg[1], arg[2], menu.state.ops_item_stock)
	menu._refresh()


func confirm(menu: CanvasLayer, networked: bool) -> bool:
	reconcile_seats(menu)
	if selection.bags.is_empty() and selection.sodas.is_empty():
		return false
	var lines := PackedStringArray()
	for seat in selection.bags:
		var names := PackedStringArray()
		for id in Items.IDS:
			var qty: int = selection.bags[seat].count(id)
			if qty > 0:
				names.append("%s ×%d" % [Items.display_name(id), qty])
		lines.append("%s · %s" % [Loc.t("prep.ops_loadout.seat", [int(seat) + 1]), ", ".join(names)])
	if not selection.sodas.is_empty():
		var effects := PackedStringArray()
		for id in selection.sodas:
			effects.append(Loc.t("ops_item.%s.name" % id))
		lines.append("%s · %s" % [Loc.t("prep.ops_loadout.store"), ", ".join(effects)])
	menu._popup_confirm(Loc.t("prep.ops_loadout.title"), "\n".join(lines), {
		"action": "ops_loadout_open", "networked": networked, "selection": selection.snapshot(),
	})
	menu._dlg_body.add_theme_font_size_override("font_size", UiFont.px(20))
	return true


func request_open(menu: CanvasLayer, networked: bool) -> void:
	if not menu.visible or (networked and (not SessionService.is_server() or not SessionService.all_ready())):
		return
	if menu._tutorial_blocks_open():
		menu._popup_info(Loc.t("tut.gate.title"), Loc.t("tut.gate.prep"))
		return
	if not confirm(menu, networked):
		open_confirmed(menu, {"networked": networked, "selection": selection.snapshot()})


func open_confirmed(menu: CanvasLayer, pending: Dictionary) -> void:
	var networked := bool(pending["networked"])
	if not menu.visible:
		return
	if menu._tutorial_blocks_open():
		menu._popup_info(Loc.t("tut.gate.title"), Loc.t("tut.gate.prep"))
		return
	if networked and (not SessionService.is_server() or not SessionService.all_ready()):
		menu._popup_info(Loc.t("prep.msg.cant_open"), Loc.t("lobby.start_blocked"))
		return
	reconcile_seats(menu)
	if selection.snapshot() != pending["selection"]:
		menu._popup_info(Loc.t("prep.msg.cant_open"), Loc.t("prep.ops_loadout.stock_changed"))
		return
	if not networked and not menu._configure_local_seats_for_day():
		return
	if networked:
		menu.refresh_room_sheets_from_state()
	var error := selection.commit(menu.state, available(menu), no_elite_available(menu))
	if not error.is_empty():
		menu._popup_info(Loc.t("prep.msg.cant_open"), error)
		return
	var loadout := selection.snapshot()
	selection.clear()
	menu.demo._day_begin.pending_loadout = loadout
	menu.hide()
	menu.set_process_unhandled_input(false)
	if SessionService.is_networked():
		SessionService.start_run({
			"world": menu.state.to_dict(),
			"seed": int(Time.get_ticks_msec()),
			"ops_loadout": loadout,
		})
		menu.start_day.emit()
	else:
		SessionService.start_run()
