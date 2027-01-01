extends "res://tests/road.gd"
## The sols of a district (src/sols.gd, docs/sols.md): who loses how many, that all of them come to her, whatever stands between, and that they are gone when she falls.
##   godot --headless --path game --fixed-fps 60 res://tests/sols.tscn -- --map=30 --seed=32
##   ... --part=who,air                   only these: who, air, walls, doors, lifts, ports, many, train, falls, maps
##   ... --rooms=yard,canal               without a map there is no road, and then there must not be any sols at all

var part: PackedStringArray = ["who", "air", "walls", "doors", "lifts", "ports", "many", "train", "falls", "maps"]
var sols: Sols
var level: Level


func _ready() -> void:
	Engine.max_fps = 0
	game = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(game)
	game.set_physics_process(false)
	hands.game = game
	game.bot = hands
	hero = game.hero
	level = game.level
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--part="):
			part = a.get_slice("=", 1).split(",")
	if game.road:
		sols = game.road.sols
		for p in part:
			await call("_" + p)
	else:
		_nothing()
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


func _wipe() -> void:
	sols.air.clear()
	sols.purse.empty()
	game.road.gold.pieces.clear()
	game.road.gold.purse.empty()


func _in_air() -> int:
	return sols.air.reduce(func(sum: int, s: Sols.Sol) -> int: return sum + s.worth, 0) as int


func _all() -> int:
	return sols.purse.has + _in_air()


## Somebody of this kind, who has n sols, falls there. He is made for this, so what he has is given to him.
func _one(at: Vector2, n: int, kind := "tech") -> void:
	var m: Mob = game.make(kind, at)
	m.sols = n
	m.sure = true
	m.take(9999.0, 1.0, 0.1, 0.0, false, false)


## A place in a room where she can stand, with some room on both sides.
func _stands(r: Room, x: float) -> void:
	var at := Vector2(r.at.x + x, 0)
	at.y = level.floor_below(at.x, r.begin().y - 2.0)
	hands.x = 0.0
	hero.spawn(at)
	game.cam = game._cam_goal()
	step(3)


func _nothing() -> void:
	step(30)
	truth("there is no road here, and so nobody has sols: %d enemies" % game.mobs.size(), game.road == null and game.mobs.size() > 0 and find_children("*", "Sols", true, false).is_empty() and find_children("*", "Boiler", true, false).is_empty())
	for m: Mob in game.mobs.duplicate():
		m.sure = true
		m.take(9999.0, 1.0, 0.1, 0.0, false, false)
	step(120)
	truth("she strikes them down, and nothing breaks", hero.state != Hero.S.DEAD)
	hero.hurt(9999.0, 1.0, hero.pos)
	step(300)
	truth("she falls and begins again", hero.state != Hero.S.DEAD and hero.flasks == 2)


# ------------------------------------------------------------------ who has any
func _who() -> void:
	var kinds: Array = Art.FOES + ["drone", "tech", "archer", "wire", "riot", "press"]
	truth("every enemy there is has his number, 1 to 3: %d kinds" % kinds.size(), kinds.all(func(k: String) -> bool: return Sols.WORTH.get(k, 0) in [1, 2, 3]) and Sols.WORTH.size() == Gold.WORTH.size())
	truth("  and the four who can carry a plan have 3", Shop.BEARERS.keys().all(func(k: String) -> bool: return Sols.WORTH[k] == 3))
	var wrong := []
	for k: String in Sols.WORTH:
		_wipe()
		alone()
		var m: Mob = game.make(k, hero.pos + Vector2(5.0, -1.0))
		m.sols = Sols.WORTH[k]
		m.sure = true
		m.take(9999.0, 1.0, 0.1, 0.0, false, false)
		var out := _in_air()
		step(220)
		if out != Sols.WORTH[k] or sols.purse.has != out or not sols.air.is_empty():
			wrong.append([k, out, sols.purse.has])
	truth("  whoever falls loses exactly that, and she has it a moment later %s" % [wrong], wrong.is_empty())
	game.start()
	var late := Time.get_ticks_msec() + 60000
	while not game.due.is_empty() and Time.get_ticks_msec() < late:      # their drawings are read beside the game, in real time
		hero.safe = 60
		hero.hp = hero.hp_max
		step()
		await get_tree().create_timer(0.002).timeout
	var sum := 0
	for m: Mob in game.mobs:
		sum += m.sols
	truth("all whom the map has placed have what stands beside their name: %d of them, %d sols in all" % [game.mobs.size(), sum], game.due.is_empty() and game.mobs.size() > 10 and game.mobs.all(func(m: Mob) -> bool: return m.sols == Sols.WORTH[m.kind]))
	alone()
	_wipe()
	var called: Mob = game.make("tech", hero.pos + Vector2(4.0, 0))      # as a rack lets one down, or a clerk calls one
	called.sure = true
	called.take(9999.0, 1.0, 0.1, 0.0, false, false)
	step(60)
	truth("whoever is called has none", called.sols == 0 and _all() == 0)
	var had := []
	for legs: int in [0, 1, 4]:
		game.run.legs = legs
		var at := hero.pos - Vector2(game.level.rooms[game.here].at)
		game.due.assign([[game.here, {"kind": "riot", "x": at.x + 4.0, "y": at.y, "tier": 0.0}]])
		game._next_due()
		had.append(game.mobs[-1].sols)
		alone()
	game.run.legs = 0
	truth("behind the first train everybody has twice as many: %s" % [had], had == [2, 4, 4])
	alone()


