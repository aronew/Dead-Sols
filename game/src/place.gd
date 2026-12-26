class_name Place
extends Node3D
## One piece of scenery, drawn in flat colour with thin ink: a room, the wall between two rooms, or the far city.
## art/place.sh builds its file. Its colours come from the picture of the day of the area it belongs to (art/hours.py).

var looks: Array[ShaderMaterial] = []
var wet := ShaderMaterial.new()         ## of its wet floors
var water := ShaderMaterial.new()       ## and of its open water
var pals := {}                          ## the pictures of the colours, by their file. All places share them
var roofs: Array = []                   ## where it stays dry: from x, to x, height, from how deep, to how deep
var hands: ShaderMaterial               ## of its clock, if it has one
var steps := PackedVector4Array()       ## rings on the wet floor
var step_next := 0
var wheels: Array = []                  ## parts that turn: [node, radians a second], or ride: and how far to the right and up, and how long that takes. -1 - n: it belongs to lift n. Two more, rest and start: it goes one way only
var figures: Array[Figure] = []         ## drawings that stand in it: light, and people in paint that walk
var mirrored: Array[Figure] = []        ## the lights among them that its wet floors show, six at most
var glowing := false                    ## whether light stands in its air
var room_lifts: Array[Lift] = []        ## of the room it is shown for (scenery.gd)
var walls: ShaderMaterial               ## of everything that stands still
var falls: ShaderMaterial               ## of its falling water, if it has any
var runs: Array[ShaderMaterial] = []    ## of the water that runs off its edges, and of the rain where it lands
var highest := INF                      ## from here, over its height 0,
var lowest := -INF                      ## to there it reaches
var town := true                        ## whether the far city stands behind it
var strip := Vector2(-9, 9)             ## the part of the picture that is its own, 0 left to 1 right
var between := Vector2(-1e6, 1e6)       ## and from which x to which x of the level it is seen: beyond them it is built into a wall
var pool := INF                         ## how high its open water stands, if it has any
var port_at := Vector2(1e6, 0.0)        ## where a teleporter stands on its floor: x and height in the level

static var area := "station"            ## the area this run is in: everything that was painted in the colours of the station wears its colours

const SEEN := 1                         ## the layer of what the camera sees
const DEEP := 2                         ## and of what open water sees
const BEHIND := -99                     ## drawn right after the sky


