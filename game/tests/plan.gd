extends Node
## The open map of every district, as she knows it at every stage: nothing on it lies over anything else, all of it is in the picture, a tap
## finds what is drawn there, and with the keys she gets from every teleporter to every other. For a wide and a narrow window with keys, and for three
## phones, where nothing may lie under a button of the page either, and no word under its stick. She stands in another teleporter each time, or in each of them in turn with --all,
## which takes six times as long. And every piece that a crossing is put together from has its picture, both ways round.
##   godot --headless --path game --fixed-fps 60 res://tests/plan.tscn -- --map=new [--all] [--windows=0,2]
##   ... --plan=res://district/short.json,res://district/short_2.json      only these, laid by hand. With --map=new as well: these too
const WINDOWS := [["keys", 1920, 1080], ["keys", 2560, 1080], ["touch", 640, 360], ["touch", 844, 390, 47], ["touch", 667, 331]]      ## [what she is played with, the window, how wide the notch at its left is]
const BUTTONS := {"Shoot": [188, 102, 74], "Strike": [104, 86, 74], "Use": [112, 170, 58], "Heal": [178, 26, 58]}      ## web/index.html: so far from the right and from below, so large
const STICK := Vector3(92, 96, 58)                               ## its middle, from the left and from below, and how far it reaches
var game: Node
var seen := 0
var wrong := {}                                                  ## what is wrong: how often, and the first place where
var notch := 0.0
var wide := {}                                                   ## how wide a line of words is


func _ready() -> void:
	Engine.max_fps = 0
	game = (load("res://main.tscn") as PackedScene).instantiate()
	game.only = PackedStringArray(["none"])
	add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	var maps: Dictionary = Art.read_json("res://district/maps.json")
	_pieces(maps.crossings)
	var some := range(WINDOWS.size())
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--windows="):
			some = Array(a.get_slice("=", 1).split(",")).map(func(n: String) -> int: return int(n))
	for i: int in some:
		var w: Array = WINDOWS[i]
		Pad.holding = w[0]
		get_window().size = Vector2i(w[1], w[2])
		notch = w[3] if w.size() > 3 else 0.0
		game._fit()
		for k in 3:
			await get_tree().process_frame
		for m: Dictionary in game.run.by_hand + (maps.maps if game.run.which or game.run.by_hand.is_empty() else []):
			_lay(m)
			_look(int(m.id), "%s, %d x %d" % w.slice(0, 3))
	print("%d open maps" % seen)
	for w: String in wrong:
		print("FAIL  %s: %d times, first %s" % [w, wrong[w][0], wrong[w][1]])
	if wrong.is_empty():
		print("all good")
	get_tree().quit(0 if wrong.is_empty() else 1)


func _pieces(crossings: Dictionary) -> void:
	for id: String in crossings:
		for name: String in crossings[id].pieces.map(func(q: Array) -> String: return q[0]):
			for look: String in [name, name.replace("park_", "fest_")]:      # every second parking tower is a store for festival floats
				if not FileAccess.file_exists("res://art/%s/place.bin" % look):
					_note("a piece of a crossing has no picture", "%s: %s" % [id, look])


## The places of this map, without anything one sees of them.
func _lay(m: Dictionary) -> void:
	game.level.clear()
	game.hers.clear()
	game.run.layout = m
	game.lifts = game.run.lay(game.level)
	game.hers.follow(game.level)
	game.road.begin(1, false)
	game.lesson.begin()
	game.dens.clear()
	for r: Room in game.level.rooms:                             # what lies behind a low hole, and its sign: she has seen it at every second stage
		if r.data.has("low") and not r.data.has("secret"):
			game._hides(r, 1)


func _note(what: String, where: String) -> void:
	if not wrong.has(what):
		wrong[what] = [0, where]
	wrong[what][0] += 1


