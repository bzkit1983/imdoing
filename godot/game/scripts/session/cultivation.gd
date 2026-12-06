extends RefCounted

const Merchant = preload("res://scripts/session/merchant.gd")
const Loadout = preload("res://scripts/session/ops_loadout.gd")
const Season = preload("res://scripts/session/season_cards.gd")
const Tuning = preload("res://scripts/tuning.gd")

const CONSUMABLE_ODDS := [3000, 3667, 4333, 5000]
const REGION_REWARDS := {
	"origin": ["comfort_bomb", "overtime_soda", Season.SUMMER],
	"theme_break": ["villain_bomb", "no_elite_soda", Season.AUTUMN],
	"theme_historic": ["overtime_soda", "comfort_bomb", Season.AUTUMN],
	"theme_ritual": ["no_elite_soda", "villain_bomb", Season.WINTER],
	"theme_fantasy": ["comfort_bomb", Loadout.BLACK_FRIDAY, Season.SPRING],
	"theme_tech": ["clean_soda", "clean_bomb", Season.DESSERT],
	"theme_climate": ["clean_bomb", "clean_soda", Season.WINTER],
	"theme_mirror": [Loadout.BLACK_FRIDAY, "overtime_soda", Season.SUMMER],
}


static func start(state, inputs: Array[String]) -> String:
	if not state.cultivation.is_empty() or inputs.size() not in [1, 2, 3]:
		return Loc.t("prep.cultivate.unavailable")
	var required := {}
	var specialties: Array[String] = []
	var goods: Array[String] = []
	for id in inputs:
		required[id] = int(required.get(id, 0)) + 1
		if Merchant.is_specialty(id):
			specialties.append(id)
		elif id in Tuning.SELLABLE_SKUS and not Tuning.is_craft_only(id) and state.developed.has(id):
			goods.append(id)
		else:
			return Loc.t("prep.cultivate.stock_short")
		if int(_inventory(state, id).get(id, 0)) < int(required[id]):
			return Loc.t("prep.cultivate.stock_short")
	if specialties.size() == 1 and goods.size() == 1 and Merchant.unlocked(state) and Merchant.tradable(state, goods[0]):
		return state.merchant.start_cultivation(state, inputs)
	state.cultivation = {
		"inputs": inputs.duplicate(),
		"result": _pick_result(state, specialties, goods),
		"ready_day": state.day_index + state.CULTIVATION_WAIT[inputs.size()],
	}
	_adjust_inputs(state, required, -1)
	var err: String = state.save_to_disk()
	if err != "":
		_adjust_inputs(state, required, 1)
		state.cultivation.clear()
		return err
	state.warehouse_changed.emit()
	return ""


static func _inventory(state, id: String) -> Dictionary:
	return state.merchant.stock if Merchant.is_specialty(id) else state.stock


static func _adjust_inputs(state, required: Dictionary, direction: int) -> void:
	for id in required:
		var inventory := _inventory(state, id)
		inventory[id] = int(inventory[id]) + direction * int(required[id])


static func _pick_result(state, specialties: Array[String], goods: Array[String]) -> String:
	if specialties.size() == 3:
		var rare_count := specialties.filter(func(id: String): return id.ends_with(".rare")).size()
		if randi_range(1, 10000) <= CONSUMABLE_ODDS[rare_count]:
			var specialty: String = specialties.pick_random()
			return _pick_consumable(specialty.get_slice(".", 0))
	if goods.is_empty():
		return specialties.pick_random()
	goods.sort()
	var choices: Array = state.CULTIVATION_RECIPES.get(",".join(goods), goods)
	return choices.pick_random()


static func _pick_consumable(region: String) -> String:
	var featured: Array = REGION_REWARDS[region]
	var roll := randi_range(1, 100)
	if roll <= 50:
		return featured[0]
	if roll <= 65:
		return featured[1]
	if roll <= 77:
		return featured[2]
	if roll <= 85:
		var other_cards := Season.IDS.filter(func(id): return id != featured[2])
		return other_cards.pick_random()
	var other_items := Loadout.catalog_ids().filter(func(id): return id not in featured and id not in Season.IDS)
	return other_items.pick_random()


static func harvest_special(state, batch: Dictionary) -> Dictionary:
	var id := String(batch["result"])
	var consumable := Loadout.known(id)
	var inventory: Dictionary = state.ops_item_stock if consumable else state.merchant.stock
	var previous := int(inventory.get(id, 0))
	inventory[id] = previous + 1
	state.cultivation = {}
	var err: String = state.save_to_disk()
	if err != "":
		if previous > 0:
			inventory[id] = previous
		else:
			inventory.erase(id)
		state.cultivation = batch
		return {"error": err}
	state.warehouse_changed.emit()
	var name := Loc.t("ops_item.%s.name" % id) if consumable else Merchant.item_name(id)
	return {"message": Loc.t("merchant.received", [name, 1])}
