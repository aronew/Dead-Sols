class_name WhiteBird
extends Node2D
## The white bird. Wherever it is, there is something hidden (secret.gd), and it knows the way in. It sits among the pigeons, but it is none of
## them: it does what it does for her, it is much larger, and it has two long feathers in its tail that follow every turn it takes. So it has
## a class of its own, which is only there where a room hides something.
## Its places come from the secret: where it sits, where it goes in, and where it stays inside.

const C := Art.CELL
const INK := Color("12201d")
const LINE := 1.75                    ## as on the characters: it has to stand out from a pale sky
const LIGHT := Color("fbfaf1")
const SHADE := Color("b9c9c8")
const DEEP := Color("93a9ab")         ## the wing on the far side, where it lies in its own shadow
const HORN := Color("d8643c")         ## beak and legs
const TIP := Color("41606b")
const MOUTH := Color("8f2f2c")

const FLIGHT := 96                    ## ticks from the rock up, round and in: long enough for eyes that are busy elsewhere
const GATHERS := 5                    ## it crouches before it jumps up
const HOP := 40                       ## the short way in
const DIVE := 116                     ## from its lookout down to its perch
const TURNS := 12                     ## the hop that turns it round where it sits
const HIGH := Vector2(0, -0.36)       ## the middle of its body over its feet: from there it takes off, and there it lands
const OUT := 46                       ## and the way out again
const LINKS := 13
const TAILS := [[0.158, -1.0], [0.126, 1.0]]        ## the two of them: how long one link is, and the side it swings to first

const SIZE := 0.94

## The drawings of one beat of its wings, two ticks each: elbow, wrist, the tip, where the long feathers of the hand end and the short ones of the arm
## begin, and where those end at the body. Measured from the shoulder; it flies to the right. The last number: one sees its under side, or its upper one,
## and where it points at us, how few feathers there are to see.
const BEAT := [
	[Vector2(-0.07, -0.20), Vector2(0.02, -0.45), Vector2(-0.07, -1.02), Vector2(-0.33, -0.60), Vector2(-0.31, -0.09), 0],
	[Vector2(0.02, -0.18), Vector2(0.17, -0.40), Vector2(0.28, -0.93), Vector2(-0.12, -0.60), Vector2(-0.29, -0.09), 0],
	[Vector2(0.07, 0.03), Vector2(0.13, 0.09), Vector2(0.21, 0.48), Vector2(-0.12, 0.33), Vector2(-0.27, 0.08), 1, 3],
	[Vector2(0.02, 0.09), Vector2(0.09, 0.31), Vector2(0.14, 0.98), Vector2(-0.18, 0.59), Vector2(-0.29, 0.10), 1],
	[Vector2(-0.03, 0.10), Vector2(0.02, 0.31), Vector2(-0.13, 0.94), Vector2(-0.32, 0.50), Vector2(-0.31, 0.08), 1],
	[Vector2(0.03, 0.05), Vector2(0.02, 0.13), Vector2(-0.36, 0.48), Vector2(-0.39, 0.23), Vector2(-0.32, 0.05), 1, 3],
	[Vector2(-0.09, -0.10), Vector2(-0.01, -0.18), Vector2(-0.60, -0.28), Vector2(-0.45, -0.09), Vector2(-0.33, 0.01), 0],
	[Vector2(-0.10, -0.18), Vector2(-0.03, -0.37), Vector2(-0.45, -0.80), Vector2(-0.45, -0.40), Vector2(-0.33, -0.05), 0],
]
const BOB := [0.0, -0.010, -0.032, -0.048, -0.034, -0.012, 0.010, 0.012]       ## the stroke down lifts it
const GLIDE := [Vector2(-0.05, -0.11), Vector2(0.07, -0.23), Vector2(-0.50, -0.60), Vector2(-0.46, -0.24), Vector2(-0.33, -0.02), 0]
const SWEPT := [Vector2(0.00, -0.02), Vector2(0.05, -0.05), Vector2(-0.82, 0.02), Vector2(-0.50, 0.075), Vector2(-0.30, 0.075), 1, 3]        ## as it goes into the leaves

static var LOOK: ShaderMaterial = _look()       ## to draw it once beforehand. Each bird has one of its own: each knows where its own hole is

class Tail:
	var p := PackedVector2Array()
	var q := PackedVector2Array()     ## a tick ago
	var fell := PackedFloat32Array()   ## how its pieces lay when it came down,
	var behind := PackedFloat32Array() ## and on which side of it each of them is now, 1 when it looks to the right
	var seg := 0.13
	var side := 1.0

var level: Level
var perch := Vector2.ZERO             ## where it sits and calls,
var mouth := Vector2.ZERO             ## where it goes in,
var nest := Vector2.ZERO              ## and where it stays inside
var way := 1.0                        ## the mouth lies to the right (1) or to the left (-1) of the perch

