class_name Place
extends Node3D
## The scenery: a real place in true perspective, drawn in flat colour with thin ink. art/place.sh builds its file.
## Everything the player does happens on one flat sheet that stands in it, exactly where the hero runs.

const FAR := 16.0                   ## from the camera to that sheet, in cells
const KINDS := ["solid", "wet"]

var camera := Camera3D.new()
var ground := 17.0                  ## the row of the room that is height 0 of the place
var looks: Array[ShaderMaterial] = []
var wet := ShaderMaterial.new()
var sheet := ShaderMaterial.new()
var pals: Array[ImageTexture] = []
var hours: Array = []
var clock := 0.0


func open(dir: String) -> void:
	var pal: Dictionary = Art.read_json(dir + "palette.json")
	hours = pal.hours
	var file := FileAccess.get_file_as_bytes(dir + "place.bin")
	var n := file.decode_u32(4)
	var head: Dictionary = JSON.parse_string(file.slice(12, 12 + n).get_string_from_utf8())
	var raw := file.slice(12 + n).decompress(file.decode_u32(8), FileAccess.COMPRESSION_DEFLATE)
	var part := {}
	for p: Array in head.parts:
		part[p[0]] = raw.slice(int(p[1]), int(p[1]) + int(p[2]))
	for h: Dictionary in hours:
		pals.append(_palette(head, pal, h))

	_quad("sky.gdshader", -100, _look("sky.gdshader"))
	var solid := _look("place.gdshader")
	_fill(part, "solid", solid)
	wet = _look("wet.gdshader")
	wet.set_shader_parameter("mirror", Art.picture(dir + "mirror.png"))
	var m: Array = head.mirror
	wet.set_shader_parameter("mirror_box", Vector4(m[0], m[1], m[2], m[3]))
	_fill(part, "wet", wet)
	_ink(part, "back", 0)
	sheet = _quad("stage.gdshader", 10)
	_ink(part, "front", 20)

	camera.projection = Camera3D.PROJECTION_PERSPECTIVE
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	camera.near = 1.0
	camera.far = 1000.0
	add_child(camera)
	jump_to(0)


func _look(file: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/" + file)
	looks.append(m)
	return m


## A sheet that covers the whole picture.
func _quad(file: String, order: int, m: ShaderMaterial = null) -> ShaderMaterial:
	if m == null:
		m = ShaderMaterial.new()
		m.shader = load("res://src/" + file)
	var q := MeshInstance3D.new()
	q.mesh = QuadMesh.new()
	m.render_priority = clampi(order, -128, 127)
	q.material_override = m
	q.extra_cull_margin = 16384.0
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(q)
	return m


func _fill(part: Dictionary, kind: String, m: ShaderMaterial) -> void:
	if not part.has(kind + "_pos"):
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	_mesh(a, 0, m)


func _ink(part: Dictionary, kind: String, order: int) -> void:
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
	_mesh(a, (rgba << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT), m)


func _mesh(a: Array, format: int, m: ShaderMaterial) -> void:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, format)
	mesh.surface_set_material(0, m)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.extra_cull_margin = 16384.0
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## One row for every colour of the place: in the light, in shadow, underside, ink. An hour may override any of them.
func _palette(head: Dictionary, pal: Dictionary, hour: Dictionary) -> ImageTexture:
	var rows: Array = head.rows
	var img := Image.create(4, rows.size(), false, Image.FORMAT_RGB8)
	var mine: Dictionary = hour.get("colours", {})
	for y in rows.size():
		var name: String = rows[y]
		var c: Array = mine.get(name, pal.colours.get(name, head.extra.get(name, ["#ff00ff"])))
		for x in 4:
			var col := Color(c[mini(x, c.size() - 1)] as String)
			if x == 3 and c.size() < 4:
				col = Color("151a17")
			elif x == 2 and c.size() < 3:
				col = col.darkened(0.15)
			img.set_pixel(x, y, col)
	return ImageTexture.create_from_image(img)


func jump_to(i: int) -> void:
	show_hours(i, i)


func show_hours(was: int, now: int) -> void:
	was = was % pals.size()
	now = now % pals.size()
	for m in looks:
		m.set_shader_parameter("pal_was", pals[was])
		m.set_shader_parameter("pal_now", pals[now])
		m.set_shader_parameter("sky_a_was", Color(hours[was].sky[0] as String))
		m.set_shader_parameter("sky_b_was", Color(hours[was].sky[1] as String))
		m.set_shader_parameter("sky_a_now", Color(hours[now].sky[0] as String))
		m.set_shader_parameter("sky_b_now", Color(hours[now].sky[1] as String))


## at: the top left corner of the picture, in cells of the room. view: how many cells it shows.
func look(at: Vector2, view: Vector2, delta: float) -> void:
	clock += delta
	camera.position = Vector3(at.x + view.x * 0.5, ground - at.y - view.y * 0.5, FAR)
	camera.fov = rad_to_deg(2.0 * atan(view.y * 0.5 / FAR))
	for m in looks:
		m.set_shader_parameter("view", view)
	wet.set_shader_parameter("clock", clock)