func open(what: String) -> void:
	var dir := "res://art/%s/" % what
	var file := FileAccess.get_file_as_bytes(dir + "place.bin")
	var n := file.decode_u32(4)
	var head: Dictionary = JSON.parse_string(file.slice(12, 12 + n).get_string_from_utf8())
	var raw := file.slice(12 + n).decompress(file.decode_u32(8), FileAccess.COMPRESSION_DEFLATE)
	var part := {}
	for p: Array in head.parts:
		part[p[0]] = raw.slice(int(p[1]), int(p[1]) + int(p[2]))
	var whose: String = what if head.own else (area if head.palette == "station" else head.palette)
	var pal := _colours("res://art/%s/palette.bin" % whose, (head.rows as Array).size() * 4)
	town = bool(head.get("city", true))
	var solid := _look("place.gdshader")
	walls = solid
	if (head.rows as Array).has("fall"):
		falls = solid
		falls.set_shader_parameter("fall", (head.rows as Array).find("fall"))
		falls.set_shader_parameter("fall_stroke", (head.rows as Array).find("fall_shade"))
	var far := is_far(what)                             # open water shows these too
	var all := _fill(part, "solid", solid)
	if all:
		var box := all.mesh.get_aabb()
		lowest = box.position.y
		highest = box.end.y
	if far and all:
		all.layers = SEEN | DEEP
	if part.has("sky_pos") and not far:                 # light that lies on walls and hangs in the air, under the ink
		var glow := _look("glow.gdshader")
		glow.render_priority = -1
		_fill(part, "sky", glow)
	elif part.has("sky_pos"):
		var up := _look("cloud.gdshader")
		var moon: Array = head.get("moon", [0, 0, 0])
		up.set_shader_parameter("moon", (head.rows as Array).find("moon"))
		up.set_shader_parameter("streak", (head.rows as Array).find("streak"))
		up.set_shader_parameter("moon_at", Vector4(moon[0], moon[2], moon[1], 0))
		_fill(part, "sky", up).layers = SEEN | DEEP
	if part.has("wet_pos"):
		wet = _look("wet.gdshader")
		wet.set_shader_parameter("mirror", Art.picture(dir + "mirror.png"))
		var mb: Array = head.mirror
		wet.set_shader_parameter("mirror_box", Vector4(mb[0], mb[1], mb[2], mb[3]))
		wet.set_shader_parameter("back", -float(mb[5]))
		wet.set_shader_parameter("drops", float(head.get("drops", 1.0)))
		wet.set_shader_parameter("river", (head.rows as Array).find("water"))
		_fill(part, "wet", wet)
	_ink(part, "back", 0)
	_ink(part, "front", 20)
	_water(part, "runs_back", 4)
	_water(part, "runs_front", 15)
	var order: Dictionary = head.get("order", {})       # with light in the air: the lines and patches of light behind it come before it
	for heap: String in order:
		if heap.begins_with("back"):
			_ink(part, heap, int(order[heap]))
		elif heap.begins_with("sky"):
			var glow := _look("glow.gdshader")
			glow.render_priority = int(order[heap])
			_fill(part, heap, glow)
	for t: Array in head.get("turns", []):
		var hub := Node3D.new()
		hub.position = Vector3(t[0], t[2], -t[1])
		add_child(hub)
		_fill(part, "wheel%d" % wheels.size(), _look("place.gdshader"), hub)
		if part.has("wheel%d_sky_pos" % wheels.size()):     # light in the cabin of a lift
			var glow := _look("glow.gdshader")
			glow.render_priority = -1
			_fill(part, "wheel%d_sky" % wheels.size(), glow, hub)
		_ink(part, "wheel%d_ink" % wheels.size(), int(order.get("wheel%d_ink" % wheels.size(), 0)), hub)
		wheels.append([hub, -deg_to_rad(t[3])] + ([hub.position, Vector3(t[4], t[5], 0), float(t[6])] if t.size() > 4 else []) + t.slice(7))
	if head.has("figures"):
		_drawings(head, part, dir + "glow.png")
	if head.has("pool"):
		_open_water(head, part)
	roofs = head.roofs
	var clock: Variant = head.get("clock")
	if clock:
		hands = _look("hands.gdshader")
		hands.render_priority = 3
		hands.set_shader_parameter("row_ink", head.rows.find("clock_ink"))
		var q := MeshInstance3D.new()
		var mesh := QuadMesh.new()
		mesh.size = Vector2.ONE * 2.0 * float(clock[3])
		q.mesh = mesh
		q.material_override = hands
		q.position = Vector3(clock[0], clock[2], -float(clock[1]) + 0.03)
		q.extra_cull_margin = 16384.0
		add_child(q)
	for k in 8:
		steps.append(Vector4(0, 0, 0, 9))
	for m in looks:
		m.set_shader_parameter("pal", pal)


## The city and the clouds, of the station or of another area ("harbour_city").
static func is_far(what: String) -> bool:
	return what.get_slice("_", what.get_slice_count("_") - 1) in ["city", "clouds"]


