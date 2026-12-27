class_name Marks
extends Node2D
## What lies on the floor and says where it will hurt. A hard dark shadow: something falls here. A flat red strip: something runs along here.
## A thin line of golden light: the point of a blade will come along it, up to its end. A ring of two plain lines: light falls into it.
## They follow slopes and stairs and end where the floor ends. This is the only place that knows how they look: the numbers below.
## Whoever wants one asks for it again in every tick, with falls, runs, aims or rings. So none is left when its enemy is gone, and all of them count for
## whose turn it is (main.book).

const C := Art.CELL
const DARK := Color("0a1210", 0.90)      ## the shadow,
const RIM := Color("ffcdb4", 0.55)       ## and its thin edge, or nobody would see it on a dark floor at night
const RED := Color(Fx.RED, 0.62)         ## the strip as soon as it stands still,
const SOFT := 0.55                       ## and how much of that while it still looks for its place, without an edge
const EDGE := 2.6                        ## its edge, in pixels of the stage,
const HAIR := 1.0                        ## with a hair of ink round it
const FLAT := 0.17                       ## how high the shadow is for its width: a floor seen from low down
const TAIL := 0.45                       ## if so little of it lies on the other side of a fold in the floor, that bit is only shaded, or it curls up like the end of a board
const BACK := 0.09                       ## so much of the floor the strip covers behind the line the feet stand on, in cells,
const FRONT := 0.24                      ## and so much before it
const FINE := 0.125                      ## a point of the line every so many cells

const GOLD := Color("ffc95e")            ## the thin line: a hair of light first,
const FINEST := [1.7, 3.2]               ## then a line with ink round it: so wide, in pixels of the stage

const PALE := Color("ffe6b8", 0.80)      ## the ring while it still looks for its place, then it is as red as a strip
const ROUND := 0.155                     ## how high a ring is for its width. Its middle lies BACK too: the near line must not vanish over the front edge of a narrow roof
const RINGS := [1.0, 0.76]               ## its two lines,
const LINES := [[2.2, 1.6], [4.0, 2.8]]  ## and how wide they are, in pixels of the stage: while it looks, and when it stands still
const STEP := 1.1                        ## it lies on a step of so many cells as well as on a slope

var game: Node
var laid: Array = []                     ## of this tick: [the line of the floor, how much of it is dark: 0 for a red one, hard]

var fine: Array = []                     ## and the thin lines: [the line of the floor, which way it goes, how much of it there is, hard, where on it a spark runs]
var round_: Array = []                   ## and the rings: [the floors it lies on, one after the other, its middle, half as wide, hard, how much of it there is]
var light := Node2D.new()                ## they are light: the night does not darken them


func _init() -> void:
	material = Pen.FLAT
	light.material = Pen.FLAT
	light.draw.connect(_draw_fine)
	light.add_to_group("shines")
	add_child(light)


## The world has gone on by a tick: everybody has to ask again.
func wipe() -> void:
	laid.clear()
	fine.clear()
	round_.clear()
	queue_redraw()
	light.queue_redraw()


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
	laid.append([line(_foot(by, from), long), 0.0, hard, from.x])


## A blade will come along here, straight, up to the end of the line and no further. grown: 0 to 1, how much of it there is already. hard: nothing
## of it will move any more. spark: 0 to 1, where a spark runs along it, less than 0 none.
func aims(by: Mob, from: Vector2, long: float, grown: float, hard: bool, spark: float, left: int) -> void:
	game.book(by, left)
	fine.append([line(_foot(by, from), long), signf(long), clampf(grown, 0.0, 1.0), hard, spark])


## Light falls into this ring. wide: half as wide as it is. hard: this is the place, it will not move any more. there: 0 to 1, how much one sees of it.
## left: ticks until the light falls, less than 0: nobody knows yet.
func rings(by: Mob, at: Vector2, wide: float, hard: bool, left: int, there := 1.0) -> void:
	if left >= 0:
		game.book(by, left)
	round_.append([floors(at, wide), at, wide, hard, there])


## The floors that lie under something so wide, from the left to the right. Where they part by more than a slope does, a new line begins; where
## it goes further up or down than a step, there is none.
func floors(at: Vector2, wide: float) -> Array[PackedVector2Array]:
	var out: Array[PackedVector2Array] = []
	for way: float in [-1.0, 1.0]:
		var p := at
		var one := PackedVector2Array([at])
		var all: Array[PackedVector2Array] = []
		for i in ceili(wide / 0.05):
			var x := at.x + way * minf((i + 1) * 0.05, wide)
			var y: float = game.level.path(p, x, 0.26)
			if y == INF or game.level.inside(Vector2(x, y - 0.3)):
				y = game.level.floor_below(x, p.y - STEP - 0.05)
				if absf(y - p.y) > STEP or game.level.inside(Vector2(x, y - 0.3)):
					break
				all.append(one)
				one = PackedVector2Array()
			p = Vector2(x, y)
			one.append(p)
		all.append(one)
		if way < 0.0:
			all.reverse()
			for l in all:
				l.reverse()
				out.append(l)
		else:
			out[-1].append_array(all[0].slice(1))
			out.append_array(all.slice(1))
	return out


