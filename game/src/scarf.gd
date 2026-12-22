class_name Scarf
extends Node2D
## Two cloth tails that trail behind the hero. This is the loudest movement cue on screen, so it is simulated
## every tick and drawn as a flat inked ribbon.

const N := 9
const C := Art.CELL
const SUN := Color("ffa92e")
const SHADE := Color("db6428")

class Tail:
	var p := PackedVector2Array()
	var q := PackedVector2Array()
	var seg := 0.17
	var wide := 0.15
	var phase := 0.0
	var drop := 0.0

var tails: Array[Tail] = []
var clock := 0.0
var flash := false            ## all cream for a moment, together with the hero
var origin := Vector2.ZERO    ## the hero's feet this tick; drawing is relative to them


func _init() -> void:
	for k in 2:
		var t := Tail.new()
		t.seg = 0.185 if k == 0 else 0.135
		t.wide = 0.17 if k == 0 else 0.135
		t.phase = k * 1.9
		t.drop = 0.05 * k
		for i in N:
			t.p.append(Vector2.ZERO)
			t.q.append(Vector2.ZERO)
		tails.append(t)


func reset(at: Vector2) -> void:
	for t in tails:
		for i in N:
			t.p[i] = at + Vector2(-0.05 * i, 0.12 * i)
			t.q[i] = t.p[i]


## at: the knot at the back of the neck, in room cells. dir: facing. move: this tick's movement.
func tick(at_feet: Vector2, at: Vector2, dir: float, move: Vector2) -> void:
	clock += 1.0 / 60.0
	origin = at_feet
	for t in tails:
		var root := at + Vector2(-0.08 * dir, t.drop)
		var flow := clampf(absf(move.x) * 6.0, 0.0, 1.0)
		for i in range(1, N):
			var v := (t.p[i] - t.q[i]) * 0.90
			t.q[i] = t.p[i]
			var u := float(i) / N
			var wave := sin(clock * (7.0 + 5.0 * flow) - i * 0.85 + t.phase)
			var wind := Vector2(-0.0035 * dir * (1.0 - flow) - 0.0010, 0.0062 * (1.0 - 0.62 * flow))
			wind += Vector2(0.0, wave * (0.0022 + 0.0075 * flow) * (0.4 + u))
			t.p[i] += v + wind
		t.p[0] = root
		t.q[0] = root
		for _k in 6:
			for i in range(1, N):
				var d := t.p[i] - t.p[i - 1]
				var L := d.length()
				if L < 0.0001:
					continue
				var fix := d * ((L - t.seg) / L)
				if i == 1:
					t.p[1] -= fix
				else:
					t.p[i] -= fix * 0.5
					t.p[i - 1] += fix * 0.5
			for i in range(2, N):           # cloth resists folding flat onto itself
				var d := t.p[i] - t.p[i - 2]
				var L := d.length()
				if L < t.seg * 1.45 and L > 0.0001:
					var push := d * ((t.seg * 1.45 - L) / L) * 0.35
					t.p[i] += push
					if i > 2:
						t.p[i - 2] -= push
			t.p[0] = root
	queue_redraw()


func _draw() -> void:
	for k in [1, 0]:
		if flash:
			_ribbon(tails[k], Art.CREAM, Art.CREAM)
		else:
			_ribbon(tails[k], SUN if k == 0 else SHADE, SHADE if k == 0 else Color("b04c22"))


## All the ink goes down first and the colour on top of it, so a fold never cuts a black line through the cloth.
func _ribbon(t: Tail, light: Color, dark: Color) -> void:
	var pts := _smooth(t.p)
	var n := pts.size()
	var a := PackedVector2Array()
	var b := PackedVector2Array()
	var m := PackedVector2Array()
	var width := PackedFloat32Array()
	var side := Vector2.ZERO
	for i in n:
		var u := float(i) / (n - 1)
		var d := (pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var s := Vector2(d.y, -d.x)
		if i == 0 and s.y > 0.0:
			s = -s
		elif i > 0 and s.dot(side) < 0.0:
			s = -s
		side = s
		var w := t.wide * (0.42 + 0.85 * sin(PI * pow(u, 0.75) * 0.80)) * 0.5
		width.append(w)
		var c := pts[i]
		if i == n - 1:          # notched end
			a.append((c + s * w * 1.15 + d * 0.11) * C)
			b.append((c - s * w * 1.15 + d * 0.02) * C)
		else:
			a.append((c + s * w) * C)
			b.append((c - s * w) * C)
		m.append((c - s * w * 0.10) * C)
	for i in range(1, n - 1):
		draw_circle(pts[i] * C, width[i] * C + 1.8, Art.INK, true, -1.0, true)
	draw_polyline(a, Art.INK, 3.8, true)
	draw_polyline(b, Art.INK, 3.8, true)
	draw_line(a[n - 1], b[n - 1], Art.INK, 3.8, true)
	_band(a, b, light)
	for i in range(1, n - 1):
		draw_circle(pts[i] * C, width[i] * C - 1.6, light, true, -1.0, true)
	_band(m, b, dark)


func _smooth(p: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in p.size() - 1:
		var p0 := p[maxi(i - 1, 0)]
		var p3 := p[mini(i + 2, p.size() - 1)]
		for k in 3:
			out.append(p[i].cubic_interpolate(p[i + 1], p0, p3, k / 3.0) - origin)
	out.append(p[p.size() - 1] - origin)
	return out


func _band(a: PackedVector2Array, b: PackedVector2Array, col: Color) -> void:
	var n := a.size()
	var pts := a.duplicate()
	pts.append_array(b)
	var idx := PackedInt32Array()
	for i in n - 1:
		idx.append_array([i, i + 1, n + i, i + 1, n + i + 1, n + i])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, pts, PackedColorArray([col]))
