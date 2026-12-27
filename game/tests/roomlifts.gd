extends "res://tests/lifts.gd"
## The lifts in the rooms of the main game: everything the market's test does with a lift (tests/lifts.gd), and what only happens here:
## rooms that come one after the other, turned rooms, starting over, how the picture follows, and enemies who know nothing of lifts.
##   godot --headless --path game --fixed-fps 60 res://tests/roomlifts.tscn -- [--rooms=lifttest,lifttest~] [--wild=8]
## Without --rooms it takes the test room, both ways round, and looks whether the web page has all the scripts for it.

const C := Art.CELL


func ground() -> Level:
	return game.level


func _ready() -> void:
	var own := true
	for a in OS.get_cmdline_user_args():
		own = own and not a.begins_with("--rooms=")
		if a.begins_with("--wild="):
			wild = int(a.get_slice("=", 1))
	game = (load("res://main.tscn") as PackedScene).instantiate()
	game.run.fixed = PackedStringArray(["lifttest", "lifttest~"])       # --rooms takes its place
	game.only = PackedStringArray(["none"])
	add_child(game)
	game.set_physics_process(false)
	keys = Keys.new()
	keys.game = game
	game.bot = keys
	await get_tree().process_frame
	_starts_over()
	_same_ground()
	if own:
		_on_the_page()
	for i: int in game.level.rooms.size():
		for k: int in game.level.rooms[i].lifts.size():
			room = game.level.rooms[i]
			lift = room.lifts[k]
			if not lift.works:
				_stands_still()
				continue
			var before := count
			var cuts: int = game.hero.cuts_done
			await _all()
			for up: bool in [true, false]:
				_rolls(up)
				await _is_drawn(up, k)
			for side: float in [-1.0, 1.0]:
				_climbs_back(side)
				_falls_onto(side)
			for side: float in [-1.0, 1.0]:
				for row: float in [lift.top, lift.foot]:
					_beside_the_shaft(side, row)
					await get_tree().process_frame
			print("%s, columns %d to %d, rows %d to %d: %d scenes, %d cuts straight through" % [room.name, lift.x0 - room.at.x, lift.x1 - room.at.x, lift.top - room.at.y, lift.foot - room.at.y, count - before, game.hero.cuts_done - cuts])
	_all_the_way()
	print("%d scenes with lifts in %d rooms, %d times off at a balcony: %s" % [count, game.level.rooms.size(), balconies, "all good" if finds.is_empty() else "%d places to look at" % finds.size()])
	get_tree().quit(0 if finds.is_empty() else 1)


## Out of order: she stands on it for five seconds, and it stays where it is.
func _stands_still() -> void:
	var her: Hero = game.hero
	her.pos = Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.foot)
	her.vel = Vector2.ZERO
	_run(300, func(_t: int) -> bool: return false, true)
	_want(lift.y == lift.foot and absf(her.pos.y - lift.foot) < 0.01, "%s: the lift that is out of order stands still" % room.name)


## In the middle of a ride the game begins again, by a key or because she has died, or by a key while she comes down with the blow from above:
## new lifts, all of them down, and she rides again.
func _starts_over() -> void:
	for how: String in ["key", "dead", "slam"]:
		var i := 0
		while game.level.rooms[i].lifts.is_empty():
			i += 1
		room = game.level.rooms[i]
		lift = room.lifts[0]
		_set_up(lift.foot)
		_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.foot))
		_run(Lift.WAIT + 24, func(_t: int) -> bool: return false)
		_want(lift.on and lift.vel < 0.0, "is not on her way up when the game is to start over")
		var old := lift
		var many: int = game.lifts.size()
		if how == "slam":                                  # low over the foot: then the boards she wants to break through lie under it
			_set_up(lift.top)
			_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.foot))
			_run(60, func(t: int) -> bool:
				keys.jump = t == 0
				keys.held = t < 8
				keys.y = 1.0 if t > 8 else 0.0
				keys.strike = t == 14
				return game.hero.state == Hero.S.SLAM and game.hero.st > 3)
			_want(game.hero.state == Hero.S.SLAM and game.hero.drop_y > lift.foot, "does not come down with a blow when the game is to start over")
		if how == "dead":
			game.hero.safe = 0
			game.hero.hp = 1.0
			game.hero.hurt(50.0, game.hero.pos.x - 1.0, game.hero.pos)
			_run(900, func(_t: int) -> bool: return game.level.rooms[i].lifts[0] != old, true)
		else:
			game.restart()
		room = game.level.rooms[i]
		lift = room.lifts[0]
		_want(lift != old and game.lifts.size() == many and lift.y == lift.foot and game.hero.pos.distance_to(game.level.rooms[0].begin()) < 1.0, "starts over, and the lifts do not")
		var slabs: Array = (game.hero.level.slants[lift.x0] as Array).filter(func(s: Array) -> bool: return s[1] == s[3])
		_want(slabs.size() == 1 and slabs[0] == lift.slab, "starts over, and the ground still has the old lifts")
		_want(game.hero.drop_y == Body.NOWHERE, "starts over, and still falls through boards")
		_set_up(lift.foot)
		game.hero.pos = Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.foot)       # not with _put: that would tidy up what the last life has left
		_run(420, func(_t: int) -> bool: return lift.y == lift.top)
		_want(lift.y == lift.top and lift.on, "starts over, and a lift does not carry her any more")
		_rides(1.0, (lift.x0 + lift.x1 + 1) * 0.5, true)


