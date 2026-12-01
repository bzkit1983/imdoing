extends CharacterBody2D

var _checkout_customer: Node

const Tuning = preload("res://scripts/tuning.gd")
const UiFont = preload("res://scripts/ui_font.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const BoxFaceplate = preload("res://scripts/box_faceplate.gd")
const SkuIcons = preload("res://scripts/sku_icons.gd")
const SkuPopup = preload("res://scripts/sku_popup.gd")
const PlaceShell = preload("res://scripts/session/place_shell.gd")

enum State {
	ENTER,
	SEEK,
	LINGER,
	THINK,
	TO_CASHIER,
	QUEUE,
	PAYING,
	LEAVE,
	FIGHT,
	FLEE,
	RAID,
	TEMP,
	QUEUE_STALL,
	WAITING_CRAFT,
}

var state: int = State.ENTER
var shopping: Array[String] = []
var cart: Array[String] = []
var dissatisfaction: float = 0.0
var checkout_seq: Array[int] = []
var dirt_contacts: int = 0
var _dirt_areas: Array[Node] = []
var mood: String = ""
var is_thief: bool = false
## EliteCustomer（麻煩客人）— not a thief; see elitecustomer.md.
var is_elite: bool = false
var elite_lv: int = 0
## Affix id → effect LV (default = elite_lv; Beta may remap).
var elite_affixes: Dictionary = {}
## Boss guest (頭目戰) — see bossbattle.md / bosses/*.
var is_boss: bool = false
var boss_id: String = ""
## Boss: cart size at the start of the current list stage (earlier stages stay banked).
var _boss_cart_checkpoint: int = 0
var kind: String = ""
## Pace: normal / hurry / slow → walk-speed only (historic theme uses archetype mesh).
var pace: String = "normal"
var _model_id: String = "customer"
var _elite_affix_cd: Dictionary = {}
var _elite_wander_cd: float = 0.0
var _elite_wander_goal: Vector2 = Vector2.ZERO
var fight_hp: float = 100.0
var fight_left: float = 0.0
var _pace_speed: float = 1.0

var _timer: float = 0.0
var _target_shelf: Node2D
## Cooked stall the guest is queued at (independent of cashier `register`).
var stall: Node2D
var _stall_queue_idx: int = -1
var _game: Node
var _shopping_list_bonus := 0
var register: Node2D
## Dark Side temp clerk. Timer is real seconds and is not refreshed by a recast.
const TEMP_CLERK_SEC := 30.0
var temp_clerk: bool = false
var temp_role: String = ""
var temp_left: float = 0.0
var temp_register: Node2D
var _temp_list: Array[String] = []
var _temp_locked_dissat: float = 0.0
var _temp_work: float = 0.0
var _temp_shelf: Node2D
var _temp_plan_sku: String = ""
var _temp_box_sku: String = ""
var _temp_box_n: int = 0
var _temp_job_cd: float = 0.0
var _dissat_track: ColorRect
## Throttle for dirt-step float text (ops float popups).
var _path: PackedVector2Array = PackedVector2Array()
var _path_i: int = 0
var _goal: Vector2 = Vector2.ZERO
var _stuck: float = 0.0
var _body: CanvasItem
var _list_label: Label
var _mood_label: Label
## Pictogram row for pending shopping (P0 ops SKU UI).
var _list_icons: Node2D
var _list_icons_fp: String = "\u0001"
## WAITING_CRAFT: speech bubble + requested cooked SKU (art/ui/guest/request_bubble.png).
var _request_bubble: Node2D
var _request_sku_spr: Sprite2D
var _request_sku_shown: String = "\u0001"
const REQUEST_BUBBLE_TEX := preload("res://art/ui/guest/request_bubble.png")
var _bar: ColorRect
var _hp_track: ColorRect
var _hp_bar: ColorRect
var _timer_lab: Label
var _flee_dir: Vector2 = Vector2.UP
var _flee_left: float = 0.0
## Wall-clock while leaving; force-despawn if wedged at the door.
var _leave_elapsed: float = 0.0
const LEAVE_TIMEOUT_SEC := 5.0
var raided: bool = false
var _list_rev: int = 0
var _list_rev_drawn: int = -1
var _list_cache: String = ""
var _queue_idx: int = -1
var _seek_shelf_refresh: float = 0.0
var _occupy_counted: bool = false
var _on_dirt_cached: bool = false
## After dash Screen KO: freeze actions this long (seconds).
var _dash_stun_left: float = 0.0
var _dash_ko_tween: Tween
## Cached label / chrome values — only write nodes when these change.
var _shown_list: String = "\u0001"
var _shown_mood: String = "\u0001"
var _shown_bar_w: float = -1.0
var _shown_bar_t: float = -1.0
var _shown_fighting: bool = false
var _shown_timer: String = "\u0001"
var _shown_hp_w: float = -1.0
var _shown_facing: int = -999
var _shown_tint: Color = Color(0, 0, 0, 0)
## M2.2 LAN: Host-assigned id; client puppets skip AI.
var net_agent_id: int = -1
var net_puppet: bool = false
var _puppet_facing: Vector2 = Vector2.DOWN


func is_net_puppet() -> bool:
	return net_puppet


func apply_net_pose(pos: Vector2, facing: Vector2) -> void:
	var moved := global_position.distance_squared_to(pos) > 2.25
	global_position = pos
	if facing.length_squared() > 0.01:
		_puppet_facing = facing.normalized()
	velocity = Vector2.ZERO
	_sync_puppet_visual(moved)


func apply_net_fight_clear(caught: bool) -> void:
	## Presentation-only: drop fight UI when Host ends the mash (escape or KO).
	if not net_puppet or state != State.FIGHT:
		return
	if caught:
		state = State.FLEE
	else:
		state = State.LEAVE
	fight_hp = 100.0
	fight_left = 0.0
	_sync_labels()


## Client presentation: Host absolute shopping piece order (M2.7). No-op if equal.
func apply_net_shopping(list: Array) -> void:
	var n := list.size()
	if n == shopping.size():
		var same := true
		for i in n:
			if String(shopping[i]) != String(list[i]):
				same = false
				break
		if same:
			return
	shopping.clear()
	for v in list:
		var sku := String(v)
		if sku != "":
			shopping.append(sku)
	## Bump rev without Host broadcast (net apply must not echo).
	_list_rev += 1
	_sync_labels()


func apply_net_self_service_resume(payload: Dictionary) -> void:
	if not net_puppet:
		return
	state = clampi(int(payload.get("state", State.SEEK)), State.SEEK, State.TEMP)
	dissatisfaction = clampf(float(payload.get("dissat", dissatisfaction)), 0.0, Tuning.DISSAT_MAX)
	shopping.clear()
	for sku_v in payload.get("shopping", []):
		var sku := String(sku_v)
		if sku != "":
			shopping.append(sku)
	cart.clear()
	for sku_v in payload.get("cart", []):
		var sku := String(sku_v)
		if sku != "":
			cart.append(sku)
	mood = Loc.t("mood.shop") if not shopping.is_empty() else Loc.t("mood.to_pay")
	_clear_route()
	_target_shelf = null
	z_index = 0
	modulate.a = 1.0
	_sync_labels()
	_sync_puppet_visual()


## Client presentation: Host absolute checkout dirs (M2.9). No-op if equal.
func apply_net_checkout_seq(seq: Array, init: bool) -> void:
	var n := seq.size()
	var cur_init := has_meta("checkout_seq_init") and bool(get_meta("checkout_seq_init"))
	if init == cur_init and n == checkout_seq.size():
		var same := true
		for i in n:
			if int(checkout_seq[i]) != int(seq[i]):
				same = false
				break
		if same:
			return
	checkout_seq.clear()
	for v in seq:
		checkout_seq.append(int(v))
	if init:
		set_meta("checkout_seq_init", true)
	elif has_meta("checkout_seq_init"):
		remove_meta("checkout_seq_init")


func broadcast_checkout_seq_state() -> void:
	## Host absolute checkout_seq for client chrome (M2.9).
	if net_puppet or net_agent_id < 0:
		return
	if not SessionService.is_networked() or not SessionService.is_server():
		return
	var init := has_meta("checkout_seq_init") and bool(get_meta("checkout_seq_init"))
	var dirs: Array = []
	for d in checkout_seq:
		dirs.append(int(d))
	SessionService.broadcast_agent_state({
		"id": net_agent_id,
		"checkout_seq": dirs,
		"checkout_init": init,
	})


func _sync_puppet_visual(moving: bool = false) -> void:
	## Reuse facing/anim path without AI ticks.
	if _body == null:
		return
	var face_v := _puppet_facing if _puppet_facing.length_squared() > 0.01 else Vector2.DOWN
	var prev_k := int(_body.get_meta("vox_anim_facing", _shown_facing)) if _body is AnimatedSprite2D else _shown_facing
	var facing := Vox.k_from_facing_stable(face_v, prev_k) if _body is AnimatedSprite2D else Vox.k_from_facing(face_v)
	var anim := "walk" if moving else "idle"
	var anim_key := "%s_%d" % [anim, facing]
	if _body is AnimatedSprite2D:
		if facing != _shown_facing or anim_key != String(_body.get_meta("shown_anim", "")):
			_shown_facing = facing
			_body.set_meta("shown_anim", anim_key)
			Vox.play_anim(_body as AnimatedSprite2D, _model_id, anim, face_v)
	elif _body is Sprite2D and facing != _shown_facing:
		_shown_facing = facing
		Vox.apply(_body as Sprite2D, _model_id, facing)


func setup(game: Node, door: Vector2, thief: bool = false, shopping_list_bonus: int = 0) -> void:
	_game = game
	_shopping_list_bonus = 0 if thief else shopping_list_bonus
	is_thief = thief
	kind = "thief" if thief else ""
	if thief:
		pace = "normal"
		_pace_speed = 1.0
		_model_id = _resolve_thief_model()
	else:
		_roll_pace()
		_roll_guest_appearance()
	global_position = door + Vector2(randf_range(-20, 20), -40)
	shopping = _roll_list()
	mood = Loc.t("mood.shop")
	_bump_list()
	_occupy_counted = not thief
	motion_mode = MOTION_MODE_FLOATING
	collision_layer = Tuning.LAYER_CUSTOMERS
	collision_mask = Tuning.LAYER_WALLS
	_build_visual()
	_sync_labels()


## Promote a normal guest into EliteCustomer after setup (list re-rolled with mult).
func become_elite(lv: int) -> void:
	if is_thief or is_boss:
		return
	is_elite = true
	elite_lv = clampi(lv, 1, 6)
	kind = "elite"
	elite_affixes.clear()
	_elite_affix_cd.clear()
	for affix in Tuning.elite_roll_affixes(elite_lv):
		var eff := Tuning.elite_affix_effect_lv(elite_lv, affix)
		elite_affixes[affix] = eff
		if affix != "incite" and affix != "passive_shop":
			_elite_affix_cd[affix] = randf_range(Tuning.ELITE_AFFIX_CD_MIN, Tuning.ELITE_AFFIX_CD_MAX)
	shopping = _roll_list()
	cart.clear()
	_bump_list()
	mood = Loc.t("mood.elite")
	## Distinct look until dedicated elite art lands.
	if _body:
		_body.modulate = Color(1.0, 0.55, 0.95)
		_shown_tint = _body.modulate
	_sync_labels()


## Promote into a boss guest (alien tycoon etc.). Uses alien model + passive shopping.
func become_boss(id: String, first_list_n: int) -> void:
	if is_thief:
		return
	is_boss = true
	boss_id = id
	is_elite = false
	elite_lv = 0
	elite_affixes.clear()
	_elite_affix_cd.clear()
	## Reuse passive_shop behavior via has_elite_affix path.
	elite_affixes["passive_shop"] = 1
	kind = "boss"
	## Boss paces the floor fast — player must chase deliveries across the shop.
	pace = "hurry"
	_pace_speed = 2.5
	_model_id = "player_alt1"
	if not Vox.has_anim(_model_id, "walk"):
		_model_id = "customer"
	cart.clear()
	_boss_cart_checkpoint = 0
	shopping = _roll_list_n(maxi(1, first_list_n))
	_bump_list()
	mood = Loc.t("mood.boss")
	## Rebuild body — play_anim alone keeps the old guest SpriteFrames.
	_swap_body_model(_model_id)
	_sync_labels()


func _swap_body_model(model_id: String) -> void:
	if model_id == "":
		return
	_model_id = model_id
	var old: CanvasItem = _body
	var insert_at := 0
	if old != null and is_instance_valid(old):
		insert_at = old.get_index()
		old.queue_free()
	_body = Vox.animated(_model_id)
	add_child(_body)
	move_child(_body, insert_at)
	_body.modulate = Color(1, 1, 1, 1)
	_shown_tint = _body.modulate
	_shown_facing = -1
	if _body is AnimatedSprite2D:
		_body.set_meta("shown_anim", "")
		Vox.play_anim(_body as AnimatedSprite2D, _model_id, "idle", Vector2.DOWN)
	elif _body is Sprite2D:
		Vox.apply(_body as Sprite2D, _model_id, 0)


func boss_start_list_stage(n: int) -> void:
	if not is_boss:
		return
	shopping = _roll_list_n(maxi(1, n))
	## Cart accumulates across stages; checkpoint = already-banked prior stages.
	_boss_cart_checkpoint = cart.size()
	_bump_list()
	state = State.SEEK
	_timer = 0.0
	_target_shelf = null
	_clear_route()
	mood = Loc.t("mood.shop")
	_sync_labels()


func blocks_auto_checkout() -> bool:
	return is_boss


func has_elite_affix(affix: String) -> bool:
	return (is_elite or is_boss) and elite_affixes.has(affix)


func elite_effect_lv(affix: String) -> int:
	return int(elite_affixes.get(affix, elite_lv))


## Set by delivery COMBO qualify: −40 dissat + 1.2× checkout payout.
var _combo_pay_bonus: bool = false


## Checkout payout (營業額); elites pay double.
func payout_total() -> int:
	var n := cart_total()
	if is_elite:
		n *= Tuning.ELITE_REVENUE_MULT
	if _combo_pay_bonus:
		n = int(ceil(float(n) * 1.2))
	return n


func apply_combo_bonus() -> void:
	dissatisfaction = maxf(0.0, dissatisfaction - 40.0)
	_combo_pay_bonus = true
	_sync_labels()


func _roll_pace() -> void:
	## Speed only — mesh comes from _roll_guest_appearance / theme archetypes.
	var roll := randf()
	if roll < 0.34:
		pace = "hurry"
		_pace_speed = 1.22
	elif roll < 0.67:
		pace = "slow"
		_pace_speed = 0.78
	else:
		pace = "normal"
		_pace_speed = 1.0


func _guest_state() -> Object:
	if _game == null:
		return null
	return _game.get("state")


func _roll_guest_appearance() -> void:
	var st := _guest_state()
	if PlaceShell.uses_historic_place_shell(st):
		var preferred := PlaceShell.roll_guest_model_id(st)
		_model_id = PlaceShell.resolve_model_with_fallback(preferred, "customer")
		return
	## Modern shop: pace still maps to hurry/slow meshes when baked.
	match pace:
		"hurry":
			_model_id = "customer_hurry"
		"slow":
			_model_id = "customer_slow"
		_:
			_model_id = "customer"
	if not Vox.has_anim(_model_id, "walk"):
		_model_id = "customer"


func _resolve_thief_model() -> String:
	var st := _guest_state()
	var preferred := PlaceShell.thief_model_id(st)
	return PlaceShell.resolve_model_with_fallback(preferred, "thief")


func add_dirt(delta_count: int) -> void:
	dirt_contacts = maxi(0, dirt_contacts + delta_count)


func exit_dirt(area: Node) -> void:
	_dirt_areas.erase(area)
	dirt_contacts = _dirt_areas.size()
	_on_dirt_cached = dirt_contacts > 0


func enter_dirt(area: Node) -> void:
	if area != null and not _dirt_areas.has(area):
		_dirt_areas.append(area)
	dirt_contacts = _dirt_areas.size()
	_on_dirt_cached = dirt_contacts > 0


func on_dirt() -> bool:
	## Trust enter/exit; freed areas prune on exit_dirt / _unoccupy.
	return _on_dirt_cached


## Positive dissatisfaction. Easy difficulty scales the gain; reductions stay full.
## `reason` gates ops float popups: miss / dash / toss_wrong / drive_off (dirt uses throttle).
func gain_dissat(amount: float, reason: String = "") -> void:
	if amount <= 0.0 or temp_clerk:
		return
	var easy := _game != null and bool(_game.play_is_easy())
	## Dissat bar updates in _sync_labels; no floating “-N” text.
	dissatisfaction = minf(Tuning.DISSAT_MAX, dissatisfaction + Tuning.dissat_gain(amount, easy))


func _dirt_dissat_rate() -> float:
	var rate := 0.0
	for a in _dirt_areas:
		if is_instance_valid(a):
			rate = maxf(rate, float(a.call("diss_per_sec")))
	return rate


func _dirt_mood() -> String:
	var worst := ""
	var rate := 0.0
	for a in _dirt_areas:
		if not is_instance_valid(a):
			continue
		var r := float(a.call("diss_per_sec"))
		if r >= rate:
			rate = r
			worst = String(a.call("type_name"))
	return Loc.t("mood.stepped_on", [worst]) if worst != "" else Loc.t("mood.stepped_dirt")


func cart_total() -> int:
	var n := 0
	for sku in cart:
		n += Tuning.sku_price(sku)
	return n


func begin_paying() -> void:
	state = State.PAYING
	mood = Loc.t("mood.paying")
	_sync_labels()


func cancel_pay() -> void:
	if state == State.PAYING:
		state = State.QUEUE
		mood = Loc.t("mood.queue")


func finish_paid() -> void:
	mood = Loc.t("mood.thanks")
	SfxBus.play("sfx_guest_paid_leave")
	## Sold goods leave the store — clear so closeout does not re-credit them.
	if not cart.is_empty():
		cart.clear()
		_bump_list()
	checkout_seq.clear()
	if has_meta("checkout_seq_init"):
		remove_meta("checkout_seq_init")
	if has_meta("checkout_seq_full"):
		remove_meta("checkout_seq_full")
	if has_meta("checkout_seq_trimmed"):
		remove_meta("checkout_seq_trimmed")
	_leave(false)
	## Drop register ref so a glitch back to QUEUE cannot re-enqueue via _tick_queue.
	register = null
	_queue_idx = -1
	_leave_stall_queue()


## 落閘放狗：空車被趕離；有貨清 shopping 去排隊（已在隊則保留）。回傳 "leave" | "queue" | "skip"。
func apply_close_gate() -> String:
	if is_thief or temp_clerk or state == State.TEMP:
		return "skip"
	if state == State.LEAVE or state == State.FLEE or state == State.FIGHT:
		return "skip"
	_target_shelf = null
	raided = false
	if cart.is_empty():
		_leave(false)
		mood = Loc.t("mood.driven_off")
		_sync_labels()
		return "leave"
	if not shopping.is_empty():
		shopping.clear()
		_bump_list()
	if state == State.QUEUE or state == State.PAYING:
		_sync_labels()
		return "queue"
	if state == State.TO_CASHIER:
		mood = Loc.t("mood.to_pay")
		_sync_labels()
		return "queue"
	_begin_checkout(Loc.t("mood.to_pay"))
	return "queue"


## Completed shopping list but not paid: cart pieces for warehouse return at closeout.
func unsold_checkout_cart() -> Array[String]:
	if is_thief:
		return []
	if cart.is_empty():
		return []
	## Boss mid-list still has shopping; unpaid cart still returns on fail／close.
	if is_boss:
		return cart.duplicate()
	if not shopping.is_empty():
		return []
	return cart.duplicate()


func clear_unsold_checkout_cart() -> void:
	if cart.is_empty():
		return
	cart.clear()
	_bump_list()


func occupies_store() -> bool:
	return state != State.LEAVE and state != State.FLEE and not is_thief


## Hand delivery: shopping guests only. Queue, paying, leaving, and thieves are not targets.
func can_receive_delivery() -> bool:
	if is_thief or shopping.is_empty():
		return false
	## Temp clerks are still hittable by hand delivery and guest sniper.
	if temp_clerk:
		return true
	match state:
		State.QUEUE, State.PAYING, State.LEAVE, State.FLEE, State.FIGHT, State.TO_CASHIER:
			return false
		## Stall queue／waiting craft: allow toss of already-made cooked goods.
		State.QUEUE_STALL, State.WAITING_CRAFT:
			return true
	return true


func is_active_thief() -> bool:
	## Catchable / dashable until fully off-map — including shopping-done LEAVE.
	## FLEE is already being knocked away (KO / dash).
	return is_thief and state != State.FLEE


func apply_kind_cannon_conversion() -> bool:
	if not is_thief or state == State.FLEE:
		return false
	is_thief = false
	kind = ""
	is_elite = false
	elite_lv = 0
	dissatisfaction = 0.0
	fight_hp = 100.0
	fight_left = 0.0
	_roll_guest_appearance()
	_occupy_counted = not net_puppet
	collision_layer = Tuning.LAYER_CUSTOMERS
	collision_mask = Tuning.LAYER_WALLS
	modulate.a = 1.0
	z_index = 0
	_swap_body_model(_model_id)
	if _body != null:
		_body.modulate = Color.WHITE
		_shown_tint = Color(0, 0, 0, 0)
	if _dissat_track != null:
		_dissat_track.visible = true
	if _bar != null:
		_bar.visible = true
	if _hp_track != null:
		_hp_track.visible = false
	if _hp_bar != null:
		_hp_bar.visible = false
	if _timer_lab != null:
		_timer_lab.visible = false
	_clear_route()
	_target_shelf = null
	if state in [State.FIGHT, State.LEAVE, State.RAID]:
		state = State.SEEK
	if shopping.is_empty() and state not in [State.TO_CASHIER, State.QUEUE, State.PAYING]:
		if net_puppet:
			state = State.TO_CASHIER
			mood = Loc.t("mood.to_pay")
		else:
			_try_finish_shopping()
	else:
		mood = Loc.t("mood.shop")
	_bump_list()
	_sync_labels()
	return true


func resume_unpaid_leave_for_self_service() -> bool:
	if is_thief or temp_clerk or state != State.LEAVE:
		return false
	## A paid guest clears both arrays in finish_paid; never charge them twice.
	if shopping.is_empty() and cart.is_empty():
		return false
	_clear_route()
	_target_shelf = null
	_leave_elapsed = 0.0
	dissatisfaction = minf(dissatisfaction, Tuning.DISSAT_MAX - 1.0)
	collision_layer = Tuning.LAYER_CUSTOMERS
	collision_mask = Tuning.LAYER_WALLS
	z_index = 0
	modulate.a = 1.0
	if not _occupy_counted:
		_occupy_counted = true
		if _game != null:
			_game.note_customer_occupy_changed(self, true)
	if shopping.is_empty():
		_try_finish_shopping(Loc.t("mood.to_pay"))
	else:
		state = State.SEEK
		mood = Loc.t("mood.shop")
	_sync_labels()
	_broadcast_self_service_resume()
	return true


func _broadcast_self_service_resume() -> void:
	if net_puppet or net_agent_id < 0:
		return
	if not SessionService.is_networked() or not SessionService.is_server():
		return
	SessionService.broadcast_agent_state({
		"id": net_agent_id,
		"self_service_resume": true,
		"state": state,
		"dissat": dissatisfaction,
		"shopping": shopping.duplicate(),
		"cart": cart.duplicate(),
	})


func in_fight() -> bool:
	return state == State.FIGHT


func _reg() -> Node2D:
	if register != null and is_instance_valid(register):
		return register
	return null


func is_at_register() -> bool:
	if state != State.QUEUE and state != State.PAYING:
		return false
	var reg := _reg()
	if reg == null:
		return false
	if reg.front_customer() != self:
		return false
	var slot: Vector2 = reg.slot_position(0)
	## Must stay below one full slot_gap so the guest still standing on old
	## slot-1 cannot pay — but after queue compact snap, front is on slot 0.
	var gap := 48.0
	if reg.get("slot_gap") != null:
		gap = maxf(8.0, float(reg.slot_gap))
	return global_position.distance_to(slot) <= gap * 0.45


func _physics_process(delta: float) -> void:
	if _game == null:
		return
	if net_puppet:
		## Presentation only — Host owns AI (§8 / M2.2).
		return
	if _game.has_method("cutscene_freezes_actors") and bool(_game.cutscene_freezes_actors()):
		velocity = Vector2.ZERO
		_sync_labels()
		return
	if temp_clerk:
		_tick_temp(delta)
		_sync_labels()
		return
	if bool(_game.asking_early_close()):
		velocity = Vector2.ZERO
		return
	if _dash_stun_left > 0.0:
		_dash_stun_left = maxf(0.0, _dash_stun_left - delta)
		velocity = Vector2.ZERO
		_sync_labels()
		return
	var td := float(_game.world_delta(delta))
	if String(_game.get("phase")) == "closed" and state != State.LEAVE and state != State.FLEE and state != State.FIGHT:
		if is_thief:
			escape_with_loot()
		else:
			_leave(true)
	if on_dirt() and state != State.LEAVE and state != State.FIGHT and state != State.FLEE and not is_thief:
		var dirt_rate := _dirt_dissat_rate()
		gain_dissat(dirt_rate * td)
		mood = _dirt_mood()
	if is_elite and state != State.LEAVE and state != State.FLEE and state != State.FIGHT:
		_tick_elite_affixes(delta, td)
	if _lord_pull():
		if state != State.RAID:
			if state == State.PAYING:
				_game.release_player_checkout(self)
			if _reg():
				_reg().dequeue(self)
			state = State.RAID
			mood = Loc.t("mood.rush")
			_clear_route()
	elif state == State.RAID:
		_end_raid()
	match state:
		State.ENTER:
			if _follow_to(_game.inside_pos(), delta):
				state = State.SEEK
				_clear_route()
		State.SEEK:
			_tick_seek(delta)
		State.LINGER:
			_timer -= td
			velocity = Vector2.ZERO
			if _timer <= 0.0:
				_take_current()
		State.THINK:
			velocity = Vector2.ZERO
			_timer -= td
			if _timer <= 0.0:
				_after_think()
		State.TO_CASHIER:
			if _reg() == null:
				_leave(false)
			elif _follow_checkout_slot(
				_reg().slot_position(_queue_index_guess()),
				delta,
			):
				state = State.QUEUE
				_clear_route()
		State.QUEUE:
			_tick_queue(delta, td)
		State.QUEUE_STALL:
			_tick_queue_stall(delta, td)
		State.WAITING_CRAFT:
			_tick_waiting_craft(delta, td)
		State.PAYING:
			velocity = Vector2.ZERO
		State.FIGHT:
			velocity = Vector2.ZERO
		State.FLEE:
			_tick_flee(delta)
		State.LEAVE:
			_tick_leave(delta, td)
		State.RAID:
			_tick_raid(delta)
	if not is_thief and dissatisfaction >= Tuning.DISSAT_MAX and state != State.LEAVE:
		_leave(true)
	_sync_labels()


func _tick_seek(delta: float) -> void:
	if shopping.is_empty():
		_try_finish_shopping(Loc.t("mood.to_pay"))
		return
	if has_elite_affix("passive_shop"):
		_tick_elite_passive_wander(delta)
		return
	var want := shopping[0]
	if Tuning.category_of(want) == Tuning.CAT_COOKED:
		_tick_seek_cooked(delta, want)
		return
	_seek_shelf_refresh -= delta
	if _target_shelf == null or not is_instance_valid(_target_shelf) or not _game.shelf_has(_target_shelf, want) or _seek_shelf_refresh <= 0.0:
		_target_shelf = _game.find_shelf(want)
		_seek_shelf_refresh = Tuning.SEEK_SHELF_REFRESH_SEC
	var shelf: Node2D = _target_shelf
	if shelf == null:
		state = State.THINK
		_timer = Tuning.THINK_SEC
		SfxBus.play("sfx_guest_think")
		if not is_thief:
			gain_dissat(Tuning.DISSAT_MISS, "miss")
		mood = Loc.t("mood.cant_find", [Tuning.sku_name(want)])
		_sku_popup(want, SkuIcons.KIND_MISS)
		return
	var stand: Vector2 = _game.shelf_stand(shelf)
	if _follow_to(stand, delta):
		state = State.LINGER
		_timer = Tuning.LINGER_SEC
		mood = Loc.t("mood.picking")
		_clear_route()


func _tick_seek_cooked(delta: float, want: String) -> void:
	## Thieves never queue at cooked stalls — drop cooked wants and keep stealing shelves.
	if is_thief:
		_skip_cooked_want_as_thief(want)
		return
	if stall != null and is_instance_valid(stall) and stall.has_method("enqueue"):
		## Already joined — resume queue tick.
		state = State.QUEUE_STALL
		_clear_route()
		return
	_seek_shelf_refresh -= delta
	if (
		_target_shelf == null
		or not is_instance_valid(_target_shelf)
		or String(_target_shelf.get("kind")) != "cooked_stall"
		or _seek_shelf_refresh <= 0.0
	):
		if _game.has_method("find_cooked_stall"):
			_target_shelf = _game.find_cooked_stall(want, global_position)
		else:
			_target_shelf = null
		_seek_shelf_refresh = Tuning.SEEK_SHELF_REFRESH_SEC
	var stall_node: Node2D = _target_shelf
	if stall_node == null:
		state = State.THINK
		_timer = Tuning.THINK_SEC
		SfxBus.play("sfx_guest_think")
		if not is_thief:
			gain_dissat(Tuning.DISSAT_MISS, "miss")
		mood = Loc.t("mood.cant_find", [Tuning.sku_name(want)])
		_sku_popup(want, SkuIcons.KIND_MISS)
		return
	var stand: Vector2 = _game.shelf_stand(stall_node)
	if _follow_to(stand, delta):
		_join_stall(stall_node)
		_clear_route()


func _skip_cooked_want_as_thief(want: String) -> void:
	if not shopping.is_empty() and String(shopping[0]) == want:
		shopping.remove_at(0)
		_bump_list()
	_leave_stall_queue()
	_target_shelf = null
	if shopping.is_empty():
		_try_finish_shopping(Loc.t("mood.to_pay"))
	else:
		state = State.SEEK
	_sync_labels()


func _join_stall(stall_node: Node2D) -> void:
	if is_thief:
		return
	if stall_node == null or not stall_node.has_method("enqueue"):
		return
	stall = stall_node
	stall.enqueue(self)
	_stall_queue_idx = int(stall.call("queue_index_of", self)) if stall.has_method("queue_index_of") else 0
	state = State.QUEUE_STALL
	## Stall queue: no “排隊中” mood text — request bubble only while WAITING_CRAFT.
	mood = ""
	SfxBus.play("sfx_guest_queue")


func _leave_stall_queue() -> void:
	if stall != null and is_instance_valid(stall) and stall.has_method("dequeue"):
		stall.dequeue(self)
	stall = null
	_stall_queue_idx = -1


func snap_to_stall_slot(pos: Vector2) -> void:
	global_position = pos
	velocity = Vector2.ZERO


func _tick_queue_stall(delta: float, td: float) -> void:
	if stall == null or not is_instance_valid(stall):
		_leave_stall_queue()
		state = State.SEEK
		return
	if shopping.is_empty():
		_leave_stall_queue()
		_try_finish_shopping(Loc.t("mood.to_pay"))
		return
	var want := shopping[0]
	if Tuning.category_of(want) != Tuning.CAT_COOKED:
		_leave_stall_queue()
		state = State.SEEK
		return
	if _stall_queue_idx < 0:
		stall.enqueue(self)
	var idx := _resolve_stall_queue_idx()
	_stall_queue_idx = idx
	var slot: Vector2 = stall.slot_position(idx) if stall.has_method("slot_position") else stall.global_position
	if _follow_queue_slot(slot, delta):
		velocity = Vector2.ZERO
	## Only the front guest takes or waits for craft.
	if idx != 0:
		mood = ""
		return
	if _stall_face_has(stall, want):
		state = State.LINGER
		_timer = Tuning.LINGER_SEC
		mood = Loc.t("mood.picking")
		return
	state = State.WAITING_CRAFT
	mood = ""


func _stall_face_has(stall_node: Node2D, sku: String) -> bool:
	if stall_node == null or not is_instance_valid(stall_node):
		return false
	if stall_node.has_method("face_count_of"):
		return int(stall_node.call("face_count_of", sku)) > 0
	return false


func _tick_waiting_craft(delta: float, td: float) -> void:
	if stall == null or not is_instance_valid(stall):
		_leave_stall_queue()
		state = State.SEEK
		return
	if shopping.is_empty():
		_leave_stall_queue()
		_try_finish_shopping(Loc.t("mood.to_pay"))
		return
	var want := shopping[0]
	velocity = Vector2.ZERO
	## Face restocked while waiting → linger take.
	if _stall_face_has(stall, want):
		state = State.LINGER
		_timer = Tuning.LINGER_SEC
		mood = Loc.t("mood.picking")
		return
	if not is_thief:
		var blocked := _game and bool(_game.queue_dissat_blocked())
		if not blocked:
			gain_dissat(Tuning.DISSAT_STALL_WAIT_PER_SEC * td)
	mood = ""


func _resolve_stall_queue_idx() -> int:
	if stall == null:
		return -1
	var q: Array = stall.queue if stall.get("queue") != null else []
	if _stall_queue_idx >= 0 and _stall_queue_idx < q.size() and q[_stall_queue_idx] == self:
		return _stall_queue_idx
	var idx := int(stall.call("queue_index_of", self)) if stall.has_method("queue_index_of") else int(q.find(self))
	if idx < 0:
		stall.enqueue(self)
		idx = int(stall.call("queue_index_of", self)) if stall.has_method("queue_index_of") else int(q.find(self))
	return idx


## Craft complete at this stall → cart the order and leave the stall line.
func receive_stall_craft(sku: String) -> bool:
	if state != State.WAITING_CRAFT and state != State.QUEUE_STALL:
		return false
	if shopping.is_empty() or String(shopping[0]) != sku:
		return false
	## Must be front of this stall.
	if stall == null or not is_instance_valid(stall):
		return false
	if stall.has_method("front_customer") and stall.call("front_customer") != self:
		return false
	cart.append(sku)
	shopping.remove_at(0)
	_bump_list()
	mood = Loc.t("mood.got", [Tuning.sku_name(sku)])
	SfxBus.play("sfx_guest_take")
	_leave_stall_queue()
	_target_shelf = null
	if shopping.is_empty():
		_try_finish_shopping(Loc.t("mood.to_pay"))
	else:
		state = State.SEEK
	return true


func _take_current() -> void:
	var want := shopping[0]
	## Cooked: take from stall face while at front of stall queue.
	if Tuning.category_of(want) == Tuning.CAT_COOKED:
		_take_current_cooked(want)
		return
	var shelf: Node2D = _target_shelf
	if shelf == null or not bool(_game.shelf_has(shelf, want)):
		shelf = _game.find_shelf(want)
		_target_shelf = shelf
	if shelf and bool(_game.take_from_shelf(shelf, want, not is_thief and not temp_clerk)):
		cart.append(want)
		shopping.remove_at(0)
		_bump_list()
		mood = Loc.t("mood.got", [Tuning.sku_name(want)])
		SfxBus.play("sfx_guest_take")
		state = State.SEEK
		_target_shelf = null
	else:
		state = State.THINK
		_timer = Tuning.THINK_SEC
		SfxBus.play("sfx_guest_think")
		if not is_thief:
			gain_dissat(Tuning.DISSAT_MISS, "miss")
		mood = Loc.t("mood.cant_find", [Tuning.sku_name(want)])
		_sku_popup(want, SkuIcons.KIND_MISS)
		_target_shelf = null


func _take_current_cooked(want: String) -> void:
	if is_thief:
		_skip_cooked_want_as_thief(want)
		return
	var stall_node: Node2D = stall if stall != null and is_instance_valid(stall) else _target_shelf
	if stall_node == null or String(stall_node.get("kind")) != "cooked_stall":
		if _game.has_method("find_cooked_stall"):
			stall_node = _game.find_cooked_stall(want, global_position)
	var took := false
	if stall_node != null and stall_node.has_method("take_face"):
		took = int(stall_node.call("take_face", want, 1)) > 0
	if took:
		cart.append(want)
		shopping.remove_at(0)
		_bump_list()
		mood = Loc.t("mood.got", [Tuning.sku_name(want)])
		SfxBus.play("sfx_guest_take")
		_leave_stall_queue()
		_target_shelf = null
		if shopping.is_empty():
			_try_finish_shopping(Loc.t("mood.to_pay"))
		else:
			state = State.SEEK
		return
	## No face stock at linger end → wait for craft at this stall.
	if stall_node != null and stall_node.has_method("enqueue"):
		if stall != stall_node:
			_leave_stall_queue()
			_join_stall(stall_node)
		state = State.WAITING_CRAFT
		mood = ""
		return
	state = State.THINK
	_timer = Tuning.THINK_SEC
	SfxBus.play("sfx_guest_think")
	if not is_thief:
		gain_dissat(Tuning.DISSAT_MISS, "miss")
	mood = Loc.t("mood.cant_find", [Tuning.sku_name(want)])
	_sku_popup(want, SkuIcons.KIND_MISS)
	_target_shelf = null


func _after_think() -> void:
	## Toss / other paths may empty the list while still in THINK.
	if shopping.is_empty():
		_try_finish_shopping(Loc.t("mood.to_pay"))
		return
	if shopping.size() > 1:
		var first := shopping[0]
		shopping.remove_at(0)
		shopping.append(first)
		_bump_list()
		state = State.SEEK
		mood = Loc.t("mood.next_item")
	else:
		if is_thief:
			escape_with_loot()
			return
		state = State.THINK
		_timer = Tuning.THINK_SEC
		gain_dissat(Tuning.DISSAT_MISS, "miss")
		mood = Loc.t("mood.still_missing")
		if not shopping.is_empty():
			_sku_popup(String(shopping[0]), SkuIcons.KIND_MISS)


## Shopping cleared → boss may advance list stages instead of paying.
func _try_finish_shopping(pay_mood: String = Loc.t("mood.to_pay")) -> void:
	if is_boss and _game != null and _game.has_method("boss_on_list_cleared"):
		if bool(_game.call("boss_on_list_cleared", self)):
			velocity = Vector2.ZERO
			state = State.SEEK
			_timer = 0.0
			_clear_route()
			mood = Loc.t("mood.boss_wait")
			_sync_labels()
			return
	_begin_checkout(pay_mood)


## Shopping done → join a register and walk to pay (shared by seek / think / toss / raid).
func _begin_checkout(pay_mood: String = Loc.t("mood.to_pay")) -> void:
	if is_thief:
		escape_with_loot()
		return
	## Boss mid-lists: skills that force pay still advance stages first.
	if is_boss and shopping.is_empty() and _game != null and _game.has_method("boss_on_list_cleared"):
		if bool(_game.call("boss_on_list_cleared", self)):
			velocity = Vector2.ZERO
			state = State.SEEK
			_timer = 0.0
			_clear_route()
			mood = Loc.t("mood.boss_wait")
			_sync_labels()
			return
	if state == State.TO_CASHIER or state == State.QUEUE or state == State.PAYING:
		mood = pay_mood
		return
	_leave_stall_queue()
	_clear_route()
	if not _join_register():
		mood = Loc.t("mood.no_register")
		_leave(false)
		return
	state = State.TO_CASHIER
	mood = pay_mood
	_timer = 0.0


func _lord_pull() -> bool:
	if is_thief or temp_clerk or _game == null:
		return false
	if state == State.LEAVE or state == State.FLEE or state == State.FIGHT:
		return false
	return bool(_game.yes_my_lord_on())


func grab_items(items: Array) -> void:
	for sku in items:
		cart.append(String(sku))
	if items.size() > 0:
		raided = true
		_bump_list()


func _tick_raid(delta: float) -> void:
	var shelf: Node2D = _game.nearest_stocked_shelf(global_position)
	if shelf == null:
		velocity = Vector2.ZERO
		return
	var stand: Vector2 = _game.shelf_stand(shelf)
	if _follow_to(stand, delta):
		var items: Array = shelf.call("take_all")
		grab_items(items)
		if items.size() > 0:
			mood = Loc.t("mood.rushed_n", [items.size()])
		_clear_route()


func _end_raid() -> void:
	_begin_checkout(Loc.t("mood.to_pay"))


func _join_register() -> bool:
	if _game == null:
		return false
	register = _game.pick_register(self)
	if register == null:
		return false
	register.enqueue(self)
	SfxBus.play("sfx_guest_queue")
	return true


func _tick_queue(delta: float, td: float) -> void:
	var reg := _reg()
	if reg == null:
		_leave(false)
		return
	if _queue_idx < 0:
		reg.enqueue(self)
	var idx := _resolve_queue_idx(reg)
	_queue_idx = idx
	var slot: Vector2 = reg.slot_position(idx)
	## Stay aligned to stand (cashier.dequeue already snaps on compact).
	if _follow_queue_slot(slot, delta):
		velocity = Vector2.ZERO
	var blocked := _game and bool(_game.queue_dissat_blocked())
	if not is_thief and not blocked:
		var mult := 1.0
		if reg != null and reg.has_method("queue_dissat_mult"):
			mult = float(reg.call("queue_dissat_mult"))
		gain_dissat(Tuning.DISSAT_QUEUE_PER_SEC * mult * td)
	mood = Loc.t("mood.queue")


func _resolve_queue_idx(reg: Node) -> int:
	## Prefer cached slot; re-find only when the queue mutated ahead of us.
	var q: Array = reg.queue
	if _queue_idx >= 0 and _queue_idx < q.size() and q[_queue_idx] == self:
		return _queue_idx
	var idx := int(reg.call("queue_index_of", self)) if reg.has_method("queue_index_of") else int(q.find(self))
	if idx < 0:
		## Dropped from array without state reset — rejoin this register.
		reg.enqueue(self)
		idx = int(reg.call("queue_index_of", self)) if reg.has_method("queue_index_of") else int(reg.queue.find(self))
		if idx < 0:
			return maxi(0, int(reg.queue.size()) - 1)
	return idx


func _queue_index_guess() -> int:
	var reg := _reg()
	if reg == null:
		return 0
	return _resolve_queue_idx(reg)


## Walk straight to a checkout slot (no A*). Used for queue compacting and near-lane approach.
func _follow_queue_slot(pos: Vector2, delta: float) -> bool:
	var arrive_sq := Tuning.QUEUE_SLOT_ARRIVE_DIST * Tuning.QUEUE_SLOT_ARRIVE_DIST
	if global_position.distance_squared_to(pos) <= arrive_sq:
		velocity = Vector2.ZERO
		return true
	var to := pos - global_position
	if to.length_squared() < 1.0:
		velocity = Vector2.ZERO
		return true
	var spd := Tuning.WALK_SPEED * Tuning.agi_mult(Tuning.CUSTOMER_AGI) * _pace_speed
	if not temp_clerk:
		spd *= float(_game.customer_move_mult())
	if on_dirt() and state != State.LEAVE and not is_thief:
		spd *= Tuning.DIRT_MULT
	if spd <= 0.01:
		velocity = Vector2.ZERO
		return false
	spd = maxf(Tuning.SPEED_FLOOR, spd)
	velocity = to.normalized() * spd
	move_and_slide()
	return false


## Approach assigned checkout slot: A* from afar, then straight shuffle when near.
func _follow_checkout_slot(pos: Vector2, delta: float) -> bool:
	var direct_sq := Tuning.QUEUE_DIRECT_FOLLOW_DIST * Tuning.QUEUE_DIRECT_FOLLOW_DIST
	if global_position.distance_squared_to(pos) <= direct_sq:
		_clear_route()
		return _follow_queue_slot(pos, delta)
	return _follow_to(pos, delta, Tuning.QUEUE_SLOT_ARRIVE_DIST)


func _follow_to(pos: Vector2, delta: float, arrive_dist: float = -1.0) -> bool:
	var arrive := arrive_dist if arrive_dist > 0.0 else Tuning.CUSTOMER_ARRIVE_DIST
	var arrive_sq := arrive * arrive
	if global_position.distance_squared_to(pos) <= arrive_sq:
		velocity = Vector2.ZERO
		return true
	if _path.is_empty() or pos.distance_squared_to(_goal) > 324.0:
		var pts: PackedVector2Array = _game.find_path(global_position, pos)
		if pts.is_empty() and not _path.is_empty():
			## Path budget exhausted — keep walking prior path.
			pass
		else:
			_goal = pos
			_path = pts if not pts.is_empty() else PackedVector2Array([pos])
			_path_i = 0
	var step_sq := 256.0
	while _path_i < _path.size() and global_position.distance_squared_to(_path[_path_i]) <= step_sq:
		_path_i += 1
	var next := pos
	if _path_i < _path.size():
		next = _path[_path_i]
	var to := next - global_position
	if to.length_squared() < 1.0:
		velocity = Vector2.ZERO
		return global_position.distance_squared_to(pos) <= arrive_sq
	var spd := Tuning.WALK_SPEED * Tuning.agi_mult(Tuning.CUSTOMER_AGI) * _pace_speed
	## Metal rush and other guest-speed skills do not move a temp clerk.
	## The World! also does not slow them: this path uses the real frame delta.
	if not temp_clerk:
		spd *= float(_game.customer_move_mult())
	if on_dirt() and state != State.LEAVE and not is_thief:
		spd *= Tuning.DIRT_MULT
	if spd <= 0.01:
		velocity = Vector2.ZERO
		return false
	spd = maxf(Tuning.SPEED_FLOOR, spd)
	velocity = to.normalized() * spd
	move_and_slide()
	if get_real_velocity().length_squared() < 144.0:
		_stuck += delta
		if _stuck > 0.35:
			_clear_route()
			_stuck = 0.0
	else:
		_stuck = 0.0
	return false


func _clear_route() -> void:
	_path = PackedVector2Array()
	_path_i = 0
	_goal = Vector2.ZERO
	_stuck = 0.0


func _leave(angry: bool) -> void:
	if state == State.LEAVE:
		return
	if _reg():
		_reg().dequeue(self)
	_queue_idx = -1
	_leave_stall_queue()
	_notify_unoccupy()
	state = State.LEAVE
	_leave_elapsed = 0.0
	if angry and is_boss and _game != null and _game.has_method("boss_on_angry_leave"):
		_game.call("boss_on_angry_leave", self)
	if is_thief:
		## Stay targetable, but ghost walls — door solids otherwise wedge bodies
		## in the gap and leave paths never reach exit_pos.
		if mood != Loc.t("mood.leave_loot"):
			mood = Loc.t("mood.leave")
		collision_layer = Tuning.LAYER_CUSTOMERS
		collision_mask = 0
		z_index = 0
		modulate.a = 1.0
	else:
		mood = Loc.t("mood.leave_angry") if angry else Loc.t("mood.leave")
		collision_layer = 0
		collision_mask = 0
		z_index = -1
		modulate.a = 0.75
	_clear_route()
	if angry and _game:
		_game.angry_left += 1
		SfxBus.play("sfx_guest_angry_leave")
		if _game:
			_game.note_angry_leave(self)


func _tick_leave(delta: float, td: float) -> void:
	_leave_elapsed += td
	var exit_p: Vector2 = _game.exit_pos()
	if _follow_to(exit_p, delta) or _leave_near_exit(exit_p) or _leave_elapsed >= LEAVE_TIMEOUT_SEC:
		if is_thief:
			_finish_thief_exit()
		queue_free()


func _leave_near_exit(exit_p: Vector2) -> bool:
	## Door threshold counts as left — avoids hanging just inside the frame.
	var door_p: Vector2 = _game.door_pos()
	if global_position.distance_to(door_p) <= Tuning.CUSTOMER_ARRIVE_DIST:
		## Only once they've crossed to / past the door line (north of shop).
		return global_position.y <= door_p.y + 8.0
	return global_position.distance_to(exit_p) <= Tuning.CUSTOMER_ARRIVE_DIST * 1.25


func begin_fight() -> void:
	state = State.FIGHT
	fight_hp = 100.0
	var fight_window := Tuning.FIGHT_SEC
	if _game != null and _game.get("state") != null and _game.state.has_method("fight_sec"):
		fight_window = float(_game.state.fight_sec())
	fight_left = fight_window
	velocity = Vector2.ZERO
	mood = Loc.t("mood.caught")
	## Restore full presence if grabbed while walking out.
	collision_layer = Tuning.LAYER_CUSTOMERS
	collision_mask = Tuning.LAYER_WALLS
	z_index = 0
	modulate.a = 1.0
	_clear_route()
	_sync_labels()


func take_hit(amount: float) -> bool:
	fight_hp = maxf(0.0, fight_hp - amount)
	_sync_labels()
	return fight_hp <= 0.0


func drop_loot_and_leave() -> void:
	## Legacy path: near scatter + walk off (KO fight uses ko_scatter_and_flee).
	_scatter_cart(Tuning.LOOT_SCATTER_MELEE_MIN, Tuning.LOOT_SCATTER_MELEE_MAX)
	mood = Loc.t("mood.drop_loot_run")
	_leave(false)


func escape_with_loot() -> void:
	## Defer stolen stats / banner until the thief actually reaches the exit.
	## Cart stays so grab / dash on the way out can still recover loot.
	_broadcast_fight_clear(false)
	mood = Loc.t("mood.leave_loot")
	_leave(false)


## Called when a leaving thief reaches the door — only then count as stolen.
func _finish_thief_exit() -> void:
	if cart.is_empty():
		return
	if _game:
		_game.record_stolen(cart)
	if _game:
		_game.show_stolen_banner()
	cart.clear()
	_bump_list()


## Fight mash win: loot scatters nearby, then thief is KO-flown off-screen.
func ko_scatter_and_flee(dir: Vector2) -> void:
	if state == State.FLEE:
		return
	if _reg():
		_reg().dequeue(self)
	_scatter_cart(Tuning.LOOT_SCATTER_MELEE_MIN, Tuning.LOOT_SCATTER_MELEE_MAX)
	_begin_flee(dir, Loc.t("mood.ko_fly"))


## Directional tossed box hit: Screen KO fly-off; loot drops in place (not scattered).
func ko_box_hit_and_flee(dir: Vector2) -> void:
	if state == State.FLEE:
		return
	if _reg():
		_reg().dequeue(self)
	_drop_cart_inplace()
	_begin_flee(dir, Loc.t("mood.box_fly"))


func dash_knock_away(dir: Vector2) -> void:
	if state == State.FLEE:
		return
	if _reg():
		_reg().dequeue(self)
	## Dash: loot scatters farther (≤ 5 身位); not stolen. Catch counted by player.
	_scatter_cart(Tuning.LOOT_SCATTER_DASH_MIN, Tuning.LOOT_SCATTER_DASH_MAX)
	_begin_flee(dir, Loc.t("mood.dash_fly"))



## Dash into shopping guest: Screen KO fly-up, land in place, stun, drop cart, re-shop.
## Shopping list stays the same; already-taken items are put back so they buy again.
func dash_knock_guest(add_dissat: float) -> void:
	if is_thief or state == State.FLEE or state == State.FIGHT:
		return
	## Hit still stuns and drops what they are holding. Dissat and the job stay.
	if temp_clerk:
		_drop_temp_box()
		_drop_cart_inplace()
		_clear_route()
		_play_dash_ko_hop()
		_dash_stun_left = Tuning.DASH_GUEST_STUN_SEC
		_sync_labels()
		return
	## Release the seat locking this guest while they are still the ready customer,
	## then dequeue — otherwise ready_customer no longer matches and the UI sticks.
	var was_paying := state == State.PAYING
	if was_paying and _game:
		_game.release_player_checkout(self)
	if _reg():
		_reg().dequeue(self)
	## Rebuild wanted list = taken (cart) + still needed (shopping), then drop cart.
	## Boss carts bank prior stages — only this-stage takes re-enter shopping.
	var rebuy: Array[String] = []
	var banked: Array[String] = []
	if is_boss:
		var cp := clampi(_boss_cart_checkpoint, 0, cart.size())
		for i in cart.size():
			if i < cp:
				banked.append(String(cart[i]))
			else:
				rebuy.append(String(cart[i]))
		## Drop only this-stage takes (banked restored after).
		cart.clear()
		for s in rebuy:
			cart.append(s)
		_drop_cart_inplace()
		for s in shopping:
			rebuy.append(s)
		shopping = rebuy
		cart.clear()
		for s in banked:
			cart.append(s)
		_boss_cart_checkpoint = cart.size()
	else:
		for s in cart:
			rebuy.append(s)
		for s in shopping:
			rebuy.append(s)
		_drop_cart_inplace()
		shopping = rebuy
		cart.clear()
	if add_dissat > 0.0:
		gain_dissat(add_dissat, "dash")
	else:
		gain_dissat(add_dissat)
	raided = false
	_target_shelf = null
	_bump_list()
	_clear_route()
	state = State.SEEK
	mood = Loc.t("mood.oof")
	_play_dash_ko_hop()
	_dash_stun_left = Tuning.DASH_GUEST_STUN_SEC
	mood = Loc.t("mood.dazed")
	_sync_labels()


func _play_dash_ko_hop() -> void:
	var base := global_position
	if _dash_ko_tween != null:
		_dash_ko_tween.kill()
	_dash_ko_tween = create_tween()
	_dash_ko_tween.tween_property(self, "global_position", base + Vector2(0, -56), 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_dash_ko_tween.tween_property(self, "global_position", base, 0.18).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	_dash_ko_tween.tween_callback(func() -> void: SfxBus.play("sfx_guest_dash_land"))


## Must-deliver: only SKUs still on shopping. Dissatisfaction unchanged. Returns pieces accepted.
func accept_must_deliver(pieces: Array) -> int:
	if is_thief or temp_clerk or pieces.is_empty():
		return 0
	if not can_receive_delivery():
		return 0
	var taken := 0
	for p in pieces:
		var sku := String(p)
		if sku == "":
			continue
		var idx := shopping.find(sku)
		if idx < 0:
			continue
		shopping.remove_at(idx)
		cart.append(sku)
		taken += 1
	if taken <= 0:
		return 0
	_bump_list()
	_target_shelf = null
	_after_delivery_resume()
	_sync_labels()
	return taken


## Force-sell: dump pieces into cart regardless of list. Matching shopping removed; empty → queue.
## Dissatisfaction unchanged. Returns pieces accepted.
func accept_force_sell(pieces: Array) -> int:
	if is_thief or temp_clerk or pieces.is_empty():
		return 0
	if not can_receive_delivery():
		return 0
	var taken := 0
	for p in pieces:
		var sku := String(p)
		if sku == "":
			continue
		cart.append(sku)
		var idx := shopping.find(sku)
		if idx >= 0:
			shopping.remove_at(idx)
		taken += 1
	if taken <= 0:
		return 0
	_bump_list()
	_target_shelf = null
	_after_delivery_resume()
	_sync_labels()
	return taken


## Tossed box hits this guest. Returns items taken into cart from the box.
func accept_toss_box(sku: String, n: int) -> int:
	if is_thief or n <= 0 or sku == "":
		return 0
	var want := 0
	for s in shopping:
		if s == sku:
			want += 1
	if want <= 0:
		return 0
	var take := mini(n, want)
	for _i in take:
		cart.append(sku)
		var idx := shopping.find(sku)
		if idx >= 0:
			shopping.remove_at(idx)
	_bump_list()
	if not temp_clerk:
		dissatisfaction = maxf(0.0, dissatisfaction - float(take) * Tuning.DELIVER_PIECE_DISSAT)
	_target_shelf = null
	if temp_clerk:
		_sku_popup(sku, SkuIcons.KIND_OK)
		_sync_labels()
		return take
	if shopping.is_empty():
		## List completed by toss — go pay; do not linger in THINK「找不到」.
		_try_finish_shopping(Loc.t("mood.thanks_pay"))
	else:
		mood = Loc.t("mood.thanks_bang")
		_resume_seek_after_delivery()
	_sku_popup(sku, SkuIcons.KIND_OK)
	_sync_labels()
	return take


func _after_delivery_resume() -> void:
	if shopping.is_empty():
		_try_finish_shopping(Loc.t("mood.thanks_pay"))
	else:
		mood = Loc.t("mood.thanks_bang")
		_resume_seek_after_delivery()


func _resume_seek_after_delivery() -> void:
	if state == State.THINK or state == State.LINGER or state == State.QUEUE_STALL or state == State.WAITING_CRAFT:
		_leave_stall_queue()
		state = State.SEEK
		_timer = 0.0
		_clear_route()


func apply_toss_reject(sku: String = "") -> void:
	if is_thief:
		return
	if temp_clerk:
		if sku != "":
			_sku_popup(sku, SkuIcons.KIND_BAD)
		_sync_labels()
		return
	gain_dissat(Tuning.TOSS_GUEST_WRONG_DISSAT, "toss_wrong")
	mood = Loc.t("mood.reject_item")
	if sku != "":
		_sku_popup(sku, SkuIcons.KIND_BAD)
	_sync_labels()
	if _game != null:
		_game.note_wrong_deliver(self)


func _scatter_cart(min_r: float, max_r: float) -> void:
	if cart.is_empty() or _game == null:
		if not cart.is_empty():
			cart.clear()
			_bump_list()
		return
	var piles: Array[Dictionary] = Tuning.loot_piles_from_cart(cart)
	cart.clear()
	_bump_list()
	if piles.is_empty():
		return
	if _game:
		_game.spawn_loot_scatter(global_position, piles, min_r, max_r)


## Drop every cart pile at the thief's feet (no flight scatter).
func _drop_cart_inplace() -> void:
	if cart.is_empty() or _game == null:
		if not cart.is_empty():
			cart.clear()
			_bump_list()
		return
	var piles: Array[Dictionary] = Tuning.loot_piles_from_cart(cart)
	cart.clear()
	_bump_list()
	if piles.is_empty():
		return
	if _game:
		_game.spawn_loot_inplace(global_position, piles)


## Pull this guest into a 30s temp job. A second call does not refresh the timer.
func begin_temp_clerk(job: String, reg: Node2D = null) -> void:
	if temp_clerk or is_thief or is_elite:
		return
	var snap: Array[String] = []
	for s in cart:
		snap.append(String(s))
	for s in shopping:
		snap.append(String(s))
	_temp_list = snap
	_temp_locked_dissat = dissatisfaction
	var qreg := _reg()
	if qreg != null and qreg.has_method("dequeue"):
		qreg.dequeue(self)
	_queue_idx = -1
	register = null
	_drop_cart_inplace()
	temp_clerk = true
	temp_role = "cashier" if job == "cashier" and reg != null else "restock"
	temp_register = reg if temp_role == "cashier" else null
	temp_left = TEMP_CLERK_SEC
	_temp_work = 0.0
	_temp_job_cd = 0.0
	_temp_clear_plan()
	_temp_box_n = 0
	_temp_box_sku = ""
	_refresh_temp_held_carton()
	state = State.TEMP
	mood = Loc.t("mood.temp_cashier") if temp_role == "cashier" else Loc.t("mood.temp_restock")
	_target_shelf = null
	_clear_route()
	_list_icons_fp = "\u0001"
	_sync_labels()
	_broadcast_temp_state(true)


func end_temp_clerk() -> void:
	if not temp_clerk:
		return
	_drop_temp_box()
	_drop_cart_inplace()
	shopping.clear()
	for s in _temp_list:
		shopping.append(s)
	cart.clear()
	dissatisfaction = _temp_locked_dissat
	temp_clerk = false
	temp_role = ""
	temp_register = null
	temp_left = 0.0
	_temp_work = 0.0
	state = State.SEEK
	mood = Loc.t("mood.shop")
	_target_shelf = null
	_clear_route()
	_bump_list()
	_list_icons_fp = "\u0001"
	_sync_labels()
	_broadcast_temp_state(false)


func apply_net_temp_state(temp: bool, job: String = "") -> void:
	## Client puppet: presentation only (M2.3 Dark Side).
	if not net_puppet:
		return
	if temp:
		temp_clerk = true
		temp_role = "cashier" if job == "cashier" else "restock"
		state = State.TEMP
		mood = Loc.t("mood.temp_cashier") if temp_role == "cashier" else Loc.t("mood.temp_restock")
	else:
		temp_clerk = false
		temp_role = ""
		state = State.SEEK
		mood = Loc.t("mood.shop")
	_list_icons_fp = "\u0001"
	_sync_labels()


func _broadcast_temp_state(temp: bool) -> void:
	if net_agent_id < 0:
		return
	if not SessionService.is_networked() or not SessionService.is_server():
		return
	SessionService.broadcast_agent_state({
		"id": net_agent_id,
		"temp": temp,
		"role": temp_role if temp else "",
	})


func apply_soothe(keep: float) -> void:
	if is_thief or temp_clerk or state == State.LEAVE:
		return
	dissatisfaction = dissatisfaction * keep


func apply_calm_zone(amount: float) -> void:
	if amount <= 0.0 or is_thief or temp_clerk or state == State.LEAVE:
		return
	dissatisfaction = maxf(0.0, dissatisfaction - amount)


func _tick_temp(delta: float) -> void:
	if bool(_game.asking_early_close()):
		velocity = Vector2.ZERO
		temp_left -= delta
		if temp_left <= 0.0:
			end_temp_clerk()
		return
	if String(_game.get("phase")) == "closed":
		end_temp_clerk()
		if state != State.LEAVE and state != State.FLEE:
			_leave(false)
		return
	temp_left -= delta
	if temp_left <= 0.0:
		end_temp_clerk()
		return
	if _dash_stun_left > 0.0:
		_dash_stun_left = maxf(0.0, _dash_stun_left - delta)
		velocity = Vector2.ZERO
		return
	if temp_role == "cashier":
		_tick_temp_cashier(delta)
	else:
		_tick_temp_restock(delta)


func _tick_temp_cashier(delta: float) -> void:
	var reg := temp_register
	if reg == null or not is_instance_valid(reg):
		velocity = Vector2.ZERO
		return
	if not _follow_to(reg.call("back_position"), delta):
		return
	if _game != null and bool(_game.seat_locks_register(reg)):
		return
	var cust = reg.call("ready_customer") if reg.has_method("ready_customer") else null
	if cust == null:
		_temp_work = 0.0
		return
	if cust.get("is_boss") == true or (cust.has_method("blocks_auto_checkout") and bool(cust.call("blocks_auto_checkout"))):
		_temp_work = 0.0
		_checkout_customer = null
		return
	if _checkout_customer != cust:
		_temp_work = 0.0
		_checkout_customer = cust
	reg.operator_checkout()
	## Instant pay — no Loading Circle (player checkout retune).
	_temp_work = 0.0
	var amount: int = int(cust.call("payout_total")) if cust.has_method("payout_total") else int(cust.call("cart_total"))
	var from_elite: bool = cust.get("is_elite") == true
	SfxBus.play("sfx_checkout_cash_pop2")
	if _game:
		_game._on_paid(amount, from_elite, 0, self)
	if cust.has_method("finish_paid"):
		cust.finish_paid()
	if reg.has_method("dequeue"):
		reg.dequeue(cust)


func _tick_temp_restock(delta: float) -> void:
	if _temp_box_n > 0:
		if _temp_shelf == null or not is_instance_valid(_temp_shelf):
			_drop_temp_box()
			return
		var stand: Vector2 = _game.shelf_stand(_temp_shelf)
		if not _follow_to(stand, delta):
			return
		_temp_work += delta
		if _temp_work < Tuning.restock_seconds(10):
			return
		var placed := int(_temp_shelf.call("add_items", _temp_box_sku, _temp_box_n))
		if placed > 0:
			SfxBus.play("sfx_clerk_stock")
		_temp_box_n -= placed
		_temp_work = 0.0
		if _temp_box_n <= 0:
			_temp_box_sku = ""
			_temp_plan_sku = ""
			_temp_shelf = null
			_refresh_temp_held_carton()
		elif placed == 0:
			_drop_temp_box()
		else:
			_refresh_temp_held_carton()
		return
	if _temp_plan_sku == "" or _temp_shelf == null or not is_instance_valid(_temp_shelf):
		_temp_job_cd -= delta
		if _temp_job_cd > 0.0:
			velocity = Vector2.ZERO
			return
		_temp_job_cd = Tuning.CLERK_JOB_SEARCH_SEC
		var job := _temp_find_job()
		if job.is_empty():
			velocity = Vector2.ZERO
			return
		_temp_shelf = job["shelf"]
		_temp_plan_sku = String(job["sku"])
	var cat := String(_temp_shelf.get("category"))
	var point: Node2D = _game.restock_for(cat)
	if point == null:
		_temp_clear_plan()
		velocity = Vector2.ZERO
		return
	if not _follow_to(point.global_position + Vector2(70, 0), delta):
		return
	var st = _game.get("state")
	if st == null or not st.has_method("consume_stock"):
		_temp_clear_plan()
		return
	var cap_t := int(_temp_shelf.get("capacity"))
	if cap_t <= 0:
		cap_t = Tuning.SHELF_CAP
	var free_t := maxi(0, cap_t - int(_temp_shelf.get("count")))
	var avail_t := int(st.get("stock").get(_temp_plan_sku, 0))
	var n_t := mini(free_t, avail_t)
	if n_t <= 0 or not bool(st.call("consume_stock", _temp_plan_sku, n_t)):
		_temp_clear_plan()
		return
	if _game:
		_game.sync_stock()
	_temp_box_sku = _temp_plan_sku
	_temp_box_n = n_t
	_temp_work = 0.0
	_refresh_temp_held_carton()
	SfxBus.play("sfx_clerk_pull")
	_clear_route()


func _temp_find_job() -> Dictionary:
	var st = _game.get("state")
	if st == null:
		return {}
	var shelves = _game.get("shelves")
	if not (shelves is Array):
		return {}
	var present := {}
	for s in shelves:
		if s == null:
			continue
		var on := String(s.get("sku"))
		if on != "":
			present[on] = true
	var held: Dictionary = _game.restock_holds(self)
	var reserved_sku: Dictionary = held.get("sku", {})
	var reserved_shelf: Dictionary = held.get("shelf", {})
	var best_shelf: Node2D = null
	var best_sku := ""
	var best_d := 99999.0
	var best_empty := false
	for s in shelves:
		if s == null or reserved_shelf.has(s):
			continue
		var cap := int(s.get("capacity"))
		if cap <= 0:
			cap = Tuning.SHELF_CAP
		if int(s.get("count")) >= cap:
			continue
		var sku := String(s.get("sku"))
		var pick := ""
		var is_empty := sku == ""
		if is_empty:
			pick = _temp_missing_sku(String(s.get("category")), present, reserved_sku, st)
		elif int(st.get("stock").get(sku, 0)) > 0 and not reserved_sku.has(sku):
			pick = sku
		if pick == "":
			continue
		var d := global_position.distance_squared_to(s.global_position)
		var better := best_shelf == null
		if not better and is_empty != best_empty:
			better = is_empty
		elif not better and d < best_d:
			better = true
		if better:
			best_shelf = s
			best_sku = pick
			best_d = d
			best_empty = is_empty
	if best_shelf == null:
		return {}
	return {"shelf": best_shelf, "sku": best_sku}


func _temp_missing_sku(category: String, present: Dictionary, reserved: Dictionary, st) -> String:
	var developed = st.get("developed")
	var stock = st.get("stock")
	if not (developed is Dictionary) or not (stock is Dictionary):
		return ""
	for sku in Tuning.skus_for(category):
		if not developed.has(sku):
			continue
		if st.has_method("is_for_sale") and not st.is_for_sale(sku):
			continue
		if present.has(sku) or reserved.has(sku):
			continue
		if int(stock.get(sku, 0)) <= 0:
			continue
		return sku
	return ""


func _temp_clear_plan() -> void:
	_temp_plan_sku = ""
	_temp_shelf = null


func _refresh_temp_held_carton() -> void:
	BoxFaceplate.sync_held_carton(self, _temp_box_sku, _temp_box_n)


func _drop_temp_box() -> void:
	var n := _temp_box_n
	var sku := _temp_box_sku
	_temp_box_n = 0
	_temp_box_sku = ""
	_temp_plan_sku = ""
	_temp_shelf = null
	_temp_work = 0.0
	_refresh_temp_held_carton()
	if n <= 0 or sku == "" or _game == null:
		return
	var piles: Array = [{"sku": sku, "n": n}]
	if _game:
		_game.spawn_loot_inplace(global_position, piles)


func _begin_flee(dir: Vector2, flee_mood: String) -> void:
	_broadcast_fight_clear(true)
	_notify_unoccupy()
	state = State.FLEE
	## Recount after state flip so is_active_thief() is false.
	if is_thief and _game:
		_game.note_thief_active_changed()
	_flee_dir = dir.normalized() if dir.length_squared() > 0.01 else Vector2.UP
	_flee_left = 0.55
	collision_layer = 0
	collision_mask = 0
	mood = flee_mood
	z_index = 8
	_clear_route()


func _broadcast_fight_clear(caught: bool) -> void:
	## Tell clients to unlock seats mashed against this presentation thief.
	if not is_thief or net_agent_id < 0:
		return
	if not SessionService.is_networked() or not SessionService.is_server():
		return
	SessionService.broadcast_agent_state({
		"id": net_agent_id,
		"fight_clear": true,
		"caught": caught,
	})


func _tick_flee(delta: float) -> void:
	_flee_left -= delta
	velocity = _flee_dir * 520.0
	move_and_slide()
	rotation += delta * 14.0
	if _flee_left <= 0.0:
		queue_free()


func _tick_elite_affixes(delta: float, td: float) -> void:
	if has_elite_affix("incite"):
		_elite_incite(td)
	for affix in _elite_affix_cd.keys():
		_elite_affix_cd[affix] = float(_elite_affix_cd[affix]) - td
	_elite_try_cd_affix("smash_shelf", _elite_try_smash_shelf)
	_elite_try_cd_affix("ruck_cart", _elite_try_ruck_cart)
	_elite_try_cd_affix("drive_off", _elite_try_drive_off)
	_elite_try_cd_affix("litterbug", _elite_try_litter)


func _elite_try_cd_affix(affix: String, fn: Callable) -> void:
	if not has_elite_affix(affix):
		return
	if float(_elite_affix_cd.get(affix, 0.0)) > 0.0:
		return
	if bool(fn.call()):
		_elite_affix_cd[affix] = randf_range(Tuning.ELITE_AFFIX_CD_MIN, Tuning.ELITE_AFFIX_CD_MAX)
	else:
		## Not in contact / no target — retry soon without burning full CD.
		_elite_affix_cd[affix] = 0.75


func _elite_incite(td: float) -> void:
	if _game == null:
		return
	var rate := Tuning.elite_incite_per_sec(elite_effect_lv("incite"))
	var r := Tuning.ELITE_INCITE_RADIUS
	var near: Array = _game.customers_in_radius(global_position, r * r)
	for c in near:
		if c == null or c == self or not is_instance_valid(c):
			continue
		if c.get("is_thief") or c.get("is_elite"):
			continue
		var st_v = c.get("state")
		if st_v == null:
			continue
		var st := int(st_v)
		## Affect queue; ignore leaving / fleeing.
		if st == State.LEAVE or st == State.FLEE:
			continue
		## Aura still reaches a temp clerk; the locked number does not move.
		if c.get("temp_clerk"):
			continue
		if c.has_method("gain_dissat"):
			c.gain_dissat(rate * td)


func _elite_contact_shelf() -> Node2D:
	if _game == null:
		return null
	var shelf: Node2D = _game.nearest_shelf(global_position)
	if shelf == null:
		return null
	if global_position.distance_to(shelf.global_position) > Tuning.ELITE_CONTACT_DIST + 40.0:
		## Also accept stand distance (facing aisle).
		if _game:
			var stand: Vector2 = _game.shelf_stand(shelf)
			if global_position.distance_to(stand) > Tuning.ELITE_CONTACT_DIST + 12.0:
				return null
		else:
			return null
	return shelf


func _elite_try_smash_shelf() -> bool:
	var shelf := _elite_contact_shelf()
	if shelf == null or not shelf.has_method("smash_fraction"):
		return false
	if int(shelf.get("count")) <= 0:
		return false
	var frac := Tuning.elite_smash_pct(elite_effect_lv("smash_shelf"))
	var pile: Dictionary = shelf.call("smash_fraction", frac)
	if pile.is_empty():
		return false
	if _game:
		_game.spawn_dropped_box(global_position + Vector2(randf_range(-12, 12), 8), String(pile["sku"]), int(pile["n"]))
	mood = Loc.t("mood.affix.smash")
	return true


func _elite_nearby_normal_guest() -> Node:
	if _game == null:
		return null
	var r := Tuning.ELITE_CONTACT_DIST + 16.0
	var near: Array = _game.customers_in_radius(global_position, r * r)
	var best: Node = null
	var best_d := 1.0e12
	for c in near:
		if c == null or c == self or not is_instance_valid(c):
			continue
		if c.get("is_thief") or c.get("is_elite"):
			continue
		var st_v = c.get("state")
		if st_v == null:
			continue
		var st := int(st_v)
		if st == State.LEAVE or st == State.FLEE or st == State.FIGHT:
			continue
		var d: float = global_position.distance_squared_to((c as Node2D).global_position)
		if d < best_d:
			best_d = d
			best = c
	return best


func _elite_try_ruck_cart() -> bool:
	var victim = _elite_nearby_normal_guest()
	if victim == null or not victim.has_method("elite_ruck_cart"):
		return false
	var pct := Tuning.elite_ruck_pct(elite_effect_lv("ruck_cart"))
	if bool(victim.call("elite_ruck_cart", pct)):
		mood = Loc.t("mood.affix.basket")
		return true
	return false


func _elite_try_drive_off() -> bool:
	var victim = _elite_nearby_normal_guest()
	if victim == null or not victim.has_method("elite_drive_off"):
		return false
	var add := Tuning.elite_drive_dissat(elite_effect_lv("drive_off"))
	victim.call("elite_drive_off", add)
	mood = Loc.t("mood.affix.drive")
	return true


func _elite_try_litter() -> bool:
	if _game == null:
		return false
	## Prefer a spot slightly ahead on open floor.
	var at := global_position + Vector2(randf_range(-18, 18), randf_range(10, 28))
	var pool: Array[String] = Tuning.elite_litter_pool(elite_lv)
	if pool.is_empty():
		return false
	var dtype := pool[randi() % pool.size()]
	if bool(_game.spawn_dirt_at(at, dtype)):
		mood = Loc.t("mood.affix.dirt")
		return true
	return false


func _tick_elite_passive_wander(delta: float) -> void:
	_elite_wander_cd -= delta
	if _elite_wander_cd <= 0.0 or _elite_wander_goal == Vector2.ZERO:
		_elite_wander_goal = _pick_boss_wander_point() if is_boss else _pick_elite_wander_point()
		## Boss retargets often so they cover more of the shop.
		_elite_wander_cd = randf_range(0.45, 1.1) if is_boss else randf_range(2.0, 4.0)
		_clear_route()
	mood = Loc.t("mood.affix.idle")
	if _follow_to(_elite_wander_goal, delta):
		_elite_wander_cd = 0.0


func _pick_elite_wander_point() -> Vector2:
	if _game:
		var p: Vector2 = _game.random_shelf_stand()
		if p != Vector2.ZERO:
			return p
	if _game:
		return _game.inside_pos() + Vector2(randf_range(-80, 80), randf_range(-60, 60))
	return global_position + Vector2(randf_range(-40, 40), randf_range(-40, 40))


func _pick_boss_wander_point() -> Vector2:
	## Mix shelf stands, registers, door／aisle samples — prefer a far goal.
	var cands: Array[Vector2] = []
	if _game == null:
		return global_position + Vector2(randf_range(-80, 80), randf_range(-80, 80))
	var shelves = _game.get("shelves")
	if shelves is Array:
		for s in shelves:
			if s == null or not is_instance_valid(s):
				continue
			var stand: Vector2 = _game.shelf_stand(s)
			if stand != Vector2.ZERO:
				cands.append(stand)
	var cashiers = _game.get("cashiers")
	if cashiers is Array:
		for reg in cashiers:
			if reg == null or not is_instance_valid(reg):
				continue
			if reg.has_method("slot_position"):
				cands.append(reg.call("slot_position", 0))
			elif reg.has_method("back_position"):
				cands.append(reg.call("back_position"))
			else:
				cands.append(reg.global_position + Vector2(0, 48))
	var origin: Vector2 = _game.FLOOR_ORIGIN
	var size: Vector2 = _game.FLOOR_SIZE
	var inset := 64.0
	cands.append(origin + Vector2(inset, inset))
	cands.append(origin + Vector2(size.x - inset, inset))
	cands.append(origin + Vector2(size.x - inset, size.y - inset))
	cands.append(origin + Vector2(inset, size.y - inset))
	cands.append(origin + Vector2(size.x * 0.5, size.y * 0.5))
	cands.append(_game.inside_pos())
	cands.append(_game.door_pos() + Vector2(0, 48))
	## A few random aisle samples across the floor.
	for _i in 4:
		cands.append(origin + Vector2(
			randf_range(inset, maxf(inset + 1.0, size.x - inset)),
			randf_range(inset, maxf(inset + 1.0, size.y - inset))
		))
	if cands.is_empty():
		return _pick_elite_wander_point()
	## Prefer farther points so the boss crosses the shop instead of circling one aisle.
	var best: Vector2 = cands[0]
	var best_d := -1.0
	var scored: Array[Dictionary] = []
	for p in cands:
		var d := global_position.distance_squared_to(p)
		scored.append({"p": p, "d": d})
		if d > best_d:
			best_d = d
			best = p
	scored.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["d"]) > float(b["d"]))
	var top_n := mini(6, scored.size())
	if top_n <= 0:
		return best
	return scored[randi() % top_n]["p"]


