class_name Volley
extends Node2D
## What a gun has fired and is still on its way. Every shot is a row of three short bright dashes, about two cells long together.
## It ends in the first one it meets, or in a wall, and its tail runs in after it.

const C := Art.CELL
const SPEED := 1.9                                           ## cells per tick
const DASHES := [[0.0, 0.50], [0.80, 0.40], [1.50, 0.28]]    ## how far behind the tip each begins, and how long it is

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
	rounds = rounds.filter(func(r: Round) -> bool: return r.gone < r.far + 1.8)
	visible = not rounds.is_empty()
	queue_redraw()


func _fly(r: Round, a: float, b: float, crit: bool) -> void:
	r.gone = b
	if r.over:
		return
	var to := minf(b, r.far)
	var start := r.from + r.way * a
	var wall: float = game.level.reaches(start, r.way, to - a)
	if wall < INF:
		to = a + wall
	var met: float = game.shot(start, r.from + r.way * to, power, push, crit, by)
	if met < INF:
		r.far = maxf(a + met, 0.0)
		r.over = true
	elif wall < INF:
		r.far = maxf(to, 0.0)
		r.over = true
		game.fx.prick(r.from + r.way * to, r.way.angle(), 0.26)
		if game.fx.rng.randf() < 0.35:
			game.fx.shards(r.from + r.way * to, -signf(r.way.x), 1, game.fx.dust_light, 0.055)
	elif b >= r.far:
		r.over = true


func _draw() -> void:
	for r in rounds:
		var up := Vector2(-r.way.y, r.way.x) * C
		for d: Array in DASHES:
			var tip: float = minf(r.gone - d[0], r.far)
			var tail := maxf(r.gone - d[0] - d[1], 0.0)
			if tip - tail < 0.06:
				continue
			var p := (r.from + r.way * tail) * C
			var q := (r.from + r.way * tip) * C
			var w := 0.032 if d[0] == 0.0 else 0.026
			var on := r.way * 2.2
			Pen.band(self, PackedVector2Array([p - on + up * (w + 0.024), q + on + up * (w + 0.024)]), PackedVector2Array([p - on - up * (w + 0.024), q + on - up * (w + 0.024)]), Fx.INK)
			Pen.band(self, PackedVector2Array([p + up * w, q + up * w]), PackedVector2Array([p - up * w, q - up * w]), Fx.FOAM)
