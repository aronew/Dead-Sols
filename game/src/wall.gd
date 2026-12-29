class_name Barrier
extends RefCounted
## A wall of light, called by the Continuity Clerk (clerk.gd). First only its outline stands on the floor and panels fly there from his hand and hang
## in the air. Then they shut, all at once: now it is ground like any other. Nobody walks through it, nothing flies through it and no blade reaches
## past it, hers or theirs (Level.stands, main.shut_off). It wears off by itself, a few cuts break it, and with him all of them fall.
## One column wide and three cells high: more than she jumps, less than she jumps twice.
## It reaches across the floor from the back to the front, so one half of it is drawn behind everybody and the other before them.

const C := Art.CELL
const HIGH := 3                         ## cells
const LASTS := 240                      ## ticks it stands,
const FADES := 30                       ## and so many of them it flickers
const LIFE := 70.0
const HURTS := 10.0                     ## what it costs to be in its way
const ROWS := 4                         ## its panels, from the floor up, two side by side
const FLIES := 15                       ## ticks a panel is on its way,
const FIRST := 12                       ## the first one sets off so long after he has begun,
const LAST := 41                        ## and the last one is there
const FRONT := Vector2(0.44, 0.27)      ## its two feet on the floor, from the middle of its column: the one near us,
const BACK := Vector2(-0.46, -0.36)     ## and the one far from us
const WEIGHT := 0.011
const FALLS := 74                       ## ticks what is left of it can be seen

const GOLD := Color("ffbf4d")           ## the light in its frame
const PALE := Color("fff0c2")
const OLD := Color("8a5a1c")            ## and what shows between the panels
const FACE := Color("efe3cd")
const VIOLET := Color("8c86a0")         ## the half of a panel in its place that lies in shadow
const NAVY := Color("454257")           ## the back of a panel, as dark as his robe: when they shut, all of them turn it to us, and the wall is a black lacquered door
const GLOSS := Color("5d5a74")

var game: Node
var by: Mob
var col := 0
var row := 0.0                          ## the floor it stands on
var lean := 1.0                         ## which way its near end points: to him
var ticks := 48                         ## as long as he takes
var state := "called"
var t := 0
var life := LIFE
var over := false
var panels: Array[Panel_] = []
var rng := RandomNumberGenerator.new()
var hands: Array[Node2D] = []           ## its two halves
var jolt := 0.0                         ## it rocks when it is struck,
var jolt_v := 0.0
var bright := 0                         ## and is white for a moment
var pushed := {}


class Panel_:
	var u := 0                          ## 0: far from us, 1: near us
	var v := 0                          ## which row
	var pos := Vector2.ZERO             ## where its middle is, in cells of the level
	var from := Vector2.ZERO
	var off := Vector2.ZERO             ## from its place in the wall, while it hangs there
	var vel := Vector2.ZERO
	var turn := 0.0
	var spin := 0.0
	var flip := 0.0                     ## it turns over: its face, its edge, its back
	var flips := 0.0
	var start := 0
	var there := 0.0                    ## 0 in his hand, 1 in its place
	var out := false                    ## knocked out of the wall, or on its way to the floor
	var rests := false
	var crack := 0


static func call_up(game_: Node, by_: Mob, col_: int, row_: float, lean_: float, ticks_: int) -> Barrier:
	var w := Barrier.new()
	w.game = game_
	w.by = by_
	w.col = col_
	w.row = row_
	w.lean = lean_
	w.ticks = ticks_
	w.rng.seed = col_ * 31 + int(row_)
	var order := range(ROWS * 2)
	for i: int in order:
		var p := Panel_.new()
		p.u = i % 2
		p.v = i / 2
		p.start = FIRST + int(i * float(LAST - FLIES - FIRST) / (ROWS * 2 - 1))
		p.off = Vector2(w.rng.randf_range(0.18, 0.46) * (1.0 if w.rng.randf() < 0.5 else -1.0), w.rng.randf_range(-0.16, 0.10) - 0.03 * p.v)
		p.turn = w.rng.randf_range(-0.42, 0.42)
		w.panels.append(p)
	for on: Node2D in [game_.behind, game_.before]:
		var n := Node2D.new()
		n.material = Pen.FLAT
		n.position = Vector2(w.mid(), row_) * C
		on.add_child(n)
		n.draw.connect(w._draw.bind(n, w.hands.size()))
		w.hands.append(n)
	game_.walls.append(w)
	return w