var mood := "sit"                     ## sit, call, stare, fly, home
var t := 0                            ## ticks in this mood
var pos := Vector2.ZERO
var last := Vector2.ZERO
var dir := 1.0                        ## the way its body looks,
var eyes := 1.0                       ## and the way its head does
var idle := "still"                   ## what it does while it sits: still, about, up, preen
var idle_left := 40
var settled := 1000                   ## ticks since it came down
var left_y := INF                     ## the floor it has just taken off from
var floor_y := 0.0                    ## under it: the long feathers lie on it
var trip: Array[Vector2] = []         ## where it is in every tick of its flight
var nose := 0.0                       ## which way it points in the air, as an angle: it turns through every angle between two,
var nose_was := 0.0                   ## so its tail never leaves its body
var hop := 0                          ## ticks left of the little hop with which it turns round,
var hop_in := 0                       ## ticks until it does,
var looks_to := 1.0                   ## and where to
var crouch := 0                       ## ticks it still gathers itself before it jumps up
var goes := ""                        ## and what for: in, hop, out, nest
var beat := 0.0
var tails: Array[Tail] = []
var rng := RandomNumberGenerator.new()
var clock := 0
var between := 1.0
var head_was := 0                     ## ticks since its head last turned: it turns in one drawing between two


static func _look() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/into_dark.gdshader")
	return m


func _init() -> void:
	material = _look()
	rng.seed = 5
	for e: Array in TAILS:
		var s := Tail.new()
		s.seg = e[0]
		s.side = e[1]
		s.p.resize(LINKS)
		s.q.resize(LINKS)
		s.fell.resize(LINKS)
		s.behind.resize(LINKS)
		tails.append(s)


# ------------------------------------------------------------------ what it does
## It sits there as if it had always sat there.
func put(at: Vector2, looks: float, mood_ := "sit") -> void:
	pos = at
	last = at
	dir = looks
	eyes = looks
	looks_to = looks
	hop = 0
	hop_in = 0
	mood = mood_
	t = 0
	floor_y = at.y
	settled = 1000
	for s in tails:
		s.behind.fill(looks)
	_lie()
	for s in tails:
		s.q = s.p.duplicate()


## A flight through these points, so many ticks long. fast: how fast it is at each of them, compared with the others.
func flies(what: String, through: Array, fast: Array, ticks: int) -> void:
	crouch = GATHERS if mood in ["sit", "call", "stare"] else 0
	hop = 0
	hop_in = 0
	goes = what
	left_y = floor_y if crouch > 0 else INF
	if crouch > 0:
		through[0] += HIGH
	if mood == "home":                                          # it was not to be seen: its feathers lie behind it
		var back := ((through[0] as Vector2) - (through[1] as Vector2)).normalized()
		for s in tails:
			for i in LINKS:
				s.p[i] = pos + back * (0.47 + s.seg * i)
			s.q = s.p.duplicate()
	if mood != "fly":
		nose = (-0.55 if dir > 0.0 else PI + 0.55) if crouch > 0 else ((through[1] as Vector2) - (through[0] as Vector2)).angle()
		nose_was = nose
	mood = "fly"
	t = 0
	beat = 7.0
	trip = _timed(through, fast, ticks)


## When the flock is up: out against the way they take, so that it is alone from its first beat on, over her in a wide turn, and straight in.
func flees() -> void:
	var s := way
	dir = -s
	eyes = -s
	flies("in", [pos, pos + Vector2(-1.15 * s, -0.75), pos + Vector2(-2.5 * s, -2.6), pos + Vector2(-3.9 * s, -4.15), pos + Vector2(-5.3 * s, -3.75),
			mouth + Vector2(-5.6 * s, -2.05), mouth + Vector2(-2.9 * s, -0.95), mouth, mouth + Vector2(1.3 * s, 0.15)],
			[0.45, 0.95, 0.95, 0.78, 0.85, 1.15, 1.45, 1.5, 1.4], FLIGHT)


## From a place she passes first: up with the flock there, over its edge, and down before her eyes to where it calls.
func dives() -> void:
	var s := -way
	dir = s
	eyes = s
	flies("down", [pos, pos + Vector2(0.55 * s, -0.9), pos + Vector2(1.9 * s, -2.0), pos + Vector2(4.2 * s, -2.4), pos + Vector2(5.8 * s, -0.4), pos + Vector2(5.0 * s, 2.8),
			perch + Vector2(9.8 * s, -5.0), perch + Vector2(4.7 * s, -3.4), perch + Vector2(1.4 * s, -1.5), perch + HIGH],
			[0.45, 0.95, 0.95, 0.80, 0.95, 1.35, 1.4, 1.2, 0.8, 0.35], DIVE)


## The short way in, when she has come close.
func slips() -> void:
	var s := way
	flies("in", [pos, pos + Vector2(-0.10 * s, -0.75), pos.lerp(mouth, 0.55) + Vector2(0, -0.75), mouth, mouth + Vector2(1.3 * s, 0.05)], [0.35, 0.7, 1.0, 1.5, 1.5], HOP)


