class_name Gore
extends Node2D
## What comes out of somebody: blood from people, oil from machines, and at the end the pieces they fall into.
## All liquid is made of drops. A drop can hang on to the one behind it, so a row of them is a ribbon that stretches, gets thin and
## tears. How that looks is made in liquid.gd.
## Where it lands it stays (stains.gd). Pieces are the drawings of art/ink/chunks.py, laid where those parts of the body were.

const C := Art.CELL
const FAR := Scenery.FAR
const MOST := Liquid.MOST            ## drops in the air
const MOST_PIECES := 84
const WEIGHT := 0.0145              ## gravity, cells per tick and tick
const LIES := 0.20                 ## a ring on the floor, seen from a little above: so high for its width
const TIPS := 24                   ## ticks it takes to fall over,
const RATTLES := 50                ## and to come to rest
const RIM := 0.15                  ## how thick it is, in cells
const FRONT := 1.35                 ## the front edge of the floors
const BLOOD := Color("a4141f")
const BLOOD_DARK := Color("6a0c17")
const BLOOD_LIGHT := Color("d2343a")
const OIL := Color("191b21")
const OIL_DARK := Color("0b0d11")
const OIL_LIGHT := Color("7f979c")

class Drop:
	var pos: Vector2
	var last: Vector2
	var vel: Vector2
	var size := 0.03                 ## its radius
	var deep := 0.0                  ## towards the viewer
	var deep_v := 0.0
	var drag := 0.985
	var tied: Drop                   ## the next one on the ribbon, nearer to where it came from
	var hold := 4.0                  ## how many times longer that stretch can become before it tears
	var gone := false
	var oil := false
	var back := false                ## it flies behind everybody
	var t := 0
	var cell: Vector2i
	var at: Vector2                  ## where it is seen
	var shown := false

class Piece:
	var chunk: Art.Chunk
	var mirror := 1.0
	var pos: Vector2
	var last: Vector2
	var vel := Vector2.ZERO
	var rot := 0.0
	var last_rot := 0.0
	var spin := 0.0
	var deep := 0.0
	var last_deep := 0.0
	var deep_v := 0.0
	var low := Vector2.ZERO          ## the point it would stand on, seen from its middle
	var span := Vector2.ZERO         ## how far it reaches to the left and to the right of its middle
	var bleed := 0
	var lain := 0                    ## ticks on the floor
	var stands := 1.0                ## a ring: 1 upright, near 0 flat on the floor,
	var last_stands := 1.0
	var tips := 0                    ## ticks since it began to tip over,
	var rock := 0.0                  ## and which way it rocks while it rattles
	var last_rock := 0.0
	var hops := 0                    ## how often it has bounced; a bow would never stop
	var still := false
	var twitch := 0                  ## so often it still jerks after it has come to rest
	var t := 0

var behind := Node2D.new()           ## the pieces, and half of the liquid: behind everybody who still stands
var litter := Node2D.new()
var stains := Stains.new()
var liquid := Liquid.new()
var drops: Array[Drop] = []          ## everything that flies
var ribbons: Array = []              ## which of them hang together, from the wound outwards
var pieces: Array[Piece] = []
var runs: Array = []                 ## blood on its way down a wall: [point, how far still, speed, width, oil]
var pools: Array = []                ## growing on a floor: [x, depth, row, radius, tick, ticks, oil]
var later: Array = []                ## what has not reached the wall yet: [ticks, point, way, power, oil]
var level: Level
var fx: Fx
var rng := RandomNumberGenerator.new()
var eye := Vector2.ZERO              ## the middle of the picture, in cells
var thud := 0                        ## ticks until the next piece may be heard landing
var softer := 0.0                    ## and how much softer than otherwise, in decibels (lesson.gd)
var _alpha := 1.0


func _init() -> void:
	add_child(stains)
	var ink := ShaderMaterial.new()
	ink.shader = InkSprite.SHADER
	litter.material = ink
	litter.draw.connect(_draw_pieces)
	add_child(liquid)
	add_child(liquid.front)
	behind.add_child(liquid.back)
	behind.add_child(litter)


func clear() -> void:
	drops.clear()
	ribbons.clear()
	pieces.clear()
	runs.clear()
	pools.clear()
	later.clear()
	stains.clear()


## One drop of everything, for the graphics card to get to know; see Main._warm_up.
func warm_up(at: Vector2) -> void:
	for oil: bool in [false, true]:
		var d := _drop(at, Vector2.ZERO, 0.02, oil)
		d.back = oil
		d.t = 134
	# a string of drops is drawn as a ribbon, and that is another program again
	var row := []
	for i in 3:
		var d := _drop(at + Vector2(i * 0.05, 0), Vector2.ZERO, 0.02, false)
		d.t = 134
		d.tied = row[-1] if row else null
		row.append(d)
	ribbons.append(row)
	stains.on_wall(at, 0.1, 0.0)
	stains.washed = 1.0


## Nothing lies about that far behind.
func forget(x: float) -> void:
	pieces = pieces.filter(func(p: Piece) -> bool: return p.pos.x > x)


