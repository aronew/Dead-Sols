extends Node
## Goes through the maps of a district and looks at the picture from every spot she can stand on, to both sides. It must not rain under a roof,
## and no wall between two places may end within the picture. Every map needs one parking tower, one store for floats and one block of flats, and
## over every gate that leads aside a sign with a picture. To be run after tools/plan/maps.js has made new maps, two minutes for a hundred.
##   godot --headless --path game --fixed-fps 60 res://tests/sight.tscn -- --map=new --maps=1-100
## With --wide=30.8 the picture is as wide as it can get.
const SHEETS := [-0.9, -6.5]                                     ## how deep the two sheets of rain before her hang
var game: Node
var hero: Hero
var spots := 0
var wrong := {}                                                  ## what is wrong: how often, and the first place where


func _ready() -> void:
	var from := 1
	var to := 100
	var wide := 0.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--maps="):
			from = int(a.get_slice("=", 1).get_slice("-", 0))
			to = int(a.get_slice("=", 1).get_slice("-", 1))
		if a.begins_with("--wide="):
			wide = float(a.get_slice("=", 1))
	game = (load("res://main.tscn") as PackedScene).instantiate()
	game.only = PackedStringArray(["none"])
	add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	hero = game.hero
	if wide > 0.0:
		game.view.x = wide
	game.scenery.day.rain = 1.0
	for id in range(from, to + 1):
		game.run.which = str(id)
		game.start()
		await get_tree().process_frame                           # or the places of all maps pile up
		_signs(id)
		_from_everywhere(id)
	print("%d maps, %d spots, a picture %.1f cells wide" % [to - from + 1, spots, game.view.x])
	for w: String in wrong:
		print("FAIL  %s: %d times, first %s" % [w, wrong[w][0], wrong[w][1]])
	if wrong.is_empty():
		print("all good")
	get_tree().quit(0 if wrong.is_empty() else 1)


func _note(what: String, where: String) -> void:
	if not wrong.has(what):
		wrong[what] = [0, where]
	wrong[what][0] += 1


func _signs(id: int) -> void:
	var aside := 0
	var towers := []
	for r: Room in game.level.rooms:
		aside += int(r.role == "side" or r.role == "find")
		if r.crossing:
			towers.append((r.pieces[0][0] as String).get_slice("_", 0))
	towers.sort()
	if towers != ["fest", "park", "tank"]:
		_note("the towers of a map", "map %d: %s" % [id, towers])
	if game.level.gates.filter(func(g: Level.Gate) -> bool: return g.art.begins_with("hint")).size() != aside:
		_note("a gate that leads aside has no sign, or another one has", "map %d" % id)


func _from_everywhere(id: int) -> void:
	var level: Level = game.level
	var s: Scenery = game.scenery
	var ends := _ends()
	for r in level.rooms:
		for x in range(r.at.x + 1, r.at.x + r.w - 1):
			for y in range(r.at.y + 3, r.at.y + r.h):
				var stands: bool = (level.solid(x, y) or level.one_way(x, y)) and not level.solid(x, y - 1) and not level.solid(x, y - 2) and not level.one_way(x, y - 1)
				for l: Lift in game.lifts:
					if x >= l.x0 and x <= l.x1 and y >= l.top and y <= l.foot:
						stands = true
				if not stands:
					continue
				for dir: float in [1.0, -1.0]:
					hero.pos = Vector2(x + 0.5, y)
					hero.last = hero.pos
					hero.vel = Vector2.ZERO
					hero.dir = dir
					hero.grounded = true
					game.here = level.rooms.find(r)
					game.ground_y = y
					game.falling = 0.0
					game.slope = 0.0
					game.lead = dir * 1.9
					game.gaze = 0
					s.look(game._cam_goal(), game.view, 0.0)
					spots += 1
					var where := "map %d, %s, at %d, %d looking %s" % [id, r.name if r.name else "crossing", x, y, "right" if dir > 0 else "left"]
					for e: Vector2 in ends:
						var down := s._down(e.y)
						if absf(e.x - s.camera.position.x) < game.view.x * 0.5 + 2.4 and down > 0.0 and down < 1.0:
							_note("a wall ends within the picture", "%s: at %.1f, %.1f" % [where, e.x, e.y])
					if x % 2 == 0 and _rains_in(s):
						_note("it rains under a roof", where)


## Where the walls end: [joint, row]. Pieces that go on into each other do not.
func _ends() -> PackedVector2Array:
	var at := {}
	for g: Level.Gate in game.level.gates:
		if not g.art.begins_with("hint"):
			at.get_or_add(g.x, []).append(Vector2(g.from, g.to))
	var out := PackedVector2Array()
	for x: int in at:
		var l: Array = at[x]
		l.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
		var one: Vector2 = l[0]
		for part: Vector2 in l.slice(1) + [Vector2(INF, INF)]:
			if part.x <= one.y + 0.05:
				one.y = maxf(one.y, part.y)
				continue
			for row: float in [one.x, one.y]:
				if is_finite(row):
					out.append(Vector2(x, row))
			one = part
	return out


## The rain has room for eight roofs. Whether one that it leaves out would keep a spot dry: 40 x 30 points on both sheets.
func _rains_in(s: Scenery) -> bool:
	var view: Vector2 = game.view
	var eye := Vector2(s.camera.position.x, s.camera.position.y)
	var all := s.roofs.filter(func(q: Array) -> bool:
		var w := view.x * 0.5 * (Scenery.FAR + maxf(q[4], 0.0)) / Scenery.FAR + 3.0
		return q[0] < eye.x + w and q[1] > eye.x - w)
	if all.size() <= 8:
		return false
	var taken := s.over(s.roofs, view)
	for deep: float in SHEETS:
		for i in 40:
			for k in 30:
				var u := Vector2((i + 0.5) / 40.0, (k + 0.5) / 30.0)
				var p := eye + (u - Vector2(0.5, 0.5)) * Vector2(view.x, -view.y) * (Scenery.FAR + deep) / Scenery.FAR
				if _dry(all, u, p, deep) and not _dry(taken, u, p, deep):
					return true
	return false


func _dry(list: Array, u: Vector2, p: Vector2, deep: float) -> bool:
	for q: Array in list:
		var x := p.x + (float(q[2]) - p.y) * 0.085                # the rain falls at a slant
		if u.x > q[5].x and u.x < q[5].y and p.y < q[2] and deep > q[3] and deep < q[4] and x > q[0] and x < q[1]:
			return true
	return false
