class_name Scenery
extends Node3D
## Everything around the characters, as a real place in true perspective: the sky, the far city, the rain, and the rooms of the level.
## Everything the player does happens on one flat sheet that stands in it, exactly where the hero runs.
## Every room is drawn only in its own strip of the picture. The joint is always behind the front of a thick wall, so nobody sees it.

const FAR := 16.0                   ## from the camera to that sheet, in cells
var rode := 0.0                     ## so far the train she is in has come: cells the world outside has gone by ("rides" in the room's file). Ride says so,
var pace := 1.0                     ## and how fast it goes just now: 1 as its file says, 0 it stands
var halts := INF                    ## and how far it will have come when it stands at a platform. INF: it rides on
static var away := FAR              ## films of a whole place stand further back (--wide)
const FACE := 1.5                   ## how far the floors of the rooms reach before the hero. Their joint is cut there
const PIER := 2.25                  ## half the width of the wall between two rooms (art/blender/pier.py)
const ZERO := 17.0                  ## the row of the level that is height 0 in here
## The sheets of rain: how far behind the hero, drawing order, cells between strokes, their length, their width in pixels, how strong
const RAIN := [[34.0, 1, 1.9, 2.5, 1.0, 0.46], [11.0, 2, 1.5, 2.1, 1.2, 0.60], [-0.9, 14, 1.9, 1.8, 1.4, 0.76], [-6.5, 24, 2.1, 1.7, 1.9, 0.82]]
const ROOFS := 8
const CITY := 350.0                 ## the far city repeats after so many cells
const TOWN_WITH := 0.55             ## in a district it goes up and down with her that far, so that high up there are still towers and one feels how high one is
const TOWN_EYE := 4.4               ## the height of the eye at which it stands as it was drawn
const AFAR := 60.0                  ## and so far to the side nobody sees it yet
const BOTH := 20.0                   ## so near to a wall between two places the moon goes over from where the one has it to where the other does
const SIGHT := 9.6                  ## so far over and under the middle of the picture one sees what lies a few cells behind the hero

var camera := Camera3D.new()
var level: Level
var looks: Array[ShaderMaterial] = []   ## what belongs to no room: the sky and the rain
var sheet: ShaderMaterial
var film: Texture2D                 ## what is drawn on the sheet
var rain: Array[ShaderMaterial] = []
var rain_sheets: Array[Node3D] = []
var roofs: Array = []               ## of everything in the picture: [from x, to x, height, from how deep, to how deep, the strip of the picture that belongs to its room]
var dry := ""                       ## those the rain knows of
var stock := {}                     ## every place that has been opened, by its name
var seen: Array[Place] = []         ## those in the picture
var common := {}                    ## what all of them have been told
var pals := {}                      ## the pictures of their colours, by their file
var day: Hours
var clock := 0.0
var water_row := INF                ## the row of the level at which open water stands, if there is any in the picture
var deep := SubViewport.new()       ## the picture of the world as open water sees it: from as far below it as the eye is above it
var deep_eye: Camera3D
var stark_now := 0
var theirs := {}                    ## the scenery of every room that is in the picture, by the number of the room
var in_use := {}                    ## how many of each kind of thing that can be there several times are in this picture
var hush_now := 0.0


func _init() -> void:
	var sky := Place.painted("sky.gdshader")
	looks.append(sky)
	add_child(Place.over_all(sky, -100))
	(get_child(-1) as MeshInstance3D).layers = Place.SEEN | Place.DEEP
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
	deep_eye = camera.duplicate()
	camera.cull_mask = Place.SEEN
	deep_eye.cull_mask = Place.DEEP
	add_child(camera)
	deep.render_target_update_mode = SubViewport.UPDATE_DISABLED
	deep.msaa_3d = Viewport.MSAA_2X
	deep.add_child(deep_eye)
	add_child(deep)


## Draws once, unseen, with everything that only some rooms need: see Main._warm_up.
func warm_up() -> void:
	for q: String in ["water.gdshader", "glow.gdshader", "holo.gdshader", "holo_depth.gdshader", "paint.gdshader", "mist.gdshader"]:
		var n := Place.over_all(Place.painted(q), 0)
		n.position.x = -1000.0                                   # it is drawn wherever it is, and there nobody sees it
		add_child(n)
		get_tree().create_timer(1.0).timeout.connect(n.queue_free)
	for p: Place in stock.values():
		for m in p.covers:
			var n := Place.over_all(m.duplicate(), 0)
			n.position.x = -1000.0
			add_child(n)
			get_tree().create_timer(1.0).timeout.connect(n.queue_free)