# ------------------------------------------------------------------ liquid
func _drop(pos: Vector2, vel: Vector2, size: float, oil: bool, deep := 0.0, deep_v := 0.0) -> Drop:
	var d := Drop.new()
	d.pos = pos
	d.last = pos
	d.cell = Vector2i(pos.floor())
	d.vel = vel
	d.size = size
	d.oil = oil
	d.deep = deep
	d.deep_v = deep_v
	d.back = deep_v < 0.0
	if drops.size() < MOST:
		drops.append(d)
	return d


## A ribbon of n drops that shoots out all at once: the first flies fastest, the last hardly leaves the wound. It is thick where it
## comes from and runs out to a point, sometimes with a head on it. bend: how far it curls, in radians.
func ribbon(pos: Vector2, way: float, speed: float, n: int, thick: float, oil: bool, bend := 0.0, front := 0.36, carry := Vector2.ZERO) -> void:
	var deep_v := rng.randf_range(0.004, 0.036) if rng.randf() < front else -rng.randf_range(0.004, 0.030)
	var wave := rng.randf() * TAU
	var row: Array[Drop] = []
	for i in n:
		var u := (i + rng.randf_range(0.3, 1.0)) / n
		var a := way + bend * u * u + 0.10 * sin(wave + u * 4.4)
		var r := maxf(thick * pow(1.0 - u * 0.90, 1.35) * rng.randf_range(0.50, 1.45), 0.012)
		if i == n - 1 and rng.randf() < 0.4:
			r = thick * rng.randf_range(0.25, 0.42)
		var d := _drop(pos, Vector2.from_angle(a) * speed * (0.03 + 0.97 * u) + carry, r, oil, 0.0, deep_v * u)
		d.back = deep_v < 0.0
		d.drag = 0.86
		d.hold = rng.randf_range(3.5, 11.0)
		if not row.is_empty():
			d.tied = row[-1]
		row.append(d)
	if drops.size() < MOST:
		ribbons.append(row)


## Single drops, few big ones and many small ones.
func spray(pos: Vector2, way: float, spread: float, n: int, speed: float, size: float, oil: bool, bend := 0.0, carry := Vector2.ZERO) -> void:
	for i in n:
		var big := pow(rng.randf(), 4.5)
		var far := rng.randf()
		var a := way + rng.randfn(0.0, spread) + bend * far
		var d := _drop(pos + Vector2(rng.randf_range(-0.10, 0.10), rng.randf_range(-0.16, 0.16)), Vector2.from_angle(a) * speed * (0.30 + 0.90 * far) + carry,
			size * (0.16 + 1.05 * big), oil, 0.0, rng.randf_range(-0.040, 0.030))
		d.drag = lerpf(0.88, 0.95, big)


## Where it flies when a blade goes this way: with it, but never straight into the floor.
func _out(way: float) -> float:
	var v := Vector2.from_angle(way)
	return Vector2(v.x if absf(v.x) > 0.25 else 0.25 * (signf(v.x) if v.x != 0.0 else 1.0), v.y - 0.12 if v.y < 0.0 else v.y * 0.2 - 0.12).angle()


## A blade goes in. blade: the angle it travels. power: 1 for a light blow, 1.6 for a heavy one.
func cut(at: Vector2, blade: float, power: float, oil: bool) -> void:
	var way := _out(blade)
	var out := Vector2.from_angle(way)
	var k := sqrt(power)
	var bend := rng.randf_range(0.45, 1.1) * (-1.0 if out.x > 0.0 else 1.0) * (1.0 if rng.randf() < 0.75 else -1.0)
	var n := 3 + int(power * 1.5)
	for i in n:                                              # a sheet that opens into fingers
		var u := (i + 0.5) / n - 0.5
		ribbon(at, way + u * 0.95 - bend * 0.3 + rng.randf_range(-0.08, 0.08), rng.randf_range(0.28, 0.46) * k * (1.1 - absf(u)), 9,
			rng.randf_range(0.060, 0.100) * k, oil, bend * rng.randf_range(0.7, 1.1))
	for i in 3 + int(power * 2.0):                           # threads
		ribbon(at, way + rng.randfn(0.0, 0.55) - bend * 0.3, rng.randf_range(0.30, 0.62) * k, 6, rng.randf_range(0.022, 0.042), oil, bend * rng.randf_range(0.6, 1.4))
	ribbon(at, way + PI + rng.randf_range(-0.8, 0.8), 0.22, 6, 0.045, oil)         # a little comes back at whoever holds the blade
	spray(at, way - bend * 0.4, 0.42, int(20.0 * power), 0.62 * k, 0.044, oil, bend)
	later.append([5, at + out * 0.55, blade, power * 0.62, oil])


