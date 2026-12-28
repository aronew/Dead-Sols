class_name Birds
extends Node2D
## Pigeons. They stand about, peck and walk, and the whole flock bursts into the air when somebody comes running or a blow lands
## close by. Where they sit is "birds" in the room file: x, y, how many.

const C := Art.CELL
const LINE := 1.4                     ## a little thinner than on the characters: they are small
const INK := Color("12201d")
const SIZE := 1.2
## body, folded or far wing, head
const COATS := [[Color("f3ecdb"), Color("cfccbd"), Color("dcd8c9")], [Color("aebfb8"), Color("849f98"), Color("4a6163")], [Color("6c8283"), Color("4f6566"), Color("35494b")]]
const LEG := Color("b4574a")
const FEATHER := Color("dfe6da")

## Outlines in cells. On the ground they are measured from the feet, in the air from the middle of the body. All look to the right.
const STAND := [0.232, -0.276, 0.200, -0.306, 0.156, -0.322, 0.108, -0.300, 0.080, -0.248, 0.010, -0.212, -0.100, -0.158, -0.232, -0.094, -0.262, -0.058,
		-0.150, -0.066, -0.050, -0.046, 0.040, -0.046, 0.118, -0.090, 0.152, -0.160, 0.160, -0.222, 0.196, -0.262]
const STRETCH := [0.262, -0.268, 0.232, -0.298, 0.188, -0.314, 0.140, -0.294, 0.100, -0.246, 0.014, -0.212, -0.100, -0.158, -0.232, -0.094, -0.262, -0.058,
		-0.150, -0.066, -0.050, -0.046, 0.040, -0.046, 0.122, -0.090, 0.164, -0.156, 0.186, -0.216, 0.226, -0.254]
const PECK := [0.262, -0.014, 0.258, -0.070, 0.226, -0.106, 0.180, -0.142, 0.110, -0.196, 0.010, -0.222, -0.100, -0.186, -0.226, -0.146, -0.262, -0.120,
		-0.150, -0.096, -0.050, -0.052, 0.040, -0.044, 0.112, -0.062, 0.160, -0.068, 0.206, -0.060, 0.236, -0.040]
const FOLDED := [0.070, -0.196, -0.030, -0.176, -0.130, -0.122, -0.222, -0.074, -0.110, -0.084, 0.010, -0.090, 0.072, -0.124]
const FOLDED_LOW := [0.062, -0.186, -0.030, -0.192, -0.130, -0.158, -0.216, -0.126, -0.110, -0.104, 0.010, -0.086, 0.072, -0.110]
const FLY := [0.226, -0.004, 0.190, -0.044, 0.140, -0.060, 0.070, -0.058, -0.060, -0.052, -0.180, -0.030, -0.286, -0.046, -0.300, 0.006, -0.274, 0.036,
		-0.180, 0.022, -0.040, 0.056, 0.080, 0.050, 0.150, 0.022, 0.190, 0.010]
## The four drawings of a wing beat: up, coming down, down, folding on its way back up.
const WINGS := [
	[0.076, -0.034, 0.112, -0.160, 0.084, -0.330, 0.010, -0.452, -0.040, -0.372, -0.086, -0.250, -0.110, -0.120, -0.090, -0.028],
	[0.082, -0.022, 0.176, -0.004, 0.226, 0.066, 0.196, 0.168, 0.096, 0.146, -0.016, 0.122, -0.092, 0.060, -0.084, 0.000],
	[0.076, -0.010, 0.132, 0.110, 0.146, 0.246, 0.082, 0.378, 0.024, 0.300, -0.046, 0.196, -0.092, 0.090, -0.084, 0.000],
	[0.076, -0.034, 0.066, -0.128, -0.036, -0.216, -0.196, -0.266, -0.186, -0.196, -0.146, -0.116, -0.106, -0.056, -0.084, -0.018],
]

class Bird:
	var home := Vector2.ZERO             ## where it belongs, and how far it may walk
	var span := 1.0
	var pos := Vector2.ZERO              ## cells
	var last := Vector2.ZERO             ## a tick ago
	var vel := Vector2.ZERO
	var dir := 1.0
	var mood := "stand"
	var t := 0
	var left := 60                       ## ticks until it does something else
	var wait := -1                       ## ticks until it takes off. Below 0: not scared
	var away := 1.0                      ## which way it flees
	var fast := 0.14
	var size := 1.0                      ## some fly off into the distance, some past the camera
	var size_goal := 1.0
	var beat := 0
	var coat := 0

