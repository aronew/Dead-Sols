class_name Fx
extends Node2D
## Every effect is a small clean drawing: flat colour, one thin ink line, sharp ends, gone after a few ticks. Nothing glows or smokes.

const C := Art.CELL
const LINE := 1.9                    ## the ink line of the characters, in pixels of the stage
const INK := Color("12201d")
const FOAM := Color("fffaea")        ## the light on a blade
const PALE := Color("9fd0c4")        ## its second tone
const HOT := Color("f5a63a")         ## a critical blow
const RED := Color("d9402f")         ## danger. Only enemies use it
const ROSE := Color("ffcdb4")
const GOLD := Color("f3b84f")        ## splinters of hot steel
const SMOKE := Color("f1e8d6")
## What falls out of a gun, how thick it is when it lies on the floor (half of it, in cells), and which way round its picture lies.
const LOOSE := {"casing": [0.045, 0.0], "magazine": [0.09, PI * 0.5], "shell": [0.095, PI * 0.5]}

## The path a blade cuts through the air, taken from the drawings themselves, so the arc always meets the sword.
class Sweep:
	var owner: Node2D
	var sprite: InkSprite
	var clip: Art.Clip
	var blade: Art.Blade
	var dir := 1.0
	var from := 0.0                  ## ticks of the clip
	var to := 0.0
	var reach := 1.2                 ## how far past the tip it cuts
	var thick := 0.62
	var lag := 5.0                   ## how many ticks of the path stay visible
	var fill := FOAM
	var tone := PALE
	var rim := Color.TRANSPARENT     ## one more line of light along its outer side
	var wave := 0.0                  ## how far the line between its two halves swings to and fro
	var spots := PackedVector2Array()   ## where the owner stood at every tick
	var t := 0
	var over := 0                    ## ticks since the owner stopped swinging
	var ground := 1e9
	var seen := -1                   ## the tick of the clip it was on last
	var teeth := 0.0                 ## a saw: how long the fins on its outer edge are, in cells

class Bit:
	var kind: String
	var pos: Vector2                 ## cells
	var vel: Vector2
	var size := 0.1
	var rot := 0.0
	var spin := 0.0
	var t := 0
	var life := 20
	var grav := 0.0
	var drag := 1.0
	var col: Color
	var tone: Color
	var ground := 1e9
	var pts: PackedVector2Array
	var frame: Art.Frame
	var flip := false
	var what := ""                   ## a picture of game/art/arms

var trail := Node2D.new()                ## afterimages and the far half of a spin; sits behind the characters
var sweeps: Array[Sweep] = []
var bits: Array[Bit] = []
var level: Level
var scenery: Scenery
var rng := RandomNumberGenerator.new()
var mark_at := Vector2.INF               ## over somebody who can be cut straight through
var mark_left := 0.0
var mark_size := 1.0
var mark_t := 0
var dust_light := Color("d9dccb")
var dust_shade := Color("9fada3")
var lit := {}                            ## what light her weapon leaves in the air right now (Edge.trail): fill, tone and rim. Only while it is her turn (Hero.tick)
var loose := {}                          ## the pictures of what falls out of a gun: name -> [picture, its size in cells]


func _init() -> void:
	material = Pen.FLAT
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var m := ShaderMaterial.new()
	m.shader = preload("res://src/ghost.gdshader")
	trail.material = m
	trail.draw.connect(_draw_trail)


func clear() -> void:
	sweeps.clear()
	bits.clear()


func _bit(kind: String, pos: Vector2, life: int, size: float, col: Color, vel := Vector2.ZERO) -> Bit:
	var b := Bit.new()
	b.kind = kind
	b.pos = pos
	b.life = life
	b.size = size
	b.col = col
	b.vel = vel
	bits.append(b)
	return b


# ------------------------------------------------------------------ the vocabulary: blades
## who swings, which ticks of the drawing the arc covers.
func sweep(who: Body, sprite: InkSprite, dir: float, from: float, to: float, reach := 1.2, thick := 0.62, lag := 5.0, enemy := false, hot := false, flat := false, end := "tip", teeth := 0.0) -> void:
	var s := Sweep.new()
	s.teeth = teeth
	s.owner = who
	s.sprite = sprite
	s.clip = sprite.clip
	s.blade = Art.blade(sprite.who, sprite.clip.name, flat, end)
	s.dir = dir
	s.from = from
	s.to = to
	s.reach = reach
	s.thick = thick
	s.lag = lag
	if enemy:
		s.fill = RED
		s.tone = ROSE
	elif hot:
		s.tone = HOT
	elif lit:
		s.fill = lit.fill
		s.tone = lit.tone
		s.rim = lit.rim
		s.wave = lit.wave
		s.lag *= lit.stays
	for i in sprite.time + 1:
		s.spots.append(who.pos)
	if who.grounded:
		s.ground = who.pos.y + 0.02
	sweeps.append(s)


## Whoever it was stops in the middle of it: nothing of his swing is left in the air.
func breaks_off(who: Body) -> void:
	sweeps = sweeps.filter(func(s: Sweep) -> bool: return s.owner != who)


## The moment steel meets something: a long thin cut along the blade's way, and a burst across it.
func cut(pos: Vector2, angle: float, big := false, hot := false) -> void:
	var b := _bit("cut", pos, 9 if big else 7, 2.7 if big else 1.75, FOAM)
	b.rot = angle
	b.tone = HOT if hot else lit.get("tone", PALE)
	star(pos, 1.05 if big else 0.72, hot)


## A cut that stays in the air for a moment: a thin crescent from one point to the other. bend: how far its middle lies to the side,
## as a part of its length. wait: ticks before it appears.
func slash(a: Vector2, b: Vector2, bend := 0.0, thick := 0.10, life := 9, wait := 0, hot := false) -> void:
	var s := _bit("slash", a, life, thick, FOAM)
	s.pts = PackedVector2Array([a, b])
	s.rot = bend
	s.tone = HOT if hot else lit.get("tone", PALE)
	if lit and not hot:
		s.col = lit.fill
	s.t = -wait


## The way somebody took too fast to be seen. a, b: from where to where. tone: its second tone, if it is not hers but that of a drink.
func flash_step(a: Vector2, b: Vector2, enemy := false, tone := PALE, behind := false) -> void:
	var f := _bit("path" if behind else "flash", a, 21, 0.17, ROSE if enemy else FOAM)
	f.pts = PackedVector2Array([a, b])
	f.tone = RED if enemy else tone


## A cut that was made long ago opens.
func open_cut(pos: Vector2, angle: float) -> void:
	var b := _bit("cut", pos, 15, 5.4, FOAM)
	b.rot = angle
	b.tone = HOT
	star(pos, 1.35, true)
	sparks(pos, 1.0, 9, 0.44, HOT)
	sparks(pos, -1.0, 9, 0.44, FOAM)