## A saw is in it: the chain throws it back over whoever holds the blade, a little comes out on the other side, and it adds up.
## side: which way she faces. mess: 1 for the first bite, more the longer it goes on.
func sawn(at: Vector2, side: float, mess: float, oil: bool) -> void:
	var k := sqrt(mess)
	for i in 1 + int(mess * 1.4):                            # a fan, up and back
		var a := Vector2(-side * rng.randf_range(0.15, 1.1), -1.0).angle()
		ribbon(at, a, rng.randf_range(0.26, 0.46) * k, 8, rng.randf_range(0.040, 0.075) * k, oil, side * rng.randf_range(-0.7, 0.3))
	ribbon(at, Vector2(side, -rng.randf_range(0.0, 0.9)).angle(), rng.randf_range(0.20, 0.36) * k, 7, rng.randf_range(0.035, 0.060) * k, oil, side * rng.randf_range(0.2, 0.8))
	spray(at, Vector2(-side * 0.55, -1.0).angle(), 0.48, 4 + int(5.0 * mess), 0.44 * k, 0.040, oil, 0.0)
	if rng.randf() < 0.24 * mess:
		later.append([5, at + Vector2(-side * rng.randf_range(0.0, 0.9), -rng.randf_range(0.2, 1.3)), Vector2(-side, -1.2).angle(), 0.34 * mess, oil])
	if rng.randf() < 0.16 * mess:
		pool(at.x + rng.randf_range(-0.7, 0.7), rng.randf_range(-1.2, 1.2), level.floor_below(at.x, at.y), rng.randf_range(0.20, 0.42) * k, oil, 90)


## Out of an open wound.
## A small shot goes in: a thin jet the way it flew, a little mist, and now and then a spot on the wall behind.
func prick(at: Vector2, way: float, oil: bool) -> void:
	var out := _out(way)
	for i in 2:
		ribbon(at, out + rng.randf_range(-0.34, 0.34), rng.randf_range(0.34, 0.62), 7, rng.randf_range(0.040, 0.074), oil, rng.randf_range(-0.6, 0.6))
	spray(at, out, 0.40, 9, 0.58, 0.044, oil)
	if rng.randf() < 0.25:
		later.append([4, at + Vector2.from_angle(out) * 0.5, way, 0.24, oil])


func drip(at: Vector2, oil: bool) -> void:
	_drop(at, Vector2(rng.randf_range(-0.02, 0.02), 0.0), rng.randf_range(0.022, 0.046), oil, rng.randf_range(0.0, 0.5))


## Blood reaches the wall behind: a blot, fingers that end in drops, a spray around it, and what runs down.
func _spatter(p: Vector2, way: float, power: float, oil: bool) -> void:
	var out := Vector2.from_angle(way)
	for k in 3:
		stains.on_wall(p + Vector2(rng.randf_range(-0.16, 0.16), rng.randf_range(-0.12, 0.12)) * power, rng.randf_range(0.08, 0.17) * power, 0.8, oil, rng.randf_range(1.0, 1.7), way + rng.randf_range(-0.5, 0.5))
	stains.on_wall(p + out * 0.45 * power, 0.50 * power, 0.27, oil, 1.8, way)
	stains.on_wall(p + out * 1.1 * power, 0.42 * power, 0.13, oil, 2.0, way)
	for k in 7 + int(power * 9.0):
		var a := way + rng.randfn(0.0, 0.75)
		var long := (0.20 + 1.5 * pow(rng.randf(), 1.6)) * power
		var d := Vector2.from_angle(a)
		var thick := rng.randf_range(0.010, 0.034) * (0.6 + 0.5 * power)
		stains.on_wall(p + d * long * 0.42, thick, 0.85, oil, long * 0.38 / thick, a)
		if rng.randf() < 0.6:
			stains.on_wall(p + d * long * rng.randf_range(0.95, 1.25), thick * rng.randf_range(1.0, 2.2), 1.0, oil, rng.randf_range(1.0, 2.0), a)
	for k in 2 + int(power * 2.5):
		_run_down(p + Vector2(rng.randf_range(-0.28, 0.40) * power, rng.randf_range(-0.05, 0.12)), rng.randf_range(0.4, 1.9) * minf(power, 1.5), oil)


func _run_down(p: Vector2, long: float, oil: bool) -> void:
	if runs.size() < 50:
		runs.append([p, long, rng.randf_range(0.008, 0.030), rng.randf_range(0.022, 0.044), oil])


func pool(x: float, deep: float, row: float, r: float, oil: bool, ticks := 80) -> void:
	if pools.size() < 24:
		pools.append([x, clampf(deep, -2.0, FRONT - 0.1), row, r * (1.35 if level.wet(Vector2(x, row)) else 1.0), 0, ticks, oil])


func _land(d: Drop, row: float) -> void:
	d.gone = true
	var x := d.pos.x
	var r := d.size * (1.5 + 2.2 * minf(d.vel.length(), 0.3))
	stains.on_floor(x, d.deep, row, r, 0.9, d.oil, 1.0 + absf(d.vel.x) * 5.0)
	if d.size > 0.040 and d.vel.y > 0.12:                    # a big one bursts into small ones
		for i in 2:
			_drop(Vector2(x, row - 0.03), Vector2(rng.randf_range(-0.06, 0.06) + d.vel.x * 0.3, -rng.randf_range(0.04, 0.09)), d.size * 0.32, d.oil, d.deep, rng.randf_range(-0.01, 0.01))


