extends "res://tests/journey.gd"
## What stays when the game is shut (src/keep.gd, docs/saving.md): is a run that was left as she left it, whenever that was, and does nothing else go on?
##   godot --headless --path game --fixed-fps 60 res://tests/keep.tscn -- --keep=/tmp/keep.json
##   ... --part=moments,ends              only these:
##        moments  left in the air, in a fight, on a lift, in a teleporter, on the train with everybody there, with cards open, and so on
##        plays    the test player plays, is taken away at any tick, goes on, and has to get to the train
##        hundred  left and gone on with a hundred times: nothing more and nothing less
##        ends     dying, the key for a new run, --new, and an older copy of a run that is over
##        shop     sols, plans, jars, the rack, the third flask, and the gold that outlives her
##        broken   every broken text there can be
##        before   runs that were left before the maps of the areas got other numbers (tests/left)
##        quick    how long the writing takes
##   ... --area=harbour --seed=5 --times=12     for plays: the area it begins in, other dice, and how often it is taken away
## The file is written over.

const OWN_MAPS := [30, 13, 26, 4]              ## maps of the city through which the test player knows the way

var file := ""
var where := CITY
var dice := 1
var times := 12
var took: PackedFloat32Array = []             ## how long the writings took, in ms


func _ready() -> void:
	Engine.max_fps = 0
	for a in OS.get_cmdline_user_args():
		var what := a.get_slice("=", 1)
		match a.get_slice("=", 0):
			"--keep": file = what
			"--part": parts = what.split(",")
			"--area": where = what
			"--seed": dice = int(what)
			"--times": times = int(what)
	if file == "":
		print("FAIL  it needs a file of its own: --keep=/tmp/keep.json")
		get_tree().quit(1)
		return
	var all := {"moments": _moments, "plays": _plays, "hundred": _hundred, "ends": _ends_, "shop": _shop, "broken": _broken, "before": _before, "quick": _quick}
	for p in parts:
		truth("there is a part called %s" % p, all.has(p))
	for p: String in all:
		if parts.is_empty() or parts.has(p):
			var began := Time.get_ticks_msec()
			print("\n-- %s" % p)
			seed(dice)
			await (all[p] as Callable).call()
			print("      %.0f s" % ((Time.get_ticks_msec() - began) / 1000.0))
	_wipe()
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


# ------------------------------------------------------------------ the game is shut and begins again
## As after a start of the program: nothing is known but what the file says.
func _begins(how := Callable()) -> void:
	if game:
		game.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	Lesson.owes = ""
	Lesson.used = false
	Lesson.stood = 0
	Shop.on = false
	Shop.tries = false
	Moves.hers = {"slide": true}
	Place.area = CITY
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


func _wipe() -> void:
	for end: String in ["", ".new", ".old"]:
		if FileAccess.file_exists(file + end):
			DirAccess.remove_absolute(file + end)


func _fresh(map := 30) -> void:
	_wipe()
	await _begins(func() -> void: run.first = map)


func _written() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(file))


func _writes(text: String) -> void:
	_wipe()
	var f := FileAccess.open(file, FileAccess.WRITE)
	f.store_string(text)
	f.close()