## The picture with the characters on it. Wet floors show it upside down.
func show_film(t: Texture2D) -> void:
	film = t
	sheet.set_shader_parameter("stage", t)
	for p: Place in stock.values():
		p.mirrors(t, deep.get_texture())


## The map of everything that has been spilled. Rooms and the walls between them show it.
func show_stains(t: Texture2D) -> void:
	_tell("stains", t)
	for n: Array in [["blood", Gore.BLOOD], ["blood_dark", Gore.BLOOD_DARK], ["blood_light", Gore.BLOOD_LIGHT], ["oil", Gore.OIL], ["oil_dark", Gore.OIL_DARK], ["oil_light", Gore.OIL_LIGHT]]:
		_tell(n[0], n[1])


## Opens all of these, [name, what the game calls it], and closes every place, crossing and wall that is not among them. only_through: she is in the train from one
## district to the next, and what every district has again stays open meanwhile, unseen: the first station, and the pieces the others are put together from.
func only_these(list: Array, only_through := false) -> void:
	var named := {}
	for q: Array in list:
		named[q[1]] = true
	for n: String in stock.keys():
		if only_through and (n == Run.FIRST.get_slice("_", 0) or n.get_slice(" ", 1).is_valid_int()):
			continue
		if not named.has(n) and not (n.begins_with("city ") or n == "clouds" or n.begins_with("gate ")):
			seen.erase(stock[n])
			(stock[n] as Place).queue_free()
			stock.erase(n)
	theirs.clear()
	for q: Array in list:
		prepare(q[0], q[1])


## Opens a place now, so nobody waits for it later.
func prepare(what: String, called := "") -> void:
	called = called if called else what
	if stock.has(called) or not FileAccess.file_exists("res://art/%s/place.bin" % what):
		return
	var p := Place.new()
	p.pals = pals
	add_child(p)
	p.open(what)
	p.mirrors(film, deep.get_texture())
	if p.walls and not Place.is_far(what):
		p.walls.set_shader_parameter("soiled", 1.0)
	p.visible = false
	stock[called] = p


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
	var light := day.stark[0]
	var shade := day.stark[1]
	var ink := day.stark[2]
	var sky := day.stark[3]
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


## A ring on the wet floor, at a point of the level.
func ring(at: Vector2, deep := 0.0) -> void:
	for p: Place in theirs.get(level.room_at(at), []):
		p.ring(at.x - p.position.x, deep, ZERO - at.y - p.position.y)


