extends Control

const INK := Color("#171616")
const EDGE := Color(1.0, 0.97, 0.9, 0.65)
const RED := Color("#c92630")

var scoped := false:
	set(value):
		scoped = value
		queue_redraw()


func _draw() -> void:
	if not scoped:
		for axis in [Vector2.RIGHT, Vector2.DOWN]:
			draw_line(-axis * 11, axis * 11, INK, 3, true)
			draw_line(-axis * 11, axis * 11, EDGE, 1, true)
		draw_circle(Vector2.ZERO, 2.0, RED, true, -1.0, true)
		return

	draw_arc(Vector2.ZERO, 78.0, 0.0, TAU, 96, EDGE, 10.0, true)
	draw_arc(Vector2.ZERO, 78.0, 0.0, TAU, 96, INK, 7.0, true)
	draw_arc(Vector2.ZERO, 59.0, 0.0, TAU, 96, INK, 1.5, true)
	for axis in [Vector2.RIGHT, Vector2.DOWN]:
		var across: Vector2 = axis.orthogonal()
		draw_line(-axis * 77, axis * 77, EDGE, 3, true)
		draw_line(-axis * 77, axis * 77, INK, 1.5, true)
		for side in [-1, 1]:
			draw_line(axis * side * 64, axis * side * 77, INK, 5, true)
			for mark in range(2, 8):
				var point: Vector2 = axis * side * mark * 8
				var half_width := 4.0 if mark % 2 == 0 else 2.5
				draw_line(point - across * half_width, point + across * half_width, INK, 1.5, true)
	draw_arc(Vector2.ZERO, 12.0, 0.0, TAU, 36, RED, 1.7, true)
	draw_circle(Vector2.ZERO, 3.5, RED, true, -1.0, true)