## Water leaving a blade in one swing: a few big drops fly far, most are small and fall close by. No two are alike.
func spray(tip: Vector2, dir: float) -> void:
	for k in 22:
		var far := rng.randf()
		var big := pow(rng.randf(), 2.4)
		var at := tip + Vector2(-dir * far * rng.randf_range(0.1, 0.8), -1.1 * far + rng.randf_range(-0.12, 0.12))
		var vel := Vector2(dir * (0.05 + 0.21 * far * rng.randf_range(0.65, 1.2)), 0.02 - 0.10 * far * rng.randf_range(0.2, 1.4))
		var b := _bit("drop", at, rng.randi_range(12, 34), 0.011 + 0.046 * big, Color("eaf6ea"), vel)
		b.grav = rng.randf_range(0.0075, 0.0125)
		b.drag = lerpf(0.945, 0.985, big)                      # the air stops the small ones first
		b.ground = level.floor_below(tip.x, tip.y - 0.5)


## pos: INF for nobody. left: how much time there is for it, 1 to 0. size: smaller on somebody small, or nothing of him would be seen.
func mark(pos: Vector2, left: float, size := 1.0) -> void:
	mark_t = mark_t + 1 if pos != Vector2.INF else 0
	mark_at = pos
	mark_left = left
	mark_size = size


func star(pos: Vector2, size: float, hot := false) -> void:
	var b := _bit("star", pos, 7, size, HOT if hot else FOAM)
	b.rot = rng.randf_range(0, TAU)
	var n := 8
	for k in n * 2:
		var a := TAU * (k + rng.randf_range(-0.22, 0.22)) / (n * 2.0)
		b.pts.append(Vector2.from_angle(a) * (rng.randf_range(0.55, 1.2) if k % 2 == 0 else rng.randf_range(0.17, 0.26)))


## Where a small shot goes in: a little star that is gone at once, and two sparks that come back out.
func prick(pos: Vector2, way: float, size: float, hot := false) -> void:
	var b := _bit("star", pos, 5, size, HOT if hot else FOAM)
	b.rot = way
	for k in 12:
		var a := TAU * (k + rng.randf_range(-0.22, 0.22)) / 12.0
		b.pts.append(Vector2.from_angle(a) * (rng.randf_range(0.6, 1.25) if k % 2 == 0 else rng.randf_range(0.24, 0.34)))
	sparks(pos, -1.0 if cos(way) > 0.0 else 1.0, 2, 0.28, HOT if hot else FOAM)


func sparks(pos: Vector2, dir: float, n := 6, speed := 0.36, col := FOAM) -> void:
	for k in n:
		var a := rng.randf_range(-1.0, 0.7)
		var v := Vector2(cos(a) * dir, sin(a)) * speed * rng.randf_range(0.45, 1.35)
		var b := _bit("spark", pos, rng.randi_range(8, 17), rng.randf_range(1.6, 3.0), col, v)
		b.drag = 0.88
		b.grav = 0.008


func shards(pos: Vector2, dir: float, n: int, col: Color, size := 0.13) -> void:
	for k in n:
		var a := rng.randf_range(-2.5, -0.4)
		var sp := rng.randf_range(0.07, 0.25)
		var b := _bit("shard", pos + Vector2(rng.randf_range(-.2, .2), rng.randf_range(-.3, .3)), rng.randi_range(46, 80), size * rng.randf_range(0.45, 1.25), col,
			Vector2(cos(a) * sp + dir * 0.10, sin(a) * sp))
		b.tone = col.darkened(0.32)
		b.grav = 0.013
		b.drag = 0.985
		b.spin = rng.randf_range(-0.4, 0.4)
		b.ground = level.floor_below(b.pos.x, b.pos.y)
		var m := rng.randi_range(3, 5)
		for q in m:
			var t := TAU * q / m + rng.randf_range(-0.35, 0.35)
			b.pts.append(Vector2(cos(t) * 1.25, sin(t) * 0.8) * rng.randf_range(0.6, 1.1))


## Something small falls out of a gun: it tumbles, bounces, and lies on the floor for a while.
func drop(what: String, pos: Vector2, vel: Vector2, turn := 0.0, life := 150) -> void:
	if not loose.has(what):
		var spec: Dictionary = Art.read_json("res://art/arms/arms.json")[what]
		loose[what] = [Art.picture("res://art/arms/%s.png" % what), Vector2(spec.size[0], spec.size[1]) / float(spec.px)]
	var b := _bit("thing", pos, life, 1.0, Color.WHITE, vel)
	b.what = what
	b.rot = turn
	b.grav = 0.0145
	b.drag = 0.992
	b.spin = rng.randf_range(0.16, 0.42) * (1.0 if vel.x > 0.0 else -1.0)


## What shoots out of the place a saw bites into: long drawn splinters, gold and cream, each with its ink. way: where to, in radians.
func shower(pos: Vector2, way: float, spread: float, n: int, speed := 0.40, size := 1.0) -> void:
	for k in n:
		var v := Vector2.from_angle(way + rng.randfn(0.0, spread)) * speed * rng.randf_range(0.45, 1.35)
		var b := _bit("splinter", pos + v * rng.randf_range(0.0, 1.2), rng.randi_range(8, 17), rng.randf_range(0.10, 0.27) * size, GOLD if rng.randf() < 0.66 else FOAM, v)
		b.drag = 0.90
		b.grav = 0.011


## A little ball of smoke. It swells as it rises, and then it falls apart.
func puff(pos: Vector2, size := 0.10, vel := Vector2.ZERO, life := 26) -> void:
	var b := _bit("puff", pos, life, size, SMOKE, vel)
	b.drag = 0.92
	b.grav = -0.0012
	var a := rng.randf_range(0.0, TAU)
	for k in 3:
		b.pts.append(Vector2.from_angle(a + k * TAU / 3.0 + rng.randf_range(-0.4, 0.4)) * rng.randf_range(0.45, 0.75))
		b.pts.append(Vector2(rng.randf_range(0.55, 1.0), rng.randf_range(0.0, 0.25)))              # how big, how early it goes


# ------------------------------------------------------------------ feet, dust and water
## One drawn cloud of dust that hugs the floor: low where it starts, a curl where it ends, then it thins out to streaks.
## way: -1 or 1 for the side it rolls to, 0 for a small cloud that only spreads. long, high: in cells. light, shade: its two tones, if it is not dust.
func cloud(pos: Vector2, way: float, long: float, high: float, life := 20, light := dust_light, shade := dust_shade) -> void:
	var b := _bit("cloud", pos, life, high, light, Vector2(way, 0))
	b.tone = shade
	b.ground = pos.y
	var n := clampi(3 + int(long * 3.5), 3, 7)
	for k in n:
		var u := (k + 0.5) / n
		var x := long * (u if way != 0.0 else u - 0.5) * (way if way != 0.0 else 1.0)
		var r := high * (0.34 + 0.66 * pow(u, 1.3) if way != 0.0 else 0.55 + 0.45 * sin(PI * u)) * rng.randf_range(0.82, 1.12)
		b.pts.append(Vector2(x + rng.randf_range(-.04, .04), r))
		b.pts.append(Vector2(rng.randf_range(0.0, 0.22), rng.randf_range(0.8, 1.25)))        # how late it goes, how far it drifts


