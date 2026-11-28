extends RefCounted
## Story progression mutations. Fields live on GameState (#161).

const StoryRules = preload("res://scripts/story/story_rules.gd")
const TaskCatalog = preload("res://scripts/session/task_catalog.gd")
const ThemeStoreSnapshot = preload("res://scripts/session/theme_store_snapshot.gd")
const BranchRules = preload("res://scripts/session/branch_rules.gd")


static func begin_story(state) -> void:
	if state == null:
		return
	state.story_slot = StoryRules.SLOT_PROLOGUE
	state.story_blocked = false
	if not (state.story_flags is Dictionary):
		state.story_flags = {}
	if not (state.theme_run_flags is Dictionary):
		state.theme_run_flags = {}
	if not (state.completed_story_packs is Array):
		state.completed_story_packs = []
	## Origin shop while on prologue／ch1／ch2.
	if String(state.active_theme_id) == "":
		state.active_theme_id = BranchRules.ORIGIN_ID


static func clear_story(state) -> void:
	if state == null:
		return
	state.story_slot = ""
	state.story_blocked = false
	state.story_flags = {}
	state.theme_run_flags = {}
	state.completed_story_packs = []


static func set_blocked(state, blocked: bool) -> void:
	if state == null:
		return
	state.story_blocked = bool(blocked)


static func mark_flag(state, key: String, value: bool = true) -> void:
	if state == null:
		return
	if not (state.story_flags is Dictionary):
		state.story_flags = {}
	state.story_flags[String(key)] = bool(value)


static func mark_placeholder_clear(state, slot: String) -> void:
	match String(slot):
		StoryRules.SLOT_PROLOGUE:
			mark_flag(state, StoryRules.FLAG_PROLOGUE_BOSS_CLEARED, true)
		StoryRules.SLOT_CHAPTER_01:
			mark_flag(state, StoryRules.FLAG_CH01_PLACEHOLDER, true)
		StoryRules.SLOT_CHAPTER_02:
			mark_flag(state, StoryRules.FLAG_CH02_PLACEHOLDER, true)
		_:
			pass


static func note_completed_pack(state, pack_id: String) -> void:
	if state == null:
		return
	var pid := String(pack_id)
	if pid == "":
		return
	if not (state.completed_story_packs is Array):
		state.completed_story_packs = []
	if not StoryRules.pack_completed(state.completed_story_packs, pid):
		state.completed_story_packs.append(pid)


## Scan seat bags; if every task id of pack is done, record pack completion.
static func sync_completed_packs_from_tasks(state, tasks_save: Dictionary = {}) -> void:
	if state == null:
		return
	var bags = tasks_save
	if bags.is_empty() and state.active_tasks_by_seat is Dictionary:
		bags = state.active_tasks_by_seat
	_try_note_pack(state, bags, StoryRules.PACK_PROLOGUE_MONEY)


static func _try_note_pack(state, bags: Dictionary, pack_id: String) -> void:
	var pack: Dictionary = TaskCatalog.pack_by_id(pack_id)
	if pack.is_empty():
		return
	var tasks = pack.get("tasks", [])
	if not (tasks is Array) or tasks.is_empty():
		return
	var need: Array[String] = []
	for t in tasks:
		if t is Dictionary:
			var tid := String(t.get("id", ""))
			if tid != "":
				need.append(tid)
	if need.is_empty():
		return
	## Prefer seat 0; fall back to any seat that has the rows.
	var bag: Array = []
	if bags.has("0") and bags["0"] is Array:
		bag = bags["0"]
	else:
		for key in bags.keys():
			if bags[key] is Array and not (bags[key] as Array).is_empty():
				bag = bags[key]
				break
	for tid in need:
		if not _bag_task_done(bag, tid):
			return
	note_completed_pack(state, pack_id)


static func _bag_task_done(bag: Array, task_id: String) -> bool:
	for row in bag:
		if not (row is Dictionary):
			continue
		var task: Dictionary = row.get("task", {})
		if String(task.get("id", "")) != task_id:
			continue
		return String(row.get("status", "")) == "done"
	return false


static func is_slot_complete(state) -> bool:
	if state == null:
		return false
	var slot := String(state.story_slot)
	var flags: Dictionary = state.story_flags if state.story_flags is Dictionary else {}
	var packs: Array = state.completed_story_packs if state.completed_story_packs is Array else []
	var cleared: Array = state.themes_cleared if state.themes_cleared is Array else []
	match slot:
		StoryRules.SLOT_PROLOGUE:
			return (
				StoryRules.pack_completed(packs, StoryRules.PACK_PROLOGUE_MONEY)
				and StoryRules.flag_true(flags, StoryRules.FLAG_PROLOGUE_BOSS_CLEARED)
			)
		StoryRules.SLOT_CHAPTER_01:
			return StoryRules.flag_true(flags, StoryRules.FLAG_CH01_PLACEHOLDER)
		StoryRules.SLOT_CHAPTER_02:
			return StoryRules.flag_true(flags, StoryRules.FLAG_CH02_PLACEHOLDER)
		StoryRules.SLOT_CHAPTER_03:
			return StoryRules.theme_cleared(cleared, StoryRules.THEME_HISTORIC)
		StoryRules.SLOT_THEME_SELECT, StoryRules.SLOT_DAILY_LOOP, "":
			return false
		_:
			return false


