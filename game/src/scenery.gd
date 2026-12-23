class_name Scenery
extends Node3D
## Everything around the characters, as a real place in true perspective: the sky, the far city, the rain, and the rooms of the level.
## Everything the player does happens on one flat sheet that stands in it, exactly where the hero runs.
## Every room is drawn only in its own strip of the picture. The joint is always behind the front of a thick wall, so nobody sees it.

const FAR := 16.0                   ## from the camera to that sheet, in cells
const FACE := 1.5                   ## how far the front of the walls between two rooms stands before the hero
const ZERO := 17.0                  ## the row of the level that is height 0 in here
## The sheets of rain: how far behind the hero, drawing order, cells between strokes, their length, their width in pixels, how strong
const RAIN := [[34.0, 1, 2.1, 2.5, 1.0, 0.40], [11.0, 2, 1.7, 2.1, 1.1, 0.50], [-0.9, 14, 2.3, 1.7, 1.3, 0.62], [-6.5, 24, 2.6, 1.5, 1.7, 0.70]]
const ROOFS := 8
const CITY := 350.0                 ## the far city repeats after so many cells

var camera := Camera3D.new()
var level: Level
var looks: Array[ShaderMaterial] = []   ## what belongs to no room: the sky and the rain
var sheet: ShaderMaterial
var film: Texture2D                 ## what is drawn on the sheet
var rain: Array[ShaderMaterial] = []
var rain_sheets: Array[Node3D] = []
var dry := ""                       ## the roofs the rain knows of
var stock := {}                     ## every place that has been opened, by its name
var seen: Array[Place] = []         ## those in the picture
var common := {}                    ## what all of them have been told
var hours: Array = []
var was := 0
var now := 0
var clock := 0.0
var stark_now := 0
var hush_now := 0.0


func _init() -> void:
	var sky := Place.painted("sky.gdshader")
	looks.append(sky)
	add_child(Place.over_all(sky, -100))
	sheet = Place.painted("stage.gdshader")
	add_child(Place.over_all(sheet, 10))
	for r: Array in RAIN:
		var m := Place.painted("rain.gdshader")
		for n: Array in [["deep", 0], ["gap", 2], ["stroke", 3], ["bold", 4]]:
			m.set_shader_parameter(n[0], r[n[1]])
		looks.append(m)
		rain.append(m)
		rain_sheets.append(Place.over_all(m, r[1]))
		add_child(rain_sheets[-1])
	camera.projection = Camera3D.PROJECTION_PERSPECTIVE
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	camera.near = 1.0
	camera.far = 1000.0
	add_child(camera)


## The picture with the characters on it. Wet floors show it upside down.
func show_film(t: Texture2D) -> void:
	film = t
	sheet.set_shader_parameter("stage", t)
	for p: Place in stock.values():
		p.wet.set_shader_parameter("stage", t)


## The map of everything that has been spilled. Rooms and the walls between them show it.
func show_stains(t: Texture2D) -> void:
	_tell("stains", t)
	for n: Array in [["blood", Gore.BLOOD], ["blood_dark", Gore.BLOOD_DARK], ["blood_light", Gore.BLOOD_LIGHT], ["oil", Gore.OIL], ["oil_dark", Gore.OIL_DARK], ["oil_light", Gore.OIL_LIGHT]]:
		_tell(n[0], n[1])


## Opens a place now, so nobody waits for it later.
func prepare(what: String, called := "") -> void:
	called = called if called else what
	if stock.has(called) or not FileAccess.file_exists("res://art/%s/place.bin" % what):
		return
	var p := Place.new()
	add_child(p)
	p.open(what)
	p.wet.set_shader_parameter("stage", film)
	if p.walls and not what in ["city", "clouds"]:
		p.walls.set_shader_parameter("soiled", 1.0)
	p.visible = false
	stock[called] = p
	if hours.is_empty():
		hours = p.hours


func show_hours(from: int, to: int) -> void:
	was = from % hours.size()
	now = to % hours.size()
	for p in seen:
		p.show_hours(was, now)
	for m in looks:
		Place.sky_of(m, hours[was], hours[now])


