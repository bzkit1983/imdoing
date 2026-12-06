extends CanvasLayer
## Shop-prep coordinator. Shell UI lives in scenes/prep_menu.tscn; pages in scripts/prep/.
## InputMap via Controls: move_*, interact, cancel, rotate.

const Tuning = preload("res://scripts/tuning.gd")
const Skills = preload("res://scripts/skills.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const StateScript = preload("res://scripts/game_state.gd")
const PrepWidgets = preload("res://scripts/prep/prep_widgets.gd")
const SkillIcons = preload("res://scripts/skill_icons.gd")
const PrepPages = preload("res://scripts/prep/prep_pages.gd")
const DasherTrial = preload("res://scenes/dasher_trial.tscn")
const CanDefenseTrial = preload("res://scenes/can_defense_trial.tscn")
const CashierDuel = preload("res://scenes/cashier_duel.tscn")
const BunDuel = preload("res://scenes/bun_duel.tscn")
const HoopAceTrial = preload("res://scenes/hoop_ace_trial.tscn")
const SwissLungTrial = preload("res://scenes/swiss_lung_trial.tscn")
const ThiefSniperTrial = preload("res://scenes/thief_sniper_trial.tscn")
const FishingTaroScript = preload("res://scripts/prep/fishing_taro.gd")
const FishTankGalleryArt = preload("res://scripts/prep/fish_tank_gallery_art.gd")
const MetalRushTrial = preload("res://scenes/metal_rush_trial.tscn")
const PrepGridView = preload("res://scripts/prep/prep_grid_view.gd")
const ProductVersion = preload("res://scripts/product_version.gd")
const SkinCatalog = preload("res://scripts/session/skin_catalog.gd")
const CharacterSheet = preload("res://scripts/session/character_sheet.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const RatingRules = preload("res://scripts/session/rating_rules.gd")
const SettingsActions = preload("res://scripts/ui/settings_actions.gd")
const StoryDebug = preload("res://scripts/prep/story_debug.gd")

const PREP_TITLE := PrepWidgets.PREP_TITLE
const PREP_INFO := PrepWidgets.PREP_INFO
const PREP_LIST := PrepWidgets.PREP_LIST
const PREP_HINT := PrepWidgets.PREP_HINT

signal start_day

var demo: Node
var _ops_loadout = preload("res://scripts/prep/prep_ops_loadout.gd").new()
var state: StateScript

## LAN join address draft (M2).
var _lan_address: String = "127.0.0.1"
var _lan_addr_edit: LineEdit = null
## Steam lobby id draft (M3).
var _steam_lobby_draft: String = "0"
var _steam_lobby_edit: LineEdit = null
## True when join UI came from Overlay／cmdline invite (§13.6) — hide ID field.
var _steam_join_from_invite: bool = false

var _page: String = "scenario"
var _overlay_mode: bool = false
var _overlay_root_page: String = ""
var _index: int = 0
var _skill_set: int = 0
var _rename_draft: String = ""
var _rename_lower: bool = false
## Elite clerk detail focus id (prep elite_clerk page).
var _elite_focus_id: String = ""
var _branch_focus_id: String = ""
var _branch_focus_post: String = ""
var _rows: Array[Dictionary] = []
var _qty_sku: String = ""
var _qty_boxes: int = 1
var _qty_focus: int = 2
var _hold_type: String = ""
var _hold_rot: int = 0
## Pad/keyboard layout: "map" moves the grid cursor; "list" is size row + inventory list.
var _layout_focus: String = "map"
## True when the held piece was lifted off the grid (cancel restores origin).
var _hold_from_map: bool = false
var _hold_origin := Vector2i.ZERO
## Preserved when picking up a restock rack so place/cancel keeps its default SKU.
var _hold_default_sku: String = ""
## Portal pair-in-progress: after placing first end, keep hold until second is placed.
var _hold_pair_id: String = ""
## Layout interact hold: short = pick up / place; long on restock = default SKU picker.
var _layout_act_held: bool = false
var _layout_act_time: float = 0.0
var _layout_act_long: bool = false
## Layout cancel hold while lifting from map: short = restore; long = recall to stock.
var _layout_cancel_held: bool = false
var _layout_cancel_time: float = 0.0
var _layout_cancel_long: bool = false
## Mouse long-press on a placed restock → default SKU picker (M&K ops tip).
var _layout_mouse_sku_armed: bool = false
var _layout_mouse_sku_time: float = 0.0
var _layout_mouse_sku_hit: int = -1
## ≥0 while choosing default_sku for placed[index].
var _sku_pick_i: int = -1
var _sku_pick_cursor: int = 0
var _cursor := Vector2i(2, 2)
var _drag_on: bool = false
var _drag_moved: bool = false
var _drag_inside: bool = false
var _drag_type: String = ""
var _drag_rot: int = 0
var _drag_from: int = -1
var _drag_grab := Vector2i.ZERO
var _drag_press := Vector2.ZERO
var _msg: String = ""
var _list: ItemList
var _back_btn: Button
var _card: ColorRect
var _hub_scroll: ScrollContainer
var _hub_panel: GridContainer
var _open_bar: HBoxContainer
var _open_main: Button
var _open_elite: Button
var _open_random: Button
var _diff_bar: HBoxContainer
var _diff_easy: Button
var _diff_normal: Button
var _diff_cursor: int = 1
var _click_arm: int = -1
var _list_dragging: bool = false
var _list_press := Vector2.ZERO
var _info: Label
var _title: Label
var _grid: PrepGridView
var _stats_panel: VBoxContainer
var _stat_row: int = 0
var _stat_side: int = 1
var _on_stats_btns: bool = false
var _size_panel: VBoxContainer
var _size_row: int = 0
var _size_side: int = 1
var _on_size_btns: bool = false
var _qty_panel: VBoxContainer
var _hub_cols: int = 3
const PrepMerchant = preload("res://scripts/prep/prep_merchant.gd")
var _merchant := PrepMerchant.new()
var _cultivation_slots: Array[String] = ["", "", ""]
var _cultivation_slot: int = 0
const LightQuizIntro = preload("res://scripts/prep/light_quiz_intro.gd")
const LIGHT_QUIZ_ANSWERS := [1, 3, 0, 2, 1]
var _light_intro: LightQuizIntro
var _light_line := 0
var _light_question := 0
var _light_score := 0
var _open_focus: int = -1 ## -1 tiles · 10 difficulty · 0 open main · 1 elite · 2 random
var _shade: ColorRect
var _box: Control
var _dlg_title: Label
var _dlg_body: Label
var _dlg_yes: Button
var _dlg_no: Button
var _dlg_open: bool = false
var _dlg_info: bool = false
var _dlg_focus: int = 0
var _dlg_gate: int = 0
var _dlg_wait: int = 0
var _pending: Dictionary = {}
var _swallow_click: bool = false
var _confirm_latch: bool = false
## M1 local coop seat claim for the next day (1 = solo, 2 = local duo). Web forced to 1.
var _local_seats: int = 1
## GuestSlots index for P2 when seats=2 (−1 = none yet).
var _guest_slot_index: int = -1
var _guest_store = null
var _building: bool = false
var _suppress_select: bool = false
## Look-page idle preview (freed when leaving the page).
var _look_preview_root: Node2D = null
var _look_preview_spr: AnimatedSprite2D = null
var _look_preview_id: String = ""
## Preview facing index (Vox N-way); kept across skin changes on the look page.
var _look_preview_facing_k: int = 0
## Right-stick turn on look page (horizontal only; hold repeats).
var _look_stick_armed: bool = true
var _look_stick_hold: float = 0.0
var _look_stick_repeats: int = 0
## Prep fish_tank_gallery aquarium (8-bit swim).
var _fish_gallery_root: Node2D = null
var _fish_gallery_art: Node2D = null


func setup(host: Node) -> void:
	demo = host
	state = host.state
	layer = 30
	_bind_nodes()
	if not SessionService.lobby_changed.is_connected(_on_lobby_changed):
		SessionService.lobby_changed.connect(_on_lobby_changed)
	if not SessionService.net_error.is_connected(_on_net_error):
		SessionService.net_error.connect(_on_net_error)
	if not SessionService.start_day.is_connected(_on_session_start_day):
		SessionService.start_day.connect(_on_session_start_day)
	if not SessionService.steam_invite_pending.is_connected(_on_steam_invite_pending):
		SessionService.steam_invite_pending.connect(_on_steam_invite_pending)
	var tut := _tutorial()
	if tut != null:
		tut.setup(state)
		## Soft-lock tiles must rebuild as soon as「開始練習」arms the forced step.
		if not tut.gate_changed.is_connected(_on_tutorial_gate_changed):
			tut.gate_changed.connect(_on_tutorial_gate_changed)
	var load_err := state.load_from_disk()
	if load_err == "":
		if state.has_method("sync_prologue_progress_grants"):
			state.sync_prologue_progress_grants()
		_msg = Loc.t("prep.msg.loaded", [state.scenario, state.level, state.money])
	if demo != null and demo.has_method("show_title_screen"):
		visible = false
		set_process_unhandled_input(false)
		demo.call_deferred("show_title_screen", load_err == "")
	elif load_err == "":
		_show_page("home")
	else:
		_enter_new_game_or_scenario()
	## Cold-start／invite that arrived before Prep was ready.
	if SessionService.has_pending_steam_invite():
		_on_steam_invite_pending(SessionService.pending_steam_lobby_id)


func _tutorial() -> Node:
	if demo != null and demo.has_method("tutorial"):
		return demo.tutorial()
	return null


func open_from_interactive_prep(page: String, as_overlay: bool) -> void:
	const PauseChrome = preload("res://scripts/pause/pause_chrome.gd")
	_overlay_mode = as_overlay
	_overlay_root_page = page if as_overlay else ""
	visible = true
	set_process_unhandled_input(true)
	var bg := get_node_or_null("Bg") as ColorRect
	if bg != null:
		bg.color = Color(0.05, 0.04, 0.03, 0.36) if as_overlay else Color(0.0705882, 0.0941176, 0.0862745, 1.0)
	if _card != null:
		_card.color = Color("faf3e3") if as_overlay else Color(0.109804, 0.156863, 0.133333, 1.0)
	if _title != null:
		_title.add_theme_color_override("font_color", PauseChrome.COL_COCOA if as_overlay else Color(0.956863, 0.827451, 0.368627, 1.0))
		UiFont.apply_label(_title, 30 if as_overlay else PREP_TITLE)
	if _info != null:
		_info.add_theme_color_override("font_color", PauseChrome.COL_TAUPE if as_overlay else Color(0.956863, 0.945098, 0.917647, 1.0))
		UiFont.apply_label(_info, 22 if as_overlay else PREP_INFO)
	if _list != null:
		_list.add_theme_font_size_override("font_size", UiFont.px(24 if as_overlay else PREP_LIST))
		if as_overlay:
			_list.add_theme_color_override("font_color", PauseChrome.COL_COCOA)
			_list.add_theme_color_override("font_hovered_color", PauseChrome.COL_COCOA)
			_list.add_theme_color_override("font_selected_color", PauseChrome.COL_COCOA)
			var panel_sb := StyleBoxFlat.new()
			panel_sb.bg_color = Color("f4ead5")
			panel_sb.border_color = Color("cbbca0")
			panel_sb.set_border_width_all(1)
			panel_sb.set_corner_radius_all(10)
			panel_sb.set_content_margin_all(8)
			_list.add_theme_stylebox_override("panel", panel_sb)
			var sel_sb := StyleBoxFlat.new()
			sel_sb.bg_color = Color("f6d55c")
			sel_sb.border_color = PauseChrome.COL_COCOA
			sel_sb.set_border_width_all(2)
			sel_sb.set_corner_radius_all(8)
			_list.add_theme_stylebox_override("selected", sel_sb)
			_list.add_theme_stylebox_override("selected_focus", sel_sb)
		else:
			_list.add_theme_color_override("font_color", Color(0.956863, 0.945098, 0.917647, 1.0))
			_list.add_theme_color_override("font_hovered_color", Color(0.956863, 0.827451, 0.368627, 1.0))
			_list.add_theme_color_override("font_selected_color", Color(0.109804, 0.141176, 0.121569, 1.0))
			_list.remove_theme_stylebox_override("panel")
			_list.remove_theme_stylebox_override("selected")
			_list.remove_theme_stylebox_override("selected_focus")
	_show_page(page)


func trigger_open_day_from_world() -> void:
	if state != null and state.has_method("save_game"):
		state.save_game()
	start_day.emit()


func _tutorial_blocks_open() -> bool:
	var tut := _tutorial()
	return tut != null and bool(tut.blocks_open_day())


func tutorial_prep_restricts() -> bool:
	var tut := _tutorial()
	return tut != null and not tut.prep_restrict().is_empty()


func tutorial_home_hub_locked(hub_key: String) -> bool:
	var tut := _tutorial()
	return tut != null and bool(tut.prep_hub_target_locked(hub_key, "home_hub_allow"))


func tutorial_shop_hub_locked(hub_key: String) -> bool:
	var tut := _tutorial()
	return tut != null and bool(tut.prep_hub_target_locked(hub_key, "shop_hub_allow"))


func tutorial_goods_hub_locked(hub_key: String) -> bool:
	var tut := _tutorial()
	return tut != null and bool(tut.prep_hub_target_locked(hub_key, "goods_hub_allow"))


func tutorial_char_hub_locked(hub_key: String) -> bool:
	var tut := _tutorial()
	return tut != null and bool(tut.prep_hub_target_locked(hub_key, "char_hub_allow"))


func tutorial_furniture_caps() -> Dictionary:
	var tut := _tutorial()
	if tut == null:
		return {}
	var r: Dictionary = tut.prep_restrict()
	var caps = r.get("furniture_owned_cap", {})
	return caps if caps is Dictionary else {}


func tutorial_furniture_buy_block(type: String) -> String:
	var tut := _tutorial()
	if tut == null or not tut.has_method("furniture_buy_block_reason"):
		return ""
	return String(tut.furniture_buy_block_reason(type))


## True when goods_sku_allow is active (non-empty). Used to hide non-allowlisted rows.
func tutorial_goods_sku_restricts() -> bool:
	var tut := _tutorial()
	if tut == null:
		return false
	var r: Dictionary = tut.prep_restrict()
	var allow = r.get("goods_sku_allow", [])
	return allow is Array and not allow.is_empty()


func tutorial_goods_sku_allowed(sku: String) -> bool:
	var tut := _tutorial()
	if tut == null or not tut.has_method("goods_sku_allowed"):
		return true
	return bool(tut.goods_sku_allowed(sku))


func tutorial_goods_sku_block(sku: String) -> String:
	var tut := _tutorial()
	if tut == null or not tut.has_method("goods_sku_block_reason"):
		return ""
	return String(tut.goods_sku_block_reason(sku))


## Develop-goods chain: funds shortfalls are topped up on confirm instead of blocking.
func tutorial_purchase_subsidy_active() -> bool:
	var tut := _tutorial()
	return tut != null and tut.has_method("purchase_subsidy_active") and bool(tut.purchase_subsidy_active())


func tutorial_subsidize_for_cost(cost: int) -> int:
	var tut := _tutorial()
	if tut == null or not tut.has_method("subsidize_for_cost"):
		return 0
	return int(tut.subsidize_for_cost(cost))


func _notify_tutorial_prep() -> void:
	if not visible:
		return
	var tut := _tutorial()
	if tut == null:
		return
	tut.setup(state)
	if _page == "home" or _page == "layout" or PrepPages.is_hub_page(_page):
		tut.consider_prep(_page)
	else:
		tut.notify_prep_state_changed()


func _on_tutorial_gate_changed() -> void:
	## Pages close → forced step on: rebuild hub locks without waiting for another click.
	if not visible or _building:
		return
	call_deferred("_refresh_for_tutorial_gate")


func _refresh_for_tutorial_gate() -> void:
	if not visible or _building:
		return
	_refresh()


func _on_lobby_changed() -> void:
	if _page in ["lobby", "ops_loadout"] and visible:
		_refresh()


func _on_net_error(message: String) -> void:
	## Mid-day Host drop is handled by demo._dissolve_room_to_prep (disconnect_session).
	if not visible and SessionService.day_started:
		return
	_popup_info(Loc.t("lobby.error_title"), _lobby_err_text(message))
	if _page == "lobby" or _page == "lan_join":
		_show_page("confirm")


func _on_steam_invite_pending(lobby_id: int) -> void:
	## §13.6: accept Overlay／cmdline invite → claim UI without typing ID.
	if lobby_id <= 0:
		return
	if not visible:
		## Day／in-game: SessionService already emitted invite_busy when networked.
		## If prep hidden for another reason, stash only — reopen when prep returns.
		return
	_steam_lobby_draft = str(lobby_id)
	_steam_join_from_invite = true
	_show_page("steam_join")


func _on_session_start_day() -> void:
	## Client path: hide prep; demo listens to SessionService.start_day for _begin_day.
	if SessionService.is_client():
		visible = false
		set_process_unhandled_input(false)


func _ensure_lan_address_edit(addr: String) -> void:
	if _lan_addr_edit == null:
		_lan_addr_edit = LineEdit.new()
		_lan_addr_edit.name = "LanAddressEdit"
		_lan_addr_edit.position = Vector2(24, 160)
		_lan_addr_edit.size = Vector2(480, 40)
		_lan_addr_edit.placeholder_text = "127.0.0.1"
		add_child(_lan_addr_edit)
		_lan_addr_edit.text_changed.connect(func(t: String) -> void: _lan_address = t.strip_edges())
	_lan_addr_edit.visible = true
	_lan_addr_edit.text = addr
	_lan_address = addr


func _hide_lan_address_edit() -> void:
	if _lan_addr_edit != null:
		_lan_addr_edit.visible = false


func _ensure_steam_lobby_edit(lobby_s: String) -> void:
	if _steam_lobby_edit == null:
		_steam_lobby_edit = LineEdit.new()
		_steam_lobby_edit.name = "SteamLobbyEdit"
		_steam_lobby_edit.position = Vector2(24, 160)
		_steam_lobby_edit.size = Vector2(480, 40)
		_steam_lobby_edit.placeholder_text = "Lobby ID"
		add_child(_steam_lobby_edit)
		_steam_lobby_edit.text_changed.connect(func(t: String) -> void: _steam_lobby_draft = t.strip_edges())
	_steam_lobby_edit.visible = true
	_steam_lobby_edit.text = lobby_s
	_steam_lobby_draft = lobby_s


func _hide_steam_lobby_edit() -> void:
	if _steam_lobby_edit != null:
		_steam_lobby_edit.visible = false


func _bind_nodes() -> void:
	_title = %Title
	_info = %Info
	_list = %List
	_back_btn = %BackBtn
	_card = get_node_or_null("%ContentCard") as ColorRect
	_hub_scroll = get_node_or_null("%HubScroll") as ScrollContainer
	_hub_panel = %HubPanel
	_open_bar = %OpenBar
	if _hub_scroll != null:
		var hub_bar := _hub_scroll.get_v_scroll_bar()
		hub_bar.custom_minimum_size = Vector2(44, 0)
	_open_main = %OpenMain
	_open_elite = %OpenElite
	_open_random = %OpenRandom
	_diff_bar = %DiffBar
	_diff_easy = %DiffEasy
	_diff_normal = %DiffNormal
	_stats_panel = %StatsPanel
	_size_panel = %SizePanel
	_qty_panel = %QtyPanel
	_grid = %LayoutGrid
	_shade = %DialogShade
	_box = %DialogBox
	_dlg_title = %DialogTitle
	_dlg_body = %DialogBody
	_dlg_yes = %DialogYes
	_dlg_no = %DialogNo
	_grid.host = self
	_list.item_selected.connect(_on_click)
	_list.gui_input.connect(_on_list_gui_input)
	_back_btn.button_down.connect(_on_back_button)
	_open_main.pressed.connect(_on_open_main_pressed)
	_open_elite.pressed.connect(_on_open_elite_pressed)
	_open_random.pressed.connect(_on_open_random_pressed)
	_diff_easy.pressed.connect(_on_diff_easy_pressed)
	_diff_normal.pressed.connect(_on_diff_normal_pressed)
	_dlg_yes.pressed.connect(_on_dlg_yes)
	_dlg_no.pressed.connect(_on_dlg_no)
	UiFont.apply_label(_title, PREP_TITLE)
	_title.add_theme_color_override("font_color", PrepWidgets.COL_GOLD)
	UiFont.apply_label(_info, PREP_INFO)
	_info.add_theme_color_override("font_color", Color("d7e0d8"))
	_list.add_theme_font_override("font", UiFont.font())
	_list.add_theme_font_size_override("font_size", UiFont.px(PREP_LIST))
	_list.add_theme_constant_override("v_separation", PrepWidgets.LIST_V_SEP)
	_list.add_theme_constant_override("icon_margin", 10)
	_list.fixed_icon_size = Vector2i(SkillIcons.ROW_W, PrepWidgets.LIST_ROW_H)
	PrepWidgets.paint_list(_list)
	var bar := _list.get_v_scroll_bar()
	bar.custom_minimum_size = Vector2(44, 0)
	PrepWidgets.paint_btn(_back_btn, true)
	UiFont.apply_button(_back_btn, 22)
	## px_btn doubles and the hit box then covers the content band. Keep this one in the info row.
	_back_btn.add_theme_font_size_override("font_size", UiFont.px(22))
	_back_btn.clip_text = true
	_back_btn.custom_minimum_size = Vector2(200, 52)
	_back_btn.position = Vector2(1040, 92)
	_back_btn.size = Vector2(200, 52)
	## Bottom control dump was cluttering every prep page; layout tips live in page info.
	if %Hint:
		%Hint.visible = false
		%Hint.text = ""
	UiFont.apply_label(%DiffLabel, 26)
	%DiffLabel.add_theme_color_override("font_color", Color("f4f1ea"))
	%DiffLabel.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	## Fixed-height chrome: use UiFont.px, not px_btn (×2 blows DiffBar/OpenBar).
	_apply_chrome_button_font(_diff_easy, 26)
	_apply_chrome_button_font(_diff_normal, 26)
	_apply_chrome_button_font(_open_main, 26)
	_apply_chrome_button_font(_open_elite, 18)
	_apply_chrome_button_font(_open_random, 18)
	_diff_easy.custom_minimum_size = Vector2(0, PrepWidgets.DIFF_H)
	_diff_normal.custom_minimum_size = Vector2(0, PrepWidgets.DIFF_H)
	_open_main.custom_minimum_size = Vector2(0, PrepWidgets.OPEN_MAIN_H)
	_open_elite.custom_minimum_size = Vector2(0, PrepWidgets.OPEN_ELITE_H)
	_open_random.custom_minimum_size = Vector2(0, PrepWidgets.OPEN_ELITE_H)
	_open_main.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_open_elite.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_open_random.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_open_main.size_flags_stretch_ratio = 1.15
	_open_elite.size_flags_stretch_ratio = 1.0
	_open_random.size_flags_stretch_ratio = 1.0
	_open_main.clip_text = true
	_open_elite.clip_text = true
	_open_random.clip_text = true
	PrepWidgets.paint_open_main(_open_main, false)
	PrepWidgets.paint_open_elite(_open_elite, false)
	PrepWidgets.paint_open_random(_open_random, false)
	_paint_diff()
	UiFont.apply_label(_dlg_title, PREP_TITLE)
	_dlg_title.add_theme_color_override("font_color", Color("f4d35e"))
	UiFont.apply_label(_dlg_body, PREP_INFO)
	_dlg_body.add_theme_color_override("font_color", Color("f4f1ea"))
	UiFont.apply_button(_dlg_yes, PrepWidgets.PREP_BTN)
	UiFont.apply_button(_dlg_no, PrepWidgets.PREP_BTN)
	PrepWidgets.paint_btn(_dlg_yes, true)
	PrepWidgets.paint_btn(_dlg_no, false)
	_refresh_chrome_copy()
	if not Loc.locale_changed.is_connected(_on_locale_changed):
		Loc.locale_changed.connect(_on_locale_changed)


func _apply_steam_join_invite_state() -> void:
	## Prefer pending invite lobby when opening steam_join.
	if SessionService.has_pending_steam_invite():
		_steam_lobby_draft = str(SessionService.pending_steam_lobby_id)
		_steam_join_from_invite = true
	elif not _steam_join_from_invite:
		_steam_join_from_invite = false


func can_access_cultivation() -> bool:
	return not tutorial_prep_restricts() and (not SessionService.is_networked() or SessionService.is_server())


func _show_page(page: String) -> void:
	## #169: Release／EA／Demo builds never expose scenario select; jump straight into official story.
	if page == "scenario" and not ProductVersion.test_tools_enabled():
		_enter_new_game_or_scenario()
		return
	if page.begins_with("merchant") and not PrepMerchant.allowed(self):
		page = "home"
	var branch_mp_blocked: bool = PrepPages.is_branch_page(page) and PrepPages.branch_entry_blocked()
	if branch_mp_blocked:
		page = "home"
	if page in ["hub_minigames", "cultivate", "cultivate_pick", "cultivate_rewards", "light_intro", "light_outro", "light_quiz", "fish_tank_gallery"] and not can_access_cultivation():
		page = "home"
	if page not in ["cultivate", "cultivate_pick", "cultivate_rewards"]:
		_cultivation_slots = ["", "", ""]
	## Soft-lock: bounce out of pages outside the active prep tutorial path.
	var tut := _tutorial()
	if tut != null and tut.has_method("prep_page_allowed") and not bool(tut.prep_page_allowed(page)):
		page = "home"
	# The confirm key that opened this page must not also activate the new page.
	_confirm_latch = true
	_close_dialog()
	if page == "stock":
		page = "hub_goods"
	if page != "look":
		_clear_look_preview()
	if page != "fish_tank_gallery":
		_clear_fish_gallery()
	if page != "lan_join":
		_hide_lan_address_edit()
	if page == "steam_join":
		_apply_steam_join_invite_state()
	else:
		_hide_steam_lobby_edit()
		## Leaving claim UI without joining keeps pending; clear invite chrome only.
		if not SessionService.has_pending_steam_invite():
			_steam_join_from_invite = false
	if _light_intro != null:
		_light_intro.stop()
	if page in ["light_intro", "light_outro"]:
		if _light_intro == null:
			_light_intro = LightQuizIntro.new()
			add_child(_light_intro)
			_light_intro.dialogue_ready.connect(func(): _back_btn.show())
		_light_line = 0
		_light_intro.start()
	_page = page
	_index = 0
	_open_focus = -1
	_msg = ""
	if branch_mp_blocked:
		_msg = Loc.t("prep.branch.mp_locked")
	_qty_sku = ""
	_on_size_btns = false
	if page != "layout":
		_clear_hold()
		_cancel_sku_pick(false)
		_cancel_drag()
		_layout_act_held = false
		_clear_mouse_sku_arm()
	else:
		_layout_focus = "map"
		_on_size_btns = false
		_cancel_sku_pick(false)
		_layout_act_held = false
		_clear_mouse_sku_arm()
		_cursor.x = clampi(_cursor.x, 0, maxi(0, state.grid_w - 1))
		_cursor.y = clampi(_cursor.y, 0, maxi(0, state.grid_h - 1))
	if page == "stats":
		_on_stats_btns = true
		_stat_row = 0
		_stat_side = 1
	else:
		_on_stats_btns = false
	_refresh()


func _refresh_chrome_copy() -> void:
	## Persistent chrome is not rebuilt by page fill — refresh Loc.t after locale change.
	if _back_btn:
		_back_btn.text = Loc.t("prep.chrome.back")
	if %Hint:
		%Hint.visible = false
		%Hint.text = ""
	if _open_main:
		_open_main.text = Loc.t("prep.home.open")
	if _open_elite:
		_open_elite.text = Loc.t("prep.home.elite_test")
	if _open_random:
		_open_random.text = Loc.t("prep.home.random_tasks")
	if %DiffLabel:
		%DiffLabel.text = Loc.t("prep.difficulty.label")
	if _diff_easy:
		_diff_easy.text = Loc.t("prep.difficulty.easy")
	if _diff_normal:
		_diff_normal.text = Loc.t("prep.difficulty.normal")
	if _dlg_yes:
		_dlg_yes.text = Loc.t("prep.chrome.dialog_yes")
	if _dlg_no:
		_dlg_no.text = Loc.t("prep.chrome.dialog_no")


func _on_locale_changed(_code: String) -> void:
	if not visible:
		return
	_refresh_chrome_copy()
	_refresh()


func _refresh() -> void:
	_building = true
	_refresh_chrome_copy()
	_rows.clear()
	_list.clear()
	if _hub_panel:
		PrepWidgets.clear(_hub_panel)
	PrepPages.apply_panel_layout(self)
	_ops_loadout.style_list(_list, _page == "ops_loadout")
	PrepPages.fill(self, _page)
	if _rows.size() > 0 and _list.visible:
		_index = clampi(_index, 0, _rows.size() - 1)
		var on_btns := (_page == "stats" and _on_stats_btns) or (_page == "layout" and _on_size_btns)
		if on_btns:
			_list.deselect_all()
		else:
			_select_row(_index)
	elif PrepPages.is_hub_page(_page) and _rows.size() > 0:
		_index = clampi(_index, 0, _rows.size() - 1)
		_paint_hub_selection()
	_building = false
	if _page == "look":
		_refresh_look_preview_from_index()
	if _page == "fish_tank_gallery":
		_show_fish_gallery()
	_grid.queue_redraw()
	_notify_tutorial_prep()


func _pair(top: String, bottom: String) -> String:
	if bottom == "":
		return top
	return top + "\n" + bottom


func _header() -> String:
	var nxt := state.xp_to_next()
	var xp_txt := Loc.t("prep.msg.max_lv") if nxt <= 0 else "XP %d/%d" % [state.xp, nxt]
	var shop_r := int(state.shop_rating) if state != null and "shop_rating" in state else 0
	var support_r := int(state.support_rating) if state != null and "support_rating" in state else 0
	return Loc.t("prep.header", [
		state.money, state.level, xp_txt,
		state.str_stat, state.agi_stat, state.int_stat, state.unspent, shop_r, support_r,
	])


func _home_info() -> String:
	if state.level_note != "":
		return state.level_note
	var shop_r := int(state.shop_rating) if state != null and "shop_rating" in state else 0
	var support_r := int(state.support_rating) if state != null and "support_rating" in state else 0
	var hist_n := 0
	if state != null and state.get("rating_history") is Array:
		hist_n = (state.rating_history as Array).size()
	return Loc.t("prep.home.info_rating", [shop_r, support_r, hist_n])


func _add(label: String, action: String, arg = null, icon: Texture2D = null) -> void:
	_rows.append({"label": label, "action": action, "arg": arg, "icon": "", "locked": false, "tag": ""})
	if _list.visible:
		var tex: Texture2D = icon if icon != null else PrepWidgets.list_row_spacer()
		_list.add_item(label, tex)


func _add_hub(label: String, action: String, arg = null, icon: String = "", locked: bool = false, tag: String = "") -> void:
	_rows.append({
		"label": label,
		"action": action,
		"arg": arg,
		"icon": icon,
		"locked": locked,
		"tag": tag,
	})


func _rebuild_hub_tiles() -> void:
	if _hub_panel == null:
		return
	PrepWidgets.clear(_hub_panel)
	_hub_panel.columns = maxi(1, _hub_cols)
	_hub_panel.clip_contents = false
	if _hub_scroll != null:
		_hub_scroll.scroll_vertical = 0
	var as_rows := _hub_cols <= 1
	for i in _rows.size():
		var row: Dictionary = _rows[i]
		var locked := bool(row.get("locked", false))
		var on := i == _index and _open_focus < 0
		var cb := _on_hub_pressed.bind(i)
		var btn: Button
		if as_rows:
			btn = PrepWidgets.hub_row(
				String(row["label"]),
				String(row.get("icon", "")),
				on,
				locked,
				String(row.get("tag", "")),
				cb,
			)
		else:
			btn = PrepWidgets.hub_tile(
				String(row["label"]),
				String(row.get("icon", "")),
				on,
				locked,
				cb,
			)
		_hub_panel.add_child(btn)
	_layout_hub_chrome()


func _setup_open_bar() -> void:
	if _open_bar == null:
		return
	_refresh_chrome_copy()
	var tools_on := ProductVersion.test_tools_enabled()
	_open_elite.visible = tools_on
	if _open_random:
		_open_random.visible = tools_on
	_sync_diff_from_demo()
	_open_main.custom_minimum_size = Vector2(0, PrepWidgets.OPEN_MAIN_H)
	_open_elite.custom_minimum_size = Vector2(0, PrepWidgets.OPEN_ELITE_H)
	if _open_random:
		_open_random.custom_minimum_size = Vector2(0, PrepWidgets.OPEN_ELITE_H)
	## Keep open bar from eating vertical space above the tiles.
	_open_main.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_open_elite.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if _open_random:
		_open_random.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_paint_open_selection()
	_layout_hub_chrome()


func _apply_chrome_button_font(btn: Button, size: int) -> void:
	UiFont.apply_button(btn, size)
	btn.add_theme_font_size_override("font_size", UiFont.px(size))


func _layout_hub_chrome() -> void:
	## HubScroll fills the band above a bottom-pinned home footer (diff／open).
	## Never shrink cells — overflow scrolls inside HubScroll.
	if _hub_panel == null:
		return
	var top := PrepWidgets.CONTENT_TOP
	var gap := 10.0
	var screen_bottom := PrepWidgets.CONTENT_BOTTOM
	var cols := maxi(1, _hub_cols)
	var n := maxi(1, _rows.size())
	var row_n := int(ceil(float(n) / float(cols)))
	var cell_h := PrepWidgets.HUB_ROW_H if cols <= 1 else PrepWidgets.HUB_TILE_H
	if _hub_panel.get_child_count() > 0:
		var c0 := _hub_panel.get_child(0) as Control
		if c0 != null:
			cell_h = maxf(cell_h, c0.get_combined_minimum_size().y)
	for child in _hub_panel.get_children():
		if child is Control:
			var c := child as Control
			var ms := c.custom_minimum_size
			ms.y = cell_h
			c.custom_minimum_size = ms
	_hub_panel.add_theme_constant_override("h_separation", int(gap))
	_hub_panel.add_theme_constant_override("v_separation", int(gap))
	var content_h := float(row_n) * cell_h + float(maxi(0, row_n - 1)) * gap
	## Pin home footer from the bottom so tiles never cover diff／open.
	var footer_top := screen_bottom
	if _page == "home" and _open_bar != null:
		footer_top -= PrepWidgets.OPEN_MAIN_H
		_open_bar.position = Vector2(24, footer_top)
		_open_bar.size = Vector2(1232, PrepWidgets.OPEN_MAIN_H)
		_open_bar.clip_contents = true
		footer_top -= 12.0
		if _diff_bar != null and _diff_bar.visible:
			footer_top -= PrepWidgets.DIFF_H
			_diff_bar.position = Vector2(24, footer_top)
			_diff_bar.size = Vector2(1232, PrepWidgets.DIFF_H)
			_diff_bar.clip_contents = true
			footer_top -= 10.0
	var avail := maxf(120.0, footer_top - top)
	_place_hub_viewport(Vector2(24, top), Vector2(1232, avail), content_h, true)
	_hub_panel.clip_contents = false


func _place_hub_viewport(pos: Vector2, view_size: Vector2, content_h: float, scroll: bool) -> void:
	## Drive ScrollContainer via custom_minimum_size only — do not force child.size.y
	## (that fights Godot 4 layout and can zero out scroll range).
	if _hub_scroll != null:
		_hub_scroll.position = pos
		_hub_scroll.size = view_size
		_hub_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		var need_scroll := scroll and content_h > view_size.y + 0.5
		_hub_scroll.vertical_scroll_mode = (
			ScrollContainer.SCROLL_MODE_AUTO if need_scroll else ScrollContainer.SCROLL_MODE_DISABLED
		)
		_hub_scroll.clip_contents = true
		_hub_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_hub_panel.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		_hub_panel.custom_minimum_size = Vector2(0, content_h)
		## Width follows the viewport; height comes from minimum size for scrolling.
		_hub_panel.reset_size()
		if not need_scroll:
			_hub_scroll.scroll_vertical = 0
	else:
		_hub_panel.position = pos
		_hub_panel.size = Vector2(view_size.x, minf(content_h, view_size.y))
		_hub_panel.custom_minimum_size = Vector2(0, 0)


func _paint_hub_selection() -> void:
	if _hub_panel == null:
		return
	var as_rows := _hub_cols <= 1
	for i in _hub_panel.get_child_count():
		var btn := _hub_panel.get_child(i) as Button
		if btn == null or i >= _rows.size():
			continue
		var row: Dictionary = _rows[i]
		var locked := bool(row.get("locked", false))
		var on := i == _index and _open_focus < 0
		PrepWidgets.paint_hub_surface(btn, on, locked, as_rows)
		if on and _hub_scroll != null:
			_hub_scroll.ensure_control_visible(btn)
	_paint_open_selection()


func _paint_open_selection() -> void:
	if _open_main == null:
		return
	PrepWidgets.paint_open_main(_open_main, _page == "home" and _open_focus == 0)
	PrepWidgets.paint_open_elite(_open_elite, _page == "home" and _open_focus == 1)
	if _open_random:
		PrepWidgets.paint_open_random(_open_random, _page == "home" and _open_focus == 2)
	_paint_diff()


func _on_hub_pressed(i: int) -> void:
	if _dlg_open or _swallow_click or _confirm_latch or _building:
		return
	if i < 0 or i >= _rows.size():
		return
	if bool(_rows[i].get("locked", false)):
		_activate_locked_row(_rows[i])
		return
	_index = i
	_open_focus = -1
	_activate()


func _on_open_main_pressed() -> void:
	if _dlg_open or _swallow_click or _confirm_latch or _building:
		return
	_open_focus = 0
	_paint_open_selection()
	_index = 0
	## Synthesize try_open without needing a hub row.
	if demo != null and demo.has_method("clear_elite_test"):
		demo.call("clear_elite_test")
	var blocks := state.open_blockers()
	if blocks.is_empty():
		_show_page("confirm")
	else:
		_popup_info(Loc.t("prep.msg.cant_open"), "\n".join(blocks))


func _diff_on() -> bool:
	return _diff_bar != null and _diff_bar.visible and _page == "home"


func _sync_diff_from_demo() -> void:
	## Keep Scenario 5 locked to Easy in the chrome.
	if state != null and int(state.scenario) == 5 and demo != null and demo.has_method("set_play_difficulty"):
		demo.call("set_play_difficulty", "easy")
	var easy := false
	if demo != null and demo.has_method("play_is_easy"):
		easy = bool(demo.call("play_is_easy"))
	_diff_cursor = 0 if easy else 1
	_paint_diff()


func _choose_difficulty(easy: bool) -> void:
	if tutorial_prep_restricts():
		_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.hub"))
		return
	## Scenario 5 is always Easy; block switching to Normal.
	if state != null and int(state.scenario) == 5:
		if not easy:
			_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.diff_easy_only"))
		if demo != null and demo.has_method("set_play_difficulty"):
			demo.call("set_play_difficulty", "easy")
		_diff_cursor = 0
		_paint_diff()
		return
	if demo != null and demo.has_method("set_play_difficulty"):
		demo.call("set_play_difficulty", "easy" if easy else "normal")
	_diff_cursor = 0 if easy else 1
	_paint_diff()


func _paint_diff() -> void:
	if _diff_easy == null or _diff_normal == null:
		return
	var focus := _page == "home" and _open_focus == 10
	PrepWidgets.paint_choice(_diff_easy, _diff_cursor == 0, focus and _diff_cursor == 0)
	PrepWidgets.paint_choice(_diff_normal, _diff_cursor == 1, focus and _diff_cursor == 1)


func _on_diff_easy_pressed() -> void:
	if _dlg_open or _swallow_click or _confirm_latch or _building:
		return
	if not ProductVersion.test_tools_enabled():
		return
	_open_focus = 10
	_choose_difficulty(true)
	SfxBus.play("sfx_ui_confirm")


func _on_diff_normal_pressed() -> void:
	if _dlg_open or _swallow_click or _confirm_latch or _building:
		return
	if not ProductVersion.test_tools_enabled():
		return
	_open_focus = 10
	_choose_difficulty(false)
	SfxBus.play("sfx_ui_confirm")


func _on_open_elite_pressed() -> void:
	if _dlg_open or _swallow_click or _confirm_latch or _building:
		return
	if tutorial_prep_restricts():
		_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.hub"))
		return
	if not ProductVersion.test_tools_enabled():
		return
	_open_focus = 1
	_paint_open_selection()
	_show_page("elite_test")


func _on_open_random_pressed() -> void:
	if _dlg_open or _swallow_click or _confirm_latch or _building:
		return
	if tutorial_prep_restricts():
		_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.hub"))
		return
	if not ProductVersion.test_tools_enabled():
		return
	_open_focus = 2
	_paint_open_selection()
	_index = 0
	if demo != null and demo.has_method("clear_elite_test"):
		demo.call("clear_elite_test")
	var seed := int(Time.get_ticks_msec()) % 100000 + 1
	var pack_id := String(state.task_test_pack_id) if state != null else ""
	_set_task_test("random", pack_id, seed)
	var blocks := state.open_blockers()
	if blocks.is_empty():
		_show_page("confirm")
	else:
		_popup_info(Loc.t("prep.msg.cant_open"), "\n".join(blocks))


func _activate_locked_row(row: Dictionary) -> void:
	var action := String(row.get("action", ""))
	if action == "locked_look":
		_popup_info(Loc.t("prep.locked_title"), Loc.t("prep.look.locked_body"))
		return
	if action == "tut_furn_cap":
		_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.furn_cap"))
		return
	if action == "go" and String(row.get("arg", "")) == "branches":
		var branch_key: String = "prep.branch.mp_locked" if PrepPages.branch_entry_blocked() else "prep.branch.locked"
		_popup_info(Loc.t("prep.branch.title"), Loc.t(branch_key))
		return
	if tutorial_prep_restricts():
		_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.hub"))
		return


func _on_stat_pressed(stat: String, delta: int, row: int) -> void:
	if _dlg_open or _swallow_click or _confirm_latch or _building:
		return
	_on_stats_btns = true
	_stat_row = row
	_stat_side = delta
	_msg = state.spend_point(stat, delta)
	_refresh()


func _on_stat_reset() -> void:
	if _dlg_open or _swallow_click:
		return
	_stat_row = 3
	var fee := state.reset_stats_cost()
	var err := state.reset_stats()
	if err != "":
		_popup_info(Loc.t("prep.msg.cant_reset"), err)
		return
	_msg = Loc.t("prep.msg.reset_ok", [fee])
	_refresh()


func _on_stat_back() -> void:
	if _dlg_open or _swallow_click:
		return
	_show_page("hub_char")


func _on_qty_pressed(focus_i: int) -> void:
	if _dlg_open:
		return
	_qty_focus = focus_i
	_qty_apply(focus_i)


func _qty_apply(focus_i: int) -> void:
	match focus_i:
		0:
			_qty_boxes = maxi(1, _qty_boxes - 10)
		1:
			_qty_boxes = maxi(1, _qty_boxes - 1)
		2:
			_qty_boxes = mini(99, _qty_boxes + 1)
		3:
			_qty_boxes = mini(99, _qty_boxes + 10)
		4:
			_refresh()
			_ask_buy()
			return
		5:
			_qty_sku = ""
	_refresh()


func _on_size_pressed(axis: String, delta: int, row: int) -> void:
	if _dlg_open:
		return
	_on_size_btns = true
	_size_row = row
	_size_side = delta
	_nudge_grid(axis, delta)


func _nudge_grid(axis: String, delta: int) -> void:
	var w := state.grid_w
	var h := state.grid_h
	var cur := w if axis == "w" else h
	var label := Loc.t("prep.layout.width") if axis == "w" else Loc.t("prep.layout.height")
	var nxt := cur + delta
	if nxt < 8:
		_popup_info(Loc.t("prep.msg.cant_adjust"), Loc.t("prep.msg.dim_min", [label]))
		_refresh()
		return
	if axis == "w":
		w = nxt
	else:
		h = nxt
	if w * h > state.area_cap():
		_popup_info(Loc.t("prep.msg.cant_adjust"), Loc.t("prep.msg.area_over", [label, w * h, state.shop_scale, state.area_cap()]))
		_refresh()
		return
	var msg := state.set_grid(w, h)
	if msg != "":
		_popup_info(Loc.t("prep.msg.cant_adjust"), Loc.t("prep.msg.furniture_oob"))
	else:
		_msg = ""
	_refresh()


func _select_row(index: int) -> void:
	_suppress_select = true
	_list.select(index)
	_list.ensure_current_is_visible()
	_suppress_select = false


func _on_click(index: int) -> void:
	if _dlg_open or _swallow_click or _suppress_select or _list_dragging:
		return
	_index = index
	_on_size_btns = false
	if _page == "look":
		_refresh_look_preview_from_index()
	# Wait until the finger lifts, so a scroll does not also open the row.
	_click_arm = index


func _on_back_button() -> void:
	if _dlg_open:
		return
	_back()


func _try_back_click(event: InputEvent) -> bool:
	if _back_btn == null or not _back_btn.visible or not visible or _dlg_open:
		return false
	if not (event is InputEventMouseButton):
		return false
	var mb := event as InputEventMouseButton
	if mb.button_index != MOUSE_BUTTON_LEFT or not mb.pressed:
		return false
	if not _back_btn.get_global_rect().has_point(mb.position):
		return false
	get_viewport().set_input_as_handled()
	_back()
	return true


func _on_list_gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_list_press = event.position
			_list_dragging = false
		return
	if not (event is InputEventMouseMotion):
		return
	if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		return
	var motion := event as InputEventMouseMotion
	if not _list_dragging and _list_press.distance_to(motion.position) < 18.0:
		return
	_list_dragging = true
	_click_arm = -1
	# A layout drag is placing an item, so the list itself should stay still.
	if _drag_on:
		return
	var scroll := _list.get_v_scroll_bar()
	scroll.value -= motion.relative.y
	_list.accept_event()


func _activate() -> void:
	if _dlg_open:
		_dialog_accept()
		return
	if _confirm_latch:
		return
	if _page != "sfx":
		SfxBus.play("sfx_ui_confirm")
	if _page == "stats":
		if _stat_row <= 2:
			var keys := ["str", "agi", "int"]
			_msg = state.spend_point(keys[_stat_row], _stat_side)
			_refresh()
		elif _stat_row == 3:
			var fee := state.reset_stats_cost()
			var err := state.reset_stats()
			if err != "":
				_popup_info(Loc.t("prep.msg.cant_reset"), err)
			else:
				_msg = Loc.t("prep.msg.reset_ok", [fee])
			_refresh()
		else:
			_show_page("hub_char")
		return
	if _page == "home" and _open_focus == 10:
		_choose_difficulty(_diff_cursor == 0)
		return
	if _page == "home" and _open_focus == 0:
		_on_open_main_pressed()
		return
	if _page == "home" and _open_focus == 1:
		_on_open_elite_pressed()
		return
	if _page == "home" and _open_focus == 2:
		_on_open_random_pressed()
		return
	if _page == "layout" and (_layout_focus == "map" or _hold_type != ""):
		try_place()
		return
	if _page == "layout" and _on_size_btns:
		_nudge_grid("w" if _size_row == 0 else "h", _size_side)
		return
	if _page == "buy" and _qty_sku != "":
		_qty_apply(_qty_focus)
		return
	if _index < 0 or _index >= _rows.size():
		return
	var row: Dictionary = _rows[_index]
	if bool(row.get("locked", false)):
		_activate_locked_row(row)
		return
	var action := String(row["action"])
	var arg = row["arg"]
	if action.begins_with("merchant_"):
		_merchant.activate(self, action, arg)
		return
	match action:
		"ops_loadout_change":
			_ops_loadout.change(self, String(arg))
		"ops_loadout_clear":
			_ops_loadout.selection.clear()
			_refresh()
		"sc_tutorial":
			_apply_scenario_choice(5, false)
		"sc_skip_tutorial":
			_apply_scenario_choice(1, true)
		"sc":
			## Non-tutorial scenarios skip the campaign so lessons do not soft-lock.
			_apply_scenario_choice(int(arg), int(arg) != 5)
		"wipe_save":
			var tut_wipe := _tutorial()
			if tut_wipe != null and tut_wipe.has_method("reset_runtime"):
				tut_wipe.reset_runtime()
			_ops_loadout.selection.clear()
			state.delete_save()
			_guest_store = null
			_guest_slot_index = -1
			_msg = Loc.t("prep.msg.save_cleared")
			_enter_new_game_or_scenario()
		"go":
			var dest := String(arg)
			## Leaving confirm／選單回 home 時清掉麻煩客人測試旗標（未按開始則不生效）。
			if dest == "home" and demo != null and demo.has_method("clear_elite_test"):
				demo.call("clear_elite_test")
			## Manual Steam join entry — only invite-lock when pending exists.
			if dest == "steam_join" and not SessionService.has_pending_steam_invite():
				_steam_join_from_invite = false
			_show_page(dest)
		"cultivate_pick":
			_cultivation_slot = int(arg)
			_show_page("cultivate_pick")
		"light_dialogue_next":
			if not _light_intro.ready_for_dialogue:
				return
			var outro := _page == "light_outro"
			var speakers := LightQuizIntro.OUTRO_SPEAKERS if outro else LightQuizIntro.SPEAKERS
			_light_line += 1
			if _light_line < speakers.size():
				_light_intro.set_line(_light_line, outro)
			elif outro:
				_show_page("light_quiz")
				var ultimate := Loc.t("skill.let_there_be_light.name")
				_popup_info(Loc.t("prep.light_quiz.unlocked"), Loc.t("prep.light_quiz.reward", [ultimate]))
			else:
				_restart_light_quiz()
		"light_quiz_retry":
			_restart_light_quiz()
		"light_quiz_answer":
			if not can_access_cultivation() or _light_question >= LIGHT_QUIZ_ANSWERS.size():
				return
			if int(arg) == LIGHT_QUIZ_ANSWERS[_light_question]:
				_light_score += 1
			_light_question += 1
			_index = 0
			if _light_score == LIGHT_QUIZ_ANSWERS.size():
				_save_light_quiz_win()
			else:
				_refresh()
		"light_quiz_save":
			_save_light_quiz_win()
		"dasher_trial":
			if can_access_cultivation():
				var trial := DasherTrial.instantiate()
				trial.store_state = state
				trial.exited.connect(_return_from_dasher)
				hide()
				add_child(trial)
		"can_defense_trial":
			if can_access_cultivation():
				var game := CanDefenseTrial.instantiate()
				game.exited.connect(_return_from_prep_minigame)
				hide()
				get_parent().add_child(game)
		"cashier_duel":
			if can_access_cultivation():
				var game := CashierDuel.instantiate()
				game.exited.connect(_return_from_prep_minigame)
				hide()
				## Sibling of Prep (not child) so hidden CanvasLayer does not block pad input.
				var host := get_parent()
				if host != null:
					host.add_child(game)
				else:
					add_child(game)
		"bun_duel":
			if can_access_cultivation():
				var game := BunDuel.instantiate()
				game.exited.connect(_return_from_prep_minigame)
				hide()
				add_child(game)
		"metal_rush_trial":
			if can_access_cultivation():
				var game := MetalRushTrial.instantiate()
				game.exited.connect(_return_from_prep_minigame)
				hide()
				add_child(game)
		"swiss_lung_trial":
			if can_access_cultivation():
				var game := SwissLungTrial.instantiate()
				game.exited.connect(_return_from_prep_minigame)
				hide()
				add_child(game)
		"thief_sniper_trial":
			if can_access_cultivation():
				var trial := ThiefSniperTrial.instantiate()
				trial.exited.connect(_return_from_prep_minigame)
				hide()
				add_sibling(trial)
		"fishing_taro":
			if can_access_cultivation():
				var fish_game = FishingTaroScript.new()
				fish_game.setup(state)
				fish_game.exited.connect(_return_from_prep_minigame)
				hide()
				## Sibling of Prep (not child) so hidden CanvasLayer does not block pad input.
				var host := get_parent()
				if host != null:
					host.add_child(fish_game)
				else:
					add_child(fish_game)
		"hoop_ace_trial":
			if can_access_cultivation():
				var trial := HoopAceTrial.instantiate()
				trial.exited.connect(_return_from_prep_minigame)
				var host := get_parent()
				hide()
				if host != null:
					host.add_child(trial)
				else:
					add_child(trial)
		"cultivate_material":
			_cultivation_slots[_cultivation_slot] = String(arg)
			_show_page("cultivate")
		"cultivate_start":
			if not can_access_cultivation():
				return
			var materials: Array[String] = []
			for sku in _cultivation_slots:
				if sku != "":
					materials.append(sku)
			var err := state.start_cultivation(materials)
			if err == "":
				_cultivation_slots = ["", "", ""]
			_show_page("cultivate")
			if err != "":
				_popup_info(Loc.t("prep.cultivate.title"), err)
		"cultivate_harvest":
			if not can_access_cultivation():
				return
			var harvest := state.harvest_cultivation()
			_show_page("cultivate")
			var message: String
			if harvest.has("error"):
				message = harvest["error"]
			elif harvest.has("message"):
				message = harvest["message"]
			else:
				var key := "prep.cultivate.harvest_new" if harvest["is_new"] else "prep.cultivate.harvest_done"
				message = Loc.t("merchant.received", [Tuning.sku_name(harvest["sku"]), harvest["qty"]]) if int(harvest["qty"]) > 1 else Loc.t(key, [Tuning.sku_name(harvest["sku"])])
			_popup_info(Loc.t("prep.cultivate.title"), message)
		"reset":
			var fee := state.reset_stats_cost()
			var err := state.reset_stats()
			if err != "":
				_popup_info(Loc.t("prep.msg.cant_reset"), err)
			else:
				_msg = Loc.t("prep.msg.reset_ok", [fee])
			_refresh()
		"edit_set":
			_skill_set = int(arg)
			_show_page("skill_set")
		"use_set":
			if int(state.skill_set_index) == _skill_set:
				_popup_info(Loc.t("prep.skills.title"), Loc.t("prep.skill_set.already"))
			else:
				state.select_skill_set(_skill_set)
				_msg = Loc.t("prep.skill_set.selected_msg", [state.skill_set_name(_skill_set)])
				_refresh()
		"rename_open":
			var current := state.skill_set_name(_skill_set)
			_rename_draft = current if state.skill_set_name_is_custom(current) else ""
			_rename_lower = false
			_show_page("skill_rename")
		"rename_ch":
			if _rename_draft.length() >= state.SKILL_NAME_MAX:
				_popup_info(Loc.t("prep.skill_rename.title"), Loc.t("prep.skill_rename.too_long"))
			else:
				_rename_draft += String(arg)
				_refresh()
		"rename_backspace":
			if _rename_draft.length() > 0:
				_rename_draft = _rename_draft.substr(0, _rename_draft.length() - 1)
				_refresh()
		"rename_clear":
			_rename_draft = ""
			_refresh()
		"rename_case":
			_rename_lower = not _rename_lower
			_refresh()
		"rename_save":
			var rename_err := state.rename_skill_set(_skill_set, _rename_draft)
			if rename_err != "":
				_popup_info(Loc.t("prep.skill_rename.title"), rename_err)
			else:
				_show_page("skill_set")
				_msg = Loc.t("prep.skill_rename.saved", [state.skill_set_name(_skill_set)])
				_refresh()
		"pick_slot":
			PrepPages.fill_skill_pick(self, int(arg))
		"equip":
			var equip_msg := state.equip_set(_skill_set, int(arg[0]), String(arg[1]))
			_show_page("skill_set")
			if equip_msg != "":
				_popup_info(Loc.t("prep.msg.cant_equip"), equip_msg)
		"unequip":
			state.unequip_set(_skill_set, int(arg))
			_show_page("skill_set")
		"cycle_skill_lv":
			var skill_id := String(arg)
			var cur := state.skill_level_of(_skill_set, skill_id)
			state.set_skill_level(_skill_set, skill_id, 1 if cur >= 3 else cur + 1)
			_show_page("skill_set")
		"dev":
			_ask_develop(String(arg))
		"locked_sku":
			_popup_info(Loc.t("prep.msg.locked_title"), _locked_sku_body(String(arg)))
		"need_develop":
			_popup_info(Loc.t("prep.locked_title"), Loc.t("prep.buy.need_develop", [Tuning.sku_name(String(arg))]))
		"not_for_sale":
			_popup_info(Loc.t("prep.locked_title"), Loc.t("prep.buy.not_for_sale", [Tuning.sku_name(String(arg))]))
		"toggle_sale":
			_toggle_for_sale(String(arg))
		"locked_look":
			_popup_info(Loc.t("prep.locked_title"), Loc.t("prep.look.locked_body"))
		"set_skin":
			_set_host_skin(String(arg))
		"cycle_look_tint":
			_cycle_look_tint()
		"qty":
			_qty_sku = String(arg)
			_qty_boxes = 1
			_qty_focus = 2
			_refresh()
		"buy_f":
			_ask_furniture(String(arg))
		"tut_furn_cap":
			_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.furn_cap"))
		"locked_furn":
			_popup_locked_furn(String(arg))
		"event_furn":
			_popup_info(Loc.t("prep.msg.event_furn_title"), Loc.t("prep.msg.event_furn_body", [state.furniture_name(String(arg))]))
		"expand":
			if tutorial_shop_hub_locked("expand"):
				_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.hub"))
			else:
				_ask_expand()
		"expand_max":
			_popup_info(Loc.t("prep.msg.locked_title"), Loc.t("prep.msg.max_scale_detail"))
		"hold":
			_begin_hold_from_list(String(arg))
		"map_focus":
			_layout_focus = "map"
			_on_size_btns = false
			_msg = ""
			_refresh()
		"hire":
			_try_hire()
		"role":
			state.cycle_role(int(arg))
			_refresh()
		"reg":
			state.cycle_register(int(arg))
			_refresh()
		"fire":
			state.fire(int(arg))
			_refresh()
		"elite_open_detail":
			_elite_focus_id = String(arg)
			_msg = ""
			_show_page("elite_clerk")
		"elite_toggle_duty":
			_elite_toggle_duty_or_confirm(String(arg))
		"elite_toggle_role":
			if arg is Dictionary:
				_elite_hq_edit_or_confirm(
					String(arg.get("id", "")),
					"elite_toggle_role",
					{"id": String(arg.get("id", "")), "role": String(arg.get("role", ""))}
				)
		"elite_reg":
			_elite_hq_edit_or_confirm(String(arg), "elite_reg", {"id": String(arg)})
		"elite_upgrade":
			var err_up := state.upgrade_elite_clerk(String(arg))
			_msg = err_up if err_up != "" else Loc.t("prep.elite_clerk.upgraded")
			if err_up == "":
				state.save_to_disk()
			_refresh()
		"elite_debug_unlock":
			_elite_debug_unlock_next()
		"branch_open":
			_branch_focus_id = String(arg)
			_msg = ""
			_show_page("branch")
		"branch_cycle_policy":
			_branch_cycle_policy(String(arg))
		"branch_buy_stock":
			if arg is Dictionary:
				var err_buy := state.buy_branch_stock(
					String(arg.get("theme_id", "")),
					String(arg.get("sku", "")),
					16
				)
				_msg = err_buy if err_buy != "" else Loc.t("prep.branch.bought")
				if err_buy == "":
					state.save_to_disk()
			_refresh()
		"branch_toggle_sale":
			if arg is Dictionary:
				var tid_sale := String(arg.get("theme_id", ""))
				var sku_sale := String(arg.get("sku", ""))
				var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
				var snap_sale: Dictionary = ThemeStoreSnapshot.get_store_dict(state, tid_sale)
				var fs = snap_sale.get("for_sale", {})
				var cur_on := true
				if fs is Dictionary and fs.has(sku_sale):
					cur_on = bool(fs[sku_sale])
				var err_sale := state.set_branch_for_sale(tid_sale, sku_sale, not cur_on)
				_msg = err_sale
				if err_sale == "":
					state.save_to_disk()
			_refresh()
		"branch_open_post_pick":
			if arg is Dictionary:
				_branch_focus_id = String(arg.get("theme_id", _branch_focus_id))
				_branch_focus_post = String(arg.get("post", ""))
				_msg = ""
				_show_page("branch_post_pick")
		"branch_set_post":
			if arg is Dictionary:
				_branch_set_post_or_confirm(
					String(arg.get("theme_id", "")),
					String(arg.get("post", "")),
					String(arg.get("kind", "")),
					arg.get("id", "")
				)
		"noop":
			pass
		"try_open":
			if demo != null and demo.has_method("clear_elite_test"):
				demo.call("clear_elite_test")
			var blocks := state.open_blockers()
			if blocks.is_empty():
				_show_page("confirm")
			else:
				_popup_info(Loc.t("prep.msg.cant_open"), "\n".join(blocks))
		"elite_open":
			_try_elite_open(int(arg))
		"set_seats":
			if OS.has_feature("web"):
				_local_seats = 1
				_guest_slot_index = -1
			else:
				_local_seats = clampi(int(arg), 1, 2)
				if _local_seats < 2:
					_guest_slot_index = -1
				else:
					_ensure_guest_store()
					_auto_pick_guest_slot()
			_refresh()
		"pick_guest_slot":
			_ensure_guest_store()
			_guest_slot_index = clampi(int(arg), 0, 2)
			_refresh()
		"clone_guest_slot":
			_ensure_guest_store()
			var ci := clampi(int(arg), 0, 2)
			_guest_store.clone_host_into(ci, state)
			_guest_store.save_to_disk()
			_guest_slot_index = ci
			_msg = Loc.t("prep.confirm.guest_cloned", [ci + 1])
			_refresh()
		"blank_guest_slot":
			_ensure_guest_store()
			var bi := clampi(int(arg), 0, 2)
			_guest_store.create_blank_at(bi)
			_guest_store.save_to_disk()
			_guest_slot_index = bi
			_msg = Loc.t("prep.confirm.guest_blank", [bi + 1])
			_refresh()
		"cycle_guest_tint":
			_ensure_guest_store()
			if _guest_slot_index < 0 or _guest_store.is_empty(_guest_slot_index):
				_refresh()
				return
			var sheet = _guest_store.get_sheet(_guest_slot_index)
			if sheet == null:
				_refresh()
				return
			sheet.tint = (int(sheet.tint) + 1) % 4
			_guest_store.set_sheet(_guest_slot_index, sheet)
			_guest_store.save_to_disk()
			_refresh()
		"cycle_host_tint":
			## Host tint lives on Look page; keep action as no-op fallback.
			_cycle_look_tint()
		"open":
			_ops_loadout.request_open(self, false)
		"lan_host":
			_start_lan_host()
		"lan_join_do":
			_start_lan_join()
		"lan_addr":
			_lan_address = String(arg)
			_refresh()
		"steam_host":
			_start_steam_host()
		"steam_join_do":
			_start_steam_join()
		"lobby_invite":
			_lobby_invite_friends()
		"lobby_ready":
			var seat_id := int(arg)
			var want_ready := not SeatTable.is_seat_ready(seat_id)
			## Refresh sheets when becoming ready so next day sees loadout edits (§12.10).
			if want_ready:
				refresh_room_sheets_from_state()
			SessionService.set_ready(seat_id, want_ready)
			_refresh()
		"lobby_start":
			_lobby_start_day()
		"lobby_close":
			_ops_loadout.selection.clear()
			SessionService.close()
			_show_page("confirm")
		"test_money":
			_grant_test_money()
		"task_test_off":
			_set_task_test("off", "", 0)
		"task_test_pack":
			_set_task_test("pack", String(arg), int(state.task_test_seed))
		"task_test_random":
			_set_task_test("random", String(state.task_test_pack_id), int(arg) if arg != null else int(state.task_test_seed))
		"task_test_reroll":
			_set_task_test("random", String(state.task_test_pack_id), int(Time.get_ticks_msec()) % 100000 + 1)
		"toggle_virtual_stick":
			_toggle_virtual_stick()
		"toggle_dev_hud":
			_toggle_dev_hud()
		"toggle_sfx":
			_toggle_sfx()
		"nudge_sfx_volume":
			_nudge_sfx_volume(int(arg) if arg != null else 0)
		"toggle_bgm":
			_toggle_bgm()
		"nudge_bgm_volume":
			_nudge_bgm_volume(int(arg) if arg != null else 0)
		"cycle_camera":
			_cycle_camera()
		"set_locale":
			_set_locale(String(arg))
		"play_sfx":
			SfxBus.play(String(arg))
		"noop":
			pass
		"story_mark_clear", "story_force_advance", "story_bind_historic", "story_toggle_blocked":
			StoryDebug.apply(self, action, arg)
		_:
			pass


## #169: Official／EA／Demo builds skip scenario select and start official story (prologue).
## Dev／test builds (TEST_TOOLS=true) still show the scenario picker for sandbox testing.
func _enter_new_game_or_scenario() -> void:
	if ProductVersion.test_tools_enabled():
		_show_page("scenario")
		return
	_apply_scenario_choice(state.SCENARIO_PROLOGUE, true)
	_msg = ""


func _apply_scenario_choice(scenario_id: int, skip_tutorial: bool) -> void:
	## apply_scenario clears tutorial_progress; Director must drop stale forced state.
	var tut_sc := _tutorial()
	if tut_sc != null and tut_sc.has_method("reset_runtime"):
		tut_sc.reset_runtime()
	_ops_loadout.selection.clear()
	state.apply_scenario(scenario_id)
	if skip_tutorial:
		state.mark_tutorial_skipped()
	if tut_sc != null:
		tut_sc.setup(state)
	## Scenario 5／product tutorial always Easy for the play-difficulty toggle.
	if scenario_id == 5 and demo != null and demo.has_method("set_play_difficulty"):
		demo.call("set_play_difficulty", "easy")
	_msg = Loc.t("tut.skip.done") if skip_tutorial else ""
	_show_page("home")
	if demo != null and demo.has_method("enter_interactive_prep"):
		demo.call_deferred("enter_interactive_prep")


func _toggle_virtual_stick() -> void:
	_msg = SettingsActions.prep_toggle_virtual_stick()
	## Visibility updates via InputMode.show_vj_changed → demo._on_show_vj_changed.
	_refresh()


func _toggle_sfx() -> void:
	_msg = SettingsActions.prep_toggle_sfx()
	_refresh()


func _nudge_sfx_volume(steps: int) -> void:
	_msg = SettingsActions.prep_nudge_sfx_volume(steps)
	_refresh()


func _cycle_camera() -> void:
	_msg = SettingsActions.prep_cycle_camera()
	_refresh()


func _toggle_dev_hud() -> void:
	_msg = SettingsActions.prep_toggle_dev_hud()
	_refresh()


func _toggle_bgm() -> void:
	_msg = SettingsActions.prep_toggle_bgm()
	if _msg == "":
		return
	_refresh()


func _nudge_bgm_volume(steps: int) -> void:
	_msg = SettingsActions.prep_nudge_bgm_volume(steps)
	if _msg == "":
		return
	_refresh()


func _set_locale(code: String) -> void:
	_msg = SettingsActions.prep_set_locale(code)
	_refresh_chrome_copy()
	_refresh()


func _grant_test_money() -> void:
	const ProductVersion = preload("res://scripts/product_version.gd")
	if not ProductVersion.test_tools_enabled():
		return
	state.money += 1000
	_msg = Loc.t("prep.home.test_money_ok", [state.money])
	_refresh()


func _set_task_test(mode: String, pack_id: String, seed: int) -> void:
	const ProductVersion = preload("res://scripts/product_version.gd")
	const TaskCatalog = preload("res://scripts/session/task_catalog.gd")
	if not ProductVersion.test_tools_enabled():
		return
	state.task_test_mode = mode
	if pack_id != "":
		state.task_test_pack_id = pack_id
	if seed > 0:
		state.task_test_seed = seed
	## Test pack replaces prior bags — drop in-progress／accumulate so Tasks page only shows the new set.
	if mode == "pack" or mode == "random":
		state.active_tasks_by_seat = {}
	state.save_to_disk()
	SfxBus.play("sfx_ui_confirm")
	match mode:
		"pack":
			_msg = Loc.t("prep.test_tasks.set_pack", [TaskCatalog.display_pack_name(state.task_test_pack_id)])
		"random":
			_msg = Loc.t("prep.test_tasks.set_random", [state.task_test_seed])
		_:
			_msg = Loc.t("prep.test_tasks.set_off")
	_refresh()


func _ensure_guest_store() -> void:
	if _guest_store != null:
		return
	var GuestSlots = load("res://scripts/session/guest_slots.gd")
	_guest_store = GuestSlots.create()


func _auto_pick_guest_slot() -> void:
	_ensure_guest_store()
	if _guest_slot_index >= 0 and not _guest_store.is_empty(_guest_slot_index):
		return
	for i in 3:
		if not _guest_store.is_empty(i):
			_guest_slot_index = i
			return
	_guest_slot_index = -1


func _configure_local_seats_for_day() -> bool:
	## Web: always solo. Desktop: 1｜2; seat1 loads selected guest slot.
	var seats := 1 if OS.has_feature("web") else clampi(_local_seats, 1, 2)
	if seats < 2:
		SessionService.create_room(1)
		return true
	_ensure_guest_store()
	if _guest_slot_index < 0 or _guest_store.is_empty(_guest_slot_index):
		## Prefer first empty for clone; else require UI pick.
		var empty_i := -1
		for i in 3:
			if _guest_store.is_empty(i):
				empty_i = i
				break
		if empty_i < 0:
			_popup_info(Loc.t("prep.confirm.guest_need_title"), Loc.t("prep.confirm.guest_need_body"))
			return false
		_guest_store.clone_host_into(empty_i, state)
		_guest_store.save_to_disk()
		_guest_slot_index = empty_i
	var guest = _guest_store.get_sheet(_guest_slot_index)
	if guest == null:
		_popup_info(Loc.t("prep.confirm.guest_need_title"), Loc.t("prep.confirm.guest_need_body"))
		return false
	SessionService.create_room(2, guest, _guest_slot_index)
	return true


func _resolve_local_guest_for_lan():
	## Same guest resolution as local open; returns [ok, guest_or_null, slot_index].
	var seats := 1 if OS.has_feature("web") else clampi(_local_seats, 1, 2)
	if seats < 2:
		return [true, null, -1]
	_ensure_guest_store()
	if _guest_slot_index < 0 or _guest_store.is_empty(_guest_slot_index):
		var empty_i := -1
		for i in 3:
			if _guest_store.is_empty(i):
				empty_i = i
				break
		if empty_i < 0:
			return [false, null, -1]
		_guest_store.clone_host_into(empty_i, state)
		_guest_store.save_to_disk()
		_guest_slot_index = empty_i
	var guest = _guest_store.get_sheet(_guest_slot_index)
	if guest == null:
		return [false, null, -1]
	return [true, guest, _guest_slot_index]


func _start_lan_host() -> void:
	if not SessionService.lan_available():
		_popup_info(Loc.t("lobby.error_title"), Loc.t("lobby.error_body", ["web_no_enet"]))
		return
	var resolved = _resolve_local_guest_for_lan()
	if not bool(resolved[0]):
		_popup_info(Loc.t("prep.confirm.guest_need_title"), Loc.t("prep.confirm.guest_need_body"))
		return
	var seats := 1 if OS.has_feature("web") else clampi(_local_seats, 1, 2)
	var err := SessionService.host_lan(seats, resolved[1], int(resolved[2]))
	if err != "":
		_popup_info(Loc.t("lobby.error_title"), Loc.t("lobby.error_body", [err]))
		return
	_show_page("lobby")


func _start_lan_join() -> void:
	if _lan_addr_edit != null:
		_lan_address = _lan_addr_edit.text.strip_edges()
	if _lan_address.is_empty():
		_lan_address = "127.0.0.1"
	## Reuse confirm-page 1｜2 + guest pick as join claim_seats (M2 second slice).
	var claim := 1 if OS.has_feature("web") else clampi(_local_seats, 1, 2)
	var guest = null
	var guest_slot := -1
	if claim >= 2:
		var resolved = _resolve_local_guest_for_lan()
		if not bool(resolved[0]):
			_popup_info(Loc.t("prep.confirm.guest_need_title"), Loc.t("prep.confirm.guest_need_body"))
			return
		guest = resolved[1]
		guest_slot = int(resolved[2])
	var err := SessionService.join_room(claim, _lan_address, SessionService.lan_port, guest, guest_slot)
	if err != "":
		_popup_info(Loc.t("lobby.error_title"), Loc.t("lobby.error_body", [err]))
		return
	_hide_lan_address_edit()
	_show_page("lobby")


func _lobby_err_text(code: String) -> String:
	var key := "lobby.err.%s" % code
	if Loc.has_key(key):
		return Loc.t(key)
	if code.begins_with("steam_init_"):
		return Loc.t("lobby.err.steam_init_failed")
	return Loc.t("lobby.error_body", [code])


func _start_steam_host() -> void:
	if OS.has_feature("web"):
		_popup_info(Loc.t("lobby.error_title"), _lobby_err_text("web_no_steam"))
		return
	var resolved = _resolve_local_guest_for_lan()
	if not bool(resolved[0]):
		_popup_info(Loc.t("prep.confirm.guest_need_title"), Loc.t("prep.confirm.guest_need_body"))
		return
	var seats := clampi(_local_seats, 1, 2)
	var err: String = await SessionService.host_steam(seats, resolved[1], int(resolved[2]))
	if err != "":
		_popup_info(Loc.t("lobby.error_title"), _lobby_err_text(err))
		return
	_show_page("lobby")


func _lobby_invite_friends() -> void:
	var err := SessionService.invite_steam_friends()
	if err != "":
		_popup_info(Loc.t("lobby.error_title"), _lobby_err_text(err))


func _start_steam_join() -> void:
	var lobby_id := 0
	if _steam_join_from_invite and SessionService.has_pending_steam_invite():
		lobby_id = SessionService.pending_steam_lobby_id
		_steam_lobby_draft = str(lobby_id)
	else:
		if _steam_lobby_edit != null and _steam_lobby_edit.visible:
			_steam_lobby_draft = _steam_lobby_edit.text.strip_edges()
		lobby_id = int(_steam_lobby_draft) if _steam_lobby_draft.is_valid_int() else 0
	var claim := 1 if OS.has_feature("web") else clampi(_local_seats, 1, 2)
	var guest = null
	var guest_slot := -1
	if claim >= 2:
		var resolved = _resolve_local_guest_for_lan()
		if not bool(resolved[0]):
			_popup_info(Loc.t("prep.confirm.guest_need_title"), Loc.t("prep.confirm.guest_need_body"))
			return
		guest = resolved[1]
		guest_slot = int(resolved[2])
	var err: String = await SessionService.join_steam_lobby(lobby_id, claim, guest, guest_slot)
	if err != "":
		_popup_info(Loc.t("lobby.error_title"), _lobby_err_text(err))
		return
	_steam_join_from_invite = false
	_hide_steam_lobby_edit()
	_show_page("lobby")


func refresh_room_sheets_from_state() -> void:
	## Push local character sheets into Session for between-day／pre-start (§12.10).
	if not SessionService.active or SessionService.day_started:
		return
	if state == null:
		return
	var save_err := state.save_to_disk()
	if save_err != "":
		push_warning("room sheet save failed: %s" % save_err)
	var sheets: Array = []
	var main = CharacterSheet.from_game_state(state)
	main.support_rating = int(state.support_rating)
	sheets.append(main.to_dict())
	## Local coop / host claim2: include guest sheet when this machine owns seat 1.
	var owned_local := false
	for s in SeatTable.seat_ids():
		if SeatTable.seat_owned_locally(s) and SeatTable.local_index_of(s) == 1:
			owned_local = true
			break
	if owned_local:
		_ensure_guest_store()
		var gi := int(_guest_slot_index)
		if gi < 0:
			gi = int(SessionService.join_guest_slot_index)
		if gi < 0:
			gi = int(SeatTable.guest_slot_index)
		if gi >= 0 and not _guest_store.is_empty(gi):
			var guest = _guest_store.get_sheet(gi)
			if guest != null and guest.has_method("to_dict"):
				sheets.append(guest.to_dict())
			else:
				sheets.append(main.to_dict())
		else:
			var guest_seat := SeatTable.local_guest_seat_id()
			var guest_sheet = SeatTable.sheet_of(guest_seat) if guest_seat >= 0 else null
			if guest_sheet != null and guest_sheet.has_method("to_dict"):
				sheets.append(guest_sheet.to_dict())
	## Networked client claim1: only main sheet. Host with only seat0: only main.
	var expect_n := 0
	for s in SeatTable.seat_ids():
		if SeatTable.seat_owned_locally(s):
			expect_n += 1
	while sheets.size() > expect_n:
		sheets.pop_back()
	while sheets.size() < expect_n:
		sheets.append(main.to_dict())
	var err := SessionService.refresh_owned_sheets(sheets)
	if err != "":
		push_warning("refresh_owned_sheets: %s" % err)


func _lobby_start_day() -> void:
	_ops_loadout.request_open(self, true)


func _try_elite_open(lv: int) -> void:
	const ProductVersion = preload("res://scripts/product_version.gd")
	if not ProductVersion.test_tools_enabled():
		return
	var blocks := state.open_blockers()
	if not blocks.is_empty():
		_popup_info(Loc.t("prep.msg.cant_open"), "\n".join(blocks))
		return
	_ops_loadout.selection.clear()
	if demo != null and demo.has_method("configure_elite_test"):
		demo.call("configure_elite_test", lv)
	_show_page("confirm")


func _locked_sku_body(sku: String) -> String:
	return Loc.t("prep.msg.locked_sku", [Tuning.sku_name(sku), int(Tuning.SKU_UNLOCK_LV.get(sku, 99)), state.level])


func _popup_locked_furn(type: String) -> void:
	var spec: Dictionary = state.FURNITURE[type]
	_popup_info(Loc.t("prep.msg.locked_title"), Loc.t("prep.msg.locked_furn", [state.furniture_name(type), int(spec["unlock"]), state.level]))


func _funds_line(what: String, price: int) -> String:
	return Loc.t("prep.msg.need_funds", [what, price, state.money])


func _ask_develop(sku: String) -> void:
	var name := Tuning.sku_name(sku)
	var tut_sku := tutorial_goods_sku_block(sku)
	if tut_sku != "":
		_popup_info(Loc.t("tut.gate.title"), Loc.t(tut_sku, [name]))
		return
	if not state.sku_unlocked(sku):
		_popup_info(Loc.t("prep.msg.locked_title"), _locked_sku_body(sku))
		return
	if state.developed.has(sku):
		_popup_info(Loc.t("prep.msg.cant_develop"), Loc.t("prep.msg.already_dev_buy", [name]))
		return
	var fee := int(Tuning.SKU_DEVELOP.get(sku, 0))
	if state.money < fee and not tutorial_purchase_subsidy_active():
		_popup_info(Loc.t("err.funds"), _funds_line(Loc.t("prep.msg.develop_what", [name]), fee))
		return
	_popup_confirm(Loc.t("prep.msg.confirm_title"), Loc.t("prep.msg.develop_ask", [name, fee]), {"action": "dev", "sku": sku})


func _ask_buy() -> void:
	var name := Tuning.sku_name(_qty_sku)
	var pieces := _qty_boxes
	var tut_sku := tutorial_goods_sku_block(_qty_sku)
	if tut_sku != "":
		_popup_info(Loc.t("tut.gate.title"), Loc.t(tut_sku, [name]))
		return
	if not state.developed.has(_qty_sku):
		_popup_info(Loc.t("prep.msg.locked_title"), Loc.t("prep.msg.need_dev_buy", [name]))
		return
	if not state.is_for_sale(_qty_sku):
		_popup_info(Loc.t("prep.locked_title"), Loc.t("prep.buy.not_for_sale", [name]))
		return
	var cost := Tuning.cost_for_pieces(_qty_sku, pieces)
	if state.money < cost and not tutorial_purchase_subsidy_active():
		_popup_info(Loc.t("err.funds"), _funds_line(Loc.t("prep.msg.buy_what", [name, pieces]), cost))
		return
	_popup_confirm(Loc.t("prep.msg.confirm_title"), Loc.t("prep.msg.buy_ask", [name, pieces, cost]), {"action": "buy", "sku": _qty_sku, "boxes": pieces})


func _toggle_for_sale(sku: String) -> void:
	var name := Tuning.sku_name(sku)
	var turn_on: bool = not bool(state.is_for_sale(sku))
	var err := String(state.set_for_sale(sku, turn_on))
	if err != "":
		_popup_info(Loc.t("prep.for_sale.cant_title"), err)
		return
	_msg = Loc.t("prep.msg.for_sale_on" if turn_on else "prep.msg.for_sale_off", [name])
	_refresh()


func _ask_furniture(type: String) -> void:
	var spec: Dictionary = state.FURNITURE[type]
	var name := state.furniture_name(type)
	var tut_block := tutorial_furniture_buy_block(type)
	if tut_block != "":
		_popup_info(Loc.t("tut.gate.title"), Loc.t(tut_block, [name]))
		return
	if not state.furniture_unlocked(type):
		_popup_locked_furn(type)
		return
	var price := int(spec["price"])
	if state.money < price and not tutorial_purchase_subsidy_active():
		_popup_info(Loc.t("err.funds"), _funds_line(Loc.t("prep.msg.furn_what", [name]), price))
		return
	_popup_confirm(Loc.t("prep.msg.confirm_title"), Loc.t("prep.msg.furn_ask", [name, price]), {"action": "furn", "type": type})


func _ask_expand() -> void:
	if state.shop_scale >= int(state.SCALE_MAX_LV):
		_popup_info(Loc.t("prep.msg.locked_title"), Loc.t("prep.msg.max_scale_detail"))
		return
	var nxt := state.shop_scale + 1
	var price := int(state.SCALE_COST[nxt])
	if state.money < price:
		_popup_info(Loc.t("err.funds"), _funds_line(Loc.t("prep.msg.expand_what", [nxt]), price))
		return
	var area := int(state.SCALE_AREA[nxt])
	var side := int(state.SCALE_MAX[nxt])
	_popup_confirm(
		Loc.t("prep.msg.confirm_title"),
		Loc.t("prep.msg.expand_ask", [nxt, area, side, side, price]),
		{"action": "expand"},
	)


func _elite_debug_unlock_next() -> void:
	var EliteClerkCatalog = preload("res://scripts/session/elite_clerk_catalog.gd")
	for eid in EliteClerkCatalog.all_ids():
		if state.has_elite_clerk(eid):
			continue
		var err := state.unlock_elite_clerk(eid, "debug")
		if err == "":
			SfxBus.play("sfx_ui_purchase")
			_msg = Loc.t("prep.elite_clerks.debug_unlocked", [EliteClerkCatalog.display_name(eid)])
			state.save_to_disk()
		else:
			_msg = err
		_refresh()
		return
	_msg = Loc.t("prep.elite_clerks.debug_all_owned")
	_refresh()


func _branch_cycle_policy(theme_id: String) -> void:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(state, theme_id)
	var cur := BranchRules.normalize_policy(String(snap.get("policy", BranchRules.POLICY_BALANCED)))
	var idx: int = BranchRules.POLICY_IDS.find(cur)
	if idx < 0:
		idx = 0
	var nxt: String = String(BranchRules.POLICY_IDS[(idx + 1) % BranchRules.POLICY_IDS.size()])
	state.set_branch_policy(theme_id, nxt)
	_msg = Loc.t("prep.branch.policy_set", [Loc.t(BranchRules.policy_label_key(nxt))])
	state.save_to_disk()
	_refresh()


func _elite_branch_place(eid: String) -> String:
	var row: Dictionary = state.elite_clerk_row(eid)
	if row.is_empty():
		return Loc.t("prep.staff.place_off")
	return PrepPages._elite_place_text(row)


func _elite_has_branch_post(eid: String) -> bool:
	var row: Dictionary = state.elite_clerk_row(eid)
	return PrepPages._elite_assignment_dict(row) != null


func _elite_toggle_duty_or_confirm(eid: String) -> void:
	var row: Dictionary = state.elite_clerk_row(eid)
	if row.is_empty():
		return
	var turning_on := not bool(row.get("on_duty", true))
	if turning_on and _elite_has_branch_post(eid):
		_popup_confirm(
			Loc.t("prep.staff.confirm_recall_title"),
			Loc.t("prep.staff.confirm_recall_body", [_elite_branch_place(eid)]),
			{"action": "elite_recall_duty", "id": eid}
		)
		return
	state.toggle_elite_on_duty(eid)
	_msg = ""
	state.save_to_disk()
	_refresh()


func _elite_hq_edit_or_confirm(eid: String, pending_action: String, payload: Dictionary) -> void:
	if _elite_has_branch_post(eid):
		var pending := payload.duplicate()
		pending["action"] = pending_action
		pending["recall_first"] = true
		_popup_confirm(
			Loc.t("prep.staff.confirm_recall_title"),
			Loc.t("prep.staff.confirm_recall_body", [_elite_branch_place(eid)]),
			pending
		)
		return
	_apply_elite_hq_edit(pending_action, payload)


func _apply_elite_hq_edit(pending_action: String, payload: Dictionary) -> void:
	match pending_action:
		"elite_toggle_role":
			var err_role := state.toggle_elite_role(String(payload.get("id", "")), String(payload.get("role", "")))
			_msg = err_role
		"elite_reg":
			state.cycle_elite_register(String(payload.get("id", "")))
			_msg = ""
		_:
			return
	state.save_to_disk()
	_refresh()


func _branch_assign_conflict_place(theme_id: String, post: String, kind: String, id_v: Variant) -> String:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	if kind == "elite":
		var eid := String(id_v)
		var row: Dictionary = state.elite_clerk_row(eid)
		var asn = PrepPages._elite_assignment_dict(row)
		if asn is Dictionary:
			var at_tid := String(asn.get("theme_id", ""))
			var at_post := String(asn.get("post", ""))
			if at_tid == theme_id and at_post == post:
				return ""
			return PrepPages._elite_place_text(row)
		if bool(row.get("on_duty", true)):
			return Loc.t("prep.staff.place_hq")
		return ""
	if kind == "clerk":
		var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(state, theme_id)
		var posts: Dictionary = BranchRules.normalize_posts(snap.get("branch_posts", null))
		var occupied := PrepPages._branch_post_of_ref(posts, "clerk", str(int(id_v)))
		if occupied == "" or occupied == post:
			return ""
		return Loc.t("prep.staff.place_branch", [
			Loc.t(BranchRules.store_display_key(theme_id)),
			Loc.t(BranchRules.post_label_key(occupied)),
		])
	return ""


func _branch_set_post_or_confirm(theme_id: String, post: String, kind: String, id_v: Variant) -> void:
	if kind == "":
		_branch_set_post(theme_id, post, kind, id_v)
		return
	var conflict := _branch_assign_conflict_place(theme_id, post, kind, id_v)
	if conflict != "":
		var who := ""
		if kind == "elite":
			var EliteClerkCatalog = preload("res://scripts/session/elite_clerk_catalog.gd")
			who = EliteClerkCatalog.display_name(String(id_v))
		else:
			who = Loc.t("prep.branch.post_clerk", [int(id_v) + 1])
		_popup_confirm(
			Loc.t("prep.staff.confirm_move_title"),
			Loc.t("prep.staff.confirm_move_body", [who, conflict]),
			{
				"action": "branch_set_post",
				"theme_id": theme_id,
				"post": post,
				"kind": kind,
				"id": id_v,
			}
		)
		return
	_branch_set_post(theme_id, post, kind, id_v)


func _branch_set_post(theme_id: String, post: String, kind: String, id_v: Variant) -> void:
	var BranchRules = preload("res://scripts/session/branch_rules.gd")
	var ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
	var snap: Dictionary = ThemeStoreSnapshot.get_store_dict(state, theme_id)
	var posts: Dictionary = BranchRules.normalize_posts(snap.get("branch_posts", null))
	var prev = posts.get(post, null)
	if prev is Dictionary and String(prev.get("kind", "")) == "elite":
		var prev_eid := String(prev.get("id", ""))
		## Keep elite assignment if re-selecting the same elite onto this post.
		if kind != "elite" or String(id_v) != prev_eid:
			state.clear_elite_branch_assignment(prev_eid)
	if kind == "":
		posts[post] = null
		snap["branch_posts"] = posts
		ThemeStoreSnapshot.set_store_dict(state, theme_id, snap)
		_msg = Loc.t("prep.branch.post_cleared", [Loc.t(BranchRules.post_label_key(post))])
	elif kind == "clerk":
		var err_c := state.assign_clerk_to_branch(theme_id, post, int(id_v))
		_msg = err_c if err_c != "" else Loc.t("prep.branch.post_set")
	elif kind == "elite":
		var err_e := state.assign_elite_to_branch(String(id_v), theme_id, post)
		_msg = err_e if err_e != "" else Loc.t("prep.branch.post_set")
	else:
		_msg = Loc.t("err.branch_bad_post")
		_refresh()
		return
	state.save_to_disk()
	_show_page("branch_posts")


func _try_hire() -> void:
	var before := state.clerks.size()
	var msg := state.hire()
	if msg == "" and state.clerks.size() > before:
		SfxBus.play("sfx_ui_purchase")
		_msg = Loc.t("prep.msg.hired")
		_refresh()
		return
	if msg == Loc.t("err.hire_full"):
		var cap := int(state.HIRE_CAP.get(state.shop_scale, 0))
		var body := Loc.t("prep.msg.hire_cap", [state.shop_scale, cap])
		if state.shop_scale < int(state.SCALE_MAX_LV):
			body += Loc.t("prep.msg.hire_expand_hint")
		_popup_info(Loc.t("prep.msg.locked_title"), body)
	elif msg == Loc.t("err.clerks_gt_registers"):
		_popup_info(Loc.t("prep.msg.cant_hire"), Loc.t("prep.msg.hire_need_register"))
	else:
		_popup_info(Loc.t("prep.msg.cant_hire"), msg if msg != "" else Loc.t("prep.msg.hire_now"))


func _run_pending(pending: Dictionary) -> void:
	match String(pending.get("action", "")):
		"ops_loadout_open":
			_ops_loadout.open_confirmed(self, pending)
		"dev":
			var sku := String(pending["sku"])
			tutorial_subsidize_for_cost(int(Tuning.SKU_DEVELOP.get(sku, 0)))
			var msg := state.develop(sku)
			if msg != "":
				_popup_info(Loc.t("prep.msg.cant_develop"), msg)
			else:
				SfxBus.play("sfx_ui_purchase")
				_msg = Loc.t("prep.msg.developed", [Tuning.sku_name(sku)])
				_refresh()
		"buy":
			var sku2 := String(pending["sku"])
			var boxes := int(pending["boxes"])
			tutorial_subsidize_for_cost(Tuning.cost_for_pieces(sku2, boxes))
			var msg2 := state.buy_stock(sku2, boxes)
			if msg2 != "":
				_popup_info(Loc.t("prep.msg.cant_buy"), msg2)
			else:
				SfxBus.play("sfx_ui_purchase")
				_qty_sku = ""
				_msg = Loc.t("prep.msg.bought_sku", [Tuning.sku_name(sku2), boxes])
				_refresh()
		"furn":
			var type := String(pending["type"])
			var tut_block := tutorial_furniture_buy_block(type)
			if tut_block != "":
				_popup_info(Loc.t("tut.gate.title"), Loc.t(tut_block, [state.furniture_name(type)]))
				return
			var furn_price := int(state.FURNITURE[type]["price"])
			tutorial_subsidize_for_cost(furn_price)
			var msg3 := state.buy_furniture(type)
			if msg3 != "":
				_popup_info(Loc.t("prep.msg.cant_buy_furn"), msg3)
			else:
				SfxBus.play("sfx_ui_purchase")
				_msg = Loc.t("prep.msg.bought_furn", [state.furniture_name(type)])
				_refresh()
		"expand":
			if tutorial_shop_hub_locked("expand"):
				_popup_info(Loc.t("tut.gate.title"), Loc.t("tut.prep.restrict.hub"))
				return
			var msg4 := state.expand()
			if msg4 != "":
				_popup_info(Loc.t("prep.msg.cant_expand"), msg4)
			else:
				SfxBus.play("sfx_ui_purchase")
				_msg = Loc.t("prep.msg.expanded", [state.shop_scale])
				_refresh()
		"difficulty":
			_apply_difficulty_prompt(pending, true)
		"elite_recall_duty":
			state.set_elite_on_duty(String(pending.get("id", "")), true)
			_msg = Loc.t("prep.staff.recalled")
			state.save_to_disk()
			_refresh()
		"elite_toggle_role":
			if bool(pending.get("recall_first", false)):
				state.set_elite_on_duty(String(pending.get("id", "")), true)
			_apply_elite_hq_edit("elite_toggle_role", pending)
		"elite_reg":
			if bool(pending.get("recall_first", false)):
				state.set_elite_on_duty(String(pending.get("id", "")), true)
			_apply_elite_hq_edit("elite_reg", pending)
		"branch_set_post":
			_branch_set_post(
				String(pending.get("theme_id", "")),
				String(pending.get("post", "")),
				String(pending.get("kind", "")),
				pending.get("id", "")
			)


func _popup_info(title: String, body: String) -> void:
	SfxBus.play("sfx_ui_deny")
	_open_dialog(title, body, true, {})


func _popup_confirm(title: String, body: String, pending: Dictionary) -> void:
	_open_dialog(title, body, false, pending)


## After closeout → home: suggest difficulty change on 3-day grade streak.
func maybe_offer_difficulty_prompt() -> void:
	if state == null or _dlg_open:
		return
	## Scenario 5 stays Easy — no difficulty nudge prompts.
	if int(state.scenario) == 5:
		return
	var sug := RatingRules.difficulty_suggestion(state.rating_history)
	if sug == "":
		return
	var key := RatingRules.streak_key(state.rating_history)
	if key == "" or key == String(state.difficulty_prompt_acked):
		return
	var toward_harder := sug == "up"
	var cur := RatingRules.normalize_difficulty(state.difficulty)
	var nxt := RatingRules.nudge_difficulty(cur, toward_harder)
	if nxt == cur:
		## Already at bound — ack so we do not re-prompt the same streak.
		state.difficulty_prompt_acked = key
		state.save_to_disk()
		return
	var body_key := "rating.diff.body_up" if toward_harder else "rating.diff.body_down"
	var body := Loc.t(body_key, [_diff_label(cur), _diff_label(nxt)])
	_popup_confirm(Loc.t("rating.diff.title"), body, {
		"action": "difficulty",
		"toward_harder": toward_harder,
		"streak_key": key,
		"next": nxt,
	})
	_dlg_yes.text = Loc.t("rating.diff.accept")
	_dlg_no.text = Loc.t("rating.diff.dismiss")
	_paint_dialog()


func _diff_label(id: String) -> String:
	match RatingRules.normalize_difficulty(id):
		RatingRules.DIFF_EASY:
			return Loc.t("rating.diff.name.easy")
		RatingRules.DIFF_HARD:
			return Loc.t("rating.diff.name.hard")
		_:
			return Loc.t("rating.diff.name.normal")


func _apply_difficulty_prompt(pending: Dictionary, accepted: bool) -> void:
	if state == null:
		return
	var key := String(pending.get("streak_key", ""))
	if key != "":
		state.difficulty_prompt_acked = key
	if accepted and int(state.scenario) != 5:
		var nxt := String(pending.get("next", ""))
		if nxt == "":
			nxt = RatingRules.nudge_difficulty(
				state.difficulty, bool(pending.get("toward_harder", false))
			)
		state.difficulty = RatingRules.normalize_difficulty(nxt)
		_msg = Loc.t("rating.diff.title") + " → " + _diff_label(state.difficulty)
	elif int(state.scenario) == 5:
		state.difficulty = RatingRules.DIFF_EASY
	state.save_to_disk()
	_refresh()


func _open_dialog(title: String, body: String, info: bool, pending: Dictionary) -> void:
	_dlg_info = info
	_dlg_focus = 0
	_dlg_gate = 1
	_dlg_wait = 0
	_pending = pending
	_dlg_title.text = title
	_dlg_body.text = body
	_dlg_yes.text = Loc.t("prep.msg.ok") if info else Loc.t("prep.msg.confirm_btn")
	_dlg_no.visible = not info
	if info:
		_dlg_yes.position = Vector2(310, 280)
	else:
		_dlg_yes.position = Vector2(140, 280)
		_dlg_no.position = Vector2(480, 280)
	_paint_dialog()
	_dlg_open = true
	_shade.visible = true
	_box.visible = true
	_shade.mouse_filter = Control.MOUSE_FILTER_STOP
	_box.mouse_filter = Control.MOUSE_FILTER_STOP


func _paint_dialog() -> void:
	PrepWidgets.paint_btn(_dlg_yes, _dlg_info or _dlg_focus == 0)
	PrepWidgets.paint_btn(_dlg_no, not _dlg_info and _dlg_focus == 1)


func _close_dialog() -> void:
	if _dlg_open and _pending.get("action") == "ops_loadout_open":
		_dlg_body.add_theme_font_size_override("font_size", UiFont.px(PREP_INFO))
	_dlg_open = false
	_dlg_gate = 0
	_dlg_wait = 0
	_pending = {}
	if _shade:
		_shade.visible = false
		_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if _box:
		_box.visible = false
		_box.mouse_filter = Control.MOUSE_FILTER_IGNORE


func _on_dlg_yes() -> void:
	if _dlg_gate != 2:
		return
	if _dlg_info:
		_close_dialog()
		return
	var pending := _pending.duplicate()
	_close_dialog()
	_run_pending(pending)


func _on_dlg_no() -> void:
	if _dlg_gate != 2:
		return
	var pending := _pending.duplicate()
	_close_dialog()
	if String(pending.get("action", "")) == "difficulty":
		_apply_difficulty_prompt(pending, false)


func _dialog_accept() -> void:
	if _dlg_gate != 2:
		return
	if _dlg_info or _dlg_focus == 0:
		_on_dlg_yes()
	else:
		_on_dlg_no()


func _dialog_move(x: int, _y: int) -> void:
	if _dlg_gate != 2 or _dlg_info:
		return
	if x < 0:
		_dlg_focus = 0
	elif x > 0:
		_dlg_focus = 1
	_paint_dialog()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	var tut := _tutorial()
	if tut != null and tut.is_modal_open():
		return
	if event.is_echo():
		return
	if _dlg_open:
		if _dlg_gate == 2 and event.is_pressed() and not (event is InputEventJoypadMotion):
			_dialog_action(event)
		get_viewport().set_input_as_handled()
		return
	if not event.is_pressed() or event is InputEventJoypadMotion:
		return
	## D-PAD／arrows live on bag_slot_*; dir_from_event maps them to cardinals.
	var prep_dir := Controls.dir_from_event(event)
	if prep_dir == 0:
		_move(0, -1)
	elif prep_dir == 1:
		_move(0, 1)
	elif prep_dir == 2:
		_move(-1, 0)
	elif prep_dir == 3:
		_move(1, 0)
	elif event.is_action_pressed(Controls.INTERACT):
		if _sku_pick_i >= 0:
			_commit_sku_pick()
		elif _page == "layout" and _layout_focus == "map" and _hold_type == "":
			## Defer short/long until release / hold threshold (restock default SKU).
			_layout_act_held = true
			_layout_act_time = 0.0
			_layout_act_long = false
		else:
			_activate()
	elif event.is_action_pressed(Controls.CANCEL):
		## Map-lifted hold: defer short/long — short restores, long recalls to stock.
		if _page == "layout" and _hold_type != "" and _hold_from_map:
			_layout_cancel_held = true
			_layout_cancel_time = 0.0
			_layout_cancel_long = false
		else:
			_back()
	elif event.is_action_pressed(Controls.ROTATE):
		if _page == "look":
			_cycle_look_preview_facing(1)
		elif _sku_pick_i < 0:
			_rotate(1)
	elif _page == "layout" and _sku_pick_i < 0 and event is InputEventJoypadButton:
		var jb := event as InputEventJoypadButton
		if jb.button_index == JOY_BUTTON_X or jb.button_index == JOY_BUTTON_RIGHT_SHOULDER:
			_rotate(1)
		elif jb.button_index == JOY_BUTTON_LEFT_SHOULDER:
			_rotate(-1)
		else:
			return
	else:
		return
	get_viewport().set_input_as_handled()


func _dialog_action(event: InputEvent) -> void:
	var d := Controls.dir_from_event(event)
	if d == 2:
		_dialog_move(-1, 0)
	elif d == 3:
		_dialog_move(1, 0)
	elif event.is_action_pressed(Controls.INTERACT):
		_dialog_accept()
	elif event.is_action_pressed(Controls.CANCEL):
		if _dlg_info:
			_close_dialog()
		else:
			_on_dlg_no()


func _process(_delta: float) -> void:
	if not visible:
		return
	_tick_look_preview_stick(_delta)
	if _layout_act_held and _page == "layout":
		if Input.is_action_pressed(Controls.INTERACT):
			_layout_act_time += _delta
			if not _layout_act_long and _layout_act_time >= Tuning.SKU_PICK_HOLD:
				if _try_begin_restock_sku_pick():
					_layout_act_long = true
		else:
			if not _layout_act_long:
				_activate()
			_layout_act_held = false
			_layout_act_time = 0.0
			_layout_act_long = false
	if _layout_mouse_sku_armed and _page == "layout":
		if (
			Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
			and not _drag_moved
			and _sku_pick_i < 0
		):
			_layout_mouse_sku_time += _delta
			if _layout_mouse_sku_time >= Tuning.SKU_PICK_HOLD:
				if _layout_mouse_sku_hit >= 0 and _layout_mouse_sku_hit < state.placed.size():
					var it: Dictionary = state.placed[_layout_mouse_sku_hit]
					_cursor = Vector2i(int(it.get("x", 0)), int(it.get("y", 0)))
					_layout_focus = "map"
					_hold_type = ""
					if _try_begin_restock_sku_pick():
						## Swallow the eventual release so short-click recall does not fire.
						_cancel_drag()
						_swallow_click = true
				_clear_mouse_sku_arm()
		else:
			_clear_mouse_sku_arm()
	if _layout_cancel_held and _page == "layout":
		if _hold_type == "" or not _hold_from_map:
			_layout_cancel_held = false
			_layout_cancel_time = 0.0
			_layout_cancel_long = false
		elif Input.is_action_pressed(Controls.CANCEL):
			_layout_cancel_time += _delta
			if not _layout_cancel_long and _layout_cancel_time >= Tuning.SKU_PICK_HOLD:
				_layout_cancel_long = true
				_discard_hold()
		else:
			if not _layout_cancel_long:
				_back()
			_layout_cancel_held = false
			_layout_cancel_time = 0.0
			_layout_cancel_long = false
	if _swallow_click and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_swallow_click = false
	if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		if _click_arm >= 0:
			var armed := _click_arm
			_click_arm = -1
			if not _list_dragging:
				_swallow_click = true
				_index = armed
				_on_size_btns = false
				_activate()
		_list_dragging = false
	if _confirm_latch:
		_confirm_latch = false
	if _dlg_open:
		if _dlg_gate == 1:
			_dlg_wait += 1
			var mouse_up := not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
			if (mouse_up and _dlg_wait > 1) or _dlg_wait > 20:
				_dlg_gate = 2
		if _dlg_gate != 2:
			return
		var stick := Controls.stick_vector()
		if stick.length() < 0.55:
			_stick_armed = true
			return
		if not _stick_armed:
			return
		_stick_armed = false
		if absf(stick.x) > absf(stick.y):
			_dialog_move(1 if stick.x > 0 else -1, 0)
		return
	## Stick only — WASD / arrows / d-pad already handled in `_unhandled_input`.
	## Using `move_vector()` here double-steps on Web (key event + same-frame poll).
	var v := Controls.stick_vector()
	if v.length() < _STICK_DEAD:
		_stick_armed = true
		_stick_hold = 0.0
		_stick_repeats = 0
		return
	var dx := 0
	var dy := 0
	if absf(v.x) > absf(v.y):
		dx = 1 if v.x > 0.0 else -1
	else:
		dy = 1 if v.y > 0.0 else -1
	## Layout map: hold stick to keep stepping. Other pages: one step then recenter.
	var map_hold := (
		_page == "layout"
		and _sku_pick_i < 0
		and (_layout_focus == "map" or _hold_type != "")
	)
	if map_hold:
		if _stick_armed:
			_stick_armed = false
			_stick_hold = 0.0
			_stick_repeats = 0
			_move(dx, dy)
			return
		_stick_hold += _delta
		var need := _STICK_REPEAT_FIRST if _stick_repeats == 0 else _STICK_REPEAT
		if _stick_hold >= need:
			_stick_hold = 0.0
			_stick_repeats += 1
			_move(dx, dy)
		return
	if not _stick_armed:
		return
	_stick_armed = false
	_move(dx, dy)


var _stick_armed: bool = true
var _stick_hold: float = 0.0
var _stick_repeats: int = 0
const _STICK_DEAD := 0.55
const _STICK_REPEAT_FIRST := 0.22
const _STICK_REPEAT := 0.07


func _move(x: int, y: int) -> void:
	if _dlg_open:
		_dialog_move(x, y)
		return
	if _sku_pick_i >= 0:
		_nudge_sku_pick(y if y != 0 else x)
		return
	if _page == "layout" and (_layout_focus == "map" or _hold_type != ""):
		_cursor.x = clampi(_cursor.x + x, 0, state.grid_w - 1)
		_cursor.y = clampi(_cursor.y + y, 0, state.grid_h - 1)
		_grid.queue_redraw()
		return
	if _page == "stats":
		_move_stats(x, y)
		return
	if _page == "layout":
		_move_layout(x, y)
		return
	if _qty_sku != "" and _page == "buy":
		_move_qty(x, y)
		return
	if PrepPages.is_hub_page(_page):
		_move_hub(x, y)
		return
	if _rows.is_empty():
		return
	## Settings list（非 hub）：A／D 調音量，不換列。Mute 列同暫停選單也可左右加減。
	if x != 0 and _index >= 0 and _index < _rows.size():
		var row: Dictionary = _rows[_index]
		var act := String(row.get("action", ""))
		if act == "nudge_sfx_volume" or act == "toggle_sfx":
			_nudge_sfx_volume(1 if x > 0 else -1)
			return
		if act == "nudge_bgm_volume" or act == "toggle_bgm":
			_nudge_bgm_volume(1 if x > 0 else -1)
			return
	if y < 0 or x < 0:
		_index = posmod(_index - 1, _rows.size())
		SfxBus.play("sfx_ui_move")
	elif y > 0 or x > 0:
		_index = posmod(_index + 1, _rows.size())
		SfxBus.play("sfx_ui_move")
	_select_row(_index)
	if _page == "look":
		_refresh_look_preview_from_index()


func _move_hub(x: int, y: int) -> void:
	if _rows.is_empty() and _page != "home":
		return
	if _page == "home" and _open_focus == 10:
		if y < 0:
			_open_focus = -1
			SfxBus.play("sfx_ui_move")
			_paint_hub_selection()
			return
		if y > 0:
			_open_focus = 0
			SfxBus.play("sfx_ui_move")
			_paint_open_selection()
			return
		if x < 0:
			_choose_difficulty(true)
			SfxBus.play("sfx_ui_move")
		elif x > 0:
			_choose_difficulty(false)
			SfxBus.play("sfx_ui_move")
		return
	if _page == "home" and _open_focus >= 0:
		if y < 0:
			_open_focus = 10 if _diff_on() else -1
			SfxBus.play("sfx_ui_move")
			_paint_hub_selection()
			return
		if x != 0:
			var opts: Array[int] = [0]
			if _open_elite != null and _open_elite.visible:
				opts.append(1)
			if _open_random != null and _open_random.visible:
				opts.append(2)
			var at := opts.find(_open_focus)
			if at < 0:
				at = 0
			var next := posmod(at + (1 if x > 0 else -1), opts.size())
			_open_focus = opts[next]
			SfxBus.play("sfx_ui_move")
			_paint_open_selection()
		return
	if _rows.is_empty():
		return
	var cols := maxi(1, _hub_cols)
	var n := _rows.size()
	var next := _index
	if cols > 1:
		if x < 0:
			next = posmod(_index - 1, n)
		elif x > 0:
			next = posmod(_index + 1, n)
		elif y < 0:
			next = posmod(_index - cols, n)
		elif y > 0:
			var cand := _index + cols
			if _page == "home" and cand >= n:
				_open_focus = 10 if _diff_on() else 0
				SfxBus.play("sfx_ui_move")
				_paint_hub_selection()
				return
			next = posmod(cand, n)
	else:
		## Hub 單欄：A／D 調音量（含 mute 列），不換列。
		if x != 0 and _index >= 0 and _index < n:
			var row: Dictionary = _rows[_index]
			var act := String(row.get("action", ""))
			if act == "nudge_sfx_volume" or act == "toggle_sfx":
				_nudge_sfx_volume(1 if x > 0 else -1)
				return
			if act == "nudge_bgm_volume" or act == "toggle_bgm":
				_nudge_bgm_volume(1 if x > 0 else -1)
				return
		if y < 0 or x < 0:
			next = posmod(_index - 1, n)
		elif y > 0 or x > 0:
			next = posmod(_index + 1, n)
	if next != _index:
		_index = next
		SfxBus.play("sfx_ui_move")
		_paint_hub_selection()


func _move_qty(x: int, y: int) -> void:
	if y < 0 and _qty_focus >= 4:
		_qty_focus = 2
	elif y > 0 and _qty_focus <= 3:
		_qty_focus = 4
	elif x < 0:
		if _qty_focus > 0 and _qty_focus <= 3:
			_qty_focus -= 1
		elif _qty_focus == 5:
			_qty_focus = 4
	elif x > 0:
		if _qty_focus < 3:
			_qty_focus += 1
		elif _qty_focus == 4:
			_qty_focus = 5
	_refresh()


func _move_stats(x: int, y: int) -> void:
	_msg = ""
	if y < 0:
		_stat_row = maxi(0, _stat_row - 1)
	elif y > 0:
		_stat_row = mini(4, _stat_row + 1)
	elif x < 0 and _stat_row <= 2:
		_stat_side = -1
	elif x > 0 and _stat_row <= 2:
		_stat_side = 1
	_refresh()


func _move_layout(x: int, y: int) -> void:
	if _on_size_btns:
		## Left/right immediately nudge width/height (pad-friendly).
		if x != 0:
			_size_side = 1 if x > 0 else -1
			_nudge_grid("w" if _size_row == 0 else "h", _size_side)
			return
		if y < 0:
			_size_row = maxi(0, _size_row - 1)
		elif y > 0:
			if _size_row < 1:
				_size_row += 1
			else:
				_on_size_btns = false
				_index = 0
				if not _rows.is_empty():
					_select_row(_index)
		_refresh()
		return
	if y < 0 and _index <= 0:
		_on_size_btns = true
		_size_row = 1
		_size_side = 1
		_refresh()
		return
	if _rows.is_empty():
		return
	if y < 0 or x < 0:
		_index = posmod(_index - 1, _rows.size())
	elif y > 0 or x > 0:
		_index = posmod(_index + 1, _rows.size())
	_select_row(_index)


func _rotate(step: int = 1) -> void:
	if _drag_on:
		_drag_rot = posmod(_drag_rot + step, 4)
		SfxBus.play("sfx_ui_rotate")
		_grid.queue_redraw()
		return
	if _hold_type == "":
		return
	_hold_rot = posmod(_hold_rot + step, 4)
	SfxBus.play("sfx_ui_rotate")
	_grid.queue_redraw()


func _back() -> void:
	SfxBus.play("sfx_ui_cancel")
	if _dlg_open:
		if _dlg_info:
			_close_dialog()
		else:
			_on_dlg_no()
		return
	if _sku_pick_i >= 0:
		_cancel_sku_pick(true)
		return
	if _page == "layout" and _hold_type != "":
		_cancel_hold()
		return
	if _page == "layout" and _layout_focus == "map":
		_layout_focus = "list"
		## Land on size controls so pad can change width/height without hunting.
		_on_size_btns = true
		_size_row = 0
		_size_side = 1
		_msg = ""
		_refresh()
		return
	if _qty_sku != "":
		_qty_sku = ""
		_refresh()
		return
	if _overlay_mode and (_page == _overlay_root_page or PrepPages.parent_page(_page) == "home"):
		_overlay_mode = false
		_overlay_root_page = ""
		if demo != null and demo.get("_prep_world") != null:
			demo.get("_prep_world").on_legacy_prep_closed()
		else:
			visible = false
			set_process_unhandled_input(false)
		return
	if not _overlay_mode and _page == "home" and demo != null and demo.has_method("is_interactive_prep") and bool(demo.call("is_interactive_prep")):
		if demo.get("_prep_world") != null:
			demo.get("_prep_world").on_legacy_prep_closed()
		return
	if _page != "home" and _page != "scenario":
		_show_page(PrepPages.parent_page(_page))


func _return_from_dasher() -> void:
	show()
	_show_page("hub_minigames")


func _return_from_prep_minigame() -> void:
	show()
	_show_page("hub_minigames")


func _restart_light_quiz() -> void:
	_light_question = 0
	_light_score = 0
	_show_page("light_quiz")


func _save_light_quiz_win() -> void:
	if not can_access_cultivation() or _light_score != LIGHT_QUIZ_ANSWERS.size():
		return
	_msg = state.unlock_light_ultimate()
	if _msg.is_empty():
		_show_page("light_outro")
	else:
		_refresh()


func _input(event: InputEvent) -> void:
	if _try_back_click(event):
		return
	if visible and _page in ["light_intro", "light_outro"] and event is InputEventMouseButton:
		if event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			get_viewport().set_input_as_handled()
			_activate()
		return
	if not visible or _page != "layout" or _dlg_open or state == null:
		return
	## Default-SKU picker (M&K): wheel cycles, LMB confirms, RMB cancels.
	if _sku_pick_i >= 0 and event is InputEventMouseButton:
		var pick_mb := event as InputEventMouseButton
		if not pick_mb.pressed:
			return
		match pick_mb.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				_nudge_sku_pick(-1)
				get_viewport().set_input_as_handled()
			MOUSE_BUTTON_WHEEL_DOWN:
				_nudge_sku_pick(1)
				get_viewport().set_input_as_handled()
			MOUSE_BUTTON_LEFT:
				_commit_sku_pick()
				get_viewport().set_input_as_handled()
			MOUSE_BUTTON_RIGHT:
				_cancel_sku_pick(true)
				_refresh()
				get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		var mb := event as InputEventMouseButton
		if mb.pressed:
			_press_layout(mb.position)
		else:
			_release_layout(mb.position)
	elif event is InputEventMouseMotion and _drag_on:
		var mm := event as InputEventMouseMotion
		if mm.position.distance_to(_drag_press) >= 6.0:
			_drag_moved = true
			_clear_mouse_sku_arm()
		if _drag_moved:
			_track_drag(mm.position)
			get_viewport().set_input_as_handled()


func _press_layout(screen: Vector2) -> void:
	_cancel_drag()
	_clear_mouse_sku_arm()
	var grid_local := _to_local(_grid, screen)
	if Rect2(Vector2.ZERO, _grid.size).has_point(grid_local):
		var cell := _cell_of(grid_local)
		var hit := state.item_at(cell.x, cell.y)
		if hit >= 0:
			var it: Dictionary = state.placed[hit]
			_drag_on = true
			_drag_type = String(it["type"])
			_drag_rot = int(it["rot"])
			_drag_from = hit
			_drag_grab = cell - Vector2i(int(it["x"]), int(it["y"]))
			_drag_press = screen
			_drag_inside = true
			_cursor = Vector2i(int(it["x"]), int(it["y"]))
			## Arm mouse long-press → restock default SKU (short click still recalls).
			if state.is_restock_type(String(it.get("type", ""))):
				_layout_mouse_sku_armed = true
				_layout_mouse_sku_time = 0.0
				_layout_mouse_sku_hit = hit
			get_viewport().set_input_as_handled()
		return
	var list_local := _to_local(_list, screen)
	if not Rect2(Vector2.ZERO, _list.size).has_point(list_local):
		return
	var row := _row_at(list_local)
	if row < 0 or row >= _rows.size():
		return
	if String(_rows[row]["action"]) != "hold":
		return
	_drag_on = true
	_drag_type = String(_rows[row]["arg"])
	_drag_rot = 2 if _drag_type.begins_with("shelf_") else 0
	_drag_from = -1
	_drag_grab = Vector2i.ZERO
	_drag_press = screen
	_drag_inside = false


func _release_layout(screen: Vector2) -> void:
	_clear_mouse_sku_arm()
	if not _drag_on:
		return
	var from := _drag_from
	var typ := _drag_type
	var rot := _drag_rot
	var moved := _drag_moved
	var grab := _drag_grab
	if moved:
		_list_dragging = true
		_click_arm = -1
	_cancel_drag()
	if not moved:
		if from >= 0 and _drag_index_still(from, typ):
			state.remove_at(from)
			_msg = Loc.t("prep.msg.picked_up")
			_clear_hold()
			_refresh()
			get_viewport().set_input_as_handled()
		return
	get_viewport().set_input_as_handled()
	var grid_local := _to_local(_grid, screen)
	var inside := Rect2(Vector2.ZERO, _grid.size).has_point(grid_local)
	if not inside:
		if from >= 0 and _drag_index_still(from, typ):
			state.remove_at(from)
			_msg = Loc.t("prep.msg.picked_up")
		_clear_hold()
		_refresh()
		return
	var cell := _cell_of(grid_local) - grab
	if from >= 0:
		if not _drag_index_still(from, typ):
			_msg = Loc.t("err.no_fit")
			_clear_hold()
			_refresh()
			return
		_msg = state.move_item(from, cell.x, cell.y, rot)
		if _msg == "":
			_msg = Loc.t("prep.msg.moved")
		_clear_hold()
	else:
		var pair_id := ""
		var keep_pair := false
		if state.is_portal_type(typ):
			if _hold_pair_id != "":
				pair_id = _hold_pair_id
			else:
				pair_id = state.alloc_portal_pair_id()
				keep_pair = true
		_msg = state.place_item(typ, cell.x, cell.y, rot, "", pair_id)
		if _msg == "":
			if keep_pair and state.unplaced(typ) > 0:
				_hold_type = typ
				_hold_rot = rot
				_hold_from_map = false
				_hold_pair_id = pair_id
				_hold_default_sku = ""
				_layout_focus = "map"
				_msg = Loc.t("prep.msg.portal_pair_next")
			else:
				if keep_pair:
					_orphan_last_portal_pair(pair_id)
				_clear_hold()
				_msg = Loc.t("prep.msg.placed")
		else:
			_clear_hold()
	_cursor = cell
	_refresh()


func _track_drag(screen: Vector2) -> void:
	var grid_local := _to_local(_grid, screen)
	_drag_inside = Rect2(Vector2.ZERO, _grid.size).has_point(grid_local)
	if not _drag_inside:
		_grid.queue_redraw()
		return
	_cursor = _cell_of(grid_local) - _drag_grab
	_grid.queue_redraw()


func _cancel_drag() -> void:
	_drag_on = false
	_drag_moved = false
	_drag_inside = false
	_drag_type = ""
	_drag_from = -1
	_drag_grab = Vector2i.ZERO


## True if placed[from] is still the piece we started dragging (guards stale index).
func _drag_index_still(from: int, typ: String) -> bool:
	if state == null or from < 0 or from >= state.placed.size():
		return false
	return String(state.placed[from].get("type", "")) == typ


func _to_local(ctrl: Control, screen: Vector2) -> Vector2:
	return ctrl.get_global_transform_with_canvas().affine_inverse() * screen


func _cell_of(local: Vector2) -> Vector2i:
	var cell := _cell_px()
	return Vector2i(int(floor(local.x / cell)), int(floor(local.y / cell)))


func _row_at(local: Vector2) -> int:
	## get_item_rect is in content space; mouse local is viewport space — add scroll.
	var scroll_y := 0.0
	var bar := _list.get_v_scroll_bar()
	if bar != null:
		scroll_y = bar.value
	var content_pt := Vector2(local.x, local.y + scroll_y)
	for i in _list.item_count:
		if _list.get_item_rect(i).has_point(content_pt):
			return i
	return -1


func try_place() -> void:
	if _dlg_open or _sku_pick_i >= 0:
		return
	if _hold_type == "":
		_pickup_at_cursor()
		return
	var from_map := _hold_from_map
	var def := _hold_default_sku
	var pair_id := ""
	var keep_hold_for_pair := false
	if state.is_portal_type(_hold_type):
		if _hold_pair_id == "":
			pair_id = state.alloc_portal_pair_id()
			## After first end, keep holding if another unplaced portal remains for the pair.
			keep_hold_for_pair = true
		else:
			pair_id = _hold_pair_id
	_msg = state.place_item(_hold_type, _cursor.x, _cursor.y, _hold_rot, def, pair_id)
	if _msg == "":
		SfxBus.play("sfx_ui_place")
		if keep_hold_for_pair and state.unplaced(_hold_type) > 0:
			_hold_pair_id = pair_id
			_hold_from_map = false
			_hold_origin = Vector2i.ZERO
			_layout_focus = "map"
			_msg = Loc.t("prep.msg.portal_pair_next")
		else:
			if keep_hold_for_pair and state.unplaced(_hold_type) <= 0:
				## Odd leftover end — leave as orphan (clear pair_id on the lonely end).
				_orphan_last_portal_pair(pair_id)
			_clear_hold()
			_layout_focus = "map"
			_msg = Loc.t("prep.msg.moved") if from_map else Loc.t("prep.msg.placed")
	_refresh()


func _orphan_last_portal_pair(pair_id: String) -> void:
	if pair_id == "" or state == null:
		return
	var n := 0
	var last_i := -1
	for i in state.placed.size():
		var it: Dictionary = state.placed[i]
		if state.is_portal_type(String(it.get("type", ""))) and String(it.get("pair_id", "")) == pair_id:
			n += 1
			last_i = i
	if n == 1 and last_i >= 0:
		state.placed[last_i].erase("pair_id")


func _begin_hold_from_list(type: String) -> void:
	_hold_type = type
	_hold_rot = 2 if type.begins_with("shelf_") else 0
	_hold_from_map = false
	_hold_origin = Vector2i.ZERO
	_hold_default_sku = ""
	_hold_pair_id = ""
	_layout_focus = "map"
	_on_size_btns = false
	_msg = ""
	_refresh()


func _pickup_at_cursor() -> void:
	var hit := state.item_at(_cursor.x, _cursor.y)
	if hit < 0:
		_msg = Loc.t("prep.msg.cursor_empty")
		_refresh()
		return
	var it: Dictionary = state.placed[hit]
	_hold_type = String(it["type"])
	_hold_rot = int(it["rot"])
	_hold_from_map = true
	_hold_origin = Vector2i(int(it["x"]), int(it["y"]))
	_hold_default_sku = String(it.get("default_sku", "")) if state.is_restock_type(_hold_type) else ""
	_cursor = _hold_origin
	state.remove_at(hit)
	SfxBus.play("sfx_ui_pickup_item")
	_layout_focus = "map"
	_msg = ""
	_refresh()


func _cancel_hold() -> void:
	if _hold_type == "":
		return
	## Mid portal pair: pull back the first end already on the map.
	if _hold_pair_id != "" and state.is_portal_type(_hold_type):
		state.remove_portals_with_pair_id(_hold_pair_id)
		_clear_hold()
		_layout_focus = "map"
		_msg = Loc.t("prep.msg.portal_pair_cancel")
		_refresh()
		return
	if _hold_from_map:
		var err := state.place_item(_hold_type, _hold_origin.x, _hold_origin.y, _hold_rot, _hold_default_sku)
		if err != "":
			## Origin should be free; if not, still drop the hold so the item is not lost from stock counts.
			_msg = err
		else:
			_msg = Loc.t("prep.msg.put_back")
			SfxBus.play("sfx_ui_place")
		_clear_hold()
		_layout_focus = "map"
	else:
		_clear_hold()
		_layout_focus = "list"
		_msg = ""
	_refresh()


## Drop a map-lifted hold back into unplaced stock (pad long-cancel; mouse tap/drag-off).
func _discard_hold() -> void:
	if _hold_type == "":
		return
	if _hold_pair_id != "" and state.is_portal_type(_hold_type):
		state.remove_portals_with_pair_id(_hold_pair_id)
	_msg = Loc.t("prep.msg.picked_up")
	SfxBus.play("sfx_ui_pickup_item")
	_clear_hold()
	_layout_focus = "map"
	_refresh()


func _clear_hold() -> void:
	_hold_type = ""
	_hold_rot = 0
	_hold_from_map = false
	_hold_origin = Vector2i.ZERO
	_hold_default_sku = ""
	_hold_pair_id = ""
	_layout_cancel_held = false
	_layout_cancel_time = 0.0
	_layout_cancel_long = false


func _set_host_skin(skin_id: String) -> void:
	var sid := SkinCatalog.normalize(skin_id)
	var unlocked := SkinCatalog.is_unlocked(sid, state.unlocked_skins)
	if state.has_method("is_skin_unlocked"):
		unlocked = bool(state.is_skin_unlocked(sid))
	if not unlocked:
		_popup_info(Loc.t("prep.locked_title"), Loc.t("prep.look.locked_skin"))
		return
	state.skin_id = sid
	var save_err := state.save_to_disk()
	if save_err != "":
		push_warning("look skin save failed: %s" % save_err)
	_msg = Loc.t("prep.look.equipped", [SkinCatalog.display_name(sid)])
	_refresh()


func _cycle_look_tint() -> void:
	state.tint = (int(state.tint) + 1) % CharacterSheet.TINT_COUNT
	var save_err := state.save_to_disk()
	if save_err != "":
		push_warning("look tint save failed: %s" % save_err)
	_msg = Loc.t("prep.look.tint_set", [int(state.tint)])
	_refresh()


func _ensure_look_preview() -> void:
	if _look_preview_root != null and is_instance_valid(_look_preview_root):
		return
	_look_preview_root = Node2D.new()
	_look_preview_root.name = "LookPreview"
	_look_preview_root.z_index = 5
	add_child(_look_preview_root)
	_look_preview_spr = null
	_look_preview_id = ""
	_place_look_preview()


func _look_preview_pane_rect() -> Rect2:
	var left := PrepWidgets.MARGIN + PrepWidgets.LOOK_LIST_W
	var right := PrepWidgets.MARGIN + PrepWidgets.CONTENT_W
	var top := PrepWidgets.CONTENT_TOP
	var bottom := PrepWidgets.CONTENT_BOTTOM
	return Rect2(Vector2(left, top), Vector2(right - left, bottom - top))


func _place_look_preview() -> void:
	if _look_preview_root == null or not is_instance_valid(_look_preview_root):
		return
	var pane := _look_preview_pane_rect()
	var center := pane.get_center()
	if _look_preview_spr == null or not is_instance_valid(_look_preview_spr):
		_look_preview_root.position = center
		return
	## Same visual origin math as prep_layout_probe._look_rect.
	var frames: SpriteFrames = _look_preview_spr.sprite_frames
	var tex: Texture2D = null
	if frames != null and frames.has_animation(_look_preview_spr.animation):
		tex = frames.get_frame_texture(_look_preview_spr.animation, _look_preview_spr.frame)
	var local_origin := _look_preview_spr.position + _look_preview_spr.offset
	var size := Vector2(120, 160)
	if tex != null:
		size = Vector2(tex.get_size()) * _look_preview_spr.scale
	_look_preview_root.position = center - (local_origin + size * 0.5)


func _reset_look_stick() -> void:
	_look_stick_armed = true
	_look_stick_hold = 0.0
	_look_stick_repeats = 0


func _tick_look_preview_stick(delta: float) -> void:
	if _page != "look" or _dlg_open:
		_reset_look_stick()
		return
	var rs := Controls.right_stick_vector()
	## Horizontal bias only — vertical right-stick does not turn the preview.
	if absf(rs.x) < _STICK_DEAD or absf(rs.x) <= absf(rs.y):
		_reset_look_stick()
		return
	var step := 1 if rs.x > 0.0 else -1
	if _look_stick_armed:
		_look_stick_armed = false
		_look_stick_hold = 0.0
		_look_stick_repeats = 0
		_cycle_look_preview_facing(step)
		return
	_look_stick_hold += delta
	var need := _STICK_REPEAT_FIRST if _look_stick_repeats == 0 else _STICK_REPEAT
	if _look_stick_hold >= need:
		_look_stick_hold = 0.0
		_look_stick_repeats += 1
		_cycle_look_preview_facing(step)


func _cycle_look_preview_facing(step: int = 1) -> void:
	if _page != "look":
		return
	var n := maxi(Vox.facing_count(), 1)
	_look_preview_facing_k = posmod(_look_preview_facing_k + step, n)
	_apply_look_preview_facing()
	SfxBus.play("sfx_ui_rotate")


func _apply_look_preview_facing() -> void:
	if _look_preview_spr == null or not is_instance_valid(_look_preview_spr):
		return
	if _look_preview_id == "":
		return
	var face := Vox.facing_from_k(_look_preview_facing_k)
	Vox.play_anim(_look_preview_spr, _look_preview_id, "idle", face)
	_place_look_preview()


func _ensure_fish_gallery() -> void:
	if _fish_gallery_root != null and is_instance_valid(_fish_gallery_root):
		return
	_fish_gallery_root = Node2D.new()
	_fish_gallery_root.name = "FishTankGallery"
	## Near-fullscreen under title; action list sits below (see PrepPages layout).
	_fish_gallery_root.position = Vector2(80, 88)
	_fish_gallery_root.z_index = 5
	_fish_gallery_root.scale = Vector2.ONE
	add_child(_fish_gallery_root)
	_fish_gallery_art = FishTankGalleryArt.new()
	_fish_gallery_root.add_child(_fish_gallery_art)


func _show_fish_gallery() -> void:
	_ensure_fish_gallery()
	if _fish_gallery_art != null and _fish_gallery_art.has_method("setup_from_state"):
		_fish_gallery_art.call("setup_from_state", state)
	if _fish_gallery_root != null:
		_fish_gallery_root.visible = true


func _clear_fish_gallery() -> void:
	if _fish_gallery_root != null and is_instance_valid(_fish_gallery_root):
		_fish_gallery_root.queue_free()
	_fish_gallery_root = null
	_fish_gallery_art = null


func _clear_look_preview() -> void:
	if _look_preview_root != null and is_instance_valid(_look_preview_root):
		_look_preview_root.queue_free()
	_look_preview_root = null
	_look_preview_spr = null
	_look_preview_id = ""
	_look_preview_facing_k = 0
	_reset_look_stick()


func _refresh_look_preview_from_index() -> void:
	if _page != "look":
		return
	var focus_id := String(state.appearance_skin_id()) if state.has_method("appearance_skin_id") else String(state.skin_id)
	if _index >= 0 and _index < _rows.size():
		var row: Dictionary = _rows[_index]
		if String(row.get("action", "")) == "set_skin":
			focus_id = String(row.get("arg", focus_id))
	_refresh_look_preview(focus_id)


func _refresh_look_preview(skin_id: String) -> void:
	_ensure_look_preview()
	var sid := SkinCatalog.normalize(skin_id)
	if not SkinCatalog.is_unlocked(sid, state.unlocked_skins):
		sid = SkinCatalog.DEFAULT_SKIN
	var tint_col := CharacterSheet.tint_color(int(state.tint))
	if _look_preview_spr != null and is_instance_valid(_look_preview_spr) and _look_preview_id == sid:
		_look_preview_spr.modulate = tint_col
		_place_look_preview()
		return
	if _look_preview_spr != null and is_instance_valid(_look_preview_spr):
		_look_preview_spr.queue_free()
	_look_preview_spr = null
	_look_preview_id = sid
	if not Vox.has_anim(sid, "idle"):
		sid = SkinCatalog.DEFAULT_SKIN
		_look_preview_id = sid
	if not Vox.has_anim(sid, "idle"):
		_place_look_preview()
		return
	_look_preview_spr = Vox.animated(sid)
	## Target ~120×160 preview box so hi-res (display ~45×85) and legacy both read.
	Vox.fit(_look_preview_spr, Vector2(120, 160))
	_look_preview_spr.modulate = tint_col
	Vox.play_anim(_look_preview_spr, sid, "idle", Vox.facing_from_k(_look_preview_facing_k))
	_look_preview_root.add_child(_look_preview_spr)
	_place_look_preview()


func _clear_mouse_sku_arm() -> void:
	_layout_mouse_sku_armed = false
	_layout_mouse_sku_time = 0.0
	_layout_mouse_sku_hit = -1


func _try_begin_restock_sku_pick() -> bool:
	if _dlg_open or _hold_type != "" or _layout_focus != "map" or state == null:
		return false
	var hit := state.item_at(_cursor.x, _cursor.y)
	if hit < 0:
		return false
	var it: Dictionary = state.placed[hit]
	var typ := String(it.get("type", ""))
	if not state.is_restock_type(typ):
		return false
	var cat := state.restock_category_of_type(typ)
	var list: Array[String] = state.sellable_of(cat)
	if list.is_empty():
		_msg = Loc.t("prep.msg.cat_locked")
		_refresh()
		return true
	_sku_pick_i = hit
	var cur := String(it.get("default_sku", ""))
	var idx := list.find(cur)
	_sku_pick_cursor = idx if idx >= 0 else 0
	_msg = ""
	_refresh()
	SfxBus.play("sfx_ui_confirm")
	return true


func _sku_pick_list() -> Array[String]:
	if _sku_pick_i < 0 or _sku_pick_i >= state.placed.size():
		return []
	var typ := String(state.placed[_sku_pick_i].get("type", ""))
	return state.sellable_of(state.restock_category_of_type(typ))


func _nudge_sku_pick(dir: int) -> void:
	var list := _sku_pick_list()
	if list.is_empty() or dir == 0:
		return
	_sku_pick_cursor = posmod(_sku_pick_cursor + (1 if dir > 0 else -1), list.size())
	SfxBus.play("sfx_ui_move")
	_refresh()


func _commit_sku_pick() -> void:
	var list := _sku_pick_list()
	if list.is_empty() or _sku_pick_i < 0:
		_cancel_sku_pick(false)
		_refresh()
		return
	var sku := list[clampi(_sku_pick_cursor, 0, list.size() - 1)]
	state.set_restock_default_sku(_sku_pick_i, sku)
	_sku_pick_i = -1
	_sku_pick_cursor = 0
	_msg = Loc.t("prep.layout.sku_set", [Tuning.sku_name(sku)])
	SfxBus.play("sfx_ui_confirm")
	_refresh()


func _cancel_sku_pick(play_sfx: bool) -> void:
	_sku_pick_i = -1
	_sku_pick_cursor = 0
	if play_sfx:
		_msg = ""
		_refresh()



func _cell_px() -> float:
	var side := maxi(state.grid_w, state.grid_h)
	return minf(32.0, 520.0 / float(side))