class Feather:
	var pos := Vector2.ZERO
	var t := 0
	var phase := 0.0
	var ground := 0.0

var birds: Array[Bird] = []
var feathers: Array[Feather] = []
var level: Level
var rng := RandomNumberGenerator.new()
var flapped := 0                         ## ticks until the next flock may be heard
var shapes := {}
var between := 1.0
var shown := Rect2()


func _init() -> void:
	material = Pen.FLAT
	rng.seed = 21
	for p: Array in [["stand", STAND], ["stretch", STRETCH], ["peck", PECK], ["folded", FOLDED], ["folded_low", FOLDED_LOW], ["fly", FLY],
			["wing0", WINGS[0]], ["wing1", WINGS[1]], ["wing2", WINGS[2]], ["wing3", WINGS[3]]]:
		shapes[p[0]] = _round(p[1])


## A closed outline through the points, with soft corners.
func _round(flat: Array) -> PackedVector2Array:
	var n := flat.size() / 2
	var at := func(i: int) -> Vector2: return Vector2(flat[(i % n) * 2], flat[(i % n) * 2 + 1])
	var out := PackedVector2Array()
	for i in n:
		for k in 3:
			out.append((at.call(i) as Vector2).cubic_interpolate(at.call(i + 1), at.call(i + n - 1), at.call(i + 2), k / 3.0))
	return out


## The flocks of one room. far_from: those close to the hero stay away, so nobody sees them appear.
func settle(room: Room, far_from := Vector2.INF) -> void:
	if far_from != Vector2.INF:                                # at first there are none. In a district the ones over this room belong to another one
		birds = birds.filter(func(b: Bird) -> bool: return b.mood == "fly" or b.pos.distance_to(far_from) < 15.0 or b.pos.x < room.at.x or b.pos.x > room.at.x + room.w or b.pos.y < room.at.y - 6 or b.pos.y > room.at.y + room.h)
	var coats: Array = [1, 1, 1, 1, 1, 2, 2, 2] if room.data.has("secret") else [0, 0, 0, 0, 1, 1, 1, 2]      # where the white bird is, nobody else is white
	for f: Array in room.data.get("birds", []):
		var home := room.out(f[0], f[1])
		if home.distance_to(far_from) < 15.0:
			continue
		var n := int(f[2])
		home.x = _off_gates(home.x, 2.6 + maxf(n * 0.40, 0.8))
		for i in n:
			var b := Bird.new()
			b.span = maxf(n * 0.40, 0.8)
			b.home = home
			b.pos = home + Vector2((i - (n - 1) * 0.5) * 0.7 + rng.randf_range(-0.2, 0.2), 0.0)
			b.last = b.pos
			b.dir = 1.0 if rng.randf() < 0.5 else -1.0
			b.left = rng.randi_range(5, 130)
			b.coat = coats[rng.randi_range(0, 7)]
			var floor_y := level.floor_below(b.pos.x, home.y - 0.32)
			if absf(floor_y - home.y) > 0.32:                    # beside the floor it was sent to
				continue
			b.pos.y = floor_y
			b.last = b.pos
			birds.append(b)


## Where one of the places has its own gate, one cuts off what the other shows, a bird too: so a flock keeps this far away from the joint.
func _off_gates(x: float, least: float) -> float:
	for r in level.rooms:
		for side in 2:
			var from := x - r.at.x - r.w * side
			if level.built(r, side) and absf(from) < least:
				return x - from + (least if from > 0.0 else -least)
	return x


## Those left far behind are no longer looked after.
func forget(x: float) -> void:
	birds = birds.filter(func(b: Bird) -> bool: return b.pos.x > x)


## Everybody within reach takes off, the nearest first.
func scare(at: Vector2, reach: float) -> void:
	for b in birds:
		var d := b.pos.distance_to(at)
		if b.mood != "fly" and b.wait < 0 and d < reach:
			b.wait = int(d * 2.0) + rng.randi_range(0, 10)
			b.away = signf(b.pos.x - at.x) if absf(b.pos.x - at.x) > 0.5 else (1.0 if rng.randf() < 0.5 else -1.0)