## Called by another elite: drop a fraction of cart in place; list unchanged (rebuy).
func elite_ruck_cart(pct: float) -> bool:
	if is_thief or is_elite or cart.is_empty():
		return false
	if state == State.LEAVE or state == State.FLEE or state == State.FIGHT:
		return false
	var n := cart.size()
	var drop_n: int
	if pct >= 0.999:
		drop_n = n
	else:
		drop_n = int(floor(float(n) * pct))
		drop_n = clampi(maxi(1, drop_n), 0, n)
	if drop_n <= 0:
		return false
	var dropped: Array[String] = []
	for _i in drop_n:
		dropped.append(cart.pop_back())
	## Put dropped SKUs back onto shopping (list identity unchanged overall).
	for s in dropped:
		shopping.append(s)
	var piles: Array[Dictionary] = Tuning.loot_piles_from_cart(dropped)
	if _game and not piles.is_empty():
		_game.spawn_loot_inplace(global_position, piles)
	if _reg():
		_reg().dequeue(self)
	_target_shelf = null
	_bump_list()
	_clear_route()
	if state == State.TO_CASHIER or state == State.QUEUE or state == State.PAYING:
		state = State.SEEK
	mood = Loc.t("mood.basket_hit")
	_sync_labels()
	return true


## Called by another elite: add dissatisfaction only; drop cart if reaches 100.
func elite_drive_off(add: float) -> void:
	if is_thief or is_elite:
		return
	if state == State.LEAVE or state == State.FLEE or state == State.FIGHT:
		return
	gain_dissat(add, "drive_off")
	mood = Loc.t("mood.chased")
	if dissatisfaction >= Tuning.DISSAT_MAX:
		_drop_cart_inplace()
	_sync_labels()


