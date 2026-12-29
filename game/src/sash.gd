class_name Sash
extends Node2D
## The two ends of a sash or a ribbon. The hero's red one is the loudest movement cue on screen, so they are simulated
## every tick and drawn as flat inked cloth: narrow at the knot, wide at the end, cut like a swallow's tail.

const C := Art.CELL
const N := 9
const LINE := 1.7
const HERO := [[0.128, 0.150, Vector2.ZERO], [0.104, 0.138, Vector2(0, 0.035)]]

class Tail:
	var p := PackedVector2Array()
	var q := PackedVector2Array()
	var seg := 0.12
	var wide := 0.13
	var phase := 0.0
	var root := Vector2.ZERO

var light_ := Color("b9433a")
var dark_ := Color("7c302b")
var tails: Array[Tail] = []
var clock := 0.0
var flat := Color(0, 0, 0, 0)       ## washed with one colour for a moment, together with the hero
var origin := Vector2.ZERO          ## the hero's feet this tick; drawing is relative to them
var lies := 0.0                     ## 0 to 1: she is down on her knees, and it streams flat behind her,
var slope := INF                    ## over a floor that is so steep. INF: there is none to lie on
var kneels := false                 ## she kneels down to look at something: it comes down with her and settles on the floor
var breeze := 0.0                   ## the rest of the last movement, so the cloth settles slowly
var waits := false                  ## only drawn when somebody can see it (show_in),
var stale := false                  ## and it has moved since then


func _init() -> void:
	material = Pen.FLAT
	cut(HERO, light_, dark_)


## ends: how long one of the nine links is, how wide the end is, where it starts from the knot. All in cells.
func cut(ends: Array, light: Color, dark: Color) -> void:
	light_ = light
	dark_ = dark
	tails.clear()
	for e: Array in ends:
		var t := Tail.new()
		t.seg = e[0]
		t.wide = e[1]
		t.root = e[2]
		t.phase = tails.size() * 2.3
		for i in N:
			t.p.append(Vector2.ZERO)
			t.q.append(Vector2.ZERO)
		tails.append(t)


func reset(at: Vector2) -> void:
	for t in tails:
		for i in N:
			t.p[i] = at + Vector2(-0.06, 0.10) * i
			t.q[i] = t.p[i]


## Whoever wears it is somewhere else all of a sudden, with her feet there and the knot at this place: it is there too, the way it hangs, and at rest.
## turned: she looks the other way now.
func comes(feet: Vector2, at: Vector2, turned: bool) -> void:
	for t in tails:
		var was := t.p[0]
		for i in N:
			t.p[i] = at + t.root + (t.p[i] - was) * Vector2(-1.0 if turned else 1.0, 1.0)
			t.q[i] = t.p[i]
	origin = feet
	queue_redraw()


## at: the knot at the back of the waist, in room cells. dir: facing. move: this tick's movement.
func tick(at_feet: Vector2, at: Vector2, dir: float, move: Vector2) -> void:
	clock += 1.0 / 60.0
	origin = at_feet
	breeze = lerpf(breeze, clampf(move.length() * 6.0, 0.0, 1.0), 0.12)
	var gust := 0.5 + 0.5 * sin(clock * 1.1) * sin(clock * 0.37 + 1.0)
	for t in tails:
		var k := t.phase / 2.3
		if kneels:                                            # or it would stand up over her while she goes down
			var with := at + t.root - t.p[0]
			for i in range(1, N):
				t.p[i] += with
				t.q[i] += with
		for i in range(1, N):
			var v := (t.p[i] - t.q[i]) * 0.90
			t.q[i] = t.p[i]
			var u := float(i) / (N - 1)
			var wave := sin(clock * (3.4 + 11.0 * breeze) - i * 0.80 + t.phase)
			# at rest: weight, and a light wind from the front that comes and goes
			var pull := Vector2(-dir * (0.0026 + 0.0022 * gust + 0.0012 * k), 0.0056 * (1.0 - 0.62 * breeze))
			pull.y += wave * (0.0009 + 0.0075 * breeze) * (0.30 + u)
			pull.x += cos(clock * 2.3 - i * 0.7 + t.phase) * 0.0007 * (1.0 - breeze)
			t.p[i] += v + pull
		t.p[0] = at + t.root
		t.q[0] = t.p[0]
		# it bends only so far from one link to the next, and wants to be straight again: a whip, never a coil
		var bent := 0.0
		for i in range(2, N):
			var a := t.p[i - 1] - t.p[i - 2]
			var turn := wrapf((t.p[i] - t.p[i - 1]).angle() - a.angle(), -PI, PI)
			var to := clampf(clampf(turn * 0.93, -0.62, 0.62), -1.9 - bent, 1.9 - bent)
			bent += to
			if absf(to - turn) > 0.001:
				var spot := t.p[i - 1] + Vector2.from_angle(a.angle() + to) * t.seg
				t.p[i] = t.p[i].lerp(spot, 0.55)
		for _k in 7:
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
				if L < t.seg * 1.5 and L > 0.0001:
					var push := d * ((t.seg * 1.5 - L) / L) * 0.35
					t.p[i] += push
					if i > 2:
						t.p[i - 2] -= push
			t.p[0] = at + t.root
		if lies > 0.01 and slope < INF:                       # never through the floor she slides on
			for i in range(1, N):                             # at once, or her drop would throw it up and down like a whip
				var u := float(i) / (N - 1)
				var to := at + t.root + Vector2(-dir, -dir * slope * 0.9 - 0.10 + 0.16 * u + 0.13 * u * sin(clock * 15.0 - i * 0.85 + t.phase)) * t.seg * i
				t.p[i] = t.p[i].lerp(to, 0.24 * lies)
				t.p[i].y = minf(t.p[i].y, at_feet.y + slope * (t.p[i].x - at_feet.x) - 0.07 - 0.03 * (t.phase / 2.3))
		if kneels:
			for i in range(1, N):
				t.p[i].y = minf(t.p[i].y, at_feet.y - 0.07 - 0.03 * k)
	if waits:
		stale = true
	else:
		queue_redraw()