## Out of the leaves again, and down on its perch.
func comes() -> void:
	var s := way
	flies("out", [mouth + Vector2(0.8 * s, 0.25), mouth, mouth.lerp(perch, 0.42) + Vector2(0, -0.90), mouth.lerp(perch, 0.82) + Vector2(0, -0.90), perch + HIGH], [1.2, 1.2, 0.9, 0.6, 0.32], OUT)


## Inside, from the mouth to where it stays.
func goes_home() -> void:
	var s := way
	flies("nest", [pos, pos.lerp(nest, 0.45) + Vector2(0, -0.15), nest + Vector2(-0.30 * s, -0.70), nest + HIGH], [1.4, 1.0, 0.6, 0.3], maxi(roundi(pos.distance_to(nest) * 9.0), 24))


func tick() -> void:
	t += 1
	clock += 1
	head_was += 1
	last = pos
	if mood == "fly":
		_fly()
	else:
		_potter()
	_tails()


func _fly() -> void:
	if crouch > 0:
		crouch -= 1
		t = 0
		if crouch == 0:
			pos = trip[0]
			last = pos
		return
	var i := mini(t, trip.size() - 1)
	pos = trip[i]
	var v := pos - last
	nose_was = nose
	if v.length() > 0.004:
		var to := v.angle()
		if goes in ["out", "nest", "down"]:                     # it comes down breast first
			var side := signf(v.x) if absf(v.x) > 0.01 else dir
			var up := lerpf(clampf(atan2(v.y, absf(v.x)), -0.95, 0.70), -0.52, smoothstep(-24.0, -6.0, t - trip.size()))
			to = up if side > 0.0 else PI - up
		nose = lerp_angle(nose, to, 0.30)
	if absf(cos(nose)) > 0.04:
		dir = signf(cos(nose))
	eyes = dir
	floor_y = INF
	beat += 1.0 / (2.0 if t < 26 or v.y < -0.05 else 2.6)
	if i < trip.size() - 1:
		return
	match goes:
		"out", "down":
			put_down(perch)
		"nest":
			put_down(nest)
			mood = "home"


## It has landed the way it flew. If that is not the way it wants to look, it turns round once it has folded its wings.
func put_down(at: Vector2) -> void:
	pos = at
	last = at
	floor_y = at.y
	eyes = dir
	looks_to = -way
	hop = 0
	hop_in = 24 if dir != looks_to else 0
	mood = "sit"
	t = 0
	idle = "still"
	idle_left = 50
	_landed()


## While it sits. It holds still for long, and then only the head moves: once here, once there.
func _potter() -> void:
	if hop_in > 0:
		hop_in -= 1
		if hop_in == 0:
			hop = TURNS
			eyes = looks_to
			head_was = 0
	elif hop > 0:
		hop -= 1
		if hop == TURNS / 2:
			dir = looks_to
	if mood in ["call", "stare"]:
		return
	idle_left -= 1
	if idle_left > 0:
		return
	var r := rng.randf()
	var was := eyes
	if idle != "still" and r < 0.6:
		idle = "still"
		eyes = dir if rng.randf() < 0.75 else -dir
		idle_left = rng.randi_range(45, 110)
	elif r < 0.45:
		idle = "about"
		eyes = -eyes
		idle_left = rng.randi_range(24, 60)
	elif r < 0.75:
		idle = "up"
		idle_left = rng.randi_range(22, 44)
	else:
		idle = "preen"
		eyes = dir
		idle_left = rng.randi_range(60, 96)
	if was != eyes:
		head_was = 0


## How much of its side one sees, to the right or to the left: while it turns round on the spot it gets narrow.
func _side() -> float:
	if hop == 0:
		return dir
	return dir * maxf(absf(cos(PI * float(hop - hop % 2) / TURNS)), 0.34)


func _lift() -> float:
	return -0.15 * sin(PI * float(hop - hop % 2) / TURNS)


func looks_at(x: float) -> void:
	var to := signf(x - pos.x) if absf(x - pos.x) > 0.2 else eyes
	if to != eyes:
		eyes = to
		head_was = 0
	idle = "still"
	idle_left = 30


func calls() -> void:
	mood = "call"
	t = 0


## A curve through these points as one point for every tick.
static func _timed(p: Array, fast: Array, ticks: int) -> Array[Vector2]:
	var at: Array[Vector2] = []
	var when := PackedFloat32Array()
	var sum := 0.0
	for i in p.size() - 1:
		for k in 16:
			var u := k / 16.0
			var a: Vector2 = p[i]
			var x := a.cubic_interpolate(p[i + 1], p[maxi(i - 1, 0)], p[mini(i + 2, p.size() - 1)], u)
			if not at.is_empty():
				sum += at[-1].distance_to(x) / lerpf(fast[i], fast[i + 1], u)
			at.append(x)
			when.append(sum)
	sum += at[-1].distance_to(p[-1]) / fast[-1]
	at.append(p[-1])
	when.append(sum)
	var out: Array[Vector2] = []
	var j := 0
	for n in ticks + 1:
		var w := sum * n / ticks
		while j < when.size() - 2 and when[j + 1] < w:
			j += 1
		out.append(at[j].lerp(at[j + 1], clampf((w - when[j]) / maxf(when[j + 1] - when[j], 0.0001), 0.0, 1.0)))
	return out