func _roll_list() -> Array[String]:
	var pool: Array[String] = _sellable_pool_for_roll()
	if pool.is_empty():
		return []
	var lo := Tuning.LIST_MIN
	var hi := Tuning.LIST_MAX
	if is_thief:
		lo = Tuning.THIEF_LIST_MIN
		hi = Tuning.THIEF_LIST_MAX
	elif _game:
		var bounds: Vector2i = _game.customer_list_bounds()
		lo = bounds.x
		hi = bounds.y
	var n := randi_range(lo, hi)
	if not is_elite:
		n = mini(n, Tuning.LIST_HARD_MAX)
	else:
		## Baseline = what a normal guest would draw, then × level mult (may exceed 15).
		n = int(ceil(float(n) * Tuning.elite_list_mult(elite_lv)))
	return _fill_list_from_pool(pool, n + _shopping_list_bonus)


func _roll_list_n(n: int) -> Array[String]:
	var pool: Array[String] = _sellable_pool_for_roll()
	if pool.is_empty():
		return []
	return _fill_list_from_pool(pool, maxi(1, n))


## Thieves never roll cooked SKUs (no cooked-stall queue).
func _sellable_pool_for_roll() -> Array[String]:
	var pool: Array[String] = []
	if _game:
		pool = _game.sellable()
	if not is_thief:
		return pool
	var dry: Array[String] = []
	for sku in pool:
		if Tuning.category_of(String(sku)) != Tuning.CAT_COOKED:
			dry.append(String(sku))
	return dry


