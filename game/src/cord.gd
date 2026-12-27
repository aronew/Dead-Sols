class_name Cord
extends Node2D
## A cord between two points: it hangs, swings after her, and pulls tight. A red one holds her twin blades together.
## Only two weights on it are worked out. The line drawn through them is always one clean curve and never a knot.

const C := Art.CELL
const LINE := 1.7

var thick := 0.052
var col := Color("b9433a")
var origin := Vector2.ZERO          ## her feet this tick; it is drawn from there
var a := Vector2.ZERO
var b := Vector2.ZERO
var over := Vector2.INF             ## a hand it runs through after the first end, INF for none
var m := PackedVector2Array([Vector2.ZERO, Vector2.ZERO])
var v := PackedVector2Array([Vector2.ZERO, Vector2.ZERO])
var level: Level = null             ## it lies on the floor of it instead of hanging through. None: there is no floor near
var link := 0.95                    ## a third of its length, as far as it is let out


func _init() -> void:
	material = Pen.FLAT


## at_feet: where she stands. a, b: its two ends. slack: how much of it is loose, in cells.
func tick(at_feet: Vector2, from: Vector2, to: Vector2, hand := Vector2.INF, slack := 2.85) -> void:
	origin = at_feet
	var start := from if hand == Vector2.INF else hand
	if a.distance_to(from) > 4.0:                 # she has been put somewhere else
		for i in 2:
			m[i] = start.lerp(to, (i + 1) / 3.0) + Vector2(0, 0.6)
			v[i] = Vector2.ZERO
	a = from
	b = to
	over = hand
	link = lerpf(link, slack / 3.0, 0.5)
	for i in 2:
		v[i] = (v[i] * 0.90 + Vector2(0, 0.0105)).limit_length(0.5)
	var was := m.duplicate()
	for i in 2:
		m[i] += v[i]
	for _k in 6:
		m[0] = _pull(m[0], start)
		m[1] = _pull(m[1], b)
		var d := m[1] - m[0]
		var l := maxf(d.length(), 0.001)
		var fix := d * ((l - link) / l) * 0.5     # the two keep their distance both ways: the loop stays open
		m[0] += fix
		m[1] -= fix
	if level:
		var under := 0.0
		var steep := level.steep(at_feet)
		for i in range(4, 25, 2):
			var p := start.bezier_interpolate(m[0], m[1], b, i / 28.0)
			under = maxf(under, p.y + thick - at_feet.y - steep * (p.x - at_feet.x))
		for i in 2:
			m[i].y -= under / 0.75                # so much the line moves less than the two that pull at it
	for i in 2:
		v[i] = m[i] - was[i]
	queue_redraw()


func _pull(p: Vector2, to: Vector2) -> Vector2:
	var d := p - to
	return to + d.limit_length(link) if d.length() > 0.55 * link else to + d.normalized() * 0.55 * link


func _draw() -> void:
	var line := PackedVector2Array()
	var start := a
	if over != Vector2.INF:
		var sag := Vector2(0, 0.10 + maxf(0.5 - a.distance_to(over), 0.0) * 0.7)
		for i in 10:
			var u := i / 10.0
			line.append(a.bezier_interpolate(a.lerp(over, 0.3) + sag, a.lerp(over, 0.7) + sag, over, u))
		start = over
	for i in 29:
		line.append(start.bezier_interpolate(m[0], m[1], b, i / 28.0))
	for i in line.size():
		line[i] = (line[i] - origin) * C
	draw_polyline(line, Art.INK, thick * C + LINE * 2.0, true)
	draw_polyline(line, col, thick * C, true)