## A drop comes into another cell of the level: is there a floor, or a wall?
func _enter(d: Drop, to: Vector2i) -> void:
	if to.y > d.cell.y and d.vel.y > 0.0:
		for row in range(d.cell.y + 1, to.y + 1):
			if level.solid(to.x, row) or level.one_way(to.x, row):
				d.pos.y = row
				_land(d, row)
				return
	if level.solid(to.x, to.y):
		if level.solid(d.cell.x, to.y):                      # a ceiling, or it began inside of something
			d.gone = true
			return
		d.pos.x = d.last.x                                   # the side of a wall: it slides down there
		d.vel = Vector2(d.vel.x * -0.06, d.vel.y * 0.4)
		d.size *= 0.9
		return
	d.cell = to


## Runs on while the world stands still for a blow.
func tick() -> void:
	thud = maxi(thud - 1, 0)
	var over := false
	for d in drops:
		d.t += 1
		d.last = d.pos
		d.vel = Vector2(d.vel.x, d.vel.y + WEIGHT) * d.drag
		d.drag += (0.986 - d.drag) * 0.10                    # it bursts out, and then hangs in the air
		d.pos += d.vel
		if d.t > 12:                                         # it comes apart into ever smaller drops
			d.size *= 0.94 if d.size > 0.065 and d.tied == null else 0.985
			d.gone = d.t > 140
		if d.deep_v != 0.0:
			d.deep = minf(d.deep + d.deep_v, FRONT)
		var cell := Vector2i(d.pos.floor())
		if level.slants.has(cell.x):
			var f := level.meets(d.last, d.pos)
			if f < INF:
				d.pos.y = f
				_land(d, f)
				over = true
				continue
		if cell != d.cell:
			_enter(d, cell)
		over = over or d.gone
	for row: Array in ribbons:
		for d: Drop in row:
			var to := d.tied
			if to == null:
				continue
			if d.t > 9:
				d.hold *= 0.90
			var far := (d.size + to.size) * d.hold
			if d.gone or to.gone or d.pos.distance_squared_to(to.pos) > far * far:
				if not d.gone and not to.gone:               # where it tears, both ends draw together into a bead
					d.size *= 1.25
					to.size *= 1.25
				d.tied = null
	if over:
		drops = drops.filter(func(d: Drop) -> bool: return not d.gone)
	if not ribbons.is_empty() and Engine.get_physics_frames() % 4 == 0:
		ribbons = ribbons.filter(func(row: Array) -> bool: return row.any(func(d: Drop) -> bool: return d.tied != null))
	for l: Array in later:
		l[0] -= 1
		if l[0] == 0:
			_spatter(l[1], l[2], l[3], l[4])
	later = later.filter(func(l: Array) -> bool: return l[0] > 0)
	for r: Array in runs:
		var v: float = r[2] * (0.35 + 1.3 * rng.randf())
		r[0] += Vector2(rng.randf_range(-0.004, 0.004), v)
		r[1] -= v
		stains.on_wall(r[0], r[3] * (1.5 if r[1] <= 0.0 else 1.0), 0.75 if r[1] <= 0.0 else clampf(v / r[3] * 1.1, 0.10, 0.6), r[4])
	runs = runs.filter(func(r: Array) -> bool: return r[1] > 0.0)
	for q: Array in pools:
		q[4] += 1
		if q[4] % 2:
			var now: float = q[3] * (1.0 - pow(1.0 - float(q[4]) / q[5], 2.2))
			var a := rng.randf() * TAU
			var o := Vector2.from_angle(a) * now * rng.randf_range(0.15, 0.75)
			var x: float = q[0] + o.x * 1.15
			var y := level.path(Vector2(q[0], q[2]), x, absf(o.x) * 1.2 + 0.1)
			if y < INF:                                      # it does not hang over an edge
				stains.on_floor(x, q[1] + o.y, y, now * 0.36 + 0.03, 0.30, q[6])
	pools = pools.filter(func(q: Array) -> bool: return q[4] < q[5])