## The normal page takes nothing from the market's folder but what its list names (web/build.sh). Whatever class of there the main game uses
## has to be on that list, or the page does not start.
func _on_the_page() -> void:
	var list := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../web/build.sh"))
	var theirs := {}
	for c: Dictionary in ProjectSettings.get_global_class_list():
		if (c.path as String).begins_with("res://src/district/"):
			theirs[String(c.class)] = (c.path as String).trim_prefix("res://")
	var word := RegEx.create_from_string("\\b[A-Z]\\w+")
	var todo: Array[String] = []
	for d: String in ["res://src/", "res://src/arms/"]:
		for f in DirAccess.get_files_at(d):
			if f.ends_with(".gd"):
				todo.append(d + f)
	var seen := {}
	while not todo.is_empty():
		var from: String = todo.pop_back()
		for line in FileAccess.get_file_as_string(from).split("\n"):
			for m in word.search_all(line.get_slice("#", 0)):
				var file: String = theirs.get(m.get_string(), "")
				if file == "" or seen.has(file):
					continue
				seen[file] = true
				todo.append("res://" + file)
				if not list.contains('"%s"' % file):
					finds[file] = 1
					print("\nThe web page does not start: %s needs %s, and web/build.sh does not pack it" % [from, file])
	_want(theirs.size() > 0 and seen.has("src/district/lift.gd"), "is not looked for on the page: the test does not find what the game uses")


## Nobody but her has a lift in the ground. Without them both grounds are the same, column for column.
func _same_ground() -> void:
	var l: Level = game.level
	var hers: Level = game.hero.level
	_want(l != hers and l.w == hers.w and l.rooms == hers.rooms and l.columns == hers.columns, "stands on other rooms than everybody else")
	for cx in l.w:
		var here: Array = l.slants.get(cx, [])
		var more: Array = (hers.slants.get(cx, []) as Array).slice(here.size())
		var lift_: Array = game.lifts.filter(func(q: Lift) -> bool: return q.over(cx + 0.5)).map(func(q: Lift) -> Array: return q.slab)
		_want((hers.slants.get(cx, []) as Array).slice(0, here.size()) == here and more == lift_, "has another ground than she should have")
		_want((game.bare.slants.get(cx, []) as Array) == here, "leaves blood and birds another ground than everybody else")
	_want(game.make("tech", l.rooms[0].begin()).level == l, "shares her lifts with somebody")
	for q in [fx_level(), game.gore.level, game.birds.level, game.leaves.level]:                 # and these have no walls of light either
		_want(q == game.bare and q.rooms == l.rooms and q.columns == l.columns, "shares her lifts with blood or birds")
	game.mobs[-1].dead = true


func fx_level() -> Level:
	return game.fx.level


## She rolls to and fro on it, on the way, and maybe off it. Then she goes back to where it is, and it takes her along.
func _rolls(up: bool) -> void:
	for late in range(0, 60, 7):
		_set_up(lift.foot if up else lift.top)
		_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.y))
		var there := [0]
		_run(900, func(t: int) -> bool:
			var mid := (lift.x0 + lift.x1 + 1) * 0.5
			keys.x = signf(mid - game.hero.pos.x) if absf(mid - game.hero.pos.x) > 0.3 else 0.0
			keys.roll = t < 200 and t > late and (t - late) % 48 == 0
			there[0] = there[0] + 1 if lift.on else 0
			return t > 200 and there[0] > 60)
		_want(there[0] > 60, "rolls on it on the way %s and does not get back on it" % ("up" if up else "down"))


## What is drawn stands under her feet in every picture between two ticks: at full speed, slowed down, and while a blow holds everything.
func _is_drawn(up: bool, k: int) -> void:
	_set_up(lift.foot if up else lift.top)
	_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.y))
	_run(Lift.WAIT + 14, func(_t: int) -> bool: return false)
	game.cam = game._cam_goal()
	game.cam_last = game.cam
	var place: Place = game.scenery.stock[room.data.place]
	var hub: Array = place.wheels.filter(func(w: Array) -> bool: return w.size() > 4 and int(-w[4]) - 1 == k and w[4] < 0.0)
	if hub.is_empty():
		_want(false, "has no part for this lift in the scenery")
		return
	var most := 0.0
	for t in 26:
		if t == 6:
			game.slow(12, 0.3)
		if t == 18:
			game.freeze(4)
		_run(1, func(_t: int) -> bool: return false)
		await get_tree().process_frame
		var at: float = Scenery.ZERO - (place.position.y + (hub[0][0] as Node3D).position.y) - room.ground + lift.foot - room.at.y
		most = maxf(most, absf(at - game.hero.position.y / C + 0.02))
	_want(most < 0.002, "is drawn %.3f cells away from the lift she stands on" % most)