# ------------------------------------------------------------------ the two long feathers
func _tail_root() -> Vector2:
	if mood == "fly" and crouch == 0:
		return pos + _turn(1.0) * Vector2(-0.50, 0.008) * SIZE
	return pos + Vector2(-0.50 * _side(), -0.172 + _lift()) * SIZE


## The way this feather lies when it is at rest, from piece to piece: 0 is straight back, more is down. Down to the floor and up again in a curl.
## Where it sits high over the ground they hang.
func _rest(s: Tail, i: int) -> float:
	var u := float(i) / (LINKS - 1)
	var breath := 0.05 * sin(clock * 0.021 + s.side)
	if mood == "home":
		return lerpf(0.80, 1.66 + breath, smoothstep(0.0, 0.30, u)) - (0.62 + 0.30 * s.side) * smoothstep(0.55, 1.0, u)
	return lerpf(0.42, -1.15 + 0.32 * s.side + breath, smoothstep(0.05, 1.0, u))


## How low they may come: where it sits, takes off or lands they lie on the floor.
func _ground() -> float:
	if mood == "home":
		return INF
	if mood != "fly" or crouch > 0:
		return floor_y - 0.03
	if goes in ["out", "down"] and t > trip.size() - 24:
		return perch.y - 0.03
	return left_y - 0.03 if t < 16 else INF


## It has just come down: this is how they still lie in the air.
func _landed() -> void:
	settled = 0
	for s in tails:
		for i in range(1, LINKS):
			var d := s.p[i] - s.p[i - 1]
			var a := atan2(d.y, -dir * d.x)
			s.fell[i] = a if i == 1 else s.fell[i - 1] + wrapf(a - s.fell[i - 1], -PI, PI)
			s.behind[i] = dir


func _tails() -> void:
	if mood != "fly" or crouch > 0:
		settled += 1
		_lie()
	else:
		_trail()


## While it sits: from the way they came down to the way they rest, the tips last, and a little beyond it and back.
## Where it turns round they follow it to the other side.
func _lie() -> void:
	var ground := _ground()
	for s in tails:
		s.q = s.p.duplicate()
		s.p[0] = _tail_root()
		for i in range(1, LINKS):
			var u := float(i) / (LINKS - 1)
			var late := maxf(settled - 7.0 * u, 0.0)
			var a := lerpf(s.fell[i], _rest(s, i), 1.0 - exp(-late / 9.0) * cos(late / 7.0)) if settled < 90 else _rest(s, i)
			s.behind[i] = move_toward(lerpf(s.behind[i], dir, lerpf(0.34, 0.17, u)), dir, 0.01)
			s.p[i] = s.p[i - 1] + Vector2(-s.behind[i] * cos(a), sin(a)) * s.seg
			s.p[i].y = minf(s.p[i].y, ground)


## While it flies: they are drawn after it, and it takes a while until a turn has gone through them.
func _trail() -> void:
	var root := _tail_root()
	var ground := _ground()
	for s in tails:
		s.q[0] = s.p[0]
		s.p[0] = root
		for i in range(1, LINKS):
			var u := float(i) / (LINKS - 1)
			var go := (s.p[i] - s.q[i]) * 0.86
			s.q[i] = s.p[i]
			go.y += 0.0012 + sin(clock * 0.19 - i * 0.55 + s.side) * 0.0052 * u
			s.p[i] += go
		for n in 6:
			for i in range(1, LINKS):
				var d := s.p[i] - s.p[i - 1]
				var off := d.length() - s.seg
				var by := d.normalized() * off if d.length() > 0.0001 else Vector2(-dir * s.seg, 0)
				if i == 1:
					s.p[i] -= by
				else:
					s.p[i - 1] += by * 0.35
					s.p[i] -= by * 0.65
			for i in range(2, LINKS):                          # a feather bends, but it does not fold
				var a := s.p[i - 1] - s.p[i - 2]
				var turn := a.angle_to(s.p[i] - s.p[i - 1])
				if absf(turn) > 0.34:
					s.p[i] = s.p[i].lerp(s.p[i - 1] + a.rotated(clampf(turn, -0.34, 0.34)), 0.6)
			for i in range(1, LINKS):
				s.p[i].y = minf(s.p[i].y, ground)
		s.p[1] = root + (s.p[1] - root).lerp((_turn(1.0) * Vector2(-1, 0.04)).normalized() * s.seg, 0.55)      # out of the body it leaves the way the body lies


# ------------------------------------------------------------------ drawing
func show_at(part: float) -> void:
	between = part
	queue_redraw()