func _look(id: int, window: String) -> void:
	var road: Road = game.road
	var ports: Ports = road.ports
	var plan: SmallMap = road.plan
	if ports.all.is_empty():                                     # only the platform with the train: no teleporter, so no open map
		return
	var ends := ports.all.filter(func(p: Ports.Port) -> bool: return p.home != null)
	var ways: Array = ends.map(func(p: Ports.Port) -> Array: return _way(p))
	var most: int = ways.reduce(func(n: int, l: Array) -> int: return n * (l.size() + 1), 1)
	plan.grown = 1.0
	for stage in most:                                           # how many places of every side way she has been in
		var rest := stage
		road.been.clear()
		for r: Room in game.level.rooms:
			if not r.role in ["side", "find"]:
				road.been[r.index] = Vector2(r.at.x, r.at.x + r.w)
		var large: Room = null                                    # the great place, if she has turned back in it
		for i in ends.size():
			var n: int = rest % (ways[i].size() + 1)
			rest /= ways[i].size() + 1
			for r: Room in ways[i].slice(0, n):
				road.been[r.index] = Vector2(r.at.x, r.at.x + r.w)
			if n > 0 and ways[i][n - 1].role == "side":
				large = ways[i][n - 1]
		for p in ports.all:
			p.t = 100 if road.been.has(p.room.index) else -1
		for s: Lesson.Sign in game.lesson.signs:
			s.seen = stage % 2 == 1
		var awake := ports.all.filter(func(p: Ports.Port) -> bool: return p.awake())
		for k in 4 if large else 1:
			var part: float = [1.0, 0.03, 0.25, 0.5][k]              # so much of it she has seen
			if large:
				var on := ports.begins(large).at.x < large.middle()
				road.been[large.index] = Vector2(large.at.x + (0.0 if on else large.w * (1.0 - part)), large.at.x + large.w * (part if on else 1.0))
			for i in awake.size() if "--all" in OS.get_cmdline_user_args() else 1:
				ports.here = awake[(stage + id + k + i) % awake.size()]
				game.here = ports.here.room.index
				game.hero.pos = ports.here.at
				plan.arrange(game.hud)
				seen += 1
				var where := "map %d, %s, stage %d, %.2f of the great place, she is in %s" % [id, window, stage, part, ports.here.room.name]
				_check(where)
				_steer(where)


## Up, down, left and right lead from every one she could choose to every other.
func _steer(where: String) -> void:
	var ports: Ports = game.road.ports
	var list := ports.others(ports.here)
	for from in list:
		var found := {from: true}
		var next: Array = [from]
		while not next.is_empty():
			var one: Ports.Port = next.pop_front()
			for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
				ports.chosen = one
				ports._steers(way)
				if not found.has(ports.chosen):
					found[ports.chosen] = true
					next.append(ports.chosen)
		if found.size() < list.size():
			_note("the keys do not lead to every teleporter", "%s: from %s only to %d of %d" % [where, from.room.name, found.size(), list.size()])
	ports.chosen = null


## The places from the crossing to this dead end.
func _way(p: Ports.Port) -> Array:
	var out := [p.room]
	var one: Room = p.room
	while true:
		var on: Array = one.doors.filter(func(d: Array) -> bool: return d[2] >= 0 and not game.level.rooms[d[2]] in out)
		one = game.level.rooms[on[0][2]]
		if one.crossing:
			return out
		out.push_front(one)
	return out