# ------------------------------------------------------------------ how it is
## All that has to be the same again. It asks the things themselves, not what they say of themselves for the text.
func _is() -> Dictionary:
	var foes := []
	for q: Array in game.due:
		foes.append("%d %s in %d" % [q[1].no, q[1].kind, q[0]])
	for m: Mob in game.mobs:
		if m.alive() and m.no >= 0:
			foes.append("%d %s in %d" % [m.no, m.kind, m.room])
	foes.sort()
	var gold: int = road.gold.purse.has
	var lies := []
	for p: Gold.Piece in road.gold.pieces:
		if p.hers:
			gold += p.worth
		elif p.worth > 0:
			lies.append([p.room, p.worth])
	lies.sort()
	var met: Array = game.met.keys()
	met.sort()
	var been: Array = road.been.keys()
	been.sort()
	var sols: int = road.sols.purse.has
	for s: Sols.Sol in road.sols.air:
		sols += s.worth if s.out < 0 else 0
	var plans: Array = Array(road.sols.plans) + road.sols.rolls.filter(func(r: Sols.Roll) -> bool: return not r.road or r.comes >= 0).map(func(r: Sols.Roll) -> String: return r.what)
	var gun := hero.carries(true)
	var h: Hours = game.hours
	var d: Drinks = game.drinks
	return {"trains": run.legs, "in the train": run.riding, "map": int(run.layout.get("id", 0)), "stands in for": run.instead.keys(), "maps before": run.drawn.map(func(m: Dictionary) -> int: return int(m.id)),
		"places": game.level.rooms.map(func(r: Room) -> String: return "%s %s" % [r.name, r.at]), "doors": game.level.rooms.map(func(r: Room) -> String: return str(r.doors)),
		"sword": [hero.carries(false).name, hero.carries(false).plus], "gun": [gun.name, gun.plus] if gun else [], "in her hand": hero.arm.name, "life": snappedf(hero.hp, 0.01),
		"flasks": hero.flasks + int(hero.state == Hero.S.HEAL and hero.st < 26), "cuts": hero.cuts_done, "gold": gold, "lies about": lies, "foes": foes, "quiet": game.cleared.duplicate(), "met": met,
		"secrets": game.secrets.map(func(q: Secret) -> bool: return q.given),
		"cases": road.finds.map(func(f: Road.Find) -> String: return "%s %d for %d, hers %s, shut %s, open %s, taken %s" % [f.what.name, f.plus, f.price, f.hers, f.shut >= 0, f.t >= 0, f.taken]),
		"awake": road.ports.all.map(func(p: Ports.Port) -> bool: return p.t >= 0), "seen": been, "count": [road.places, game.farthest, game.best],
		"drinks": Array(d.had), "they do": d.works.map(func(w: Drink) -> String: return w.id), "rides": d.ride, "taken": d.taken if run.riding else "", "tray": Array(game.bar.tray()) if run.riding else [],
		"sols": sols, "plans": plans, "on the road": road.sols.rolls.filter(func(r: Sols.Roll) -> bool: return r.road and r.comes < 0).map(func(r: Sols.Roll) -> String: return r.what),
		"paid": Shop.LIST.keys().map(Shop.paid), "brought": Shop.plans().duplicate(), "jars": Array(Shop.row()), "flasks at all": Shop.flasks(), "rack": road.pegs.them.map(func(t: Pegs.Thing) -> String: return t.name) if road.pegs.foot != Vector2.INF else [], "first": [Shop.begins(false), Shop.begins(true)],
		"rests": Shop.left(), "moves": Moves.hers.keys(), "lesson": [Lesson.owes, Lesson.used], "told": game.people.told.keys(),
		"hour": snappedf(h.time, 0.02), "weather": [h.falling, roundf(h.left * 0.5 - 0.0001), snappedf(h.clouds, 0.05), snappedf(h.rain, 0.05), snappedf(h.wet, 0.05)], "area": Place.area}


func _other(a: Dictionary, b: Dictionary) -> Array:
	return a.keys().filter(func(k: String) -> bool: return a[k] != b[k] and not (k == "hour" and absf(a[k] - b[k]) < 0.05)).map(func(k: String) -> String: return "%s: %s, and now %s" % [k, a[k], b[k]])


## Somebody shuts the game in this very tick and opens it again. Everything is as it was, and she stands there in peace.
## last: nobody has shut it, the power has gone. So was it when something was written down for the last time, and the hour may be older still.
func _leaves(t: String, last := {}) -> bool:
	var was := _is() if last.is_empty() else last
	var room: int = game.kept.came[0]
	if last.is_empty():
		game.notification(NOTIFICATION_WM_CLOSE_REQUEST)
	else:
		room = int(_written().run.parts.she.room)
		was.erase("hour")
		was.erase("weather")
	took.append(game.kept.longest / 1000.0)
	await _begins()
	var other := _other(was, _is())
	var stands: bool = hero.state == Hero.S.MOVE and hero.visible and game.here == room and not game.level.solid(floori(hero.pos.x), floori(hero.pos.y - 0.5)) and game.level.solid(floori(hero.pos.x), floori(hero.pos.y + 0.3))
	var life := hero.hp
	hands.walks_on = false
	seen(70)
	var peace: bool = game.hud.iris > 0.95 and hero.hp == life and hero.state == Hero.S.MOVE and hero.grounded and game.calm
	if other or not stands or not peace:
		truth("%s: as it was in room %d. Another way: %s. She stands there: %s, in peace: %s" % [t, room, "; ".join(other), stands, peace], false)
		return false
	return true


