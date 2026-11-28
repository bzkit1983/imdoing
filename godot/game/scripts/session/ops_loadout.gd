extends RefCounted
## Saved stock and the host's uncommitted selection for the next day.

const Items = preload("res://scripts/ops_items.gd")
const OVERTIME := "overtime_soda"
const NO_ELITE := "no_elite_soda"
const SODAS := [OVERTIME, NO_ELITE]

var bags: Dictionary = {}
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
	bags.clear()
	sodas.clear()


func keep_seats(seats: Array) -> void:
	for seat in bags.keys():
		if seat not in seats:
			bags.erase(seat)


func selected(id: String) -> int:
	if id in SODAS:
		return int(bool(sodas.get(id, false)))
	var count := 0
	for bag in bags.values():
		count += bag.count(id)
	return count


func change(id: String, seat: int, delta: int, stock: Dictionary) -> void:
	if not known(id):
		return
	if delta > 0 and selected(id) >= int(stock.get(id, 0)):
		return
	if id in SODAS:
		if delta > 0:
			sodas[id] = true
		else:
			sodas.erase(id)
		return
	var bag: Array = bags.get(seat, [])
	if delta > 0 and bag.size() < Items.unlocked_count():
		bag.append(id)
	elif delta < 0:
		bag.erase(id)
	if bag.is_empty():
		bags.erase(seat)
	else:
		bags[seat] = bag


func snapshot() -> Dictionary:
	return {"bags": bags.duplicate(true), "sodas": sodas.duplicate()}


func commit(state, allow_loadout: bool, allow_no_elite: bool) -> String:
	if not allow_loadout and (not bags.is_empty() or not sodas.is_empty()):
		return Loc.t("prep.ops_loadout.unavailable")
	if not allow_no_elite and sodas.has(NO_ELITE):
		return Loc.t("prep.ops_loadout.no_elite_unavailable")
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
