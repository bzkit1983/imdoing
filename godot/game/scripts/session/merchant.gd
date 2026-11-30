extends RefCounted

const Items = preload("res://scripts/ops_items.gd")
const Loadout = preload("res://scripts/session/ops_loadout.gd")
const Tuning = preload("res://scripts/tuning.gd")
const Elite = preload("res://scripts/session/elite_clerk_catalog.gd")
const THEMES := ["origin", "theme_break", "theme_historic", "theme_ritual", "theme_fantasy", "theme_tech", "theme_climate", "theme_mirror"]
const STATS := {"invest": "int", "explore": "str", "trade": "agi"}
const BONUS_CHANCE := 30

var day := 0
var trips: Array[Dictionary] = []
var stock: Dictionary = {}
var delivered: Dictionary = {}


static func unlocked(state) -> bool:
	var slot := String(state.story_slot)
	if slot.is_empty():
		return int(state.scenario) not in [5, state.SCENARIO_PROLOGUE] and not state.is_boss_test_scenario()
	return slot not in ["prologue", "chapter_01", "chapter_02"]


static func item_name(id: String) -> String:
	return Loc.t("merchant.item." + id)


static func is_specialty(id: String) -> bool:
	return id.get_slice(".", 0) in THEMES and id.get_slice_count(".") == 2 and id.get_slice(".", 1) in ["common", "rare"]


static func regular_stats(role: String) -> Dictionary:
	if role == "cleaner":
		return {"str": 10, "agi": 10, "int": 10}
	return {"str": 12 if role == "security" else 8, "agi": 12 if role == "restock" else 8, "int": 12 if role == "cashier" else 8}


static func ensure_ids(rows: Array) -> void:
	for row in rows:
		if String(row.get("merchant_id", "")).is_empty():
			row["merchant_id"] = Crypto.new().generate_random_bytes(16).hex_encode()


static func trip_limit(shop_scale: int) -> int:
	return clampi(shop_scale - 1, 1, 5)


func away(kind: String, id: String) -> bool:
	for trip in trips:
		if not trip_ready(trip) and trip["kind"] == kind and trip["id"] == id:
			return true
	return false


func trip_ready(trip: Dictionary) -> bool:
	return day >= int(trip["ready"])


static func worker_name(state, trip: Dictionary) -> String:
	if trip["kind"] == "elite":
		return Elite.display_name(String(trip["id"]))
	if trip.has("clerk_number") and trip.has("clerk_role"):
		return Loc.t("merchant.clerk", [int(trip["clerk_number"]), Loc.t("prep.role." + String(trip["clerk_role"]))])
	# Legacy trips have the clerk ID but no saved roster label.
	var rosters: Array = [state.clerks, state.origin_store.get("clerks", [])]
	for store in state.theme_stores.values():
		rosters.append(store.get("clerks", []))
	for roster in rosters:
		for i in roster.size():
			var clerk: Dictionary = roster[i]
			if clerk.get("merchant_id") == trip["id"]:
				return Loc.t("merchant.clerk", [i + 1, Loc.t("prep.role." + String(clerk["role"]))])
	return Loc.t("merchant.unnamed_clerk")


func eligible(state) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	ensure_ids(state.clerks)
	for i in state.clerks.size():
		var row: Dictionary = state.clerks[i]
		var posted := false
		for ref in state.branch_posts.values():
			if ref is Dictionary and ref.get("kind") == "clerk" and int(ref.get("id", -1)) == i:
				posted = true
		if not posted and not away("clerk", String(row["merchant_id"])):
			var role := String(row["role"])
			out.append({"kind": "clerk", "id": row["merchant_id"], "name": Loc.t("merchant.clerk", [i + 1, Loc.t("prep.role." + role)]), "stats": regular_stats(role), "clerk_number": i + 1, "clerk_role": role})
	for row in state.elite_clerks:
		if row.get("assignment") == null and not away("elite", String(row["id"])):
			var id := String(row["id"])
			out.append({"kind": "elite", "id": id, "name": Elite.display_name(id), "stats": state.elite_stats(id)})
	return out


