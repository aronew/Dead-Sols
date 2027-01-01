extends "res://tests/road.gd"
## The run as it is meant, through all its areas and round again (docs/run.md): is every district the one that was asked for beforehand, in its own colours, with nothing left of
## the one before, does she keep what is hers, and does a new run begin in the city, whole, wherever she dies and whenever somebody asks for one?
##   godot --headless --path game --fixed-fps 60 res://tests/journey.tscn
##   ... -- --part=maps,days              only these:
##        maps     which map comes after how many trains, over many runs, and how strong everybody is there. No picture is needed for that
##        days     the time and the weather of the city while she is in areas that keep their own
##        starts   what a run begins with, for every way to ask for one
##        rounds   two full rounds by train
##        dies     dying in every area, on a train, and while its doors shut
##        again    the key for a new run at every bad moment
##   ... -- --rounds=3                    so many rounds

const CITY := "station"
const RUNS := 300                         ## so many runs are planned for the first part
const OPENS := 4                          ## places that may be opened in one tick of the dark before she is there. More of them, and the picture stands still for long

var run: Run
var road: Road
var parts: PackedStringArray = []
var rounds := 2
var changed := []                         ## how far the picture was open whenever another area came
var burst := 0                            ## the most places that were opened in one tick before the next district was laid out


func _ready() -> void:
	Engine.max_fps = 0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--part="):
			parts = a.get_slice("=", 1).split(",")
		elif a.begins_with("--rounds="):
			rounds = int(a.get_slice("=", 1))
	var all := {"maps": _maps, "days": _days, "starts": _starts, "rounds": _rounds, "dies": _dies, "ends": _ends, "again": _again}
	for p in parts:
		truth("there is a part called %s" % p, all.has(p))
	for p: String in all:
		if parts.is_empty() or parts.has(p):
			var began := Time.get_ticks_msec()
			print("\n-- %s" % p)
			await (all[p] as Callable).call()
			print("      %.0f s" % ((Time.get_ticks_msec() - began) / 1000.0))
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## The game with nothing asked for, but what how does to its run before it is there.
func _opens(how := Callable()) -> void:
	if game:
		game.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	Moves.hers = {"slide": true}
	game = (load("res://main.tscn") as PackedScene).instantiate()
	run = game.run
	if how.is_valid():
		how.call()
	add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	hero = game.hero
	hands = Hands.new()
	hands.game = game
	game.bot = hands
	road = game.road
	Place.run = 0