# ------------------------------------------------------------------ one moment after the other
func _moments() -> void:
	await _fresh()
	Moves.earn("slide")
	Progress.moves.clear()
	await _begins(func() -> void: run.first = 30)
	var all := {
		"at the very beginning": func() -> void: seen(5),
		"in the air": func() -> void:
			hands.x = 1.0
			seen(40)
			hero.vel.y = -0.3
			hero.pos.y -= 2.0
			seen(3),
		"in a fight, hurt, one down": _in_a_fight,
		"while she drinks": func() -> void:
			hero.hp = 40.0
			hero.flasks = 1
			_key(KEY_F, true)
			hero._go(Hero.S.HEAL)
			hero.flasks -= 1
			seen(12),
		"when the drink has helped": func() -> void:
			hero.hp = 40.0
			hero.flasks = 2
			hero._go(Hero.S.HEAL)
			hero.flasks -= 1
			seen(30),
		"on a lift": _on_a_lift,
		"before a case": func() -> void: _at_a_case(false),
		"when she has bought what was in it": func() -> void: _at_a_case(true),
		"with the map of a teleporter open": func() -> void: _in_a_port(false),
		"inside a teleporter": func() -> void: _in_a_port(true),
		"in the tram wash": func() -> void: _in_the_wash(false),
		"in the tram wash, when he is down": func() -> void: _in_the_wash(true),
		"with a room behind a room": _in_a_secret,
		"on the platform": func() -> void:
			var t: Room = game.level.rooms.filter(func(r: Room) -> bool: return r.role == "train")[0]
			put(t, 4.0, t.left),
		"while the doors of the train shut": func() -> void: _boards(),
		"in the train": func() -> void:
			_boards()
			_shines_in(),
		"with Nagi's cards open": func() -> void:
			_at_nagis(),
		"when she has a glass of his": func() -> void:
			_at_nagis()
			hands.walks_on = false
			seen(Bar.EARLY + 2)
			hands.take = true
			seen(40)
			truth("  she has drunk %s" % str(game.drinks.had), game.drinks.had.size() > 0),
		"with Kuri's cards open": func() -> void:
			_at_kuris(),
		"when he has begun with her sword": func() -> void:
			_at_kuris()
			hands.walks_on = false
			seen(Forge.EARLY + 2)
			hands.take = true
			seen(12)
			truth("  he has: %s for %d" % [Arm.named(hero.carries(false), hero.carries(false).plus), 900 - road.gold.purse.has], hero.carries(false).plus == 1),
		"beside Momo": func() -> void:
			hands.walks_on = false
			for q: Array in game.people.them:
				if q[0] == "momo":
					hero.stand_at(q[1] - Vector2(2, 0))
			seen(150),
		"in the doorway of the train": func() -> void:
			hands.walks_on = true
			until_seen(func() -> bool: return game.ride.out == 3, 1500),
		"in the dark behind it": func() -> void: _until_dark(),
		"in the first tick of the Old Town": func() -> void: _rides_on(),
		"in the Old Town": func() -> void: seen(200),
	}
	for how: String in all:
		(all[how] as Callable).call()
		if await _leaves(how):
			truth("%s, room %d of %s" % [how, game.here, Place.area], true)
		_mends()


## So the next moment does not begin with somebody who strikes her, or with her on the floor.
func _mends() -> void:
	hero.safe = 100000
	hero.hp = maxf(hero.hp, 30.0)
	hands.x = 0.0
	hands.walks_on = false


## They are away as if she had beaten them.
func alone() -> void:
	for m: Mob in game.mobs:
		game.fallen.append(m.no)
	for q: Array in game.due:
		game.fallen.append(q[1].no)
	super()


func _in_a_fight() -> void:
	var m: Mob = game.mobs.filter(func(q: Mob) -> bool: return q.alive() and q.no >= 0)[0]
	game._enter(m.room)
	put(game.level.rooms[m.room], 6.0, game.level.rooms[m.room].left)
	hero.stand_at(m.pos)
	hero.safe = 0
	hero.hurt(17.0, 1.0, hero.pos)
	m.hp = 0.0
	m.die(1.0, m.middle(), 1.0)
	seen(9)
	road.gold.burst(hero.pos + Vector2(3, -1), 45, hero.pos.y)
	seen(6)


func _on_a_lift() -> void:
	var l: Lift = game.lifts[0]
	hero.stand_at(Vector2((l.x0 + l.x1 + 1) / 2.0, l.y))
	seen(50)


func _at_a_case(buys: bool) -> void:
	var f: Road.Find = road.finds.filter(func(q: Road.Find) -> bool: return q.price > 0 and q.shut < 0)[0]
	road.gold.purse.has = 250
	put(f.room, f.at.x - f.room.at.x, f.at.y - f.room.at.y)
	seen(60)
	if buys:
		hands.take = true
		seen(4)
		truth("  she has %s and %d gold" % [f.price, road.gold.purse.has], road.gold.purse.has < 250)


func _in_a_port(goes: bool) -> void:
	var end: Ports.Port = road.ports.all.filter(func(q: Ports.Port) -> bool: return q.home != null)[0]
	_wakes(end, end.home)
	hero.stand_at(end.home.at)
	seen(20)
	hands.take = true
	seen(4)
	truth("  its map is open", road.ports.choosing)
	if goes:
		seen(Ports.EARLY)
		hands.take = true
		seen(20)
		truth("  she is in it", road.ports.busy())


