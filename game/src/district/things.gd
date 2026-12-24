class_name Things
extends Place
## What moves or changes in a district, in the same plain blocks: lifts, shutters, chests, the train.

const FRONT := Plain.FRONT
const ZERO := Scenery.ZERO

var line_look: ShaderMaterial
var lifts: Array = []                     ## [the lift, its node, the lamp on it]
var shutters: Array = []                  ## [the shutter, its node, the lamp where it stays shut]
var chests: Array = []                    ## [the chest, its node, its lid, what shines in it]
var trains: Array = []                    ## [its node, its door, the sash that shuts it]
var lamps: Array = []


func _init() -> void:
	walls = _look("place.gdshader")
	line_look = _look("line.gdshader")
	for k in 8:
		steps.append(Vector4(0, 0, 0, 9))


func open_colours() -> void:
	Blocks.id("cut")
	var pal := _colours("res://art/plain/palette.bin", Blocks.rows.size() * 4)
	for m in looks:
		m.set_shader_parameter("pal", pal)


func clear() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	lifts.clear()
	shutters.clear()
	chests.clear()
	trains.clear()


## A node with everything that has been collected.
func put(b: Blocks, at: Vector3, hub: Node3D = self) -> Node3D:
	var n := Node3D.new()
	n.position = at
	hub.add_child(n)
	_mesh(b.solid_arrays(), 0, walls, n)
	if b.ink_pos.size() > 0:
		var a := b.ink_arrays()
		a[Mesh.ARRAY_INDEX] = _squares(b.ink_pos.size() / 4)
		var rgba := Mesh.ARRAY_CUSTOM_RGBA_FLOAT
		_mesh(a, (rgba << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT), line_look, n)
	return n


## A platform between two rails. Its top is a hair over the floor it stands on, so it shows there as well.
func add_lift(l: Lift) -> void:
	var b := Blocks.new()
	var wide := float(l.x1 + 1 - l.x0)
	b.box(0.06, -0.30, wide - 0.06, 0.03, -2.6, 1.70, "steel")
	b.front(0.06, -0.10, wide - 0.06, 0.03, 1.73, Blocks.id("cut_lip"))
	b.front(0.06, -0.30, wide - 0.06, -0.10, 1.73, Blocks.id("in_red"))
	b.line(Vector3(0.06, -0.10, 1.74), Vector3(wide - 0.06, -0.10, 1.74), Blocks.NEAR, Blocks.NEAR, Blocks.id("steel", Blocks.INK), 0.8, true)
	b.box(0.10, 0.03, 0.30, 1.15, -2.5, -2.3, "steel_dark", true, 0.8)
	b.box(wide - 0.30, 0.03, wide - 0.10, 1.15, -2.5, -2.3, "steel_dark", true, 0.8)
	b.box(0.10, 1.05, wide - 0.10, 1.20, -2.5, -2.3, "steel_dark", true, 0.8)
	var n := put(b, Vector3(l.x0, ZERO - l.y, 0))
	b = Blocks.new()                                      # the two rails it runs on, behind it
	var top := ZERO - l.top + 4.6
	var foot := ZERO - l.foot
	for x: float in [0.35, wide - 0.60]:
		b.box(x, foot, x + 0.25, top, -3.3, -3.05, "steel_dark", true, 0.8)
	b.box(0.10, top, wide - 0.10, top + 0.35, -3.5, -2.8, "steel_dark", true, 0.8)
	put(b, Vector3(l.x0, 0, 0))
	lifts.append([l, n])


## A roller shutter as thick as the wall. The arrow on it points the way it lets her through; its lamp on the other side burns once it is up.
func add_shutter(s: Shutter) -> void:
	const NEAR := 1.0                                     # it goes up behind the cut front of the wall
	var b := Blocks.new()
	var wide := float(s.x1 + 1 - s.x0)
	var x0 := 0.12
	var x1 := wide - 0.12
	b.box(x0, 0.0, x1, 3.98, Plain.PASS, NEAR, "shutter")
	for i in range(1, 9):
		var y := 0.10 + i * 0.43
		b.line(Vector3(x0, y, NEAR + 0.01), Vector3(x1, y, NEAR + 0.01), Blocks.NEAR, Blocks.NEAR, Blocks.id("shutter", Blocks.UNDER), 0.8, true)
		for x: float in [x0, x1]:
			b.line(Vector3(x, y, Plain.PASS), Vector3(x, y, NEAR), Blocks.LEFT if x == x0 else Blocks.RIGHT, Blocks.UP, Blocks.id("shutter", Blocks.UNDER), 0.7)
	b.box(x0 - 0.04, 0.0, x1 + 0.04, 0.30, Plain.PASS, NEAR + 0.04, "in_red")
	for k in 2:                                           # two chevrons
		var c := Vector3(wide * 0.5 - s.from * (0.42 * (2.0 * k - 1.0) + 0.36), 2.12, NEAR + 0.03)
		for side: float in [-1.0, 1.0]:
			var tip := c
			var end := c + Vector3(s.from * 0.62, side * 0.72, 0)
			var thick := Vector3(s.from * 0.34, 0, 0)
			b.face(tip, end, end + thick, tip + thick, Blocks.NEAR, Blocks.id("cut_lip"), Blocks.TUCK)
	var n := put(b, Vector3(s.x0, ZERO - s.foot, 0))
	b = Blocks.new()
	var at := wide if s.from < 0 else -0.23
	b.box(at, Level.DOOR + 0.28, at + 0.23, Level.DOOR + 0.97, -0.77, -0.23, "neon_b", true, 0.8)
	var lamp := put(b, Vector3(s.x0, ZERO - s.foot, 0))
	lamp.visible = false
	shutters.append([s, n, lamp])