## Water thrown up where something hits the wet floor: a few thin blades of water, then drops and rings.
func splash(pos: Vector2, force: float, dir := 0.0) -> void:
	scenery.ring(pos, rng.randf_range(-0.1, 0.25))
	var b := _bit("crown", pos, 9 + int(force * 2.0), 0.20 + 0.16 * force, Color("eaf6ea"))
	b.vel = Vector2(dir, 0)
	var n := 3 + int(force * 2.0)
	for k in n:
		var u := (k + 0.5) / n * 2.0 - 1.0
		b.pts.append(Vector2(u * 1.1 + dir * 0.5 + rng.randf_range(-.12, .12), -(1.0 - 0.55 * absf(u)) * rng.randf_range(0.7, 1.25)))
	for k in 2 + int(force * 4.0):
		var a := rng.randf_range(-2.7, -0.45)
		var sp := rng.randf_range(0.05, 0.10 + 0.07 * force)
		var d := _bit("bead", pos + Vector2(rng.randf_range(-.15, .15) * force, -0.04), rng.randi_range(14, 26), rng.randf_range(0.018, 0.034 + 0.012 * force), Color("eaf6ea"),
			Vector2(cos(a) * sp + dir * 0.05, sin(a) * sp))
		d.grav = 0.011
		d.drag = 0.97
		d.ground = pos.y


## A step, a take-off, a skid. force: about 0.3 for a footfall, 1 for a jump.
func kick_up(pos: Vector2, dir: float, force := 0.6) -> void:
	if level.wet(pos):
		splash(pos, force, dir)
		return
	cloud(pos, signf(dir) if absf(dir) > 0.1 else 0.0, 0.25 + 0.65 * force, 0.075 + 0.105 * force, 14 + int(force * 9.0))


## What a wheel throws up behind it that turns faster than it rolls, or runs very fast. way: which side it flies to. force: 0 to 1.
func thrown(pos: Vector2, way: float, force: float) -> void:
	if not level.wet(pos):
		cloud(pos, way, 0.4 + 0.8 * force, 0.08 + 0.12 * force, 12 + int(force * 9.0))
		return
	scenery.ring(pos, rng.randf_range(-0.1, 0.2))
	for k in 3 + int(force * 7.0):
		var far := rng.randf()
		var up := rng.randf()
		var b := _bit("drop", pos + Vector2(way * rng.randf_range(0.0, 0.3), -0.04), rng.randi_range(10, 24), 0.012 + 0.030 * pow(rng.randf(), 2.2) * (0.6 + 0.6 * force), Color("eaf6ea"),
			Vector2(way * (0.05 + 0.20 * far) * (0.5 + 0.7 * force), -(0.03 + 0.15 * up * (1.1 - 0.5 * far)) * (0.6 + 0.6 * force)))
		b.grav = 0.0115
		b.drag = 0.972
		b.ground = level.floor_below(pos.x, pos.y - 0.5)


## Water torn up by something that stays at it: a wing of tongues, inked. They rise at the front, lean back, run along it and sink at its end.
## at: a point of the thing it is drawn on. way: where it flies to. long, high: in cells. flow: how many tongues have come so far.
## under: how much lower than at the floor is, from its front to its end, in even steps.
static func wing(on: CanvasItem, at: Vector2, way: float, long: float, high: float, flow: float, under := PackedFloat32Array()) -> void:
	if long * C < 8.0:
		return
	var n := 4
	var line := PackedVector2Array([Vector2(-0.08 * long, 0.02), Vector2(-0.02 * long, -0.06 * high)])
	var white: Array[PackedVector2Array] = []
	var pale: Array[PackedVector2Array] = []
	for i in n:
		var u := (fposmod(flow, 1.0) + i) / n
		var k := hash(int(floorf(flow)) - i) % 1000 / 1000.0            # every tongue keeps its own shape as long as it lives
		var up := sin(PI * pow(u, 0.62)) * (0.72 + 0.42 * k)
		var from := line[-1]
		var tip := Vector2(maxf((u * 0.90 + 0.17 + 0.16 * u + 0.09 * k) * long, from.x + 0.05), -high * maxf(up, 0.06))
		var next := Vector2(maxf((u + 0.13) * 0.86 * long, from.x + 0.03), -high * maxf(up * (0.34 + 0.10 * k), 0.03))
		var tongue := PackedVector2Array([Vector2(from.x, 0.02), from])
		_curve(tongue, from, Vector2(lerpf(from.x, tip.x, 0.36), lerpf(from.y, tip.y, 0.80)), tip)
		_curve(tongue, tip, Vector2(lerpf(tip.x, next.x, 0.95), lerpf(tip.y, next.y, 0.42)), next)
		line.append_array(tongue.slice(2))
		tongue.append(Vector2(next.x, 0.02))
		white.append(tongue)
	line.append(Vector2(maxf(long, line[-1].x + 0.06), 0.02))
	white.append(PackedVector2Array([line[-2], line[-1], Vector2(line[-2].x, 0.02)]))
	for w in white:
		for p in w.size():
			var q := w[p]
			w[p] = at + Vector2(q.x * way, q.y + _under(under, q.x / long)) * C
			if p == 0: pale.append(PackedVector2Array())
			pale[-1].append(at + Vector2((q.x * 0.90 + 0.02 * long) * way, q.y * 0.46 + _under(under, q.x / long * 0.90 + 0.02)) * C)
	for p in line.size():
		line[p] = at + Vector2(line[p].x * way, line[p].y + _under(under, line[p].x / long)) * C
	for tone: Array in [[white, Color("eaf6ea")], [pale, PALE]]:
		for poly: PackedVector2Array in tone[0]:
			var idx := Geometry2D.triangulate_polygon(poly)
			if not idx.is_empty():
				RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), idx, poly, PackedColorArray([tone[1]]))
	on.draw_polyline(line, INK, LINE, true)


