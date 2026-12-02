extends Node
## Headless: the layered shelf loads the GLB-baked cold fixtures (frozen cabinet + ice chest), overlay and 12-slot pool included.

const LayeredShelf = preload("res://scripts/layered_shelf.gd")


func _ready() -> void:
	call_deferred("_run")


func _run() -> void:
	var errors: PackedStringArray = []
	for spec in [["shelf_frozen", "drink"], ["shelf_ice", "icecream"], ["shelf_dry", "can"]]:
		var mb: String = spec[0]
		var sku: String = spec[1]
		for k in range(4):
			_need(errors, LayeredShelf.can_render(mb, k, sku), "%s f%d can_render %s" % [mb, k, sku])
			var ls := LayeredShelf.new()
			add_child(ls)
			_need(errors, ls.setup(mb, k), "%s f%d setup" % [mb, k])
			ls.update_stock(sku, 24, 24)
			var ov := ls.get_node_or_null("Overlay") as Sprite2D
			_need(errors, ov != null, "%s f%d has Overlay node" % [mb, k])
			if ov != null:
				var want := mb != "shelf_dry" and ((mb == "shelf_ice") or k == 0)
				_need(errors, ov.visible == want, "%s f%d overlay visible == %s" % [mb, k, str(want)])
				_need(errors, (ov.texture != null) == ov.visible, "%s f%d overlay texture matches visibility" % [mb, k])
			ls.queue_free()
	for e in errors:
		printerr("FAIL: ", e)
	print("OK cold layered" if errors.is_empty() else "FAILED cold layered")
	get_tree().quit(0 if errors.is_empty() else 1)


func _need(errors: PackedStringArray, ok: bool, msg: String) -> void:
	if not ok:
		errors.append(msg)