# ------------------------------------------------------------------ which map comes when
func _maps() -> void:
	var book: Array = Art.read_json("res://district/maps.json").maps
	var own: Array = Art.read_json("res://district/areas.json").maps
	truth("%d maps of the city, and of every other area eight: its two places in both orders, each both ways round" % book.size(), book.size() > 50 and Run.ROUTE.all(_has_all.bind(own)))
	var ids := {}
	for m: Dictionary in book + own:
		ids[int(m.id)] = ids.get(int(m.id), 0) + 1
	truth("no two maps have the same number", ids.values().max() == 1)
	var wrong := {"another map than the one whose places were opened in the dark": 0, "a map of another area": 0, "the same city twice in a row": 0, "the same map of an area twice in a row": 0, "the same place the same way round on the same spot as the time before": 0, "other places than the map has": 0}
	var cities := {}
	for s in RUNS:
		var r := Run.new()
		r.sets_out(Run.ROUTE)
		for life in 2:                                                    # and she dies once on the way: what she has seen counts on
			r.legs = 0
			for k: int in [11, 7][life]:
				r.legs = k
				var dice := hash([s, life, k])
				var asked := {}
				for q: Array in r.needs(dice, k):
					asked[q[0]] = true
				var map := r.map_for(dice, k)
				var where := r.area()
				var before: Array = r.drawn.filter(func(m: Dictionary) -> bool: return m.get("area", CITY) == where)
				r.begin(dice)
				wrong["another map than the one whose places were opened in the dark"] += int(r.layout != map)
				wrong["a map of another area"] += int(r.layout.get("area", CITY) != Run.ROUTE[k % 5] or where != Run.ROUTE[k % 5])
				wrong["the same city twice in a row" if where == CITY else "the same map of an area twice in a row"] += int(not before.is_empty() and before[-1] == r.layout)
				if where != CITY and before:
					wrong["the same place the same way round on the same spot as the time before"] += int(range(2).any(func(i: int) -> bool: return before[-1].rooms[i].name == r.layout.rooms[i].name))
				var level := Level.new()
				if s % 20 == 0:
					r.lay(level)
					for q: Room in level.rooms:
						wrong["other places than the map has"] += int(q.data.place != "" and not asked.has(q.data.place))
				cities[int(r.layout.id)] = true
	for what: String in wrong:
		truth("%d runs, two lives in each, never %s: %d" % [RUNS, what, wrong[what]], wrong[what] == 0)
	truth("sooner or later every map comes: %d of %d" % [cities.size(), book.size() + own.size()], cities.size() > (book.size() + own.size()) * 0.9)
	# ---- how strong they are
	var far := Run.new()
	far.sets_out(Run.ROUTE)
	var room := Room.new("yard_01")
	var says := []
	for k in 11:
		far.legs = k
		says.append(far.far(room))
	truth("so many rooms further on is everybody after each train: %s" % str(says), says == [0, 8, 10, 12, 14, 16, 24, 26, 28, 30, 32])
	room.step = 3.0
	far.legs = 6
	truth("and in the district itself one with every room", far.far(room) == 27)
	truth("every train of a run through all areas counts as a district", range(11).all(func(k: int) -> bool: far.legs = k; return far.behind() == k))
	for how: Array in [["new", ""], ["13", ""], ["", "short"], ["new", "last_stop"]]:       # and without a route nothing is as it is there
		var r := Run.new()
		r.which = how[0]
		if how[1]:
			r.by_hand = [Art.read_json("res://district/%s.json" % how[1])]
		var behind := []
		for k in 4:
			r.legs = k
			room.step = 0.0
			behind.append([r.behind(), r.far(room), r.area()])
		var off := 1 if how[1] == "last_stop" else 0                      # it is nothing but a platform: no district
		truth("--map=%s --plan=%s: five rooms for every district behind her, and all of it is the city: %s" % [how[0], how[1], str(behind)], behind == range(4).map(func(k: int) -> Array: return [maxi(k - off, 0), maxi(k - off, 0) * 5, CITY]))
	for how: Array in [[["harbour", "village"], "new"], [["towers"], "new"], [Run.ROUTE, "30"], [Run.ROUTE, "4,13"]]:
		var r := Run.new()
		r.which = how[1]
		r.sets_out(how[0])
		var had := []
		var same := 0
		for k in 12:
			r.legs = k
			r.begin(k * 77 + 5)
			had.append([r.area(), int(r.layout.id)])
			same += int(k >= how[0].size() and had[k] == had[k - how[0].size()] and not (how[1] == "30" and had[k][0] == CITY))
		truth("--route=%s --map=%s: %s" % [",".join(PackedStringArray(how[0])), how[1], str(had.slice(0, 7))], same == 0 and range(12).all(func(k: int) -> bool: return had[k][0] == how[0][k % how[0].size()]) \
				and (how[1] == "new" or had.all(func(q: Array) -> bool: return q[0] != CITY or str(q[1]) in how[1].split(","))))
	var one := Run.new()
	one.first = 30
	one.which = "4,30"
	one.sets_out(Run.ROUTE)
	one.begin(9)
	var begins := int(one.layout.id)
	one.legs = 5
	one.begin(10)
	truth("--first=30 --map=4,30: it begins with 30, and the second time the city is the other one (%d, %d)" % [begins, int(one.layout.id)], begins == 30 and int(one.layout.id) == 4)


## Every area but the city has all the maps its two places can make: both orders, and each of them both ways round.
func _has_all(area: String, own: Array) -> bool:
	if area == CITY:
		return true
	var names := {}
	for m: Dictionary in own.filter(func(q: Dictionary) -> bool: return q.area == area):
		var two: Array = m.rooms.slice(0, 2).map(func(r: Dictionary) -> String: return String(r.name))
		names[" ".join(PackedStringArray(two))] = m.rooms.size() == 3 and m.rooms[2].name == "platform" and String(two[0]).trim_suffix("~") != String(two[1]).trim_suffix("~")
	return names.size() == 8 and names.values().all(func(q: bool) -> bool: return q)


