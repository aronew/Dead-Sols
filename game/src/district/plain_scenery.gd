class_name PlainScenery
extends Scenery
## The same sky, city, rain and light as everywhere, round rooms of plain blocks. All rooms of a district lie in one frame, so
## nothing has to be cut into strips of the picture.

const AWAY := 26.0                        ## rooms further than this from the middle of the picture are not drawn

var plains: Array[Plain] = []
var spans: Array[Vector2] = []            ## from which column to which each of them reaches
var row: Plain                            ## the houses across the canal
var things := Things.new()
var foot := -17.0                         ## how high the far city stands


func _init() -> void:
	super()
	add_child(things)


func prepare_common() -> void:
	for n: Array in [["city", "city 0"], ["city", "city 1"], ["clouds", "clouds"]]:
		prepare(n[0], n[1])
	things.pals = pals
	things.open_colours()


## A new district: everything of the old one goes.
func build(what: TallLevel) -> void:
	for p in plains + ([row] if row else []):
		seen.erase(p)
		p.queue_free()
	plains.clear()
	spans.clear()
	things.clear()
	for i in what.rooms.size():
		var p := Plain.new()
		p.pals = pals
		add_child(p)
		p.build(what, i)
		_take(p)
		plains.append(p)
		spans.append(Vector2(what.rooms[i].at.x, what.rooms[i].at.x + what.rooms[i].w))
	row = Plain.new()
	row.pals = pals
	add_child(row)
	_far_row(row, what)
	_take(row)
	for l in what.lifts:
		things.add_lift(l)
	for s in what.shutters:
		things.add_shutter(s)
	for c in what.chests:
		things.add_chest(c)
	_where_it_rains(what)


func _take(p: Place) -> void:
	p.mirrors(film, deep.get_texture())
	p.visible = false
	for n: String in common:
		p.tell(n, common[n])


## Tells the rain where it gets to, a pixel for every cell.
func _where_it_rains(what: TallLevel) -> void:
	var im := Image.create(what.w, what.h + 12, false, Image.FORMAT_R8)
	for y in what.h + 12:
		for x in what.w:
			var cy := maxi(y - 12, 0)
			var free := what.rained(x, cy)
			im.set_pixel(x, y, Color(1.0 if free else 0.0, 0, 0))
	var t := ImageTexture.create_from_image(im)
	for m in rain:
		m.set_shader_parameter("open", t)
		m.set_shader_parameter("open_box", Vector4(0, ZERO + 12.0, what.w, what.h + 12))
		m.set_shader_parameter("roofs", PackedVector4Array([Vector4(), Vector4(), Vector4(), Vector4(), Vector4(), Vector4(), Vector4(), Vector4()]))


## Two rows of houses across the canal, seen between the houses and over the walls.
func _far_row(p: Plain, what: TallLevel) -> void:
	p.x_from = 0
	p.x_to = 1
	p.h = 1
	p.mirror = null
	var g := RandomNumberGenerator.new()
	g.seed = what.w * 31 + 5
	var street := ZERO - TallRoom.FLOORS[1]
	const EVE := ["far_eve_a", "far_eve_b", "far_eve_c", "far_eve_d", "far_eve_e", "far_eve_f"]
	for k: Array in [["row_b", -24.0, 0.34, 7.0, 17.0], ["row_a", -13.0, 0.14, 3.5, 10.5]]:
		var x := -24.0
		while x < what.w + 24.0:
			var wide := g.randf_range(6.0, 13.0)
			var top := street + g.randf_range(k[3], k[4])
			p.b.far = k[2]
			p.b.box(x, street - 16.0, x + wide, top, float(k[1]) - 6.0, k[1], k[0], true, 0.8)
			p.b.box(x - 0.3, top, x + wide + 0.3, top + 0.4, float(k[1]) - 6.2, float(k[1]) + 0.3, k[0], true, 0.8)
			if g.randf() < 0.5:                            # a tank or a hut on its roof
				var at := x + g.randf_range(1.0, wide - 3.0)
				p.b.box(at, top + 0.4, at + g.randf_range(1.2, 2.4), top + g.randf_range(1.4, 2.6), float(k[1]) - 4.0, float(k[1]) - 1.5, k[0], true, 0.8)
			var wy := top - 1.9
			while wy > street - 2.0:
				var wx := x + 0.9
				while wx + 1.0 < x + wide - 0.4:
					if g.randf() < 0.62:
						p.b.front(wx, wy, wx + 0.95, wy + 1.15, float(k[1]) + 0.04, Blocks.id(EVE[g.randi() % 6] if g.randf() < 0.5 else String(k[0]), Blocks.LIGHT if g.randf() < 0.5 else Blocks.UNDER))
					wx += 1.9
				wy -= 2.6
			x += wide + (g.randf_range(0.0, 3.0) if g.randf() < 0.35 else 0.0)
	p.finish(0.0)


func look(at: Vector2, view: Vector2, delta: float) -> void:
	clock += delta
	if Engine.get_frames_drawn() % 3 == 0:
		day.show()
	camera.position = Vector3(at.x + view.x * 0.5, ZERO - at.y - view.y * 0.5, FAR)
	camera.fov = rad_to_deg(2.0 * atan(view.y * 0.5 / FAR))
	_tell("view", view)
	var here: Array[Place] = [things, row]
	for i in plains.size():
		if spans[i].y > camera.position.x - AWAY and spans[i].x < camera.position.x + AWAY:
			here.append(plains[i])
	here.append_array(_far_away(Vector2(-9, 9)))
	for p in seen:
		p.visible = here.has(p)
	var before := seen
	seen = here
	for p in seen:
		if not before.has(p):
			p.visible = true
			for n: String in common:
				p.tell(n, common[n])
	water_row = INF
	for p in seen:
		p.look(delta, clock)
	for i in rain.size():
		rain_sheets[i].visible = day.rain > 0.01
		rain[i].set_shader_parameter("clock", clock)
		rain[i].set_shader_parameter("amount", day.rain * RAIN[i][5])


## Towers, clouds and the moon stand still, however high she climbs.
func _far_away(town: Vector2) -> Array[Place]:
	var out: Array[Place] = []
	if not stock.has("city 0"):
		return out
	var x := camera.position.x
	var first := floori((x - 40.0) / CITY)
	for n in range(first, floori((x + 280.0) / CITY) + 1):
		var p: Place = stock["city %d" % posmod(n, 2)]
		p.position = Vector3(n * CITY, foot, 0)
		p.only(town)
		out.append(p)
	var c: Place = stock["clouds"]
	c.position = Vector3(x - 60.0 + 34.0 * sin(clock * 0.013), foot, 0)
	out.append(c)
	return out


func ring(at: Vector2, deep_ := 0.0) -> void:
	for i in plains.size():
		if at.x >= spans[i].x and at.x < spans[i].y:
			plains[i].ring(at.x, deep_, ZERO - at.y)