func _fill_list_from_pool(pool: Array[String], n: int) -> Array[String]:
	var out: Array[String] = []
	if pool.is_empty() or n <= 0:
		return out
	var historic := PlaceShell.uses_historic_place_shell(_guest_state())
	for _i in n:
		out.append(_pick_sku_from_pool(pool, historic))
	return out


func _pick_sku_from_pool(pool: Array[String], historic_cooked_downweight: bool) -> String:
	if not historic_cooked_downweight or pool.size() <= 1:
		return pool[randi() % pool.size()]
	var total := 0.0
	var weights: Array[float] = []
	weights.resize(pool.size())
	for i in pool.size():
		var sku := String(pool[i])
		var w := 1.0
		if Tuning.category_of(sku) == Tuning.CAT_COOKED:
			w = Tuning.HISTORIC_COOKED_LIST_WEIGHT
		weights[i] = w
		total += w
	if total <= 0.0:
		return pool[randi() % pool.size()]
	var roll := randf() * total
	var acc := 0.0
	for i in pool.size():
		acc += weights[i]
		if roll <= acc:
			return String(pool[i])
	return String(pool[pool.size() - 1])


func _build_visual() -> void:
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(22, 22)
	shape.shape = rect
	add_child(shape)
	_body = Vox.animated(_model_id)
	add_child(_body)
	_mood_label = Label.new()
	_mood_label.position = Vector2(-72, -126)
	UiFont.apply_label(_mood_label, UiFont.WORLD)
	_mood_label.add_theme_color_override("font_color", Color("7ecbff"))
	_mood_label.add_theme_color_override("font_outline_color", Color("121212"))
	_mood_label.add_theme_constant_override("outline_size", 6)
	add_child(_mood_label)
	_list_label = Label.new()
	_list_label.position = Vector2(-80, -52)
	UiFont.apply_label(_list_label, UiFont.WORLD)
	_list_label.add_theme_color_override("font_color", Color("ffe566"))
	_list_label.add_theme_color_override("font_outline_color", Color("121212"))
	_list_label.add_theme_constant_override("outline_size", 6)
	## Guests and thieves use the pictogram list; text label stays as a hidden fallback.
	_list_label.visible = false
	add_child(_list_label)
	_list_icons = Node2D.new()
	_list_icons.name = "ListIcons"
	## Above the head, under the mood line. Larger pictograms need the extra lift.
	_list_icons.position = Vector2(0, -84)
	_list_icons.z_index = 3
	add_child(_list_icons)
	_request_bubble = Node2D.new()
	_request_bubble.name = "RequestBubble"
	_request_bubble.position = Vector2(0, -118)
	_request_bubble.z_index = 4
	_request_bubble.visible = false
	add_child(_request_bubble)
	var bubble := Sprite2D.new()
	bubble.texture = REQUEST_BUBBLE_TEX
	bubble.centered = true
	bubble.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	bubble.scale = Vector2(0.72, 0.72)
	_request_bubble.add_child(bubble)
	_request_sku_spr = Sprite2D.new()
	_request_sku_spr.centered = true
	_request_sku_spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	## Sit in the white oval; tail hangs below-right.
	_request_sku_spr.position = Vector2(-2, -6)
	_request_sku_spr.scale = Vector2(1.35, 1.35)
	_request_bubble.add_child(_request_sku_spr)
	_dissat_track = ColorRect.new()
	_dissat_track.size = Vector2(28, 4)
	_dissat_track.position = Vector2(-14, 14)
	_dissat_track.color = Color("1b2420")
	add_child(_dissat_track)
	if is_thief:
		_dissat_track.visible = false
	_bar = ColorRect.new()
	_bar.size = Vector2(28, 4)
	_bar.position = Vector2(-14, 14)
	_bar.color = Color("2a9d8f")
	add_child(_bar)
	_hp_track = ColorRect.new()
	_hp_track.size = Vector2(40, 6)
	_hp_track.position = Vector2(-20, -108)
	_hp_track.color = Color("1b2420")
	_hp_track.visible = false
	add_child(_hp_track)
	_hp_bar = ColorRect.new()
	_hp_bar.size = Vector2(40, 6)
	_hp_bar.position = Vector2(-20, -108)
	_hp_bar.color = Color("c0392b")
	_hp_bar.visible = false
	add_child(_hp_bar)
	_timer_lab = Label.new()
	_timer_lab.position = Vector2(-18, -132)
	_timer_lab.visible = false
	UiFont.apply_label(_timer_lab, UiFont.WORLD)
	_timer_lab.add_theme_color_override("font_color", Color("f4d35e"))
	_timer_lab.add_theme_color_override("font_outline_color", Color("121212"))
	_timer_lab.add_theme_constant_override("outline_size", 6)
	add_child(_timer_lab)
	if is_thief:
		_bar.visible = false


