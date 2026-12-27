class_name Marks
extends Node2D
## What lies on the floor and says where it will hurt. A hard dark shadow: something falls here. A flat red strip: something runs along here.
## They follow slopes and stairs and end where the floor ends. This is the only place that knows how they look: the numbers below.
## Whoever wants one asks for it again in every tick, with falls or runs. So none is left when its enemy is gone, and all of them count for
## whose turn it is (main.book).

const C := Art.CELL
const DARK := Color("0a1210", 0.90)      ## the shadow,
const RIM := Color("ffcdb4", 0.55)       ## and its thin edge, or nobody would see it on a dark floor at night
const RED := Color(Fx.RED, 0.62)         ## the strip as soon as it stands still,
const SOFT := 0.55                       ## and how much of that while it still looks for its place, without an edge
const EDGE := 2.6                        ## its edge, in pixels of the stage,
const HAIR := 1.0                        ## with a hair of ink round it
const FLAT := 0.17                       ## how high the shadow is for its width: a floor seen from low down
const BACK := 0.09                       ## so much of the floor the strip covers behind the line the feet stand on, in cells,
const FRONT := 0.24                      ## and so much before it
const FINE := 0.125                      ## a point of the line every so many cells

var game: Node
var laid: Array = []                     ## of this tick: [the line of the floor, how much of it is dark: 0 for a red one, hard]


func _init() -> void:
	material = Pen.FLAT


## The world has gone on by a tick: everybody has to ask again.
func wipe() -> void:
	laid.clear()
	queue_redraw()


## Something falls on this spot. wide: half as wide as the shadow gets. grown: 0 to 1, small first, then as large as the danger is.
## left: ticks until it lands.
func falls(by: Mob, at: Vector2, wide: float, grown: float, left: int) -> void:
	game.book(by, left)
	var foot := Vector2(at.x, game.level.floor_below(at.x, at.y - 0.3))
	var r := wide * lerpf(0.35, 1.0, clampf(grown, 0.0, 1.0))
	var l := line(foot, -r)
	l.reverse()
	l.append_array(line(foot, r).slice(1))
	laid.append([l, r, true, at.x])


## Something runs along the floor from here, so many cells to the right, or to the left if long is less than 0. hard: this is the place,
## it will not move any more. left: ticks until it sets off.
func runs(by: Mob, from: Vector2, long: float, hard: bool, left: int) -> void:
	game.book(by, left)
	laid.append([line(from, long), 0.0, hard, from.x])


## The line of the floor from here on, as far as there is one.
func line(from: Vector2, long: float) -> PackedVector2Array:
	var pts := PackedVector2Array([from])
	var at := from
	while absf(at.x - from.x) < absf(long) - 0.001:
		var x := at.x + signf(long) * minf(FINE, absf(long) - absf(at.x - from.x))
		var y: float = game.level.path(at, x, 0.26)
		if y == INF or game.level.inside(Vector2(x, y - 0.3)):
			break
		at = Vector2(x, y)
		pts.append(at)
	return pts


func _draw() -> void:
	for m: Array in laid:
		if (m[0] as PackedVector2Array).size() > 1:
			if m[1] > 0.0:
				_dark(m[0], m[1], m[3])
			else:
				_red(m[0], m[2])


func _dark(l: PackedVector2Array, r: float, mid: float) -> void:
	var up := PackedVector2Array()
	var low := PackedVector2Array()
	for p in l:
		var h := sqrt(maxf(1.0 - pow((p.x - mid) / r, 2.0), 0.0)) * r * FLAT
		var q := _seen(p)
		up.append((p + Vector2(0, q.x - h * q.y)) * C)
		low.append((p + Vector2(0, q.x + h * q.y)) * C)
	Pen.band(self, up, low, DARK)
	_edge(up, low, RIM, 1.5, 0.0)


func _red(l: PackedVector2Array, hard: bool) -> void:
	var up := PackedVector2Array()
	var low := PackedVector2Array()
	for p in l:
		var q := _seen(p)
		up.append((p + Vector2(0, q.x - BACK * q.y)) * C)
		low.append((p + Vector2(0, q.x + FRONT * q.y)) * C)
	Pen.band(self, up, low, Color(RED, RED.a * (1.0 if hard else SOFT)))
	if hard:
		_edge(up, low, Fx.RED, EDGE, HAIR)


## All the way round.
func _edge(up: PackedVector2Array, low: PackedVector2Array, col: Color, wide: float, hair: float) -> void:
	var all := up.duplicate()
	var back := low.duplicate()
	back.reverse()
	all.append_array(back)
	all.append(all[0])
	if hair > 0.0:
		draw_polyline(all, Fx.INK, wide + hair * 2.0, true)
	draw_polyline(all, col, wide, true)


## Of a floor higher than the middle of the picture one only sees the front edge: how much higher it is drawn, and how flat a mark gets there.
func _seen(p: Vector2) -> Vector2:
	var up: float = game.level.drawn_at(p.x, p.y, game.gore.eye.y) - p.y
	return Vector2(up, 1.0 if up > -0.02 else 0.4)
