class_name Chain
extends RefCounted
## The blade of the whip sword: fourteen plates on a cable. Close together it is a sword, let out it is a whip. Left alone it hangs, drags
## over the floor and flies after her. In a strike the weapon says where every plate goes (lead), and when it lets go of them they fly on
## from there by themselves.

const C := Art.CELL
const N := 14
const SHUT := 0.092                   ## from one plate to the next as a sword,
const LOOSE := 0.168                  ## and hanging from her hand. Swung, they are up to three times as far apart
const LIFT := 0.075                   ## a plate that lies on the floor: how high its eye is

var level: Level
var far := Node2D.new()               ## what of it is behind her,
var near := Node2D.new()              ## and what is before her
var plate: Texture2D
var last: Texture2D
var spec := {}
var origin := Vector2.ZERO            ## her feet this tick; it is drawn from there
var p := PackedVector2Array()         ## the winch, then the eye of every plate, in cells
var was := PackedVector2Array()
var deep := PackedFloat32Array()      ## below 0: behind her
var gap := SHUT                       ## how far apart the plates are now,
var want := SHUT                      ## and how far they are going to be
var quick := 0.22
var turn := 0.0                       ## the way the closed blade points
var weight := 0.0145                  ## what pulls it down, every tick
var path: Array = []                  ## where its point has been, for the light it leaves: [place, behind or before, tick]
var stays := 8                        ## for so many ticks
var broad := 0.21
var light_side := 1.0                 ## which side of its way is the outer one
var hot := false
var plus := 0                         ## how far it has been worked on (Edge): both sides of every plate have a light of their own then
var lit := {}                         ## the light it leaves right now, if that is not simply the one of how far it has been worked on (Fx.lit)
var clock := 0

var kind := Edge.kind("whip")          ## which look it has (Edge.WEARS)

const SIDES := {          ## the two cutting sides of a plate and of the last one, in pixels of their pictures
	"whip_plate": [[Vector2(12, 11), Vector2(56, 22), Vector2(80, 35), Vector2(86, 42)], [Vector2(13, 75), Vector2(48, 66), Vector2(80, 49), Vector2(86, 43)]],
	"whip_tip": [[Vector2(12, 11), Vector2(41, 18), Vector2(92, 38), Vector2(99, 42)], [Vector2(13, 75), Vector2(52, 63), Vector2(92, 46), Vector2(99, 42)]],
}


func _init() -> void:
	spec = Art.read_json("res://art/arms/arms.json")
	plate = Art.picture("res://art/arms/whip_plate.png")
	last = Art.picture("res://art/arms/whip_tip.png")
	p.resize(N + 1)
	was.resize(N + 1)
	deep.resize(N + 1)
	for n: Node2D in [far, near]:
		n.material = Pen.FLAT
		n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	far.draw.connect(_draw.bind(far, -1.0))
	near.draw.connect(_draw.bind(near, 1.0))


func tip() -> Vector2:
	return p[N]


## How much of a sword it is, 1 to 0.
func shut() -> float:
	return clampf((0.135 - gap) / (0.135 - SHUT), 0.0, 1.0)


## All of it straight out of the winch, without any swing left.
func lay(root: Vector2, way: float) -> void:
	turn = way
	for i in N + 1:
		p[i] = root + Vector2.from_angle(way) * gap * i
		was[i] = p[i]
		deep[i] = 1.0
	path.clear()