# ------------------------------------------------------------------ pieces
## Somebody falls apart. side: the way the blow went, through: where it went through, blade: its angle.
func burst(m: Mob, side: float, through: Vector2, blade: float, power := 1.0) -> void:
	var way := _out(blade)
	var f := m.sprite.frame()
	var mirror := -1.0 if m.sprite.flip else 1.0
	var feet := m.pos + m.sprite.position / C
	var tip := m.sprite.rotation
	var out := Vector2.from_angle(way)
	var order := 0
	var hoops := 0
	var list: Array = Art.chunks.get(m.kind, [])
	for c: Art.Chunk in list:
		var p := Piece.new()
		p.chunk = c
		p.mirror = mirror
		if c.on.x >= 0 and f.joints.size() > maxi(c.on.x, c.on.y):
			var a := f.joints[c.on.x]
			var turn := (f.joints[c.on.y] - a).angle() - c.way
			var mid := a - c.from.rotated(turn)
			p.pos = feet + Vector2(mid.x * mirror, mid.y).rotated(tip)
			p.rot = turn * mirror + tip
		else:
			p.pos = feet + Vector2(c.at.x * mirror, c.at.y).rotated(tip)
			p.rot = tip
		while level.solid(floori(p.pos.x), floori(p.pos.y)) and absf(p.pos.x - m.pos.x) > 0.1:
			p.pos.x = lerpf(p.pos.x, m.pos.x, 0.34)
		if level.solid(floori(p.pos.x), floori(p.pos.y)):
			p.pos.y = floorf(p.pos.y) - 0.15
		if level.inside(p.pos):                              # in the steps
			var on := level.slant(p.pos.x, p.pos.y - 1.0, p.pos.y)
			if on < INF:
				p.pos.y = on - 0.1
		p.last = p.pos
		p.last_rot = p.rot
		_foot(p)
		# what is above the cut goes with the blade, what is below it mostly just falls
		var d := p.pos - through
		var over := clampf(0.55 - d.y * 0.9, 0.0, 1.0)
		var light := lerpf(1.18, 0.66, clampf(c.area / 0.8, 0.0, 1.0))
		p.vel = out * rng.randf_range(0.05, 0.19) * (0.35 + 0.65 * over) + d.limit_length(1.0) * rng.randf_range(0.02, 0.10)
		p.vel += Vector2(side * rng.randf_range(0.0, 0.05), -rng.randf_range(0.07, 0.13) - 0.13 * over * rng.randf())
		p.vel = p.vel * light * lerpf(1.0, power, 0.5) + m.bump * 0.4
		p.spin = side * rng.randf_range(0.03, 0.17) * light * (1.0 if rng.randf() < 0.8 else -0.7)
		p.deep_v = (lerpf(-0.45, 0.85, float(order) / maxf(list.size() - 1.0, 1.0)) + rng.randf_range(-0.2, 0.2)) / 32.0
		p.bleed = 0 if c.bleeds.is_empty() else rng.randi_range(45, 80)
		if c.hoop:                                           # two rings roll out of it, each its own way
			hoops += 1
			var to := side if hoops % 2 == 1 else -side
			p.vel = Vector2(to * rng.randf_range(0.14, 0.18) + side * 0.015, -rng.randf_range(0.11, 0.19))
			p.spin = p.vel.x / c.ball
			p.deep_v = (0.10 if hoops % 2 == 1 else -0.35) / 32.0
		pieces.append(p)
		order += 1
	while pieces.size() > MOST_PIECES:
		pieces.pop_front()
	var oil := m.machine
	var big := clampf(m.half * 1.2 + m.tall * 0.28, 0.75, 1.55)
	var turn := -1.0 if side > 0.0 else 1.0
	for i in 7:                                               # a sheet that follows the blade and opens into fingers
		var u := (i + rng.randf_range(0.2, 0.8)) / 7.0 - 0.5
		ribbon(through, way + turn * 0.25 + u * 1.7, rng.randf_range(0.40, 0.62) * (1.15 - absf(u)) * big, 11, rng.randf_range(0.13, 0.24) * big, oil, turn * rng.randf_range(0.1, 0.8), 0.25)
	for i in 6:                                               # broad ribbons to every other side
		var a := way + PI + (i - 2.5) * 0.72 + rng.randf_range(-0.3, 0.3)
		ribbon(through, a, rng.randf_range(0.15, 0.36) * big, 8, rng.randf_range(0.09, 0.18) * big, oil, rng.randf_range(-0.6, 0.6), 0.25)
	for i in 12:                                              # threads between them
		var a := rng.randf() * TAU
		ribbon(through, a, (0.48 + 0.26 * cos(a - way)) * rng.randf_range(0.6, 1.3) * big, 6, rng.randf_range(0.024, 0.055), oil, turn * rng.randf_range(-0.4, 1.2))
	for i in 4:                                               # fountains
		ribbon(through + Vector2(rng.randf_range(-0.2, 0.2), -0.1), -PI * 0.5 + side * rng.randf_range(-0.25, 0.75), rng.randf_range(0.55, 0.95) * big, 9, rng.randf_range(0.05, 0.085), oil, side * rng.randf_range(0.0, 0.7), 0.15)
	spray(through, way, 0.85, int(100 * big), 0.90, 0.056, oil)
	later.append([4, through + out * 0.7, blade, 1.35 * big, oil])
	later.append([9, through + Vector2(-side * 0.7, -0.5), way + rng.randf_range(-1.2, 1.2), 0.8 * big, oil])
	var floor_ := level.floor_below(m.pos.x, m.pos.y - 0.3)
	if floor_ - m.pos.y < 2.5:
		pool(m.pos.x + side * 0.35, 0.25, floor_, 0.95 * big, oil, 130)


## A wheel that stands does not fit under a low edge.
func _too_high(p: Piece, x: int) -> bool:
	var top := floori(p.pos.y - p.chunk.ball * p.stands * 0.9)
	return level.solid(x, top) and not level.solid(floori(p.pos.x), top)


## The lowest point of its outline and how wide it is, the way it is turned now.
func _foot(p: Piece) -> void:
	if p.chunk.ball > 0.0:
		p.low = Vector2(0, p.chunk.ball * p.stands)
		p.span = Vector2(-p.chunk.ball, p.chunk.ball)
		return
	var co := cos(p.rot)
	var si := sin(p.rot)
	var best := Vector2(0, -9)
	p.span = Vector2(9, -9)
	for h in p.chunk.hull:
		var x := h.x * p.mirror * co - h.y * si
		var y := h.x * p.mirror * si + h.y * co
		if y > best.y:
			best = Vector2(x, y)
		p.span = Vector2(minf(p.span.x, x), maxf(p.span.y, x))
	p.low = best