# ------------------------------------------------------------------ the day of the city
func _days() -> void:
	var h := Hours.new()
	h.open(CITY)
	_passes(h, 200.0)
	var was := _day(h)
	for round_ in 2:
		for a: String in Run.ROUTE.slice(1):
			h.open(a)
			var stay: Dictionary = h.stay
			truth("%s keeps its own hour and weather: %.1f, %.0f" % [a, h.time, h.rain], not stay.is_empty() and h.time == float(stay.from) and h.rain == float(stay.weather))
			_passes(h, 40.0)
		h.open(CITY)
		truth("the city goes on where she left it: %s" % str(_day(h)), _day(h) == was)
		_passes(h, 60.0)
		truth("  and so does its day: %s" % str(_day(h)), h.time != was[0] and h.stay.is_empty() and h.left < 300.0)
		was = _day(h)
	h.open("harbour")                                                      # a new run is asked for in the dark behind the train: twice another area within one second
	h.open(CITY)
	truth("  and also if she never gets out in the next area", _day(h) == was)
	# ---- somebody says what time it is, or how the weather is
	for told: Vector2 in [Vector2(18.5, -1), Vector2(-1, 0), Vector2(-1, 1), Vector2(9.0, 1)]:
		h = Hours.new()
		h.told = told
		h.open(CITY)
		_passes(h, 30.0)
		var weather := _day(h).slice(1)
		var good := true
		for a: String in Run.ROUTE.slice(1) + [CITY]:
			h.open(a)
			good = good and (told.x < 0.0 or h.time == told.x) and (told.y < 0.0 or (h.rain == told.y and h.falling == (told.y > 0.5)))
			if a != CITY:
				_passes(h, 30.0)
		truth("--hour=%.1f --weather=%.0f: every area begins with that" % [told.x, told.y], good)
		if told.y < 0.0:
			truth("  and the weather of the city is its own again, and changes: %s, it was %s" % [str(_day(h)), str(weather)], _day(h).slice(1) == weather and h.left < 300.0)


func _passes(h: Hours, seconds: float) -> void:
	for k in int(seconds * 60.0):
		h.tick()


func _day(h: Hours) -> Array:
	return [snappedf(h.time, 0.001), h.falling, snappedf(h.left, 0.01), snappedf(h.clouds, 0.001), snappedf(h.rain, 0.001), snappedf(h.wet, 0.001)]