## root: the mouth of the winch. way: where the handle points. goal: where the plates are to be, none if nothing leads them,
## hard: how firmly they are led there. sides: for every plate whether it is behind her or before her.
func tick(feet: Vector2, root: Vector2, way: float, goal := PackedVector2Array(), hard := 1.0, sides := PackedFloat32Array()) -> void:
	clock += 1
	origin = feet
	if p[0].distance_to(root) > 5.0:                     # she has been put somewhere else
		lay(root, way)
	gap = move_toward(lerpf(gap, want, quick), want, 0.003)
	turn = lerp_angle(turn, way, 0.62)
	for i in range(1, N + 1):
		var v := ((p[i] - was[i]) * 0.955).limit_length(0.9)
		was[i] = p[i]
		p[i] += v + Vector2(0, weight)
	was[0] = p[0]
	p[0] = root
	if not goal.is_empty():
		for i in range(1, N + 1):
			p[i] = p[i].lerp(goal[i], hard)
	if hard < 1.0 or goal.is_empty():
		_hold_together()
	var s := shut()
	if s > 0.0 and goal.is_empty():                      # the plates slide into each other and stand like one blade
		var d := Vector2.from_angle(turn)
		for i in range(1, N + 1):
			p[i] = p[i].lerp(root + d * (0.045 + gap * (i - 1)), s * s)
	for i in N + 1:
		deep[i] = sides[i] if not sides.is_empty() else 1.0
	while not path.is_empty() and clock - path[0][2] > stays:
		path.pop_front()
	far.queue_redraw()
	near.queue_redraw()


## Every plate as far from the next one as the cable is let out, no sharp kinks, nothing below the floor.
func _hold_together() -> void:
	for _k in 7:
		for i in range(1, N + 1):
			var d := p[i] - p[i - 1]
			var l := maxf(d.length(), 0.001)
			if l > gap:
				var fix := d * ((l - gap) / l)
				if i == 1:
					p[1] -= fix
				else:
					p[i] -= fix * 0.5
					p[i - 1] += fix * 0.5
		for i in range(1, N):
			var d := p[i + 1] - p[i - 1]
			var l := maxf(d.length(), 0.001)
			if l < gap * 1.55:
				var fix := d * ((gap * 1.55 - l) / l) * 0.25
				p[i + 1] += fix
				if i > 1:
					p[i - 1] -= fix
	for i in range(1, N + 1):
		var d := p[i] - p[i - 1]
		if d.length() > gap:
			p[i] = p[i - 1] + d.normalized() * gap
		var y := floor_at(p[i])
		if p[i].y > y:
			p[i].y = y
			was[i].x = lerpf(was[i].x, p[i].x, 0.35)     # it drags


func floor_at(q: Vector2) -> float:
	return level.floor_below(q.x, minf(q.y, origin.y) - 0.6) - LIFT


## The point of the whip has been here, a part of a tick ago.
func seen_at(q: Vector2, side := 1.0) -> void:
	path.append([q, side, clock])


# ------------------------------------------------------------------ drawing
func _draw(on: Node2D, side: float) -> void:
	_light(on, side)
	if plus > 1:
		for i in range(1, N + 1):
			if deep[i] * side > 0.0:
				_burns(on, i)
	var line := PackedVector2Array()
	for i in N + 1:
		var here := deep[i] * side > 0.0
		if here or (i < N and deep[i + 1] * side > 0.0) or (i > 0 and deep[i - 1] * side > 0.0):
			line.append((p[i] - origin) * C)
		elif line.size() > 0:
			_cable(on, line)
			line = PackedVector2Array()
	_cable(on, line)
	for i in range(1, N + 1):
		if deep[i] * side <= 0.0:
			continue
		var name := _lay_out(on, i)
		on.draw_texture(last if i == N else plate, -Vector2(spec[name].grip[0], spec[name].grip[1]), Edge.steel(plus, kind))
		if plus > 0 and (i > N - 3 * plus or kind != Edge.TAIL):
			for s: Array in SIDES[name]:
				on.draw_polyline(_moved(s, name, 0.0), Edge.line(plus, kind), 6.0, true)
	on.draw_set_transform(Vector2.ZERO)


## Everything after this is drawn in pixels of the picture of that plate.
func _lay_out(on: Node2D, i: int) -> String:
	var d := p[mini(i + 1, N)] - p[i - 1]
	if i == N:
		d = (p[N] - p[N - 1]) * 0.7 + d * 0.3
	var name := "whip_tip" if i == N else "whip_plate"
	var k: float = C / spec[name].px
	on.draw_set_transform((p[i] - origin) * C, d.angle(), Vector2(k, -k if d.x < 0.0 else k))      # its shaded edge stays below
	return name