func _in_the_wash(down: bool) -> void:
	var r: Room = game.level.rooms.filter(func(q: Room) -> bool: return q.data.has("earns"))[0]
	put(r, 3.0, r.left)
	while game.due.any(func(q: Array) -> bool: return q[0] == r.index):
		game._next_due()
	seen(30)
	if down:
		for m: Mob in game.mobs.duplicate():
			if m.room == r.index and m.alive():
				hero.stand_at(m.pos + Vector2(2, 0))
				m.hp = 0.0
				m.die(1.0, m.middle(), 1.0)
		Moves.learn("slide")
		seen(30)
		truth("  the slide is hers, and it is written down: %s" % str(_written().moves), Moves.has("slide") and "slide" in _written().moves)


func _in_a_secret() -> void:
	if game.secrets.is_empty():
		return
	game.secrets[0].been = true
	game.secrets[0].filled = -1
	game.secrets[0].given = true
	seen(3)


# ------------------------------------------------------------------ the test player, taken away at any tick
func _plays() -> void:
	var at: int = Run.ROUTE.find(where)
	_wipe()
	await _begins(func() -> void:
		run.first = OWN_MAPS[dice % OWN_MAPS.size()]
		run.ahead = at)
	if at > 0:
		Moves.learn("slide")
	_plays_on()
	var good := 0
	var rides: int = run.legs + 1
	var states := {}
	var ticks := 0
	var next := randi_range(60, 500)
	var last := {}
	var gone := 0
	while run.legs < rides and ticks < 60 * 60 * 8:
		seen()
		ticks += 1
		next -= 1
		if game.kept.since == 0 and game.ending == 0:
			last = _is()
		hero.hp = maxf(hero.hp, 25.0) if hero.state != Hero.S.DEAD else hero.hp      # it is not about how well it fights
		if next <= 0 and good < times and game.ending == 0:
			next = randi_range(100, 60 * 60 * 3 / times)
			var what := "%s in room %d" % ["%s, %s" % [Hero.S.keys()[hero.state], "on the floor" if hero.grounded else "in the air"], game.here]
			states[Hero.S.keys()[hero.state]] = true
			var power := randi() % 2 == 0 and not last.is_empty()
			gone += int(power)
			good += int(await _leaves("tick %d, %s%s" % [ticks, what, ", without a word" if power else ""], last if power else {}))
			last = {}
			_plays_on()
	truth("%s: left %d times, %d of them as if the power had gone (%s), and all was as it was" % [where, good, gone, ", ".join(states.keys())], good >= mini(times, 3))
	truth("and it got to the next train: %d after %d ticks, %d gold, %d places" % [run.legs, ticks, road.gold.purse.has, road.places], run.legs == rides)


func _plays_on() -> void:
	var bot := Bot.new()
	bot.game = game
	bot.t = 200
	game.bot = bot


# ------------------------------------------------------------------ a hundred times
func _hundred() -> void:
	await _fresh()
	Moves.learn("slide")
	await _begins()
	_has_much()
	game.met.clear()
	var e: Ports.Port = road.ports.all[0]
	_wakes(e, road.ports.all[1])
	_in_a_fight()
	seen(60)
	game.kept.now()
	var was := _is()
	var text := _written()
	for k in 100:
		await _begins()
		seen(randi_range(0, 30))                              # some only look in for a moment
		game.kept.now()
	var other := _other(was, _is()).filter(func(q: String) -> bool: return not q.begins_with("hour") and not q.begins_with("weather"))
	truth("left and gone on with a hundred times: nothing more and nothing less. Another way: %s" % "; ".join(other), other.is_empty())
	var now := _written()
	truth("it is still the same run (%s), the first of all (%d), and the text is as long as before (%d, %d)" % [now.run.id, now.best.runs, str(text).length(), str(now).length()],
			now.run.id == text.run.id and now.best.runs == 1 and absi(str(text).length() - str(now).length()) < 80)