func _visual_anim() -> String:
	if state == State.FIGHT:
		return "fight"
	if state == State.FLEE:
		return "fly" if is_thief else "leave"
	if state == State.LEAVE:
		return "leave"
	if not is_thief and dissatisfaction > Tuning.DISSAT_MAX * 0.7 and velocity.length() <= 8.0:
		return "angry"
	if velocity.length() > 8.0:
		return "walk"
	return "idle"


## Public alias for hosts that still call `_refresh_labels` (e.g. fight tick).
func _refresh_labels() -> void:
	_sync_labels()


func _bump_list() -> void:
	_list_rev += 1
	_broadcast_shopping_state()


func _broadcast_shopping_state() -> void:
	## Host absolute shopping snapshot for client pictogram chrome (M2.7).
	if net_puppet or net_agent_id < 0:
		return
	if not SessionService.is_networked() or not SessionService.is_server():
		return
	SessionService.broadcast_agent_state({
		"id": net_agent_id,
		"shopping": shopping.duplicate(),
	})


func _list_label_text() -> String:
	if _list_rev == _list_rev_drawn:
		return _list_cache
	var bits: PackedStringArray = []
	for sku in shopping:
		bits.append(Tuning.sku_name(sku))
	var line := ""
	if is_thief:
		var loot: PackedStringArray = []
		for sku in cart:
			loot.append(Tuning.sku_name(sku))
		line = Loc.t("mood.thief") + ("、".join(bits) if bits.size() else Loc.t("mood.looted") + ("、".join(loot) if loot.size() else Loc.t("mood.empty_handed")))
	else:
		line = "、".join(bits) if bits.size() else Loc.t("mood.list_done")
		if is_elite:
			line = Loc.t("mood.elite_lv", [elite_lv]) + line
		if raided:
			line += Loc.t("mood.taken_n", [cart.size()])
	_list_cache = line
	_list_rev_drawn = _list_rev
	return line