func mid() -> float:
	return col + 0.5


func box() -> Rect2:
	return Rect2(col, row - HIGH, 1.0, HIGH)


func stands() -> bool:
	return state == "stands"


func gone() -> void:
	_open()
	over = true
	for n in hands:
		n.queue_free()
	hands.clear()


# ------------------------------------------------------------------ what it does
func tick() -> void:
	t += 1
	bright = maxi(bright - 1, 0)
	jolt_v += -jolt * 0.34 - jolt_v * 0.30
	jolt += jolt_v
	match state:
		"called": _gathers()
		"stands":
			if t % 60 == 0 and t < LASTS - FADES:
				bright = 1
			if t >= LASTS - FADES and t % 10 == 0:
				Sfx.play("panel", -21.0, 0.70)
			if t >= LASTS:
				_open()
				_goes("worn")
				Sfx.play("lamp", -15.0, 0.75)
			else:
				_keeps_out()
		_:
			if t >= FALLS:
				gone()
				return
	for p in panels:
		if p.out and not p.rests:
			_drops(p)
	for n in hands:
		n.visible = Rect2(game.cam, game.view).grow(3.0).has_point(Vector2(mid(), row - 1.5))
		n.queue_redraw()


## The panels come from his hand to where they belong, one after the other and always quicker, and hang there loosely.
func _gathers() -> void:
	for p in panels:
		if t < p.start:
			continue
		if t == p.start:
			p.from = by.pos + by.sprite.anchor("ring", Vector2(1.0 * by.dir, -2.0)) if is_instance_valid(by) else _slot(p)
			p.pos = p.from
			p.flip = PI * 1.5
			game.fx.sparks(p.from, signf(mid() - p.from.x), 1, 0.20, GOLD)
			Sfx.play("panel", -15.0 + 5.0 * (t - FIRST) / float(LAST - FIRST), 0.92 + 0.36 * (t - FIRST) / float(LAST - FIRST))
		var u := clampf(float(t - p.start) / FLIES, 0.0, 1.0)
		p.there = 1.0 - pow(1.0 - u, 2.6)
		var pull := clampf((t - ticks + 7) / 5.0, 0.0, 1.0)                        # just before they shut they draw back once more
		var to := _slot(p) + p.off * (1.0 + 0.55 * pull) + Vector2(0, sin(t * 0.16 + p.v * 1.3 + p.u * 2.0) * 0.035)
		p.pos = p.from.lerp(to, p.there) + Vector2(0, -sin(p.there * PI) * (0.55 + 0.10 * p.v))
		p.flip = lerpf(PI * 1.5, 0.0, p.there)
	if not is_instance_valid(by) or not by.alive():
		falls()


## All of it at once, and whoever stands there stands beside it.
func shuts() -> void:
	if state != "called":
		return
	_goes("stands")
	for k in range(1, HIGH + 1):
		game.level.stands[Vector2i(col, int(row) - k)] = true
	for p in panels:
		p.there = 1.0
		p.flip = 0.0
	bright = 3
	jolt = 0.05 * lean
	game.kick(Vector2(0.0, 0.07))
	for s: float in [-1.0, 1.0]:
		game.fx.kick_up(Vector2(mid() + s * 0.55, row), s, 0.9)
	game.fx.sparks(Vector2(mid(), row - HIGH), 0.0, 6, 0.24, GOLD)
	game.birds.scare(Vector2(mid(), row), 5.0)
	Sfx.play("seal", -3.0)
	var h: Hero = game.hero
	if h.state != Hero.S.DEAD and _in_it(h):
		var side := _side_for(h)
		_put_beside(h, side)
		if h.invulnerable():
			h.slipped(by if is_instance_valid(by) else null, box())
		else:
			h.hurt(HURTS * (by.power if is_instance_valid(by) else 1.0), side, h.pos + Vector2(-side * 0.3, -1.0))
	_keeps_out()


func _in_it(b: Body) -> bool:
	return b.box().grow(-0.03).intersects(box())