# ------------------------------------------------------------------ what a run begins with
func _starts() -> void:
	await _opens()
	truth("nothing is asked for: the city, a map of its own, all areas, katana and red SMG, no gold", Array(run.route) == Run.ROUTE and run.which == "new" and road != null and Place.area == CITY and game.level.rooms[0].name == "station_01" and _plain())
	truth("  she has no slide yet, and one of the small rooms is where she gets it", not Moves.has("slide") and game.level.rooms.filter(func(r: Room) -> bool: return r.bare() == Run.EARNED).size() == 1)
	var poured := Drinks.LIST.keys().filter(func(id: String) -> bool: return not Drinks.LIST[id].later or Shop.pours(id))
	truth("  nobody has paid Momo yet: nine drinks can come, two flasks, and only three other weapons lie in the cases", Shop.on and not game.drinks.all and poured.size() == 9 and Shop.flasks() == 2 and Shop.weapons(Arm.SWORDS).size() + Shop.weapons(Arm.GUNS).size() == 5)
	_whole("  ")
	var first := int(run.layout.id)
	await _opens(func() -> void: run.which = str(first); run.route = PackedStringArray(Run.ROUTE))
	truth("--route=all --map=%d: the same run, but this map" % first, int(run.layout.id) == first and run.which == str(first) and Array(run.route) == Run.ROUTE and not Moves.has("slide"))
	await _opens(func() -> void: run.route = PackedStringArray(["harbour", "village"]))
	truth("--route=harbour,village: it begins in the harbour, with its hour (%.1f)" % game.hours.time, Place.area == "harbour" and run.layout.area == "harbour" and game.hours.time == float(game.hours.stay.from) and _plain())
	_whole("  ")
	await _opens(func() -> void: run.fixed = PackedStringArray(["..."]))
	truth("--rooms=...: the endless run through single rooms, from the station on: %s" % str(game.level.rooms.map(func(r: Room) -> String: return r.name)), road == null and run.route.is_empty() and game.level.rooms[0].name == "station_01" and game.level.rooms.size() == 3 and Moves.has("slide") and not game.drinks.all)
	truth("  and the station is there to be seen", game.level.rooms.all(func(r: Room) -> bool: return game.scenery.stock.has(r.data.place)))
	var rooms := []
	for i in 12:                                                            # on it goes, room after room
		var r: Room = game.level.rooms[i]
		rooms.append(r.bare())
		alone()
		hero.spawn(r.out(1.5, r.left))
		step(3)
	truth("  it goes on for ever: %s" % str(rooms), game.level.rooms.size() == 14 and rooms.slice(1).all(func(n: String) -> bool: return n in Run.ROOMS))
	game.restart()
	truth("  and a new run begins at the station again", game.level.rooms[0].name == "station_01" and game.here == 0)
	await _opens(func() -> void: run.fixed = PackedStringArray(["train"]))
	truth("--rooms=train: she is in the train, and nothing else was asked for", run.riding and run.route.is_empty() and Place.area == CITY and game.level.rooms[0].name == "train_01")
	await _opens(func() -> void: run.fixed = PackedStringArray(["train"]); run.route = PackedStringArray(Run.ROUTE))
	truth("--rooms=train --route=all: she is in the train behind the city", run.riding and road != null and Place.area == CITY and run.legs == 0)
	changed.clear()
	_rides_on()
	truth("  it takes her to %s" % Place.area, not run.riding and Place.area == Run.ROUTE[1] and run.legs == 1)
	_whole("  ")
	_boards()
	_shines_in()
	_until_dark()
	_asks()
	_comes_back()
	truth("  a new run begins in it again, in the light of the city (%s)" % Place.area, run.riding and Place.area == CITY and run.legs == 0)
	truth("  another area only comes while the picture is shut", changed.all(func(q: float) -> bool: return q == 0.0))