## How it lies in the air: it looks the way it flies, and where it turns round one sees its back for a moment, narrow.
func _turn(part: float) -> Transform2D:
	var a := lerp_angle(nose_was, nose, part)
	var ahead := Vector2.from_angle(a)
	var side := ahead.x * 2.2
	side = signf(side) * clampf(absf(side), 0.45, 1.0) if side != 0.0 else 0.45
	return Transform2D(ahead, Vector2(-ahead.y, ahead.x) * side, Vector2.ZERO)


func _draw() -> void:
	var at := last.lerp(pos, between)
	_draw_tails(at)
	var k := C * SIZE
	if mood == "fly" and crouch == 0:
		draw_set_transform((at + Vector2(0, BOB[int(beat) % BEAT.size()])) * C)
		_draw_flying(_turn(between).scaled(Vector2(k, k)))
	elif mood == "fly":                                          # it gathers itself: lower and broader, one drawing
		draw_set_transform(at * C)
		_draw_sitting(Transform2D(Vector2(dir * k * 1.05, 0), Vector2(0, k * 0.86), Vector2.ZERO))
	else:
		draw_set_transform((at + Vector2(0, _lift())) * C)
		_draw_sitting(Transform2D(Vector2(_side() * k, 0), Vector2(0, k), Vector2.ZERO))
	draw_set_transform(Vector2.ZERO)


## A closed outline through the points, with soft corners.
static func _round(at: Transform2D, p: Array, fine := 4) -> PackedVector2Array:
	var n := p.size()
	var out := PackedVector2Array()
	for i in n:
		var a: Vector2 = p[i]
		for k in fine:
			out.append(at * a.cubic_interpolate(p[(i + 1) % n], p[(i + n - 1) % n], p[(i + 2) % n], float(k) / fine))
	return out


## A line of points with a width at each of them, as one shape.
static func _band(p: PackedVector2Array, w: PackedFloat32Array) -> PackedVector2Array:
	var a := PackedVector2Array()
	var b := PackedVector2Array()
	for i in p.size():
		var d := (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]).normalized()
		var s := Vector2(-d.y, d.x) * w[i]
		a.append(p[i] + s)
		b.append(p[i] - s)
	b.reverse()
	a.append_array(b)
	return a


## The two sides of such a shape.
static func _sides(p: PackedVector2Array) -> Array:
	var n := p.size() / 2
	var b := p.slice(n)
	b.reverse()
	return [p.slice(0, n), b]


static func _curve(p: Array, fine := 5) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in p.size() - 1:
		for k in fine:
			out.append((p[i] as Vector2).cubic_interpolate(p[i + 1], p[maxi(i - 1, 0)], p[mini(i + 2, p.size() - 1)], float(k) / fine))
	out.append(p[-1])
	return out


## Several shapes that belong together, with one ink line round all of them: [shape, colour].
func _together(them: Array, line := LINE) -> void:
	for q: Array in them:
		var edge: PackedVector2Array = (q[0] as PackedVector2Array).duplicate()
		edge.append(edge[0])
		draw_polyline(edge, INK, line * 2.0, true)
	for q: Array in them:
		if q.size() > 2:                                         # a band: it may bend as far as it likes
			var two := _sides(q[0])
			Pen.band(self, two[0], two[1], q[1])
		else:
			_fill(q[0], q[1])


## A shape without a line of its own. Its rim fades over a pixel, or it would have steps.
func _fill(p: PackedVector2Array, col: Color) -> void:
	draw_colored_polygon(p, col)
	var edge := p.duplicate()
	edge.append(p[0])
	draw_polyline(edge, col, 0.9, true)


func _line(p: PackedVector2Array, w := LINE, col := INK) -> void:
	draw_polyline(p, col, w, true)


## One feather from here to there: narrow where it grows, widest behind its middle, pointed and yet round at the end.
static func _feather(a: Vector2, b: Vector2, wide: float, bend := 0.0) -> PackedVector2Array:
	var d := b - a
	var s := Vector2(-d.y, d.x)
	var side := s.normalized() * wide
	var c := func(u: float) -> Vector2: return a + d * u + s * bend * 4.0 * u * (1.0 - u)
	return PackedVector2Array([c.call(0.0) - side * 0.5, c.call(0.35) - side * 0.9, c.call(0.68) - side, c.call(0.87) - side * 0.66, c.call(0.97) - side * 0.22, c.call(1.0),
			c.call(0.97) + side * 0.22, c.call(0.87) + side * 0.66, c.call(0.68) + side, c.call(0.35) + side * 0.9, c.call(0.0) + side * 0.5])