## The floor under it. Boards only count once the whole of it is above them.
func _ground(x: float, y: float, foot: float) -> float:
	var f := level.floor_below(x, y)
	while f < foot - 0.03 and level.one_way(floori(x), roundi(f)):
		f = level.floor_below(x, f + 1.0)
	return f


## Pieces belong to the bodies: they stand still when time does.
func body_tick() -> void:
	for p in pieces:
		p.last = p.pos
		p.last_rot = p.rot
		p.last_deep = p.deep
		p.last_stands = p.stands
		p.last_rock = p.rock
		p.t += 1
		if p.bleed > 0:
			_bleed(p)
		if p.still and p.twitch > 0 and rng.randf() < 0.07:
			_jerk(p)
		if not p.still:
			_fly(p)


func _fly(p: Piece) -> void:
	var foot := p.pos.y + p.low.y
	var mid := p.pos.y
	p.vel.y += WEIGHT
	p.vel *= 0.991
	p.deep = clampf(p.deep + p.deep_v, -1.0, FRONT - 0.35)
	var reach := p.span.y if p.vel.x > 0.0 else p.span.x
	var to := floori(p.pos.x + p.vel.x + reach)
	if level.blocks(to, floori(p.pos.y), signi(int(signf(p.vel.x)))) or (p.chunk.hoop and _too_high(p, to)):
		p.vel.x *= -0.35
		p.spin *= -0.5
	else:
		p.pos.x += p.vel.x
	if p.vel.y < 0.0 and level.solid(floori(p.pos.x), floori(p.pos.y + p.vel.y - 0.12)):
		p.vel.y *= -0.3
	p.pos.y += p.vel.y
	p.rot += p.spin
	_foot(p)
	var row := floori(p.pos.y)
	for side: int in [-1, 1]:                                 # one that turns beside a wall is pushed off it
		var edge := p.pos.x + (p.span.x if side < 0 else p.span.y)
		if level.blocks(floori(edge), row, side) and not level.blocks(floori(p.pos.x), row, side):
			p.pos.x -= clampf(edge - floorf(edge) - (1.0 if side < 0 else 0.0), -0.08, 0.08)
	var g := minf(_ground(p.pos.x, mid, foot), level.meets(p.last, p.pos + Vector2(0, p.low.y)))
	var tilt := level.steep(Vector2(p.pos.x, g))
	if p.pos.y + p.low.y < g - 0.001:
		return
	var hard := p.vel.y
	p.pos.y = g - p.low.y
	if p.lain == 0:
		_first_touch(p, g, hard)
	p.lain += 1
	if tilt != 0.0:                                           # down the stairs it goes
		p.vel.x += tilt * (0.011 if p.chunk.ball > 0.0 else 0.003)
	if hard > 0.075 and p.hops < 5:
		p.hops += 1
		p.vel = Vector2(p.vel.x * (0.84 if p.chunk.hoop else 0.62), -hard * 0.33)
		p.spin = clampf(lerpf(p.spin, p.vel.x / maxf(p.low.y, 0.12), 0.4) - p.low.x * hard * 4.5, -0.34, 0.34)
		p.deep_v *= 0.5
		if hard > 0.14 and p.bleed > 0:
			spray(Vector2(p.pos.x, g - 0.04), -PI * 0.5, 0.9, 4, 0.12, 0.034, not _flesh(p))
			stains.on_floor(p.pos.x, p.deep, g, 0.16, 0.8, not _flesh(p), 1.4)
		return
	p.vel.y = 0.0
	p.deep_v = 0.0
	if p.chunk.hoop and tilt == 0.0 and (p.tips > 0 or absf(p.vel.x) < 0.050 or p.lain > 220):
		_tips_over(p, g)
		return
	if p.chunk.ball > 0.0:
		p.vel.x *= 0.970 if p.chunk.hoop else 0.982
		p.spin = p.vel.x / p.chunk.ball
		if absf(p.vel.x) < 0.003 and tilt == 0.0:
			p.still = true
		return
	p.vel.x *= 0.80
	var best := 9.0                                           # it topples over to the nearest way it can lie
	for r in p.chunk.rest:
		var off := wrapf(r.x * p.mirror - p.rot, -PI, PI)
		if absf(off) < absf(best):
			best = off
	p.spin = (p.spin + clampf(best * 0.07, -0.035, 0.035)) * 0.84
	if (absf(best) < 0.02 and absf(p.spin) < 0.012 and absf(p.vel.x) < 0.004) or p.lain > 150:
		p.rot += best
		_foot(p)
		p.pos.y = g - p.low.y
		p.still = true