# ------------------------------------------------------------------ all of it, round and round
func _rounds() -> void:
	await _opens()
	Moves.learn("slide")
	var maps := {}
	var had := []
	var best := 0
	var places := 0
	var nodes := {}
	var city: Array = []
	var glasses := []
	game.met["tech"] = true
	for k in rounds * Run.ROUTE.size() + 1:
		var where: String = Run.ROUTE[k % Run.ROUTE.size()]
		var fifth := k / Run.ROUTE.size()
		var gold: int = [0, 333, 40, 1210][k % 4]
		truth("district %d: %s, map %d" % [k + 1, where, int(run.layout.id)], Place.area == where and run.area() == where and run.layout.get("area", CITY) == where and run.legs == k)
		_whole("  ")
		if maps.has(where):
			truth("  not the map it had the last time (%d)" % maps[where], maps[where] != int(run.layout.id))
		maps[where] = int(run.layout.id)
		var strong: int = k / 5 * 16 + [0, 8, 10, 12, 14][k % 5]                # eight for the city and two for every other area behind her
		var many: int = game.due.size() + game.mobs.size()
		truth("  %d enemies, and all of them are %d rooms further on" % [many, strong], many > 0 and _strong(strong))
		if where == CITY and city:
			var now := _day(game.hours)
			truth("  the day goes on where she left it: %s, %s" % [str(city), str(now)], absf(now[0] - city[0]) < 0.1 and now[1] == city[1] and absf(now[2] - city[2]) < 2.0 and absf(now[4] - city[4]) < 0.1)
		elif where != CITY:
			truth("  it is %.1f o'clock there" % game.hours.time, absf(game.hours.time - float(game.hours.stay.from)) < 0.05)
		if k > 0:
			truth("  over it stands its name: %s" % game.hud.arrived, game.hud.arrived == Run.CALLED[where])
			truth("  she still has everything: %s" % str(_hers()), _hers() == had and game.met.has("tech"))
			truth("  and is rested", hero.hp == hero.hp_max and hero.flasks == 2)
		for r: Room in game.level.rooms:                                   # she comes through every room of it
			alone()
			var door: Array = r.doors[0] if r.doors[0][1] >= 0 else r.doors[1]      # some have only one. In a crossing that turns back both of them are on the same side
			hero.spawn(r.out(4.0 if door[0] == 0 else r.w - 4.0, door[1]))
			step(2)
			places += int(not r.crossing and r.role not in ["find", "train"])
			if game.here != r.index:
				truth("  she is in %s and not in %s at %s, she stands at %s" % [r.name, game.level.rooms[game.here].name, str(r.at), str(hero.pos)], false)
		best = maxi(best, places - 1)
		truth("  %d places so far, and that is the best run (%d)" % [places, game.farthest + 1], road.places == places and game.farthest == places - 1 and game.best == best)
		await get_tree().process_frame
		await get_tree().process_frame
		nodes[k] = Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
		if k == rounds * Run.ROUTE.size():
			break
		# ---- the train
		alone()
		road.gold.purse.has = gold
		hero.sword.plus = mini(k, 2)
		hero.gun.plus = mini(k / 2, 2)
		if k == 3:
			hero.take_up("giant", true, true, 1)
			hero.take_up("laser", true, false, 2)
		changed.clear()
		in_light = 0
		burst = 0
		longest = 0.0
		_boards()
		_shines_in()
		truth("  the train is in the light of %s, and nobody waits in it" % where, run.riding and Place.area == where and run.area() == where and run.legs == k and game.mobs.is_empty() and game.due.is_empty() and changed.is_empty())
		_whole("  ")
		if k < Drinks.RIDES:
			glasses.append(game.bar.tray()[0])
			game.drinks.take(glasses[-1])
		had = _hers()
		_until_dark()
		if where == CITY:
			city = _day(game.hours)
		_rides_on()
		truth("  another area comes once, while the picture is shut: %s" % str(changed), changed == [0.0])
		truth("  its places are opened in the dark (in the light: %d), at most %d in one tick before she is there. The longest took %.0f ms" % [in_light, burst, longest], in_light == 0 and burst <= OPENS)
		truth("  the train counts once", run.legs == k + 1)
	truth("three glasses on three rides, and hers to the end: %s" % str(glasses), glasses.size() == mini(3, rounds * 5) and Array(game.drinks.had) == glasses)
	var grows := range(5, nodes.size()).map(func(k: int) -> float: return nodes[k] / nodes[k - 5])
	truth("nothing piles up from one round to the next: nodes %s" % str(nodes.values()), grows.max() < 1.25)


# ------------------------------------------------------------------ dying
func _dies() -> void:
	await _opens()
	for k in 7:
		var where: String = Run.ROUTE[k] if k < 5 else ["a train", "a train that is about to leave"][k - 5]
		_gets_to(k if k < 5 else 2)
		_has_much()
		var best: int = game.best
		var far: int = road.places
		if k == 5:
			_boards()
			hero.hurt(500.0, 1.0, hero.pos)
			truth("once its doors have shut nobody hurts her", hero.hp == 33.0)
			_shines_in()
		elif k == 6:
			_stands_in_it()
			seen(Train.BOARD / 2)
		var area: String = Place.area
		var had := int(run.layout.get("id", 0))
		var last: int = int(run.drawn.filter(func(m: Dictionary) -> bool: return not m.has("area"))[-1].id)
		changed.clear()
		in_light = 0
		burst = 0
		game.frozen = 0
		while hero.state != Hero.S.DEAD:
			hero.safe = 0
			hero.hurt(500.0, 1.0, hero.pos)
			seen()
		truth("she dies in %s, map %d, with %s" % [where, had, str(_hers())], hero.state == Hero.S.DEAD and game.ending > 0 and not game.goes_on)
		truth("  %d places, and it says so in the light of %s" % [game.farthest + 1, area], game.farthest == far - 1 and game.best == maxi(best, far - 1) and Place.area == area)
		_comes_back()
		_new_run("  ")
		truth("  another city than the last one (%d, %d)" % [last, int(run.layout.id)], int(run.layout.id) != last)
		truth("  another area only comes while the picture is shut: %s. Opened in the light: %d, in one tick of the dark: %d" % [str(changed), in_light, burst], changed == ([] if area == CITY else [0.0]) and in_light == 0 and burst <= OPENS)
		truth("  the best run stays: %d" % (game.best + 1), game.best == maxi(best, far - 1))
		truth("  what she has learned stays hers", Moves.has("slide") == (k >= 2))
		if k == 1:
			Moves.learn("slide")
			truth("  she still lacked the slide, and there is a room for it again", game.level.rooms.any(func(r: Room) -> bool: return r.bare() == Run.EARNED))
		await get_tree().process_frame