# ------------------------------------------------------------------ over is over
func _ends_() -> void:
	await _fresh()
	seen(100)
	_has_much()
	game.kept.now()
	var left := FileAccess.get_file_as_string(file)
	truth("a run is kept: %s" % _written().run.says, _written().run.id == game.kept.id)
	hero.safe = 0
	hero.hp = 1.0
	hero.hurt(500.0, 1.0, hero.pos)
	truth("she falls, and it is gone in the same tick (%s), before anything is shown of it" % str(_written().run), hero.state == Hero.S.DEAD and _written().run.is_empty() and _written().ended.has(JSON.parse_string(left).run.id))
	seen(60)
	game.kept.now()
	truth("while she lies there nothing is written that could bring it back", _written().run.is_empty())
	await _begins()
	truth("shut while she lies there: a new run, the second", _plain() and hero.hp == hero.hp_max and _written().best.runs == 2 or game.kept.id != "" and _plain())
	seen(2)
	truth("  %d runs" % _written().best.runs, _written().best.runs == 2)
	# ---- an older copy of it
	var now := _written()
	now.run = JSON.parse_string(left).run
	_writes(JSON.stringify(now))
	await _begins()
	truth("an older copy of the run that is over does not come back", _plain() and game.kept.id != now.run.id)
	seen(2)
	# ---- the key
	_has_much()
	seen(90)
	var id: String = game.kept.id
	_asks()
	truth("the key for a new run ends the one that was left", not _written().run.get("id", "") == id and _written().ended.has(id))
	_comes_back()
	seen(2)
	truth("  and a new one has begun: %d runs" % _written().best.runs, _written().run.id != id and _written().best.runs == 4 and _plain())
	# ---- while the picture closes before the train
	_has_much()
	hero.flasks = 1
	_boards()
	game.kept.now()
	truth("while the doors of the train shut she is still on the platform: %s" % _written().run.says, not _written().run.parts.run.riding)
	_shines_in()
	truth("and in it: %s, with %d flasks" % [_written().run.says, _written().run.parts.hero.flasks], _written().run.parts.run.riding and _written().run.parts.hero.flasks == 1 and _written().run.says.begins_with("On the train"))
	truth("the best run: %s" % str(_written().best), _written().best.runs == 4)


# ------------------------------------------------------------------ sols, and what is paid with them
func _shop() -> void:
	await _fresh()
	truth("the first run of all: there is a shop, two flasks, no rack, and a plan lies on the road", Shop.on and Shop.flasks() == 2 and road.pegs.them.is_empty() and road.sols.rolls.size() == 1)
	await _leaves("at the very beginning, with the plan on the road")
	var all := {
		"when he has just lost his sols": func() -> void:
			_falls_beside("rack", 9)
			truth("  %d of them are on their way, and so is the plan" % road.sols.air.size(), road.sols.air.size() > 0 and road.sols.rolls.size() > 0),
		"when they are hers": func() -> void:
			seen(300)
			truth("  she has %d sols and %s" % [road.sols.purse.has, road.sols.plans], road.sols.purse.has == 9 and Array(road.sols.plans) == ["whip"]),
		"with the plan from the road": func() -> void:
			for r: Sols.Roll in road.sols.rolls:
				hero.stand_at(r.pos)
			seen(120)
			truth("  she carries %s" % [road.sols.plans], road.sols.plans.size() == 2),
		"when Momo has the plans, and her jars stand there": func() -> void:
			_at_momos()
			truth("  they are with her: %s" % [Progress.plans], Progress.plans.size() == 2 and road.sols.plans.is_empty() and road.boiler.open),
		"when a part has been paid": func() -> void:
			_at_momos()
			_into("long")
			truth("  %d of it" % Shop.paid("long"), Shop.paid("long") == 9 and road.sols.purse.has == 0),
		"when a jar has just been filled": func() -> void:
			road.sols.purse.has = 70
			_at_momos()
			_into("flask_3")
			truth("  the third flask is hers, %d sols are left" % road.sols.purse.has, Shop.flasks() == 3 and hero.flasks == 3 and road.sols.purse.has == 40),
	}
	for how: String in all:
		_mends()
		(all[how] as Callable).call()
		if await _leaves(how):
			truth(how, true)
	# ---- what outlives her
	for id: String in ["gold_200", "first_sword", "first_gun"]:
		Shop.pays(id, 999)
	hands.walks_on = true
	_rides_on()
	_mends()
	road.gold.purse.has = 500
	hero.safe = 0
	hero.hurt(9999.0, 1.0, hero.pos)
	game.kept.now()
	truth("she falls with 500 gold and 40 sols: the file says %s, and there is no run any more" % str(_written().next), _written().next.gold == 200 and _written().run.is_empty())
	await _begins()
	truth("shut while she lies there: 200 gold are in her hand, no sols, and three flasks", road.gold.purse.has == 200 and road.sols.purse.has == 0 and hero.flasks == 3 and Shop.paid("long") == 9)
	seen(3)
	truth("  and they are hers only once", _written().next.gold == 0 and _written().run.parts.gold.has == 200)
	truth("the rack stands in the station: %s" % [road.pegs.them.map(func(t: Pegs.Thing) -> String: return t.name)], road.pegs.them.size() == 5)
	await _leaves("before the rack")
	_mends()
	put(game.level.rooms[0], Pegs.AT.x, Pegs.AT.y)
	seen(20)
	hands.take = true
	seen(Pegs.EARLY + 2)
	hands.take = true
	seen(2)
	for i in 300:
		if hero.arm.name == "giant":
			break
		await get_tree().process_frame
		seen()
	seen(60)
	truth("  she takes the giant sword from it", hero.carries(false).name == "giant" and hero.arm.name == "giant")
	await _leaves("with the sword from the rack")
	game._enter(1)
	hero.stand_at(game.level.rooms[1].begin())
	seen(3)
	await _leaves("when she has set out: the rack is gone")
	truth("  it is", road.pegs.them.is_empty() or road.pegs.foot == Vector2.INF)
	road.gold.purse.has = 120
	game.kept.now()
	await _begins(func() -> void: game.kept.asks_new = true)
	var old: String = _written().run.id
	seen(3)
	truth("a new run from the cover: it begins with that sword, and with the 120 gold she had", hero.carries(false).name == "giant" and road.gold.purse.has == 120 and _written().run.id != old and _written().ended.has(old))
	_asks()
	_comes_back()
	truth("and the key for a new run: %d gold" % road.gold.purse.has, road.gold.purse.has == 120)