## out: so far off the plate, more towards its point.
func _moved(s: Array, name: String, out: float) -> PackedVector2Array:
	var grip := Vector2(spec[name].grip[0], spec[name].grip[1])
	var pts := PackedVector2Array()
	for j in s.size():
		pts.append((s[j] as Vector2) - grip + Vector2(out * 0.5 * j / 3.0, signf(s[j].y - grip.y) * out * (0.35 + 0.65 * j / 3.0)))
	return pts


## The light that stands off both sides of a plate.
func _burns(on: Node2D, i: int) -> void:
	var halo := Edge.halo(kind)
	if halo.is_empty():
		return
	var name := _lay_out(on, i)
	for s: Array in SIDES[name]:
		var in_ := _moved(s, name, 0.0)
		Pen.band(on, _moved(s, name, 24.0), in_, halo[0])
		Pen.band(on, _moved(s, name, 11.0), in_, halo[1])
	on.draw_set_transform(Vector2.ZERO)


func _cable(on: Node2D, pts: PackedVector2Array) -> void:
	if pts.size() < 2:
		return
	var line := PackedVector2Array()
	var n := pts.size()
	for i in n - 1:
		for k in 4:
			line.append(pts[i].cubic_interpolate(pts[i + 1], pts[maxi(i - 1, 0)], pts[mini(i + 2, n - 1)], k / 4.0))
	line.append(pts[n - 1])
	on.draw_polyline(line, Art.INK, 6.2, true)
	on.draw_polyline(line, Color("4d706b"), 2.6, true)


## What the eye keeps of the point: one long crescent along its way.
func _light(on: Node2D, side: float) -> void:
	var n := path.size()
	if n < 6:
		return
	var line := PackedVector2Array()
	for q: Array in path:
		line.append((q[0] - origin) * C)
	for _k in 4:                                            # her drawings change every few ticks, the light runs on evenly
		var soft := line.duplicate()
		for i in range(1, n - 1):
			var a := maxi(i - 2, 0)
			var b := mini(i + 2, n - 1)
			soft[i] = (line[a] + line[i - 1] * 2.0 + line[i] * 3.0 + line[i + 1] * 2.0 + line[b]) / 9.0
		line = soft
	var age := clampf((clock - path[n - 1][2]) / float(stays), 0.0, 1.0)
	var w := broad * C * (1.0 - age * 0.5)
	var from := int(age * n * 0.8)                          # it runs out from behind
	var i := from
	while i < n:
		if path[i][1] * side <= 0.0:
			i += 1
			continue
		var j := i
		while j < n and path[j][1] * side > 0.0:
			j += 1
		var a := maxi(i - 1, from)                          # one step further on both sides, so that the two halves of a ring meet
		var b := mini(j, n - 1)
		if b - a > 2:
			_crescent(on, line, a, b, from, n - 1, w)
		i = j + 1


## A part of the line, a to b, as thick as it is there in the whole of it.
func _crescent(on: Node2D, line: PackedVector2Array, a: int, b: int, from: int, to: int, w: float) -> void:
	var ink := PackedVector2Array()
	var ink_ := PackedVector2Array()
	var up := PackedVector2Array()
	var low := PackedVector2Array()
	var mid := PackedVector2Array()
	for k in range(a, b + 1):
		var d := (line[mini(k + 1, to)] - line[maxi(k - 1, from)]).normalized()
		var s := Vector2(d.y, -d.x) * light_side             # the light lies on the outer side of the curve
		var u := float(k - from) / maxf(to - from, 1.0)
		var h := w * 0.5 * pow(maxf(sin(PI * pow(u, 1.5)), 0.0), 0.85)
		var rim := minf(1.0, h / 3.0) * 2.1
		ink.append(line[k] + s * (h + rim))
		ink_.append(line[k] - s * (h + rim))
		up.append(line[k] + s * h)
		low.append(line[k] - s * h)
		mid.append(line[k] - s * h * 0.22)
	Pen.band(on, ink, ink_, Fx.INK)
	var air := {} if hot else lit if lit else Edge.air(plus, kind)
	Pen.band(on, up, low, air.get("fill", Fx.FOAM))
	Pen.band(on, mid, low, Fx.HOT if hot else air.get("tone", Fx.PALE))