func tick(hero: Body, seen: Rect2) -> void:
	flapped = maxi(flapped - 1, 0)
	if absf(hero.vel.x) > 0.04 or not hero.grounded:
		scare(hero.pos, 3.5)
	for b in birds:
		b.t += 1
		b.last = b.pos
		if b.mood == "fly":
			_fly(b)
		elif b.wait >= 0:
			b.wait -= 1
			if b.wait < 0:
				_take_off(b)
		else:
			_potter(b)
	birds = birds.filter(func(b: Bird) -> bool: return b.mood != "fly" or seen.grow(2.0).has_point(b.pos))
	for f in feathers:
		f.t += 1
		if f.pos.y < f.ground - 0.03:
			f.pos += Vector2(sin(f.t * 0.075 + f.phase) * 0.016, 0.0125 + 0.006 * absf(cos(f.t * 0.075 + f.phase)))
	feathers = feathers.filter(func(f: Feather) -> bool: return f.t < 260)


## Between two ticks: how far from the last one to this one, and the part of the room on screen.
func show_at(part: float, seen: Rect2) -> void:
	between = part
	shown = seen.grow(0.8)
	queue_redraw()


## What pigeons do all day.
func _potter(b: Bird) -> void:
	b.left -= 1
	if b.mood == "walk" and b.t % 9 < 4:
		var x := b.pos.x + b.dir * 0.022
		if absf(x - b.home.x) < b.span and level.floor_below(x + b.dir * 0.2, b.pos.y) == b.pos.y:
			b.pos.x = x
		else:
			b.dir = -b.dir
	if b.left > 0:
		return
	b.t = 0
	var r := rng.randf()
	if r < 0.38:
		b.mood = "peck"
		b.left = 11 * rng.randi_range(2, 5)
	elif r < 0.72:
		b.mood = "walk"
		b.left = 9 * rng.randi_range(2, 7)
		if rng.randf() < 0.35:
			b.dir = -b.dir
	else:
		b.mood = "stand"
		b.left = rng.randi_range(25, 120)


func _take_off(b: Bird) -> void:
	b.mood = "fly"
	b.t = 0
	b.beat = 0
	b.dir = b.away if rng.randf() < 0.86 else -b.away
	b.pos.y -= 0.16
	b.vel = Vector2(b.dir * rng.randf_range(0.03, 0.07), rng.randf_range(-0.15, -0.09))
	b.fast = rng.randf_range(0.10, 0.19)
	b.size_goal = rng.randf_range(0.62, 1.0) if rng.randf() < 0.7 else rng.randf_range(1.1, 1.5)
	if flapped == 0:
		flapped = 26
		Sfx.play("flap", -7.0)
	if rng.randf() < 0.4:
		var f := Feather.new()
		f.pos = b.pos + Vector2(rng.randf_range(-0.2, 0.2), -0.1)
		f.phase = rng.randf() * TAU
		f.ground = level.floor_below(f.pos.x, b.pos.y - 0.2)
		feathers.append(f)
	for o in birds:                                  # one bird up, and its neighbours follow
		if o.mood != "fly" and o.wait < 0 and absf(o.pos.x - b.pos.x) < 2.4 and absf(o.pos.y - b.pos.y) < 1.0:
			o.wait = rng.randi_range(2, 12)
			o.away = b.away


func _fly(b: Bird) -> void:
	if b.t % (2 if b.t < 30 else 3) == 0:
		b.beat = (b.beat + 1) % 4
		if b.beat == 2:
			b.vel.y -= 0.032                         # the stroke down is what carries it
	b.vel.y = minf(b.vel.y + 0.0033, 0.02)
	b.vel.x += (b.dir * b.fast - b.vel.x) * 0.045
	b.pos += b.vel
	b.size += (b.size_goal - b.size) * 0.012


# ------------------------------------------------------------------ drawing
func _shape(what: String, at: Transform2D, fill: Color) -> void:
	var pts: PackedVector2Array = at * (shapes[what] as PackedVector2Array)
	draw_colored_polygon(pts, fill)
	pts.append(pts[0])
	draw_polyline(pts, INK, LINE, true)


