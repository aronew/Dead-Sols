class_name Place
extends Node3D
## One piece of scenery, drawn in flat colour with thin ink: a room, the wall between two rooms, or the far city.
## art/place.sh builds its file. Its colours come from the picture of the day of the area it belongs to (art/hours.py).

var looks: Array[ShaderMaterial] = []
var wet := ShaderMaterial.new()         ## of its wet floors
var veiled: ShaderMaterial              ## and of the shadow a cover throws on them, if there is one
var water := ShaderMaterial.new()       ## and of its open water
var pals := {}                          ## the pictures of the colours, by their file. All places share them
var roofs: Array = []                   ## where it stays dry: from x, to x, height, from how deep, to how deep
var hands: ShaderMaterial               ## of its clock, if it has one
var steps := PackedVector4Array()       ## rings on the wet floor
var step_next := 0
var wheels: Array = []                  ## parts that turn: [node, radians a second], or ride: and how far to the right and up, and how long that takes. -1 - n: it belongs to lift n. Two more, rest and start: it goes one way only
var swings: Array = []                  ## and those that hang and sway: [node, how much to the side for one cell of length, seconds, where in its swing it begins, how far it leans just now, how fast that changes]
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
var cover: Array[MeshInstance3D] = []   ## what hides a secret place in it (cover=1 in the kit): faces, lines, shadows,
var covers: Array[ShaderMaterial] = []  ## and their looks
var cover_box := AABB()                 ## how far it reaches
var gone := 0.0                         ## how much of it is away: 0 nothing, 1 all of it
var sky := Vector3.INF                  ## where the one thing stands in its sky that the next place of the area may have as well: the moon, or a globe of light
var globes: Array[Figure] = []          ## and the drawings it is made of, if it is light
var pushed := Vector3(0, 0, 1)          ## how far from there it is drawn, and how many times as large

static var area := "station"            ## the area this run is in: everything that was painted in the colours of the station wears its colours
static var her := Vector2(-1e6, 0)     ## where her feet are, in cells, up is positive: some drawings wait for her (figure.gd)
static var run := 0                    ## how often she has begun: then they wait again
static var lean := 0.0                 ## where what hangs wants to: to the right (above 0) in a train that brakes, to the left while it gathers speed (Ride)
static var cut := {}                   ## the shaders for what can go away, by the file they are made from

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
	var colours := "res://art/%s/palette.bin" % whose
	if whose == area and head.palette == "station" and FileAccess.file_exists("res://art/%s/lent.bin" % area):
		colours = "res://art/%s/lent.bin" % area             # all rows the station has today, in the light of this area (art/area.py): its own picture may have fewer
	var pal := _colours(colours, (head.rows as Array).size() * 4)
	town = bool(head.get("city", true))
	var solid := _look("place.gdshader")
	walls = solid
	if (head.rows as Array).has("fall"):
		falls = solid
		falls.set_shader_parameter("fall", (head.rows as Array).find("fall"))
		falls.set_shader_parameter("fall_stroke", (head.rows as Array).find("fall_shade"))
	var far := is_far(what)                             # open water shows these too
	var calm := float(head.get("calm", 1.0))            # still water shows everything that is there, its lines too
	var both := SEEN | DEEP if head.has("pool") and calm < 1.0 or head.has("mirrored") else SEEN
	var all := _fill(part, "solid", solid)
	if all:
		all.layers = both
	_fill(part, "air_solid", solid)                     # what water does not show
	if all:
		var box := all.mesh.get_aabb()
		lowest = box.position.y
		highest = box.end.y
	if far and all:
		all.layers = SEEN | DEEP
	if part.has("sky_pos") and not far:                 # light that lies on walls and hangs in the air, under the ink
		var glow := _look("glow.gdshader")
		glow.render_priority = -1
		_fill(part, "sky", glow).layers = both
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
		wet.set_shader_parameter("mirror_box", Vector4(mb[0], mb[1], mb[2], mb[2] + float(mb[6]) if mb.size() > 6 else mb[3]))
		wet.set_shader_parameter("back", -float(mb[5]))
		wet.set_shader_parameter("drops", float(head.get("drops", 1.0)))
		wet.set_shader_parameter("soaked", float(head.get("soaked", 0.0)))
		wet.set_shader_parameter("river", (head.rows as Array).find("water"))
		_fill(part, "wet", wet)
	_ink(part, "back", 0, self, both)
	_ink(part, "front", 20, self, both)
	_ink(part, "air_back", 0)
	_ink(part, "air_front", 20)
	_ink(part, "pool_back", 0, self, DEEP)
	_mist(part, "haze", -1, both)                       # soft mist, glows
	_mist(part, "air_haze", -1, SEEN)
	_mist(part, "pool_haze", -1, DEEP)
	for heap: String in ["air_sky", "pool_sky"]:
		if part.has(heap + "_pos"):
			var glow := _look("glow.gdshader")
			glow.render_priority = -1
			_fill(part, heap, glow).layers = DEEP if heap.begins_with("pool") else SEEN
	_water(part, "runs_back", 4)
	_water(part, "runs_front", 15)
	if part.has("cover_solid_pos"):
		_hides(part, head, both)
	var order: Dictionary = head.get("order", {})       # with light in the air: the lines and patches of light behind it come before it
	for heap: String in order:
		if not part.has(heap + "_pos"):
			continue
		var where := DEEP if heap.begins_with("pool_") else SEEN if heap.begins_with("air_") else both
		if heap.contains("haze"):
			_mist(part, heap, int(order[heap]), where)
		elif heap.contains("back"):
			_ink(part, heap, int(order[heap]), self, where)
		elif heap.contains("sky") and not heap.begins_with("wheel"):
			var glow := _look("glow.gdshader")
			glow.render_priority = int(order[heap])
			_fill(part, heap, glow).layers = where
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
		if t.size() == 6:                                   # it hangs there and sways: how much, in how many seconds, where it begins
			swings.append([hub, float(t[3]), float(t[4]), float(t[5]), 0.0, 0.0])
			wheels.append([hub, 0.0])
			continue
		wheels.append([hub, -deg_to_rad(t[3])] + ([hub.position, Vector3(t[4], t[5], 0), float(t[6])] if t.size() > 4 else []) + t.slice(7))
	if head.has("figures"):
		_drawings(head, part, dir + "glow.png")
	_sky(head, part)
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


