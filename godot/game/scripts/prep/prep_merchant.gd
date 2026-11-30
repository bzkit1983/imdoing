extends RefCounted

const Merchant = preload("res://scripts/session/merchant.gd")
const Tuning = preload("res://scripts/tuning.gd")

var worker: Dictionary = {}
var route := ""
var theme := ""
var principal := 100


static func allowed(menu) -> bool:
	return not SessionService.is_networked() and not menu.tutorial_prep_restricts() and Merchant.unlocked(menu.state)


static func parent(page: String) -> String:
	match page:
		"merchant": return "home"
		"merchant_route", "merchant_storage", "merchant_tasks": return "merchant"
		"merchant_theme": return "merchant_route"
		"merchant_confirm": return "merchant_theme"
	return "merchant"


func fill(menu, page: String) -> void:
	var merchant = menu.state.merchant
	menu._title.text = Loc.t("merchant.title")
	menu._info.text = Loc.t("merchant.select")
	match page:
		"merchant":
			var limit := Merchant.trip_limit(int(menu.state.shop_scale))
			menu._info.text = Loc.t("merchant.slots", [merchant.trips.size(), limit])
			for trip in merchant.trips:
				var ready: bool = merchant.trip_ready(trip)
				var status := Loc.t("merchant.claim" if ready else "merchant.in_transit")
				var label := Loc.t("merchant.trip_row", [Merchant.worker_name(menu.state, trip), Loc.t("merchant." + String(trip["route"])), Loc.t("merchant.theme." + String(trip["theme"])), status])
				menu._add(label, "merchant_claim" if ready else "noop", trip["trip_id"])
			if merchant.trips.size() < limit:
				var available: Array[Dictionary] = merchant.eligible(menu.state)
				menu._info.text = menu._pair(menu._info.text, Loc.t("merchant.no_staff" if available.is_empty() else "merchant.select"))
				for row in available:
					menu._add(Loc.t("merchant.worker", [row["name"], row["stats"]["str"], row["stats"]["agi"], row["stats"]["int"]]), "merchant_worker", row)
			menu._add(Loc.t("merchant.storage"), "go", "merchant_storage")
			menu._add(Loc.t("merchant.tasks"), "go", "merchant_tasks")
		"merchant_route":
			menu._info.text = Loc.t("merchant.choose_route", [worker.get("name", "")])
			for id in Merchant.STATS:
				menu._add(Loc.t("merchant." + id), "merchant_route", id)
		"merchant_theme":
			menu._info.text = Loc.t("merchant.choose_theme")
			for id in Merchant.THEMES:
				menu._add(Loc.t("merchant.theme." + id), "merchant_theme", id)
		"merchant_confirm":
			var stat: String = Merchant.STATS[route]
			var chance := Merchant.chance(route, int(worker["stats"][stat]))
			var details := Loc.t("merchant.invest_preview", [chance, principal, principal / 4, principal / 5])
			if route != "invest":
				details = Loc.t("merchant.item_preview", [chance, Merchant.item_name(theme + ".common"), Merchant.item_name(theme + ".rare")])
				details = menu._pair(details, Loc.t("merchant.preview." + route, [Loc.t("ops_item.clean_bomb.name"), Loc.t("ops_item.comfort_bomb.name")] if route == "explore" else []))
			menu._info.text = menu._pair(Loc.t("merchant.trip", [Loc.t("merchant." + route), Loc.t("merchant.theme." + theme)]), Loc.t("merchant.stat", [stat.to_upper(), worker["stats"][stat]]))
			menu._info.text += "\n" + details + "\n" + Loc.t("merchant.bonus", [Merchant.BONUS_CHANCE]) + "\n" + Loc.t("merchant.return")
			if route == "invest":
				if principal > 100:
					menu._add(Loc.t("merchant.less"), "merchant_principal", -100)
				if principal < 1000 and principal + 100 <= menu.state.money:
					menu._add(Loc.t("merchant.more"), "merchant_principal", 100)
			if route != "invest" or principal <= menu.state.money:
				menu._add(Loc.t("merchant.dispatch"), "merchant_dispatch")
			else:
				menu._info.text += "\n" + Loc.t("err.funds")
		"merchant_storage", "merchant_tasks":
			var tasks := page == "merchant_tasks"
			menu._info.text = Loc.t("merchant.tasks" if tasks else "merchant.storage")
			for id in Merchant.THEMES:
				for rarity in ["common", "rare"]:
					var item: String = id + "." + rarity
					var held := int(merchant.stock.get(item, 0))
					var rare: bool = rarity == "rare"
					if tasks:
						var needed := 1 if rare else 2
						var done: bool = merchant.delivered.has(item)
						var label := Loc.t("merchant.done", [Merchant.item_name(item)]) if done else Loc.t("merchant.delivery", [Merchant.item_name(item), held, needed, 300 if rare else 150])
						menu._add(label, "merchant_deliver" if not done and held >= needed else "noop", item)
					elif held > 0:
						menu._add(Loc.t("prep.cultivate.stock", [Merchant.item_name(item), held]), "noop")
	menu._add(Loc.t("prep.back"), "go", parent(page))


func activate(menu, action: String, arg: Variant) -> void:
	if not allowed(menu):
		return
	var err := ""
	match action:
		"merchant_worker":
			worker = arg
			menu._show_page("merchant_route")
		"merchant_route":
			route = String(arg)
			menu._show_page("merchant_theme")
		"merchant_theme":
			theme = String(arg)
			principal = 100
			menu._show_page("merchant_confirm")
		"merchant_principal":
			principal += int(arg)
			menu._refresh()
		"merchant_dispatch":
			err = menu.state.merchant.dispatch(menu.state, worker, route, theme, principal)
			if err.is_empty():
				menu._show_page("merchant")
		"merchant_claim":
			var result: Dictionary = menu.state.merchant.claim(menu.state, String(arg))
			err = String(result.get("error", ""))
			if err.is_empty():
				menu._refresh()
				menu._popup_info(Loc.t("merchant.claim"), format_result(result))
		"merchant_deliver":
			err = menu.state.merchant.deliver(menu.state, String(arg))
			if err.is_empty():
				menu._refresh()
	if not err.is_empty():
		menu._popup_info(Loc.t("merchant.title"), err)


static func format_result(result: Dictionary) -> String:
	var lines := PackedStringArray()
	if result.has("cash"):
		lines.append(Loc.t("merchant.cash", [result["cash"], int(result["cash"]) - int(result["principal"])]))
	if result.has("item"):
		lines.append(Merchant.item_name(result["item"]))
	if result.has("sku"):
		lines.append(Loc.t("merchant.received", [Tuning.sku_name(result["sku"]), result["qty"]]))
	if result.has("tool"):
		lines.append(Loc.t("merchant.received", [Loc.t("ops_item.%s.name" % result["tool"]), 1]))
	if result.has("bonus"):
		lines.append(Loc.t("merchant.bonus_found", [Loc.t("ops_item.%s.name" % result["bonus"])]))
	return "\n".join(lines)