# ------------------------------------------------------------------ how they come to her
func _air() -> void:
	alone()
	_wipe()
	var from := hero.pos + Vector2(5.0, 0)
	_one(from, 3, "press")
	var s: Array = sols.air.duplicate()
	truth("three rise out of him", s.size() == 3)
	until(func() -> bool: return s.all(func(q: Sols.Sol) -> bool: return q.t >= Sols.RISES), 90)      # the world stands still for some ticks when he falls
	var up: Array = s.map(func(q: Sols.Sol) -> float: return from.y - q.pos.y)
	truth("  after %d ticks they hang over him, %.1f to %.1f cells over his feet, and none of them is hers yet" % [Sols.RISES, up.min(), up.max()], up.min() > 2.4 and sols.purse.has == 0)
	var level_ := false
	for i in 3:
		for j in i:
			level_ = level_ or absf(s[i].to.y - s[j].to.y) < 0.18
	truth("  no two of them at the same height", not level_)
	var at: Array = s.map(func(q: Sols.Sol) -> Vector2: return q.pos)
	step(8)
	truth("  and there they stay for a breath", range(3).all(func(i: int) -> bool: return at[i].distance_to(s[i].pos) < 0.3))
	var came := []
	for n in 300:
		var had: int = sols.purse.has
		step()
		if sols.purse.has > had:
			came.append([n, sols.purse.has - had])
		if sols.air.is_empty():
			break
	truth("  then they come one after the other: %s" % [came], came.size() == 3 and sols.purse.has == 3)
	for far: float in [2.0, 9.0, 18.0, 30.0]:                     # all of a picture is 23 cells wide
		_wipe()
		sols.rise(_somebody(hero.pos + Vector2(far, -1.0), 2))
		var n := 0
		while not sols.air.is_empty() and n < 400:
			step()
			n += 1
		truth("  from %.0f cells away both are with her after %.1f seconds" % [far, n / 60.0], sols.purse.has == 2 and n < 200)
	_wipe()
	for k in 24:                                                  # she runs from them as fast as she can
		if k % 6 == 0:
			sols.rise(_somebody(hero.pos + Vector2(-6.0, -1.0), 3))
		hero.pos.x += 0.30
		sols.tick()
	for k in 200:
		hero.pos.x += 0.30 * (1.0 if k < 100 else -1.0)
		sols.tick()
	truth("she runs away from them, and has all 12: %d" % sols.purse.has, sols.purse.has == 12 and sols.air.is_empty())
	_wipe()


## Somebody who has never been on the map, for all that only asks for what he had.
func _somebody(at: Vector2, n: int) -> Mob:
	var m: Mob = game.make("tech", at)
	m.sols = n
	game.mobs.erase(m)
	m.queue_free()
	return m