## Finds the moon of the area in it, or a solid thing of light that stands far away and stays there.
func _sky(head: Dictionary, part: Dictionary) -> void:
	for f in figures:
		if f.says.light and f.says.solid and f.home.z < -40.0 and not f.says.has("goes"):
			globes.append(f)
			sky = globes[0].home
	var moon: int = (head.rows as Array).find(area + "_moon")
	if moon < 0 or globes or not part.has("solid_uv"):
		return
	var rows := (part.solid_uv as PackedByteArray).to_vector2_array()
	var from := rows.find(Vector2(moon * 4, 0))
	if from < 0:
		return
	var at := (part.solid_pos as PackedByteArray).to_vector3_array()
	var box := AABB(at[from], Vector3.ZERO)
	for i in range(from, rows.rfind(Vector2(moon * 4, 0)) + 1):
		box = box.expand(at[i])
	sky = box.get_center()
	tell("moon", moon)
	tell("moon_glow", (head.rows as Array).find(area + "_moon_glow"))


## The same thing, however far from there it was built: then only one of two places shows it (scenery.gd: _one_sky).
func like(p: Place) -> bool:
	return sky != Vector3.INF and p.sky != Vector3.INF and globes.size() == p.globes.size() and absf(sky.z - p.sky.z) < 1.0 \
		and (globes.is_empty() or globes[0].says.ids == p.globes[0].says.ids)


## How large it was built there. All moons are the same one.
func sky_high() -> float:
	return float(globes[0].says.high) if globes else 1.0


## Draws it so far from where it was built (x, y), and so many times as large (z).
func push_sky(by: Vector3) -> void:
	if by == pushed:
		return
	pushed = by
	for f in globes:
		f.position = f.home + Vector3(by.x, by.y, 0)
		f.scale = Vector3.ONE * float(f.says.high) * by.z
	if globes.is_empty():
		tell("moon_by", Vector2(by.x, by.y))
	elif mirrored:
		_mirror_lights()


## The city and the clouds, of the station or of another area ("harbour_city").
static func is_far(what: String) -> bool:
	return what.get_slice("_", what.get_slice_count("_") - 1) in ["city", "clouds"]


