class_name Place
extends Node3D
## The scenery: a real place in true perspective, drawn in flat colour with thin ink. art/place.sh builds its file.
## Everything the player does happens on one flat sheet that stands in it, exactly where the hero runs.

const FAR := 16.0                   ## from the camera to that sheet, in cells
## The sheets of rain: how far behind the hero, drawing order, cells between strokes, their length, their width in pixels, how strong
const RAIN := [[34.0, 1, 2.1, 2.5, 1.0, 0.40], [11.0, 2, 1.7, 2.1, 1.1, 0.50], [-0.9, 14, 2.3, 1.7, 1.3, 0.62], [-6.5, 24, 2.6, 1.5, 1.7, 0.70]]

var camera := Camera3D.new()
var ground := 17.0                  ## the row of the room that is height 0 of the place
var looks: Array[ShaderMaterial] = []
var wet := ShaderMaterial.new()
var sheet := ShaderMaterial.new()
var pals: Array[ImageTexture] = []
var hours: Array = []
var rain: Array[ShaderMaterial] = []
var rain_sheets: Array[Node] = []
var hands: ShaderMaterial           ## the station clock, if the place has one
var clock_box := [0.0, 0.0, 0.0, 1.0]   ## its x, how far behind the hero, height, radius
var clock := 0.0
var was := 0
var now := 0
var steps := PackedVector4Array()   ## rings on the wet floor
var step_next := 0
var stark_now := 0
var hush_now := 0.0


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
	_fill(part, "sky", _look("cloud.gdshader"))
	wet = _look("wet.gdshader")
	wet.set_shader_parameter("mirror", Art.picture(dir + "mirror.png"))
	var mb: Array = head.mirror
	wet.set_shader_parameter("mirror_box", Vector4(mb[0], mb[1], mb[2], mb[3]))
	_fill(part, "wet", wet)
	_ink(part, "back", 0)
	sheet = _quad("stage.gdshader", 10)
	_ink(part, "front", 20)
	for r: Array in RAIN:
		var m := _look("rain.gdshader")
		_quad("", r[1], m)
		rain_sheets.append(get_child(get_child_count() - 1))
		m.set_shader_parameter("deep", r[0])
		m.set_shader_parameter("gap", r[2])
		m.set_shader_parameter("stroke", r[3])
		m.set_shader_parameter("bold", r[4])
		var box := PackedVector4Array()
		var deep := PackedVector2Array()
		for k in 8:
			var q: Array = pal.roofs[k] if k < pal.get("roofs", []).size() else [0, 0, 0, 0, 0]
			box.append(Vector4(q[0], q[1], q[2], 1.0 if k < pal.get("roofs", []).size() else 0.0))
			deep.append(Vector2(q[3], q[4]))
		m.set_shader_parameter("roofs", box)
		m.set_shader_parameter("roofs_deep", deep)
		rain.append(m)
	if pal.has("clock"):
		clock_box = pal.clock
		hands = _look("hands.gdshader")
		hands.render_priority = 3
		hands.set_shader_parameter("row_ink", head.rows.find("clock_ink"))
		hands.set_shader_parameter("row_red", head.rows.find("stripe"))
		var q := MeshInstance3D.new()
		var mesh := QuadMesh.new()
		mesh.size = Vector2.ONE * 2.0 * float(pal.clock[3])
		q.mesh = mesh
		q.material_override = hands
		q.position = Vector3(pal.clock[0], pal.clock[2], -float(pal.clock[1]) + 0.03)
		add_child(q)
	for k in 8:
		steps.append(Vector4(0, 0, 0, 9))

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
	var img := Image.create(4, rows.size(), false, Image.FORMAT_RGBA8)
	var mine: Dictionary = hour.get("colours", {})
	for y in rows.size():
		var name: String = rows[y]
		var c: Array = mine.get(name, pal.colours.get(name, head.extra[name][pals.size()] if head.extra.has(name) else ["#ff00ff"]))
		for x in 4:
			var col := Color(c[mini(x, c.size() - 1)] as String)
			if x == 3 and c.size() < 4:
				col = Color("151a17")
			elif x == 2 and c.size() < 3:
				col = col.darkened(0.15)
			if x == 1 and pal.colours.has(name) and _black(Color(pal.colours[name][0] as String)):
				col.a = 0.0                                  # says: solid ink in the stark frames
			img.set_pixel(x, y, col)
	return ImageTexture.create_from_image(img)


func _black(c: Color) -> bool:
	return c.a > 0.5 and c.get_luminance() < 0.28


func jump_to(i: int) -> void:
	show_hours(i, i)


func show_hours(from: int, to: int) -> void:
	was = from % pals.size()
	now = to % pals.size()
	for m in looks:
		m.set_shader_parameter("pal_was", pals[was])
		m.set_shader_parameter("pal_now", pals[now])
		m.set_shader_parameter("sky_a_was", Color(hours[was].sky[0] as String))
		m.set_shader_parameter("sky_b_was", Color(hours[was].sky[1] as String))
		m.set_shader_parameter("sky_a_now", Color(hours[now].sky[0] as String))
		m.set_shader_parameter("sky_b_now", Color(hours[now].sky[1] as String))