# ------------------------------------------------------------------ what could stand between
func _walls() -> void:
	game.start()
	alone()
	_wipe()
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var sum := 0
	var slow := 0
	for k in 60:                                                  # anywhere in the district, also inside the ground, behind walls and over the sky
		var r: Room = level.rooms[rng.randi_range(0, level.rooms.size() - 1)]
		_stands(r, rng.randf_range(2.0, r.w - 2.0))
		var n := rng.randi_range(1, 3)
		sols.rise(_somebody(hero.pos + Vector2(rng.randf_range(-16.0, 16.0), rng.randf_range(-9.0, 9.0)), n))
		sum += n
		var t := 0
		while not sols.air.is_empty() and t < 500:
			sols.tick()
			t += 1
		slow = maxi(slow, t)
	truth("sixty of them fall all over the district, behind walls and under floors: she has all %d, the last one after %.1f seconds at most" % [sum, slow / 60.0], sols.purse.has == sum and slow < 240)
	_wipe()


func _doors() -> void:
	game.start()
	alone()
	_wipe()
	var a: Room = level.rooms[0]
	put(a, 66.0, 11.0)                                            # upstairs, where the way leads on
	var was: int = game.here
	_one(hero.pos + Vector2(-3.0, 0), 3)
	hands.x = 1.0
	var out := until(func() -> bool: return game.here != was, 200)
	hands.x = 0.0
	step(200)
	truth("she runs out by the door the moment he falls: %d of 3 are hers" % sols.purse.has, out and sols.purse.has == 3)
	alone()
	_wipe()
	_one(hero.pos + Vector2(3.0, 0), 3)
	step(4)
	var far: Room = level.rooms[-1]
	_stands(far, 6.0)                                             # a teleporter, a long way off
	step(120)
	truth("  she is somewhere else altogether: %d of 3" % sols.purse.has, sols.purse.has == 3)
	alone()


func _lifts() -> void:
	game.start()
	alone()
	truth("there are lifts here: %d" % game.lifts.size(), not game.lifts.is_empty())
	var wrong := []
	for l: Lift in game.lifts:
		alone()
		_wipe()
		l.put(l.foot)
		hands.x = 0.0
		hero.spawn(Vector2((l.x0 + l.x1) * 0.5, l.foot))
		game.cam = game._cam_goal()
		sols.rise(_somebody(hero.pos + Vector2(2.0, -1.0), 3))
		step(260)
		if sols.purse.has != 3 or not sols.air.is_empty():
			wrong.append([l.x0, sols.purse.has])
	truth("  on every one of them, going up while they come: all are hers %s" % [wrong], wrong.is_empty())
	_wipe()


func _ports() -> void:
	game.start()
	alone()
	_wipe()
	var end: Ports.Port = game.road.ports.all.filter(func(q: Ports.Port) -> bool: return q.home != null)[0]
	_wakes(end, end.home)
	hero.stand_at(end.at)
	step(20)
	_one(hero.pos + Vector2(3.0, 0), 3, "press")
	step(2)
	hands.take = true
	var in_it := false
	var gone := false
	var from := hero.pos
	for i in 500:
		step()
		if game.road.ports.choosing and i % 20 == 19:
			hands.take = true
		in_it = in_it or game.road.ports.busy()
		gone = gone or hero.pos.distance_to(from) > 12.0
	truth("through a teleporter: she has all 3 (%d) and has gone %s" % [sols.purse.has, "far" if gone else "nowhere"], in_it and gone and sols.purse.has == 3 and sols.air.is_empty())
	_wipe()


# ------------------------------------------------------------------ many at once
func _many() -> void:
	game.start()
	alone()
	_wipe()
	var sum := 0
	for k in 60:                                                  # a whole district at once
		var n := 1 + k % 3
		sum += n
		sols.rise(_somebody(hero.pos + Vector2(k % 12 - 6.0, -1.0), n))
	truth("sixty fall in the same tick with %d sols: %d of them in the air, worth all of it" % [sum, sols.air.size()], _in_air() == sum and sols.air.size() <= Sols.MOST + 60)
	var worst := 0.0
	var all := 0.0
	var n := 0
	while not sols.air.is_empty() and n < 900:
		var from := Time.get_ticks_usec()
		sols.tick()
		var took := float(Time.get_ticks_usec() - from)
		worst = maxf(worst, took)
		all += took
		n += 1
	truth("  a tick with all of them takes %.0f microseconds, %.0f at most. Allowed are 500" % [all / n, worst], all / n < 500.0)
	truth("  and she has all of them: %d" % sols.purse.has, sols.purse.has == sum)
	_wipe()