## To the nearer side. Whoever rolls gets through.
func _side_for(b: Body) -> float:
	if b is Hero and ((b as Hero).state == Hero.S.DODGE or ((b as Hero).slips() >= 0 and b.vel.x * (b as Hero).dir > 0.05)):
		return (b as Hero).dir
	return 1.0 if b.pos.x >= mid() else -1.0


func _put_beside(b: Body, side: float) -> void:
	b.pos.x = mid() + side * (0.5 + b.half + 0.002)
	if b.vel.x * side < 0.0:
		b.vel.x = 0.0


## However somebody got there: nobody is ever inside of it.
func _keeps_out() -> void:
	for b: Body in [game.hero] + game.mobs:
		if (b is Mob and not (b as Mob).alive()) or not _in_it(b):
			continue
		if b.pos.y - b.last.y >= 0.0 and b.pos.y < row - HIGH + 0.4:              # it came down on its edge
			b.pos.y = row - HIGH
			continue
		_put_beside(b, _side_for(b))


# ------------------------------------------------------------------ how it goes
## A blow of hers. from: the way it travels, y: how high, way: how the blade ran.
func struck(power: float, side: float, y: float, way: float, hard: bool) -> void:
	life -= power
	jolt_v += side * clampf(power / 24.0, 0.3, 1.4) * 0.05
	bright = 2 if power > 14.0 else 1
	var at := Vector2(mid() - side * 0.12, clampf(y, row - HIGH + 0.2, row - 0.2))
	if life <= 0.0:
		_shatters(side, at)
		return
	var left := panels.filter(func(p: Panel_) -> bool: return not p.out)
	left.sort_custom(func(a: Panel_, b: Panel_) -> bool: return absf(_slot(a).y - at.y) < absf(_slot(b).y - at.y))
	var want := ceili(life / LIFE * ROWS * 2)                                  # so many holes as it has lost life
	while left.size() > want:
		var p: Panel_ = left.pop_front()
		_flies_off(p, side, 1.0)
	for p: Panel_ in left.slice(0, 4):
		p.crack = mini(p.crack + 1, 2)
	if power > 14.0:
		game.fx.cut(at, Vector2(cos(way) * (side if side != 0.0 else 1.0), sin(way)).angle(), hard, false)
		Sfx.play("panel", -4.0, 0.62)
		Sfx.play("block", -10.0, 1.35)
	else:
		game.fx.prick(at, PI if side > 0.0 else 0.0, 0.40, false)
		Sfx.play("panel", -11.0, 0.8)
	game.fx.sparks(at, -side, 6 if power > 14.0 else 2, 0.34, GOLD)
	game.fx.shards(at, side, 3 if power > 14.0 else 1, FACE, 0.10)


func _shatters(side: float, at: Vector2) -> void:
	_open()
	_goes("broken")
	for p in panels:
		if not p.out:
			_flies_off(p, side, 1.5 - 0.22 * absf(_slot(p).y - at.y))
	game.fx.star(at, 1.25)
	game.fx.rays(at, 1.3, GOLD)
	game.fx.sparks(at, side, 12, 0.46, GOLD)
	game.fx.shards(at, side, 9, FACE, 0.13)
	game.fx.shards(at, side, 5, NAVY, 0.11)
	game.freeze(5)
	game.punch(0.035, at)
	game.kick(Vector2(side * 0.08, 0.03))
	Sfx.play("scatter", -2.0)


## He was struck while he called it, or he is dead: nothing holds it any more. From the top it comes apart.
func falls() -> void:
	if state in ["fallen", "broken", "worn"]:
		return
	var stood := state == "stands"
	_open()
	_goes("fallen")
	for p in panels:
		if p.out:
			continue
		if not stood and p.there <= 0.02:
			p.out = true
			p.rests = true
			p.there = 0.0
			continue
		var up := float(p.v) / ROWS
		_flies_off(p, rng.randf_range(-1.0, 1.0), 0.35 + 0.55 * up)
		p.vel.y -= 0.05 + 0.07 * up
	Sfx.play("scatter", -3.0, 1.12)


func _goes(s: String) -> void:
	state = s
	t = 0


func _open() -> void:
	if game and state == "stands":
		for k in range(1, HIGH + 1):
			game.level.stands.erase(Vector2i(col, int(row) - k))