## The same out of dust: balls of it roll away behind, swell, and sink into the floor. All that touches is one drawn shape.
func billow(on: CanvasItem, at: Vector2, way: float, long: float, high: float, flow: float, under := PackedFloat32Array()) -> void:
	if long * C < 8.0:
		return
	var n := 9
	for pass_ in 3:
		for i in range(n - 1, -1, -1):
			var u := (fposmod(flow, 1.0) + i) / n
			var k := hash(int(floorf(flow)) - i) % 1000 / 1000.0
			var r := high * 0.31 * (0.22 + 0.78 * sin(PI * pow(u, 0.62))) * (0.72 + 0.56 * k) * (1.0 - smoothstep(0.70, 1.0, u)) * C
			if r < 3.0:
				continue
			var ground := at.y + _under(under, u) * C
			var p := Vector2(at.x + u * long * way * C, ground - r * 0.55 - high * 0.50 * k * k * sin(PI * pow(u, 0.62)) * C)
			var rx := r * (1.25 + 0.75 * u)
			match pass_:
				0: _lobe(p, rx + LINE * 0.8, r + LINE * 0.8, ground + LINE, INK, 1.4, on)
				1: _lobe(p, rx, r, ground, dust_shade, 0.0, on)
				2: _lobe(p + Vector2(0.10 * way * rx, -0.24 * r), rx * 0.80, r * 0.74, ground, dust_light, 0.0, on)


static func _under(steps: PackedFloat32Array, u: float) -> float:
	if steps.size() < 2:
		return 0.0
	var t := clampf(u, 0.0, 1.0) * (steps.size() - 1)
	var k := mini(int(t), steps.size() - 2)
	return lerpf(steps[k], steps[k + 1], t - k)


static func _curve(line: PackedVector2Array, a: Vector2, by: Vector2, b: Vector2) -> void:
	for i in range(1, 7):
		var u := i / 6.0
		line.append(a.lerp(by, u).lerp(by.lerp(b, u), u))


func land(pos: Vector2, force: float) -> void:
	if level.wet(pos):
		splash(pos, 0.5 + force * 0.20)
		for s: float in [-1.0, 1.0]:
			var b := _bit("sheet", pos + Vector2(s * 0.22, 0), 9 + int(force), 0.30 + 0.085 * force, Color("eaf6ea"))
			b.rot = s
		return
	for way: float in [-1.0, 1.0]:
		cloud(pos + Vector2(way * 0.12, 0), way, 0.45 + 0.085 * force, 0.11 + 0.017 * force, 17 + int(force))


## The ground gives way: a flat shock, cracks and chips.
func quake(pos: Vector2, size: float, enemy := false) -> void:
	ring(pos, size * 1.15, ROSE if enemy else FOAM, 0.20, 17)
	land(pos, 6.0 + size)
	var b := _bit("cracks", pos, 74, size, INK)
	for s: float in [-1.0, 1.0]:
		for k in 3:
			var x := s * rng.randf_range(0.10, 0.22) * size
			var y := (k - 1) * 0.05 * size
			var long := size * rng.randf_range(0.35, 0.8)
			b.pts.append(Vector2(x, y))
			for q in 3:
				x += s * long / 3.0
				y += rng.randf_range(-0.05, 0.05) * size
				b.pts.append(Vector2(x, clampf(y, -0.06 * size, 0.10 * size)))
	shards(pos + Vector2(0, -0.2), 0.0, 5 + int(size * 2.0), dust_light, 0.11)


# ------------------------------------------------------------------ signs
func ring(pos: Vector2, size: float, col := FOAM, flat := 0.28, life := 14) -> void:
	var b := _bit("ring", pos, life, size, col)
	b.rot = flat


func glint(pos: Vector2, size := 0.9, col := RED) -> void:
	_bit("glint", pos, 13, size, col)


func rays(pos: Vector2, size := 1.0, col := FOAM) -> void:
	_bit("rays", pos, 16, size, col)


## Air torn along by something fast. dir: which way it moves.
func wind(pos: Vector2, dir: float, n := 5, tall := 1.7, long := 2.2, vel := 0.0) -> void:
	for k in n:
		var b := _bit("wind", pos + Vector2(-dir * rng.randf_range(0.0, 0.9), -tall * (k + rng.randf_range(0.1, 0.9)) / n), rng.randi_range(6, 11), long * rng.randf_range(0.5, 1.15), FOAM, Vector2(vel, 0))
		b.rot = 0.0 if dir > 0.0 else PI


func fall_lines(pos: Vector2, n := 2) -> void:
	for k in n:
		var b := _bit("wind", pos + Vector2(rng.randf_range(-.45, .45), rng.randf_range(-1.9, -0.6)), 7, rng.randf_range(1.0, 2.2), FOAM)
		b.rot = PI * 0.5


func ghost(sprite: InkSprite, pos: Vector2, col: Color, life := 14, turn := 0.0) -> void:
	var b := _bit("ghost", pos, life, 1.0, col)
	b.rot = turn
	b.frame = sprite.frame()
	b.flip = sprite.flip


## The line something is about to fly along: thin while it still follows the hero, bright once it is set. Drawn on the one who aims.
func aim_line(on: CanvasItem, at: Vector2, way: Vector2, long: float, set_: bool) -> void:
	if long <= 0.05:
		return
	var end := at + way * long * C
	if set_:
		on.draw_line(at, end, INK, 5.2, true)
		on.draw_line(at, end, RED, 2.8, true)
	else:
		on.draw_line(at, end, Color(RED, 0.85), 1.5, true)


## The head of a wave running along the floor.
func crest(on: CanvasItem, pts: PackedVector2Array) -> void:
	var foot := PackedVector2Array()
	for p in pts:
		foot.append(Vector2(p.x, 0.0))
	Pen.band(on, pts, foot, FOAM)
	var low := PackedVector2Array()
	for p in pts:
		low.append(Vector2(p.x, p.y * 0.55))
	Pen.band(on, low, foot, ROSE)
	on.draw_polyline(pts, INK, LINE * 1.2, true)


# ------------------------------------------------------------------ life
func tick() -> void:
	for b in bits:
		b.t += 1
		if b.kind == "thing":
			_tumble(b)
		elif b.kind in ["drop", "shard", "spark", "bead", "wind", "splinter", "puff"]:
			b.vel.y += b.grav
			b.vel *= b.drag
			b.pos += b.vel
			b.rot += b.spin
			if b.pos.y > b.ground:
				b.pos.y = b.ground
				if b.kind == "shard":
					b.vel = Vector2(b.vel.x * 0.55, -absf(b.vel.y) * 0.42)
					b.spin *= 0.5
					if absf(b.vel.y) < 0.02:
						b.vel = Vector2.ZERO
						b.spin = 0.0
				elif b.kind == "bead":
					b.t = b.life
				else:
					b.vel = Vector2.ZERO
					b.grav = 0.0
	bits = bits.filter(func(b: Bit) -> bool: return b.t < b.life)
	queue_redraw()
	trail.queue_redraw()