# the left end of an area is open: nobody goes out there, but what flies does
func _ends() -> void:
	await _opens()
	Moves.learn("slide")
	for k in range(1, 5):
		_gets_to(k)
		var r: Room = game.level.rooms[0]
		var from := r.out(1.9, r.left - 1.3)
		var row: int = r.at.y + r.left - 2
		truth("%s: her shots fly on over its open end, and stop in the floor" % r.name, game.hers.reaches(from, Vector2.LEFT, 20.0) == INF and game.hers.reaches(from, Vector2(-0.6, 0.8), 20.0) < 2.0)
		truth("  so do blood and splinters", not game.bare.solid(r.at.x, row) and not game.bare.solid(1, row))
		truth("  she and everybody else stop there", game.level.solid(r.at.x, row) and game.hers.solid(r.at.x, row) and absf(game.level.first_solid(from, Vector2.LEFT, 8.0).x - r.at.x - 1.0) < 0.05)
		hero.stand_at(r.out(1.0 + hero.half, r.left))
		game.drinks.take("rebound")
		hero.wall = -1
		truth("  and nobody kicks off the air", not game.drinks.of("rebound")._is_wall())
	_gets_to(0)
	truth("the city has a wall there", game.level.past == Vector2i.ZERO and game.bare.grid == game.level.grid)


# ------------------------------------------------------------------ the key for a new run
func _again() -> void:
	await _opens()
	Moves.learn("slide")
	for k in 5:
		_gets_to(k)
		await _begins_anew("in %s" % Run.ROUTE[k])
	var moments := {
		"while the doors of the train shut": func() -> void: pass,
		"in the dark before the train": func() -> void: until_seen(func() -> bool: return game.ending == 1 and not game.to_open.is_empty()),
		"on the train": func() -> void: _shines_in(),
		"with Kuri's cards open": _at_kuris,
		"with Nagi's cards open": _at_nagis,
		"in the doorway of the train": func() -> void: _shines_in(); until_seen(func() -> bool: return game.ride.out == 3, 1500),
		"while the picture closes": func() -> void: _shines_in(); until_seen(func() -> bool: return game.goes_on and game.ending == 10, 1500),
		"in the last tick before the dark is asked what comes": func() -> void: _shines_in(); until_seen(func() -> bool: return game.goes_on and game.ending == 1 and not game.looked, 1500),
		"in the dark, when the next area has just come": func() -> void: _until_dark(); seen(1),
		"in the dark, when half of it is open": func() -> void: _until_dark(); seen(1); seen(game.to_open.size() / 2),
		"in the last tick of the dark": func() -> void: _until_dark(); seen(1); until_seen(func() -> bool: return game.to_open.size() <= 1),
		"in the first tick of the next district": func() -> void: _rides_on(),
	}
	for legs: int in [0, 2, 4]:                                             # out of the city, between two others, and back into the city
		for how: String in moments:
			if legs == 2 and not how.contains("dark"):                     # there it is as in the city
				continue
			_gets_to(legs)
			_has_much()
			_boards()
			(moments[how] as Callable).call()
			await _begins_anew("after %s, %s" % [Run.ROUTE[legs], how])
	# ---- with the map of a teleporter open, and inside one
	for how: String in ["with the map of a teleporter open", "inside a teleporter"]:
		_gets_to(0)
		_has_much()
		var end: Ports.Port = road.ports.all.filter(func(q: Ports.Port) -> bool: return q.home != null)[0]
		_wakes(end, end.home)
		hero.stand_at(end.home.at)
		step(20)
		hands.take = true
		step(4)
		if how.begins_with("inside"):
			step(Ports.EARLY)
			hands.take = true
			step(20)
		truth("%s: it is" % how, road.ports.choosing if how.begins_with("with") else road.ports.busy())
		await _begins_anew(how)
	# ---- she has just died, and in the dark after that. And the key again and again, as somebody presses it who is angry
	_gets_to(3)
	hero.safe = 0
	while hero.state != Hero.S.DEAD:
		hero.hurt(500.0, 1.0, hero.pos)
		seen()
	seen(40)
	await _begins_anew("after she has died")
	_gets_to(1)
	_boards()
	_until_dark()
	seen(2)
	var n := 0
	while (not _there() or n < 3) and n < 400:
		if n % 8 == 0:
			_asks()
		else:
			seen()
		n += 1
		if n > 60 and _there():
			break
	truth("again and again, every eight ticks: it is there after %d ticks" % n, n < 200)
	until_seen(_there)
	_new_run("  ")


