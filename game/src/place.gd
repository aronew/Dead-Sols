class_name Place
extends Node3D
## One piece of scenery, drawn in flat colour with thin ink: a room, the wall between two rooms, or the far city.
## art/place.sh builds its file. The colours of all hours come from the palette of the area it belongs to.

var looks: Array[ShaderMaterial] = []
var wet := ShaderMaterial.new()
var pals: Array[ImageTexture] = []
var hours: Array = []
var roofs: Array = []                   ## where it stays dry: from x, to x, height, from how deep, to how deep
var hands: ShaderMaterial               ## of its clock, if it has one
var clock_box := [0.0, 0.0, 0.0, 1.0]   ## the clock: its x, how far behind the hero, height, radius
var steps := PackedVector4Array()       ## rings on the wet floor
var step_next := 0
var wheels: Array = []                  ## parts that turn: [node, radians a second]
var walls: ShaderMaterial               ## of everything that stands still
var falls: ShaderMaterial               ## of its falling water, if it has any
var town := true                        ## whether the far city stands behind it
var strip := Vector2(-9, 9)             ## the part of the picture that is its own, 0 left to 1 right


func open(what: String) -> void:
	var dir := "res://art/%s/" % what
	var file := FileAccess.get_file_as_bytes(dir + "place.bin")
	var n := file.decode_u32(4)
	var head: Dictionary = JSON.parse_string(file.slice(12, 12 + n).get_string_from_utf8())
	var pal: Dictionary = Art.read_json("res://art/%s/palette.json" % head.palette)
	hours = pal.hours
	var raw := file.slice(12 + n).decompress(file.decode_u32(8), FileAccess.COMPRESSION_DEFLATE)
	var part := {}
	for p: Array in head.parts:
		part[p[0]] = raw.slice(int(p[1]), int(p[1]) + int(p[2]))
	for h: Dictionary in hours:
		pals.append(_palette(head, pal, h))

	town = bool(head.get("city", true))
	var solid := _look("place.gdshader")
	walls = solid
	if (head.rows as Array).has("fall"):
		falls = solid
		falls.set_shader_parameter("fall", (head.rows as Array).find("fall"))
		falls.set_shader_parameter("fall_stroke", (head.rows as Array).find("fall_shade"))
	_fill(part, "solid", solid)
	_fill(part, "sky", _look("cloud.gdshader"))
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
	for t: Array in head.get("turns", []):
		var hub := Node3D.new()
		hub.position = Vector3(t[0], t[2], -t[1])
		add_child(hub)
		_fill(part, "wheel%d" % wheels.size(), _look("place.gdshader"), hub)
		_ink(part, "wheel%d_ink" % wheels.size(), 0, hub)
		wheels.append([hub, -deg_to_rad(t[3])])
	roofs = head.roofs
	var clock: Variant = head.get("clock")
	if clock:
		clock_box = clock
		hands = _look("hands.gdshader")
		hands.render_priority = 3
		hands.set_shader_parameter("row_ink", head.rows.find("clock_ink"))
		hands.set_shader_parameter("row_red", head.rows.find("stripe"))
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


static func painted(file: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/" + file)
	return m


## A sheet that covers the whole picture.
static func over_all(m: ShaderMaterial, order: int) -> MeshInstance3D:
	var q := MeshInstance3D.new()
	q.mesh = QuadMesh.new()
	m.render_priority = clampi(order, -128, 127)
	q.material_override = m
	q.extra_cull_margin = 16384.0
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return q


func _look(file: String) -> ShaderMaterial:
	var m := painted(file)
	looks.append(m)
	return m


func _fill(part: Dictionary, kind: String, m: ShaderMaterial, hub: Node3D = self) -> void:
	if not part.has(kind + "_pos"):
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	_mesh(a, 0, m, hub)


func _ink(part: Dictionary, kind: String, order: int, hub: Node3D = self) -> void:
	if not part.has(kind + "_pos"):
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	for i in 3:
		a[Mesh.ARRAY_CUSTOM0 + i] = (part["%s_c%d" % [kind, i]] as PackedByteArray).to_float32_array()
	var n: int = a[Mesh.ARRAY_VERTEX].size() / 4
	var idx := PackedInt32Array()
	idx.resize(n * 6)
	for i in n:
		var v := i * 4
		var w := i * 6
		idx[w] = v; idx[w + 1] = v + 1; idx[w + 2] = v + 2
		idx[w + 3] = v + 1; idx[w + 4] = v + 3; idx[w + 5] = v + 2
	a[Mesh.ARRAY_INDEX] = idx
	var rgba := Mesh.ARRAY_CUSTOM_RGBA_FLOAT
	var m := _look("line.gdshader")
	m.render_priority = order
	_mesh(a, (rgba << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT), m, hub)


func _mesh(a: Array, format: int, m: ShaderMaterial, hub: Node3D) -> void:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, format)
	mesh.surface_set_material(0, m)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.extra_cull_margin = 16384.0
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hub.add_child(node)