## A ring that has rolled out: it leans, goes over faster and faster, and rattles on its rim until it lies there.
func _tips_over(p: Piece, g: float) -> void:
	p.tips += 1
	p.vel.x *= 0.955
	p.spin = p.vel.x / p.chunk.ball
	if p.tips <= TIPS:
		p.stands = maxf(cos(PI * 0.5 * pow(float(p.tips) / TIPS, 2.3)), LIES)
		p.rock = 0.10 * sin(p.tips * 0.30) * (1.0 - float(p.tips) / TIPS)
		if p.tips == TIPS:                                   # flat on the floor, and up again
			Sfx.play("clank", -7.0 + softer, 0.92)
			fx.kick_up(Vector2(p.pos.x - 0.5, g), -1.0, 0.4)
			fx.kick_up(Vector2(p.pos.x + 0.5, g), 1.0, 0.4)
			if level.wet(Vector2(p.pos.x, g)):
				fx.splash(Vector2(p.pos.x, g), 0.7)
	else:
		var k := p.tips - TIPS
		var turn := 0.34 * k + 0.0062 * k * k                    # faster and faster, less and less
		var high := 0.30 * exp(-k / 15.0)
		p.stands = LIES + high * absf(sin(turn))
		p.rock = 0.55 * high * cos(turn)
		if floori(turn / PI) != floori((turn - 0.34 - 0.0124 * k) / PI):
			Sfx.play("clank", -13.0 - k * 0.24 + softer, 1.05 + k * 0.012)
		if k >= RATTLES:
			p.stands = LIES
			p.rock = 0.0
			p.still = true
	p.low = Vector2(0, p.chunk.ball * p.stands)
	p.pos.y = g - p.low.y


func _flesh(p: Piece) -> bool:
	return not p.chunk.metal


func _first_touch(p: Piece, g: float, hard: float) -> void:
	var spot := Vector2(p.pos.x, g)
	if level.wet(spot) and hard > 0.1:
		fx.splash(spot, clampf(0.35 + p.chunk.area, 0.35, 1.0), signf(p.vel.x) * 0.4)
	elif hard > 0.12:
		fx.kick_up(spot, signf(p.vel.x), 0.25 + 0.3 * p.chunk.area)
	if thud == 0 and hard > 0.06:
		thud = 3
		Sfx.play("clank" if p.chunk.metal else "thud", -13.0 + 9.0 * clampf(p.chunk.area, 0.0, 1.0) + softer, rng.randf_range(0.85, 1.2) - 0.25 * minf(p.chunk.area, 1.0))
	for w: Array in p.chunk.bleeds:
		var at: Vector2 = p.pos + Vector2(w[0].x * p.mirror, w[0].y).rotated(p.rot)
		pool(at.x, p.deep, g, 0.16 + 0.62 * float(w[2]) * rng.randf_range(0.7, 1.2), p.chunk.metal, 110)


func _bleed(p: Piece) -> void:
	p.bleed -= 1
	if p.still:
		return
	for w: Array in p.chunk.bleeds:
		if rng.randf() < float(w[2]) * 1.9 * minf(p.bleed / 40.0, 1.0):
			var out := Vector2(w[1].x * p.mirror, w[1].y).rotated(p.rot)
			_drop(p.pos + Vector2(w[0].x * p.mirror, w[0].y).rotated(p.rot), p.vel * 0.8 + out.rotated(rng.randf_range(-0.4, 0.4)) * rng.randf_range(0.02, 0.10),
				rng.randf_range(0.020, 0.058), p.chunk.metal, p.deep, rng.randf_range(-0.012, 0.012))
	if p.chunk.metal and not p.chunk.bleeds.is_empty() and rng.randf() < 0.10:
		var w: Array = p.chunk.bleeds[0]
		fx.sparks(p.pos + Vector2(w[0].x * p.mirror, w[0].y).rotated(p.rot), rng.randf_range(-1.0, 1.0), 2, 0.22, Fx.HOT if rng.randf() < 0.6 else Fx.FOAM)


## What still had power in it: a small hop, and it lies again.
func _jerk(p: Piece) -> void:
	p.twitch -= 1
	p.still = false
	p.lain = 1
	p.hops = 3
	p.vel = Vector2(rng.randf_range(-0.012, 0.012), -rng.randf_range(0.035, 0.065))
	p.spin = rng.randf_range(0.05, 0.11) * (1.0 if p.twitch % 2 == 0 else -1.0)
	p.deep_v = 0.0
	if p.twitch % 3 == 0 and not p.chunk.bleeds.is_empty():
		fx.sparks(p.pos, rng.randf_range(-1.0, 1.0), 2, 0.20, Fx.HOT)


## A blow that also catches what lies about.
func stir(area: Rect2, dir: float, power := 1.0) -> void:
	for p in pieces:
		if p.lain > 12 and area.has_point(p.pos):
			p.still = false
			p.lain = 1
			p.hops = 2
			p.vel += Vector2(dir * rng.randf_range(0.06, 0.15), -rng.randf_range(0.08, 0.17)) * lerpf(1.1, 0.5, clampf(p.chunk.area, 0.0, 1.0)) * power
			p.spin = dir * rng.randf_range(0.05, 0.2)
			p.deep_v = rng.randf_range(-0.01, 0.01)


# ------------------------------------------------------------------ drawing
## Something that is not exactly where the hero runs, seen from where the camera is. Where floors lie over each other, what lies on one
## overhead is drawn at the edge of that floor, or it would hang under it.
func seen(p: Vector2, deep: float) -> Vector2:
	var at := eye + (p - eye) * FAR / (FAR - deep)
	if p.y < eye.y and level.folds(p.x):
		at.y = minf(at.y, level.drawn_at(p.x, p.y, eye.y))
	return at