func _tumble(b: Bit) -> void:
	if b.vel == Vector2.ZERO:
		return
	b.vel.y += b.grav
	b.vel *= b.drag
	b.pos += b.vel
	b.rot += b.spin
	var lies: Array = LOOSE[b.what]
	b.ground = level.floor_below(b.pos.x, b.pos.y - 0.35) - lies[0]
	if b.pos.y < b.ground:
		return
	b.pos.y = b.ground
	var hard := b.vel.y
	b.vel = Vector2(b.vel.x * 0.6, -hard * 0.38)
	b.spin *= -0.6
	if hard > 0.12:
		if b.what == "magazine":
			Sfx.play("clack", -20.0, 1.3)
		elif rng.randf() < (0.30 if b.what == "casing" else 1.0):
			Sfx.play("brass", -25.0 if b.what == "casing" else -17.0, rng.randf_range(0.95, 1.25))
	if hard < 0.05:                                            # it has come to rest, flat
		b.vel = Vector2.ZERO
		b.rot = lies[1] + PI * roundf((b.rot - lies[1]) / PI) + atan(level.steep(Vector2(b.pos.x, b.ground + lies[0])))


## Blades belong to the bodies: they stand still when time does.
func body_tick() -> void:
	for s in sweeps:
		s.t += 1
		if is_instance_valid(s.owner):
			s.spots.append((s.owner as Body).pos)
			if s.over > 0 or s.sprite.clip != s.clip or s.sprite.time < s.seen:      # cut short, or the same clip started again
				s.over += 1
			else:
				s.seen = s.sprite.time
	sweeps = sweeps.filter(func(s: Sweep) -> bool: return is_instance_valid(s.owner) and s.over < 5 and s.seen < s.to + s.lag + 1.0)


# ------------------------------------------------------------------ drawing
func _draw_trail() -> void:
	for b in bits:
		if b.kind == "ghost":
			_ghost(b)
		elif b.kind == "cracks":
			_cracks(b)
		elif b.kind == "path":
			_flash(b, trail)
	for s in sweeps:
		if s.blade.ring:
			_sweep(trail, s, -1.0)
	_puffs()


func _draw() -> void:
	_clouds()
	for b in bits:
		match b.kind:
			"drop": _drop(b)
			"ring": _ring(b)
			"shard": _shard(b)
			"thing": _thing(b)
			"rays": _rays(b)
			"crown": _crown(b)
			"sheet": _sheet(b)
			"bead": draw_circle(b.pos * C, b.size * C, b.col, true, -1.0, true)
			"wind": _wind(b)
			"flash": _flash(b)
	for s in sweeps:
		_sweep(self, s, 1.0 if s.blade.ring else 0.0)
	for b in bits:
		match b.kind:
			"cut": _cut(b)
			"slash": _slash(b)
			"star": _star(b)
			"spark": _spark(b)
			"splinter": _splinter(b)
			"glint": _glint(b)
	if mark_at != Vector2.INF:
		_mark()


func fan(pts: PackedVector2Array, centre: Vector2, col: Color, on: CanvasItem = self) -> void:
	var p := PackedVector2Array([centre])
	p.append_array(pts)
	var idx := PackedInt32Array()
	var n := pts.size()
	for i in n:
		idx.append_array([0, i + 1, (i + 1) % n + 1])
	RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), idx, p, PackedColorArray([col]))


func outline(pts: PackedVector2Array, width := LINE, col := INK, on: CanvasItem = self) -> void:
	var p := pts.duplicate()
	p.append(pts[0])
	on.draw_polyline(p, col, width, true)


# ---- the arc of a blade
## side: 0 draws all of it, 1 only what passes in front of the body, -1 only what passes behind.
func _sweep(on: CanvasItem, s: Sweep, side: float) -> void:
	if not is_instance_valid(s.owner) or not is_instance_valid(s.sprite):       # its owner is gone, but the world stands still
		return
	var now := float(s.sprite.time) if s.over == 0 else s.seen + s.over * 2.0
	var head := s.to
	if s.over == 0:
		head = minf(s.blade.at[mini(s.sprite.index + s.blade.before, s.blade.at.size() - 1)], s.to)
	else:
		head = minf(s.seen, s.to)
	var tail := maxf(s.from, now - s.lag)
	if head - tail < 0.12:
		return
	var age := clampf((now - s.to) / s.lag + 0.35, 0.0, 1.0)
	var w := s.thick * (1.0 - pow(age, 2.2) * 0.8) * clampf((head - tail) / (s.lag * 0.7), 0.0, 1.0)
	const N := 34
	var outer := PackedVector2Array()
	var inner := PackedVector2Array()
	var mid := PackedVector2Array()
	var runs: Array = []
	var way: Array[PackedVector2Array] = []
	for i in N + 1:
		way.append(s.blade.sample(lerpf(tail, head, float(i) / N)))
	for i in N + 1:
		var u := float(i) / N
		var time := lerpf(tail, head, u)
		var p := way[i]
		var show := side == 0.0 or p[2].x * side > 0.0
		if side < 0.0 and not show:                       # what is behind her runs on a little under what is in front, so the two halves meet
			for k: int in [i - 2, i - 1, i + 1, i + 2]:
				show = show or (k >= 0 and k <= N and way[k][2].x < 0.0)
		if not show:
			if outer.size() > 1:
				runs.append([outer, inner, mid])
			outer = PackedVector2Array()
			inner = PackedVector2Array()
			mid = PackedVector2Array()
			continue
		var th := w * pow(sin(PI * pow(u, 1.75) * 0.93 + 0.02), 0.72)
		var at := _spot(s, time)
		var hand := p[0]
		var v := p[1] - p[0]
		outer.append(_flip(s, at, hand + v * s.reach))
		inner.append(_flip(s, at, hand + v * (s.reach - th)))
		mid.append(_flip(s, at, hand + v * (s.reach - th * (0.52 + s.wave * (sin(time * 2.9) * 0.6 + sin(time * 6.7 + 1.0) * 0.4)))))
	if outer.size() > 1:
		runs.append([outer, inner, mid])
	var fins := _fins(s, tail, head, w, side) if s.teeth > 0.0 else ([] as Array[PackedVector2Array])
	for f in fins:
		on.draw_polyline(PackedVector2Array([f[0], f[1], f[2]]), INK, LINE * 2.3, true)
	for r: Array in runs:
		var out := PackedVector2Array()                   # its ink, like a brush: as thin as the arc itself where that runs out
		var in_ := PackedVector2Array()
		for i in (r[0] as PackedVector2Array).size():
			var across: Vector2 = r[0][i] - r[1][i]
			var ink := across.normalized() * LINE * 1.15 * clampf(across.length() / 9.0, 0.0, 1.0)
			out.append(r[0][i] + ink)
			in_.append(r[1][i] - ink)
		Pen.band(on, out, in_, INK)
		Pen.band(on, r[0], r[1], s.fill)
		Pen.band(on, r[2], r[1], s.tone)
	for f in fins:
		RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), PackedInt32Array([0, 1, 2]), f, PackedColorArray([s.fill]))
		on.draw_polyline(PackedVector2Array([f[0], f[1], f[2]]), s.fill, 1.0, true)
	if s.rim.a > 0.0:                                     # after the teeth of a saw, or they cut it into crumbs
		for r: Array in runs:
			var under := PackedVector2Array()
			for i in (r[0] as PackedVector2Array).size():
				var across: Vector2 = r[1][i] - r[0][i]
				under.append(r[0][i] + across.normalized() * minf(across.length() * 0.45, LINE * 1.5))
			Pen.band(on, r[0], under, s.rim)
	# a few dry strokes that run ahead of the edge
	for k in 3:
		var off: float = s.reach * [1.055, 1.12, 0.60][k]
		var a: float = lerpf(tail, head, [0.30, 0.52, 0.46][k])
		var b: float = lerpf(tail, head, [0.90, 0.985, 0.94][k])
		var line := PackedVector2Array()
		for i in 15:
			var time := lerpf(a, b, i / 14.0)
			var p := s.blade.sample(time)
			if side != 0.0 and p[2].x * side <= 0.0:
				continue
			line.append(_flip(s, _spot(s, time), p[0] + (p[1] - p[0]) * off))
		if line.size() > 3:
			Pen.stroke(on, line, (4.4 if k < 2 else 3.0) * (1.0 - 0.6 * age), s.fill if k < 2 else INK, 0.75)