func add_chest(c: Chest) -> void:
	var b := Blocks.new()
	b.box(-0.85, 0.0, 0.85, 0.68, -1.15, -0.10, "chest")
	b.front(-0.60, 0.0, -0.42, 0.68, -0.07, Blocks.id("chest_band"))
	b.front(0.42, 0.0, 0.60, 0.68, -0.07, Blocks.id("chest_band"))
	var n := put(b, Vector3(c.at.x, ZERO - c.at.y, 0))
	b = Blocks.new()                                      # its lid turns round its back edge
	b.box(-0.90, 0.0, 0.90, 0.32, 0.0, 1.10, "chest", true, 1.0)
	b.box(-0.17, -0.16, 0.17, 0.14, 1.06, 1.16, "chest_band", true, 0.8)
	var lid := put(b, Vector3(0, 0.68, -1.18), n)
	b = Blocks.new()
	b.front(-0.80, 0.0, 0.80, 0.55, -0.9, Blocks.id("in_lamp"))
	var shine := put(b, Vector3(0, 0.62, 0), n)
	shine.visible = false
	chests.append([c, n, lid, shine])


## One carriage, cut open like the houses. long: from its open door at x 0 to its end. way: 1 the door is on its left end, -1 on its right.
func add_train(at: Vector2, long: float, way: float) -> Node3D:
	var b := Blocks.new()
	var x0 := 0.0 if way > 0 else -long
	var x1 := long if way > 0 else 0.0
	b.box(x0, -0.42, x1, 0.03, -3.55, 1.66, "car_floor", true)
	b.front(x0, -0.16, x1, 0.03, 1.68, Blocks.id("cut_lip"))
	b.front(x0, -0.42, x1, -0.16, 1.68, Blocks.id("in_red"))
	b.line(Vector3(x0, -0.16, 1.69), Vector3(x1, -0.16, 1.69), Blocks.NEAR, Blocks.NEAR, Blocks.id("cut", Blocks.INK), 0.8, true)
	b.box(x0, 4.0, x1, 5.0, -3.55, 1.55, "car", true)
	b.front(x0, 4.0, x1, 4.24, 1.58, Blocks.id("in_red"))
	b.front(x0, 4.90, x1, 5.0, 1.60, Blocks.id("cut_lip"))
	b.front(x0, 0.0, x1, 4.0, -3.50, Blocks.id("car_wall"))
	b.front(x0, 0.0, x1, 1.15, -3.47, Blocks.id("car_wall", Blocks.SHADE))
	b.line(Vector3(x0, 1.15, -3.46), Vector3(x1, 1.15, -3.46), Blocks.NEAR, Blocks.NEAR, Blocks.id("car_wall", Blocks.INK), 0.6, true)
	var end := x1 if way > 0 else x0                      # the end she cannot go through
	b.box(minf(end, end - way * 0.4), 0.0, maxf(end, end - way * 0.4), 4.0, -3.55, 1.55, "car", true)
	var c := Blocks.id("car_wall", Blocks.INK)
	var x := x0 + 1.4
	while x + 2.0 < x1 - 0.8:                             # windows and seats
		b.front(x, 1.55, x + 1.9, 3.15, -3.45, Blocks.id("pane"))
		for e: Array in [[x, 1.55, x, 3.15], [x + 1.9, 1.55, x + 1.9, 3.15], [x, 3.15, x + 1.9, 3.15], [x, 1.55, x + 1.9, 1.55]]:
			b.line(Vector3(e[0], e[1], -3.44), Vector3(e[2], e[3], -3.44), Blocks.NEAR, Blocks.NEAR, c, 0.9, true)
		b.box(x, 0.45, x + 1.9, 0.62, -3.45, -2.55, "in_red", true, 0.8)
		b.box(x, 0.62, x + 1.9, 1.35, -3.45, -3.25, "in_red", true, 0.8)
		b.box(x + 0.35, 3.78, x + 1.55, 3.99, -1.6, -1.1, "in_lamp", true, 0.8)
		x += 2.7
	var n := put(b, Vector3(at.x, ZERO - at.y, 0))
	b = Blocks.new()                                      # the sash of its door
	b.box(0.05 if way > 0 else -0.35, 0.03, 0.35 if way > 0 else -0.05, 3.99, -3.55, 1.50, "car", true)
	b.box(0.03 if way > 0 else -0.37, 1.7, 0.37 if way > 0 else -0.03, 3.2, -1.2, 1.0, "pane", true, 0.8)
	var sash := put(b, Vector3(0, 0, 0), n)
	sash.position.z = -5.2                                # open: it stands behind the wall
	sash.visible = false
	trains.append([n, sash, long])
	return n


## Before every picture. part: how far from the last tick to this one.
func show_at(part: float) -> void:
	for q: Array in lifts:
		var l: Lift = q[0]
		(q[1] as Node3D).position.y = ZERO - lerpf(l.last, l.y, part)
	for q: Array in shutters:
		var s: Shutter = q[0]
		(q[1] as Node3D).position.y = ZERO - s.foot + 3.85 * smoothstep(0.0, 1.0, lerpf(s.up_last, s.up, part))
		(q[2] as Node3D).visible = s.gone
	for q: Array in chests:
		var c: Chest = q[0]
		var t := clampf((c.t + part) / 9.0, 0.0, 1.0) if c.open else 0.0
		(q[2] as Node3D).rotation.x = -1.85 * (1.0 - pow(1.0 - t, 3.0)) if c.open else 0.0
		(q[3] as Node3D).visible = c.open and c.t > 2 and c.t < 70
		(q[1] as Node3D).position.x = c.at.x + sin(c.t * 1.9) * c.wobble
