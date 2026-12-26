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


var in_light := 0                                                     ## places that were opened while there was a picture to be seen
var longest := 0.0                                                    ## the longest of the ticks in which a new district is made, in ms

## The same with the picture that closes and opens.
func seen(n := 1) -> void:
	for i in n:
		var open: int = game.scenery.stock.size()
		var began := Time.get_ticks_usec()
		game._physics_process(0.0)
		if game.scenery.stock.size() > open and game.hud.iris > 0.02:
			in_light += 1
		if game.scenery.stock.size() != open:
			longest = maxf(longest, (Time.get_ticks_usec() - began) / 1000.0)
		game.hud._process(1.0 / 60.0)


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
	var more := []
	var nodes := []
	var maps := {}
	var waited := 0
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
		seen(Road.ON - 2)
		if hero.pos.x < from + 4.0 or game.run.legs != i:
			truth("ride %d: she rides away with it, %.1f cells" % [i, hero.pos.x - from], false)
		var waits := 0
		while game.run.legs == i and waits < 90:                      # its places are opened now, one in every tick, while the picture is dark
			seen()
			waits += 1
		waited = maxi(waited, waits)
		if game.run.legs != i + 1 or game.here != 0 or road.rides() or hero.sword.name != sword or hero.gun.name != gun:
			truth("ride %d: the next district, and she still has what she carries" % i, false)
		if hero.hp < hero.hp_max or hero.flasks < 2:
			truth("ride %d: rested" % i, false)
		alone()
		step(30)
		await get_tree().process_frame
		await get_tree().process_frame
		stock.append(game.scenery.stock.size())
		var asked := {}
		for q: Array in game.run.scenes(game.level):
			asked[q[1]] = true
		more.append(game.scenery.stock.keys().filter(func(n: String) -> bool: return not asked.has(n) and not n.begins_with("city ") and n != "clouds").size())
		nodes.append(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	truth("%d trains taken, %d different maps, she keeps %s and %s" % [rides, maps.size(), sword, gun], game.run.legs == rides and hero.sword.name == sword and hero.gun.name == gun)
	truth("a train and a small room do not count as places", walked)
	truth("the places of the next district are opened in the dark (in the light: %d)" % in_light, in_light == 0)
	print("      the longest tick of a change took %.0f ms, the next district came after %d dark ticks at the most; places that are open %s; nodes %s" % [longest, waited, str(stock), str(nodes)])
	truth("nothing piles up: %s places are open that the map does not need" % str(more), more.max() == more.min() and more.max() <= 2 and nodes[-1] < nodes[0] * 1.5)
	# ---- dying
	hero.hp = 1.0
	while hero.state != Hero.S.DEAD:
		hero.hurt(200.0, hero.pos.x + 1.0, hero.pos)
		step()
	in_light = 0
	for i in 400:
		seen()
		if game.run.legs == 0 and hero.state != Hero.S.DEAD:
			break
	truth("she dies, and a new run begins, made in the dark (in the light: %d)" % in_light, game.run.legs == 0 and hero.state != Hero.S.DEAD and in_light == 0)
	step(5)
	truth("with the katana and the red gun: %s, %s" % [hero.sword.name, hero.gun.name], hero.sword.name == "katana" and hero.gun.name == "smg" and hero.coming == [null, null])
	truth("and she counts from one again (%d)" % road.places, road.places == 1)
	seen(60)
	in_light = 0
	game.ending = game.SHUT                                         # what the key for a new run does
	var map: Variant = game.run.layout.get("id", 0)
	for i in 120:
		seen()
		if game.ending == 0:
			break
	truth("the key for a new run brings another district, made in the dark (%s after %s, in the light: %d)" % [str(game.run.layout.get("id", 0)), str(map), in_light], game.ending == 0 and game.run.layout.get("id", 0) != map and in_light == 0 and hero.state == Hero.S.MOVE)
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)