## The teeth of a saw on the outside of its arc: fins that lean back to where it came from. Each stays where it was cut.
func _fins(s: Sweep, tail: float, head: float, w: float, side: float) -> Array[PackedVector2Array]:
	var out: Array[PackedVector2Array] = []
	var gap := s.teeth * 1.75
	var along := 0.0                                  # how far the edge has come since it began, in cells
	var next := gap * 0.5
	var was := Vector2.INF
	var time := s.from
	while time < head:
		var p := s.blade.sample(time)
		var v := p[1] - p[0]
		var q := p[0] + v * s.reach
		along += q.distance_to(was) if was != Vector2.INF else 0.0
		was = q
		if along >= next:
			next += gap
			if time > tail and (side == 0.0 or p[2].x * side > 0.0):
				var th := w * pow(sin(PI * pow((time - tail) / (head - tail), 1.75) * 0.93 + 0.02), 0.72)
				var long := s.teeth * clampf(th / (s.thick * 0.55), 0.0, 1.0)
				var after := s.blade.sample(minf(time + 0.35, head))
				var before := s.blade.sample(maxf(time - 0.35, s.from))
				var way := (after[0] + (after[1] - after[0]) * s.reach) - (before[0] + (before[1] - before[0]) * s.reach)
				if long > 0.035 and way.length() > 0.01:
					way = way.normalized()
					var up := (q - (p[0] + v * (s.reach - 0.2))).normalized()
					up = (up - way * up.dot(way)).normalized()
					var at := _spot(s, time)
					var foot := q - up * minf(th * 0.12, 0.04)
					out.append(PackedVector2Array([_flip(s, at, foot), _flip(s, at, q + up * long - way * long * 0.55), _flip(s, at, foot + way * gap * 0.92 * long / s.teeth)]))
		time += 0.12
	return out


func _spot(s: Sweep, time: float) -> Vector2:
	var i := clampi(int(time), 0, s.spots.size() - 1)
	var k := mini(i + 1, s.spots.size() - 1)
	var here := s.spots[s.spots.size() - 1]
	# most of the arc travels with the body, the rest stays where it was cut
	return (s.owner.position / C).lerp(s.owner.position / C + s.spots[i].lerp(s.spots[k], time - i) - here, 0.6)


func _flip(s: Sweep, at: Vector2, p: Vector2) -> Vector2:
	var q := at + Vector2(p.x * s.dir, p.y)
	if q.y > s.ground:                                # a low swing slides along the floor instead of cutting into it
		q.y = s.ground + (q.y - s.ground) * 0.16
	return q * C


func _cut(b: Bit) -> void:
	var u := float(b.t) / b.life
	var grow := minf(0.55 + b.t * 0.28, 1.0) * (1.0 + 0.35 * u)
	var w := b.size * 0.066 * C * (minf(0.4 + b.t * 0.4, 1.0) if u < 0.35 else pow(1.0 - (u - 0.35) / 0.65, 1.4))
	var d := Vector2.from_angle(b.rot) * b.size * grow * C
	var n := Vector2.from_angle(b.rot + PI * 0.5)
	var c := b.pos * C
	if w < 0.4:
		return
	var line := PackedVector2Array()
	for i in 13:
		line.append(c + d * (i / 6.0 - 1.0))
	Pen.stroke(self, line, w * 2.0 + LINE * 2.0, INK, 0.5)
	Pen.stroke(self, line, w * 2.0, b.tone, 0.5)
	Pen.stroke(self, line, w * 1.35, b.col, 0.5)
	if b.t < 5:                                       # thin lines beside it
		for s: float in [-1.0, 1.0]:
			var side := PackedVector2Array([c + n * s * w * 2.1 - d * 0.42, c + n * s * w * 1.9, c + n * s * w * 2.1 + d * 0.42])
			Pen.stroke(self, side, 2.6, b.col, 0.5)


## It is there within two ticks, and then runs out after itself.
func _slash(b: Bit, on: CanvasItem = self) -> void:
	if b.t < 0:
		return
	var a := b.pts[0] * C
	var d := b.pts[1] * C - a
	var side := Vector2(-d.y, d.x) * b.rot
	var u := float(b.t) / b.life
	var head := minf((b.t + 1.3) / 2.3, 1.0)
	var tail := pow(clampf((u - 0.30) / 0.70, 0.0, 1.0), 1.5) * 0.96
	var w := b.size * C * (1.0 - pow(u, 2.6) * 0.75)
	if head - tail < 0.04:
		return
	var line := PackedVector2Array()
	for i in 25:
		var v := lerpf(tail, head, i / 24.0)
		line.append(a + d * v + side * (4.0 * v * (1.0 - v)))
	Pen.stroke(on, line, w + LINE * 2.3, INK, 0.62)
	Pen.stroke(on, line, w, b.tone, 0.62)
	var up := PackedVector2Array()                    # the light lies along its outer edge
	var n := (side if b.rot != 0.0 else Vector2(d.y, -d.x)).normalized() * w * 0.13
	for q in line:
		up.append(q + n)
	Pen.stroke(on, up, w * 0.70, b.col, 0.62)


func _flash(b: Bit, on: CanvasItem = self) -> void:
	var a := b.pts[0] * C
	var d := b.pts[1] * C - a
	var head := minf((b.t + 1.0) / 3.0, 1.0)
	var tail := pow(clampf((b.t - 5.0) / 15.0, 0.0, 1.0), 1.6) * 0.92
	var w := b.size * C * (1.0 - pow(float(b.t) / b.life, 1.5))
	if w < 0.6 or head - tail < 0.03:
		return
	for k in 3:                                       # thin ones above and below, then the cut itself
		var line := PackedVector2Array()
		var off: float = [-0.30, 0.24, 0.0][k] * C
		var from: float = [tail + 0.18, tail + 0.06, tail][k]
		var to: float = [head * 0.86, head * 0.94, head][k]
		if to - from < 0.03:
			continue
		for i in 15:
			line.append(a + d * lerpf(from, to, i / 14.0) + Vector2(0, off))
		if k < 2:
			Pen.stroke(on, line, w * 0.30, b.tone if b.tone == RED else FOAM, 0.72)
			continue
		Pen.stroke(on, line, w + LINE * 2.4, INK, 0.72)
		Pen.stroke(on, line, w, b.tone, 0.72)
		Pen.stroke(on, line, w * (0.38 if b.tone == RED else 0.62), b.col, 0.72)


