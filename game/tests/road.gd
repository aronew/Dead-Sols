extends Node
## Checks what a district has besides its places (src/road): the cases, the train, dying, and that nothing piles up from one district to the next.
##   godot --headless --path game --fixed-fps 60 res://tests/road.tscn -- --map=new --seed=3
## With --rides=30 it takes so many trains in a row.

class Hands extends Bot:
	var x := 0.0
	var take := false

	func fill(pad: Pad) -> void:
		pad.clear()
		pad.x = x
		pad.take = take
		pad.take_held = take
		pad.shoot = take                                  # the key that takes also shoots elsewhere
		pad.shoot_held = take
		take = false


var fails := 0
var game: Node
var hero: Hero
var hands := Hands.new()


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func step(n := 1) -> void:
	for i in n:
		game._physics_process(0.0)


func alone() -> void:
	for m: Mob in game.mobs:
		m.queue_free()
	game.mobs.clear()
	game.due.clear()


## Puts her on the floor of this room, this far from its left end.
func put(r: Room, x: float, row: float) -> void:
	hands.x = 0.0
	hero.spawn(r.out(x, row))
	game.cam = game._cam_goal()
	step(3)


## Until this is so, at most this many ticks.
func until(yes: Callable, n := 400) -> bool:
	for i in n:
		if yes.call():
			return true
		step()
	return yes.call()


## The drawings of a weapon are read beside the game, so this takes as long as it takes: at most five seconds.
func holds(k: int, what: String) -> bool:
	for i in 500:
		if (hero.gun if k else hero.sword).name == what and hero.coming[k] == null:
			return true
		step()
		await get_tree().create_timer(0.01).timeout
	return false


func _ready() -> void:
	Engine.max_fps = 0
	game = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(game)
	game.set_physics_process(false)
	hands.game = game
	game.bot = hands
	hero = game.hero
	var road: Road = game.road
	truth("she begins with the katana and the red gun: %s, %s" % [hero.sword.name, hero.gun.name], hero.sword.name == "katana" and hero.gun.name == "smg")
	truth("all rooms of the map are there (%d)" % game.level.rooms.size(), game.level.rooms.size() == game.run.layout.rooms.size())
	var wants: Array = game.level.rooms.filter(func(r: Room) -> bool: return r.data.has("find"))
	var many := 0
	for r: Room in wants:
		many += 2 if r.data.get("big", false) else 1
	truth("%d rooms with something to find, %d cases" % [wants.size(), road.finds.size()], wants.size() > 0 and road.finds.size() == many)
	var kinds := {}
	for f in road.finds:
		kinds[f.what.name] = true
	truth("no weapon lies there twice, and none she carries: %s" % str(kinds.keys()), kinds.size() == road.finds.size() and not kinds.has("katana") and not kinds.has("smg"))
	alone()
	# ---- a case
	for f in road.finds.duplicate():
		var what: String = f.what.name
		var k := int(f.what.is_gun)
		var way := 1.0 if f.room.doors.any(func(d: Array) -> bool: return d[0] == 0 and d[2] >= 0) else -1.0     # she comes from the door
		put(f.room, f.at.x - f.room.at.x - 4.1 * way, f.at.y - f.room.at.y)
		truth("%s: the case is shut from afar" % what, f.t < 0 and road.at_hand != f)
		hands.x = way
		var opened: bool = until(func() -> bool: return f.t > Road.SNAP, 120)
		until(func() -> bool: return (f.at.x - hero.pos.x) * way < 1.2, 120)
		hands.x = 0.0
		truth("%s: it opens when she comes" % what, opened and f.piece[0] == "case_open")
		truth("%s: she can take it" % what, until(func() -> bool: return road.at_hand == f, 60))
		var old: String = hero.gun.name if k else hero.sword.name
		var bullets: int = game.shots_in_air.size()
		hands.take = true
		step()
		hands.take = true                                       # the key is pressed twice
		step(2)
		hands.take = true
		step(2)
		truth("%s: hers lies in the case now (%s), also when the key is pressed twice" % [what, f.what.name], f.what.name == old and f.taken)
		truth("%s: she has it" % what, await holds(k, what))
		truth("%s: and the key has not shot" % what, game.shots_in_air.size() <= bullets)
		step(80)
		hands.take = true
		step(2)
		truth("%s: she can also change her mind" % what, await holds(k, old) and f.what.name == what)
		step(80)
		hands.take = true
		step(2)
		await holds(k, what)
		await get_tree().process_frame
	var sword := hero.sword.name
	var gun := hero.gun.name
	game.choose(0)
	game.choose(8)
	step(30)
	truth("the number keys give her nothing here", hero.sword.name == sword and hero.gun.name == gun and hero.coming == [null, null])
	# ---- the train, again and again
	var rides := 6
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--rides="):
			rides = int(a.get_slice("=", 1))
	var stock := []
	var nodes := []
	var maps := {}
	var slow := 0.0
	var walked := true
	for i in rides:
		alone()
		var t: Room = game.level.rooms.filter(func(r: Room) -> bool: return r.role == "train")[0]
		var there := road.places
		put(t, float(t.data.train[0]) + 4.0, t.left)
		walked = walked and road.places == there
		maps[game.run.layout.get("id", 0)] = true
		if not until(func() -> bool: return road.rides(), 90):
			truth("ride %d: the doors shut behind her" % i, false)
			break
		hero.hp = 40.0
		hero.flasks = 0
		var from := hero.pos.x
		step(Road.ON - 2)
		if hero.pos.x < from + 4.0 or game.run.legs != i:
			truth("ride %d: she rides away with it, %.1f cells" % [i, hero.pos.x - from], false)
		var began := Time.get_ticks_usec()
		step(4)
		slow = maxf(slow, (Time.get_ticks_usec() - began) / 1000.0)
		if game.run.legs != i + 1 or game.here != 0 or road.rides() or hero.sword.name != sword or hero.gun.name != gun:
			truth("ride %d: the next district, and she still has what she carries" % i, false)
		if hero.hp < hero.hp_max or hero.flasks < 2:
			truth("ride %d: rested" % i, false)
		alone()
		step(30)
		await get_tree().process_frame
		await get_tree().process_frame
		stock.append(game.scenery.stock.size())
		nodes.append(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	truth("%d trains taken, %d different maps, she keeps %s and %s" % [rides, maps.size(), sword, gun], game.run.legs == rides and hero.sword.name == sword and hero.gun.name == gun)
	truth("a train and a small room do not count as places", walked)
	print("      the longest change took %.0f ms; places that are open %s; nodes %s" % [slow, str(stock), str(nodes)])
	truth("nothing piles up", stock.max() - stock[0] <= 6 and nodes[-1] < nodes[0] * 1.5)
	# ---- dying
	hero.hp = 1.0
	while hero.state != Hero.S.DEAD:
		hero.hurt(200.0, hero.pos.x + 1.0, hero.pos)
		step()
	truth("she dies, and a new run begins", until(func() -> bool: return game.run.legs == 0 and hero.state != Hero.S.DEAD, 400))
	step(5)
	truth("with the katana and the red gun: %s, %s" % [hero.sword.name, hero.gun.name], hero.sword.name == "katana" and hero.gun.name == "smg" and hero.coming == [null, null])
	truth("and she counts from one again (%d)" % road.places, road.places == 1)
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)