func _begins_anew(when: String) -> void:
	var last: int = int(run.drawn.filter(func(m: Dictionary) -> bool: return not m.has("area"))[-1].id)
	changed.clear()
	in_light = 0
	burst = 0
	_asks()
	var ticks := _comes_back()
	truth("the key for a new run %s: it is there after %d ticks" % [when, ticks], ticks < 200)
	_new_run("  ")
	truth("  another city than the last one (%d, %d), opened in the dark (in the light: %d), at most %d places in one tick" % [last, int(run.layout.id), in_light, burst], int(run.layout.id) != last and in_light == 0 and burst <= OPENS and changed.all(func(q: float) -> bool: return q == 0.0))
	await get_tree().process_frame


# ------------------------------------------------------------------ what she does
## As in road.gd, and it is written down how far the picture was open when another area came, and how much was opened in one tick.
func seen(n := 1) -> void:
	for i in n:
		var area: String = Place.area
		var open := _opened()
		var here: Array = [run.legs, run.riding, game.level.rooms[0]]
		super(1)
		if Place.area != area:
			changed.append(snappedf(game.hud.iris, 0.01))
		if here == [run.legs, run.riding, game.level.rooms[0]]:
			burst = maxi(burst, _opened() - open)


## So many places have been opened since the game began, whether they are still there or not.
func _opened() -> int:
	return game.scenery.get_child_count()


func until_seen(yes: Callable, n := 400) -> bool:
	for i in n:
		if yes.call():
			return true
		seen()
	return yes.call()


## She has just got out of so many trains. The rides that led there are for the other parts.
func _gets_to(legs: int) -> void:
	if run.legs > 0 or run.riding or legs == 0 and not _there():
		game.restart()
	if legs > 0:
		run.legs = legs
		game.start(true)
	seen(80)
	alone()


## In the train at the end of the road. It waits for her.
func _stands_in_it() -> void:
	alone()
	var t: Room = game.level.rooms.filter(func(r: Room) -> bool: return r.role == "train")[0]
	var has: Array = [hero.hp, hero.flasks]
	put(t, float(t.data.train[0]) + 4.0, t.left)
	hero.hp = has[0]
	hero.flasks = has[1]
	game._picture_to_her()


## And its doors have shut.
func _boards() -> void:
	_stands_in_it()
	until_seen(func() -> bool: return game.train.rides(), 90)
	seen(3)


## Until the picture opens in it.
func _shines_in() -> void:
	until_seen(func() -> bool: return run.riding and game.hud.iris > 0.5, 600)


## Through it and out at its door, until the picture is shut and the next thing is to be opened.
func _until_dark() -> void:
	if not run.riding:
		_shines_in()
	until_seen(func() -> bool: return game.goes_on and game.ending == 1, 1500)


## Until the next district lies there.
func _rides_on() -> void:
	until_seen(func() -> bool: return not run.riding and game.ending == 0, 2000)


func _at_kuris() -> void:
	_shines_in()
	road.gold.purse.has = 900
	hands.walks_on = false
	hero.spawn(road.forge.foot if road.forge.foot != Vector2.INF else hero.pos)
	hero.stand_at(road.forge.anvil - Vector2(Forge.STANDS, 0))
	until_seen(func() -> bool: return road.forge.at_hand, 120)
	hands.take = true
	seen(6)
	truth("Kuri's cards are open", road.forge.open)
	hands.walks_on = true


func _at_nagis() -> void:
	_shines_in()
	hands.walks_on = false
	hero.stand_at(game.bar.foot - Vector2(Bar.STANDS, 0))
	until_seen(func() -> bool: return game.bar.at_hand, 120)
	hands.take = true
	seen(6)
	truth("Nagi's cards are open", game.bar.open)
	hands.walks_on = true


