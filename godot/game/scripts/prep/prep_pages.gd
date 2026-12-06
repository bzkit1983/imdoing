extends RefCounted
## Prep menu page fillers — one match arm per page id.

const Merchant = preload("res://scripts/session/merchant.gd")
const PrepMerchant = preload("res://scripts/prep/prep_merchant.gd")
const Tuning = preload("res://scripts/tuning.gd")
const Skills = preload("res://scripts/skills.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const PrepWidgets = preload("res://scripts/prep/prep_widgets.gd")
const ProductVersion = preload("res://scripts/product_version.gd")
const SfxCatalog = preload("res://scripts/sfx_catalog.gd")
const SkillIcons = preload("res://scripts/skill_icons.gd")
const SkuIcons = preload("res://scripts/sku_icons.gd")
const FurnitureIcons = preload("res://scripts/furniture_icons.gd")
const PrepIcons = preload("res://scripts/prep/prep_icons.gd")
const BgmBusScript = preload("res://scripts/bgm_bus.gd")


static func is_hub_page(page: String) -> bool:
	return page == "home" or page.begins_with("hub_")


static func parent_page(page: String) -> String:
	if page.begins_with("merchant"):
		return PrepMerchant.parent(page)
	## Between-day／in-room lobby: hub roots return to lobby (§12.10).
	var in_room_lobby := (
		SessionService.active
		and not SessionService.day_started
		and SessionService.keeps_room_after_settle()
	)
	match page:
		"light_outro":
			return "light_quiz"
		"hub_minigames", "ops_loadout", "cultivate":
			return "home"
		"light_intro", "light_quiz", "fish_tank_gallery":
			return "hub_minigames"
		"cultivate_pick", "cultivate_rewards":
			return "cultivate"
		"elite_clerk":
			return "elite_clerks"
		"elite_clerks":
			return "clerks"
		"branches":
			return "home"
		"branch":
			return "branches"
		"branch_buy", "branch_sale", "branch_posts":
			return "branch"
		"branch_post_pick":
			return "branch_posts"
		"hub_char", "hub_goods", "hub_shop", "hub_sys", "clerks", "confirm", "elite_test", "rating_history", "lobby", "lan_join", "steam_join", "tasks", "home", "branches":
			if in_room_lobby and page != "lobby" and page != "lan_join" and page != "steam_join" and page != "confirm":
				return "lobby"
			return "home"
		"settings":
			return "hub_sys"
		"stats", "skills", "look":
			return "hub_char"
		"skill_set", "skill_rename":
			return "skills"
		"skill_pick":
			return "skill_set"
		"develop", "buy", "for_sale":
			return "hub_goods"
		"furn", "expand", "layout":
			return "hub_shop"
		"sfx", "test_tasks", "test_story":
			return "hub_sys"
		"locale":
			return "settings"
		_:
			return "home"


static func apply_panel_layout(menu: CanvasLayer) -> void:
	var margin := PrepWidgets.MARGIN
	var info_top := PrepWidgets.INFO_TOP
	var info_h := PrepWidgets.INFO_H
	var content_top := PrepWidgets.CONTENT_TOP
	var content_bottom := PrepWidgets.CONTENT_BOTTOM
	var content_w := PrepWidgets.CONTENT_W
	menu._info.position = Vector2(margin, info_top)
	_lock_info(menu, PrepWidgets.INFO_W, info_h)
	var qty_on: bool = menu._page == "buy" and menu._qty_sku != ""
	var hub := is_hub_page(menu._page)
	menu._grid.visible = menu._page == "layout"
	menu._stats_panel.visible = menu._page == "stats"
	menu._size_panel.visible = menu._page == "layout"
	menu._qty_panel.visible = qty_on
	var gallery: bool = menu._page == "fish_tank_gallery"
	menu._list.visible = not qty_on and not hub and menu._page != "stats"
	if menu._hub_scroll:
		menu._hub_scroll.visible = hub
	elif menu._hub_panel:
		menu._hub_panel.visible = hub
	if menu._hub_panel and menu._hub_scroll:
		menu._hub_panel.visible = true
	if menu._open_bar:
		menu._open_bar.visible = menu._page == "home"
	if menu._diff_bar:
		menu._diff_bar.visible = menu._page == "home" and ProductVersion.test_tools_enabled()
	if menu._back_btn:
		menu._back_btn.visible = menu._page != "scenario" and menu._page != "home"
	if menu._card:
		var show_card: bool = hub or menu._page == "layout" or menu._page == "stats" or menu._page == "look"
		menu._card.visible = show_card
		menu._card.position = Vector2(16, content_top - 8)
		menu._card.size = Vector2(1248, content_bottom - content_top + 16)
	menu._list.z_index = 1
	## Gallery: hide shop header blurb; slim action list under the fullscreen tank.
	if menu._info:
		menu._info.visible = not gallery
	if gallery:
		var act_h := 96.0
		menu._list.position = Vector2(margin, content_bottom - act_h)
		menu._list.size = Vector2(content_w, act_h)
		menu._list.z_index = 8
	elif menu._page == "stats":
		menu._stats_panel.position = Vector2(margin, content_top)
		menu._stats_panel.size = Vector2(760, content_bottom - content_top)
	elif menu._page == "layout":
		## Size strip, furniture list, then the map. Three rectangles, no overlap.
		var size_h := 148.0
		var gap := 8.0
		menu._size_panel.position = Vector2(margin, content_top)
		menu._size_panel.size = Vector2(500, size_h)
		menu._size_panel.custom_minimum_size = Vector2(500, size_h)
		menu._size_panel.clip_contents = true
		var list_top := content_top + size_h + gap
		menu._list.position = Vector2(margin, list_top)
		menu._list.size = Vector2(500, content_bottom - list_top)
		menu._grid.position = Vector2(548, content_top)
		menu._grid.size = Vector2(700, content_bottom - content_top)
	elif qty_on:
		menu._qty_panel.position = Vector2(margin, content_top)
		menu._qty_panel.size = Vector2(1000, content_bottom - content_top)
	elif hub:
		pass
	elif menu._page in ["confirm", "merchant_confirm"]:
		var tall := 232.0
		_lock_info(menu, PrepWidgets.INFO_W, tall)
		var list_top := info_top + tall + 8.0
		menu._list.position = Vector2(margin, list_top)
		menu._list.size = Vector2(content_w, maxf(160.0, content_bottom - list_top))
	elif menu._page == "lobby" or menu._page == "lan_join" or menu._page == "steam_join":
		## Seat rows / join hints are multi-line — keep list below info (no overlap).
		_layout_lobby_panels(menu, 6)
	elif menu._page == "look":
		_lock_info(menu, PrepWidgets.LOOK_LIST_W, info_h)
		menu._list.position = Vector2(margin, content_top)
		menu._list.size = Vector2(PrepWidgets.LOOK_LIST_W, content_bottom - content_top)
	else:
		menu._list.position = Vector2(margin, content_top)
		menu._list.size = Vector2(content_w, content_bottom - content_top)


static func _layout_lobby_panels(menu: CanvasLayer, line_n: int) -> void:
	## Push ItemList under multi-line lobby／join info so ready buttons never cover seat rows.
	var lines := maxi(1, line_n)
	var line_h := 34.0
	var info_h := clampf(float(lines) * line_h + 16.0, 120.0, 280.0)
	var info_top := PrepWidgets.INFO_TOP
	menu._info.position = Vector2(PrepWidgets.MARGIN, info_top)
	_lock_info(menu, PrepWidgets.INFO_W, info_h)
	var gap := 12.0
	var list_top := info_top + info_h + gap
	## Join pages place a LineEdit between info and list (hidden for Steam invite path).
	if menu._page == "lan_join" or menu._page == "steam_join":
		var edit_top := info_top + info_h + 8.0
		var edit_visible := false
		if menu._page == "lan_join" and menu._lan_addr_edit != null and menu._lan_addr_edit.visible:
			menu._lan_addr_edit.position = Vector2(PrepWidgets.MARGIN, edit_top)
			menu._lan_addr_edit.size = Vector2(480, 40)
			edit_visible = true
		if menu._page == "steam_join" and menu._steam_lobby_edit != null and menu._steam_lobby_edit.visible:
			menu._steam_lobby_edit.position = Vector2(PrepWidgets.MARGIN, edit_top)
			menu._steam_lobby_edit.size = Vector2(480, 40)
			edit_visible = true
		if edit_visible:
			list_top = edit_top + 48.0
	menu._list.position = Vector2(PrepWidgets.MARGIN, list_top)
	menu._list.size = Vector2(PrepWidgets.CONTENT_W, maxf(160.0, PrepWidgets.CONTENT_BOTTOM - list_top))


static func _lock_info(menu: CanvasLayer, width: float, height: float) -> void:
	## Label minimum size follows the full paragraph. Cap the lines first, then
	## the box, so the blurb cannot grow into the list or the back button.
	## Prefer wrap over ellipsis so prep.header's two lines stay readable.
	var lines := maxi(1, int(floor(height / 36.0)))
	menu._info.max_lines_visible = lines
	menu._info.clip_text = true
	menu._info.clip_contents = true
	menu._info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	menu._info.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	menu._info.custom_minimum_size = Vector2(width, 0)
	menu._info.size = Vector2(width, height)


static func is_branch_page(page: String) -> bool:
	return page == "branches" or page == "branch" or page.begins_with("branch_")


## Remote sessions (Host and Client) keep branch prep closed this round.
static func branch_entry_blocked() -> bool:
	return SessionService.is_networked()


static func _branch_mp_blocked(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.branch.title")
	menu._info.text = Loc.t("prep.branch.mp_locked")
	menu._add(Loc.t("prep.back"), "go", "home")


static func fill(menu: CanvasLayer, page: String) -> void:
	if page.begins_with("merchant"):
		menu._merchant.fill(menu, page)
		return
	if page == "ops_loadout":
		menu._ops_loadout.fill(menu)
		return
	if is_branch_page(page) and branch_entry_blocked():
		_branch_mp_blocked(menu)
		return
	match page:
		"scenario":
			_scenario(menu)
		"home":
			_home(menu)
		"hub_char":
			_hub_char(menu)
		"hub_goods":
			_hub_goods(menu)
		"hub_minigames":
			## Grid tiles (not single-column rows); HubScroll when content exceeds viewport.
			menu._hub_cols = 3
			menu._title.text = Loc.t("prep.minigames")
			menu._info.text = menu._header()
			menu._add_hub(Loc.t("prep.swiss_lung.title"), "swiss_lung_trial", null, "skills")
			menu._add_hub(Loc.t("prep.thief_trial.title"), "thief_sniper_trial", null, "skills")
			menu._add_hub(Loc.t("skill.let_there_be_light.name"), "go", "light_intro", "skills")
			menu._add_hub(Loc.t("skill.dasher.name"), "dasher_trial", null, "skills")
			menu._add_hub(Loc.t("skill.checkout_rush.name"), "cashier_duel", null, "skills")
			menu._add_hub(Loc.t("prep.bun_duel.title"), "bun_duel", null, "skills")
			menu._add_hub(Loc.t("skill.hoop_ace.name"), "hoop_ace_trial", null, "skills")
			menu._add_hub(Loc.t("prep.metal_trial.title"), "metal_rush_trial", null, "skills")
			menu._add_hub(Loc.t("prep.fishing_taro.title"), "fishing_taro", null, "fishing_taro")
			menu._add_hub(Loc.t("prep.can_defense.title"), "can_defense_trial", null, "skills")
			if int(menu.state.owned.get("fish_tank", 0)) > 0:
				menu._add_hub(Loc.t("prep.fish_tank_gallery.title"), "go", "fish_tank_gallery", "fish_tank_gallery")
			menu._rebuild_hub_tiles()
		"fish_tank_gallery":
			_fish_tank_gallery(menu)
		"light_intro", "light_outro":
			menu._light_intro.set_line(menu._light_line, page == "light_outro")
			menu._back_btn.visible = menu._light_intro.ready_for_dialogue
			menu._add(Loc.t("prep.light_quiz.continue"), "light_dialogue_next")
		"light_quiz":
			_light_quiz(menu)
		"cultivate":
			_cultivate(menu)
		"cultivate_pick":
			_cultivate_pick(menu)
		"cultivate_rewards":
			_cultivate_rewards(menu)
		"hub_shop":
			_hub_shop(menu)
		"hub_sys":
			_hub_sys(menu)
		"settings":
			_settings(menu)
		"locale":
			_locale(menu)
		"stats":
			_stats(menu)
		"look":
			_look(menu)
		"skills":
			_skills(menu)
		"skill_set":
			_skill_set(menu)
		"skill_rename":
			_skill_rename(menu)
		"develop":
			_develop(menu)
		"buy":
			_buy(menu)
		"for_sale":
			_for_sale(menu)
		"furn":
			_furn(menu)
		"expand":
			_expand(menu)
		"layout":
			_layout(menu)
		"clerks":
			_clerks(menu)
		"elite_clerks":
			_elite_clerks(menu)
		"elite_clerk":
			_elite_clerk_detail(menu)
		"confirm":
			_confirm(menu)
		"lobby":
			_lobby(menu)
		"lan_join":
			_lan_join(menu)
		"steam_join":
			_steam_join(menu)
		"sfx":
			_sfx(menu)
		"elite_test":
			_elite_test(menu)
		"rating_history":
			_rating_history(menu)
		"tasks":
			_tasks(menu)
		"test_tasks":
			_test_tasks(menu)
		"test_story":
			_test_story(menu)
		"branches":
			_branches(menu)
		"branch":
			_branch_detail(menu)
		"branch_buy":
			_branch_buy(menu)
		"branch_sale":
			_branch_sale(menu)
		"branch_posts":
			_branch_posts(menu)
		"branch_post_pick":
			_branch_post_pick(menu)
		"skill_pick":
			pass
		_:
			menu._title.text = page
			menu._info.text = ""
			menu._add(Loc.t("prep.back"), "go", parent_page(page))


static func fill_skill_pick(menu: CanvasLayer, slot_i: int) -> void:
	menu._page = "skill_pick"
	menu._qty_panel.visible = false
	menu._size_panel.visible = false
	menu._stats_panel.visible = false
	menu._grid.visible = false
	if menu._hub_panel:
		menu._hub_panel.visible = false
	if menu._open_bar:
		menu._open_bar.visible = false
	menu._list.visible = true
	menu._info.position = Vector2(PrepWidgets.MARGIN, PrepWidgets.INFO_TOP)
	_lock_info(menu, PrepWidgets.INFO_W, PrepWidgets.INFO_H)
	menu._list.position = Vector2(PrepWidgets.MARGIN, PrepWidgets.CONTENT_TOP)
	menu._list.size = Vector2(PrepWidgets.CONTENT_W, PrepWidgets.CONTENT_BOTTOM - PrepWidgets.CONTENT_TOP)
	menu._rows.clear()
	menu._list.clear()
	menu._title.text = Loc.t("prep.skill_pick.title")
	var slot_lbl := Loc.t("prep.skill_pick.ult_slot") if slot_i == 5 else str(slot_i + 1)
	var set_name: String = menu.state.skill_set_name(menu._skill_set)
	menu._info.text = Loc.t("prep.skill_pick.info", [set_name, slot_lbl])
	var pack: Dictionary = menu.state.skill_sets[menu._skill_set]
	var equipped_id := String(pack["ult_id"] if slot_i == 5 else pack["slots"][slot_i])
	if not menu.state.can_equip_skill(equipped_id):
		menu._info.text = menu._pair(menu._info.text, Loc.t("prep.light_quiz.locked"))
	var pool: Array = []
	if slot_i == 5:
		pool.append_array(Skills.ULTS)
	else:
		pool.append_array(Skills.ACTIVES)
		pool.append_array(Skills.PASSIVES)
	## ACTIVES/PASSIVES/ULTS are mechanical-only; name/blurb live in locale via localize().
	for raw in pool:
		var sk: Dictionary = Skills.localize(raw)
		var pick_id := String(sk.get("id", ""))
		var locked: bool = not menu.state.can_equip_skill(pick_id)
		_add_skill_row(menu,
			"%s　%s　COST%d　%s" % [
				_kind_label(String(sk.get("kind", ""))),
				String(sk.get("name", "")),
				int(sk.get("cost", 1)),
				Loc.t("prep.light_quiz.locked") if locked else String(sk.get("blurb", "")),
			],
			"equip",
			[slot_i, pick_id],
			pick_id,
			locked,
		)
	menu._add(Loc.t("prep.skill_pick.unequip"), "unequip", slot_i)
	menu._add(Loc.t("prep.back"), "go", "skill_set")
	menu._index = 0
	if menu._rows.size():
		menu._select_row(0)


static func _scenario(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.scenario.title")
	menu._info.text = Loc.t("prep.scenario.offer_body")
	## H2 product entry: tutorial ask first (not gated by TEST_TOOLS).
	menu._add(Loc.t("prep.scenario.start_tutorial"), "sc_tutorial", null)
	menu._add(Loc.t("prep.scenario.skip_tutorial"), "sc_skip_tutorial", null)
	## Story-mode prologue (content gates + design start cash). Always listed.
	menu._add(Loc.t("prep.scenario.s8"), "sc", menu.state.SCENARIO_PROLOGUE)
	menu._add(Loc.t("prep.scenario.s1"), "sc", 1)
	menu._add(Loc.t("prep.scenario.s2"), "sc", 2)
	menu._add(Loc.t("prep.scenario.s3"), "sc", 3)
	menu._add(Loc.t("prep.scenario.s4"), "sc", 4)
	const ProductVersion = preload("res://scripts/product_version.gd")
	if ProductVersion.test_tools_enabled():
		menu._add(Loc.t("prep.scenario.s5"), "sc", 5)
		menu._add(Loc.t("prep.scenario.s6"), "sc", 6)
		menu._add(Loc.t("prep.scenario.s7"), "sc", 7)
		menu._add(Loc.t("prep.scenario.s9"), "sc", menu.state.SCENARIO_HISTORIC_COOKED)
		menu._add(Loc.t("prep.scenario.s10"), "sc", menu.state.SCENARIO_ELITE_CLERK)
		menu._add(Loc.t("prep.scenario.s11"), "sc", menu.state.SCENARIO_BRANCH)
		menu._add(Loc.t("prep.scenario.s12"), "sc", menu.state.SCENARIO_ART_TEST)


static func _in_room_lobby() -> bool:
	return (
		SessionService.active
		and not SessionService.day_started
		and SessionService.keeps_room_after_settle()
	)


static func _home(menu: CanvasLayer) -> void:
	menu._hub_cols = 3
	menu._title.text = Loc.t("prep.home.title")
	var in_room := _in_room_lobby()
	var tut_lock: bool = menu.tutorial_prep_restricts()
	if in_room:
		menu._info.text = menu._pair(menu._header(), Loc.t("lobby.between_day_home"))
	elif tut_lock:
		var home_hint_key := "tut.prep.restrict.home_hint"
		var tut_node = menu._tutorial() if menu.has_method("_tutorial") else null
		if tut_node != null and tut_node.has_method("prep_restrict"):
			var r: Dictionary = tut_node.prep_restrict()
			var override := String(r.get("home_hint_key", ""))
			if override != "":
				home_hint_key = override
		menu._info.text = menu._pair(
			menu._header(),
			menu._msg if menu._msg != "" else Loc.t(home_hint_key)
		)
	else:
		menu._info.text = menu._pair(menu._header(), menu._msg if menu._msg != "" else menu._home_info())
	menu._add_hub(
		Loc.t("prep.hub.char"), "go", "hub_char", "char",
		menu.tutorial_home_hub_locked("hub_char")
	)
	## Guests in a kept room only edit their character (§12.10); Host keeps shop hubs.
	var host_shop := (not SessionService.is_networked()) or SessionService.is_server()
	if host_shop or not in_room:
		menu._add_hub(
			Loc.t("prep.hub.goods"), "go", "hub_goods", "goods",
			menu.tutorial_home_hub_locked("hub_goods")
		)
		if menu.can_access_cultivation():
			menu._add_hub(Loc.t("prep.cultivate.title"), "go", "cultivate", "goods")
		menu._add_hub(
			Loc.t("prep.hub.shop"), "go", "hub_shop", "shop",
			menu.tutorial_home_hub_locked("hub_shop")
		)
		menu._add_hub(
			Loc.t("prep.hub.staff", [
				menu.state.clerks.size() + menu.state.on_duty_elite_clerks().size()
			]), "go", "clerks", "staff",
			menu.tutorial_home_hub_locked("clerks")
		)
		menu._add_hub(
			Loc.t("prep.hub.rating"), "go", "rating_history", "rating",
			menu.tutorial_home_hub_locked("rating_history")
		)
		menu._add_hub(
			Loc.t("prep.hub.tasks"), "go", "tasks", "tasks",
			menu.tutorial_home_hub_locked("tasks")
		)
		menu._add_hub(Loc.t("prep.ops_loadout.title"), "go", "ops_loadout", "goods",
			menu.tutorial_home_hub_locked("ops_loadout"))
		var branch_locked: bool = (
			not bool(menu.state.branch_system_unlocked())
			or branch_entry_blocked()
		)
		menu._add_hub(
			Loc.t("prep.hub.branch"), "go", "branches", "branch",
			branch_locked or menu.tutorial_home_hub_locked("branches")
		)
		if PrepMerchant.allowed(menu):
			menu._add_hub(Loc.t("merchant.title"), "go", "merchant", "goods")
		if menu.can_access_cultivation():
			menu._hub_cols = 4
			menu._add_hub(Loc.t("prep.minigames"), "go", "hub_minigames", "goods")
	menu._add_hub(
		Loc.t("prep.hub.sys"), "go", "hub_sys", "sys",
		menu.tutorial_home_hub_locked("hub_sys")
	)
	menu._rebuild_hub_tiles()
	if in_room:
		## Between-day: open bar would start a solo day — hide it; return via hub back → lobby.
		if menu._open_bar:
			menu._open_bar.visible = false
		if menu._diff_bar:
			menu._diff_bar.visible = false
	else:
		menu._setup_open_bar()
		## Tutorial soft-lock: hide elite／random／difficulty chrome outside the lesson path.
		if tut_lock:
			if menu._open_elite:
				menu._open_elite.visible = false
			if menu._open_random:
				menu._open_random.visible = false
			if menu._diff_bar:
				menu._diff_bar.visible = false
			menu._layout_hub_chrome()


static func _pending_test_pack(menu: CanvasLayer) -> Dictionary:
	const TaskCatalog = preload("res://scripts/session/task_catalog.gd")
	var mode := String(menu.state.task_test_mode) if "task_test_mode" in menu.state else "off"
	match mode:
		"pack":
			return TaskCatalog.pack_by_id(String(menu.state.task_test_pack_id))
		"random":
			return TaskCatalog.generate_ops(
				int(menu.state.task_test_seed),
				3,
				int(menu.state.day_index) if "day_index" in menu.state else 0,
				int(menu.state.level) if "level" in menu.state else 1
			)
		_:
			return {}


static func _format_task_row(
	mark: String,
	name: String,
	desc: String,
	prog: String,
	status: String,
	unwired: bool,
) -> String:
	## Highlight name with 【】; description sits to the right on the same row.
	if unwired:
		return Loc.t("prep.tasks.row_unwired", [mark, name])
	if desc == "":
		if status == "done":
			return Loc.t("prep.tasks.row_done_nodesc", [mark, name, prog])
		return Loc.t("prep.tasks.row_nodesc", [mark, name, prog])
	if status == "done":
		return Loc.t("prep.tasks.row_done", [mark, name, desc, prog])
	return Loc.t("prep.tasks.row", [mark, name, desc, prog])


static func _add_pack_task_rows(menu: CanvasLayer, pack: Dictionary, progress_rows: Array = []) -> void:
	const TaskCatalog = preload("res://scripts/session/task_catalog.gd")
	const TaskTracker = preload("res://scripts/session/task_tracker.gd")
	var by_id: Dictionary = {}
	for row in progress_rows:
		if row is Dictionary:
			var tid := String((row.get("task", {}) as Dictionary).get("id", ""))
			if tid != "":
				by_id[tid] = row
	var tasks = pack.get("tasks", [])
	if not (tasks is Array) or tasks.is_empty():
		menu._add(Loc.t("prep.tasks.empty"), "noop", null)
		return
	for t in tasks:
		if not (t is Dictionary):
			continue
		var task: Dictionary = t
		var id := String(task.get("id", ""))
		var cur := 0
		var st := "active"
		if by_id.has(id):
			var row: Dictionary = by_id[id]
			cur = int(row.get("current", 0))
			st = String(row.get("status", "active"))
		var unwired := not TaskCatalog.is_wired(String(task.get("metric", "")))
		var mark := TaskTracker.status_mark(st, unwired)
		var label := TaskCatalog.display_name(task)
		var desc := TaskCatalog.display_desc(task)
		var tgt := int(task.get("target", 0))
		var op := String(task.get("op", ">="))
		var prog := TaskTracker.progress_text(op, cur, tgt, st)
		menu._add(_format_task_row(mark, label, desc, prog, st, unwired), "noop", null)


static func _tasks(menu: CanvasLayer) -> void:
	const TaskCatalog = preload("res://scripts/session/task_catalog.gd")
	const TaskTracker = preload("res://scripts/session/task_tracker.gd")
	menu._title.text = Loc.t("prep.tasks.title")
	var day_i := int(menu.state.day_index) if "day_index" in menu.state else 0
	var mode := String(menu.state.task_test_mode) if "task_test_mode" in menu.state else "off"
	var mode_label := Loc.t("prep.tasks.mode_off")
	match mode:
		"pack":
			mode_label = Loc.t("prep.tasks.mode_pack", [TaskCatalog.display_pack_name(String(menu.state.task_test_pack_id))])
		"random":
			mode_label = Loc.t("prep.tasks.mode_random", [int(menu.state.task_test_seed)])
	var info := Loc.t("prep.tasks.info", [day_i, mode_label])
	if menu._msg != "":
		info = menu._pair(info, menu._msg)
	menu._info.text = info
	var bags = menu.state.active_tasks_by_seat if "active_tasks_by_seat" in menu.state else {}
	var seat0: Array = bags.get("0", []) if bags is Dictionary else []
	## Pending test pack (selected in prep; attaches on next open).
	var pending: Dictionary = _pending_test_pack(menu)
	if not pending.is_empty():
		menu._add(Loc.t("prep.tasks.pending_header", [TaskCatalog.display_pack_name(pending)]), "noop", null)
		## Fresh test attach: ignore leftover bag progress／extras.
		_add_pack_task_rows(menu, pending, [])
	## Cross-day leftovers only when no test pack is queued.
	var extras: Array = []
	if pending.is_empty():
		for row in seat0:
			if row is Dictionary:
				extras.append(row)
	if not extras.is_empty():
		menu._add(Loc.t("prep.tasks.active_header"), "noop", null)
		for row in extras:
			var task: Dictionary = row.get("task", {})
			var st := String(row.get("status", "active"))
			var unwired := st == "unwired" or not TaskCatalog.is_wired(String(task.get("metric", "")))
			var mark := TaskTracker.status_mark(st, unwired)
			var label := TaskCatalog.display_name(task)
			var desc := TaskCatalog.display_desc(task)
			var prog := TaskTracker.progress_text(
				String(task.get("op", ">=")),
				int(row.get("current", 0)),
				int(task.get("target", 0)),
				st
			)
			menu._add(_format_task_row(mark, label, desc, prog, st, unwired), "noop", null)
	if pending.is_empty() and extras.is_empty():
		menu._add(Loc.t("prep.tasks.empty"), "noop", null)
	menu._add(Loc.t("prep.back"), "go", parent_page("tasks"))


static func _test_story(menu: CanvasLayer) -> void:
	const StoryRules = preload("res://scripts/story/story_rules.gd")
	menu._title.text = Loc.t("prep.story.title")
	var slot := String(menu.state.story_slot) if "story_slot" in menu.state else ""
	var blocked := bool(menu.state.story_blocked) if "story_blocked" in menu.state else false
	var slot_label := slot if slot != "" else Loc.t("prep.story.slot_none")
	var info := Loc.t("prep.story.info", [slot_label, "1" if blocked else "0"])
	if menu._msg != "":
		info = menu._pair(info, menu._msg)
	menu._info.text = info
	menu._add(Loc.t("prep.story.mark_prologue_boss"), "story_mark_clear", StoryRules.SLOT_PROLOGUE)
	menu._add(Loc.t("prep.story.mark_ch01"), "story_mark_clear", StoryRules.SLOT_CHAPTER_01)
	menu._add(Loc.t("prep.story.mark_ch02"), "story_mark_clear", StoryRules.SLOT_CHAPTER_02)
	menu._add(Loc.t("prep.story.force_advance"), "story_force_advance", null)
	menu._add(Loc.t("prep.story.bind_historic"), "story_bind_historic", null)
	menu._add(
		Loc.t("prep.story.toggle_blocked"),
		"story_toggle_blocked",
		null
	)
	menu._add(Loc.t("prep.back"), "go", "hub_sys")


static func _test_tasks(menu: CanvasLayer) -> void:
	const TaskCatalog = preload("res://scripts/session/task_catalog.gd")
	menu._title.text = Loc.t("prep.test_tasks.title")
	var mode := String(menu.state.task_test_mode) if "task_test_mode" in menu.state else "off"
	var pack_id := String(menu.state.task_test_pack_id) if "task_test_pack_id" in menu.state else "OP-TUT-001"
	var seed := int(menu.state.task_test_seed) if "task_test_seed" in menu.state else 1
	var pack_label := TaskCatalog.display_pack_name(pack_id)
	var info := Loc.t("prep.test_tasks.info", [mode, pack_label, seed])
	if menu._msg != "":
		info = menu._pair(info, menu._msg)
	menu._info.text = info
	menu._add(Loc.t("prep.test_tasks.off"), "task_test_off", null)
	for pid in TaskCatalog.list_test_pack_ids():
		menu._add(Loc.t("prep.test_tasks.pack", [TaskCatalog.display_pack_name(pid)]), "task_test_pack", pid)
	menu._add(Loc.t("prep.test_tasks.random", [seed]), "task_test_random", seed)
	menu._add(Loc.t("prep.test_tasks.reroll"), "task_test_reroll", null)
	## Show currently selected pack contents immediately after changing selection.
	var pending: Dictionary = _pending_test_pack(menu)
	if pending.is_empty():
		menu._add(Loc.t("prep.test_tasks.preview_off"), "noop", null)
	else:
		menu._add(Loc.t("prep.tasks.pending_header", [TaskCatalog.display_pack_name(pending)]), "noop", null)
		_add_pack_task_rows(menu, pending)
	menu._add(Loc.t("prep.back"), "go", "hub_sys")


static func _rating_history(menu: CanvasLayer) -> void:
	const RatingRules = preload("res://scripts/session/rating_rules.gd")
	menu._title.text = Loc.t("prep.rating.title")
	var shop_r := int(menu.state.shop_rating) if "shop_rating" in menu.state else 0
	var support_r := int(menu.state.support_rating) if "support_rating" in menu.state else 0
	var hist: Array = menu.state.rating_history if menu.state.get("rating_history") is Array else []
	var last_ops := int(menu.state.last_ops_rating) if "last_ops_rating" in menu.state else RatingRules.OPS_START
	var last_g := int(menu.state.last_grade) if "last_grade" in menu.state else 0
	var info := Loc.t("prep.rating.info", [
		shop_r,
		support_r,
		hist.size(),
		RatingRules.HISTORY_MAX,
		last_ops,
		Loc.t(RatingRules.grade_label_key(last_g)),
		last_g,
	])
	if menu._msg != "":
		info = menu._pair(info, menu._msg)
	menu._info.text = info
	if hist.is_empty():
		menu._add(Loc.t("prep.rating.empty"), "noop", null)
	else:
		## Newest first; day index = hist.size() (most recent = Day N).
		for i in range(hist.size() - 1, -1, -1):
			var grade := clampi(int(hist[i]), -3, 3)
			var day_n := i + 1
			var ago := hist.size() - 1 - i
			var when := Loc.t("prep.rating.day_latest") if ago == 0 else Loc.t("prep.rating.day_ago", [ago])
			menu._add(
				Loc.t("prep.rating.row", [
					when,
					day_n,
					Loc.t(RatingRules.grade_label_key(grade)),
					grade,
				]),
				"noop",
				null
			)
	menu._add(Loc.t("prep.back"), "go", parent_page("rating_history"))


static func _hub_char(menu: CanvasLayer) -> void:
	menu._hub_cols = 1
	menu._title.text = Loc.t("prep.hub.char")
	menu._info.text = menu._pair(menu._header(), Loc.t("prep.hub.char_info"))
	menu._add_hub(
		Loc.t("prep.home.stats"), "go", "stats", "stats",
		menu.tutorial_char_hub_locked("stats")
	)
	menu._add_hub(
		Loc.t("prep.home.skills_short"), "go", "skills", "skills",
		menu.tutorial_char_hub_locked("skills")
	)
	menu._add_hub(
		Loc.t("prep.home.look"), "go", "look", "look",
		menu.tutorial_char_hub_locked("look")
	)
	menu._rebuild_hub_tiles()


static func _hub_goods(menu: CanvasLayer) -> void:
	menu._hub_cols = 1
	menu._title.text = Loc.t("prep.hub.goods")
	var goods_info := Loc.t("prep.hub.goods_info")
	if menu.tutorial_prep_restricts():
		var goods_hint_key := "tut.prep.restrict.goods_hint"
		var tut_node = menu._tutorial() if menu.has_method("_tutorial") else null
		if tut_node != null and tut_node.has_method("prep_restrict"):
			var r: Dictionary = tut_node.prep_restrict()
			var override := String(r.get("goods_hint_key", ""))
			if override != "":
				goods_hint_key = override
		goods_info = Loc.t(goods_hint_key)
	menu._info.text = menu._pair(menu._header(), goods_info)
	menu._add_hub(
		Loc.t("prep.home.develop"), "go", "develop", "develop",
		menu.tutorial_goods_hub_locked("develop")
	)
	menu._add_hub(
		Loc.t("prep.home.buy"), "go", "buy", "buy",
		menu.tutorial_goods_hub_locked("buy")
	)
	menu._add_hub(
		Loc.t("prep.home.for_sale"), "go", "for_sale", "for_sale",
		menu.tutorial_goods_hub_locked("for_sale")
	)
	menu._rebuild_hub_tiles()


static func _hub_shop(menu: CanvasLayer) -> void:
	menu._hub_cols = 1
	menu._title.text = Loc.t("prep.hub.shop")
	var shop_info := Loc.t("prep.hub.shop_info", [
		menu.state.shop_scale, menu.state.grid_w, menu.state.grid_h,
	])
	if menu.tutorial_prep_restricts():
		var shop_hint_key := "tut.prep.restrict.shop_hint"
		var tut_node = menu._tutorial() if menu.has_method("_tutorial") else null
		if tut_node != null and tut_node.has_method("prep_restrict"):
			var r: Dictionary = tut_node.prep_restrict()
			var override := String(r.get("shop_hint_key", ""))
			if override != "":
				shop_hint_key = override
		shop_info = Loc.t(shop_hint_key)
	menu._info.text = menu._pair(menu._header(), shop_info)
	menu._add_hub(
		Loc.t("prep.home.furn"), "go", "furn", "furn",
		menu.tutorial_shop_hub_locked("furn")
	)
	menu._add_hub(
		Loc.t("prep.home.expand_short"), "go", "expand", "expand",
		menu.tutorial_shop_hub_locked("expand")
	)
	menu._add_hub(
		Loc.t("prep.home.layout"), "go", "layout", "layout",
		menu.tutorial_shop_hub_locked("layout")
	)
	menu._rebuild_hub_tiles()


static func _hub_sys(menu: CanvasLayer) -> void:
	menu._hub_cols = 1
	menu._title.text = Loc.t("prep.hub.sys")
	menu._info.text = menu._pair(menu._header(), Loc.t("prep.hub.sys_info"))
	menu._add_hub(Loc.t("prep.settings"), "go", "settings", "settings")
	var dev_on := PlatformServices.is_show_dev_hud()
	menu._add_hub(
		Loc.t("prep.sys.dev_hud_on" if dev_on else "prep.sys.dev_hud_off"),
		"toggle_dev_hud",
		null,
		"dev"
	)
	if ProductVersion.test_tools_enabled():
		menu._add_hub(Loc.t("prep.home.test_money"), "test_money", null, "money")
		menu._add_hub(Loc.t("prep.home.test_tasks"), "go", "test_tasks", "tasks")
		menu._add_hub(Loc.t("prep.home.test_story"), "go", "test_story", "story")
		menu._add_hub(Loc.t("prep.home.sfx_test"), "go", "sfx", "sfx")
	menu._add_hub(Loc.t("prep.home.wipe"), "wipe_save", null, "wipe")
	menu._rebuild_hub_tiles()


static func _settings(menu: CanvasLayer) -> void:
	## H2 settings shell — same five controls as pause Settings; writes settings.cfg.
	menu._hub_cols = 1
	menu._title.text = Loc.t("prep.settings.title")
	menu._info.text = menu._pair(menu._header(), Loc.t("prep.settings.info"))
	if menu._msg != "":
		menu._info.text = menu._pair(menu._info.text, menu._msg)
	var sfx_on := not SfxBus.is_muted()
	menu._add(Loc.t("pause.sfx_on" if sfx_on else "pause.sfx_off"), "toggle_sfx", null)
	menu._add(Loc.t("pause.sfx_volume", [SfxBus.volume_percent()]), "nudge_sfx_volume", 0)
	var bgm := BgmBusScript.bus()
	var bgm_on: bool = bgm != null and not bgm.is_muted()
	menu._add(Loc.t("prep.sys.bgm_on" if bgm_on else "prep.sys.bgm_off"), "toggle_bgm", null)
	var bgm_pct: int = bgm.volume_percent() if bgm else 100
	menu._add(Loc.t("prep.sys.bgm_volume", [bgm_pct]), "nudge_bgm_volume", 0)
	var stick_on := PlatformServices.is_virtual_stick_enabled()
	menu._add(
		Loc.t("prep.sys.virtual_stick_on" if stick_on else "prep.sys.virtual_stick_off"),
		"toggle_virtual_stick",
		null
	)
	match PlatformServices.get_camera_view():
		PlatformServices.CAMERA_VIEW_FAR:
			menu._add(Loc.t("pause.camera_far"), "cycle_camera", null)
		PlatformServices.CAMERA_VIEW_OVERVIEW:
			menu._add(Loc.t("pause.camera_overview"), "cycle_camera", null)
		_:
			menu._add(Loc.t("pause.camera_normal"), "cycle_camera", null)
	var lang_name := Loc.t("locale.name.%s" % Loc.get_locale())
	menu._add(Loc.t("prep.sys.language", [lang_name]), "go", "locale")
	menu._add(Loc.t("prep.back"), "go", "hub_sys")


static func _locale(menu: CanvasLayer) -> void:
	var current := Loc.get_locale()
	var current_name := Loc.t("locale.name.%s" % current)
	menu._title.text = Loc.t("prep.locale.title")
	menu._info.text = menu._pair(menu._header(), Loc.t("prep.locale.info", [current_name]))
	if menu._msg != "":
		menu._info.text = menu._pair(menu._info.text, menu._msg)
	for code in Loc.locales():
		var endonym := Loc.t("locale.name.%s" % code)
		var row := Loc.t("prep.locale.row_current" if code == current else "prep.locale.row", [endonym])
		menu._add(row, "set_locale", String(code))
	## Prefer returning to Settings shell when opened from there.
	menu._add(Loc.t("prep.back"), "go", "settings")


static func _stats(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.stats.title")
	menu._info.text = menu._pair(menu._header(), menu._msg if menu._msg != "" else Loc.t("prep.stats.info"))
	menu._list.visible = false
	PrepWidgets.clear(menu._stats_panel)
	_add_stat_row(menu, "STR", "str", menu.state.str_stat, 0)
	_add_stat_row(menu, "AGI", "agi", menu.state.agi_stat, 1)
	_add_stat_row(menu, "INT", "int", menu.state.int_stat, 2)
	var reset_lbl := "%s（$%d）" % [Loc.t("prep.stats.reset"), menu.state.reset_stats_cost()]
	menu._stats_panel.add_child(PrepWidgets.step_button(reset_lbl, menu._stat_row == 3, menu._on_stat_reset, PrepWidgets.STEP_BTN_H, 480))
	menu._stats_panel.add_child(PrepWidgets.step_button(Loc.t("prep.back"), menu._stat_row == 4, menu._on_stat_back, PrepWidgets.STEP_BTN_H, 480))

static func _add_stat_row(menu: CanvasLayer, title: String, stat: String, value: int, row: int) -> void:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 14)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_child(PrepWidgets.name_label("%s  %d" % [title, value], 240, PrepWidgets.STEP_BTN_H))
	line.add_child(PrepWidgets.step_button("+", menu._stat_row == row and menu._stat_side == 1, menu._on_stat_pressed.bind(stat, 1, row)))
	line.add_child(PrepWidgets.step_button("-", menu._stat_row == row and menu._stat_side == -1, menu._on_stat_pressed.bind(stat, -1, row)))
	menu._stats_panel.add_child(line)


static func _look(menu: CanvasLayer) -> void:
	const SkinCatalog = preload("res://scripts/session/skin_catalog.gd")
	menu._title.text = Loc.t("prep.look.title")
	var cur_id := String(menu.state.appearance_skin_id()) if menu.state.has_method("appearance_skin_id") else String(menu.state.skin_id)
	var cur_name := SkinCatalog.display_name(cur_id)
	var info := Loc.t("prep.look.info", [cur_name, int(menu.state.tint)])
	if menu._msg != "":
		info = menu._pair(info, menu._msg)
	menu._info.text = info
	var unlocks = menu.state.unlocked_skins if "unlocked_skins" in menu.state else []
	for e in SkinCatalog.unlocked_entries(unlocks):
		var sid := String(e.get("id", ""))
		var mark := "▶ " if sid == cur_id else "　"
		menu._add(mark + SkinCatalog.display_name(sid), "set_skin", sid)
	menu._add(Loc.t("prep.look.cycle_tint", [int(menu.state.tint)]), "cycle_look_tint", null)
	menu._add(Loc.t("prep.back"), "go", "hub_char")
	menu._ensure_look_preview()
	menu._refresh_look_preview_from_index()


static func _skills(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.skills.title")
	var selected := int(menu.state.skill_set_index)
	var using: String = menu.state.skill_set_name(selected)
	menu._info.text = Loc.t("prep.skills.info", [using, menu.state.cost_sum(), _ult_label(menu.state.ult_skill())])
	if menu._msg != "":
		menu._info.text = menu._pair(menu._info.text, menu._msg)
	for i in menu.state.skill_sets.size():
		var mark := "▶ " if i == selected else "　"
		var ult := _ult_label(menu.state.ult_of(i))
		menu._add(Loc.t("prep.skills.set_row", [mark, menu.state.skill_set_name(i), menu.state.cost_sum_of(i), ult]), "edit_set", i)
	menu._add(Loc.t("prep.back"), "go", "hub_char")


static func _add_skill_row(menu: CanvasLayer, label: String, action: String, arg: Variant, id: String, locked: bool) -> void:
	var icon := SkillIcons.locked_row_texture(id) if locked else SkillIcons.row_texture(id)
	menu._add(label, action, arg, icon)
	if locked:
		## Readable against both the dark list and the gold selection.
		menu._list.set_item_custom_fg_color(menu._list.item_count - 1, Color("777777"))


static func _skill_set(menu: CanvasLayer) -> void:
	var i := int(menu._skill_set)
	var set_name: String = menu.state.skill_set_name(i)
	menu._title.text = set_name
	var using := i == int(menu.state.skill_set_index)
	var status := Loc.t("prep.skill_set.using") if using else Loc.t("prep.skill_set.not_using")
	menu._info.text = Loc.t("prep.skill_set.info", [menu.state.cost_sum_of(i), status])
	if menu._msg != "":
		menu._info.text = menu._pair(menu._info.text, menu._msg)
	if using:
		menu._add(Loc.t("prep.skill_set.using"), "use_set", i)
	else:
		menu._add(Loc.t("prep.skill_set.use"), "use_set", i)
	menu._add(Loc.t("prep.skill_set.rename"), "rename_open", i)
	var pack: Dictionary = menu.state.skill_sets[i]
	var set_slots: Array = pack.get("slots", [])
	for s in 5:
		var id := ""
		if s < set_slots.size():
			id = String(set_slots[s])
		var skill_name := Loc.t("prep.skill_set.empty")
		var kind := ""
		if id != "":
			var sk: Dictionary = Skills.by_id(id)
			skill_name = String(sk.get("name", id))
			kind = _kind_label(String(sk.get("kind"))) + "　"
			if Skills.prep_picks_level(sk):
				skill_name = "%s　LV%d" % [skill_name, menu.state.skill_level_of(i, id)]
		_add_skill_row(menu, Loc.t("prep.skill_set.slot", [s + 1, kind, skill_name]), "pick_slot", s, id, not menu.state.can_equip_skill(id))
	for sid in set_slots:
		var level_id := String(sid)
		if level_id == "":
			continue
		var level_sk: Dictionary = Skills.by_id(level_id)
		if not Skills.prep_picks_level(level_sk):
			continue
		menu._add(Loc.t("prep.skill.level_row", [String(level_sk.get("name")), menu.state.skill_level_of(i, level_id)]), "cycle_skill_lv", level_id)
	var ult_sk: Dictionary = menu.state.ult_of(i)
	var ult_id := String(ult_sk.get("id", ""))
	_add_skill_row(menu, Loc.t("prep.skill_set.ult", [_ult_label(ult_sk)]), "pick_slot", 5, ult_id, not menu.state.can_equip_skill(ult_id))
	menu._add(Loc.t("prep.back"), "go", "skills")


static func _skill_rename(menu: CanvasLayer) -> void:
	var i := int(menu._skill_set)
	var draft := String(menu._rename_draft)
	var shown := draft if draft != "" else Loc.t("prep.skill_rename.draft_empty")
	menu._title.text = Loc.t("prep.skill_rename.title")
	menu._info.text = Loc.t("prep.skill_rename.info", [shown, menu.state.default_skill_set_name(i)])
	menu._add(Loc.t("prep.skill_rename.save"), "rename_save", i)
	menu._add(Loc.t("prep.skill_rename.backspace"), "rename_backspace", null)
	menu._add(Loc.t("prep.skill_rename.clear"), "rename_clear", null)
	if bool(menu._rename_lower):
		menu._add(Loc.t("prep.skill_rename.upper"), "rename_case", null)
	else:
		menu._add(Loc.t("prep.skill_rename.lower"), "rename_case", null)
	var letters := "abcdefghijklmnopqrstuvwxyz" if bool(menu._rename_lower) else "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
	for n in letters.length():
		var ch := letters.substr(n, 1)
		menu._add(ch, "rename_ch", ch)
	menu._add(Loc.t("prep.back"), "go", "skill_set")


static func _ult_label(sk: Dictionary) -> String:
	if sk.is_empty():
		return Loc.t("prep.ult.empty")
	var n := String(sk.get("name", ""))
	return n if n != "" else Loc.t("prep.ult.empty")


static func _light_quiz(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("skill.let_there_be_light.name")
	var total: int = menu.LIGHT_QUIZ_ANSWERS.size()
	if menu._light_question < total:
		var number: int = menu._light_question + 1
		var key := "prep.light_quiz.q%d" % number
		menu._info.text = menu._pair(Loc.t("prep.light_quiz.progress", [number, total]), Loc.t(key))
		for option in range(4):
			var letter := "ABCD".substr(option, 1)
			menu._add("%s. %s" % [letter, Loc.t(key + "." + letter.to_lower())], "light_quiz_answer", option)
	else:
		var score: int = menu._light_score
		var result := Loc.t("prep.light_quiz.failed")
		if score == total:
			if menu.state.light_quiz_passed:
				result = Loc.t("prep.light_quiz.unlocked")
			else:
				result = menu._msg
				menu._add(Loc.t("prep.light_quiz.save"), "light_quiz_save")
		menu._info.text = "%s\n%s\n%s" % [
			Loc.t("prep.light_quiz.score", [score, total]), result, Loc.t("prep.light_quiz.source"),
		]
		if score < total or menu.state.light_quiz_passed:
			menu._add(Loc.t("prep.light_quiz.retry"), "light_quiz_retry")
	menu._add(Loc.t("prep.back"), "go", "hub_minigames")


static func _cultivate(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.cultivate.title")
	var batch: Dictionary = menu.state.cultivation
	if batch.is_empty():
		var count: int = 3 - menu._cultivation_slots.count("")
		menu._info.text = menu._msg if menu._msg != "" else Loc.t("prep.cultivate.choose")
		if count > 0:
			menu._info.text = menu._pair(menu._info.text, Loc.t("prep.cultivate.wait", [menu.state.CULTIVATION_WAIT[count]]))
		for index in range(3):
			var sku: String = menu._cultivation_slots[index]
			var name := Loc.t("prep.cultivate.empty") if sku == "" else Merchant.material_name(sku)
			menu._add(Loc.t("prep.cultivate.slot", [index + 1, name]), "cultivate_pick", index, SkuIcons.row_texture(sku) if sku != "" else null)
		if count > 0:
			menu._add(Loc.t("prep.cultivate.start"), "cultivate_start")
		menu._add(Loc.t("prep.cultivate.rewards"), "go", "cultivate_rewards")
	else:
		var names := PackedStringArray()
		for sku in batch["inputs"]:
			names.append(Merchant.material_name(sku))
		var remaining: int = menu.state.cultivation_remaining()
		var status := Loc.t("prep.cultivate.remaining", [remaining]) if remaining > 0 else Loc.t("prep.cultivate.ready")
		menu._info.text = menu._pair(status, Loc.t("prep.cultivate.inputs", [", ".join(names)]))
		if remaining == 0:
			menu._add(Loc.t("prep.cultivate.harvest"), "cultivate_harvest")
	menu._add(Loc.t("prep.back"), "go", parent_page("cultivate"))


static func _cultivate_rewards(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.cultivate.rewards")
	menu._info.text = Loc.t("prep.cultivate.rewards_preview")
	var total := 0
	for category in menu.state.CULTIVATION_REWARD_WEIGHTS:
		var weight: int = menu.state.CULTIVATION_REWARD_WEIGHTS[category]
		var name := Loc.t("prep.cultivate.reward." + category)
		menu._add(Loc.t("prep.cultivate.reward_row", [name, weight / 100.0]), "noop")
		total += weight
	menu._add(Loc.t("prep.cultivate.reward_total", [total / 100.0]), "noop")
	menu._add(Loc.t("prep.back"), "go", "cultivate")


static func _cultivate_pick(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.cultivate.title")
	var current: String = menu._cultivation_slots[menu._cultivation_slot]
	menu._info.text = Loc.t("prep.cultivate.pick", [menu._cultivation_slot + 1])
	if current != "":
		menu._add(Loc.t("prep.cultivate.remove"), "cultivate_material", "")
	for sku in Tuning.SELLABLE_SKUS:
		if Tuning.is_craft_only(sku) or not menu.state.developed.has(sku):
			continue
		var stock: int = menu.state.stock.get(sku, 0)
		var reserved: int = menu._cultivation_slots.count(sku)
		if sku == current:
			reserved -= 1
		var action := "cultivate_material" if stock > reserved else "noop"
		var key := "prep.cultivate.stock" if stock > reserved else "prep.cultivate.stock_unavailable"
		menu._add(Loc.t(key, [Tuning.sku_name(sku), stock]), action, sku, SkuIcons.row_texture(sku))
	for id in menu.state.merchant.stock:
		var held := int(menu.state.merchant.stock[id])
		var reserved: int = menu._cultivation_slots.count(id)
		if id == current:
			reserved -= 1
		if held > reserved:
			menu._add(Loc.t("prep.cultivate.stock", [Merchant.item_name(id), held]), "cultivate_material", id)
	menu._add(Loc.t("prep.back"), "go", "cultivate")


static func _fish_tank_gallery(menu: CanvasLayer) -> void:
	## Fullscreen tank + stock plate on art; no shop header／fish list rows.
	menu._title.text = Loc.t("prep.fish_tank_gallery.title")
	if menu._info:
		menu._info.text = ""
	menu._add(Loc.t("prep.fish_tank_gallery.go_fish"), "fishing_taro")
	menu._add(Loc.t("prep.back"), "go", "hub_minigames")


static func _develop(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.develop.title")
	var develop_info := Loc.t("prep.develop.info")
	if menu.tutorial_prep_restricts() and menu.tutorial_goods_sku_restricts():
		develop_info = Loc.t("tut.prep.restrict.goods_hint_develop")
	menu._info.text = menu._pair(menu._header(), menu._msg if menu._msg != "" else develop_info)
	var sku_lock: bool = menu.tutorial_goods_sku_restricts()
	for sku in Tuning.SELLABLE_SKUS:
		## Develop tutorial: only show allowlisted SKUs.
		if sku_lock and not menu.tutorial_goods_sku_allowed(sku):
			continue
		## Content gate: locked SKUs are hidden (not grey LV rows).
		if not menu.state.developed.has(sku) and not menu.state.sku_unlocked(sku):
			continue
		var icon := SkuIcons.row_texture(sku)
		if menu.state.developed.has(sku):
			menu._add(Loc.t("prep.sku.developed", [Tuning.sku_name(sku)]), "noop", sku, icon)
		else:
			menu._add(Loc.t("prep.sku.develop_row", [Tuning.sku_name(sku), int(Tuning.SKU_DEVELOP[sku])]), "dev", sku, icon)
	menu._add(Loc.t("prep.back"), "go", "hub_goods")


static func _buy(menu: CanvasLayer) -> void:
	var sku_lock: bool = menu.tutorial_goods_sku_restricts()
	## Drop qty picker if the active tutorial no longer allows that SKU.
	if menu._qty_sku != "" and sku_lock and not menu.tutorial_goods_sku_allowed(menu._qty_sku):
		menu._qty_sku = ""
	if menu._qty_sku != "":
		var name := Tuning.sku_name(menu._qty_sku)
		var each := Tuning.sku_piece_price_label(menu._qty_sku)
		menu._title.text = Loc.t("prep.stock.qty_title", [name])
		menu._info.text = Loc.t("prep.stock.qty_info", [int(menu.state.stock.get(menu._qty_sku, 0)), each])
		_build_qty(menu, Tuning.cost_for_pieces(menu._qty_sku, menu._qty_boxes))
		return
	menu._title.text = Loc.t("prep.buy.title")
	var buy_info := Loc.t("prep.buy.info")
	if menu.tutorial_prep_restricts() and sku_lock:
		buy_info = Loc.t("tut.prep.restrict.goods_hint_buy_new")
	menu._info.text = menu._pair(menu._header(), menu._msg if menu._msg != "" else buy_info)
	for sku in Tuning.SELLABLE_SKUS:
		## Buy tutorial: only show allowlisted SKUs.
		if sku_lock and not menu.tutorial_goods_sku_allowed(sku):
			continue
		## Craft-only cooked SKUs never appear in procurement.
		if Tuning.is_craft_only(sku):
			continue
		## Content gate: undeveloped＋locked SKUs hidden.
		if not menu.state.developed.has(sku) and not menu.state.sku_unlocked(sku):
			continue
		var icon := SkuIcons.row_texture(sku)
		if not menu.state.developed.has(sku):
			menu._add(Loc.t("prep.sku.need_dev", [Tuning.sku_name(sku)]), "need_develop", sku, icon)
		elif not menu.state.is_for_sale(sku):
			menu._add(Loc.t("prep.sku.buy_not_for_sale", [Tuning.sku_name(sku)]), "not_for_sale", sku, icon)
		else:
			menu._add(
				Loc.t("prep.sku.buy_row", [
					Tuning.sku_name(sku),
					int(menu.state.stock.get(sku, 0)),
					Tuning.sku_piece_price_label(sku),
					int(Tuning.SKU_COST[sku]),
				]),
				"qty",
				sku,
				icon,
			)
	menu._add(Loc.t("prep.back"), "go", "hub_goods")


static func _for_sale(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.for_sale.title")
	menu._info.text = menu._pair(menu._header(), menu._msg if menu._msg != "" else Loc.t("prep.for_sale.info"))
	var any := false
	for sku in Tuning.SELLABLE_SKUS:
		if not menu.state.developed.has(sku):
			continue
		any = true
		var on: bool = bool(menu.state.is_for_sale(sku))
		var key := "prep.sku.for_sale_on" if on else "prep.sku.for_sale_off"
		menu._add(Loc.t(key, [Tuning.sku_name(sku)]), "toggle_sale", sku, SkuIcons.row_texture(sku))
	if not any:
		menu._add(Loc.t("prep.for_sale.empty"), "noop", null)
	menu._add(Loc.t("prep.back"), "go", "hub_goods")

static func _build_qty(menu: CanvasLayer, total: int) -> void:
	PrepWidgets.clear(menu._qty_panel)
	var sku_icon := SkuIcons.make_tex_rect(String(menu._qty_sku), 48)
	sku_icon.custom_minimum_size = Vector2(48, 48)
	menu._qty_panel.add_child(sku_icon)
	var steps := HBoxContainer.new()
	steps.add_theme_constant_override("separation", 16)
	steps.mouse_filter = Control.MOUSE_FILTER_IGNORE
	steps.add_child(_qty_button(menu, "-10", 0))
	steps.add_child(_qty_button(menu, "-1", 1))
	steps.add_child(_qty_figure(menu))
	steps.add_child(_qty_button(menu, "+1", 2))
	steps.add_child(_qty_button(menu, "+10", 3))
	menu._qty_panel.add_child(steps)
	var sum := Label.new()
	sum.text = Loc.t("prep.sku.total", [total])
	sum.custom_minimum_size = Vector2(400, 48)
	UiFont.apply_label(sum, PrepWidgets.PREP_TITLE)
	sum.add_theme_color_override("font_color", Color("e07a5f") if total > menu.state.money else Color("f4d35e"))
	menu._qty_panel.add_child(sum)
	var acts := HBoxContainer.new()
	acts.add_theme_constant_override("separation", 24)
	acts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ok := PrepWidgets.bare_button(Loc.t("prep.sku.confirm_buy"), 300, 88)
	PrepWidgets.paint_btn(ok, menu._qty_focus == 4)
	ok.pressed.connect(menu._on_qty_pressed.bind(4))
	acts.add_child(ok)
	var cancel := PrepWidgets.bare_button(Loc.t("prep.chrome.dialog_no"), 300, 88)
	PrepWidgets.paint_btn(cancel, menu._qty_focus == 5)
	cancel.pressed.connect(menu._on_qty_pressed.bind(5))
	acts.add_child(cancel)
	menu._qty_panel.add_child(acts)


static func _qty_figure(menu: CanvasLayer) -> Control:
	var holder := Panel.new()
	holder.custom_minimum_size = Vector2(210, 84)
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("0e1612")
	sb.border_color = Color("f4d35e")
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(10)
	holder.add_theme_stylebox_override("panel", sb)
	var num := Label.new()
	num.text = Loc.t("prep.sku.qty", [menu._qty_boxes])
	num.position = Vector2(0, 0)
	num.size = Vector2(210, 84)
	num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiFont.apply_label(num, PrepWidgets.PREP_NUM)
	num.add_theme_color_override("font_color", Color("f4f1ea"))
	num.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(num)
	return holder


static func _qty_button(menu: CanvasLayer, text: String, focus_i: int) -> Button:
	var btn := PrepWidgets.bare_button(text, 128, 88)
	PrepWidgets.paint_btn(btn, menu._qty_focus == focus_i)
	btn.pressed.connect(menu._on_qty_pressed.bind(focus_i))
	return btn


static func _prep_row_icon(id: String) -> Texture2D:
	## Pad PrepIcons (DISPLAY) into SkillIcons-sized list slots.
	var src := PrepIcons.icon_tex(id).get_image()
	var img := Image.create(SkuIcons.ROW_W, SkuIcons.ROW_H, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	if src != null:
		var copy := src.duplicate()
		copy.resize(40, 40, Image.INTERPOLATE_NEAREST)
		img.blit_rect(copy, Rect2i(0, 0, 40, 40), Vector2i(4, 16))
	return ImageTexture.create_from_image(img)


static func _furn(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.furn.title")
	var furn_info := Loc.t("prep.furn.info")
	if menu.tutorial_prep_restricts():
		var furn_hint_key := "tut.prep.restrict.furn_hint"
		var tut_node = menu._tutorial() if menu.has_method("_tutorial") else null
		if tut_node != null and tut_node.has_method("prep_restrict"):
			var r: Dictionary = tut_node.prep_restrict()
			var override := String(r.get("furn_hint_key", ""))
			if override != "":
				furn_hint_key = override
		furn_info = Loc.t(furn_hint_key)
	menu._info.text = menu._pair(menu._header(), menu._msg if menu._msg != "" else furn_info)
	var tut_caps: Dictionary = menu.tutorial_furniture_caps()
	for type in menu.state.FURNITURE.keys():
		var spec: Dictionary = menu.state.FURNITURE[type]
		var fname := String(menu.state.furniture_name(type))
		## During open-shop tutorial: only show the allowlisted pieces.
		if not tut_caps.is_empty() and not tut_caps.has(type):
			continue
		var icon := FurnitureIcons.row_texture(type)
		if menu.state.is_grant_only_furniture(type):
			## Hide grant-only unless already owned (event-granted).
			if int(menu.state.owned.get(type, 0)) <= 0:
				continue
			var owned_g := int(menu.state.owned.get(type, 0))
			menu._add(
				Loc.t("prep.furn.event_row", [fname, owned_g, menu.state.unplaced(type)]),
				"event_furn",
				type,
				icon,
			)
			continue
		## Content gate: locked furniture hidden (not grey LV rows).
		if not menu.state.furniture_unlocked(type):
			continue
		var owned_n := int(menu.state.owned.get(type, 0))
		var row_label := Loc.t("prep.furn.buy_row", [fname, int(spec["price"]), owned_n, menu.state.unplaced(type)])
		if not tut_caps.is_empty() and owned_n >= int(tut_caps[type]):
			menu._add(Loc.t("tut.prep.restrict.furn_owned_row", [fname, owned_n]), "tut_furn_cap", type, icon)
		else:
			menu._add(row_label, "buy_f", type, icon)
	menu._add(Loc.t("prep.back"), "go", "hub_shop")


static func _expand(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.expand.title")
	menu._info.text = Loc.t("prep.expand.info", [
		menu.state.shop_scale, menu.state.grid_w, menu.state.grid_h,
		menu.state.grid_w * menu.state.grid_h, menu.state.area_cap(),
	])
	var expand_icon := _prep_row_icon("expand")
	if menu.state.shop_scale < int(menu.state.SCALE_MAX_LV):
		var nxt: int = int(menu.state.shop_scale) + 1
		menu._add(Loc.t("prep.expand.row", [nxt, int(menu.state.SCALE_COST[nxt])]), "expand", null, expand_icon)
	else:
		menu._add(Loc.t("err.max_scale"), "expand_max", null, expand_icon)
	menu._add(Loc.t("prep.back"), "go", "hub_shop")


static func _layout(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.layout.title")
	var pick_i: int = int(menu.get("_sku_pick_i"))
	if pick_i >= 0 and menu.state != null and pick_i < menu.state.placed.size():
		var list: Array = menu.call("_sku_pick_list")
		var cur := ""
		if list is Array and not list.is_empty():
			var cidx: int = clampi(int(menu.get("_sku_pick_cursor")), 0, list.size() - 1)
			cur = Tuning.sku_name(String(list[cidx]))
		menu._info.text = Loc.t("prep.layout.sku_pick", [cur])
	elif menu._hold_type != "":
		if String(menu.get("_hold_pair_id")) != "" and menu.state.is_portal_type(menu._hold_type):
			menu._info.text = Loc.t("prep.layout.portal_pair", [menu.state.furniture_name(menu._hold_type)])
		else:
			menu._info.text = Loc.t("prep.layout.holding", [menu.state.furniture_name(menu._hold_type)])
	elif menu._msg != "":
		menu._info.text = menu._msg
	else:
		menu._info.text = Loc.t("prep.layout.info")
	PrepWidgets.clear(menu._size_panel)
	menu._size_panel.add_theme_constant_override("separation", 6)
	_add_size_row(menu, Loc.t("prep.layout.width"), "w", menu.state.grid_w, 0)
	_add_size_row(menu, Loc.t("prep.layout.height"), "h", menu.state.grid_h, 1)
	## Compact area line — default text_label tall=84 was expanding SizePanel over the list.
	var area := PrepWidgets.name_label(
		Loc.t("prep.layout.area", [menu.state.grid_w * menu.state.grid_h, menu.state.area_cap()]),
		500,
		36
	)
	UiFont.apply_label(area, 22)
	area.add_theme_color_override("font_color", Color("f4d35e"))
	menu._size_panel.add_child(area)
	for type in menu.state.FURNITURE.keys():
		var n: int = int(menu.state.unplaced(type))
		if n > 0:
			menu._add(
				Loc.t("prep.layout.drag", [menu.state.furniture_name(type), n]),
				"hold",
				type,
				FurnitureIcons.row_texture(type),
			)
	menu._add(Loc.t("prep.layout.focus_map"), "map_focus", null)
	menu._add(Loc.t("prep.back"), "go", "hub_shop")
	## Re-clamp after children. If the rows still exceed 148, drop the list below them.
	var size_h := maxf(148.0, menu._size_panel.get_combined_minimum_size().y)
	size_h = minf(size_h, PrepWidgets.CONTENT_BOTTOM - PrepWidgets.CONTENT_TOP - 168.0)
	menu._size_panel.custom_minimum_size = Vector2(500, size_h)
	menu._size_panel.size = Vector2(500, size_h)
	menu._size_panel.clip_contents = true
	var list_top := PrepWidgets.CONTENT_TOP + size_h + 8.0
	menu._list.position = Vector2(PrepWidgets.MARGIN, list_top)
	menu._list.size = Vector2(500, maxf(120.0, PrepWidgets.CONTENT_BOTTOM - list_top))
	menu._grid.queue_redraw()


static func _compact_step(text: String, on: bool, cb: Callable, tall: float) -> Button:
	var btn := PrepWidgets.step_button(text, on, cb, tall, 72.0)
	btn.add_theme_font_size_override("font_size", UiFont.px(20))
	btn.custom_minimum_size = Vector2(72, tall)
	btn.clip_text = true
	return btn


static func _add_size_row(menu: CanvasLayer, title: String, axis: String, value: int, row: int) -> void:
	const ROW_H := 44.0
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 10)
	line.custom_minimum_size = Vector2(0, ROW_H)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var lab := PrepWidgets.name_label("%s  %d" % [title, value], 160, ROW_H)
	UiFont.apply_label(lab, 24)
	line.add_child(lab)
	line.add_child(_compact_step(
		"+",
		menu._on_size_btns and menu._size_row == row and menu._size_side == 1,
		menu._on_size_pressed.bind(axis, 1, row),
		ROW_H
	))
	line.add_child(_compact_step(
		"-",
		menu._on_size_btns and menu._size_row == row and menu._size_side == -1,
		menu._on_size_pressed.bind(axis, -1, row),
		ROW_H
	))
	menu._size_panel.add_child(line)


static func _staff_tabs(menu: CanvasLayer, active: String) -> void:
	var general := Loc.t("prep.staff.tab_general")
	var elite := Loc.t("prep.staff.tab_elite")
	if active == "clerks":
		general = Loc.t("prep.staff.tab_general_on")
	else:
		elite = Loc.t("prep.staff.tab_elite_on")
	menu._add(general, "go", "clerks")
	menu._add(elite, "go", "elite_clerks")


static func _role_label(role_id: String) -> String:
	match String(role_id):
		"cashier":
			return Loc.t("prep.role.cashier")
		"security":
			return Loc.t("prep.role.security")
		"cleaner":
			return Loc.t("prep.role.cleaner")
		_:
			return Loc.t("prep.role.restock")


static func _clerks(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.clerks.title")
	menu._info.text = Loc.t("prep.hire.info", [menu.state.clerks.size(), menu.state.hire_limit(), menu.state.WAGE])
	_staff_tabs(menu, "clerks")
	menu._add(Loc.t("prep.hire.recruit"), "hire", null)
	for i in menu.state.clerks.size():
		var c: Dictionary = menu.state.clerks[i]
		var role_id := String(c["role"])
		var role := _role_label(role_id)
		if menu.state.merchant.away("clerk", String(c.get("merchant_id", ""))):
			menu._add(Loc.t("merchant.clerk", [i + 1, Loc.t("merchant.away")]), "noop")
			continue
		menu._add(
			Loc.t("prep.hire.clerk_row_place", [
				i + 1,
				Loc.t("prep.staff.place_hq"),
				role,
				int(c["register"]) + 1,
			]),
			"role",
			i
		)
		if role_id == "cashier":
			menu._add(Loc.t("prep.hire.reassign"), "reg", i)
		menu._add(Loc.t("prep.hire.fire", [(i + 1)]), "fire", i)
	## Roster view: elites also listed with store／post so HQ staff page shows everyone.
	if not menu.state.elite_clerks.is_empty():
		menu._add(Loc.t("prep.staff.elite_header"), "noop", null)
		var EliteClerkCatalog = load("res://scripts/session/elite_clerk_catalog.gd")
		for row in menu.state.elite_clerks:
			var eid := String(row.get("id", ""))
			menu._add(
				Loc.t("prep.staff.elite_row", [
					EliteClerkCatalog.display_name(eid),
					_elite_place_text(row),
				]),
				"elite_open_detail",
				eid
			)
	menu._add(Loc.t("prep.back"), "go", parent_page("clerks"))


static func _elite_clerks(menu: CanvasLayer) -> void:
	var EliteClerkCatalog = load("res://scripts/session/elite_clerk_catalog.gd")
	menu._title.text = Loc.t("prep.elite_clerks.title")
	menu._info.text = Loc.t("prep.elite_clerks.info", [menu.state.elite_clerks.size()])
	_staff_tabs(menu, "elite_clerks")
	if menu.state.elite_clerks.is_empty():
		menu._add(Loc.t("prep.elite_clerks.empty"), "noop", null)
	else:
		for row in menu.state.elite_clerks:
			var eid := String(row.get("id", ""))
			var lv := int(row.get("level", 1))
			var place := _elite_place_text(row)
			var roles_txt := _elite_roles_text(row.get("roles", []))
			menu._add(
				Loc.t("prep.elite_clerks.row", [EliteClerkCatalog.display_name(eid), lv, place, roles_txt]),
				"elite_open_detail",
				eid
			)
	if ProductVersion.test_tools_enabled():
		menu._add(Loc.t("prep.elite_clerks.debug_unlock"), "elite_debug_unlock", null)
	menu._add(Loc.t("prep.back"), "go", "home")


static func _elite_roles_text(raw) -> String:
	var parts: PackedStringArray = PackedStringArray()
	if raw is Array:
		for r in raw:
			parts.append(_role_label(String(r)))
	if parts.is_empty():
		return Loc.t("prep.elite_clerks.no_roles")
	return ", ".join(parts)


static func _elite_assignment_dict(row: Dictionary) -> Variant:
	var raw = row.get("assignment", null)
	if raw == null or not (raw is Dictionary):
		return null
	var theme_id := String(raw.get("theme_id", ""))
	var post := String(raw.get("post", ""))
	if theme_id == "" or post == "":
		return null
	return {"theme_id": theme_id, "post": post}


static func _elite_place_text(row: Dictionary) -> String:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var asn = _elite_assignment_dict(row)
	if asn is Dictionary:
		return Loc.t("prep.staff.place_branch", [
			Loc.t(BranchRules.store_display_key(String(asn.get("theme_id", "")))),
			Loc.t(BranchRules.post_label_key(String(asn.get("post", "")))),
		])
	if bool(row.get("on_duty", true)):
		return Loc.t("prep.staff.place_hq")
	return Loc.t("prep.staff.place_off")


static func _elite_clerk_detail(menu: CanvasLayer) -> void:
	var EliteClerkCatalog = load("res://scripts/session/elite_clerk_catalog.gd")
	var eid := String(menu.get("_elite_focus_id"))
	var row: Dictionary = menu.state.elite_clerk_row(eid)
	if row.is_empty():
		menu._title.text = Loc.t("prep.elite_clerks.title")
		menu._info.text = Loc.t("err.elite_clerk_not_owned")
		menu._add(Loc.t("prep.back"), "go", "elite_clerks")
		return
	var lv := int(row.get("level", 1))
	## `load()` / `menu.state` are untyped — annotate so `:=` inference does not fail.
	var lv_max: int = EliteClerkCatalog.level_max(eid)
	var stats: Dictionary = menu.state.elite_stats(eid)
	var skill: String = EliteClerkCatalog.skill_id(eid)
	var cost: int = menu.state.elite_upgrade_cost(eid)
	menu._title.text = EliteClerkCatalog.display_name(eid)
	var info := Loc.t("prep.elite_clerk.detail_info", [
		EliteClerkCatalog.bio(eid),
		lv,
		lv_max,
		int(stats.get("str", 0)),
		int(stats.get("agi", 0)),
		int(stats.get("int", 0)),
		EliteClerkCatalog.skill_name(skill),
		EliteClerkCatalog.skill_blurb(skill),
		_elite_roles_text(row.get("roles", [])),
		EliteClerkCatalog.max_posts(eid),
	])
	info = Loc.t("prep.staff.place_line", [_elite_place_text(row)]) + "\n" + info
	if menu._msg != "":
		info = menu._pair(info, menu._msg)
	menu._info.text = info
	var duty_label := Loc.t(
		"prep.elite_clerk.toggle_duty_off" if bool(row.get("on_duty", true))
		else "prep.elite_clerk.toggle_duty_on"
	)
	if _elite_assignment_dict(row) != null and not bool(row.get("on_duty", true)):
		duty_label = Loc.t("prep.elite_clerk.recall_hq")
	menu._add(duty_label, "elite_toggle_duty", eid)
	for role_id in EliteClerkCatalog.allowed_roles(eid):
		var roles: Array = []
		var raw = row.get("roles", [])
		if raw is Array:
			for x in raw:
				roles.append(String(x))
		var marked := roles.has(role_id)
		var label := Loc.t(
			"prep.elite_clerk.role_on" if marked else "prep.elite_clerk.role_off",
			[_role_label(role_id)]
		)
		menu._add(label, "elite_toggle_role", {"id": eid, "role": role_id})
	var roles_now: Array = []
	var raw_roles = row.get("roles", [])
	if raw_roles is Array:
		for x in raw_roles:
			roles_now.append(String(x))
	if roles_now.has("cashier"):
		menu._add(
			Loc.t("prep.elite_clerk.reassign", [int(row.get("register", 0)) + 1]),
			"elite_reg",
			eid
		)
	if lv < lv_max:
		menu._add(Loc.t("prep.elite_clerk.upgrade", [cost]), "elite_upgrade", eid)
	else:
		menu._add(Loc.t("prep.elite_clerk.upgrade_max"), "noop", null)
	menu._add(Loc.t("prep.back"), "go", "elite_clerks")


static func _confirm(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.confirm.title") + "？"
	var wage: int = int(menu.state.WAGE) * menu.state.clerks.size()
	var info := Loc.t("prep.open.wage_info", [wage])
	if menu.demo != null and bool(menu.demo.get("elite_test_active")):
		var mode := String(menu.demo.call("elite_test_label"))
		info += "\n" + Loc.t("prep.elite_test.confirm_note", [mode])
	if "task_test_mode" in menu.state and String(menu.state.task_test_mode) == "random":
		info += "\n" + Loc.t("prep.random_tasks.confirm_note", [int(menu.state.task_test_seed)])
	if ProductVersion.test_tools_enabled() and menu.demo != null and menu.demo.has_method("play_is_easy"):
		var easy := bool(menu.demo.call("play_is_easy"))
		info += "\n" + Loc.t("prep.difficulty.confirm_easy" if easy else "prep.difficulty.confirm_normal")
	var web_solo := OS.has_feature("web")
	if web_solo:
		menu._local_seats = 1
		info += "\n" + Loc.t("prep.confirm.players_web")
	else:
		info += "\n" + Loc.t("prep.confirm.players") + "：" + (
			Loc.t("prep.confirm.players_2") if menu._local_seats >= 2 else Loc.t("prep.confirm.players_1")
		)
		info += "\n" + _confirm_host_look_line(menu)
		if menu._local_seats >= 2:
			menu._ensure_guest_store()
			menu._auto_pick_guest_slot()
			var gi: int = int(menu._guest_slot_index)
			if gi >= 0 and not menu._guest_store.is_empty(gi):
				info += "\n" + Loc.t("prep.confirm.guest_selected", [gi + 1, menu._guest_store.label_for(gi)])
				info += "\n" + _confirm_guest_look_line(menu, gi)
			else:
				info += "\n" + Loc.t("prep.confirm.guest_none")
	menu._info.text = info
	if not web_solo:
		menu._add(Loc.t("prep.confirm.players_1"), "set_seats", 1)
		menu._add(Loc.t("prep.confirm.players_2"), "set_seats", 2)
		if menu._local_seats >= 2:
			menu._ensure_guest_store()
			for i in 3:
				var lab := Loc.t("prep.confirm.guest_slot", [i + 1, menu._guest_store.label_for(i)])
				if menu._guest_store.is_empty(i):
					menu._add(Loc.t("prep.confirm.guest_clone", [i + 1]), "clone_guest_slot", i)
					menu._add(Loc.t("prep.confirm.guest_blank_btn", [i + 1]), "blank_guest_slot", i)
				else:
					menu._add(lab, "pick_guest_slot", i)
			if menu._guest_slot_index >= 0 and not menu._guest_store.is_empty(menu._guest_slot_index):
				menu._add(Loc.t("prep.confirm.cycle_guest_tint"), "cycle_guest_tint", null)
	menu._add(Loc.t("prep.open.start_funds", [(menu.state.money - wage)]), "open", null)
	if not web_solo and SessionService.lan_available():
		menu._add(Loc.t("lobby.host"), "lan_host", null)
		menu._add(Loc.t("lobby.join"), "go", "lan_join")
	if not web_solo:
		## Always offer Steam entry; errors if GodotSteam missing (§13).
		menu._add(Loc.t("lobby.steam_host"), "steam_host", null)
		menu._add(Loc.t("lobby.steam_join"), "go", "steam_join")
	menu._add(Loc.t("prep.back"), "go", "home")


static func _lobby(menu: CanvasLayer) -> void:
	if SessionService.is_steam():
		menu._title.text = Loc.t("lobby.title_steam")
	elif SessionService.is_lan():
		menu._title.text = Loc.t("lobby.title")
	else:
		menu._title.text = Loc.t("lobby.title_local")
	var lines: PackedStringArray = []
	if SessionService.is_steam():
		if SessionService.is_server():
			lines.append(Loc.t("lobby.steam_host_info", [SessionService.steam_lobby_id]))
		else:
			lines.append(Loc.t("lobby.steam_joined", [SessionService.steam_lobby_id]))
	elif SessionService.is_lan():
		if SessionService.is_server():
			lines.append(Loc.t("lobby.host_port", [SessionService.lan_port]))
		else:
			lines.append(Loc.t("lobby.joined", [SessionService.join_address, SessionService.lan_port]))
	else:
		lines.append(Loc.t("lobby.local_info"))
	lines.append(Loc.t("lobby.between_day_hint"))
	lines.append(Loc.t("lobby.remaining", [SessionService.seats_remaining()]))
	for s in SeatTable.seat_ids():
		var ready := Loc.t("lobby.ready_yes" if SeatTable.is_seat_ready(s) else "lobby.ready_no")
		var mine := SeatTable.seat_owned_locally(s)
		var tag := Loc.t("lobby.you") if mine else Loc.t("lobby.peer", [SeatTable.owner_peer_of(s)])
		lines.append(Loc.t("lobby.seat_row", [s + 1, tag, ready]))
	menu._info.text = "\n".join(lines)
	_layout_lobby_panels(menu, lines.size())
	## Between-day／pre-day prep without leaving the room (§12.10).
	menu._add(Loc.t("lobby.prep_char"), "go", "hub_char")
	if SessionService.is_server():
		menu._add(Loc.t("lobby.prep_shop"), "go", "home")
	## Toggle ready for locally owned seats (list sits below seat status).
	for s in SeatTable.seat_ids():
		if SeatTable.seat_owned_locally(s):
			var lab := Loc.t("lobby.toggle_ready", [s + 1])
			menu._add(lab, "lobby_ready", s)
	if SessionService.is_server():
		if SessionService.is_steam():
			menu._add(Loc.t("lobby.steam_invite"), "lobby_invite", null)
		if SessionService.all_ready():
			menu._add(Loc.t("lobby.start"), "lobby_start", null)
		else:
			menu._add(Loc.t("lobby.start_blocked"), "noop", null)
		menu._add(Loc.t("lobby.close"), "lobby_close", null)
	else:
		menu._add(Loc.t("lobby.leave"), "lobby_close", null)


static func _lan_join(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("lobby.join_title")
	var addr := String(menu._lan_address)
	if addr.is_empty():
		addr = "127.0.0.1"
	var web_solo := OS.has_feature("web")
	if web_solo:
		menu._local_seats = 1
	var claim := 1 if web_solo else clampi(menu._local_seats, 1, 2)
	var info := Loc.t("lobby.join_info", [addr])
	info += "\n" + Loc.t("lobby.join_claim", [
		Loc.t("lobby.claim_2") if claim >= 2 else Loc.t("lobby.claim_1")
	])
	if claim >= 2:
		menu._ensure_guest_store()
		menu._auto_pick_guest_slot()
		var gi: int = int(menu._guest_slot_index)
		if gi >= 0 and not menu._guest_store.is_empty(gi):
			info += "\n" + Loc.t("prep.confirm.guest_selected", [gi + 1, menu._guest_store.label_for(gi)])
			info += "\n" + _confirm_guest_look_line(menu, gi)
		else:
			info += "\n" + Loc.t("prep.confirm.guest_none")
		info += "\n" + Loc.t("lobby.join_claim2_hint")
	menu._info.text = info
	menu._ensure_lan_address_edit(addr)
	_layout_lobby_panels(menu, info.split("\n").size())
	if not web_solo:
		menu._add(Loc.t("lobby.claim_1"), "set_seats", 1)
		menu._add(Loc.t("lobby.claim_2"), "set_seats", 2)
		if claim >= 2:
			menu._ensure_guest_store()
			for i in 3:
				var lab := Loc.t("prep.confirm.guest_slot", [i + 1, menu._guest_store.label_for(i)])
				if menu._guest_store.is_empty(i):
					menu._add(Loc.t("prep.confirm.guest_clone", [i + 1]), "clone_guest_slot", i)
					menu._add(Loc.t("prep.confirm.guest_blank_btn", [i + 1]), "blank_guest_slot", i)
				else:
					menu._add(lab, "pick_guest_slot", i)
			if menu._guest_slot_index >= 0 and not menu._guest_store.is_empty(menu._guest_slot_index):
				menu._add(Loc.t("prep.confirm.cycle_guest_tint"), "cycle_guest_tint", null)
	menu._add(Loc.t("lobby.join_confirm"), "lan_join_do", null)
	menu._add(Loc.t("lobby.addr_localhost"), "lan_addr", "127.0.0.1")
	menu._add(Loc.t("prep.back"), "go", "confirm")


static func _steam_join(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("lobby.steam_join_title")
	var web_solo := OS.has_feature("web")
	if web_solo:
		menu._local_seats = 1
	var claim := 1 if web_solo else clampi(menu._local_seats, 1, 2)
	var from_invite: bool = bool(menu._steam_join_from_invite)
	var lobby_s := String(menu._steam_lobby_draft)
	if lobby_s.is_empty():
		lobby_s = "0"
	var info: String
	if from_invite:
		info = Loc.t("lobby.steam_join_invite_info", [lobby_s])
	else:
		info = Loc.t("lobby.steam_join_info", [lobby_s])
	info += "\n" + Loc.t("lobby.join_claim", [
		Loc.t("lobby.claim_2") if claim >= 2 else Loc.t("lobby.claim_1")
	])
	if not SessionService.steam_available():
		info += "\n" + Loc.t("lobby.steam_sdk_hint")
	if claim >= 2:
		menu._ensure_guest_store()
		menu._auto_pick_guest_slot()
		var gi: int = int(menu._guest_slot_index)
		if gi >= 0 and not menu._guest_store.is_empty(gi):
			info += "\n" + Loc.t("prep.confirm.guest_selected", [gi + 1, menu._guest_store.label_for(gi)])
			info += "\n" + _confirm_guest_look_line(menu, gi)
		else:
			info += "\n" + Loc.t("prep.confirm.guest_none")
		info += "\n" + Loc.t("lobby.join_claim2_hint")
	menu._info.text = info
	if from_invite:
		menu._hide_steam_lobby_edit()
		menu._steam_lobby_draft = lobby_s
	else:
		menu._ensure_steam_lobby_edit(lobby_s)
	_layout_lobby_panels(menu, info.split("\n").size())
	if not web_solo:
		menu._add(Loc.t("lobby.claim_1"), "set_seats", 1)
		menu._add(Loc.t("lobby.claim_2"), "set_seats", 2)
		if claim >= 2:
			menu._ensure_guest_store()
			for i in 3:
				var lab := Loc.t("prep.confirm.guest_slot", [i + 1, menu._guest_store.label_for(i)])
				if menu._guest_store.is_empty(i):
					menu._add(Loc.t("prep.confirm.guest_clone", [i + 1]), "clone_guest_slot", i)
					menu._add(Loc.t("prep.confirm.guest_blank_btn", [i + 1]), "blank_guest_slot", i)
				else:
					menu._add(lab, "pick_guest_slot", i)
			if menu._guest_slot_index >= 0 and not menu._guest_store.is_empty(menu._guest_slot_index):
				menu._add(Loc.t("prep.confirm.cycle_guest_tint"), "cycle_guest_tint", null)
	menu._add(Loc.t("lobby.steam_join_confirm"), "steam_join_do", null)
	menu._add(Loc.t("prep.back"), "go", "confirm")


static func _confirm_host_look_line(menu: CanvasLayer) -> String:
	const SkinCatalog = preload("res://scripts/session/skin_catalog.gd")
	var sid := String(menu.state.appearance_skin_id()) if menu.state.has_method("appearance_skin_id") else String(menu.state.skin_id)
	return Loc.t("prep.confirm.host_look", [SkinCatalog.display_name(sid), int(menu.state.tint)])


static func _confirm_guest_look_line(menu: CanvasLayer, slot_i: int) -> String:
	const SkinCatalog = preload("res://scripts/session/skin_catalog.gd")
	var sheet = menu._guest_store.get_sheet(slot_i)
	if sheet == null:
		return ""
	var sid := String(sheet.appearance_skin_id()) if sheet.has_method("appearance_skin_id") else String(sheet.skin_id)
	return Loc.t("prep.confirm.guest_look", [SkinCatalog.display_name(sid), int(sheet.tint)])


static func _elite_test(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.elite_test.title")
	menu._info.text = Loc.t("prep.elite_test.info")
	for lv in range(1, 7):
		menu._add(Loc.t("prep.elite_test.lv", [lv]), "elite_open", lv)
	menu._add(Loc.t("prep.elite_test.mixed"), "elite_open", 0)
	menu._add(Loc.t("prep.back"), "go", "home")


static func _sfx(menu: CanvasLayer) -> void:
	menu._title.text = Loc.t("prep.sfx.title")
	menu._info.text = Loc.t("prep.sfx.info")
	for pri in ["P0", "P1", "P2"]:
		menu._add("—— %s ——" % pri, "noop", null)
		for e in SfxCatalog.by_priority(pri):
			var sid := String(e["id"])
			var group := String(e.get("group", ""))
			var trigger := String(e.get("trigger", ""))
			if trigger == "":
				menu._add("[%s] %s　▶" % [group, sid], "play_sfx", sid)
			else:
				menu._add("[%s] %s　▶　%s" % [group, sid, trigger], "play_sfx", sid)
	menu._add(Loc.t("prep.back"), "go", "hub_sys")


static func _kind_label(kind: String) -> String:
	match kind:
		"active":
			return Loc.t("prep.kind.active")
		"passive":
			return Loc.t("prep.kind.passive")
		"ultimate":
			return Loc.t("prep.kind.ult")
		_:
			return kind


static func _branches(menu: CanvasLayer) -> void:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	menu._title.text = Loc.t("prep.branch.title")
	if not menu.state.branch_system_unlocked():
		menu._info.text = Loc.t("prep.branch.locked")
		menu._add(Loc.t("prep.back"), "go", "home")
		return
	var ids: Array[String] = ThemeStoreSnapshot.branch_candidate_ids(menu.state)
	menu._info.text = Loc.t("prep.branch.info", [ids.size()])
	if ids.is_empty():
		menu._add(Loc.t("prep.branch.empty"), "noop", null)
	else:
		for tid in ids:
			var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(menu.state, tid)
			var posts: Dictionary = BranchRules.normalize_posts(snap.get("branch_posts", null))
			var has_mgr := BranchRules.has_manager(posts)
			var status := Loc.t("prep.branch.status_ready" if has_mgr else "prep.branch.status_closed")
			var policy := Loc.t(BranchRules.policy_label_key(String(snap.get("policy", BranchRules.POLICY_BALANCED))))
			menu._add(
				Loc.t("prep.branch.row", [Loc.t(BranchRules.store_display_key(tid)), status, policy]),
				"branch_open",
				tid
			)
	menu._add(Loc.t("prep.back"), "go", "home")


static func _branch_detail(menu: CanvasLayer) -> void:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	var tid := String(menu.get("_branch_focus_id"))
	var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(menu.state, tid)
	if snap.is_empty():
		menu._title.text = Loc.t("prep.branch.title")
		menu._info.text = Loc.t("err.branch_store_missing", [tid])
		menu._add(Loc.t("prep.back"), "go", "branches")
		return
	var posts: Dictionary = BranchRules.normalize_posts(snap.get("branch_posts", null))
	var policy := BranchRules.normalize_policy(String(snap.get("policy", BranchRules.POLICY_BALANCED)))
	menu._title.text = Loc.t(BranchRules.store_display_key(tid))
	menu._info.text = Loc.t("prep.branch.detail_info", [
		Loc.t(BranchRules.policy_label_key(policy)),
		Loc.t("prep.branch.status_ready" if BranchRules.has_manager(posts) else "prep.branch.status_closed"),
		int(snap.get("shop_rating", 0)),
		int(snap.get("shop_scale", 1)),
	])
	menu._add(Loc.t("prep.branch.cycle_policy", [Loc.t(BranchRules.policy_label_key(policy))]), "branch_cycle_policy", tid)
	menu._add(Loc.t("prep.branch.open_posts"), "go", "branch_posts")
	menu._add(Loc.t("prep.branch.open_buy"), "go", "branch_buy")
	menu._add(Loc.t("prep.branch.open_sale"), "go", "branch_sale")
	menu._add(Loc.t("prep.back"), "go", "branches")


static func _branch_buy(menu: CanvasLayer) -> void:
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	var tid := String(menu.get("_branch_focus_id"))
	var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(menu.state, tid)
	menu._title.text = Loc.t("prep.branch.buy_title")
	menu._info.text = Loc.t("prep.branch.buy_info", [menu.state.money])
	var developed = snap.get("developed", {})
	var for_sale = snap.get("for_sale", {})
	var stock = snap.get("stock", {})
	var any := false
	if developed is Dictionary:
		var skus: Array = developed.keys()
		skus.sort()
		for sku_raw in skus:
			var sku := String(sku_raw)
			if not bool(developed.get(sku, false)):
				continue
			if Tuning.is_craft_only(sku):
				continue
			if for_sale is Dictionary and for_sale.has(sku) and not bool(for_sale[sku]):
				continue
			any = true
			var have := int(stock.get(sku, 0)) if stock is Dictionary else 0
			var unit := Tuning.cost_for_pieces(sku, 1)
			menu._add(
				Loc.t("prep.branch.buy_row", [Tuning.sku_name(sku), have, unit]),
				"branch_buy_stock",
				{"theme_id": tid, "sku": sku}
			)
	if not any:
		menu._add(Loc.t("prep.branch.buy_empty"), "noop", null)
	menu._add(Loc.t("prep.back"), "go", "branch")


static func _branch_sale(menu: CanvasLayer) -> void:
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	var tid := String(menu.get("_branch_focus_id"))
	var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(menu.state, tid)
	menu._title.text = Loc.t("prep.branch.sale_title")
	menu._info.text = Loc.t("prep.branch.sale_info")
	var developed = snap.get("developed", {})
	var for_sale = snap.get("for_sale", {})
	if developed is Dictionary:
		var skus: Array = developed.keys()
		skus.sort()
		for sku_raw in skus:
			var sku := String(sku_raw)
			if not bool(developed.get(sku, false)):
				continue
			if Tuning.is_craft_only(sku):
				continue
			var on := true
			if for_sale is Dictionary and for_sale.has(sku):
				on = bool(for_sale[sku])
			var flag := Loc.t("prep.branch.sale_on" if on else "prep.branch.sale_off")
			menu._add(
				Loc.t("prep.branch.sale_row", [sku, flag]),
				"branch_toggle_sale",
				{"theme_id": tid, "sku": sku}
			)
	menu._add(Loc.t("prep.back"), "go", "branch")


static func _branch_posts(menu: CanvasLayer) -> void:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	var EliteClerkCatalog = preload("res://scripts/session/elite_clerk_catalog.gd")
	var tid := String(menu.get("_branch_focus_id"))
	var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(menu.state, tid)
	var posts: Dictionary = BranchRules.normalize_posts(snap.get("branch_posts", null))
	menu._title.text = Loc.t("prep.branch.posts_title")
	menu._info.text = Loc.t("prep.branch.posts_info")
	for post in BranchRules.POST_IDS:
		var ref = posts.get(post, null)
		var who := Loc.t("prep.branch.post_empty")
		if ref is Dictionary:
			if String(ref.get("kind", "")) == "elite":
				who = EliteClerkCatalog.display_name(String(ref.get("id", "")))
			elif String(ref.get("kind", "")) == "clerk":
				who = Loc.t("prep.branch.post_clerk", [int(ref.get("id", 0)) + 1])
		menu._add(
			Loc.t("prep.branch.post_row", [Loc.t(BranchRules.post_label_key(post)), who]),
			"branch_open_post_pick",
			{"theme_id": tid, "post": post}
		)
	menu._add(Loc.t("prep.back"), "go", "branch")


static func _branch_post_pick(menu: CanvasLayer) -> void:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	var EliteClerkCatalog = preload("res://scripts/session/elite_clerk_catalog.gd")
	var tid := String(menu.get("_branch_focus_id"))
	var post := String(menu.get("_branch_focus_post"))
	var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(menu.state, tid)
	var posts: Dictionary = BranchRules.normalize_posts(snap.get("branch_posts", null))
	var cur = posts.get(post, null)
	var store_name := Loc.t(BranchRules.store_display_key(tid))
	menu._title.text = Loc.t(
		"prep.branch.post_pick_title",
		[Loc.t(BranchRules.post_label_key(post))]
	)
	menu._info.text = Loc.t("prep.branch.post_pick_info")
	var empty_mark := "○ "
	if cur == null:
		empty_mark = "✓ "
	menu._add(
		empty_mark + Loc.t("prep.branch.post_empty"),
		"branch_set_post",
		{"theme_id": tid, "post": post, "kind": "", "id": ""}
	)
	menu._add(Loc.t("prep.staff.branch_clerk_header"), "noop", null)
	var clerks_arr = snap.get("clerks", [])
	if clerks_arr is Array:
		if clerks_arr.is_empty():
			menu._add(Loc.t("prep.staff.branch_clerk_empty"), "noop", null)
		for i in clerks_arr.size():
			if menu.state.merchant.away("clerk", String(clerks_arr[i].get("merchant_id", ""))):
				continue
			var occupied := _branch_post_of_ref(posts, "clerk", str(i))
			var mark := "○ "
			if cur is Dictionary and String(cur.get("kind", "")) == "clerk" and int(cur.get("id", -1)) == i:
				mark = "✓ "
			var place := Loc.t("prep.staff.place_unassigned")
			if occupied != "":
				place = Loc.t("prep.staff.place_branch", [
					store_name,
					Loc.t(BranchRules.post_label_key(occupied)),
				])
			var label := Loc.t("prep.branch.post_pick_row", [
				Loc.t("prep.branch.post_clerk", [i + 1]),
				place,
			])
			menu._add(
				mark + label,
				"branch_set_post",
				{"theme_id": tid, "post": post, "kind": "clerk", "id": i}
			)
	menu._add(Loc.t("prep.staff.elite_header"), "noop", null)
	if menu.state.elite_clerks.is_empty():
		menu._add(Loc.t("prep.elite_clerks.empty"), "noop", null)
	for erow in menu.state.elite_clerks:
		var eid := String(erow.get("id", ""))
		if eid == "" or menu.state.merchant.away("elite", eid):
			continue
		var mark_e := "○ "
		if cur is Dictionary and String(cur.get("kind", "")) == "elite" and String(cur.get("id", "")) == eid:
			mark_e = "✓ "
		var label_e := Loc.t("prep.branch.post_pick_row", [
			EliteClerkCatalog.display_name(eid),
			_elite_place_text(erow),
		])
		menu._add(
			mark_e + label_e,
			"branch_set_post",
			{"theme_id": tid, "post": post, "kind": "elite", "id": eid}
		)
	menu._add(Loc.t("prep.back"), "go", "branch_posts")


static func _branch_post_of_ref(posts: Dictionary, kind: String, id_s: String) -> String:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	for p in BranchRules.POST_IDS:
		var ref = posts.get(p, null)
		if ref is Dictionary and String(ref.get("kind", "")) == kind and str(ref.get("id", "")) == id_s:
			return String(p)
	return ""