static func painted(file: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/" + file)
	return m


## The drawings that stand in it: light one can see through, signs, people.
func _drawings(head: Dictionary, part: Dictionary, glow: String) -> void:
	if part.has("still_pos"):                           # paint that never moves is all one shape, and its lines lie over it
		_still(_heaps(part, ["still"]), _look("paint.gdshader"))
	for n: Variant in head.still:
		var m := _look("holo.gdshader")
		m.render_priority = int(n)
		m.set_shader_parameter("is_light", 0.0)
		m.set_shader_parameter("fades", 0.0)
		_still(_heaps(part, ["still%d" % int(n)]), m)
	var shapes := {}                                    # the same drawing can stand in many spots
	for d: Dictionary in head.figures:
		var name_ := "fig%d_" % int(d.mesh)
		var kinds: Array = ["faces", "over"]
		if d.light:                                     # of a solid in light, how near its faces are comes before the faces: see holo_depth.gdshader
			kinds = ["under", "depth", "faces", "over"] if d.solid else ["over"]
		kinds = kinds.filter(func(k: String) -> bool: return part.has(name_ + ("faces" if k == "depth" else k) + "_pos"))      # not every drawing has thin lines
		if not shapes.has(name_):
			shapes[name_] = _heaps(part, kinds.map(func(k: String) -> String: return name_ + ("faces" if k == "depth" else k)))
		var f := Figure.new(d, shapes[name_])
		for i in kinds.size():
			var m := _look("holo_depth.gdshader" if kinds[i] == "depth" else "paint.gdshader" if kinds[i] == "faces" and not d.light else "holo.gdshader")
			f.paint(i, m, int(d.order) + (i if d.light else 0))
			if d.light and kinds[i] != "depth":
				m.set_shader_parameter("glow", Art.picture(glow))
		add_child(f)
		figures.append(f)
		glowing = glowing or bool(d.light)
	if head.lights and part.has("wet_pos"):
		var box := PackedVector4Array()
		var at := PackedVector4Array()
		for q: Array in head.lights:
			mirrored.append(figures[int(q[0])])
			box.append(Vector4(q[1], q[2], q[3], q[4]))
			at.append(Vector4(q[5], q[6], q[7], q[8]))
		box.resize(6)
		at.resize(6)
		wet.set_shader_parameter("lights", mirrored.size())
		wet.set_shader_parameter("light_box", box)
		wet.set_shader_parameter("light_pic", at)
		wet.set_shader_parameter("glow", Art.picture(glow))
		_mirror_lights()


## Where the lights stand that a wet floor shows, and how much of them is there.
func _mirror_lights() -> void:
	var at := PackedVector4Array()
	var ids := PackedVector4Array()
	for f in mirrored:
		at.append(Vector4(f.position.x, f.position.y, f.position.z, f.scale.y))
		ids.append(Vector4(f.says.ids[0], f.says.ids[1], f.says.ids[2], f.here))
	at.resize(6)
	ids.resize(6)
	wet.set_shader_parameter("light_at", at)
	wet.set_shader_parameter("light_ids", ids)


## Heaps of points and triangles as one shape, each a surface of its own (art/ink/figures.py).
func _heaps(part: Dictionary, names: Array) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	for n: String in names:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = (part[n + "_pos"] as PackedByteArray).to_vector3_array()
		a[Mesh.ARRAY_TEX_UV] = (part[n + "_uv"] as PackedByteArray).to_vector2_array()
		a[Mesh.ARRAY_CUSTOM0] = (part[n + "_c0"] as PackedByteArray).to_float32_array()
		a[Mesh.ARRAY_INDEX] = (part[n + "_idx"] as PackedByteArray).to_int32_array()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return mesh


## Still paint.
func _still(shape: ArrayMesh, m: ShaderMaterial) -> void:
	var node := MeshInstance3D.new()
	node.mesh = shape
	node.material_override = m
	node.extra_cull_margin = 16384.0
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.layers = SEEN | DEEP
	add_child(node)


## A sheet that covers the whole picture.
static func over_all(m: ShaderMaterial, order: int) -> MeshInstance3D:
	var q := MeshInstance3D.new()
	q.mesh = QuadMesh.new()
	m.render_priority = clampi(order, -128, 127)
	q.material_override = m
	q.extra_cull_margin = 16384.0
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return q


## Open water: its surface, and what is seen in it (scenery.gd): this place without its smallest things and without its ink.
func _open_water(head: Dictionary, part: Dictionary) -> void:
	pool = head.pool[2]
	_fill(part, "pool", walls).layers = DEEP
	for w: Array in wheels:
		(w[0].get_child(0) as MeshInstance3D).layers = SEEN | DEEP
	water = _look("water.gdshader")
	water.set_shader_parameter("drops", float(head.get("drops", 1.0)))
	water.set_shader_parameter("river", (head.rows as Array).find("water"))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	var p := PackedVector3Array()
	for q: Vector2 in [Vector2(-float(head.pool[3]), 0), Vector2(0, 4), Vector2(4, 11)]:       # behind the hero, in front of her, and far in front (see tucked() in look.gdshaderinc)
		p.append_array([Vector3(-90, pool, q.x), Vector3(210, pool, q.x), Vector3(-90, pool, q.y), Vector3(210, pool, q.x), Vector3(210, pool, q.y), Vector3(-90, pool, q.y)])
	a[Mesh.ARRAY_VERTEX] = p
	_mesh(a, 0, water, self)


func _look(file: String) -> ShaderMaterial:
	var m := painted(file)
	looks.append(m)
	return m


func _fill(part: Dictionary, kind: String, m: ShaderMaterial, hub: Node3D = self) -> MeshInstance3D:
	if not part.has(kind + "_pos"):
		return null
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	return _mesh(a, 0, m, hub)


func _ink(part: Dictionary, kind: String, order: int, hub: Node3D = self) -> void:
	if not part.has(kind + "_pos"):
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	for i in 3:
		a[Mesh.ARRAY_CUSTOM0 + i] = (part["%s_c%d" % [kind, i]] as PackedByteArray).to_float32_array()
	a[Mesh.ARRAY_INDEX] = _squares(a[Mesh.ARRAY_VERTEX].size() / 4)
	var rgba := Mesh.ARRAY_CUSTOM_RGBA_FLOAT
	var m := _look("line.gdshader")
	m.render_priority = order
	_mesh(a, (rgba << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT), m, hub)


func _water(part: Dictionary, kind: String, order: int) -> void:
	if not part.has(kind + "_pos"):
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	a[Mesh.ARRAY_CUSTOM0] = (part[kind + "_c0"] as PackedByteArray).to_float32_array()
	a[Mesh.ARRAY_INDEX] = _squares(a[Mesh.ARRAY_VERTEX].size() / 4)
	var m := _look("runs.gdshader")
	m.render_priority = order
	runs.append(m)
	_mesh(a, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT, m, self)


## Two triangles for every four points.
func _squares(n: int) -> PackedInt32Array:
	var idx := PackedInt32Array()
	idx.resize(n * 6)
	for i in n:
		var v := i * 4
		var w := i * 6
		idx[w] = v; idx[w + 1] = v + 1; idx[w + 2] = v + 2
		idx[w + 3] = v + 1; idx[w + 4] = v + 3; idx[w + 5] = v + 2
	return idx


func _mesh(a: Array, format: int, m: ShaderMaterial, hub: Node3D) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, format)
	mesh.surface_set_material(0, m)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.extra_cull_margin = 16384.0
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hub.add_child(node)
	return node