## at: the top left corner of the picture, in cells of the level. view: how many cells it shows.
func look(at: Vector2, view: Vector2, delta: float) -> void:
	clock += delta
	if Engine.get_frames_drawn() % 3 == 0 or not RenderingServer.render_loop_enabled:      # between the pictures of a film nothing is drawn, and the light goes on all the same
		day.show()
	camera.position = Vector3(at.x + view.x * 0.5, ZERO - at.y - view.y * 0.5, away)
	camera.fov = rad_to_deg(2.0 * atan(view.y * 0.5 / away))
	_tell("view", view)
	var here: Array[Place] = []
	roofs = []
	in_use.clear()
	theirs.clear()
	var town := Vector2(9, -9)          # the city only stands behind the rooms that do not hide it behind hills
	for r in level.rooms:
		var strip := Vector2(_strip(r.at.x + _past(r, 0), view.x) if _ends(r, 0) else -9.0, _strip(r.at.x + r.w + _past(r, 1), view.x) if _ends(r, 1) else 9.0)
		if strip.x >= 1.0 or strip.y <= 0.0:
			continue
		if level.tall:
			var rows := level._limits(r)
			if rows.y < at.y + 0.5 or rows.x > at.y + view.y - 0.5:      # over or under the picture
				continue
		var own: Array[Place] = []
		if stock.has(r.data.place):
			own.append(stock[r.data.place])
			own[0].position = Vector3(r.at.x, ZERO - r.at.y - r.ground, 0)
			own[0].room_lifts = r.lifts
		var port := Vector2(1e6, 0.0)                             # where a teleporter stands on its floor
		if r.data.has("port"):
			port = Vector2(r.at.x + float(r.data.port[0]), ZERO - r.at.y - float(r.data.port[1]))
		if own:
			own[0].under(port)
		for q: Array in r.pieces:                                 # [name, row, column, lift]. What the game has put there, and not the room, also has how much larger it is than it was built
			var row: float = r.lifts[q[3]].shown if q[3] >= 0 and q[3] < r.lifts.size() else r.at.y + q[1]
			var p := _spare(q[0])
			if p and (row - p.highest > at.y + view.y * 0.5 + SIGHT or row - p.lowest < at.y + view.y * 0.5 - SIGHT):
				in_use[q[0]] -= 1                                  # over or under the picture: another one of its kind may have it
			elif p:
				var its := q.size() == 4                           # only what belongs to the room leaves with its train
				p.position = Vector3(r.at.x + q[2] + (r.shift if its else 0.0), ZERO - row + (0.02 if q[3] >= 0 else 0.0), 0.01 if q[3] >= 0 else 0.0)
				p.scale = Vector3.ONE if its else q[4]
				p.under(port if its else Vector2(1e6, 0.0))
				own.append(p)
		if r.data.has("rides"):                                   # a train that rides: strips of the world outside glide by, one after the other, and come again
			var strips: Array = r.data.rides.strips
			var long: float = r.data.rides.long
			for i in strips.size():
				var p := _spare(strips[i])
				if p:
					var round_ := long * strips.size()
					var from := camera.position.x - 0.5 * (round_ + long)
					p.position = Vector3(from + fposmod(r.at.x + i * long - rode - from, round_), ZERO - r.at.y - r.ground, 0)
					own.append(p)
			var x: float = r.at.x + float(r.data.rides.halt[1]) + halts - rode
			var there := _spare(r.data.rides.halt[0]) if x < camera.position.x + AFAR else null      # the platform comes along like everything else outside
			if there:
				there.position = Vector3(x, ZERO - r.at.y - r.ground, 0)
				own.append(there)
		theirs[r.index] = own
		var ends := Vector2(r.at.x + PIER - 0.05 if strip.x > -9.0 and not level.built(r, 0) else -1e6, r.at.x + r.w - PIER + 0.05 if strip.y < 9.0 and not level.built(r, 1) else 1e6)
		for p in own:
			p.only(strip, ends)
			here.append(p)
			if p.town and (p == own[0] or not stock.has(r.data.place)):      # the room says so, not a case that stands in it
				town = Vector2(minf(town.x, strip.x), maxf(town.y, strip.y))
			for q: Array in p.roofs:
				roofs.append([q[0] + p.position.x, q[1] + p.position.x, q[2] + p.position.y, q[3], q[4], strip])
		for q: Array in r.data.get("roofs", []):                  # of a crossing: [from column, to column, row, from how deep, to how deep]
			roofs.append([r.at.x + float(q[0]), r.at.x + float(q[1]), ZERO - r.at.y - float(q[2]), float(q[3]), float(q[4]), strip])
	_one_sky(view)
	var lake: Place = null              # the room in the picture that has open water
	for p in here:
		if p.pool < INF and (not lake or p.strip.y - p.strip.x > lake.strip.y - lake.strip.x):
			lake = p
	here.append_array(_walls())
	var far := _far_away(town)
	var glowing := here.any(func(p: Place) -> bool: return p.glowing)
	for p in far:                       # light in the air stands before the lines, the mist and the clouds of the far city
		p.behind(glowing or Place.area != "station")
	here.append_array(far)
	for p in seen:
		p.visible = here.has(p)
	var before := seen
	seen = here
	for p in seen:
		if not before.has(p):
			p.visible = true
			for n: String in common:
				p.tell(n, common[n])
	water_row = ZERO - lake.position.y - lake.pool if lake else INF
	deep.render_target_update_mode = SubViewport.UPDATE_ALWAYS if lake else SubViewport.UPDATE_DISABLED
	if lake:
		var win := get_viewport().get_visible_rect().size * get_viewport().get_stretch_transform().get_scale()
		if deep.size != Vector2i(win.round()) and win.x >= 1.0:
			deep.size = Vector2i(win.round())
		deep_eye.fov = camera.fov
		deep_eye.position = Vector3(camera.position.x, 2.0 * (lake.position.y + lake.pool) - camera.position.y, camera.position.z)
	for p in seen:
		p.look(delta, clock)
		if p.hands:
			p.set_clock(day.time)
	for i in rain.size():
		rain_sheets[i].visible = day.rain > 0.01
		rain[i].set_shader_parameter("clock", clock)
		rain[i].set_shader_parameter("lean", lerpf(0.085, 0.55, pace) if level.rooms.any(func(r: Room) -> bool: return r.data.has("rides")) else 0.085)
		rain[i].set_shader_parameter("amount", day.rain * RAIN[i][5])
	if day.rain > 0.01:
		_roofs(roofs, view)


