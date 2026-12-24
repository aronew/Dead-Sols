class_name Loot
extends Node2D
## Gold: it bursts out of a chest, bounces, and flies to her.

const GOLD := Color("f3c24e")
const DEEP := Color("c78d2c")
const WORTH := 5                          ## of one piece

class Piece:
	var pos := Vector2.ZERO
	var last := Vector2.ZERO
	var vel := Vector2.ZERO
	var t := 0
	var turn := 0.0
	var big := 1.0

var level: Level
var pieces: Array[Piece] = []
var rng := RandomNumberGenerator.new()
var got := 0                              ## pieces that have arrived in a row: the sound climbs
var got_t := 0


func _init() -> void:
	material = Pen.FLAT


func burst(at: Vector2, many: int) -> void:
	for i in many:
		var p := Piece.new()
		p.pos = at + Vector2(rng.randf_range(-0.5, 0.5), 0.0)
		p.last = p.pos
		p.vel = Vector2(rng.randf_range(-0.13, 0.13), rng.randf_range(-0.36, -0.20))
		p.turn = rng.randf() * TAU
		p.big = rng.randf_range(0.85, 1.15)
		p.t = -rng.randi_range(0, 16)
		pieces.append(p)


## Returns how many have reached her.
func tick(her: Vector2) -> int:
	var n := 0
	got_t = maxi(got_t - 1, 0)
	if got_t == 0:
		got = 0
	for p in pieces:
		p.last = p.pos
		p.t += 1
		if p.t < 44:
			p.vel.y += 0.016
			if level.inside(Vector2(p.pos.x + p.vel.x + signf(p.vel.x) * 0.13, p.pos.y - 0.1)):        # off a wall
				p.vel.x *= -0.5
			if p.vel.y < 0.0 and level.inside(p.pos + Vector2(0, p.vel.y - 0.13)):                      # and off a ceiling
				p.vel.y *= -0.2
			var floor_ := level.floor_below(p.pos.x + p.vel.x, p.pos.y - 0.1)
			p.pos += p.vel
			if p.pos.y > floor_ - 0.13:
				p.pos.y = floor_ - 0.13
				p.vel = Vector2(p.vel.x * 0.6, -p.vel.y * 0.45 if p.vel.y > 0.05 else 0.0)
			continue
		var to := her + Vector2(0, -1.0) - p.pos
		var fast := minf(0.10 + (p.t - 44) * 0.02, 0.9)
		if to.length() < fast + 0.35:
			p.t = 100000
			n += 1
			got += 1
			got_t = 30
			Sfx.play("coin", -13.0, 1.0 + minf(got, 14) * 0.035)
		else:
			p.pos += to.normalized() * fast
	pieces = pieces.filter(func(p: Piece) -> bool: return p.t < 100000)
	return n


var between := 1.0


func show_at(part: float) -> void:
	between = part
	if not pieces.is_empty() or visible:
		visible = not pieces.is_empty()
		queue_redraw()


func _draw() -> void:
	for p in pieces:
		var c := p.last.lerp(p.pos, between) * Art.CELL
		var wide := absf(cos(p.turn + p.t * 0.21))
		draw_set_transform(c, 0.0, Vector2(maxf(wide, 0.16), 1.0) * p.big)
		draw_circle(Vector2.ZERO, 11.0, Art.INK, true, -1.0, true)
		draw_circle(Vector2.ZERO, 8.6, DEEP, true, -1.0, true)
		draw_circle(Vector2(-1.2, -1.2), 6.6, GOLD, true, -1.0, true)
	draw_set_transform(Vector2.ZERO)