func _colours(file: String, rows: int) -> ImageTexture:
	if not pals.has(file):
		var b := FileAccess.get_file_as_bytes(file)
		var size := Vector2i(b.decode_u32(0), b.decode_u32(4))
		if size.y < rows:                               # it may have grown at its end since the place was built
			push_error("%s has %d colours and the place %d: run art/place.sh again" % [file, size.y, rows])
		pals[file] = ImageTexture.create_from_image(Image.create_from_data(size.x, size.y, false, Image.FORMAT_RGBA8, b.slice(8)))
	return pals[file]


## The strip of the picture that is its own, and between which x of the level it is seen.
func only(part: Vector2, ends := Vector2(-1e6, 1e6)) -> void:
	if part != strip:
		strip = part
		tell("part", part)
	if ends != between:
		between = ends
		tell("between", ends)


## A teleporter stands there: what is drawn on the floor under it is not seen (look.gdshaderinc).
func under(at: Vector2) -> void:
	if at != port_at:
		port_at = at
		tell("port_at", at)


## Whether its lines, and its clouds, are drawn before everything one can see through in other places.
func behind(on: bool) -> void:
	for m in looks:
		if m != walls and m.render_priority == (0 if on else BEHIND):      # what one cannot see through need not wait
			m.render_priority = BEHIND if on else 0


## The pictures for everything that mirrors: the characters, and the world as open water sees it.
func mirrors(them: Texture2D, world: Texture2D) -> void:
	for m: ShaderMaterial in [wet, water]:
		m.set_shader_parameter("stage", them)
	water.set_shader_parameter("deep", world)


func tell(what: String, how: Variant) -> void:
	for m in looks:
		m.set_shader_parameter(what, how)


## time: in hours.
func set_clock(time: float) -> void:
	hands.set_shader_parameter("hour", time / 12.0)
	hands.set_shader_parameter("minute", fposmod(time, 1.0))


## A ring on the wet floor, at a point of the place.
func ring(x: float, deep: float, height: float) -> void:
	steps[step_next] = Vector4(x, deep, height, 0.0)
	step_next = (step_next + 1) % steps.size()


## How far something has come that goes one way only: 0 to 1, or -1 while it is gone. way, rest, start: in seconds.
static func on_its_way(clock: float, way: float, rest: float, start: float) -> float:
	var t := fposmod(clock + start, way + rest)
	return t / way if t < way else -1.0


## Before every picture.
func look(delta: float, clock: float) -> void:
	for i in steps.size():
		steps[i].w += delta
	for w: Array in wheels:
		w[0].rotation.z = fposmod(clock * w[1], TAU)
		if w.size() > 2 and w[4] < 0.0:
			var n := int(-w[4]) - 1
			if n < room_lifts.size():        # a hair over the floors and before their edge, so it shows there. For a still it stays where it was built
				w[0].position = w[2] + Vector3(0, room_lifts[n].foot - room_lifts[n].shown + 0.02, 0.01)
		elif w.size() > 5:              # one way, and then it is gone for a while
			var t := on_its_way(clock, w[4], w[5], w[6])
			w[0].visible = t >= 0.0
			w[0].position = w[2] + w[3] * maxf(t, 0.0)
		elif w.size() > 2:              # there, a rest of eight seconds, back, and a rest again
			var t := pingpong(clock, w[4] + 8.0) - 4.0
			w[0].position = w[2] + w[3] * smoothstep(0.0, 1.0, clampf(t / w[4], 0.0, 1.0))
	for f in figures:
		f.look(clock)
	if mirrored.any(func(f: Figure) -> bool: return f.says.has("goes")):
		_mirror_lights()
	if falls:
		falls.set_shader_parameter("clock", clock)
	for m in runs:
		m.set_shader_parameter("clock", clock)
	water.set_shader_parameter("pool", position.y + pool)
	for m: ShaderMaterial in [wet, water]:
		m.set_shader_parameter("clock", clock)
		m.set_shader_parameter("steps", steps)
