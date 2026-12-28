class_name Volley
extends Node2D
## What a gun has fired and is still on its way. Every shot is one glowing bolt, white hot at the tip and gold behind, with two sparks after it.
## It ends in the first one it meets, or in a wall, and its tail runs in after it.

const C := Art.CELL
const SPEED := 1.9                                           ## cells per tick
const LONG := 1.35                                           ## how long the bolt is,
const THICK := 0.105                                         ## and how thick, where it is thickest
const TAILS := [[1.55, 0.34], [2.10, 0.20]]                  ## the sparks: how far behind the tip each begins, and how long it is

class Round:
	var from: Vector2                ## where it came out,
	var way: Vector2                 ## and where to
	var gone := 0.0                  ## how far its tip has come,
	var far := 0.0                   ## and where that ends: nobody has been met yet, but no further than this
	var over := false                ## it has met something

var game: Node
var by: Arm
var power := 6.0
var push := 0.012
var rounds: Array[Round] = []


func _init() -> void:
	material = Pen.FLAT


## body: how far behind the muzzle she herself stands. Whoever is nearer than the muzzle is hit too.
func fire(from: Vector2, way: Vector2, far: float, body: float, crit: bool) -> void:
	var r := Round.new()
	r.from = from
	r.way = way
	r.far = far
	rounds.append(r)
	_fly(r, -body, minf(SPEED * 0.6, far), crit)


func tick(crit: bool) -> void:
	for r in rounds:
		_fly(r, r.gone, r.gone + SPEED, crit)
	rounds = rounds.filter(func(r: Round) -> bool: return r.gone < r.far + 2.3)
	visible = not rounds.is_empty()
	queue_redraw()


func _fly(r: Round, a: float, b: float, crit: bool) -> void:
	r.gone = b
	if r.over:
		return
	var to := minf(b, r.far)
	var start := r.from + r.way * a
	var wall: float = game.hers.reaches(start, r.way, to - a)
	if wall < INF:
		to = a + wall
	var hole: float = game.swallowed(start, r.way, to - a)      # it is gone, and nobody sees where it ends
	if hole < INF:
		to = a + hole
	var met: float = game.shot(start, r.from + r.way * to, power, push, crit, by)
	if met < INF:
		r.far = maxf(a + met, 0.0)
		r.over = true
	elif hole < INF:
		r.far = maxf(to, 0.0)
		r.over = true
	elif wall < INF:
		r.far = maxf(to, 0.0)
		r.over = true
		var at := r.from + r.way * to
		game.fx.prick(at, r.way.angle(), 0.46, true)
		game.fx.shower(at, r.way.angle() + PI, 0.55, 3, 0.26, 0.8)
		game.fx.shards(at, -signf(r.way.x), 2 if game.fx.rng.randf() < 0.5 else 1, game.fx.dust_light, 0.08)
		if game.fx.rng.randf() < 0.5:
			game.fx.puff(at - r.way * 0.1, 0.10, -r.way * 0.03, 22)
	elif b >= r.far:
		r.over = true


func _draw() -> void:
	for r in rounds:
		for d: Array in TAILS:
			_bolt(r, d[0], d[1], THICK * 0.42, Fx.HOT)
		_bolt(r, 0.0, LONG, THICK, Fx.HOT)
		_bolt(r, 0.0, LONG * 0.62, THICK * 0.52, Fx.FOAM, false)


## One drop of light: blunt in front, drawn out to nothing behind. after: how far behind the tip it begins.
func _bolt(r: Round, after: float, long: float, thick: float, col: Color, inked := true) -> void:
	var tip := minf(r.gone - after, r.far)
	var tail := maxf(r.gone - after - long, 0.0)
	if tip - tail < 0.08:
		return
	var p := (r.from + r.way * tail) * C
	var q := (r.from + r.way * tip) * C
	var up := Vector2(-r.way.y, r.way.x) * C * thick
	var a := PackedVector2Array()
	var b := PackedVector2Array()
	var a2 := PackedVector2Array()
	var b2 := PackedVector2Array()
	for s: Array in [[0.0, 0.0], [0.45, 0.42], [0.80, 0.92], [0.92, 1.0], [0.98, 0.72], [1.0, 0.0]]:
		var at := p.lerp(q, s[0])
		var w: Vector2 = up * s[1]
		var rim := up.normalized() * 2.2
		a.append(at + w)
		b.append(at - w)
		a2.append(at + w + rim)
		b2.append(at - w - rim)
	if inked:
		Pen.band(self, a2, b2, Fx.INK)
	Pen.band(self, a, b, col)