## A wing in one of its drawings. far: the one behind the body.
func _wing(at: Transform2D, w: Array, far: bool) -> void:
	var e: Vector2 = w[0]
	var r: Vector2 = w[1]
	var tip: Vector2 = w[2]
	var k: Vector2 = w[3]
	var b: Vector2 = w[4]
	var above: bool = w[5] == 1
	var ends := (k - r).cross(tip - r)
	var tone := DEEP if far else (LIGHT if above else SHADE)
	var them := []
	var many: int = w[6] if w.size() > 6 else 5
	for i in many:                                               # the short ones, from the body out
		var u := i / (many - 1.0)
		var from := Vector2(-0.02, 0.0).lerp(e, u * 1.4) if u < 0.7 else e.lerp(r, (u - 0.7) / 0.3 * 0.6)
		var to := b.lerp(k, u) + (b - k).orthogonal() * 0.05 * signf(ends) * sin(u * PI)
		them.append(_feather(from, to, 0.060 if many > 3 else 0.080, 0.0))
	for i in many + 1:                                           # and those of the hand, the longest last: it lies on top
		var u := float(i) / many
		var from := e.lerp(r, 0.65 + 0.35 * u)
		var bow := (tip - k).orthogonal() * -0.10 * signf(ends) * sin(pow(u, 0.8) * PI)
		them.append(_feather(from, k.lerp(tip, pow(u, 0.82)) + bow, lerpf(0.050, 0.034, u) * (1.0 if many > 3 else 1.35), 0.05 * signf(ends)))
	them = them.map(func(f: PackedVector2Array) -> Array: return [at * f, tone])
	_together(them)
	for q: Array in them:                                        # where one feather lies over the next
		var p: PackedVector2Array = q[0]
		var one := p.slice(1, 5) if ends < 0.0 else p.slice(6, 10)
		_line(one, LINE * 0.6, Color(INK, 0.6))
	# the small feathers over the bones lie on top, and the light falls on them
	_together([[_round(at, [Vector2(0.075, 0.02), Vector2(0.085, 0.01).lerp(e + Vector2(0.03, 0), 0.5), e.lerp(r, 0.15) + Vector2(0.03, 0), r + Vector2(0.018, 0), r.lerp(tip, 0.42),
			r.lerp(k, 0.42).lerp(r.lerp(tip, 0.42), 0.30), e.lerp(k.lerp(b, 0.45), 0.42), Vector2.ZERO.lerp(b, 0.52), Vector2(-0.06, 0.03)]), DEEP.lerp(SHADE, 0.55) if far else LIGHT]])
	if not far:                                                  # it grows out of the breast: no line goes round it there
		_fill(_round(at, [Vector2(0.092, 0.010), Vector2(0.040, 0.042), Vector2(-0.040, 0.040), Vector2(-0.085, 0.012), Vector2(-0.045, -0.022), Vector2(0.045, -0.024)]), LIGHT)


## The head with its beak, its eye and the line through it. On top of the neck.
func _draw_face(h: Transform2D, open: float) -> void:
	var up := deg_to_rad(-17.0 * open)
	var low := deg_to_rad(26.0 * open)
	var root := Vector2(0.074, 0.006)
	if open > 0.05:
		_fill(h * PackedVector2Array([root + Vector2(-0.01, -0.02), root + Vector2(0.095, 0).rotated(up), root + Vector2(0.075, 0).rotated(low), root + Vector2(-0.01, 0.022)]), MOUTH)
	var over := PackedVector2Array([Vector2(-0.004, -0.026), Vector2(0.055, -0.021), Vector2(0.105, -0.006), Vector2(0.142, 0.018), Vector2(0.085, 0.008), Vector2(-0.004, 0.005)])
	var under := PackedVector2Array([Vector2(-0.004, 0.002), Vector2(0.06, 0.007), Vector2(0.112, 0.015), Vector2(0.055, 0.021), Vector2(-0.004, 0.024)])
	_together([[h * (Transform2D(low, root) * under), HORN.darkened(0.18)], [h * (Transform2D(up, root) * over), HORN]], LINE * 0.75)
	Pen.stroke(self, h * _curve([Vector2(0.030, -0.014), Vector2(-0.010, -0.014), Vector2(-0.045, -0.006), Vector2(-0.080, 0.012)], 4), 1.5, INK, 0.22)
	draw_circle(h * Vector2(0.026, -0.016), 1.75, INK, true, -1.0, true)
	draw_circle(h * Vector2(0.034, -0.025), 0.55, LIGHT, true, -1.0, true)


func _draw_flying(at: Transform2D) -> void:
	var w := _wings()
	_wing(at * Transform2D(0.26 if w[5] == 0 else -0.20, Vector2(0.90, 0.94), 0.0, Vector2(0.155, -0.075)), w, true)
	if (t < 12 and goes == "in") or (goes != "in" and t > trip.size() - 18):      # its legs hang down
		for x: float in [0.05, 0.0]:
			var leg := at * PackedVector2Array([Vector2(x - 0.06, 0.06), Vector2(x - 0.13, 0.17), Vector2(x - 0.10, 0.31), Vector2(x - 0.04, 0.33)])
			_line(leg, 4.0)
			_line(leg, 1.6, HORN if x == 0.0 else HORN.darkened(0.25))
	var h := at * Transform2D(0.08, Vector2(0.485, -0.078))
	_crest(h, 0.10)
	var body := _round(at, [Vector2(0.24, -0.120), Vector2(0.06, -0.125), Vector2(-0.16, -0.090), Vector2(-0.38, -0.040), Vector2(-0.66, -0.012), Vector2(-0.66, 0.022),
			Vector2(-0.36, 0.055), Vector2(-0.12, 0.098), Vector2(0.09, 0.104), Vector2(0.25, 0.045)])
	var neck := at * _band(_curve([Vector2(0.12, -0.012), Vector2(0.26, -0.050), Vector2(0.38, -0.066), Vector2(0.485, -0.076)]), _widths(0.108, 0.050, 16))
	_together([[body, LIGHT], [neck, LIGHT, true], [_skull(h), LIGHT]])
	_fill(_round(at, [Vector2(0.40, -0.032), Vector2(0.26, -0.010), Vector2(0.08, 0.040), Vector2(-0.14, 0.046), Vector2(-0.40, 0.016), Vector2(-0.63, 0.012), Vector2(-0.36, 0.049),
			Vector2(-0.12, 0.091), Vector2(0.09, 0.097), Vector2(0.24, 0.040)]), SHADE)
	_draw_face(h, 0.0)
	_wing(at * Transform2D(0.0, Vector2(0.115, -0.050)), w, false)