## A ring that runs out, and one stroke across: cut here.
func _mark() -> void:
	var c := mark_at * C
	var grow := 1.0 + 0.7 * pow(maxf(1.0 - mark_t / 9.0, 0.0), 2.0)
	var r := 0.62 * C * grow * mark_size
	var turn := TAU * clampf(mark_left, 0.0, 1.0)
	draw_arc(c, r, -PI * 0.5, -PI * 0.5 + turn, 48, INK, 6.4, true)
	draw_arc(c, r, -PI * 0.5, -PI * 0.5 + turn, 48, HOT, 3.0, true)
	var d := Vector2(0.80, -0.56) * r * (1.02 + 0.06 * sin(mark_t * 0.35))
	Pen.stroke(self, PackedVector2Array([c - d, c, c + d]), 11.0, INK, 0.5)
	Pen.stroke(self, PackedVector2Array([c - d, c, c + d]), 6.4, HOT, 0.5)


func _star(b: Bit) -> void:
	var c := b.pos * C
	var stage := b.t / 2
	var pts := PackedVector2Array()
	if stage < 2:
		var k: float = [0.72, 1.12][stage]
		for i in b.pts.size():
			pts.append(c + b.pts[i].rotated(b.rot) * b.size * k * C)
		fan(pts, c, b.col)
		outline(pts)
		return
	for i in range(0, b.pts.size(), 2):               # then only its points fly on
		var d := b.pts[i].rotated(b.rot) * b.size * C
		var r0 := 0.95 + 0.30 * (stage - 2)
		Pen.stroke(self, PackedVector2Array([c + d * r0, c + d * (r0 + 0.16), c + d * (r0 + (0.42 if stage == 2 else 0.22))]), 6.0 if stage == 2 else 3.6, INK, 0.4)
		Pen.stroke(self, PackedVector2Array([c + d * r0, c + d * (r0 + 0.16), c + d * (r0 + (0.42 if stage == 2 else 0.22))]), 4.0 if stage == 2 else 2.0, b.col, 0.4)


func _spark(b: Bit) -> void:
	var u := float(b.t) / b.life
	var a := b.pos * C
	var e := (b.pos - b.vel * 2.9) * C
	if a.distance_to(e) < 2.0:
		return
	Pen.stroke(self, PackedVector2Array([e, e.lerp(a, 0.7), a]), b.size * (1.0 - u * 0.6) + 2.2, INK, 0.7)
	Pen.stroke(self, PackedVector2Array([e, e.lerp(a, 0.7), a]), b.size * (1.0 - u * 0.6) + 0.6, b.col, 0.7)


func _splinter(b: Bit) -> void:
	var u := float(b.t) / b.life
	var v := b.vel.normalized() * C * b.size * (1.0 - pow(u, 3.0)) * 1.25
	var n := Vector2(-v.y, v.x) * 0.17
	var at := b.pos * C
	var pts := PackedVector2Array([at + v, at + v * 0.12 + n, at - v, at + v * 0.12 - n])
	outline(pts, LINE * 1.7)
	fan(pts, at, b.col)


## Smoke, behind everybody: first the ink of every ball, then the balls, so that those which touch become one drawn shape.
func _puffs() -> void:
	for pass_ in 2:
		for b in bits:
			if b.kind != "puff":
				continue
			var u := float(b.t) / b.life
			var r := b.size * C * (0.55 + 0.75 * (1.0 - pow(1.0 - u, 2.4)))
			for k in range(0, b.pts.size(), 2):
				var own := b.pts[k + 1]
				var q := r * own.x * (1.0 - smoothstep(0.42 - own.y, 1.0 - own.y * 0.5, u))
				if q < 0.9:
					continue
				var p := b.pos * C + b.pts[k] * r * (0.8 + 0.5 * u)
				trail.draw_circle(p, q + LINE * 0.85 if pass_ == 0 else q, INK if pass_ == 0 else b.col, true, -1.0, true)


func _wind(b: Bit) -> void:
	var u := float(b.t) / b.life
	var d := Vector2.from_angle(b.rot)
	var a := b.pos * C - d * b.size * C * u * 0.35
	var e := a - d * b.size * C * (1.0 - u * u)
	Pen.stroke(self, PackedVector2Array([e, e.lerp(a, 0.75), a]), 3.2 * (1.0 - u) + 0.8, Color(b.col, 0.9), 0.75)


func _drop(b: Bit) -> void:
	var u := float(b.t) / b.life
	var r := b.size * (1.0 - u * u) * C
	var p := b.pos * C
	var speed := b.vel.length()
	if speed > 0.03:                                  # a drop in flight: round head, long tapering tail
		var d := b.vel / speed
		var n := Vector2(-d.y, d.x)
		var pts := PackedVector2Array()
		for i in 9:
			var a := lerpf(-1.75, 1.75, i / 8.0)
			pts.append(p + (d * cos(a) + n * sin(a)) * r)
		pts.append(p - d * (r + speed * 0.7 * C) + n * r * 0.42)
		pts.append(p - d * (r * 1.6 + speed * 2.4 * C))
		pts.append(p - d * (r + speed * 0.7 * C) - n * r * 0.42)
		fan(pts, p, b.col)
		outline(pts, 1.2, b.col)
	else:
		draw_set_transform(p, 0.0, Vector2(1.6, 0.40))
		draw_circle(Vector2.ZERO, r, b.col, true, -1.0, true)
		draw_set_transform(Vector2.ZERO)


## Dust: the ink of every lobe first, then the shade, then the light, so the lobes melt into one drawn shape with a flat foot.
func _clouds() -> void:
	for pass_ in 3:
		for b in bits:
			if b.kind != "cloud":
				continue
			var u := float(b.t) / b.life
			var out := 1.0 - pow(1.0 - minf(u * 1.5, 1.0), 2.6)
			for k in range(0, b.pts.size(), 2):
				var lobe := b.pts[k]
				var own := b.pts[k + 1]
				var v := clampf((u - own.x * 0.4) / (1.0 - own.x * 0.4), 0.0, 1.0)
				var r := lobe.y * (0.45 + 0.55 * minf(u * 5.0, 1.0)) * C
				var thin := 1.0 - smoothstep(0.30, 1.0, v)                 # it sinks into a streak instead of shrinking to a ball
				if thin < 0.10:
					continue
				var p := (b.pos + Vector2(lobe.x * lerpf(0.35, own.y * 1.15, out), 0)) * C + Vector2(0, -r * 0.62 * thin)
				var rx := r * (1.0 + 0.55 * v)
				var ry := r * thin
				var floor_ := b.ground * C + 1.0
				match pass_:
					0: _lobe(p, rx + LINE * 0.8, ry + LINE * 0.8, floor_ + LINE, INK, 1.4)
					1: _lobe(p, rx, ry, floor_, b.tone, 0.0)
					2: _lobe(p + Vector2(-0.14 * rx, -0.24 * ry), rx * 0.80, ry * 0.76, floor_, b.col, 0.0)


