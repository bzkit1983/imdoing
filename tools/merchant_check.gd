extends Node

const Merchant = preload("res://scripts/session/merchant.gd")
const Items = preload("res://scripts/ops_items.gd")
const DaySettle = preload("res://scripts/host/day_settle.gd")
const ThemeStores = preload("res://scripts/session/theme_store_snapshot.gd")

class TestState extends "res://scripts/game_state.gd":
	var fail_write := false
	var saved := ""

	func load_from_disk() -> String:
		return "no test save"

	func save_to_disk() -> String:
		if fail_write:
			return "test write failure"
		saved = JSON.stringify(to_dict())
		return ""

class PrepHost extends Node:
	var state: TestState

var failures := 0


func check(condition: bool, label: String) -> void:
	if not condition:
		printerr("FAIL: ", label)
		failures += 1


func _ready() -> void:
	var state := TestState.new()
	state.apply_scenario(2)
	state.money = 2000
	state.clerks.assign([{"role": "security", "register": 0}, {"role": "restock", "register": 0}])
	var merchant := state.merchant
	check(Merchant.chance("invest", 5) == 45 and Merchant.chance("invest", 60) == 75, "investment bounds")
	check(Merchant.chance("explore", 5) == 5 and Merchant.chance("trade", 60) == 20, "rarity bounds")
	state.story_slot = "chapter_02"
	check(not Merchant.unlocked(state), "story gates dispatch until after the break")
	state.story_slot = "theme_select"
	check(Merchant.unlocked(state), "all destinations unlock after the break")
	state.story_slot = ""
	check_rolls(state)
	check_prep(state)
	var worker := merchant.eligible(state)[1]
	state.branch_posts["restock"] = {"kind": "clerk", "id": 1}
	check(merchant.dispatch(state, worker, "invest", "origin", 100) != "", "posted clerk cannot depart")
	state.branch_posts["restock"] = null
	check(merchant.dispatch(state, worker, "invest", "origin", 101) != "", "invalid stake")
	state.fail_write = true
	check(merchant.dispatch(state, worker, "invest", "origin", 100) != "" and state.money == 2000 and merchant.trip.is_empty(), "dispatch rollback")
	state.fail_write = false
	check(merchant.dispatch(state, worker, "invest", "origin", 100) == "" and state.money == 1900, "stake charged")
	check(merchant.away("clerk", worker["id"]), "away on departure")
	check(merchant.claim(state).has("error"), "cannot claim before closeout")
	state.fire(0)
	check(state.clerks[0]["merchant_id"] == worker["id"], "roster changes preserve identity")
	state.fire(0)
	check(state.clerks.size() == 1, "away clerk cannot be fired")
	check(state.assign_clerk_to_branch("origin", "restock", 0) != "", "away clerk cannot be posted")
	check(state.from_dict(JSON.parse_string(state.saved)) == "" and merchant.away("clerk", worker["id"]), "reload preserves trip and identity")
	state.theme_stores["theme_historic"] = ThemeStores.default_theme_store()
	check(ThemeStores.switch_active(state, "theme_historic") == "", "switch away during a trip")
	check(merchant.away("clerk", worker["id"]), "trip survives a shop switch")
	check(ThemeStores.switch_active(state, "origin") == "", "return to home store")
	check(state.clerks[1]["merchant_id"] == worker["id"], "snapshot preserves clerk identity")
	DaySettle.save_closeout(state, false)
	check(merchant.away("clerk", worker["id"]), "test closeout does not advance")
	state.fail_write = true
	check(DaySettle.save_closeout(state, true) != "" and merchant.away("clerk", worker["id"]), "closeout rollback")
	state.fail_write = false
	DaySettle.save_closeout(state, true)
	check(not merchant.away("clerk", worker["id"]), "clerk resumes duty before claim")
	merchant.trip["result"] = {"cash": 80, "tool": "clean_bomb", "bonus": "clean_bomb"}
	state.fail_write = true
	check(merchant.claim(state).has("error") and state.money == 1900 and state.ops_item_stock.is_empty(), "claim rollback")
	state.fail_write = false
	check(merchant.claim(state).get("cash") == 80 and state.ops_item_stock.get("clean_bomb") == 2, "duplicate rewards stack")
	check(merchant.claim(state).has("error") and state.money == 1980, "claim is one-shot")
	check(state.unlock_elite_clerk("alan") == "", "elite fixture")
	var elite := {"id": "alan", "kind": "elite"}
	check(merchant.dispatch(state, elite, "explore", "theme_mirror", 0) == "", "elite dispatch")
	check(state.on_duty_elite_clerks().is_empty(), "elite is off floor during trip")
	check(state.assign_elite_to_branch("alan", "origin", "cashier") != "", "away elite cannot be posted")
	DaySettle.save_closeout(state, true)
	check(state.on_duty_elite_clerks().size() == 1, "elite returns to prior duty")
	merchant.claim(state)
	check_specialties(state)
	state.stock["can"] = 1
	check(state.start_cultivation(["can"]) == "", "ordinary recipe still starts")
	check(state.from_dict(JSON.parse_string(state.saved)) == "", "ordinary recipe still loads")
	state.day_index += 2
	check(state.harvest_cultivation().get("qty") == 1, "ordinary recipe still yields one unit")
	if failures == 0:
		print("OK merchant trips")
	get_tree().quit(0 if failures == 0 else 1)