func _wings() -> Array:
	if goes == "in" and t > trip.size() - 15:
		return SWEPT
	if goes == "in" and trip.size() > 70 and t > 40 and t < 54:      # over the top it lies still in the air for a moment
		return GLIDE
	return BEAT[int(beat) % BEAT.size()]


static func _skull(h: Transform2D) -> PackedVector2Array:
	return _round(h, [Vector2(0.086, 0.004), Vector2(0.066, -0.044), Vector2(0.012, -0.070), Vector2(-0.050, -0.052), Vector2(-0.082, 0.004), Vector2(-0.050, 0.048), Vector2(0.014, 0.056), Vector2(0.068, 0.038)])


## Three thin feathers behind its head. They rise when it calls.
func _crest(h: Transform2D, up: float) -> void:
	for i in 3:
		var a := Vector2(-0.040, -0.048 + 0.020 * i)
		var b := a + Vector2(-0.205 + 0.045 * i, -0.012 + 0.036 * i).rotated(up)
		_together([[h * _feather(a, b, 0.0125, -0.07), LIGHT]], LINE * 0.75)


func _draw_sitting(at: Transform2D) -> void:
	var open := 0.0
	var tall := 0.0                                              # how far its neck is stretched
	var nod := 0.0                                               # how its head is held: up is less
	var low := false
	match mood:
		"call":
			open = notes(t)
			tall = smoothstep(0.0, 8.0, t) * (1.0 - smoothstep(68.0, 80.0, t))
			nod = -0.50 * tall
		"stare":
			tall = 0.40
	if idle == "up" and mood in ["sit", "home"]:
		nod = -0.35
		tall = 0.22
	low = idle == "preen" and mood in ["sit", "home"]
	if mood != "home":
		draw_line(at * Vector2(-0.26, 0.004), at * Vector2(0.18, 0.004), Color(INK, 0.30), 4.0, true)       # its shadow
	for x: float in [0.060, 0.0] if mood != "home" else []:      # in its nest it lies on them
		var leg := at * PackedVector2Array([Vector2(x - 0.050, -0.30), Vector2(x - 0.040, -0.150), Vector2(x, -0.006), Vector2(x + 0.075, -0.004)])
		_line(leg, 3.6)
		_line(leg, 1.5, HORN if x == 0.0 else HORN.darkened(0.25))
	var chest := Vector2(0.060, -0.560)
	var spot := chest + Vector2(0.085, -0.330).lerp(Vector2(0.140, -0.440), tall)
	var bends := [chest + Vector2(-0.030, 0.070), chest + Vector2(0.040, -0.040), chest + Vector2(0.105, -0.140).lerp(Vector2(0.075, -0.200), tall), chest + Vector2(0.070, -0.240).lerp(Vector2(0.100, -0.330), tall), spot]
	var face := eyes * dir
	if low:                                                      # it combs its back
		var k := 0.022 if (idle_left / 6) % 4 == 0 else 0.0
		spot = chest + Vector2(-0.060 + k, -0.185 + k)
		bends = [chest + Vector2(-0.030, 0.070), chest + Vector2(0.050, -0.040), chest + Vector2(0.100, -0.140), chest + Vector2(0.050, -0.225), spot]
		nod = 0.80
		face = -1.0
	elif face < 0.0:
		spot.x -= 0.055
		bends[-1] = spot
	var h := at * Transform2D(Vector2(face * cos(nod), sin(nod)), Vector2(-face * sin(nod), cos(nod)), spot)
	if head_was < 3:                                             # turning: for one drawing it looks at us
		h = at * Transform2D(Vector2(face * 0.50, 0), Vector2(0, 1), spot)
	_crest(h, 0.55 * open + 0.18 * tall)
	var body := _round(at, [Vector2(0.035, -0.665), Vector2(0.125, -0.590), Vector2(0.160, -0.480), Vector2(0.110, -0.370), Vector2(-0.01, -0.300), Vector2(-0.16, -0.255), Vector2(-0.38, -0.185), Vector2(-0.62, -0.125),
			Vector2(-0.61, -0.160), Vector2(-0.35, -0.280), Vector2(-0.19, -0.430), Vector2(-0.06, -0.580)])
	var neck := at * _band(_curve(bends), _widths(0.110, 0.047, 21))
	var them := [[body, LIGHT], [neck, LIGHT, true], [_skull(h), LIGHT]]
	if low:                                                      # its neck lies in a bend so tight that it closes
		var m: Vector2 = (bends[2] as Vector2).lerp(spot, 0.45)
		them.append([_round(at, [m + Vector2(0.075, 0.0), m + Vector2(0.0, -0.075), m + Vector2(-0.070, 0.0), m + Vector2(0.0, 0.075)]), LIGHT])
	_together(them)
	_fill(_round(at, [Vector2(0.152, -0.480), Vector2(0.104, -0.376), Vector2(-0.01, -0.308), Vector2(-0.16, -0.263), Vector2(-0.38, -0.193), Vector2(-0.30, -0.250), Vector2(-0.10, -0.345), Vector2(0.06, -0.410)]), SHADE)
	_draw_face(h, open)
	_folded(at)