## One row for every colour of the place: in the light, in shadow, underside, ink. An hour may override any of them.
func _palette(head: Dictionary, pal: Dictionary, hour: Dictionary) -> ImageTexture:
	var rows: Array = head.rows
	var img := Image.create(4, rows.size(), false, Image.FORMAT_RGBA8)
	var mine: Dictionary = hour.get("colours", {})
	for y in rows.size():
		var row: String = rows[y]
		var c: Array = mine.get(row, pal.colours.get(row, head.extra[row][pals.size()] if head.extra.has(row) else ["#ff00ff"]))
		for x in 4:
			var col := Color(c[mini(x, c.size() - 1)] as String)
			if x == 3 and c.size() < 4:
				col = Color("151a17")
			elif x == 2 and c.size() < 3:
				col = col.darkened(0.15)
			if x == 1 and pal.colours.has(row) and _black(Color(pal.colours[row][0] as String)):
				col.a = 0.0                                  # says: solid ink in the stark frames
			img.set_pixel(x, y, col)
	return ImageTexture.create_from_image(img)


func _black(c: Color) -> bool:
	return c.a > 0.5 and c.get_luminance() < 0.28


## The strip of the picture that is its own.
func only(part: Vector2) -> void:
	if part != strip:
		strip = part
		tell("part", part)


func tell(what: String, how: Variant) -> void:
	for m in looks:
		m.set_shader_parameter(what, how)


func show_hours(was: int, now: int) -> void:
	for m in looks:
		m.set_shader_parameter("pal_was", pals[was])
		m.set_shader_parameter("pal_now", pals[now])
		sky_of(m, hours[was], hours[now])


static func sky_of(m: ShaderMaterial, was: Dictionary, now: Dictionary) -> void:
	m.set_shader_parameter("sky_a_was", Color(was.sky[0] as String))
	m.set_shader_parameter("sky_b_was", Color(was.sky[1] as String))
	m.set_shader_parameter("sky_a_now", Color(now.sky[0] as String))
	m.set_shader_parameter("sky_b_now", Color(now.sky[1] as String))


## time: in hours. awake: 1 when the clock can be turned; then its red second hand runs. Until then it is stuck, and twitches.
func set_clock(time: float, awake: float, clock: float) -> void:
	hands.set_shader_parameter("hour", time / 12.0)
	hands.set_shader_parameter("minute", fposmod(time, 1.0))
	var beat := floorf(clock)
	var part := clock - beat
	hands.set_shader_parameter("second", (beat + 1.0 - exp(-12.0 * part) * cos(part * 38.0)) / 60.0 if awake > 0.5 else 0.617 + 0.011 * exp(-7.0 * part) * absf(cos(part * 30.0)))


## A ring on the wet floor, at a point of the place.
func ring(x: float, deep: float, height: float) -> void:
	steps[step_next] = Vector4(x, deep, height, 0.0)
	step_next = (step_next + 1) % steps.size()


## Before every picture. damp: how wet the floors are.
func look(delta: float, clock: float, damp: float) -> void:
	for i in steps.size():
		steps[i].w += delta
	for w: Array in wheels:
		w[0].rotation.z = fposmod(clock * w[1], TAU)
	if falls:
		falls.set_shader_parameter("clock", clock)
	wet.set_shader_parameter("clock", clock)
	wet.set_shader_parameter("steps", steps)
	wet.set_shader_parameter("wet", damp)