## Returns true if story_slot changed.
static func try_advance(state) -> bool:
	if state == null:
		return false
	if not StoryRules.is_story_active(String(state.story_slot)):
		return false
	if bool(state.story_blocked):
		return false
	var slot := String(state.story_slot)
	## theme_select waits for bind_theme — never auto-advance.
	if slot == StoryRules.SLOT_THEME_SELECT:
		return false
	if slot == StoryRules.SLOT_DAILY_LOOP:
		## Progress cap (#170) — interface only.
		return false
	if not is_slot_complete(state):
		return false
	var nxt := StoryRules.next_slot(slot)
	if nxt == "":
		return false
	_enter_slot(state, nxt)
	return true


static func try_advance_after_settle(state, tasks_save: Dictionary = {}) -> bool:
	if state == null:
		return false
	sync_completed_packs_from_tasks(state, tasks_save)
	return try_advance(state)


static func can_bind_theme(state, theme_id: String) -> bool:
	if state == null:
		return false
	return StoryRules.can_bind_theme(String(state.story_slot), theme_id)


static func bind_theme(state, theme_id: String) -> String:
	if state == null:
		return "no_state"
	var tid := String(theme_id)
	if not can_bind_theme(state, tid):
		return "cannot_bind"
	## Ensure a theme-store snapshot exists (empty shop shell).
	if not (state.theme_stores is Dictionary):
		state.theme_stores = {}
	ThemeStoreSnapshot.write_back_active(state)
	if not state.theme_stores.has(tid) or not (state.theme_stores[tid] is Dictionary) or (state.theme_stores[tid] as Dictionary).is_empty():
		## Fresh theme shop from current origin-ish defaults packed as empty template.
		var shell: Dictionary = ThemeStoreSnapshot.pack_from_state(state)
		## Clear layout／stock for a new theme store opening.
		shell["placed"] = []
		shell["owned"] = {}
		shell["stock"] = {}
		shell["developed"] = {"can": true}
		shell["for_sale"] = {"can": true}
		shell["clerks"] = []
		shell["shop_scale"] = 1
		shell["grid_w"] = 10
		shell["grid_h"] = 10
		state.theme_stores[tid] = ThemeStoreSnapshot.normalize_theme_store(shell)
	var err := ThemeStoreSnapshot.switch_active(state, tid)
	if err != "":
		return err
	state.active_theme_id = tid
	_enter_slot(state, StoryRules.SLOT_CHAPTER_03)
	return ""


static func _enter_slot(state, slot: String) -> void:
	var prev := String(state.story_slot)
	state.story_slot = String(slot)
	## Leaving prologue：drop scenario-8 test pack override so later slots are not re-attached.
	if prev == StoryRules.SLOT_PROLOGUE and String(slot) != StoryRules.SLOT_PROLOGUE:
		if String(state.task_test_mode) == "pack" and String(state.task_test_pack_id) == StoryRules.PACK_PROLOGUE_MONEY:
			state.task_test_mode = "off"
	match String(slot):
		StoryRules.SLOT_CHAPTER_02:
			## Fixed break theme content id (UI／events later).
			if String(state.active_theme_id) == "" or String(state.active_theme_id) == BranchRules.ORIGIN_ID:
				pass
			## Mark theme_break as active content for ch2 without switching store snapshot.
			if not (state.theme_run_flags is Dictionary):
				state.theme_run_flags = {}
			state.theme_run_flags["active_content_theme"] = StoryRules.THEME_BREAK
		StoryRules.SLOT_THEME_SELECT:
			if not (state.theme_run_flags is Dictionary):
				state.theme_run_flags = {}
			state.theme_run_flags["awaiting_theme_select"] = true
		StoryRules.SLOT_CHAPTER_03:
			if state.theme_run_flags is Dictionary:
				state.theme_run_flags.erase("awaiting_theme_select")
		StoryRules.SLOT_DAILY_LOOP:
			## #170 progress cap hook — no-op.
			pass
		_:
			pass


## TEST_TOOLS: mark current-slot placeholder complete and try advance once.
static func debug_force_advance(state) -> String:
	if state == null:
		return "no_state"
	var slot := String(state.story_slot)
	if not StoryRules.is_story_active(slot):
		return "inactive"
	if slot == StoryRules.SLOT_THEME_SELECT:
		return "use_bind_theme"
	if slot == StoryRules.SLOT_DAILY_LOOP:
		return "daily_loop"
	## Ensure prologue pack recorded when forcing past prologue.
	if slot == StoryRules.SLOT_PROLOGUE:
		note_completed_pack(state, StoryRules.PACK_PROLOGUE_MONEY)
	if slot == StoryRules.SLOT_CHAPTER_03:
		if not (state.themes_cleared is Array):
			state.themes_cleared = []
		if not StoryRules.theme_cleared(state.themes_cleared, StoryRules.THEME_HISTORIC):
			state.themes_cleared.append(StoryRules.THEME_HISTORIC)
	mark_placeholder_clear(state, slot)
	if bool(state.story_blocked):
		return "blocked"
	if try_advance(state):
		return ""
	return "not_advanced"