## A mark begins a little in front of its enemy: on a slope the floor there is not as high as under his feet.
func _foot(by: Mob, from: Vector2) -> Vector2:
	return Vector2(from.x, by.along(from.x)) if by else from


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
	var a := 0
	var b := l.size() - 1
	for i in range(1, l.size() - 1):
		if absf((l[i + 1].y - l[i].y) / maxf(l[i + 1].x - l[i].x, 0.001) - (l[i].y - l[i - 1].y) / maxf(l[i].x - l[i - 1].x, 0.001)) > 0.2:
			if l[i].x - l[0].x < r * TAIL:
				a = i
			elif l[-1].x - l[i].x < r * TAIL and b == l.size() - 1:
				b = i
	if a == 0 and b == l.size() - 1:
		Pen.band(self, up, low, DARK)
		_edge(up, low, RIM, 1.5, 0.0)
		return
	for q: Array in [[0, a, 0.5], [a, b, 1.0], [b, l.size() - 1, 0.5]]:
		if q[1] > q[0]:
			Pen.band(self, up.slice(q[0], q[1] + 1), low.slice(q[0], q[1] + 1), Color(DARK, DARK.a * q[2]))
	draw_polyline(up.slice(a, b + 1), RIM, 1.5, true)
	draw_polyline(low.slice(a, b + 1), RIM, 1.5, true)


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


## Two flat rings, one in the other. Every line of them is as wide as every other: far, near, on a step or on a slope.
func _draw_rings() -> void:
	for m: Array in round_:
		var col := Color(Fx.RED if m[3] else PALE, (1.0 if m[3] else PALE.a) * float(m[4]))
		var lines: Array[PackedVector2Array] = []
		var wide: Array[float] = []
		for k in 2:
			var r: float = float(m[2]) * float(RINGS[k])
			var up: Array[PackedVector2Array] = []
			var low: Array[PackedVector2Array] = []
			for l: PackedVector2Array in m[0]:
				var a := _half(l, m[1], r, -1.0)
				var b := _half(l, m[1], r, 1.0)
				if a.size() < 2:
					continue
				if not low.is_empty() and absf(low[-1][-1].x - b[0].x) < 0.08 * C:      # down the front of a step
					lines.append(PackedVector2Array([low[-1][-1], b[0]]))
					wide.append(LINES[int(m[3])][k])
				up.append(a)
				low.append(b)
			for i in up.size():
				if up.size() == 1 and up[0][0].distance_to(low[0][0]) < 0.06 * C and up[0][-1].distance_to(low[0][-1]) < 0.06 * C:      # all of it on one floor: a closed line
					low[0].reverse()
					up[0].append_array(low[0])
					up[0].append(up[0][0])
					lines.append(up[0])
					wide.append(LINES[int(m[3])][k])
					break
				lines.append(up[i])
				lines.append(low[i])
				wide.append(LINES[int(m[3])][k])
				wide.append(LINES[int(m[3])][k])
		if m[3]:
			for i in lines.size():
				light.draw_polyline(lines[i], Color(Fx.INK, col.a), wide[i] + 2.4, true)
		for i in lines.size():
			light.draw_polyline(lines[i], col, wide[i], true)


## The far or the near half of such a ring, as much of it as lies on this piece of floor.
func _half(l: PackedVector2Array, at: Vector2, r: float, side: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in 41:
		var x := at.x - r * cos(PI * i / 40.0)
		if x < l[0].x - 0.001 or x > l[-1].x + 0.001:
			continue
		var k := clampi(floori((x - l[0].x) / maxf(l[-1].x - l[0].x, 0.001) * (l.size() - 1)), 0, l.size() - 2) if l.size() > 1 else 0
		while k > 0 and l[k].x > x:
			k -= 1
		while k < l.size() - 2 and l[k + 1].x < x:
			k += 1
		var y := l[k].y if l.size() < 2 else lerpf(l[k].y, l[k + 1].y, clampf(inverse_lerp(l[k].x, l[k + 1].x, x), 0.0, 1.0))
		var q := _seen(Vector2(x, y))
		out.append(Vector2(x, y + q.x + (side * r * ROUND * sin(PI * i / 40.0) - BACK) * q.y) * C)
	return out


func _draw_fine() -> void:
	_draw_rings()
	for m: Array in fine:
		var all: PackedVector2Array = m[0]
		var n := int(ceilf((all.size() - 1) * m[2])) + 1
		if n < 2:
			continue
		var pts := PackedVector2Array()
		for p in all.slice(0, n):
			pts.append((p + Vector2(0, _seen(p).x + 0.05)) * C)
		var end := pts[-1]
		var wide: float = FINEST[int(m[3])]
		var way: float = m[1]
		if m[3]:                                              # its end is a point, too
			light.draw_polyline(pts, Fx.INK, wide + 2.4, true)
			_point(end, way, 1.0, Fx.INK, 1.6)
		light.draw_polyline(pts, GOLD, wide, true)
		_point(end, way, 1.0 if m[3] else 0.7, GOLD, 0.0)
		var at: float = m[4]
		if at >= 0.0 and at < 1.0:
			var a := int(at * (n - 1))
			var b := mini(a + 6, n - 1)
			if b > a:
				light.draw_polyline(pts.slice(a, b + 1), Fx.FOAM, wide + 1.6, true)


## A slim lozenge that stands on the end of a thin line.
func _point(at: Vector2, way: float, size: float, col: Color, rim: float) -> void:
	var w := 0.085 * C * size + rim
	var h := 0.24 * C * size + rim * 1.6
	light.draw_colored_polygon(PackedVector2Array([at + Vector2(-w * way, 0), at + Vector2(0, -h), at + Vector2(w * way, 0), at + Vector2(0, h * 0.35)]), col)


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