## She drops through it at the top, pulls herself up on the floor beside it, and steps back onto it: it carries her again.
func _climbs_back(side: float) -> void:
	_set_up(lift.top)
	lift.been = true
	var rim := float(lift.x0) if side < 0.0 else float(lift.x1 + 1)
	if not ground().solid(floori(rim + side * 0.5), int(lift.top)) or not _put(Vector2(rim + side * 0.6, lift.top)) or not _put(Vector2(rim - side * 0.4, lift.top)):
		return
	_run(3, func(_t: int) -> bool: return false)
	keys.y = 1.0
	keys.jump = true
	_run(1, func(_t: int) -> bool: return false)
	keys.y = 0.0
	keys.x = side
	_run(60, func(_t: int) -> bool: return game.hero.grounded)
	_want(absf(game.hero.pos.y - lift.top) < 0.01 and not lift.over(game.hero.pos.x), "drops through it and cannot pull herself up beside it")
	keys.x = -side
	_run(60, func(_t: int) -> bool: return lift.over(game.hero.pos.x + side * 0.5))
	keys.x = 0.0
	_run(6, func(_t: int) -> bool: return false)
	_want(lift.on, "steps back onto it after pulling herself up, and falls through")


## She falls from high up onto it while it stands at the top. The picture goes down as far as if she fell onto the floor beside it, no further.
func _falls_onto(side: float) -> void:
	var beside := lift.x0 - 1.5 if side < 0.0 else lift.x1 + 2.5
	if absf(ground().floor_below(beside, lift.top - 6.0) - lift.top) > 0.01:
		return
	var ways: Array = []
	for x: float in [beside, (lift.x0 + lift.x1 + 1) * 0.5]:
		_set_up(lift.top)
		if not game.hero._free(x, lift.top - 6.0 - game.hero.tall - 0.02) or not _put(Vector2(x, lift.top)):
			return
		game.hero.pos.y = lift.top - 6.0
		game.hero.last = game.hero.pos
		game.hero.fall_from = game.hero.pos.y
		game.hero.grounded = false
		game.ground_y = game.hero.pos.y
		game.falling = 0.0
		game.slope = 0.0
		game.climb = 0.0
		game.lifted = false
		game.cam = game._cam_goal()
		var way := PackedFloat32Array()
		_run(70, func(_t: int) -> bool:
			lift.been = true                                # and stays there
			way.append(game.cam.y)
			return false)
		_want(absf(game.hero.pos.y - lift.top) < 0.01, "falls from high up and does not stand on it")
		ways.append(way)
	var most := 0.0
	for t in 70:
		most = maxf(most, absf(ways[1][t] - ways[0][t]))
	_want(most < 0.1, "falls onto it, and the picture is %.1f cells away from where it should be" % most)


## Enemies on both sides of her while she stands on it, on this floor and on her way: none of them steps into the shaft.
func _beside_the_shaft(side: float, row: float) -> void:
	for kind: String in ["tech", "riot", "press", "wire", "archer"]:
		_set_up(row)
		if not _put(Vector2((lift.x0 if side < 0.0 else lift.x1 + 1) + side * 3.0, row)):
			return
		var m: Mob = game.make(kind, game.hero.pos)
		m.hp = 100000.0
		m.hp_max = m.hp
		_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, row))
		game.calm = false
		_run(900, func(t: int) -> bool:
			keys.x = 0.0 if t % 300 < 200 or not lift.on else signf((lift.x0 + lift.x1 + 1) * 0.5 + side * 1.2 - game.hero.pos.x)
			if absf(game.hero.pos.x - m.pos.x) > 14.0 or not lift.over(game.hero.pos.x):
				_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.y))        # he has thrown her off it
			if row == lift.top and (m.pos.y > row + 0.05 or not m.grounded and lift.over(m.pos.x)):
				_want(false, "has a %s beside her who walks into the shaft" % kind)
				return true
			return false)
		for q in game.shots_in_air:
			q.queue_free()
		game.shots_in_air.clear()
		m.dead = true
		game._physics_process(1.0 / 60.0)


## The test player goes through all the rooms by itself, on every lift its way knows, from the first door to the last.
func _all_the_way() -> void:
	game.restart()
	room = game.level.rooms[-1]
	lift = room.lifts[0] if not room.lifts.is_empty() else game.lifts[0]
	_set_up(lift.foot)
	var player := Bot.new()
	player.game = game
	player.script_name = "run"
	keys.random = player
	_run(maxi(60 * 60 * 2, int(game.level.w * 24.0)), func(_t: int) -> bool: return game.hero.pos.x > game.level.w - 2.5)
	keys.random = null
	_want(game.hero.pos.x > game.level.w - 2.5, "does not get to the last door by herself")
