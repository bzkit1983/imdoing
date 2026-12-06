extends RefCounted
## 全地圖鏡頭跟隨（Jackson 2026-12-06）：全地圖仍用看到整間店的縮放，鏡頭停在店中央；
## 主角走近畫面邊緣（例如準備回合的休息室）時鏡頭跟著推過去，回到店內再慢慢回中央。

## Fraction of the half-view kept between the player and the screen edge.
const EDGE_MARGIN := 0.22
const RETURN_RATE := 6.0


## Moves the overview camera so `player_pos` stays inside the inner rect; eases back to `home`.
static func follow(cam: Camera2D, home: Vector2, player_pos: Vector2, delta: float) -> void:
	var vp := cam.get_viewport_rect().size
	var zoom := maxf(cam.zoom.y, 0.01)
	var inner := vp / (2.0 * zoom) * (1.0 - EDGE_MARGIN)
	## Nearest centre to home that keeps the player inside the inner rect.
	var want := Vector2(
		clampf(home.x, player_pos.x - inner.x, player_pos.x + inner.x),
		clampf(home.y, player_pos.y - inner.y, player_pos.y + inner.y))
	var c := cam.global_position
	## Never let the player leave the inner rect this frame; ease the rest.
	c = c.lerp(want, clampf(delta * RETURN_RATE, 0.0, 1.0))
	c.x = clampf(c.x, player_pos.x - inner.x, player_pos.x + inner.x)
	c.y = clampf(c.y, player_pos.y - inner.y, player_pos.y + inner.y)
	cam.global_position = c