## Where the light of the new hour has come to: the middle in cells from the top left of the picture, and how far, in cells.
func spread(centre: Vector2, radius: float) -> void:
	for m in looks:
		m.set_shader_parameter("centre", centre)
		m.set_shader_parameter("radius", radius)


## The picture as light, shade and ink only. how: 0 not at all, 1 yes, 2 as its own negative.
func stark(how: int) -> void:
	if how == stark_now:
		return
	stark_now = how
	var named: Array = hours[now].get("stark", ["#dfe3cf", "#5f8f88", "#0d1615", "#f8eed8"])
	var c: Array = named.map(func(s: String) -> Color: return Color(s))
	var light: Color = c[0]
	var shade: Color = c[1]
	var ink: Color = c[2]
	var sky: Color = c[3]
	var night := ink.darkened(0.3)
	var tones := {"stark_light": light, "stark_shade": shade, "stark_ink": ink, "stark_solid": ink, "stark_sky": sky}
	if how == 2:
		tones = {"stark_light": ink.lerp(shade, 0.20), "stark_shade": ink, "stark_ink": shade.lerp(light, 0.20), "stark_solid": night, "stark_sky": night}
	for m: ShaderMaterial in looks:
		m.set_shader_parameter("stark", minf(how, 1.0))
		for n: String in tones:
			m.set_shader_parameter(n, tones[n])
	_figures("fig_light", sky)
	_figures("fig_shade", shade)
	_figures("fig_ink", ink)
	_figures("fig_red", Color("e0382a") if how == 2 else Color("b3261c"))
	_figures("fig_fill", night if how == 2 else sky)
	_figures("fig_line", sky if how == 2 else ink)
	RenderingServer.global_shader_parameter_set("fig_stark", minf(how, 1.0))


func _figures(what: String, c: Color) -> void:
	RenderingServer.global_shader_parameter_set(what, Vector3(c.r, c.g, c.b))


## How far the place falls back into the dark: 0 to 1.
func hush(k: float) -> void:
	if absf(k - hush_now) < 0.002 and k != 0.0 or k == hush_now:
		return
	hush_now = k
	for m: ShaderMaterial in looks:
		m.set_shader_parameter("hush", k)


## The middle of the clock face: the point of the hero's sheet that covers it, seen from where the camera is now.
func clock_middle() -> Vector2:
	var eye := Vector2(camera.position.x, ground - camera.position.y)
	return eye + (Vector2(clock_box[0], ground - clock_box[2]) - eye) * FAR / (FAR + float(clock_box[1]))


## time: in hours. awake: 1 when the clock can be turned; then its red second hand runs. Until then it is stuck, and twitches.
func set_clock(time: float, awake: float) -> void:
	if hands == null:
		return
	hands.set_shader_parameter("hour", time / 12.0)
	hands.set_shader_parameter("minute", fposmod(time, 1.0))
	var beat := floorf(clock)
	var part := clock - beat
	hands.set_shader_parameter("second", (beat + 1.0 - exp(-12.0 * part) * cos(part * 38.0)) / 60.0 if awake > 0.5 else 0.617 + 0.011 * exp(-7.0 * part) * absf(cos(part * 30.0)))


## A ring on the wet floor, at a point of the room.
func ring(at: Vector2, deep := 0.0) -> void:
	steps[step_next] = Vector4(at.x, deep, ground - at.y, 0.0)
	step_next = (step_next + 1) % steps.size()


## Something from the look of the hour, halfway between the old one and the new one.
func mixed(key: String, fallback: float, k: float) -> float:
	return lerpf(float(hours[was].get(key, fallback)), float(hours[now].get(key, fallback)), k)


## at: the top left corner of the picture, in cells of the room. view: how many cells it shows. k: how far the new hour has come.
func look(at: Vector2, view: Vector2, delta: float, k := 1.0) -> void:
	clock += delta
	camera.position = Vector3(at.x + view.x * 0.5, ground - at.y - view.y * 0.5, FAR)
	camera.fov = rad_to_deg(2.0 * atan(view.y * 0.5 / FAR))
	for m in looks:
		m.set_shader_parameter("view", view)
	for i in steps.size():
		steps[i].w += delta
	wet.set_shader_parameter("clock", clock)
	wet.set_shader_parameter("steps", steps)
	wet.set_shader_parameter("wet", mixed("wet", 1.0, k))
	var falls := mixed("rain", 0.0, k)
	for i in rain.size():
		(rain_sheets[i] as Node3D).visible = falls > 0.01
		rain[i].set_shader_parameter("clock", clock)
		rain[i].set_shader_parameter("amount", falls * RAIN[i][5])
