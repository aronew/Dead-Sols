class_name Air
extends Node2D
## Petals from the dead garden, always drifting. They show the wind and give the camera something to move past.

const C := Art.CELL
const N := 42

class Petal:
	var p: Vector2           ## screen cells
	var depth: float
	var size: float
	var spin: float
	var rate: float
	var phase: float
	var col: Color

var petals: Array[Petal] = []
var clock := 0.0
var cam := Vector2.ZERO
var wide := 26.6667      ## cells across the screen
var rng := RandomNumberGenerator.new()


func _ready() -> void:
	rng.seed = 77
	for i in N:
		var q := Petal.new()
		q.depth = rng.randf_range(0.55, 1.35)
		q.p = Vector2(rng.randf_range(-2, 29), rng.randf_range(-1, 16))
		q.size = rng.randf_range(0.05, 0.10) * q.depth
		q.rate = rng.randf_range(1.2, 3.4)
		q.phase = rng.randf_range(0, TAU)
		q.col = [Color("e8c98a"), Color("fff1cf"), Color("cf9a62"), Color("fff6e0")][i % 4]
		petals.append(q)


func advance(delta: float, at: Vector2) -> void:
	clock += delta
	var move := at - cam
	if move.length() > 6.0:
		move = Vector2.ZERO
	cam = at
	for q in petals:
		var gust := 0.7 + 0.6 * sin(clock * 0.5 + q.p.x * 0.25)
		q.p += Vector2(-1.15 * gust * q.depth, 0.55 * q.depth + 0.35 * sin(clock * q.rate + q.phase)) * delta
		q.p -= move * q.depth
		q.p.x = fposmod(q.p.x + 2.0, wide + 4.3333) - 2.0
		q.p.y = fposmod(q.p.y + 1.0, 17.0) - 1.0
	queue_redraw()


func _draw() -> void:
	for q in petals:
		var flip := cos(clock * q.rate * 1.3 + q.phase)
		var rot := clock * q.rate * 0.4 + q.phase
		draw_set_transform(q.p * C, rot, Vector2(1.0, maxf(absf(flip), 0.15)))
		var s := q.size * C
		var pts := PackedVector2Array([Vector2(-s, 0), Vector2(-s * 0.3, -s * 0.52), Vector2(s * 0.6, -s * 0.36), Vector2(s, 0), Vector2(s * 0.6, s * 0.36), Vector2(-s * 0.3, s * 0.52)])
		draw_colored_polygon(pts, q.col)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.35, 0.25, 0.30, 0.55), 1.4, true)
	draw_set_transform(Vector2.ZERO)