func _flies_off(p: Panel_, side: float, hard: float) -> void:
	if state != "called" and p.there >= 1.0 and not p.out:
		p.pos = _slot(p) if t > 0 or state != "fallen" else p.pos
	p.out = true
	p.rests = false
	p.vel = Vector2(side * rng.randf_range(0.07, 0.17) * hard, -rng.randf_range(0.03, 0.13) * hard)
	p.spin = rng.randf_range(-0.16, 0.16) * hard
	p.flips = rng.randf_range(0.10, 0.30) * (1.0 if rng.randf() < 0.5 else -1.0)


func _drops(p: Panel_) -> void:
	p.vel.y += WEIGHT
	p.vel.x *= 0.985
	p.pos += p.vel
	p.turn += p.spin
	p.flip += p.flips
	var low := row + (FRONT.y if p.u == 1 else BACK.y) * 0.7 - 0.05 + 0.09 * sin(p.v * 2.3 + p.u)
	if p.pos.y > low and p.vel.y > 0.0:
		p.pos.y = low
		if p.vel.y > 0.09:                                      # once it jumps up again, then it lies
			p.vel = Vector2(p.vel.x * 0.55, -p.vel.y * 0.32)
			p.flips *= 0.5
			p.spin *= 0.4
			if rng.randf() < 0.4:
				Sfx.play("panel", -20.0, rng.randf_range(0.8, 1.1))
		else:
			p.rests = true
			p.flip = PI * (0.5 + roundf(p.flip / PI - 0.5)) + 0.24 * (1.0 if p.v % 2 == 0 else -1.0)       # flat on the floor, seen from the side
			p.turn = rng.randf_range(-0.30, 0.30)


# ------------------------------------------------------------------ how it looks
## A point of the wall in pixels from the middle of its foot: u from the far end to the near one, v from the floor up.
func _at(u: float, v: float) -> Vector2:
	var foot := BACK.lerp(FRONT, u)
	var high := HIGH * lerpf(0.955, 1.035, u)                 # what is nearer to us is larger
	return Vector2((foot.x) * lean + jolt * v, foot.y - high * v) * C


func _slot(p: Panel_) -> Vector2:
	var q := _at((p.u + 0.5) * 0.5, (p.v + 0.5) / ROWS) / C
	return Vector2(mid(), row) + q


func _draw(on: Node2D, half: int) -> void:
	match state:
		"called": _draw_called(on, half)
		"stands": _draw_stands(on, half)
		"worn": _draw_worn(on, half)
		"fallen", "broken": _draw_open(on, half)
	for p in panels:
		if p.u == half and p.out and not (p.rests and p.there <= 0.0):
			var k := clampf((FALLS - t) / 16.0, 0.0, 1.0) if state != "stands" else 1.0
			if k < 1.0 and (t + p.v) % 4 < 2:
				continue
			_loose(on, p, 1.0)


## A bar of light with ink on both sides.
func _bar(on: Node2D, a: Vector2, b: Vector2, wide: float, col_ := GOLD, heart := true) -> void:
	on.draw_line(a, b, Fx.INK, wide + 3.4, true)
	on.draw_line(a, b, col_, wide, true)
	if heart and wide > 3.0:
		on.draw_line(a, b, PALE, wide * 0.36, true)


func _half(half: int) -> Vector2:
	return Vector2(half * 0.5, half * 0.5 + 0.5)


## From the first tick its foot lies on the floor, then its sides grow, and its top closes long before it shuts.
func _draw_called(on: Node2D, half: int) -> void:
	var e := _half(half)
	var foot := clampf(t / 5.0, 0.0, 1.0)
	var up := 1.0 - pow(1.0 - clampf((t - 3.0) / 13.0, 0.0, 1.0), 2.4)
	var near := clampf((t - ticks + 12) / 12.0, 0.0, 1.0)
	var beat := 0.5 + 0.5 * sin(t * (0.35 + 0.35 * near))
	if up > 0.0:                                              # the place itself: a pale sheet, or nobody would read four thin lines as a wall
		on.draw_colored_polygon(PackedVector2Array([_at(e.x, 0), _at(e.y, 0), _at(e.y, up), _at(e.x, up)]), Color(GOLD, 0.13 + 0.09 * near + 0.04 * beat))
	var m := 0.5
	var a := lerpf(m, e.x if half == 0 else e.y, foot)
	_bar(on, _at(m, 0), _at(a, 0), 5.0 + 2.0 * near)
	var end := 0.0 if half == 0 else 1.0
	if up > 0.02:
		_bar(on, _at(end, 0), _at(end, up), 3.4 + 1.6 * near)
		if up > 0.9:
			_bar(on, _at(end, 1), _at(m, 1), 3.4 + 1.6 * near)
	for p in panels:
		if p.u == half and t > p.start and not p.out:
			_loose(on, p, lerpf(0.35, 0.86, p.there))