## Has this room a wall at its end? Otherwise its picture goes on there.
func _ends(r: Room, side: int) -> bool:
	return (r.walled & (2 if side == 1 else 1)) != 0


## How far beside its joint a place ends: one with a gate of its own goes on to where the wall of the city would end.
func _past(r: Room, side: int) -> float:
	var out := 1.0 if side == 1 else -1.0
	var next := r.index + int(out)
	if level.built(r, side):
		return PIER * out
	return -PIER * out if next >= 0 and next < level.rooms.size() and level.built(level.rooms[next], 1 - side) else 0.0


## One of the things that can stand in the picture several times. The second of a kind is opened when it is needed for the first time.
func _spare(what: String) -> Place:
	var n: int = in_use.get(what, 0)
	in_use[what] = n + 1
	var called := "%s %d" % [what, n]
	if not stock.has(called):
		prepare(what, called)
	return stock.get(called)


## What no room has to ask for: [name, what the game calls it]. An area may have its own: harbour_city, harbour_clouds, harbour_gate.
func common_places() -> Array:
	return [["gate", "gate 0"], ["gate", "gate 1"], ["city", "city 0"], ["city", "city 1"], ["clouds", "clouds"]].map(func(n: Array) -> Array:
		var own := "%s_%s" % [Place.area, n[0]]
		return [own if FileAccess.file_exists("res://art/%s/place.bin" % own) else n[0], n[1]])


## Has this area a wall of its own with the way through between two places? Then it stands on all its joints, before the platform too, in place of the concrete of the city.
static func has_gate(area: String) -> bool:
	return FileAccess.file_exists("res://art/%s_gate/place.bin" % area)


func prepare_common() -> void:
	for n: Array in common_places():
		prepare(n[0], n[1])


## Closes everything: she goes on into another district, and nothing of this one is seen there.
func leave() -> void:
	for p: Place in stock.values():
		p.queue_free()
	stock.clear()
	seen.clear()
	theirs.clear()
	pals.clear()


## The walls between the rooms: those that can be in the picture.
func _walls() -> Array[Place]:
	var out: Array[Place] = []
	for g in level.gates:
		if absf(g.x - camera.position.x) >= 24.0:
			continue
		var rows := Vector2(_down(g.from) if g.from > -INF else -9.0, _down(g.to) if g.to < INF else 9.0)
		if rows.x >= 1.0 or rows.y <= 0.0:
			continue
		var p := _spare(g.art)
		if p == null:
			continue
		p.position = Vector3(g.x, ZERO - g.row, 0)
		if g.from > -INF or p.has_meta("cut"):
			p.set_meta("cut", true)
			p.tell("rows", rows)
		if g.art.begins_with("gate") and not g.art.begins_with("gate_wall"):
			roofs.append([g.x - 2.3, g.x + 2.3, p.position.y + 4.0, -1.55, 1.6, Vector2(-9, 9)])
		out.append(p)
	return out