# ------------------------------------------------------------------ the train, and the end
func _train() -> void:
	game.start()
	alone()
	_wipe()
	sols.purse.has = 41
	var t: Room = level.rooms.filter(func(r: Room) -> bool: return r.role == "train")[0]
	put(t, float(t.data.train[0]) + 4.0, t.left)
	game._picture_to_her()
	_one(hero.pos + Vector2(-3.0, 0), 3, "press")                # somebody has just fallen on the platform
	step(5)
	var off := until(func() -> bool: return game.train.rides(), 90)
	for i in 3000:
		seen()
		if game.run.riding:
			break
	truth("the train takes her on: she has her 41 and the 3 that were still in the air: %d" % sols.purse.has, off and game.run.riding and sols.purse.has == 44 and sols.air.is_empty())
	for i in 6000:
		seen()
		if not game.run.riding and game.ending == 0:
			break
	truth("  and gets off with them: %d" % sols.purse.has, not game.run.riding and sols.purse.has == 44)
	alone()


func _falls() -> void:
	for key: bool in [false, true]:
		game.start()
		alone()
		seen(60)                                                    # the picture opens
		_wipe()
		sols.purse.has = 30
		sols.purse.shown = 30.0
		game.road.gold.purse.has = 640
		sols.rise(_somebody(hero.pos + Vector2(4.0, -1.0), 3))
		step(Sols.RISES + 34)
		var had := _all()
		if key:
			game.bot = null
			_key(KEY_R, true)
		else:
			hero.hurt(9999.0, 1.0, hero.pos)
		step()
		var out: Array = sols.air.filter(func(s: Sols.Sol) -> bool: return s.out >= 0)
		truth("%s with %d sols: she has none, and %d of them rise out of her" % ["she begins again by the key" if key else "she falls", had, out.size()], had == 33 and sols.purse.has == 0 and out.size() == 33 and out.size() == sols.air.size())
		if key:
			_key(KEY_R, false)
			step()
			game.bot = hands
		step(20)
		truth("  none of them comes back to her", sols.purse.has == 0)
		var left := INF
		for i in 700:
			seen()
			if game.hud.iris < 0.02 and left == INF:
				left = sols.purse.shown
			if left < INF and game.ending == 0 and hero.state != Hero.S.DEAD and game.hud.iris > 0.5:
				break
		truth("  the number has run down to %.0f when the picture is shut, and she begins with none" % left, left < 1.0 and sols.purse.has == 0 and sols.air.is_empty())
		_one(hero.pos + Vector2(3.0, 0), 2)
		step(200)
		truth("  and what falls now is hers again: %d" % sols.purse.has, sols.purse.has == 2)
	game.start()
	alone()
	_wipe()
	sols.purse.has = 5000
	hero.hurt(9999.0, 1.0, hero.pos)
	step()
	truth("with 5000 of them no more than %d are seen: %d" % [Sols.MOST_LOST, sols.air.size()], sols.air.size() == Sols.MOST_LOST and sols.purse.has == 0)
	step(400)


# ------------------------------------------------------------------ how many there are
func _maps() -> void:
	Moves.hers = {"slide": true}
	var whole := 0.0
	for k in Run.ROUTE.size():
		var sums := []
		for s in (100 if k == 0 else 40):
			var r := Run.new()
			r.sets_out(Run.ROUTE)
			r.legs = k
			r.begin(hash([s, k]))
			var l := Level.new()
			r.lay(l)
			var sum := 0
			for q: Room in l.rooms:
				for e: Dictionary in r.foes(q, r.far(q)):
					sum += int(Sols.WORTH.get(e.kind, 0)) * (Sols.FURTHER if k > 0 else 1)
			sums.append(sum)
		sums.sort()
		var mean: float = float(sums.reduce(func(a: int, b: int) -> int: return a + b, 0)) / sums.size()
		whole += mean
		truth("%-8s %3d to %3d sols, on average %.0f" % [Run.ROUTE[k], sums[0], sums[-1], mean], sums[0] > 0 and (k > 0 or mean > 85.0 and mean < 115.0))
	print("      a whole round of the route: %.0f" % whole)
