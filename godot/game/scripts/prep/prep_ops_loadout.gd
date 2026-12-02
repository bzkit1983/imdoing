extends RefCounted

const Loadout = preload("res://scripts/session/ops_loadout.gd")
const Items = preload("res://scripts/ops_items.gd")
const Icons = preload("res://scripts/ops_item_icons.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const Tasks = preload("res://scripts/session/task_catalog.gd")
const Story = preload("res://scripts/story/story_rules.gd")

var selection := Loadout.new()
var _list_colors: Dictionary = {}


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
	var colors := ["font_color", "font_hovered_color", "font_selected_color", "font_hovered_selected_color"]
	var selected_styles := ["selected", "selected_focus", "hovered_selected", "hovered_selected_focus"]
	if not active:
		for name in colors:
			list.add_theme_color_override(name, _list_colors[name])
		for name in ["panel", "hovered"] + selected_styles:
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
	var hovered := StyleBoxFlat.new()
	hovered.bg_color = Color("f7eed6")
	hovered.set_corner_radius_all(12)
	list.add_theme_stylebox_override("hovered", hovered)
	var selected := StyleBoxFlat.new()
	selected.bg_color = Color("ffd43b")
	selected.set_corner_radius_all(12)
	for name in selected_styles:
		list.add_theme_stylebox_override(name, selected)


func fill(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.ops_loadout.title")
	menu._info.text = Loc.t("prep.ops_loadout.hint")
	if not available(menu):
		menu._info.text = Loc.t("prep.ops_loadout.unavailable")
		return
	menu._add(Loc.t("prep.ops_loadout.bag"), "noop")
	for id in Items.IDS:
		_add_item(menu, id)
	menu._add(Loc.t("prep.ops_loadout.effects"), "noop")
	for id in Loadout.SODAS:
		var blocked: bool = not _item_allowed(menu, id)
		_add_item(menu, id, blocked)
	if not selection.bag.is_empty() or not selection.sodas.is_empty():
		menu._add(Loc.t("prep.ops_loadout.clear"), "ops_loadout_clear")


func _item_allowed(menu: CanvasLayer, id: String) -> bool:
	return id != Loadout.NO_ELITE or no_elite_available(menu)


func _add_item(menu: CanvasLayer, id: String, blocked: bool = false) -> void:
	var can_toggle: bool = (not blocked or selection.selected(id) == 1) and selection.can_toggle(id, menu.state.ops_item_stock)
	menu._add(Loc.t("prep.ops_loadout.item", [
		Loc.t("ops_item.%s.name" % id), int(menu.state.ops_item_stock.get(id, 0)),
		selection.selected(id),
	]), "ops_loadout_change" if can_toggle else "noop",
		id, Icons.texture(id) if Items.is_known(id) else null)
	var description := Loc.t("prep.ops_loadout.no_elite_unavailable") if blocked else Loc.t("ops_item.%s.blurb" % id)
	menu._add(description, "noop")
	if Loadout.Season.GOODS.has(id) and not Loadout.Season.has_target(id, menu.state.sellable()):
		menu._add(Loc.t("prep.ops_loadout.season_no_goods"), "noop")


func change(menu: CanvasLayer, id: String) -> void:
	if available(menu) and (_item_allowed(menu, id) or selection.selected(id) == 1):
		selection.toggle(id, menu.state.ops_item_stock)
	menu._refresh()


func confirm(menu: CanvasLayer, networked: bool) -> bool:
	if selection.bag.is_empty() and selection.sodas.is_empty():
		return false
	var lines := PackedStringArray()
	if not selection.bag.is_empty():
		var names := PackedStringArray()
		for id in selection.bag:
			names.append(Items.display_name(id))
		lines.append("%s · %s" % [Loc.t("prep.ops_loadout.bag"), ", ".join(names)])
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
	if not menu.visible or SessionService.is_client() or (networked and (not SessionService.is_server() or not SessionService.all_ready())):
		return
	if menu._tutorial_blocks_open():
		menu._popup_info(Loc.t("tut.gate.title"), Loc.t("tut.gate.prep"))
		return
	if not confirm(menu, networked):
		open_confirmed(menu, {"networked": networked, "selection": selection.snapshot()})


func open_confirmed(menu: CanvasLayer, pending: Dictionary) -> void:
	var networked := bool(pending["networked"])
	if not menu.visible or SessionService.is_client():
		return
	if menu._tutorial_blocks_open():
		menu._popup_info(Loc.t("tut.gate.title"), Loc.t("tut.gate.prep"))
		return
	if networked and (not SessionService.is_server() or not SessionService.all_ready()):
		menu._popup_info(Loc.t("prep.msg.cant_open"), Loc.t("lobby.start_blocked"))
		return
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