func _notify_unoccupy() -> void:
	if is_thief:
		return
	if not _occupy_counted or _game == null:
		return
	_occupy_counted = false
	if _game:
		_game.note_customer_occupy_changed(self, false)


func _sku_popup(sku: String, kind: String) -> void:
	if sku == "" or _game == null:
		return
	var parent: Node = _game.get("_world") if _game.get("_world") != null else get_parent()
	if parent == null:
		parent = self
	SkuPopup.play(parent, global_position + Vector2(0, -96), sku, kind)


func _sync_list_icons() -> void:
	if _list_icons == null:
		return
	if temp_clerk:
		_list_icons.visible = false
		return
	## While requesting craft, speech bubble carries the SKU — hide pictogram row.
	if state == State.WAITING_CRAFT:
		_list_icons.visible = false
		return
	## Guests and thieves: pending shopping as pictograms. Empty list hides the row.
	_list_icons.visible = true
	var bits: PackedStringArray = []
	for sku in shopping:
		bits.append(String(sku))
	var fp := "|".join(bits)
	if fp == _list_icons_fp:
		return
	_list_icons_fp = fp
	for c in _list_icons.get_children():
		c.queue_free()
	if shopping.is_empty():
		return
	var gap := 40.0
	var total_w := gap * float(maxi(shopping.size() - 1, 0))
	var x0 := -total_w * 0.5
	for i in shopping.size():
		var sku := String(shopping[i])
		var px := 40.0 if i == 0 else 32.0
		var pos := Vector2(x0 + gap * float(i), 0)
		if i == 0:
			## Current seek — size + under-bar only; keep true SKU_COLOR (same as shelf/HUD).
			var bar := Polygon2D.new()
			bar.color = Color("f4d35e", 0.4)
			var half := px * 0.55
			bar.polygon = PackedVector2Array([
				Vector2(-half, half * 0.55),
				Vector2(half, half * 0.55),
				Vector2(half, half * 0.85),
				Vector2(-half, half * 0.85),
			])
			bar.position = pos
			_list_icons.add_child(bar)
		var spr := SkuIcons.make_sprite(sku, px)
		spr.position = pos
		_list_icons.add_child(spr)