## Where the light of the new hour has come to: the middle in cells from the top left of the picture, and how far, in cells.
func spread(centre: Vector2, radius: float) -> void:
	_tell("centre", centre)
	_tell("radius", radius)


func _tell(what: String, how: Variant) -> void:
	common[what] = how
	for m in looks:
		m.set_shader_parameter(what, how)
	for p in seen:
		p.tell(what, how)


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
	_tell("stark", minf(how, 1.0))
	for n: String in tones:
		_tell(n, tones[n])
	_figures("fig_light", sky)
	_figures("fig_shade", shade)
	_figures("fig_ink", ink)
	_figures("fig_red", Color("e0382a") if how == 2 else Color("b3261c"))
	_tell("stark_red", Color("e0382a") if how == 2 else Color("b3261c"))
	_figures("fig_fill", night if how == 2 else sky)
	_figures("fig_line", sky if how == 2 else ink)
	RenderingServer.global_shader_parameter_set("fig_stark", minf(how, 1.0))


func _figures(what: String, c: Color) -> void:
	RenderingServer.global_shader_parameter_set(what, Vector3(c.r, c.g, c.b))


## How far everything falls back into the dark: 0 to 1.
func hush(k: float) -> void:
	if absf(k - hush_now) < 0.002 and k != 0.0 or k == hush_now:
		return
	hush_now = k
	_tell("hush", k)


## The middle of the clock face, if one is in the picture: the point of the hero's sheet that covers it, seen from where the camera is now.
func clock_middle() -> Vector2:
	for p in seen:
		if p.hands:
			var eye := Vector2(camera.position.x, ZERO - camera.position.y)
			var c := Vector2(p.position.x + p.clock_box[0], ZERO - p.position.y - p.clock_box[2])
			return eye + (c - eye) * FAR / (FAR + float(p.clock_box[1]))
	return Vector2.ZERO


## time: in hours. awake: 1 when the clock can be turned.
func set_clock(time: float, awake: float) -> void:
	for p in seen:
		if p.hands:
			p.set_clock(time, awake, clock)


## A ring on the wet floor, at a point of the level.
func ring(at: Vector2, deep := 0.0) -> void:
	var r := level.rooms[level.room_at(at.x)]
	var p: Place = stock.get(r.data.place)
	if p and p.visible:
		p.ring(at.x - p.position.x, deep, ZERO - at.y - p.position.y)


## Something from the look of the hour, halfway between the old one and the new one.
func mixed(key: String, fallback: float, k: float) -> float:
	return lerpf(float(hours[was].get(key, fallback)), float(hours[now].get(key, fallback)), k)


## at: the top left corner of the picture, in cells of the level. view: how many cells it shows. k: how far the new hour has come.
func look(at: Vector2, view: Vector2, delta: float, k := 1.0) -> void:
	clock += delta
	camera.position = Vector3(at.x + view.x * 0.5, ZERO - at.y - view.y * 0.5, FAR)
	camera.fov = rad_to_deg(2.0 * atan(view.y * 0.5 / FAR))
	_tell("view", view)
	var here: Array[Place] = []
	var roofs: Array = []
	var mid := level.room_at(camera.position.x)
	var last := level.rooms.size() - 1
	for i in range(maxi(mid - 1, 0), mini(mid + 1, last) + 1):
		var r := level.rooms[i]
		var strip := Vector2(-9.0 if i == 0 else _strip(r.at.x, view.x), 9.0 if i == last else _strip(r.at.x + r.w, view.x))
		if strip.x >= 1.0 or strip.y <= 0.0 or not stock.has(r.data.place):
			continue
		var p: Place = stock[r.data.place]
		p.position = Vector3(r.at.x, ZERO - r.at.y - r.ground, 0)
		p.only(strip)
		here.append(p)
		for q: Array in p.roofs:
			roofs.append([q[0] + p.position.x, q[1] + p.position.x, q[2] + p.position.y, q[3], q[4], strip])
	var town := Vector2(9, -9)          # the city only stands behind the rooms that do not hide it behind hills
	for p in here:
		if p.town:
			town = Vector2(minf(town.x, p.strip.x), maxf(town.y, p.strip.y))
	here.append_array(_walls(roofs))
	here.append_array(_far_away(town))
	for p in seen:
		p.visible = here.has(p)
	var before := seen
	seen = here
	for p in seen:
		if not before.has(p):
			p.visible = true
			p.show_hours(was, now)
			for n: String in common:
				p.tell(n, common[n])
	var falls := mixed("rain", 0.0, k)
	var wet := mixed("wet", 1.0, k)
	for p in seen:
		p.look(delta, clock, wet)
	for i in rain.size():
		rain_sheets[i].visible = falls > 0.01
		rain[i].set_shader_parameter("clock", clock)
		rain[i].set_shader_parameter("amount", falls * RAIN[i][5])
	if falls > 0.01:
		_roofs(roofs, view)