func _check(where: String) -> void:
	var hud: Hud = game.hud
	var ports: Ports = game.road.ports
	var plan: SmallMap = game.road.plan
	var rounds: Array = plan.asides.map(func(a: SmallMap.Aside) -> Vector2: return plan.spot(hud, a.at) + a.by)
	var size := plan.half + 4.0
	var free := plan.field(hud)
	var lines: Array = plan._lines(plan._stub(plan._box(hud, 1.0), 1.0)).map(func(l: Array) -> Array: return [plan.spot(hud, l[0]), plan.spot(hud, l[1])])
	var mark := SmallMap.MARK * plan._large()
	var you := plan.tag_box(plan.spot(hud, plan._hers()))
	for at: Vector2 in [plan.spot(hud, plan._hers()), you.get_center(), you.position + Vector2(3, 3), you.end - Vector2(3, 3)]:
		if ports.on_map(at):
			_note("a tap on herself leads somewhere", "%s: to %s" % [where, ports.on_map(at).room.name])
	if Pad.holding == "touch":
		var page := Vector2(get_window().size)
		var scale := minf(page.x / hud.size.x, page.y / hud.size.y)
		for b: String in BUTTONS:
			var one: Array = BUTTONS[b]
			var mid: Vector2 = page - Vector2(one[0], one[1]) - Vector2.ONE * one[2] * 0.5
			for at: Vector2 in ports.others(ports.here).map(func(p: Ports.Port) -> Vector2: return plan.spot(hud, p.at)) + rounds + [plan.train_spot(hud)]:
				if ((page - hud.size * scale) * 0.5 + at * scale).distance_to(mid) < one[2] * 0.5:
					_note("something lies under %s" % b, where)
		var stick := Vector2(maxf(STICK.x, notch + 78.0), page.y - STICK.y)
		for p in ports.others(ports.here):
			var said := ports.about(p) + [Hud.TAP]
			for i in 3:
				var at: Vector2 = Hud.UNDER[i]
				if not wide.has([said[i], i]):
					wide[[said[i], i]] = hud._wide(Art.title_font if i == 0 else Art.ui_bold, said[i], int(at.y))
				var long: float = wide[[said[i], i]]
				var line := Rect2((page - hud.size * scale) * 0.5 + Vector2(plan.under(hud) - long * 0.5, at.x - at.y * 0.72) * scale, Vector2(long, at.y * 0.78) * scale)
				if stick.clamp(line.position, line.end).distance_to(stick) < STICK.z:
					_note("words lie under the stick", "%s: %s" % [where, said[i]])
				for b: String in BUTTONS:
					var one: Array = BUTTONS[b]
					var mid: Vector2 = page - Vector2(one[0], one[1]) - Vector2.ONE * one[2] * 0.5
					if mid.clamp(line.position, line.end).distance_to(mid) < one[2] * 0.5:
						_note("words lie under %s" % b, "%s: %s" % [where, said[i]])
	if not free.encloses(you):
		_note("the tag is not in the free part of the picture", "%s: %s" % [where, you])
	if SmallMap._off(you, plan.train_spot(hud), plan.train_spot(hud)) < 26.0:
		_note("the tag lies on the train", where)
	for i in rounds.size():
		var a: SmallMap.Aside = plan.asides[i]
		if SmallMap._off(you, rounds[i], rounds[i]) < size:
			_note("the tag lies on a round picture", "%s: %s" % [where, a.name])
		for one: Vector2 in a.squares(plan.half).map(func(q: Vector2) -> Vector2: return rounds[i] + q):      # what is left to take
			for k in rounds.size():
				if k != i and rounds[k].distance_to(one) < size + 12.0:
					_note("a gold square lies on another round picture", "%s: %s on %s" % [where, a.name, plan.asides[k].name])
			if one.distance_to(plan.train_spot(hud)) < 36.0:
				_note("a gold square lies on the train", "%s: %s" % [where, a.name])
			if SmallMap._off(you, one, one) < 14.0:
				_note("a gold square lies on the tag", "%s: %s" % [where, a.name])
		if a.way != 0.0 and lines.any(func(l: Array) -> bool: return rounds[i].distance_to(Geometry2D.get_closest_point_to_segment(rounds[i], l[0], l[1])) < size + 3.0):
			_note("a round picture lies on a way it does not belong to", "%s: %s" % [where, a.name])
		for k in i:
			if rounds[i].distance_to(rounds[k]) < size * 2.0:
				_note("two round pictures lie over each other", "%s: %s and %s, %.0f" % [where, a.name, plan.asides[k].name, rounds[i].distance_to(rounds[k])])
		if rounds[i].distance_to(plan.train_spot(hud)) < size + 24.0:
			_note("a round picture lies on the train", "%s: %s" % [where, a.name])
		if not free.grow(-size).has_point(rounds[i]):
			_note("a round picture is not in the free part of the picture", "%s: %s at %s" % [where, a.name, rounds[i]])
		if a.port == null:
			_note("a round picture has no teleporter", "%s: %s" % [where, a.name])
			continue
		if a.port != ports.here and a.squares(plan.half).any(func(q: Vector2) -> bool: return ports.on_map(rounds[i] + q * 1.2) != a.port):
			_note("a tap on a gold square leads somewhere else", "%s: %s" % [where, a.name])
		if a.port != ports.here and ports.on_map(rounds[i]) != a.port:
			_note("a tap on a round picture leads somewhere else", "%s: %s" % [where, a.name])
	for p in ports.all:
		if not p.awake() or p == ports.here:
			continue
		var at := plan.spot(hud, p.at - Vector2(0, 1))
		if p.room.role == "train" and ports.on_map(plan.train_spot(hud)) != p:
			_note("a tap on the train does not lead to the teleporter before it", where)
		if SmallMap._off(you, at - Vector2(0, mark.y - mark.x), at + Vector2(0, mark.y - mark.x)) < mark.x:
			_note("the tag lies on a teleporter", "%s: on %s" % [where, p.room.name])
		for i in rounds.size():
			if SmallMap.from_mark(rounds[i], at, mark) < size + mark.x:
				_note("a round picture lies on a teleporter", "%s: %s on %s, %.0f" % [where, plan.asides[i].name, p.room.name, at.distance_to(rounds[i])])
			for one: Vector2 in plan.asides[i].squares(plan.half):
				if SmallMap.from_mark(rounds[i] + one, at, mark) < 14.0 + mark.x:
					_note("a gold square lies on a teleporter", "%s: %s on %s" % [where, plan.asides[i].name, p.room.name])
		if ports.on_map(at) != p:
			_note("a tap on a teleporter leads somewhere else", "%s: %s" % [where, p.room.name])