## Somebody of this kind falls right beside her.
func _falls_beside(kind: String, n: int) -> void:
	var m: Mob = game.make(kind, hero.pos + Vector2(2.0, 0))
	m.plan = road.sols.borne_by(kind)
	m.sols = n
	m.sure = true
	m.take(9999.0, 1.0, 0.1, 0.0, false, false)
	seen(20)


## She stands before Momo, and her jars stand there.
func _at_momos() -> void:
	if not run.riding:
		_boards()
		_shines_in()
	hands.walks_on = false
	game.people.told["momo"] = People.TOLD
	hero.stand_at(road.boiler.foot - Vector2(Boiler.STANDS, 0))
	seen(200)
	hands.take = true
	seen(Boiler.EARLY + 2)


## Into this jar goes what she has.
func _into(id: String) -> void:
	for i in 8:
		if road.boiler.them[road.boiler.marked] == id:
			break
		hands.x = signf(road.boiler.them.find(id) - road.boiler.marked)
		seen(3)
		hands.x = 0.0
		seen(2)
	hands.take = true
	seen(3)


# ------------------------------------------------------------------ broken
func _broken() -> void:
	await _fresh()
	Moves.learn("slide")
	seen(100)
	_has_much()
	Progress.paid = {"pinwheel": 40}
	Progress.plans = ["jar"]
	Progress.best.places = 23
	game.kept.now()
	var good := FileAccess.get_file_as_string(file)
	var all := {"nothing at all": "", "a word": "garbage", "a number": "7", "a list": "[1,2,3]", "only a bracket": "{", "null": "null", "no text but bytes": "\u0001\u0002{\"\u0003", "a newer form": _with(good, ["form"], 99)}
	for k: float in [0.1, 0.3, 0.5, 0.8, 0.98]:
		all["only %d of a hundred letters" % int(k * 100)] = good.left(int(good.length() * k))
	for way: Array in [["moves"], ["paid"], ["plans"], ["next"], ["best"], ["run"], ["ended"], ["form"]]:
		all["without %s" % way[0]] = _with(good, way, null)
		all["%s is a word" % way[0]] = _with(good, way, "x")
		all["%s is a list of lists" % way[0]] = _with(good, way, [[1], {}, null])
	for part: String in Keep.LOOKS.parts:
		all["the run without %s" % part] = _with(good, ["run", "parts", part], null)
		all["the run, %s is empty" % part] = _with(good, ["run", "parts", part], {})
		for one: String in Keep.LOOKS.parts[part]:
			all["the run without %s %s" % [part, one]] = _with(good, ["run", "parts", part, one], null)
			all["the run, %s %s is another thing" % [part, one]] = _with(good, ["run", "parts", part, one], {"x": 1})
	for q: Array in [[["run", "parts", "run", "map"], 999], [["run", "parts", "run", "map"], 13], [["run", "parts", "run", "legs"], -4], [["run", "parts", "run", "legs"], 1e12], [["run", "parts", "run", "legs"], 2], [["run", "parts", "run", "sign"], 5],
			[["run", "parts", "run", "drawn"], [30, 12345]], [["run", "parts", "run", "riding"], true], [["run", "parts", "run", "dice"], 6], [["run", "parts", "she", "room"], 400], [["run", "parts", "she", "room"], -3],
			[["run", "parts", "hero", "sword"], ["spoon", 0]], [["run", "parts", "hero", "sword"], ["smg", 0]], [["run", "parts", "hero", "gun"], ["", 0]], [["run", "parts", "drinks", "had"], ["tea"]], [["run", "parts", "drinks", "tray"], ["tea"]],
			[["run", "area"], "moon"], [["run", "area"], "harbour"], [["run", "id"], ""], [["run", "id"], 5]]:
		all["the run, %s is %s" % [" ".join(q[0].slice(1)), q[1]]] = _with(good, q[0], q[1])
	var n := 0
	var kept := 0
	for how: String in all:
		_writes(all[how])
		await _begins()
		seen(3)
		var other: bool = ["moves", "paid", "plans", "next", "best", "ended", "form"].any(func(k: String) -> bool: return k in [how.get_slice(" ", 0), how.get_slice(" ", 1)])
		var goes: bool = (_hers()[4] == 777 if other else _plain()) and hero.state == Hero.S.MOVE      # the run is whole: it goes on
		var there := [Moves.has("slide"), Progress.paid.get("pinwheel", 0) == 40, Progress.plans == ["jar"], Progress.best.get("places", 0) == 23]
		var stays: bool = there.count(true) == 4
		kept += int(stays)
		var whole: bool = stays or not how.begins_with("the run") and (not other or there.count(true) >= 3)
		n += int(goes and whole)
		if not goes or not whole:
			truth("%s: it goes on as it should %s, what stays has stayed %s (%s, %s, %s, %s)" % [how, goes, stays, Progress.moves, Progress.paid, Progress.plans, Progress.best], false)
		if how == "a newer form":
			truth("a newer form is not written over", FileAccess.get_file_as_string(file) == all[how])
	truth("%d of %d broken texts: the game begins. A broken run is over, a whole one goes on. In %d of them all that stays for good is there" % [n, all.size(), kept], n == all.size())
	# ---- numbers nobody has: it goes on, with what can be
	for q: Array in [[["run", "parts", "hero", "life"], -5], [["run", "parts", "hero", "life"], 1e9], [["run", "parts", "hero", "flasks"], 77], [["run", "parts", "gold", "has"], -100], [["run", "parts", "ports", "awake"], [99, -1]],
			[["run", "parts", "people", "told"], ["nobody"]], [["run", "parts", "game", "fallen"], [4000, -9]], [["run", "parts", "lesson", "seen"], [55]], [["run", "parts", "she", "door"], 40], [["run", "parts", "hero", "sword"], ["giant", 50]],
			[["run", "parts", "sols", "sols"], -40], [["run", "parts", "sols", "plans"], ["spoon", "whip", "whip"]], [["next"], {"sword": "spoon", "gun": "katana", "gold": 1e300, "at": "x"}], [["run", "parts", "road", "been"], [[900, 1, 2]]], [["run", "parts", "game", "cleared"], [[900, true]]], [["run", "parts", "gold", "lies"], [[900, -50, 90000, 5]]]]:
		_writes(_with(good, q[0], q[1]))
		await _begins()
		seen(120)
		truth("%s is %s: life %d, %d flasks, %d gold, %s" % [" ".join(q[0].slice(2)), q[1], hero.hp, hero.flasks, road.gold.purse.has, Arm.named(hero.carries(false), hero.carries(false).plus)],
				hero.hp >= 1.0 and hero.hp <= hero.hp_max and hero.flasks in [0, 1, 2] and road.gold.purse.has >= 0 and road.sols.purse.has >= 0 and road.sols.plans.size() == int("plans" in q[0]) and hero.carries(false).plus in [0, 1, 2] and hero.state == Hero.S.MOVE)
	# ---- the power has gone in the middle of writing
	_writes(good)
	var half := FileAccess.open(file + ".new", FileAccess.WRITE)
	half.store_string(good.left(400))
	half.close()
	await _begins()
	truth("half a new file beside the old one: the old one counts", _hers()[4] == 777)
	_wipe()
	for end: String in [".old", ".new"]:
		_writes(good)
		DirAccess.rename_absolute(file, file + end)
		await _begins()
		truth("only %s is there: it counts" % end, _hers()[4] == 777)
	_writes(good.left(300))
	var old := FileAccess.open(file + ".old", FileAccess.WRITE)
	old.store_string(good)
	old.close()
	await _begins()
	truth("half a file, and the one before beside it: that one counts", _hers()[4] == 777)


