class_name Beam
extends Node2D
## One straight bar of light with hard edges, as long as the picture is wide. It is there at once, it is never the same for more than two
## ticks, and in the end it is pinched off.

const C := Art.CELL
const LINE := 1.9

var origin := Vector2.ZERO       ## her feet this tick; it is drawn from there
var a := Vector2.ZERO            ## the mouth it comes out of
var b := Vector2.ZERO            ## where it ends
var thick := 0.3                 ## in cells
var rim: Color = Fx.PALE         ## its two colours: outside,
var heart: Color = Fx.FOAM       ## and inside. The heart is also the air it tears along and the stars at its ends
var spark := 1.0                 ## how large the star is where it comes out
var life := 0
var t := 1
var meets := false               ## there is ground at its end


func _init() -> void:
	material = Pen.FLAT
	add_to_group("shines")


func open(width: float, ticks: int) -> void:
	thick = width
	life = ticks
	t = 0
	show()


func on() -> bool:
	return t < life


func tick(at_feet: Vector2, from: Vector2, to: Vector2, ground: bool) -> void:
	origin = at_feet
	a = from
	b = to
	meets = ground
	go_on(at_feet)


## It stays where it is, whatever she does.
func go_on(at_feet: Vector2) -> void:
	origin = at_feet
	t += 1
	visible = on()
	queue_redraw()


func _draw() -> void:
	var u := float(t) / maxf(life, 1.0)
	var beat := t / 2
	var w := thick * C * (1.34 if t <= 2 else 1.0 if beat % 2 == 0 else 0.86) * (1.0 - pow(clampf((u - 0.45) / 0.55, 0.0, 1.0), 1.7))
	if w < 1.0:
		return
	var from := (a - origin) * C
	var way := (b - a).normalized()
	var up := Vector2(-way.y, way.x)
	var long := a.distance_to(b) * C
	_bar(from, way, up, long, w + LINE * 2.6, Fx.INK)
	_bar(from, way, up, long, w, rim)
	_bar(from, way, up, long, w * 0.64, heart)
	var roll := RandomNumberGenerator.new()
	roll.seed = beat * 77 + life
	for k in 6 + int(thick * 14.0):                                  # the air next to it is torn along
		var off := (w * 0.5 + (0.05 + 0.30 * roll.randf()) * C) * (1.0 if k % 2 == 0 else -1.0)
		var x := (0.4 + 11.0 * roll.randf()) * C
		var one := (0.5 + 1.5 * roll.randf()) * C
		if x + one < long:
			var p := from + way * x + up * off
			Pen.stroke(self, PackedVector2Array([p, p + way * one * 0.7, p + way * one]), 2.6, heart, 0.7)
	_star(from + way * w * 0.10, (w * 1.35 + 0.10 * C) * spark, roll, way)
	if meets:
		_star(from + way * long, w * 1.55 + 0.12 * C, roll, -way)


## Round where it begins, and cut off straight where it ends.
func _bar(from: Vector2, way: Vector2, up: Vector2, long: float, w: float, col: Color) -> void:
	var top := PackedVector2Array()
	var low := PackedVector2Array()
	for i in 9:
		var v := i / 8.0
		var x := w * 0.55 * (1.0 - sqrt(maxf(1.0 - v * v, 0.0))) - w * 0.10
		top.append(from + way * x + up * w * 0.5 * v)
		low.append(from + way * x - up * w * 0.5 * v)
	top.append(from + way * long + up * w * 0.5)
	low.append(from + way * long - up * w * 0.5)
	Pen.band(self, top, low, col)


## Where it comes out and where it goes in: a jagged star that never looks the same twice.
func _star(c: Vector2, r: float, roll: RandomNumberGenerator, way: Vector2) -> void:
	var pts := PackedVector2Array()
	var turn := roll.randf() * TAU
	for k in 18:
		var q := Vector2.from_angle(turn + TAU * (k + roll.randf_range(-0.25, 0.25)) / 18.0)
		var out := roll.randf_range(0.75, 1.30) * (1.0 - 0.25 * maxf(q.dot(way), 0.0)) if k % 2 == 0 else roll.randf_range(0.40, 0.52)
		pts.append(c + q * r * out)
	var idx := PackedInt32Array()
	var fan := PackedVector2Array([c])
	fan.append_array(pts)
	for i in 18:
		idx.append_array([0, i + 1, (i + 1) % 18 + 1])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, fan, PackedColorArray([heart]))
	pts.append(pts[0])
	draw_polyline(pts, Fx.INK, LINE, true)