## R goes down for one tick.
func _asks() -> void:
	game.bot = null
	_key(KEY_R, true)
	seen()
	_key(KEY_R, false)
	game.bot = hands


## Is a district there, and the picture opens?
func _there() -> bool:
	return game.ending == 0 and hero.state != Hero.S.DEAD and game.hud.iris_goal == 1.0 and not game.goes_on


func _comes_back() -> int:
	for i in 600:
		if _there():
			return i
		seen()
	return 600


## She has something of everything.
func _has_much() -> void:
	road.gold.purse.has = 777
	hero.sword.plus = 1
	hero.gun.plus = 2
	hero.hp = 33.0
	hero.flasks = 0
	game.met["tech"] = true
	if game.drinks.had.is_empty():
		game.drinks.take("pinwheel")


# ------------------------------------------------------------------ how it is then
func _hers() -> Array:
	return [hero.sword.name, hero.sword.plus, hero.gun.name, hero.gun.plus, road.gold.purse.has, Array(game.drinks.had)]


func _plain() -> bool:
	return _hers() == ["katana", 0, "smg", 0, 0, []]


## The city, from its beginning, and she as she always begins.
func _new_run(t: String) -> void:
	truth("%sa new run: the city, with nothing she had: %s" % [t, str(_hers())], run.legs == 0 and Place.area == CITY and not run.layout.has("area") and not run.riding and not game.train.rides() and _plain() and game.met.is_empty() and game.level.rooms[0].name == "station_01" and game.here == 0)
	truth("%s  she stands there, alive, seen and rested, and counts from one again (%d, %d)" % [t, road.places, game.farthest], hero.state == Hero.S.MOVE and hero.visible and hero.hp == hero.hp_max and hero.flasks == 2 and hero.deep == 0.0 and road.places == 1 and game.farthest == 0 and game.frozen == 0 and not road.ports.choosing and not road.ports.busy() and not road.forge.open and not game.bar.open)
	truth("%s  everybody is as strong as in the beginning" % t, _strong(0))
	_whole(t + "  ")


## Is everybody as strong as so many rooms further on than his own room? The one who guards the slide always is as he is.
func _strong(on: int) -> bool:
	var fits := func(tier: float, r: Room) -> bool: return absf(tier * Run.PART - on - roundi(r.step)) < 0.01
	return game.due.all(func(q: Array) -> bool: return q[1].has("guards") or fits.call(q[1].tier, game.level.rooms[q[0]])) \
			and game.mobs.all(func(m: Mob) -> bool: return m.bounds != Vector2.ZERO or fits.call((m.power - 1.0) / 0.18, game.level.rooms[m.room]))


## Everything the level needs is open, nothing else is, and all of it wears the colours of this area.
func _whole(t: String) -> void:
	game.scenery.look(game.cam, game.view, 1.0 / 60.0)
	var stock: Dictionary = game.scenery.stock
	var asked := {}
	for q: Array in run.scenes(game.level) + game.scenery.common_places():
		if FileAccess.file_exists("res://art/%s/place.bin" % q[0]):
			asked[q[1]] = true
	var lacks := asked.keys().filter(func(n: String) -> bool: return not stock.has(n) and not (n.begins_with("slide_") and n.ends_with(" 1")))      # a sign that hangs already is asked for twice
	var more := stock.keys().filter(func(n: String) -> bool: return not asked.has(n))
	var foreign := []
	for n: String in stock:
		for m: ShaderMaterial in (stock[n] as Place).looks:
			var pal: Variant = m.get_shader_parameter("pal")
			if pal != null and not game.scenery.pals.values().has(pal) and not foreign.has(n):
				foreign.append(n)
	var papers := []
	for f: String in game.scenery.pals:
		var whose := f.get_slice("/", 3)
		if whose != Place.area and whose in Run.ROUTE:
			papers.append(f)
	truth("%s%d places are open. Missing: %s. Left over: %s. In the colours of another area: %s %s" % [t, stock.size(), lacks, more, foreign, papers], lacks.is_empty() and more.is_empty() and foreign.is_empty() and papers.is_empty())
	truth("%sits sky is %s's" % [t, Place.area], game.hours.lines == Art.read_json("res://art/%s/day.json" % Place.area))