static func chance(route: String, stat: int) -> int:
	var bonus := maxi(0, stat - 8)
	return mini(75, 45 + 2 * bonus) if route == "invest" else mini(20, 5 + bonus)


static func tradable(state, sku: String) -> bool:
	return sku in Tuning.SELLABLE_SKUS and state.developed.has(sku) and not Tuning.is_craft_only(sku) and state.is_for_sale(sku)


static func roll(state, route: String, theme: String, stat: int, principal: int, rng: RandomNumberGenerator) -> Dictionary:
	var hit := rng.randi_range(1, 100) <= chance(route, stat)
	var bonus_hit := rng.randi_range(1, 100) <= BONUS_CHANCE
	var result := {}
	match route:
		"invest":
			result["cash"] = principal * (125 if hit else 80) / 100
		"explore":
			result["tool"] = Items.COMFORT_BOMB if hit else Items.CLEAN_BOMB
		"trade":
			var pool: Array[String] = []
			for sku in Tuning.SELLABLE_SKUS:
				if tradable(state, sku):
					pool.append(sku)
			result["sku"] = "can" if pool.is_empty() else pool[rng.randi_range(0, pool.size() - 1)]
			result["qty"] = 3 if hit else 2
	if route != "invest":
		result["item"] = theme + (".rare" if hit else ".common")
	if bonus_hit:
		var pool := Items.IDS
		result["bonus"] = pool[rng.randi_range(0, pool.size() - 1)]
	return result


func dispatch(state, worker: Dictionary, route: String, theme: String, principal: int) -> String:
	if SessionService.is_networked() or not unlocked(state) or trips.size() >= trip_limit(int(state.shop_scale)) or route not in STATS or theme not in THEMES:
		return Loc.t("merchant.unavailable")
	if route == "invest":
		if principal < 100 or principal > 1000 or principal % 100 != 0 or principal > state.money:
			return Loc.t("err.funds")
	else:
		principal = 0
	for candidate in eligible(state):
		if candidate["id"] != worker.get("id") or candidate["kind"] != worker.get("kind"):
			continue
		var rng := RandomNumberGenerator.new()
		var trip := {"trip_id": Crypto.new().generate_random_bytes(16).hex_encode(), "id": candidate["id"], "kind": candidate["kind"], "route": route, "theme": theme, "ready": day + 1, "principal": principal,
			"result": roll(state, route, theme, int(candidate["stats"][STATS[route]]), principal, rng)}
		if candidate["kind"] == "clerk":
			trip["clerk_number"] = candidate["clerk_number"]
			trip["clerk_role"] = candidate["clerk_role"]
		trips.append(trip)
		state.money -= principal
		var err: String = state.save_to_disk()
		if not err.is_empty():
			state.money += principal
			trips.pop_back()
		return err
	return Loc.t("merchant.unavailable")


func claim(state, trip_id: String) -> Dictionary:
	if not SessionService.is_networked():
		for i in trips.size():
			if trips[i]["trip_id"] == trip_id and trip_ready(trips[i]):
				return _claim_at(state, i)
	return {"error": Loc.t("merchant.unavailable")}


func _claim_at(state, index: int) -> Dictionary:
	var trip: Dictionary = trips.pop_at(index)
	var previous_stock := stock.duplicate()
	var warehouse: Dictionary = state.stock.duplicate()
	var tools: Dictionary = state.ops_item_stock.duplicate()
	var cash := int(state.money)
	var result: Dictionary = trip["result"].duplicate()
	result["principal"] = trip["principal"]
	state.money += int(result.get("cash", 0))
	if result.has("item"):
		var item: String = result["item"]
		stock[item] = int(stock.get(item, 0)) + 1
	if result.has("sku"):
		var sku: String = result["sku"]
		state.stock[sku] = int(state.stock.get(sku, 0)) + int(result["qty"])
	for key in ["tool", "bonus"]:
		if result.has(key):
			Loadout.grant(state.ops_item_stock, result[key], 1)
	var err: String = state.save_to_disk()
	if not err.is_empty():
		trips.insert(index, trip)
		stock = previous_stock
		state.stock = warehouse
		state.ops_item_stock = tools
		state.money = cash
		return {"error": err}
	state.warehouse_changed.emit()
	return result