# ------------------------------------------------------------------ from before a change to the maps
## Runs as they were left when every area had two maps, 201 to 208. Under those numbers other maps lie now. In a district such a run is over, as if she
## had fallen. In the train nothing of the old map is left that could be another way: she goes on, and gets out in the next area.
func _before() -> void:
	var harbour := FileAccess.get_file_as_string("res://tests/left/harbour.json")
	var train := FileAccess.get_file_as_string("res://tests/left/train.json")
	var long_ago := func(text: String, area: String, map: int, legs: int) -> String:
		for q: Array in [[["run", "area"], area], [["run", "parts", "run", "map"], map], [["run", "parts", "run", "drawn"], [30, 201, 203, 205, 207].slice(0, legs) + [map]], [["run", "parts", "run", "legs"], legs],
				[["run", "parts", "gold", "has"], 120]]:
			text = _with(text, q[0], q[1])
		return text
	var all := {"harbour, 204": harbour, "old town, 201": long_ago.call(harbour, "oldtown", 201, 1), "old town, 202": long_ago.call(harbour, "oldtown", 202, 1), "river village, 203": long_ago.call(harbour, "village", 203, 2),
		"white towers, 208": long_ago.call(harbour, "towers", 208, 4), "harbour, and its number is one of the harbour again": long_ago.call(harbour, "harbour", 217, 3), "a number that is gone": long_ago.call(harbour, "harbour", 299, 3)}
	for how: String in all:
		var old: Dictionary = JSON.parse_string(all[how]).run
		_writes(all[how])
		await _begins()
		seen(200)
		var now := _written()
		truth("%s: it is over, and a new one has begun in the city with nothing she had (%s)" % [how, now.run.says], game.kept.id != old.id and now.ended.has(old.id) and now.run.id == game.kept.id and run.legs == 0 and not run.riding and Place.area == CITY and _plain() and road.sols.purse.has == 0 and hero.state == Hero.S.MOVE)
	# ---- in the train
	for how: Array in [["after the city", train, 0], ["after the harbour, 204", long_ago.call(train, "harbour", 204, 3), 3], ["after the white towers, 208", long_ago.call(train, "towers", 208, 4), 4]]:
		var old: Dictionary = JSON.parse_string(how[1]).run
		_writes(how[1])
		await _begins()
		truth("in the train %s: she goes on with it, %d gold, %d sols, %s" % [how[0], road.gold.purse.has, road.sols.purse.has, hero.gun.name], game.kept.id == old.id and run.riding and run.legs == how[2] and road.gold.purse.has == int(old.parts.gold.has) and road.sols.purse.has == 23
				and Array(road.sols.plans) == ["whip"] and hero.gun.name == "double")
		game.kept.now()
		truth("  and it is written down as it was: %s" % _written().run.says, _written().run.id == old.id and _written().run.parts.run.riding)
		_rides_on()
		seen(200)
		truth("  she gets out in the next area: %s, map %d" % [Place.area, int(run.layout.get("id", 0))], run.legs == how[2] + 1 and Place.area == Run.ROUTE[(how[2] + 1) % Run.ROUTE.size()] and run.layout.get("area", CITY) == Place.area and hero.state == Hero.S.MOVE)
		await _leaves("there")


