class_name Leaves
extends Node2D
## A few leaves that come down from a tree. They sway, turn over, lie on the floor for a while, and whirl up when somebody runs past.
## "leaves" in the room file: x of the tree, the row its crown is in, how wide it is, how many leaves at a time.

const C := Art.CELL
const INK := Color("12201d")
const SIDES := [Color("d9574b"), Color("a53b3c")]
const LINE := 0.9
## A leaf, in cells, from its stalk round. Small as it is, a plain one reads better than one with all its points.
const SHAPE := [0.008, 0.150, 0.010, 0.098, 0.062, 0.060, 0.050, 0.030, 0.082, -0.020, 0.034, -0.062, 0.000, -0.136, -0.034, -0.062, -0.082, -0.020, -0.050, 0.030, -0.062, 0.060, -0.010, 0.098]

class Leaf:
	var tree := Vector2.ZERO             ## the middle of its crown
	var wide := 1.0
	var pos := Vector2.ZERO
	var last := Vector2.ZERO
	var vel := Vector2.ZERO
	var phase := 0.0
	var pace := 0.03
	var size := 1.0
	var t := 0
	var rest := -1                       ## ticks it still lies there. Below 0: it is in the air

var leaves: Array[Leaf] = []
var level: Level
var rng := RandomNumberGenerator.new()
var shape := PackedVector2Array()
var between := 1.0
var shown := Rect2()


func _init() -> void:
	material = Pen.FLAT
	rng.seed = 33
	for i in SHAPE.size() / 2:
		shape.append(Vector2(SHAPE[i * 2], SHAPE[i * 2 + 1]))


## The trees of one room. Their leaves are on the way down already when somebody comes in.
func settle(room: Room) -> void:
	for f: Array in room.data.get("leaves", []):
		for i in int(f[3]):
			var l := Leaf.new()
			l.tree = room.out(f[0], f[1])
			l.wide = f[2]
			_let_go(l)
			l.t = 60
			l.pos.y = lerpf(l.pos.y, level.floor_below(l.pos.x, l.pos.y), rng.randf())
			l.last = l.pos
			leaves.append(l)


func forget(x: float) -> void:
	leaves = leaves.filter(func(l: Leaf) -> bool: return l.tree.x > x)


func _let_go(l: Leaf) -> void:
	l.pos = l.tree + Vector2(rng.randf_range(-0.5, 0.5) * l.wide, rng.randf_range(-1.5, 1.5))
	l.last = l.pos
	l.vel = Vector2.ZERO
	l.phase = rng.randf() * TAU
	l.pace = rng.randf_range(0.024, 0.040)
	l.size = rng.randf_range(0.95, 1.35)
	l.t = 0
	l.rest = -1


func tick(hero: Body) -> void:
	for l in leaves:
		l.t += 1
		l.last = l.pos
		var d := l.pos.distance_to(hero.pos + Vector2(0, -0.8))
		var gust := clampf(1.0 - d / 1.9, 0.0, 1.0) * minf(hero.vel.length() / 0.16, 1.5)        # what she stirs up
		if l.rest >= 0:
			l.rest -= 1
			if gust > 0.25:
				l.rest = -1
				l.t = 60
				l.vel = Vector2(hero.vel.x * rng.randf_range(0.25, 0.75), -rng.randf_range(0.035, 0.075))
			else:
				if l.rest < 0:
					_let_go(l)
				continue
		var a := l.t * l.pace + l.phase
		l.vel += (Vector2(sin(a) * 0.030, 0.016 + 0.014 * absf(cos(a))) - l.vel) * 0.055 + Vector2(hero.vel.x * 0.10, -0.004) * gust
		l.pos += l.vel
		if level.solid(int(floorf(l.pos.x)), int(floorf(l.pos.y - 0.05))):                         # blown against the side of something
			l.pos.x = l.last.x
			l.vel.x = 0.0
		var ground := minf(level.floor_below(l.pos.x, l.last.y), level.meets(l.last, l.pos))      # also a slope that rises towards it
		if l.pos.y >= ground:
			l.pos.y = ground
			l.rest = rng.randi_range(240, 1100)


## Between two ticks: how far from the last one to this one, and the part of the room on screen.
func show_at(part: float, seen: Rect2) -> void:
	between = part
	shown = seen.grow(0.5)
	queue_redraw()


func _draw() -> void:
	for l in leaves:
		if not shown.has_point(l.pos):
			continue
		var held := (l.t / 4) * 4 * l.pace + l.phase                        # drawn on fours, like everything else that is drawn
		var lies := l.rest >= 0
		var turn := 0.16 if lies else 0.25 + 0.75 * absf(cos(held * 1.3))
		draw_set_transform(l.last.lerp(l.pos, between) * C + (Vector2(0, -1.5) if lies else Vector2.ZERO), 0.0 if lies else held * 0.8 + sin(held) * 0.6)
		var at := Transform2D(l.phase if not lies else 0.0, Vector2(C, C * turn) * l.size, 0.0, Vector2.ZERO)
		var clear := minf(l.t / 24.0, 1.0) * (clampf(l.rest / 40.0, 0.0, 1.0) if lies else 1.0)
		var pts: PackedVector2Array = at * shape
		draw_colored_polygon(pts, Color(SIDES[0 if cos(held * 1.3) > 0.0 or lies else 1], clear))
		pts.append(pts[0])
		draw_polyline(pts, Color(INK, clear), LINE, true)