## The moon over the village and the globe of the white towers belong to all of their area, and each place has them where its own picture wants them. At the
## wall between two places one would see both at once. So while that wall can be seen both are drawn in one and the same spot, which goes over from where the one
## place has it to where the other does: a moon that comes along with her, and passes behind the wall.
func _one_sky(view: Vector2) -> void:
	var by := {}                                                  # the place, and how far its moon is drawn from where it was built
	for i in level.rooms.size():
		var p: Place = stock.get(level.rooms[i].data.place)
		if p == null or p.sky == Vector3.INF:
			continue
		by[p] = by.get(p, Vector3(0, 0, 1))
		var next: Place = stock.get(level.rooms[i + 1].data.place) if i + 1 < level.rooms.size() else null
		if next == null or not p.like(next):
			continue
		var joint := float(level.rooms[i + 1].at.x)
		var away_ := absf(camera.position.x - joint)
		var at: Array = [level.rooms[i], level.rooms[i + 1]].map(func(r: Room) -> Vector3: return Vector3(r.at.x, ZERO - r.at.y - r.ground, 0) + (stock[r.data.place] as Place).sky)
		if away_ > BOTH or at.any(func(q: Vector3) -> bool: return absf(q.x - joint) * FAR / (FAR - q.z) > view.x * 0.5):
			continue                                               # of the two one is out of the picture before the other comes into it
		var t := smoothstep(joint - BOTH, joint + BOTH, camera.position.x)
		var spot: Vector3 = at[0].lerp(at[1], t)
		var high := lerpf(p.sky_high(), next.sky_high(), t)
		by[p] = Vector3(spot.x - at[0].x, spot.y - at[0].y, high / p.sky_high())
		by[next] = Vector3(spot.x - at[1].x, spot.y - at[1].y, high / next.sky_high())
	for p: Place in by:
		p.push_sky(by[p])


## Towers, clouds, the moon. The city stands still while the hero climbs, so height can be felt; along the next room it follows.
func _far_away(town: Vector2) -> Array[Place]:
	var out: Array[Place] = []
	if not stock.has("city 0"):
		return out
	var x := camera.position.x
	var home := ZERO - level.rooms[0].at.y - level.rooms[0].ground if level.rooms.size() > 0 else 0.0
	var lift := home + (camera.position.y - home - TOWN_EYE) * TOWN_WITH
	if not level.tall:
		var i := level.room_at(Vector2(x, 0))
		var r := level.rooms[i]
		lift = lerpf(_foot(i - 1), _foot(i), smoothstep(0.0, 1.0, (x - r.at.x) / r.w))
	var gone := fposmod(rode, 2.0 * CITY)
	var first := floori((x + gone - 40.0) / CITY)
	for n in range(first, floori((x + gone + 280.0) / CITY) + 1 if town.x < town.y else first):
		var p: Place = stock["city %d" % posmod(n, 2)]
		p.position = Vector3(n * CITY - gone, lift, 0)
		p.only(town)
		out.append(p)
	var c: Place = stock["clouds"]
	c.position = Vector3(x - 60.0 + 34.0 * sin(clock * 0.013), lift, 0)      # they drift
	out.append(c)
	return out


## How high the far city stands in a room: 6 cells under the floor one comes in on. It was drawn for the station, which climbs those 6 cells itself.
func _foot(i: int) -> float:
	var r := level.rooms[maxi(i, 0)]
	return 0.0 if r.data.has("spawn") else ZERO - r.at.y - r.left - 6.0


## Where in the picture a joint is, 0 left to 1 right.
func _strip(x: float, wide: float) -> float:
	return 0.5 + (x - camera.position.x) * FAR / (FAR - FACE) / wide


## Where in the picture a row of the level is on the front of the walls, 0 above to 1 below.
func _down(row: float) -> float:
	return 0.5 + (camera.position.y - (ZERO - row)) * FAR / (FAR - FACE) / (2.0 * FAR * tan(deg_to_rad(camera.fov) * 0.5))


## The roofs that keep the rain out of this picture: none that lies under it. The rain has room for eight, those nearest to the middle come first.
func over(all: Array, view: Vector2) -> Array:
	var near: Array = []
	for q: Array in all:
		var more := (FAR + maxf(q[4], 0.0)) / FAR                  # so much more one sees of the world where it ends
		var off := maxf(maxf(q[0] - camera.position.x, camera.position.x - q[1]), 0.0)
		if off < view.x * 0.5 * more + 3.0 and q[2] > camera.position.y - view.y * 0.5 * more:
			near.append([off, near.size(), q])
	near.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]))
	return near.slice(0, ROOFS).map(func(n: Array) -> Array: return n[2])


## Tells them to the rain.
func _roofs(all: Array, view: Vector2) -> void:
	var box := PackedVector4Array()
	var deep := PackedVector2Array()
	var part := PackedVector2Array()
	for q: Array in over(all, view):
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
