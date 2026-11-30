extends Node
## Headless (#194): regular clerks only show their post's anims even though the shared
## clerk_base bake has every slot; elites (model_override) keep their full set.

const ClerkScript = preload("res://scripts/clerk.gd")
const Vox = preload("res://scripts/voxel_sprite.gd")
const ALL := ["idle", "walk", "walk_carry", "checkout", "restock", "fight", "clean", "cast", "dash", "run", "slip", "down", "deliver"]
const EXPECT := {
	"cashier": ["idle", "walk", "walk_carry", "checkout"],
	"restock": ["idle", "walk", "walk_carry", "restock"],
	"security": ["idle", "walk", "fight"],
	"cleaner": ["idle", "walk", "clean"],
}


func _ready() -> void:
	call_deferred("_run")


func _run() -> void:
	var errors: PackedStringArray = []
	for role in EXPECT.keys():
		var c: CharacterBody2D = ClerkScript.new()
		add_child(c)
		c.setup(null, Vector2.ZERO, role, null)
		var mid := String(c.get("_model_id"))
		_need(errors, mid == "clerk_" + role, "%s uses clerk_%s (got %s)" % [role, role, mid])
		for a in ALL:
			_need(errors, Vox.has_anim(mid, a), "%s bake has %s" % [mid, a])
			var want: bool = (EXPECT[role] as Array).has(a)
			_need(errors, bool(c.call("_can_anim", a)) == want, "%s _can_anim(%s) == %s" % [role, a, want])
			c.set("_shown_anim", "")
			c.call("_sync_visual", a, Vector2.DOWN)
			var shown := String((c.get_node("Body") as AnimatedSprite2D).get_meta("vox_anim_name", ""))
			_need(errors, shown == (a if want else "idle"), "%s shows %s for %s (got %s)" % [role, a if want else "idle", a, shown])
		c.queue_free()
	## Elite with its own model keeps the full set.
	var e: CharacterBody2D = ClerkScript.new()
	add_child(e)
	e.setup_elite(null, Vector2.ZERO, ["cashier"], null, "yayoi", {}, {}, "player_yayoi")
	for a in ["cast", "fight", "clean", "slip"]:
		_need(errors, bool(e.call("_can_anim", a)) == Vox.has_anim("player_yayoi", a), "elite _can_anim(%s) follows model" % a)
	e.set("_shown_anim", "")
	e.call("_sync_visual", "clean", Vector2.DOWN)
	_need(errors, String((e.get_node("Body") as AnimatedSprite2D).get_meta("vox_anim_name", "")) == "clean", "elite cashier still shows clean")
	e.queue_free()
	if errors.is_empty():
		print("OK clerk anim whitelist")
		get_tree().quit(0)
		return
	for m in errors:
		print("FAIL ", m)
	get_tree().quit(1)


func _need(errors: PackedStringArray, ok: bool, message: String) -> void:
	if not ok:
		errors.append(message)