func _sync_request_bubble() -> void:
	if _request_bubble == null or _request_sku_spr == null:
		return
	var show := state == State.WAITING_CRAFT and not shopping.is_empty() and not temp_clerk
	if not show:
		_request_bubble.visible = false
		_request_sku_shown = "\u0001"
		return
	var sku := String(shopping[0])
	_request_bubble.visible = true
	if sku == _request_sku_shown:
		return
	_request_sku_shown = sku
	_request_sku_spr.texture = SkuIcons.texture(sku)


func _sync_labels() -> void:
	_sync_list_icons()
	_sync_request_bubble()
	var list_txt := _list_label_text()
	if _list_label and list_txt != _shown_list:
		_shown_list = list_txt
		_list_label.text = list_txt
	if _mood_label and mood != _shown_mood:
		_shown_mood = mood
		_mood_label.text = mood
	if temp_clerk:
		if _dissat_track:
			_dissat_track.visible = false
		if _bar:
			_bar.visible = false
	elif _bar and not is_thief:
		if _dissat_track:
			_dissat_track.visible = true
		_bar.visible = true
		var t := clampf(dissatisfaction / Tuning.DISSAT_MAX, 0.0, 1.0)
		var bar_w := snappedf(28.0 * (1.0 - t), 0.5)
		var t_q := snappedf(t, 0.02)
		if not is_equal_approx(bar_w, _shown_bar_w):
			_shown_bar_w = bar_w
			_bar.size.x = bar_w
		if not is_equal_approx(t_q, _shown_bar_t):
			_shown_bar_t = t_q
			var green := Color("2a9d8f")
			var yellow := Color("e8c36a")
			var red := Color("c45c26")
			_bar.color = green.lerp(yellow, t_q / 0.5) if t_q < 0.5 else yellow.lerp(red, (t_q - 0.5) / 0.5)
	if _hp_bar:
		var fighting := state == State.FIGHT
		if fighting != _shown_fighting:
			_shown_fighting = fighting
			_hp_track.visible = fighting
			_hp_bar.visible = fighting
			if _timer_lab:
				_timer_lab.visible = fighting
		if fighting:
			var timer_txt := "%.1f" % fight_left
			if _timer_lab and timer_txt != _shown_timer:
				_shown_timer = timer_txt
				_timer_lab.text = timer_txt
			var hp_w := snappedf(40.0 * clampf(fight_hp / 100.0, 0.0, 1.0), 0.5)
			if not is_equal_approx(hp_w, _shown_hp_w):
				_shown_hp_w = hp_w
				_hp_bar.size.x = hp_w
	if _body:
		var tint := Color.WHITE
		if is_elite:
			tint = Color(1.0, 0.55, 0.95)
		if is_thief and state == State.FIGHT:
			tint = Color(1.0, 0.45, 0.5)
		elif not is_thief and not is_elite and dissatisfaction > Tuning.DISSAT_MAX * 0.7:
			tint = Color(1.0, 0.62, 0.4)
		elif is_elite and dissatisfaction > Tuning.DISSAT_MAX * 0.7:
			tint = Color(1.0, 0.4, 0.75)
		if tint != _shown_tint:
			_shown_tint = tint
			_body.modulate = tint
		var face_v := velocity if velocity.length() > 8.0 else Vector2.DOWN
		var prev_k := int(_body.get_meta("vox_anim_facing", _shown_facing)) if _body is AnimatedSprite2D else _shown_facing
		var facing := Vox.k_from_facing_stable(face_v, prev_k) if _body is AnimatedSprite2D else Vox.k_from_facing(face_v)
		var anim := _visual_anim()
		var anim_key := "%s_%d" % [anim, facing]
		if _body is AnimatedSprite2D:
			if facing != _shown_facing or anim_key != String(_body.get_meta("shown_anim", "")):
				_shown_facing = facing
				_body.set_meta("shown_anim", anim_key)
				Vox.play_anim(_body as AnimatedSprite2D, _model_id, anim, face_v)
		elif _body is Sprite2D and facing != _shown_facing:
			_shown_facing = facing
			Vox.apply(_body as Sprite2D, _model_id, facing)