func _draw_stands(on: Node2D, half: int) -> void:
	var e := _half(half)
	var left := LASTS - t
	var weak := left < FADES
	var dim := weak and (left / 3) % 3 == 0
	on.draw_colored_polygon(PackedVector2Array([_at(e.x, 0), _at(e.y, 0), _at(e.y, 1), _at(e.x, 1)]), Color(OLD, 0.35 if dim else 0.55))
	for p in panels:
		if p.u != half:
			continue
		if p.out:                                             # a hole: only light holds it together there
			_hole(on, p, 0.30 if dim else 0.62)
			continue
		if weak and (left / 2 + p.v * 2 + p.u) % 5 == 0:
			continue
		_plate(on, p)
	var col_ := PALE if bright > 0 else GOLD
	var w := 5.6 if not dim else 2.6
	var end := 0.0 if half == 0 else 1.0
	if not dim:                                               # it is light: the air around it shines
		for q: Array in [[_at(0.5, 0), _at(end, 0)], [_at(end, 0), _at(end, 1)], [_at(end, 1), _at(0.5, 1)]]:
			on.draw_line(q[0], q[1], Color(GOLD, 0.24), 17.0 + 3.0 * sin(t * 0.12), true)
	_bar(on, _at(0.5, 0), _at(end, 0), w, col_)
	_bar(on, _at(end, 0), _at(end, 1), w, col_)
	_bar(on, _at(end, 1), _at(0.5, 1), w, col_)
	if bright > 0:
		on.draw_colored_polygon(PackedVector2Array([_at(e.x, 0), _at(e.y, 0), _at(e.y, 1), _at(e.x, 1)]), Color(PALE, 0.55 if bright > 1 else 0.28))


func _hole(on: Node2D, p: Panel_, much: float) -> void:
	var u0 := p.u * 0.5
	var q := PackedVector2Array([_at(u0, float(p.v) / ROWS), _at(u0 + 0.5, float(p.v) / ROWS), _at(u0 + 0.5, (p.v + 1.0) / ROWS), _at(u0, (p.v + 1.0) / ROWS)])
	on.draw_colored_polygon(q, Color(GOLD, much * (0.62 + 0.12 * sin(t * 0.35 + p.v))))
	_bar(on, q[0], q[1], 2.2, GOLD, false)
	_bar(on, q[3], q[2], 2.2, GOLD, false)
	_bar(on, q[1 - p.u], q[2 + p.u], 2.2, GOLD, false)


## One panel in its place: a pale plate with one hard shadow, and dark cracks where it has been struck.
func _plate(on: Node2D, p: Panel_) -> void:
	var open := clampf(1.0 - t / 4.0, 0.0, 1.0) * 0.22                       # it comes in a hair too large and sits
	var g := 0.024 * (1.0 - open)
	var u0 := p.u * 0.5 + g
	var u1 := p.u * 0.5 + 0.5 - g
	var v0 := (p.v + 0.05) / ROWS
	var v1 := (p.v + 0.95) / ROWS
	var q := PackedVector2Array([_at(u0, v0), _at(u1, v0), _at(u1, v1), _at(u0, v1)])
	on.draw_colored_polygon(q, FACE if t < 2 else NAVY)
	if t >= 2:                                                # one hard band of light across all of it
		var band := PackedVector2Array([_at(u0, _gleam(u0, 0.0)), _at(u1, _gleam(u1, 0.0)), _at(u1, _gleam(u1, 0.20)), _at(u0, _gleam(u0, 0.20))])
		for cut in Geometry2D.intersect_polygons(band, q):
			on.draw_colored_polygon(cut, GLOSS)
	q.append(q[0])
	on.draw_polyline(q, Fx.INK, Fx.LINE, true)
	if p.crack > 0:
		var c := q[0].lerp(q[2], 0.45 + 0.1 * sin(p.v * 7.0))
		for k in 2 + p.crack:
			var way := Vector2.from_angle(p.v * 1.7 + p.u + TAU * k / (2.0 + p.crack)) * Vector2(1.0, 0.8)
			on.draw_polyline(PackedVector2Array([c, c + way * 7.0, c + way.rotated(0.4) * 17.0]), GOLD, 1.8, true)


