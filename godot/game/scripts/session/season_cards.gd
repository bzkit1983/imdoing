extends RefCounted

const Tuning = preload("res://scripts/tuning.gd")

const SUMMER := "summer_sale_card"
const WINTER := "winter_warm_food_card"
const SPRING := "spring_picnic_card"
const DESSERT := "summer_dessert_card"
const AUTUMN := "autumn_supplies_card"
const IDS := [SUMMER, WINTER, SPRING, DESSERT, AUTUMN]
const GOODS := {
	SUMMER: ["drink", "soda"],
	WINTER: ["cup", "rice"],
	SPRING: ["can", "snack"],
	DESSERT: ["milk", "icecream"],
	AUTUMN: ["grain", "soy_sauce", "meat"],
}
const WEIGHT_MULTIPLIER := 1.15


static func has_target(id: String, pool: Array) -> bool:
	for sku in pool:
		if sku in GOODS[id]:
			return true
	return false


static func pick_sku(pool: Array[String], historic: bool, seasonal_goods: Array) -> String:
	if pool.size() <= 1 or (not historic and seasonal_goods.is_empty()):
		return pool[randi() % pool.size()]
	var weights: Array[float] = []
	var total := 0.0
	for sku in pool:
		var weight := Tuning.HISTORIC_COOKED_LIST_WEIGHT if historic and Tuning.category_of(sku) == Tuning.CAT_COOKED else 1.0
		if sku in seasonal_goods:
			weight *= WEIGHT_MULTIPLIER
		weights.append(weight)
		total += weight
	if total <= 0.0:
		return pool[randi() % pool.size()]
	var roll := randf() * total
	var cumulative := 0.0
	for i in pool.size():
		cumulative += weights[i]
		if roll <= cumulative:
			return pool[i]
	return pool.back()