## Opens everything that no room has to ask for.
func prepare_common() -> void:
	for n: Array in [["gate", "gate 0"], ["gate", "gate 1"], ["city", "city 0"], ["city", "city 1"], ["clouds", "clouds"]]:
		prepare(n[0], n[1])


## The walls between the rooms: those that can be in the picture.
func _walls(roofs: Array) -> Array[Place]:
	var out: Array[Place] = []
	for i in range(1, level.rooms.size()):
		var r := level.rooms[i]
		if absf(r.at.x - camera.position.x) < 24.0 and stock.has("gate 0"):
			var p: Place = stock["gate %d" % (i % 2)]
			p.position = Vector3(r.at.x, ZERO - r.at.y - r.left, 0)
			roofs.push_front([r.at.x - 2.3, r.at.x + 2.3, p.position.y + 4.0, -1.55, 1.6, Vector2(-9, 9)])
			out.append(p)
	return out


## Towers, clouds, the moon. The city stands still while the hero climbs, so height can be felt; along the next room it follows.
func _far_away(town: Vector2) -> Array[Place]:
	var out: Array[Place] = []
	if not stock.has("city 0"):
		return out
	var x := camera.position.x
	var i := level.room_at(x)
	var r := level.rooms[i]
	var lift := lerpf(_foot(i - 1), _foot(i), smoothstep(0.0, 1.0, (x - r.at.x) / r.w))
	var first := floori((x - 40.0) / CITY)
	for n in range(first, floori((x + 280.0) / CITY) + 1 if town.x < town.y else first):
		var p: Place = stock["city %d" % posmod(n, 2)]
		p.position = Vector3(n * CITY, lift, 0)
		p.only(town)
		out.append(p)
	var c: Place = stock["clouds"]
	c.position = Vector3(maxf(x - 60.0, 0.0), lift, 0)
	out.append(c)
	return out


## How much higher than the first room a room begins.
func _foot(i: int) -> float:
	if i <= 0:
		return 0.0
	var r := level.rooms[i]
	return ZERO - r.at.y - r.left - 6.0


## Where in the picture a joint is, 0 left to 1 right.
func _strip(x: float, wide: float) -> float:
	return 0.5 + (x - camera.position.x) * FAR / (FAR - FACE) / wide


## Tells the rain which roofs are in the picture.
func _roofs(all: Array, view: Vector2) -> void:
	var box := PackedVector4Array()
	var deep := PackedVector2Array()
	var part := PackedVector2Array()
	for q: Array in all:
		var wide := view.x * 0.5 * (FAR + maxf(q[4], 0.0)) / FAR + 3.0
		if box.size() < ROOFS and q[0] < camera.position.x + wide and q[1] > camera.position.x - wide:
			box.append(Vector4(q[0], q[1], q[2], 1.0))
			deep.append(Vector2(q[3], q[4]))
			part.append(q[5])
	while box.size() < ROOFS:
		box.append(Vector4())
		deep.append(Vector2())
		part.append(Vector2())
	var key := str(box, deep, part)
	if key == dry:
		return
	dry = key
	for m in rain:
		m.set_shader_parameter("roofs", box)
		m.set_shader_parameter("roofs_deep", deep)
		m.set_shader_parameter("roofs_part", part)
