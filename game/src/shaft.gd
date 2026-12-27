class_name Shaft
extends Node2D
## A shaft of lantern light that falls from high up into a ring on the floor: hard edges, narrow above and as wide as the ring below. It is there at
## once, it never looks the same for more than two ticks, and in the end it closes to a line.

const C := Art.CELL
const LINE := 1.9
const RISES := 15.0              ## so high it goes where no roof is
const SLOPES := 0.078            ## so much narrower on either side with every cell
const EDGE := Color("f0953a")    ## from its edge inwards: the paper of the lantern,
const WARM := Color("fcc877")    ## its flame,
const STAYS := 8                 ## ticks it stands,
const LIFE := 18                 ## and until nothing of it is left

var foot := Vector2.ZERO         ## the middle of the ring
var top := 0.0                   ## the row where it comes in
var wide := 1.05
var floors: Array[PackedVector2Array] = []
var t := 0
var roll := 0


func _init() -> void:
	material = Pen.FLAT


func open(at: Vector2, half: float, level: Level, on: Array[PackedVector2Array]) -> void:
	foot = at
	wide = half
	floors = on
	roll = randi() % 9999
	top = at.y - 1.0
	while top > at.y - RISES and not level.solid(floori(at.x), floori(top - 0.25)):
		top -= 0.25


func tick() -> void:
	t += 1
	queue_redraw()
	if t > LIFE:
		queue_free()


## How far up the light at the edge of the ring has come in: half as wide as it is at this height.
func _wide(y: float) -> float:
	return maxf(wide - (foot.y - y) * SLOPES, 0.14)


func _draw() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = roll + t / 2
	if t <= 2:                                              # the first drawing: nothing but light, wider than it will ever be again
		_bar(1.12, Fx.FOAM, LINE * 1.4)
		_crown(dice, 1.12, 1.5)
		return
	var k := 1.0 if (t / 2) % 2 == 0 else 0.95
	if t > STAYS:                                           # it closes
		k = pow(1.0 - float(t - STAYS) / (LIFE - STAYS + 1), 1.6)
	if k < 0.12:                                            # a thread of it is left
		var a := Vector2(foot.x, top) * C
		draw_line(a, foot * C, Fx.INK, 2.2 + LINE * 1.4 + 30.0 * k, true)
		draw_line(a, foot * C, Fx.FOAM, 2.2 + 30.0 * k, true)
		return
	_bar(k, EDGE, LINE)
	_bar(k * 0.80, WARM)
	_bar(k * (0.52 if (t / 2) % 2 == 0 else 0.44), Fx.FOAM)
	if t <= STAYS + 2:
		_streams(dice, k)
		_crown(dice, k, 1.0)


## So much of the shaft, seen from its middle, down to the near edge of the ring on every floor it falls on.
func _bar(part: float, col: Color, ink := 0.0) -> void:
	for l in floors:
		var low := PackedVector2Array()
		var up := PackedVector2Array()
		for i in 25:
			var u := -cos(PI * i / 24.0)                      # close together where the ellipse turns
			var x := foot.x + u * wide * part
			if x < l[0].x - 0.06 - maxf(part - 1.0, 0.0) * wide or x > l[-1].x + 0.06 + maxf(part - 1.0, 0.0) * wide:
				continue
			low.append(Vector2(x, _floor(l, x) - Marks.BACK + sqrt(maxf(1.0 - u * u, 0.0)) * wide * part * Marks.ROUND) * C)
			up.append(Vector2(foot.x + u * _wide(top) * part, top) * C)
		if low.size() < 2:
			continue
		Pen.band(self, up, low, col)
		if ink > 0.0:
			var rim := low.duplicate()
			rim.insert(0, up[0])
			rim.append(up[-1])
			draw_polyline(rim, Fx.INK, ink, true)


func _floor(l: PackedVector2Array, x: float) -> float:
	for i in range(1, l.size()):
		if l[i].x >= x:
			return lerpf(l[i - 1].y, l[i].y, clampf(inverse_lerp(l[i - 1].x, l[i].x, x), 0.0, 1.0))
	return l[-1].y


## The light runs down in it, and the air beside it is torn along.
func _streams(dice: RandomNumberGenerator, k: float) -> void:
	for i in 12:
		var beside := i % 3 == 0
		var u := (1.12 + 0.35 * dice.randf()) * (1.0 if i % 2 == 0 else -1.0) if beside else dice.randf_range(-0.9, 0.9) * k
		var y := lerpf(maxf(top, foot.y - 8.0), foot.y - 0.5, dice.randf())
		var y2 := minf(y + dice.randf_range(0.8, 2.4), foot.y - 0.05)
		var a := Vector2(foot.x + u * _wide(y), y) * C
		var b := Vector2(foot.x + u * _wide(y2), y2) * C
		var pts := PackedVector2Array([a, a.lerp(b, 0.4), a.lerp(b, 0.75), b])
		Pen.stroke(self, pts, 3.0 if beside else 4.2, Fx.FOAM if beside or absf(u) > 0.5 * k else EDGE, 0.75)


## Where it meets the floor it stands up in points, those at its edges the furthest.
func _crown(dice: RandomNumberGenerator, k: float, high: float) -> void:
	for side: float in [-1.0, 1.0]:
		for i in 6:
			var u := side * (0.70 + 0.075 * i) * k
			var x := foot.x + u * wide
			var on := INF
			for l in floors:
				if x >= l[0].x - 0.12 and x <= l[-1].x + 0.12:
					on = _floor(l, x)
			if on == INF:
				continue
			var h := dice.randf_range(0.16, 0.34) * (0.6 + 0.17 * i) * high
			var w := dice.randf_range(0.035, 0.06)
			var at := Vector2(x, on - Marks.BACK + 0.01 + sqrt(maxf(1.0 - u * u, 0.0)) * wide * Marks.ROUND * 0.7) * C
			var tip := at + Vector2(side * h * (0.25 + 0.14 * i), -h) * C
			var pts := PackedVector2Array([at + Vector2(-w * C, 0), tip, at + Vector2(w * C, 0)])
			draw_polyline(PackedVector2Array([pts[0], pts[1], pts[2]]), Fx.INK, LINE * 1.6, true)
			draw_colored_polygon(pts, Fx.FOAM)