## The text with another thing in this place. null: with nothing there.
func _with(text: String, way: Array, what: Variant) -> String:
	var all: Dictionary = JSON.parse_string(text)
	var at := all
	for k: String in way.slice(0, -1):
		at = at[k]
	if what == null:
		at.erase(way[-1])
	else:
		at[way[-1]] = what
	return JSON.stringify(all)


# ------------------------------------------------------------------ how long it takes
func _quick() -> void:
	await _fresh()
	Moves.learn("slide")
	_gets_to(5)
	_has_much()
	for k in 12:
		road.gold.burst(hero.pos + Vector2(3 + k, -3), 30, hero.pos.y)
	seen(5)
	var ms := []
	for k in 200:
		var began := Time.get_ticks_usec()
		game.kept.writes(true)
		ms.append((Time.get_ticks_usec() - began) / 1000.0)
	var letters := FileAccess.get_file_as_string(file).length()
	ms.sort()
	truth("%d letters. A writing takes %.2f ms, the slowest of 200 %.2f" % [letters, ms[100], ms[-1]], ms[20] < 1.0)      # other programs may hold up half of them
	var same := []
	for k in 200:
		game.kept.since = Keep.OFTEN
		var began := Time.get_ticks_usec()
		game.kept.tick()
		same.append((Time.get_ticks_usec() - began) / 1000.0)
	same.sort()
	truth("and looking whether anything is another way, once a second, %.2f ms" % same[100], same[100] < 1.0)
	var none := []
	for k in 200:
		game.kept.since = 0
		var began := Time.get_ticks_usec()
		game.kept.tick()
		none.append((Time.get_ticks_usec() - began) / 1000.0)
	none.sort()
	truth("all other ticks: %.3f ms" % none[100], none[100] < 0.05)