static func _widths(a: float, b: float, n: int) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for i in n:
		out.append(lerpf(a, b, 1.0 - pow(1.0 - i / (n - 1.0), 2.4)))
	return out


## The wing that lies against its side: the long feathers crossed over the root of the tail, the short ones over them, and the small ones on top.
func _folded(at: Transform2D) -> void:
	var long := []
	for i in 4:
		long.append([at * _feather(Vector2(-0.16 - 0.02 * i, -0.330 + 0.008 * i), Vector2(-0.735 + 0.085 * i, -0.105 - 0.026 * i), 0.030, 0.035), SHADE])
	_together(long)
	var arm := []
	for i in 4:
		arm.append([at * _feather(Vector2(0.0 - 0.02 * i, -0.420 - 0.015 * i), Vector2(-0.185 - 0.095 * i, -0.268 + 0.012 * i), 0.050, 0.06), SHADE if i < 2 else LIGHT])
	_together(arm)
	for q: Array in arm:
		_line((q[0] as PackedVector2Array).slice(6, 10), LINE * 0.6, Color(INK, 0.6))
	_together([[_round(at, [Vector2(0.070, -0.590), Vector2(0.085, -0.480), Vector2(0.020, -0.385), Vector2(-0.10, -0.345), Vector2(-0.30, -0.285), Vector2(-0.24, -0.375), Vector2(-0.13, -0.500), Vector2(-0.01, -0.600)]), LIGHT]])
	Pen.stroke(self, at * _curve([Vector2(0.045, -0.470), Vector2(0.0, -0.420), Vector2(-0.085, -0.392), Vector2(-0.215, -0.335)], 5), 1.7, INK, 0.35)


func _draw_tails(at: Vector2) -> void:
	var d := at - pos
	for k in 2:
		var s := tails[1 - k]
		var p := PackedVector2Array()
		var w := PackedFloat32Array()
		for i in LINKS:
			var u := float(i) / (LINKS - 1)
			var x := s.q[i].lerp(s.p[i], between) if mood == "fly" else s.p[i] + d * (1.0 - u)
			p.append((x - at) * C)
			w.append(C * (0.024 * smoothstep(-0.02, 0.05, u) - 0.011 * smoothstep(0.0, 0.6, u) + 0.034 * exp(-pow((u - 0.87) / 0.085, 2.0))) * (1.0 if i < LINKS - 1 else 0.10))
		draw_set_transform(at * C)
		var fine := _curve(Array(p), 4)
		var broad := PackedFloat32Array()
		for i in fine.size():
			var f := float(i) / (fine.size() - 1) * (LINKS - 1)
			broad.append(lerpf(w[int(f)], w[mini(int(f) + 1, LINKS - 1)], f - int(f)))
		var edge := _band(fine, broad)
		edge.append(edge[0])
		draw_polyline(edge, INK, LINE * 2.0, true)
		var a := PackedVector2Array()
		var b := PackedVector2Array()
		var n := fine.size()
		for i in n:
			a.append(edge[i])
			b.append(edge[2 * n - 1 - i])
		Pen.band(self, a, b, SHADE if k == 0 else LIGHT)
		var dark := floori(n * 0.90)                              # the ends are dark: the eye finds them against any sky
		Pen.band(self, a.slice(dark), b.slice(dark), TIP)
	draw_set_transform(Vector2.ZERO)


## How far its beak is open in this tick of its call: it opens for every note (tools/make_sounds.py, "call").
static func notes(t_: int) -> float:
	var open := 0.0
	for n: Array in [[8, 13], [24, 13], [40, 26]]:
		var u := (t_ - float(n[0])) / float(n[1])
		if u > 0.0 and u < 1.0:
			open = maxf(open, sin(minf(u * 3.2, 1.0) * PI * 0.5) * (1.0 - smoothstep(0.72, 1.0, u)))
	return open
