extends RefCounted
## TEST_TOOLS story progression debug actions (#161). Keep prep_menu thin.

const StoryState = preload("res://scripts/story/story_state.gd")
const StoryRules = preload("res://scripts/story/story_rules.gd")


static func apply(menu: CanvasLayer, action: String, arg = null) -> bool:
	if menu == null or menu.state == null:
		return false
	match action:
		"story_mark_clear":
			var slot := String(arg) if arg != null else String(menu.state.story_slot)
			StoryState.mark_placeholder_clear(menu.state, slot)
			menu._msg = Loc.t("prep.story.mark_ok", [slot])
			menu._refresh()
			return true
		"story_force_advance":
			var err := StoryState.debug_force_advance(menu.state)
			if err == "":
				menu._msg = Loc.t("prep.story.advance_ok", [String(menu.state.story_slot)])
			else:
				menu._msg = Loc.t("prep.story.advance_fail", [err])
			menu._refresh()
			return true
		"story_bind_historic":
			var bind_err := StoryState.bind_theme(menu.state, StoryRules.THEME_HISTORIC)
			if bind_err == "":
				menu._msg = Loc.t("prep.story.bind_ok", [StoryRules.THEME_HISTORIC, String(menu.state.story_slot)])
			else:
				menu._msg = Loc.t("prep.story.bind_fail", [bind_err])
			menu._refresh()
			return true
		"story_toggle_blocked":
			StoryState.set_blocked(menu.state, not bool(menu.state.story_blocked))
			menu._msg = Loc.t(
				"prep.story.blocked_on" if bool(menu.state.story_blocked) else "prep.story.blocked_off"
			)
			menu._refresh()
			return true
		_:
			return false