func check_rolls(state: TestState) -> void:
	var rng := RandomNumberGenerator.new()
	var expected := RandomNumberGenerator.new()
	var bonuses := {}
	var loss_bonus := false
	for route in Merchant.STATS:
		for theme in Merchant.THEMES:
			for seed_value in range(100):
				rng.seed = seed_value
				expected.seed = seed_value
				var hit := expected.randi_range(1, 100) <= Merchant.chance(route, 30)
				var got_bonus := expected.randi_range(1, 100) <= 30
				var result := Merchant.roll(state, route, theme, 30, 100, rng)
				check(result.has("bonus") == got_bonus, "independent 30% threshold")
				if result.has("bonus"):
					bonuses[result["bonus"]] = true
					check(result["bonus"] in Items.IDS, "bonus is a bomb")
				if route == "invest":
					check(result.get("cash") == (125 if hit else 80), "investment return")
					loss_bonus = loss_bonus or (not hit and got_bonus)
				else:
					check(result.get("item") == theme + (".rare" if hit else ".common"), "destination rarity")
	check(loss_bonus, "losing investments can receive a bomb")
	for id in Items.IDS:
		check(bonuses.has(id), "bonus pool includes " + String(id))


func check_specialties(state: TestState) -> void:
	var merchant := state.merchant
	merchant.stock["origin.common"] = 4
	merchant.stock["origin.rare"] = 1
	check(merchant.deliver(state, "origin.common") == "", "deliver common goods")
	check(merchant.deliver(state, "origin.common") != "", "delivery is one-shot")
	check(merchant.stock.get("origin.common") == 2, "delivery only consumes the requested quantity")
	for rarity in ["common", "rare"]:
		var before := int(state.stock.get("can", 0))
		if before == 0:
			before = 1
			state.stock["can"] = before
		check(state.start_cultivation(["can", "origin." + rarity]) == "", "start specialty batch")
		check(state.from_dict(JSON.parse_string(state.saved)) == "" and state.cultivation_remaining() == 4, "specialty batch survives reload")
		for i in range(4):
			DaySettle.save_closeout(state, true)
		var qty := 5 if rarity == "rare" else 3
		check(state.harvest_cultivation().get("qty") == qty and state.stock["can"] == before - 1 + qty, "specialty harvest quantity")


func check_prep(state: TestState) -> void:
	var host := PrepHost.new()
	host.state = state
	add_child(host)
	var prep = preload("res://scenes/prep_menu.tscn").instantiate()
	host.add_child(prep)
	prep.setup(host)
	prep._show_page("home")
	check(choose_prep_row(prep, "go", "merchant"), "home has a merchant entry")
	check(choose_prep_row(prep, "merchant_worker"), "merchant lists available staff")
	check(choose_prep_row(prep, "merchant_route", "invest"), "investment route navigation")
	check(choose_prep_row(prep, "merchant_theme", "theme_historic"), "destination navigation")
	var old_locale := Loc.get_locale()
	for locale in Loc.locales():
		Loc.set_locale(locale)
		prep._refresh()
		check(prep._info.text.contains("30%") and prep._info.text.contains("$100"), "localized preview " + locale)
		check(not prep._info.text.contains("merchant."), "preview resolves locale keys " + locale)
		var summary: String = prep._merchant.format_result({"cash": 80, "principal": 100, "bonus": "no_elite_soda"})
		check(summary.contains("-20") and summary.contains(Loc.t("ops_item.no_elite_soda.name")), "localized result " + locale)
	Loc.set_locale(old_locale)
	var back := InputEventJoypadButton.new()
	back.button_index = JOY_BUTTON_B
	back.pressed = true
	prep._unhandled_input(back)
	check(prep._page == "merchant_theme", "controller back returns to destination picker")
	var down := InputEventJoypadButton.new()
	down.button_index = JOY_BUTTON_DPAD_DOWN
	down.pressed = true
	var first: int = prep._index
	prep._unhandled_input(down)
	check(prep._index != first, "controller D-pad changes focus")
	var confirm := InputEventKey.new()
	confirm.physical_keycode = KEY_ENTER
	confirm.pressed = true
	prep._confirm_latch = false
	prep._unhandled_input(confirm)
	check(prep._page == "merchant_confirm", "keyboard confirms destination")
	prep._show_page("merchant_storage")
	state.merchant.stock["origin.common"] = 1
	prep._refresh()
	check(prep._rows[0]["label"] == Loc.t("prep.cultivate.stock", [Merchant.item_name("origin.common"), 1]), "inventory lists the held quantity")
	check(choose_prep_row(prep, "noop"), "inventory has a read-only specialty row")
	check(prep._page == "merchant_storage" and prep._cultivation_slots[0].is_empty(), "inventory stays open without preselecting cultivation")
	check(state.merchant.stock.get("origin.common") == 1, "selecting a specialty leaves inventory intact")
	state.merchant.stock.erase("origin.common")
	host.free()


func choose_prep_row(prep, action: String, arg: Variant = null) -> bool:
	for i in prep._rows.size():
		var row: Dictionary = prep._rows[i]
		if row["action"] == action and (arg == null or row["arg"] == arg):
			prep._index = i
			prep._open_focus = -1
			prep._confirm_latch = false
			prep._activate()
			return true
	return false