func _lobe(p: Vector2, rx: float, ry: float, floor_: float, col: Color, rim: float, on: CanvasItem = self) -> void:
	var pts := PackedVector2Array()
	for i in 18:
		var a := TAU * i / 18.0
		pts.append(Vector2(p.x + cos(a) * rx, minf(p.y + sin(a) * ry, floor_)))
	fan(pts, Vector2(p.x, minf(p.y, floor_ - 0.5)), col, on)
	outline(pts, maxf(rim, 1.0), col, on)


func _ring(b: Bit) -> void:
	var u := float(b.t) / b.life
	var r := b.size * (1.0 - pow(1.0 - u, 3.0)) * C
	var pts := PackedVector2Array()
	for i in 49:
		var a := TAU * i / 48.0
		pts.append(b.pos * C + Vector2(cos(a), sin(a) * b.rot) * r)
	var w := 6.5 * (1.0 - u)
	if w < 0.5:
		return
	draw_polyline(pts, INK, w + LINE * 1.6 * (1.0 - u * 0.5), true)
	draw_polyline(pts, b.col, w, true)


func _glint(b: Bit) -> void:
	var u := float(b.t) / b.life
	var k := sin(PI * pow(u, 0.6))
	var c := b.pos * C
	var pts := PackedVector2Array()
	for i in 8:
		var a := TAU * i / 8.0
		var rr := b.size * k * (1.0 if i % 4 == 0 else (0.55 if i % 2 == 0 else 0.085))
		pts.append(c + Vector2(cos(a), sin(a)) * rr * C)
	fan(pts, c, b.col)
	outline(pts)
	var inner := PackedVector2Array()
	for p in pts:
		inner.append(c + (p - c) * 0.5)
	fan(inner, c, FOAM)


func _shard(b: Bit) -> void:
	var u := float(b.t) / b.life
	var s := b.size * (1.0 - pow(u, 6.0)) * C
	var pts := PackedVector2Array()
	var low := PackedVector2Array()
	for p in b.pts:
		pts.append(b.pos * C + p.rotated(b.rot) * s)
		low.append(b.pos * C + p.rotated(b.rot) * s * 0.62 + Vector2(-0.12, -0.16) * s)
	fan(pts, b.pos * C, b.tone)
	fan(low, b.pos * C, b.col)
	outline(pts, LINE * 0.9)


func _thing(b: Bit) -> void:
	var p: Array = loose[b.what]
	var s: Vector2 = p[1] * C * (1.0 - pow(float(b.t) / b.life, 9.0))
	draw_set_transform(b.pos * C, b.rot)
	draw_texture_rect(p[0], Rect2(-s * 0.5, s), false)
	draw_set_transform(Vector2.ZERO)


func _rays(b: Bit) -> void:
	var u := float(b.t) / b.life
	var c := b.pos * C
	for i in 18:
		var a := TAU * (i + 0.5) / 18.0
		var d := Vector2.from_angle(a)
		var r0 := b.size * (0.55 + 1.0 * (1.0 - pow(1.0 - u, 2.0))) * C
		var r1 := r0 + b.size * (0.75 if i % 2 == 0 else 0.4) * (1.0 - u) * C
		var line := PackedVector2Array([c + d * r0, c + d * lerpf(r0, r1, 0.3), c + d * r1])
		Pen.stroke(self, line, 5.2 * (1.0 - u) + 1.6, INK, 0.3)
		Pen.stroke(self, line, 3.4 * (1.0 - u) + 0.6, b.col, 0.3)


func _crown(b: Bit) -> void:
	var u := float(b.t) / b.life
	var up := sin(PI * pow(u, 0.55))
	var c := b.pos * C
	for q in b.pts:
		var d := q * b.size * C
		var foot := c + Vector2(d.x * (0.25 + 0.65 * u), 0)
		var top := foot + Vector2(d.x * 0.75, d.y * 1.5) * up
		var bend := foot.lerp(top, 0.5) + Vector2(-d.x * 0.10, 0)
		Pen.stroke(self, PackedVector2Array([foot, bend, top]), 5.0 * (1.0 - u * 0.5), Color(INK, 0.75), 0.25)
		Pen.stroke(self, PackedVector2Array([foot, bend, top]), 3.0 * (1.0 - u * 0.5), b.col, 0.25)


## A low sheet of water pushed sideways.
func _sheet(b: Bit) -> void:
	var u := float(b.t) / b.life
	var out := b.size * (1.0 - pow(1.0 - u, 2.4)) * 2.4
	var high := b.size * sin(PI * pow(u, 0.6)) * 0.75
	var c := b.pos * C
	var pts := PackedVector2Array([c + Vector2(b.rot * out * 0.45, 0) * C, c + Vector2(b.rot * out * 0.72, -high * 0.55) * C, c + Vector2(b.rot * out * 1.10, -high) * C,
		c + Vector2(b.rot * out * 0.98, -high * 0.36) * C, c + Vector2(b.rot * out, 0) * C])
	if high * C > 2.0:
		fan(pts, c + Vector2(b.rot * out * 0.85, -high * 0.35) * C, b.col)
		outline(pts, LINE * 0.8)


func _cracks(b: Bit) -> void:
	var u := float(b.t) / b.life
	var k := minf(b.t / 4.0, 1.0)
	for i in range(0, b.pts.size(), 4):
		var line := PackedVector2Array()
		for q in 4:
			line.append((b.pos + b.pts[i] + (b.pts[i + q] - b.pts[i]) * k) * C)
		var w := 3.6 * (1.0 - pow(u, 4.0))
		for q in 3:
			trail.draw_line(line[q], line[q + 1], Color(INK, 0.85), w * (1.0 - q * 0.28), true)


func _ghost(b: Bit) -> void:
	var u := float(b.t) / b.life
	trail.draw_set_transform(b.pos * C, b.rot, Vector2(-1.0 if b.flip else 1.0, 1.0))
	trail.draw_texture_rect_region(b.frame.tex, b.frame.dst, b.frame.src, Color(b.col, 0.52 if u < 0.6 else 0.28))
	trail.draw_set_transform(Vector2.ZERO)