func _draw() -> void:
	for b in birds:
		if not shown.has_point(b.pos):
			continue
		var at := b.last.lerp(b.pos, between)
		at.y = lerpf(level.drawn_at(at.x, at.y, shown.get_center().y), at.y, smoothstep(0.0, 30.0, b.t) if b.mood == "fly" else 0.0)
		draw_set_transform(at * C)      # drawn round zero: so far out in the level small shapes are too fine for the numbers
		if b.mood == "fly":
			_draw_flying(b, Vector2.ZERO)
		else:
			_draw_standing(b, Vector2.ZERO)
	draw_set_transform(Vector2.ZERO)
	for f in feathers:
		var a := sin(f.t * 0.075 + f.phase)
		var p := f.pos * C
		var d := Vector2.from_angle(a * 0.7 + 0.2) * 5.5
		var fade := clampf((260 - f.t) / 30.0, 0.0, 1.0)
		Pen.stroke(self, PackedVector2Array([p - d, p + Vector2(0, 1.4), p + d]), 6.0, Color(INK, fade), 0.5)
		Pen.stroke(self, PackedVector2Array([p - d * 0.72, p + Vector2(0, 1.0), p + d * 0.72]), 3.0, Color(FEATHER, fade), 0.5)


func _draw_standing(b: Bird, spot: Vector2) -> void:
	var c: Array = COATS[b.coat]
	var s := C * SIZE
	var at := Transform2D(Vector2(b.dir * s, 0), Vector2(0, s), spot)
	var down: bool = b.mood == "peck" and b.t % 11 < 6 and b.wait < 0
	var step: bool = b.mood == "walk" and b.t % 9 < 4 and b.wait < 0
	var alert := step or b.wait >= 0
	draw_line(at * Vector2(-0.17, 0.004), at * Vector2(0.16, 0.004), Color(INK, 0.30), 3.4, true)         # its shadow
	for x in ([-0.02, 0.07] if step else [0.012, 0.045]):
		draw_polyline(PackedVector2Array([at * Vector2(0.02, -0.055), at * Vector2(x, 0.0), at * Vector2(x + 0.035, 0.0)]), LEG, 1.7, true)
	_shape("peck" if down else ("stretch" if alert else "stand"), at, c[0])
	if down:
		_head(at, [Vector2(0.172, -0.130), Vector2(0.222, -0.098), Vector2(0.248, -0.062), Vector2(0.238, -0.048), Vector2(0.200, -0.070), Vector2(0.158, -0.080)], c[2], Vector2(0.226, -0.074))
	else:
		var o := Vector2(0.030, 0.006) if alert else Vector2.ZERO
		_head(at, [Vector2(0.104, -0.276) + o, Vector2(0.126, -0.302) + o, Vector2(0.158, -0.312) + o, Vector2(0.194, -0.296) + o, Vector2(0.196, -0.270) + o,
				Vector2(0.158, -0.230) + o, Vector2(0.146, -0.178) + o * 0.5, Vector2(0.094, -0.200) + o * 0.5], c[2], Vector2(0.168, -0.282) + o)
	_shape("folded_low" if down else "folded", at, c[1])
	if b.coat == 1:                                                     # the two bars on the wing of a grey one
		var lift := -0.026 if down else 0.0
		for x: float in [-0.055, -0.115]:
			draw_line(at * Vector2(x, -0.150 - x * 0.42 + lift), at * Vector2(x - 0.030, -0.094 - x * 0.05 + lift), INK, 2.0, true)


func _head(at: Transform2D, pts: Array, col: Color, eye: Vector2) -> void:
	draw_colored_polygon(at * PackedVector2Array(pts), col)
	draw_circle(at * eye, 1.3, Color("d9762f"), true, -1.0, true)


func _draw_flying(b: Bird, spot: Vector2) -> void:
	var c: Array = COATS[b.coat]
	var tilt := clampf(b.vel.y * 3.4, -0.62, 0.25)
	var s := C * SIZE * b.size
	var at := Transform2D(Vector2(b.dir * cos(tilt), sin(tilt)) * s, Vector2(-b.dir * sin(tilt), cos(tilt)) * s, spot)
	var wing := "wing%d" % b.beat
	_shape(wing, at * Transform2D(0.0, Vector2(0.92, 0.94), 0.0, Vector2(0.062, -0.020)), c[1])          # the far one
	_shape("fly", at, c[0])
	_head(at, [Vector2(0.196, -0.036), Vector2(0.142, -0.050), Vector2(0.092, -0.048), Vector2(0.100, 0.036), Vector2(0.150, 0.014), Vector2(0.196, 0.000)], c[2], Vector2(0.168, -0.026))
	_shape(wing, at, (c[0] as Color).lerp(Color.WHITE, 0.25) if b.beat != 2 else (c[0] as Color).lerp(c[1], 0.35))
