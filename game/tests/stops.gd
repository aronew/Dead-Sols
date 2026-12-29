extends Node
## Several districts one after the other, for test pages: does she walk on from one into the next, with its own colours, sky and far city, and is
## everything of the last one closed?
##   godot --headless --path game --fixed-fps 60 res://tests/stops.tscn -- --stops=harbour,harbour~/towers,towers~/oldtown,oldtown~ --only=none

var game: Node
var fails := 0


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func _ready() -> void:
	game = load("res://main.tscn").instantiate()
	add_child(game)
	game.run.with_ride = false                                # the ride from one to the next has a test of its own (train.gd)
	for k in 20:
		await get_tree().physics_frame
	var run: Run = game.run
	var many := run.stops.size()
	truth("%d districts" % many, many > 1)
	game.hero.take_up("giant", true)
	var mobs_before := -1
	var had := []
	for turn in many * 2 + 1:
		var n := turn % many
		var where: String = Room.new(Run.full(run.stops[n][0])).data.get("area", "station")
		truth("stop %d is %s, in its own colours" % [n, where], run.stop == n and Place.area == where and run.area() == where)
		truth("  its rooms: %s" % str(game.level.rooms.map(func(r: Room) -> String: return r.name)), game.level.rooms[0].name == Run.full(run.stops[n][0]) and game.level.rooms.size() == run.stops[n].size() + int(not _ends_at_train()))
		var open: Array = game.scenery.stock.keys()
		truth("  open: %s" % str(open), open.size() == run.places().size() + run.pieces().size() + 5 and Array(run.places()).all(func(p: String) -> bool: return open.has(p) or not FileAccess.file_exists("res://art/%s/place.bin" % p)))
		truth("  nothing left over (%d nodes)" % get_tree().get_node_count(), turn < many + 1 or absi(get_tree().get_node_count() - had[turn - many]) < 40)
		had.append(get_tree().get_node_count())
		truth("  she carries what she had: %s" % game.hero.sword.name, game.hero.sword.name == "giant")
		truth("  the last hour stays what the place says: %.1f" % game.hours.time, game.hours.stay.is_empty() or absf(game.hours.time - float(game.hours.stay.from)) < 0.5)
		if turn == many * 2:
			break
		for i in range(1, game.level.rooms.size()):
			var r: Room = game.level.rooms[i]
			game.hero.hp = game.hero.hp_max
			game.hero.pos = Vector2(r.at.x + 1.5, r.at.y + r.left)
			game.hero.vel = Vector2.ZERO
			for k in 8:
				await get_tree().physics_frame
		var ticks := 0
		if _ends_at_train():
			var at_start: bool = not game.goes_on and not game.train.rides()
			_board()
			while not game.goes_on and ticks < 300:
				ticks += 1
				await get_tree().physics_frame
			truth("  she boards the train, and the picture closes after %.1f s" % (ticks / 60.0), at_start and game.train.rides() and ticks > Train.BOARD + Train.DARK - 5 and ticks < Train.BOARD + Train.DARK + 30)
			var by := float(game.level.rooms[-1].shift)
			for k in 10:
				await get_tree().physics_frame
			truth("  it takes her along: %.1f cells, then %.1f" % [by, game.level.rooms[-1].shift], by > 2.0 and game.level.rooms[-1].shift > by)
			ticks = 0
		truth("  the picture closes behind the last room", game.goes_on and game.ending > 0)
		while game.goes_on and ticks < 600:
			ticks += 1
			await get_tree().physics_frame
		truth("  and opens again after %.1f s" % (ticks / 60.0), ticks < 200)
		await get_tree().process_frame
	# she dies while the picture is closing: she still arrives. A new run in the dark: the same district, whole
	await _leave()
	game.hero_died()
	for k in 80:
		await get_tree().physics_frame
	truth("dead in the doorway: stop %d, life %d" % [run.stop, game.hero.hp], run.stop == 1 % many and game.hero.hp == game.hero.hp_max and not game.goes_on)
	await _leave()
	while game.ending != 1 or game.to_open.is_empty():
		await get_tree().physics_frame
	game.restart()
	truth("a new run in the dark: stop %d, open %s" % [run.stop, str(game.scenery.stock.keys())], run.stop == 2 % many and game.scenery.stock.size() == run.places().size() + run.pieces().size() + 5 and Place.area == run.area() and not game.goes_on)
	for k in 60:
		await get_tree().physics_frame
	truth("and it goes on", game.ending == 0 and game.hud.iris_goal == 1.0)
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)


func _ends_at_train() -> bool:
	return game.level.rooms[-1].data.has("train")


## She stands in the train, or in the door behind the last room.
func _board() -> void:
	var last: Room = game.level.rooms[-1]
	game.hero.pos = Vector2(last.at.x + (float(last.data.train[0]) + 3.0 if _ends_at_train() else 1.5), last.at.y + last.left)
	game.hero.vel = Vector2.ZERO


func _leave() -> void:
	_board()
	for k in 400:
		if game.goes_on:
			return
		await get_tree().physics_frame