## Where the gleam lies on the wall: it runs up and across it once as it shuts, and then stays.
func _gleam(u: float, more: float) -> float:
	return lerpf(0.0, 0.50, 1.0 - pow(1.0 - clampf(t / 14.0, 0.0, 1.0), 2.0)) + 0.24 * u + more


## A panel in the air. It turns over: pale face, thin edge, dark back.
func _loose(on: Node2D, p: Panel_, size: float) -> void:
	var c := (p.pos - Vector2(mid(), row)) * C
	var k := cos(p.flip)
	var w := absf(_at(0.5, 0).x - _at(0.0, 0).x) * 0.92 * size
	var high := HIGH * C / ROWS * 0.80 * size
	var x := Vector2(w * 0.5, 0.10 * high * lean).rotated(p.turn)
	var y := Vector2(0, high * 0.5 * maxf(absf(k), 0.13)).rotated(p.turn)
	var q := PackedVector2Array([c - x - y, c + x - y, c + x + y, c - x + y])
	var thick := Vector2(1.5 * lean, 4.2)
	on.draw_colored_polygon(PackedVector2Array([q[3], q[2], q[2] + thick, q[3] + thick]), NAVY)
	on.draw_polyline(PackedVector2Array([q[3], q[3] + thick, q[2] + thick, q[2]]), Fx.INK, Fx.LINE, true)
	on.draw_colored_polygon(q, FACE if k > 0.0 else NAVY)
	if absf(k) > 0.3:
		on.draw_colored_polygon(PackedVector2Array([q[1], q[2], q[3]]), VIOLET if k > 0.0 else NAVY.darkened(0.35))
	q.append(q[0])
	on.draw_polyline(q, Fx.INK, Fx.LINE, true)


## Its time is over: the light runs down the sides into the floor.
func _draw_worn(on: Node2D, half: int) -> void:
	var u := 1.0 - pow(1.0 - clampf(t / 13.0, 0.0, 1.0), 2.0)
	if u >= 1.0:
		for p in panels:
			p.rests = p.rests or not p.out
		return
	var e := _half(half)
	var end := 0.0 if half == 0 else 1.0
	on.draw_colored_polygon(PackedVector2Array([_at(e.x, 0), _at(e.y, 0), _at(e.y, 1.0 - u), _at(e.x, 1.0 - u)]), Color(GOLD, 0.30))
	_bar(on, _at(end, 0), _at(end, 1.0 - u), 3.0)
	_bar(on, _at(0.5, 1.0 - u), _at(end, 1.0 - u), 3.0)
	_bar(on, _at(0.5, 0), _at(end, 0), 4.0 * (1.0 - u) + 1.0)


## Torn open: the two sides spring apart at the top and the light runs out of them.
func _draw_open(on: Node2D, half: int) -> void:
	var u := clampf(t / 22.0, 0.0, 1.0)
	if u >= 1.0:
		return
	var end := 0.0 if half == 0 else 1.0
	var out := (end * 2.0 - 1.0) * lean
	var high := 1.0 - 0.85 * u * u
	var bend := 0.42 * (1.0 - pow(1.0 - clampf(t / 7.0, 0.0, 1.0), 2.0))
	var pts := PackedVector2Array()
	for i in 7:
		var v := i / 6.0 * high
		pts.append(_at(end, v) + Vector2(out * bend * v * v * C, 0))
	var w := 5.0 * (1.0 - u) + 0.8
	on.draw_polyline(pts, Fx.INK, w + 3.4, true)
	on.draw_polyline(pts, GOLD if t > 3 else PALE, w, true)
	_bar(on, _at(0.5, 0), _at(end, 0), w)
	if t < 9:                                                 # and the piece of its top that this side has kept
		var tip := pts[-1]
		_bar(on, tip, tip + Vector2(-out * (26.0 - t * 2.0), -10.0 + t * 1.5), w)