## hides: it belongs to a cover. The same shader with one more thing it can do (COVER in look.gdshaderinc), so all the others are spared it.
static func painted(file: String, hides := false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/" + file)
	if hides:
		if not cut.has(file):
			var s := Shader.new()
			s.code = m.shader.code.replace("shader_type spatial;", "shader_type spatial;\n#define COVER")
			cut[file] = s
		m.shader = cut[file]
	return m


## What hides a secret place in it. What is behind it is drawn all the time, so there is nothing to wait for and nothing missing while it goes.
func _hides(part: Dictionary, head: Dictionary, both: int) -> void:
	var from := looks.size()
	cover = [_fill(part, "cover_solid", _look("place.gdshader", true)), _ink(part, "cover_back", 0, self, both, true), _ink(part, "cover_front", 20, self, both, true)]
	cover[0].layers = both
	cover_box = cover[0].mesh.get_aabb()
	if part.has("cover_pool_pos") and float(head.get("calm", 1.0)) >= 1.0:
		cover.append(_fill(part, "cover_pool", looks[from]))
		cover[-1].layers = DEEP
	if part.has("cover_sky_pos"):
		var glow := _look("glow.gdshader", true)
		glow.render_priority = -1
		cover.append(_fill(part, "cover_sky", glow))
		cover[-1].layers = both
	if part.has("cover_wet_pos"):
		veiled = _look("wet.gdshader", true)
		for q: String in ["mirror", "mirror_box", "back", "drops", "soaked", "river"]:
			veiled.set_shader_parameter(q, wet.get_shader_parameter(q))
		cover.append(_fill(part, "cover_wet", veiled))
	cover = cover.filter(func(n: MeshInstance3D) -> bool: return n != null)
	covers = looks.slice(from)
	var loose := PackedInt32Array()
	for i in (head.rows as Array).size():
		if "leaf" in head.rows[i]:
			loose.append(i)
	while loose.size() < 8:
		loose.append(-1)
	for m in covers:
		m.set_shader_parameter("cover_loose", loose)


## Something went through its leaves so many ticks ago, at this point of the level. push: how hard, in cells, to the right or (below 0) to the left. 0: they hang still.
func stir(at: Vector2, push: float, ticks: int) -> void:
	for m in covers:
		m.set_shader_parameter("cover_stir", Vector4(at.x, at.y, push, ticks))


## How much of its cover is away: 0 nothing, 1 all of it. It opens at mouth, x and height in the level, and goes on that way, 1 to the right.
func uncover(part: float, mouth := Vector2.ZERO, way := 1.0) -> void:
	if part == gone:
		return
	gone = part
	mouth -= Vector2(position.x, position.y)
	var far := maxf(absf(cover_box.end.x - mouth.x), absf(cover_box.position.x - mouth.x)) + 0.25 * cover_box.size.y
	for n in cover:
		n.visible = part < 1.0
	for m in covers:
		m.set_shader_parameter("cover_at", Vector4(position.x + mouth.x, position.y + mouth.y, way, far))
		m.set_shader_parameter("cover_gone", part)


## The same for its wet floors and for the shadow of a cover on them.
func _on_floors(what: String, how: Variant) -> void:
	wet.set_shader_parameter(what, how)
	if veiled:
		veiled.set_shader_parameter(what, how)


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
		_on_floors("lights", mirrored.size())
		_on_floors("light_box", box)
		_on_floors("light_pic", at)
		_on_floors("glow", Art.picture(glow))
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
	_on_floors("light_at", at)
	_on_floors("light_ids", ids)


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
	var calm := float(head.get("calm", 1.0))
	var under_it := _fill(part, "pool", walls)
	if under_it:
		under_it.layers = DEEP
	var whose: Array = head.get("turns_only", [])
	for i in wheels.size():
		var only: String = whose[i] if whose else ""
		for k in wheels[i][0].get_child_count():
			if k == 0 or calm < 1.0 or only:
				(wheels[i][0].get_child(k) as MeshInstance3D).layers = DEEP if only == "water" else SEEN if only == "air" else SEEN | DEEP
	water = _look("water.gdshader")
	water.set_shader_parameter("drops", float(head.get("drops", 1.0)))
	water.set_shader_parameter("river", (head.rows as Array).find("water"))
	water.set_shader_parameter("calm", calm)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	var p := PackedVector3Array()
	for q: Vector2 in [Vector2(-float(head.pool[3]), 0), Vector2(0, 4), Vector2(4, 15.6)]:       # behind the hero, in front of her, and almost to the eye, which often stands low over it (see tucked() in look.gdshaderinc)
		p.append_array([Vector3(-90, pool, q.x), Vector3(210, pool, q.x), Vector3(-90, pool, q.y), Vector3(210, pool, q.x), Vector3(210, pool, q.y), Vector3(-90, pool, q.y)])
	a[Mesh.ARRAY_VERTEX] = p
	_mesh(a, 0, water, self)


func _look(file: String, hides := false) -> ShaderMaterial:
	var m := painted(file, hides)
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


func _ink(part: Dictionary, kind: String, order: int, hub: Node3D = self, where := SEEN, hides := false) -> MeshInstance3D:
	if not part.has(kind + "_pos"):
		return null
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	for i in 3:
		a[Mesh.ARRAY_CUSTOM0 + i] = (part["%s_c%d" % [kind, i]] as PackedByteArray).to_float32_array()
	a[Mesh.ARRAY_INDEX] = _squares(a[Mesh.ARRAY_VERTEX].size() / 4)
	var rgba := Mesh.ARRAY_CUSTOM_RGBA_FLOAT
	var m := _look("line.gdshader", hides)
	m.render_priority = order
	var node := _mesh(a, (rgba << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT), m, hub)
	node.layers = where
	return node


## Sheets of mist, glows, clouds (mist.gdshader).
func _mist(part: Dictionary, kind: String, order: int, where: int) -> void:
	if not part.has(kind + "_pos"):
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (part[kind + "_pos"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = (part[kind + "_uv"] as PackedByteArray).to_vector2_array()
	for i in 2:
		a[Mesh.ARRAY_CUSTOM0 + i] = (part["%s_c%d" % [kind, i]] as PackedByteArray).to_float32_array()
	a[Mesh.ARRAY_INDEX] = _squares(a[Mesh.ARRAY_VERTEX].size() / 4)
	var m := _look("mist.gdshader")
	m.render_priority = order
	runs.append(m)                                      # it glides, so it gets the clock
	var rgba := Mesh.ARRAY_CUSTOM_RGBA_FLOAT
	_mesh(a, (rgba << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT), m, self).layers = where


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
	for m: ShaderMaterial in [wet, water, veiled] if veiled else [wet, water]:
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
			if w.size() > 5:                 # it stays where it is: a drum that goes round with the lift, or the rope that hangs from it and gets shorter
				var up := room_lifts[n].foot - room_lifts[n].shown if n < room_lifts.size() else 0.0
				w[0].rotation.z = fposmod(up * w[1], TAU)
				w[0].scale.y = maxf(0.02, 1.0 - up / w[5]) if w[5] > 0.0 else 1.0
			elif n < room_lifts.size():      # a hair over the floors and before their edge, so it shows there. For a still it stays where it was built
				w[0].position = w[2] + Vector3(0, room_lifts[n].foot - room_lifts[n].shown + 0.02, 0.01)
		elif w.size() > 5:              # one way, and then it is gone for a while
			var t := on_its_way(clock, w[4], w[5], w[6])
			w[0].visible = t >= 0.0
			w[0].position = w[2] + w[3] * maxf(t, 0.0)
		elif w.size() > 2:              # there, a rest of eight seconds, back, and a rest again
			var t := pingpong(clock, w[4] + 8.0) - 4.0
			w[0].position = w[2] + w[3] * smoothstep(0.0, 1.0, clampf(t / w[4], 0.0, 1.0))
	for s: Array in swings:              # leaning, not turning: so a whole row of straps can be one shape, whatever hangs next to each other
		var t: float = clock * TAU / s[2] + s[3]
		if lean != 0.0 or absf(s[4]) + absf(s[5]) > 0.0005:      # it goes there like a pendulum, and swings on when nothing pulls at it any more
			for k in ceili(delta * 120.0):
				s[5] += ((lean - s[4]) * 30.0 - s[5] * 3.0) / 120.0
				s[4] += s[5] / 120.0
		(s[0] as Node3D).basis = Basis(Vector3(1, 0, 0), Vector3(s[1] * (0.7 * sin(t) + 0.3 * sin(2.3 * t + 1.0)) - s[4], 1, 0), Vector3(0, 0, 1))
	for f in figures:
		f.look(clock)
	if mirrored.any(func(f: Figure) -> bool: return f.says.has("goes")):
		_mirror_lights()
	if falls:
		falls.set_shader_parameter("clock", clock)
	for m in runs:
		m.set_shader_parameter("clock", clock)
	water.set_shader_parameter("pool", position.y + pool)
	for m: ShaderMaterial in [wet, water, veiled] if veiled and gone < 1.0 else [wet, water]:
		m.set_shader_parameter("clock", clock)
		m.set_shader_parameter("steps", steps)
