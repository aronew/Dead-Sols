extends "res://tests/lifts.gd"
## The lifts in the rooms of the main game: everything the market's test does with a lift (tests/lifts.gd), and what only happens here:
## rooms that come one after the other, turned rooms, starting over, and enemies who know nothing of lifts.
##   godot --headless --path game --fixed-fps 60 res://tests/roomlifts.tscn -- [--rooms=lifttest,lifttest~] [--wild=8]
## Without --rooms it takes the test room, both ways round.

const C := Art.CELL


func ground() -> Level:
	return game.level


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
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
	for i: int in game.level.rooms.size():
		for k: int in game.level.rooms[i].lifts.size():
			room = game.level.rooms[i]
			lift = room.lifts[k]
			var before := count
			var cuts: int = game.hero.cuts_done
			await _all()
			for up: bool in [true, false]:
				_rolls(up)
				await _is_drawn(up, k)
			for side: float in [-1.0, 1.0]:
				for row: float in [lift.top, lift.foot]:
					_beside_the_shaft(side, row)
					await get_tree().process_frame
			print("%s, columns %d to %d, rows %d to %d: %d scenes, %d cuts straight through" % [room.name, lift.x0 - room.at.x, lift.x1 - room.at.x, lift.top - room.at.y, lift.foot - room.at.y, count - before, game.hero.cuts_done - cuts])
	_all_the_way()
	print("%d scenes with lifts in %d rooms, %d times off at a balcony: %s" % [count, game.level.rooms.size(), balconies, "all good" if finds.is_empty() else "%d places to look at" % finds.size()])
	get_tree().quit(0 if finds.is_empty() else 1)


## In the middle of a ride the game begins again, by a key or because she has died: new lifts, all of them down, and she rides again.
func _starts_over() -> void:
	for dead: bool in [false, true]:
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
		if dead:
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
		_rides(1.0, (lift.x0 + lift.x1 + 1) * 0.5, true)


## Nobody but her has a lift in the ground. Without them both grounds are the same, column for column.
func _same_ground() -> void:
	var l: Level = game.level
	var hers: Level = game.hero.level
	_want(l != hers and l.w == hers.w and l.rooms == hers.rooms and l.owner == hers.owner, "stands on other rooms than everybody else")
	for cx in l.w:
		var here: Array = l.slants.get(cx, [])
		var more: Array = (hers.slants.get(cx, []) as Array).slice(here.size())
		var lift_: Array = game.lifts.filter(func(q: Lift) -> bool: return q.over(cx + 0.5)).map(func(q: Lift) -> Array: return q.slab)
		_want((hers.slants.get(cx, []) as Array).slice(0, here.size()) == here and more == lift_, "has another ground than she should have")
	for q in [fx_level(), game.gore.level, game.birds.level, game.leaves.level, game.make("tech", l.rooms[0].begin()).level]:
		_want(q == l, "shares her lifts with somebody")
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
	_run(60 * 60 * 2, func(_t: int) -> bool: return game.hero.pos.x > game.level.w - 2.5)
	keys.random = null
	_want(game.hero.pos.x > game.level.w - 2.5, "does not get to the last door by herself")
