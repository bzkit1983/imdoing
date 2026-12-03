extends RefCounted
## Saved stock and the host's uncommitted selection for the next day.

const Items = preload("res://scripts/ops_items.gd")
const OVERTIME := "overtime_soda"
const NO_ELITE := "no_elite_soda"
const CLEAN := "clean_soda"
const BLACK_FRIDAY := "black_friday_soda"
const Season = preload("res://scripts/session/season_cards.gd")
const SODAS := [OVERTIME, NO_ELITE, CLEAN, BLACK_FRIDAY] + Season.IDS

var bag: Array[String] = []
var sodas: Dictionary = {}


static func catalog_ids() -> Array:
	return Items.IDS + SODAS


static func known(id: String) -> bool:
	return Items.is_known(id) or id in SODAS


static func read_stock(raw: Variant) -> Dictionary:
	var stock := {}
	if raw is Dictionary:
		for id in raw:
			var qty: Variant = raw[id]
			if known(String(id)) and _positive_quantity(qty):
				stock[String(id)] = int(qty)
	return stock


static func _positive_quantity(qty: Variant) -> bool:
	## Save JSON may decode an integer as a float.
	return (qty is int and qty > 0) or (
		qty is float and is_finite(qty) and qty > 0 and qty < float(9223372036854775807)
		and floorf(qty) == qty
	)


static func grant(stock: Dictionary, id: String, qty: Variant) -> void:
	if known(id) and _positive_quantity(qty):
		var current := int(stock.get(id, 0))
		if int(qty) <= 9223372036854775807 - current:
			stock[id] = current + int(qty)


func clear() -> void:
	bag.clear()
	sodas.clear()


func selected(id: String) -> int:
	if id in SODAS:
		return int(bool(sodas.get(id, false)))
	return int(bag.has(id))


func can_toggle(id: String, stock: Dictionary) -> bool:
	return known(id) and (
		selected(id) == 1
		or (int(stock.get(id, 0)) > 0 and (id in SODAS or bag.size() < Items.unlocked_count()))
	)


func toggle(id: String, stock: Dictionary) -> void:
	if not can_toggle(id, stock):
		return
	if id in SODAS:
		if sodas.has(id):
			sodas.erase(id)
		else:
			if Season.GOODS.has(id):
				for season_id in Season.GOODS:
					sodas.erase(season_id)
			sodas[id] = true
	elif bag.has(id):
		bag.erase(id)
	else:
		bag.append(id)


func snapshot() -> Dictionary:
	return {"bags": {} if bag.is_empty() else {0: bag.duplicate()}, "sodas": sodas.duplicate()}


func commit(state, allow_loadout: bool, allow_no_elite: bool) -> String:
	if not allow_loadout and (not bag.is_empty() or not sodas.is_empty()):
		return Loc.t("prep.ops_loadout.unavailable")
	if not allow_no_elite and sodas.has(NO_ELITE):
		return Loc.t("prep.ops_loadout.no_elite_unavailable")
	var seasonal_count := 0
	for id in Season.IDS:
		seasonal_count += selected(id)
	if seasonal_count > 1:
		return Loc.t("prep.ops_loadout.one_season")
	var stock: Dictionary = state.ops_item_stock.duplicate()
	for id in catalog_ids():
		var qty := selected(id)
		if qty == 0:
			continue
		if qty > int(stock.get(id, 0)):
			return Loc.t("prep.ops_loadout.stock_changed")
		stock[id] -= qty
		if stock[id] == 0:
			stock.erase(id)
	var previous_money: int = state.money
	var error: String = state.begin_day()
	if not error.is_empty():
		return error
	var previous_stock: Dictionary = state.ops_item_stock
	state.ops_item_stock = stock
	error = state.save_to_disk()
	if not error.is_empty():
		state.money = previous_money
		state.ops_item_stock = previous_stock
		return Loc.t("prep.ops_loadout.save_failed")
	return ""
