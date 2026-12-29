extends Node2D
## Pale copies of her that trail behind her while her jump protects her, the nearest of them close at her back. They keep falling behind as cloth would, so they are there
## as well when she hardly moves. No trail, no protection: when it is over no new one comes, and in a few ticks the last of them is gone.

const C := Art.CELL
const AGES := [11, 8, 5, 2]      ## how many ticks behind her they are. The farthest is drawn first
const FAINT := [0.24, 0.34, 0.46, 0.60]
const LAGS := Vector2(-0.034, 0.030)     ## so far they fall behind with every tick, besides the way she goes
const RUNS_OUT := 3              ## and so many of their ticks go by in one when it is over

var hero: Hero
var colour := Color.WHITE
var on := false
var was: Array[Dictionary] = []          ## how she looked, and where: the newest last
var gone := 0                    ## ticks since the newest


func _init() -> void:
	var m := ShaderMaterial.new()
	m.shader = preload("res://src/ghost.gdshader")
	material = m
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func tick(protects: bool) -> void:
	if protects and not on:
		was.clear()
	on = protects
	if on:
		gone = 0
		was.append({"frame": hero.sprite.frame(), "at": hero.pos + hero.aloft, "flip": hero.sprite.flip, "turn": hero.sprite.tilt, "dir": hero.dir})
		if was.size() > AGES[0] + 2:
			was.remove_at(0)
	elif not was.is_empty():
		gone += RUNS_OUT
		if gone > AGES[0]:
			was.clear()
	queue_redraw()


func forgets() -> void:
	on = false
	was.clear()
	queue_redraw()


func _process(_d: float) -> void:
	if not was.is_empty():
		queue_redraw()


func _draw() -> void:
	var n := was.size()
	var u: float = Engine.get_physics_interpolation_fraction()
	for i in AGES.size():
		var age: int = AGES[i]
		var k := n - 1 - age + gone
		if k < 0 or k >= n:
			continue
		var g: Dictionary = was[k]
		var at: Vector2 = g.at
		if k > 0:
			at = (was[k - 1].at as Vector2).lerp(at, u)
		at += Vector2(LAGS.x * float(g.dir), LAGS.y) * (age + 1.0)
		var f: Variant = g.frame
		draw_set_transform(at * C, g.turn, Vector2(-1.0 if g.flip else 1.0, 1.0))
		draw_texture_rect_region(f.tex, f.dst, f.src, Color(Fx.FOAM if i == AGES.size() - 1 else colour, FAINT[i]))
	draw_set_transform(Vector2.ZERO)