## seen: the part of the room on screen; at: where its owner's feet are drawn, both in cells. The longest one hangs a cell from its knot.
func show_in(seen: Rect2, at: Vector2) -> void:
	if stale and seen.grow(3.0).has_point(at + tails[0].p[0] - origin):
		stale = false
		queue_redraw()


func _draw() -> void:
	for k in range(tails.size() - 1, -1, -1):
		var tone := Color(flat, 1.0)
		_ribbon(tails[k], (light_ if k == 0 else light_.lerp(dark_, 0.30)).lerp(tone, flat.a), dark_.lerp(tone, flat.a))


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
		var w := t.wide * (0.30 + 0.70 * pow(u, 0.75)) * 0.5
		width.append(w)
		a.append((pts[i] + s * w) * C)
		b.append((pts[i] - s * w) * C)
		m.append((pts[i] - s * w * (0.15 + 0.35 * sin(u * 5.0 + t.phase))) * C)
	var e := n - 1
	var way := (pts[e] - pts[e - 1]).normalized() * C
	var tip_a := a[e] + way * 0.085
	var tip_b := b[e] + way * 0.060
	var notch := pts[e] * C - way * 0.030
	var knots := PackedVector2Array()
	var thick := PackedFloat32Array()
	var thin := PackedFloat32Array()
	for i in range(1, e):
		knots.append(pts[i] * C)
		thick.append(width[i] * C + LINE * 0.5)
		thin.append(width[i] * C - 0.8)
	Pen.dots(self, knots, thick, Art.INK)
	var rim := a.duplicate()
	rim.append_array([tip_a, notch, tip_b])
	for i in range(e, -1, -1):
		rim.append(b[i])
	draw_polyline(rim, Art.INK, LINE * 2.0, true)
	Pen.band(self, a, b, light)
	Pen.dots(self, knots, thin, light)
	_tip(a[e], b[e], tip_a, tip_b, notch, light)
	Pen.band(self, m, b, dark)
	_tip(m[e], b[e], m[e].lerp(notch, 0.8), tip_b, notch, dark)


func _tip(a: Vector2, b: Vector2, ta: Vector2, tb: Vector2, notch: Vector2, col: Color) -> void:
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), PackedInt32Array([0, 2, 4, 0, 4, 1, 1, 4, 3]),
		PackedVector2Array([a, b, ta, tb, notch]), PackedColorArray([col]))
	draw_polyline(PackedVector2Array([a, ta, notch, tb, b]), col, 1.2, true)


func _smooth(p: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in p.size() - 1:
		var p0 := p[maxi(i - 1, 0)]
		var p3 := p[mini(i + 2, p.size() - 1)]
		for k in 3:
			out.append(p[i].cubic_interpolate(p[i + 1], p0, p3, k / 3.0) - origin)
	out.append(p[p.size() - 1] - origin)
	return out