## alpha: how far the bodies are between two ticks. part: the same for what never stands still.
func show_at(alpha: float, part: float, middle: Vector2, tint: Color, stage: SubViewport, world: Node2D) -> void:
	eye = middle
	behind.modulate = tint
	modulate = tint
	litter.queue_redraw()
	stains.follow(middle)
	stains.show_up()
	_alpha = alpha
	liquid.begin()
	for d in drops:
		d.at = (eye + (d.last.lerp(d.pos, part) - eye) * (FAR / (FAR - d.deep))) * C
		d.shown = false
	for row: Array in ribbons:
		var from := 0
		for i in range(1, row.size() + 1):
			if i == row.size() or (row[i] as Drop).tied == null:
				if i - from > 1:
					_show_ribbon(row, from, i)
				from = i
	for d in drops:
		if not d.shown:
			var fast := d.vel.length()
			if d.size > 0.022 and fast > d.size * 0.6:       # a head and a tail
				liquid.drop(d.at, d.size * C, d.vel / fast, minf(fast * 1.5 / d.size, 5.0), d.back, d.oil)
			else:
				liquid.drop(d.at, d.size * C, Vector2.RIGHT, 1.0, d.back, d.oil)
	liquid.done(stage, world)


## Pulled out it gets thin, and a point between every two drops makes it round.
func _show_ribbon(row: Array, from: int, to: int) -> void:
	var at := PackedVector2Array()
	var r := PackedFloat32Array()
	var before := 1.0
	var fine := to - from > 4
	var last: Drop = null
	for i in range(from, to):
		var d: Drop = row[i]
		d.shown = true
		var next := 1.0
		var ahead: Drop = row[i + 1] if i < to - 1 else null
		if ahead:
			next = clampf(sqrt((d.size + ahead.size) * C * 1.3 / maxf(d.at.distance_to(ahead.at), 0.01)), 0.34, 1.0)
		var w := d.size * C * ((before + next) * 0.5 if last and ahead else (next if ahead else before))
		if last and fine:
			var a := (row[maxi(i - 2, from)] as Drop).at
			var e := ahead.at if ahead else d.at
			at.append((last.at + d.at) * 0.5625 - (a + e) * 0.0625)
			r.append((r[-1] + w) * (0.43 + 0.07 * before))
		at.append(d.at)
		r.append(w)
		before = next
		last = d
	liquid.ribbon(at, r, last.back, last.oil)


func _draw_pieces() -> void:
	for p in pieces:
		var at := seen(p.last.lerp(p.pos, _alpha), lerpf(p.last_deep, p.deep, _alpha))
		if absf(at.x - eye.x) > 18.0 or absf(at.y - eye.y) > 11.0:
			continue
		if p.tips > 0:
			_draw_hoop(p, at)
			continue
		litter.draw_set_transform(at * C, lerp_angle(p.last_rot, p.rot, _alpha), Vector2(p.mirror, 1.0))
		litter.draw_texture_rect_region(p.chunk.tex, p.chunk.dst, p.chunk.src)
	litter.draw_set_transform(Vector2.ZERO)


## One that tips over: squashed to the ring one sees from a little above, and the wall of its rim under it.
func _draw_hoop(p: Piece, at: Vector2) -> void:
	var s := lerpf(p.last_stands, p.stands, _alpha)
	var own := Transform2D(lerp_angle(p.last_rot, p.rot, _alpha), Vector2(p.mirror, 1.0), 0.0, Vector2.ZERO)
	var lean := Transform2D(lerpf(p.last_rock, p.rock, _alpha), Vector2(1.0, s), 0.0, Vector2.ZERO)
	var wall := RIM * sqrt(maxf(1.0 - s * s, 0.0)) * C
	var n := ceili(wall / 1.5)
	for i in range(n, -1, -1):
		litter.draw_set_transform_matrix(Transform2D(0.0, at * C + Vector2(0, wall * (float(i) / maxi(n, 1) - 0.5))) * lean * own)
		litter.draw_texture_rect_region(p.chunk.tex, p.chunk.dst, p.chunk.src, Color.WHITE if i == 0 else (Color(0.06, 0.07, 0.10) if i == n else Color(0.55, 0.55, 0.62)))


## Their shadows, on the same sheet as everybody else's.
func shadows(on: CanvasItem) -> void:
	for p in pieces:
		var at := p.last.lerp(p.pos, _alpha)
		if absf(at.x - eye.x) > 18.0 or absf(at.y - eye.y) > 11.0:
			continue
		var f := level.floor_below(at.x, at.y - 0.02)
		var k := clampf(1.0 - (f - at.y - p.low.y) / 3.5, 0.0, 1.0)
		if k <= 0.05 or level.drawn_at(at.x, f, eye.y) < f - 0.02:
			continue
		var spot := seen(Vector2(at.x, f), lerpf(p.last_deep, p.deep, _alpha)) * C
		on.draw_set_transform(spot + Vector2(0, 1), 0.0, Vector2(1.0, 0.15))
		on.draw_circle(Vector2.ZERO, clampf(p.chunk.dst.size.length() * 0.36, 9.0, 60.0) * (0.55 + 0.45 * k), Color(0.055, 0.075, 0.085, 0.50 * k), true, -1.0, true)
	on.draw_set_transform(Vector2.ZERO)