func deliver(state, id: String) -> String:
	if not is_specialty(id) or not unlocked(state):
		return Loc.t("merchant.unavailable")
	var rare := id.ends_with(".rare")
	var qty := 1 if rare else 2
	var price := 300 if rare else 150
	var owned := int(stock.get(id, 0))
	if owned < qty or delivered.has(id):
		return Loc.t("merchant.unavailable")
	stock[id] = owned - qty
	state.money += price
	delivered[id] = true
	var err: String = state.save_to_disk()
	if not err.is_empty():
		stock[id] = owned
		state.money -= price
		delivered.erase(id)
	return err


func to_save() -> Dictionary:
	return {"day": day, "trips": trips.duplicate(true), "stock": stock.duplicate(), "delivered": delivered.duplicate()}


func load_save(data: Variant) -> void:
	day = 0
	trips.clear()
	stock = {}
	delivered = {}
	if not data is Dictionary:
		return
	day = maxi(0, int(data.get("day", 0)))
	var saved_trips = data.get("trips")
	var seen := {}
	if saved_trips is Array:
		for saved_trip in saved_trips:
			if not _valid_trip(saved_trip):
				continue
			var id := String(saved_trip.get("trip_id", ""))
			if not id.is_empty() and not seen.has(id):
				trips.append(saved_trip.duplicate(true))
				seen[id] = true
	elif not data.has("trips") and _valid_trip(data.get("trip")):
		var legacy: Dictionary = data["trip"].duplicate(true)
		legacy["trip_id"] = "legacy"
		trips.append(legacy)
	var saved_stock = data.get("stock")
	var saved_delivered = data.get("delivered")
	for theme in THEMES:
		for rarity in ["common", "rare"]:
			var id: String = theme + "." + rarity
			if saved_stock is Dictionary and int(saved_stock.get(id, 0)) > 0:
				stock[id] = int(saved_stock[id])
			if saved_delivered is Dictionary and saved_delivered.get(id) == true:
				delivered[id] = true


static func _valid_trip(trip: Variant) -> bool:
	return trip is Dictionary and trip.get("route") in STATS and trip.get("theme") in THEMES and trip.get("kind") in ["clerk", "elite"] and trip.get("id") is String and trip.get("result") is Dictionary and trip.has("ready") and trip.has("principal")


static func material_name(id: String) -> String:
	return item_name(id) if is_specialty(id) else Tuning.sku_name(id)


static func is_specialty_batch(batch: Dictionary) -> bool:
	var inputs: Array = batch["inputs"]
	return inputs.size() == 2 and inputs[0] == batch["result"] and is_specialty(String(inputs[1])) and int(batch.get("merchant_ready", 0)) > 0 and int(batch.get("qty", 0)) == (5 if String(inputs[1]).ends_with(".rare") else 3)


func start_cultivation(state, inputs: Array[String]) -> String:
	if not state.cultivation.is_empty() or inputs.size() != 2 or not unlocked(state):
		return Loc.t("merchant.recipe")
	var id := inputs[0] if is_specialty(inputs[0]) else inputs[1]
	var sku := inputs[1] if id == inputs[0] else inputs[0]
	var owned := int(stock.get(id, 0))
	var pieces := int(state.stock.get(sku, 0))
	if not is_specialty(id) or not tradable(state, sku):
		return Loc.t("merchant.recipe")
	if owned < 1 or pieces < 1:
		return Loc.t("prep.cultivate.stock_short")
	stock[id] = owned - 1
	state.stock[sku] = pieces - 1
	state.cultivation = {"inputs": [sku, id], "result": sku, "merchant_ready": day + 4, "qty": 5 if id.ends_with(".rare") else 3}
	var err: String = state.save_to_disk()
	if not err.is_empty():
		stock[id] = owned
		state.stock[sku] = pieces
		state.cultivation = {}
		return err
	state.warehouse_changed.emit()
	return ""
