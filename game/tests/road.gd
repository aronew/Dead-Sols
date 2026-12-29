extends Node
## Checks what a district has besides its places (src/road): the cases, the teleporters, the train, dying, and that nothing piles up from one
## district to the next.
##   godot --headless --path game --fixed-fps 60 res://tests/road.tscn -- --map=new --seed=3
## With --rides=30 it takes so many trains in a row.

class Hands extends Bot:
	var x := 0.0
	var y := 0.0
	var take := false
	var dodge := false
	var attack := false
	var holds := 0                                        ## so many ticks it stays down
	var walks_on := true                                  ## in the train she walks on by herself, out at its door

	func fill(pad: Pad) -> void:
		pad.clear()
		pad.x = 1.0 if walks_on and game.run.riding else x
		pad.y = y
		pad.dodge = dodge
		dodge = false
		pad.attack = attack
		attack = false
		pad.take = take
		pad.take_held = take or holds > 0
		pad.shoot = take                                  # the key that takes also shoots elsewhere
		pad.shoot_held = pad.take_held
		take = false
		holds = maxi(holds - 1, 0)


var fails := 0
var game: Node
var hero: Hero
var hands := Hands.new()


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


var shots := 0                                                        ## so many times her gun has gone off. The laser cannon counts as soon as she charges it
var gun_was := [null, 0]

func _count() -> void:
	var n: int = hero.gun.fired if "fired" in hero.gun else int(hero.state == Hero.S.CUT and hero.swing in ["charge", "air_charge", "fire", "air_fire"])
	if hero.gun == gun_was[0]:
		shots += maxi(n - gun_was[1], 0)
	gun_was = [hero.gun, n]


func step(n := 1) -> void:
	for i in n:
		game._physics_process(0.0)
		_count()


var in_light := 0                                                     ## places that were opened while there was a picture to be seen
var longest := 0.0                                                    ## the longest of the ticks in which a new district is made, in ms

## The same with the picture that closes and opens.
func seen(n := 1) -> void:
	for i in n:
		var open: int = game.scenery.stock.size()
		var began := Time.get_ticks_usec()
		game._physics_process(0.0)
		_count()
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
	var late := Time.get_ticks_msec() + 30000                          # its drawings are read beside the game, in real time
	while Time.get_ticks_msec() < late:
		if (hero.gun if k else hero.sword).name == what and hero.coming[k] == null:
			return true
		step()
		await get_tree().create_timer(0.01).timeout
	return false


## The left stick of a gamepad: so far to the right.
func _stick(v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = JOY_AXIS_LEFT_X
	e.axis_value = v
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func _key(k: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = down
	Input.parse_input_event(e)
	Input.flush_buffered_events()


## As if she had been to these teleporters.
func _wakes(a: Ports.Port, b: Ports.Port) -> void:
	for p: Ports.Port in [a, b]:
		p.t = maxi(p.t, 100)
		p.still[0] = "capsule_on"
		game.road.ports._springs(p, 90)


func _sleeps(p: Ports.Port) -> void:
	p.t = -1
	p.wait = 0
	p.gap = 0.0
	p.still[0] = "capsule"
	game.road.ports._apart(p)


## The keys that bring the choice on the open map to this one: the shortest row of presses.
func _presses(ports: Ports, goal: Ports.Port) -> Array[Vector2]:
	var began := ports.chosen
	var by := {began: [] as Array[Vector2]}
	var next: Array[Ports.Port] = [began]
	while not next.is_empty() and not by.has(goal):
		var one: Ports.Port = next.pop_front()
		for way: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
			ports.chosen = one
			ports._steers(way)
			if not by.has(ports.chosen):
				var row: Array[Vector2] = by[one].duplicate()
				row.append(way)
				by[ports.chosen] = row
				next.append(ports.chosen)
	ports.chosen = began
	return by.get(goal, [] as Array[Vector2])


## Presses them, one after the other.
func _press(row: Array[Vector2]) -> void:
	for way in row:
		hands.x = way.x
		hands.y = way.y
		step(2)
		hands.x = 0.0
		hands.y = 0.0
		step(2)


func _teleporters() -> void:
	var road: Road = game.road
	var ports: Ports = road.ports
	var rooms := game.level.rooms as Array[Room]
	var ends := ports.all.filter(func(p: Ports.Port) -> bool: return p.home != null)
	truth("%d teleporters: one in every dead end, one at every crossing, one before the train" % ports.all.size(),
			ends.size() == rooms.filter(func(r: Room) -> bool: return r.role == "find").size() and ports.all.size() == rooms.filter(func(r: Room) -> bool: return r.role in ["find", "train"] or r.crossing).size())
	for p: Ports.Port in ports.all:                                       # the cases before have woken some of them
		_sleeps(p)
	for p: Ports.Port in ports.all:
		truth("%s: there is room for it on a floor" % p.room.name, range(floori(p.at.x - 1.7), floori(p.at.x + 1.7) + 1).all(func(k: int) -> bool: return game.level.solid(k, int(p.at.y)) and range(1, 5).all(func(j: int) -> bool: return not game.level.solid(k, int(p.at.y) - j))))
	var first: Ports.Port = null
	for p: Ports.Port in ends:
		for q: Ports.Port in ports.all:
			_sleeps(q)
		_wakes(p.home, p.home)                                             # she has come past that one on her way here
		var way := signf(p.at.x - p.room.middle())
		put(p.room, p.at.x - p.room.at.x - 9.5 * way, p.at.y - p.room.at.y)
		truth("%s: it sleeps until she comes" % p.room.name, not p.awake() and p.gap == 0.0 and ports.at_hand == null)
		for q: Array in p.room.low:                                        # behind a low hole it sleeps until she is through
			step(60)
			truth("%s: also while she stands before the hole" % p.room.name, not p.awake())
			put(p.room, (q[1] if way > 0.0 else q[0]) + 0.6 * way, q[2])
		var stop := 0.8 if p == ends[0] else -1.6                          # she stops before its middle, or runs on to the wall behind it
		hands.x = way
		until(func() -> bool: return (p.at.x - hero.pos.x) * way < stop, 120)
		hands.x = 0.0
		until(func() -> bool: return p.awake() and p.gap > 0.5, 80)
		truth("%s: it is awake, and she can use it %.1f from its middle" % [p.room.name, absf(p.at.x - hero.pos.x)], until(func() -> bool: return ports.usable(), 60) and ports.at_hand == p and p.still[0] == "capsule_on" and (p.at.x - hero.pos.x) * way < stop)
		truth("%s: only the teleporter is offered there" % p.room.name, road.at_hand == null)
		var before := shots
		var life := hero.hp
		hands.take = true
		step(2)
		truth("%s: it opens the map, and the way back is chosen already" % p.room.name, ports.choosing and ports.chosen == p.home and not ports.busy())
		hands.take = true                                                  # the key pressed twice, as fast as anybody can
		step(2)
		truth("%s: the map is shut, and she is on her way" % p.room.name, not ports.choosing and ports.busy())
		var took := 2
		hero.hurt(30.0, 1.0, hero.pos)                                   # on her way to its middle
		while hero.visible and took < 40:
			step()
			took += 1
		var hidden := not hero.visible
		hero.hurt(30.0, 1.0, hero.pos)                                   # and inside
		while ports.busy() and took < 200:
			step()
			took += 1
		truth("%s: it brings her to %s in %d ticks" % [p.room.name, p.home.room.name, took], hidden and took < 75 and absf(hero.pos.x - p.home.at.x) < 0.5 and absf(hero.pos.y - p.home.at.y) < 0.1 and game.here == p.home.room.index)
		truth("%s: she stands there as before, the picture is with her, and nothing was shot" % p.room.name, hero.visible and hero.state == Hero.S.MOVE and hero.grounded and hero.hp == life and shots == before and absf(game.cam.x + game.view.x * 0.5 - hero.pos.x) < game.view.x * 0.4 and p.home.awake() and p.home.gap > 0.4)
		hands.x = way
		step(20)
		truth("%s: and she can walk on" % p.room.name, absf(hero.pos.x - p.home.at.x) > 1.0)
		hands.x = 0.0
		if first == null:
			first = p
			step(60)
			hero.stand_at(p.home.at)
			for q: Ports.Port in ports.all:
				if q != p.home:
					_sleeps(q)
			until(func() -> bool: return ports.usable(), 80)
			hands.take = true
			step(3)
			truth("alone it only says that there is nowhere to go yet", not ports.choosing and not ports.busy() and game.frozen == 0 and ports.nod > 0.0)
	# ---- the map
	for p: Ports.Port in ports.all:
		_wakes(p, p)
	var from: Ports.Port = first.home
	var side := 1.0 if from.at.x > from.room.middle() else -1.0             # she comes out of the side way, runs past it and presses the key all the time
	hero.stand_at(from.at + Vector2(side * 3.2, 0))
	step(2)
	ports.rest = 0
	hands.x = -side
	for i in 60:
		hands.take = true
		step()
		if (from.at.x - hero.pos.x) * side > Ports.NEAR:
			break
	truth("whoever only runs past is not asked anything", not ports.choosing and (from.at.x - hero.pos.x) * side > Ports.NEAR)
	hands.x = 0.0
	hands.take = false
	hero.stand_at(from.at)
	step(70)
	hands.take = true
	step(2)
	truth("at a crossing it opens the map", ports.choosing and ports.chosen != null and ports.chosen != from)
	for i in 6:                                                             # somebody hammers on the key
		hands.take = true
		step(4)
	truth("there the key pressed twice by mistake sends her nowhere", ports.choosing and not ports.busy())
	var held := hero.pos
	var most := 0
	for goal: Ports.Port in ports.all:
		if goal == from:
			continue
		var row := _presses(ports, goal)
		most = maxi(most, row.size())
		_press(row)
		truth("on the map she gets to %s with the keys, and time stands still" % goal.room.name, ports.chosen == goal and hero.pos == held and ports.choosing) if ports.chosen != goal or hero.pos != held or not ports.choosing else null
	truth("on the map every one of them is at most %d presses away" % most, most > 0 and most <= ports.all.size() - 2)
	for way: Vector2 in [Vector2.RIGHT, Vector2.UP, Vector2.LEFT, Vector2.DOWN, Vector2.RIGHT]:
		for i in 8:
			_press([way] as Array[Vector2])
			truth("the choice stays with those that are awake", false) if ports.chosen == from or not ports.chosen.awake() or not ports.choosing else null
	hands.dodge = true
	step(8)
	truth("she stays", not ports.choosing and not ports.busy() and hero.state == Hero.S.MOVE and hero.pos == held)
	hero.hurt(10.0, 1.0, hero.pos)
	hands.take = true
	step(2)
	truth("while a blow throws her back she cannot use it", hero.state != Hero.S.MOVE and not ports.choosing and not ports.busy())
	step(60)
	Pad.holding = "touch"                                                   # the same with a finger
	for goal: int in [0, 1]:
		hero.stand_at(from.at)
		ports.rest = 0
		seen(60)
		for i in 2:
			road.tapped(game.on_screen(from.at) + Vector2(0, -160))
			seen(8)
		seen(12)
		truth("a finger on it opens the map, and once more by mistake changes nothing", ports.choosing and not ports.busy())
		if goal == 0:
			road.tapped(Vector2(30, 500))                           # the second one comes slowly
			seen(2)
			truth("not even if it comes late, and beside the map", ports.choosing and not ports.busy())
			seen(10)
			road.tapped(Vector2(30, 500))
			seen(4)
			truth("beside the map she stays", not ports.choosing and not ports.busy() and hero.pos == held)
		else:
			var a: SmallMap.Aside = road.plan.asides.filter(func(q: SmallMap.Aside) -> bool: return q.port != from)[0]
			var on_it := road.plan.spot(game.hud, a.at) + a.by
			road.tapped(on_it)
			seen(1)
			truth("not even if there is something to go to where it comes down", ports.choosing and not ports.busy())
			seen(8)
			road.tapped(on_it)
			until(func() -> bool: return not ports.busy(), 120)
			truth("a finger on the round picture (%s) brings her to its teleporter in %s" % [a.name, a.port.room.name], absf(hero.pos.x - a.port.at.x) < 0.5 and game.here == a.port.room.index)
	Pad.holding = "keys"
	hero.stand_at(from.at)                                                  # and with a mouse
	ports.rest = 0
	seen(12)
	hands.take = true
	seen(24)
	var other: Ports.Port = ports.others(from).filter(func(q: Ports.Port) -> bool: return q != ports.chosen)[0]
	var there := road.plan.spot(game.hud, other.at)
	var chosen := ports.chosen
	for i in 6:
		ports.pointed(there + Vector2(i % 2, 0))
		seen(1)
	truth("a mouse that lies there and trembles chooses nothing", ports.chosen == chosen)
	ports.pointed(there + Vector2(0, 60))
	ports.pointed(there)
	truth("one that moves there does", ports.chosen == other)
	road.tapped(there, false)
	until(func() -> bool: return not ports.busy(), 120)
	truth("and a click brings her to %s" % other.room.name, absf(hero.pos.x - other.at.x) < 0.5 and game.here == other.room.index)
	for goal: Ports.Port in ports.all:
		if goal == from:
			continue
		hero.stand_at(from.at)
		ports.rest = 0
		step(12)
		hands.take = true
		step(2)
		_press(_presses(ports, goal))
		step(Ports.EARLY + 2)
		hands.take = true
		step(2)
		until(func() -> bool: return not ports.busy(), 120)
		truth("from %s to %s" % [from.room.name, goal.room.name], absf(hero.pos.x - goal.at.x) < 0.5 and absf(hero.pos.y - goal.at.y) < 0.1 and game.here == goal.room.index and hero.visible)
	# ---- what is chosen already in a dead end when she has been further along the road before: not the way back, that would be behind her
	for p: Ports.Port in ends:
		hero.stand_at(p.at)
		ports.rest = 0
		step(12)
		hands.take = true
		step(2)
		var open: Array = ports.others(p).filter(func(q: Ports.Port) -> bool: return ports.unseen(q))
		var on := ports.all.any(func(q: Ports.Port) -> bool: return q.home == null and q.room.step > p.home.room.step)
		truth("%s, and she has been further: %s is chosen already" % [p.room.name, ports.chosen.room.name], ports.choosing and on and (ports.chosen in open if open else ports.chosen.room.role == "train"))
		hands.dodge = true
		step(10)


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
	var hidden: int = game.level.rooms.filter(func(r: Room) -> bool: return r.data.has("secret")).size() + game.dens.size()          # one more in every hidden room, and one behind a low hole: see secret.gd, den.gd
	truth("%d rooms with something to find, %d cases, %d hidden ones" % [wants.size(), road.finds.size() - hidden, hidden], wants.size() > 0 and road.finds.size() == many + hidden)
	var kinds := {}
	for f in road.finds:
		kinds[f.what.name] = true
	truth("no weapon lies there twice, and none she carries: %s" % str(kinds.keys()), kinds.size() == road.finds.size() and not kinds.has("katana") and not kinds.has("smg"))
	alone()
	for f in road.finds:                                                    # what they cost is what tests/gold.gd is about: here all of them are free
		f.price = 0
	# ---- two cases side by side: to someone who runs in the second weapon speaks before she is past it, and as long as she is nearer to it than to the teleporter
	for r: Room in wants:
		if not r.data.get("big", false):
			continue
		var two: Array = road.finds.filter(func(f: Road.Find) -> bool: return f.room == r)
		var way := 1.0 if r.doors.any(func(d: Array) -> bool: return d[0] == 0 and d[2] >= 0) else -1.0
		two.sort_custom(func(a: Road.Find, b: Road.Find) -> bool: return (a.at.x - b.at.x) * way < 0.0)
		var last: Road.Find = two[1]
		var port: Ports.Port = road.ports.all.filter(func(p: Ports.Port) -> bool: return p.room == r)[0]
		var from := Vector2(two[0].at.x - r.at.x - 6.0 * way, two[0].at.y - r.at.y)
		while game.level.solid(floori(r.at.x + from.x), floori(r.at.y + from.y) - 1):
			from.y -= 1.0
		put(r, from.x, from.y)
		hands.x = way
		until(func() -> bool: return road.at_hand == last, 200)
		var came: float = (hero.pos.x - last.at.x) * way
		until(func() -> bool: return road.at_hand != last, 200)
		var went: float = (hero.pos.x - last.at.x) * way
		var half := absf(port.at.x - last.at.x) * 0.5
		truth("%s: the second weapon can be taken from %.1f before it to %.1f behind it" % [r.name, -came, went], came < -2.0 and absf(went - minf(half, Road.NEAR)) < 0.3)
		hands.x = 0.0
		step(20)
		for f: Road.Find in two:
			f.t = -1
			f.up = 0
			f.piece[0] = "case"
			f.piece[4] = Vector3.ONE
	# ---- a case
	for f in road.finds.duplicate():
		if game.dens.any(func(d: Den) -> bool: return d.room == f.room and d.find == f.at):          # nobody runs in there: tests/lesson.gd
			continue
		var what: String = f.what.name
		var k := int(f.what.is_gun)
		var way := 1.0 if f.room.doors.any(func(d: Array) -> bool: return d[0] == 0 and d[2] >= 0) else -1.0     # she comes from the door
		if f.hidden:                                                    # or in at the hole in the wall
			way = game.secrets.filter(func(q: Secret) -> bool: return q.room == f.room)[0].way
		var from := Vector2(f.at.x - f.room.at.x - 4.1 * way, f.at.y - f.room.at.y)
		while game.level.solid(floori(f.room.at.x + from.x), floori(f.room.at.y + from.y) - 1):                  # over the furniture before it
			from.y -= 1.0
		put(f.room, from.x, from.y)
		var beside: bool = road.finds.any(func(o: Road.Find) -> bool: return o != f and o.room == f.room and o.t >= 0)
		truth("%s: the case is shut from afar%s" % [what, ", or open with the one beside it" if beside else ""], (f.t < 0 or beside) and road.at_hand != f)
		hands.x = way
		if f.hidden:                                                    # this one waits until she stands at it and has had a look round
			until(func() -> bool: return (f.at.x - hero.pos.x) * way < 0.5, 120)
			hands.x = 0.0
		var opened: bool = until(func() -> bool: return f.t > Road.SNAP, 120)
		until(func() -> bool: return (f.at.x - hero.pos.x) * way < 1.2, 120)
		hands.x = 0.0
		truth("%s: it opens when she comes" % what, opened and f.piece[0] == "case_open")
		truth("%s: she can take it" % what, until(func() -> bool: return road.at_hand == f, 60))
		var old: String = hero.gun.name if k else hero.sword.name
		var before := shots
		hands.take = true
		step()
		hands.take = true                                       # the key is pressed twice
		step(2)
		hands.take = true
		step(2)
		truth("%s: hers lies in the case now (%s), also when the key is pressed twice" % [what, f.what.name], f.what.name == old and f.taken)
		truth("%s: she has it" % what, await holds(k, what))
		truth("%s: and the key has not shot" % what, shots == before)
		step(80)
		hands.take = true
		step(2)
		truth("%s: she can also change her mind" % what, await holds(k, old) and f.what.name == what)
		step(80)
		hands.take = true
		step(2)
		await holds(k, what)
		await get_tree().process_frame
	if hero.sword.name == "giant":                                          # with it she is slower, and what follows counts the ticks of her run
		hero.take_up("long", true)
	var sword := hero.sword.name
	var gun := hero.gun.name
	game.choose(0)
	game.choose(8)
	step(30)
	truth("the number keys give her nothing here", hero.sword.name == sword and hero.gun.name == gun and hero.coming == [null, null])
	_teleporters()
	# ---- the open map is arranged again when the window or the hands change
	var some: Ports.Port = road.ports.all.filter(func(p: Ports.Port) -> bool: return p.home != null)[0]
	hero.stand_at(some.at)
	road.ports.rest = 0
	step(12)
	hands.take = true
	step(20)
	var held := Pad.holding
	var first: Array = road.plan.made_for
	Pad.holding = "touch" if held != "touch" else "keys"
	step(2)
	truth("the open map suits other hands at once", road.ports.choosing and road.plan.made_for != first and road.plan.made_for[2] == Pad.holding)
	# ---- one push of a gamepad's stick is one step on it, also when the hand trembles
	game.bot = null
	road.ports.choose(road.ports.others(some).reduce(func(a: Ports.Port, b: Ports.Port) -> Ports.Port: return a if a.at.x < b.at.x else b))
	var right: Array = [1, mini(1, road.ports.others(some).size() - 2)]          # in a small map the first step may be the last
	var went := []
	for push: Array in [[0.3, 0.6, 0.5, 0.6, 0.5, 1.0, 0.5, 0.6, 0.2, 0.0], [1.0, 0.0]]:
		var was := road.ports.chosen
		var n := 0
		for v: float in push:
			_stick(v)
			step()
			n += int(road.ports.chosen != was)
			was = road.ports.chosen
		went.append(n)
	truth("one push of the stick is one step on the open map, also for a hand that trembles %s" % [went], went == right)
	# ---- the stick of the page: pushed up it presses I, which leads up on the map and is nothing to her elsewhere
	var low: Ports.Port = road.ports.others(some).reduce(func(a: Ports.Port, b: Ports.Port) -> Ports.Port: return a if a.at.y > b.at.y else b)
	road.ports.choose(low)
	_key(KEY_I, true)
	step(2)
	truth("the stick of the page goes up on the open map: from %s to %s" % [low.room.name, road.ports.chosen.room.name], road.ports.chosen.at.y < low.at.y)
	_key(KEY_I, false)
	step()
	game.bot = hands
	Pad.holding = held
	step(2)
	hands.dodge = true
	step(20)
	var stood := hero.pos
	game.bot = null
	_key(KEY_I, true)
	step(12)
	truth("and she does not jump for it", hero.grounded and hero.pos.distance_to(stood) < 0.01 and hero.state == Hero.S.MOVE and not road.ports.choosing)
	_key(KEY_I, false)
	step()
	game.bot = hands
	# ---- a key that goes down right after the map has closed shoots nothing
	hero.take_up("smg")
	truth("she has the red gun again", await holds(1, "smg"))
	hands.attack = true                                          # and the sword in her hand
	step(90)
	truth("and it is ready to shoot", hero.arm == hero.sword and hero.state == Hero.S.MOVE)
	var ports: Ports = road.ports
	var end: Ports.Port = ports.all.filter(func(p: Ports.Port) -> bool: return p.home != null)[0]
	for wait: int in [1, 4, 7, 8, 9, 12]:
		hero.stand_at(end.at)
		ports.rest = 0
		step(12)
		hands.take = true
		step(20)
		var was_open: bool = ports.choosing
		hands.dodge = true
		step(wait)
		hands.take = true
		hands.holds = 30
		var before := shots
		step(40)
		truth("E held down %d ticks after the map has closed shoots nothing (%d)" % [wait, shots - before], was_open and shots == before)
		if ports.choosing:
			hands.dodge = true
			step(20)
	hero.take_up(gun)
	truth("and the one she had before", await holds(1, gun))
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
		game._picture_to_her()                                             # she may have come from the other end of the map
		walked = walked and road.places == there
		maps[game.run.layout.get("id", 0)] = true
		if not until(func() -> bool: return game.train.rides(), 90):
			truth("ride %d: the doors shut behind her" % i, false)
			break
		hero.hp = 40.0
		hero.flasks = 0
		var from := hero.pos.x
		seen(Train.DARK + 24)
		if hero.pos.x < from + 4.0 or game.run.legs != i:
			truth("ride %d: she rides away with it, %.1f cells" % [i, hero.pos.x - from], false)
		if i == 0:
			game.scenery.look(game.cam, game.view, 1.0 / 60.0)
			var foot := t.at.x + float(t.data.port[0])
			truth("the train has gone %.1f cells, and the teleporter stands where it stood" % t.shift, t.shift > 4.0 and game.scenery.theirs[t.index].any(func(p: Place) -> bool: return absf(p.position.x - foot) < 0.01))
		var dark := 0
		for n in 1200:                                                # its places are opened now, one in every tick, while the picture is dark. In between she walks through the train
			if game.run.legs > i:
				break
			seen()
			dark = dark + 1 if game.hud.iris < 0.02 else 0
			waited = maxi(waited, dark)
		if game.run.legs != i + 1 or game.here != 0 or game.train.rides() or hero.sword.name != sword or hero.gun.name != gun:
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
	print("      the longest tick of a change took %.0f ms, the picture was dark for %d ticks at the most; places that are open %s; nodes %s" % [longest, waited, str(stock), str(nodes)])
	truth("nothing piles up: %s places are open that the map does not need" % str(more), more.max() == more.min() and more.max() <= 2 and nodes[-1] < nodes[0] * 1.5)
	# ---- a new run while she is on her way, and with the map open
	for k in 3:
		alone()
		var ends: Array = road.ports.all.filter(func(q: Ports.Port) -> bool: return q.home != null)
		var p: Ports.Port = ends[k % ends.size()]
		_wakes(p, p.home)
		if k < 2:
			hero.stand_at(p.at)
			step(12)
			hands.take = true
			step(2)
			hands.take = true
			seen([14, 31][k] + Ports.LEAVES)
		else:
			hero.stand_at(p.home.at)
			step(12)
			hands.take = true
			step(4)
		truth("%s" % ["she is shut in", "she has just come out of the dark", "the map is open"][k], [road.ports.busy() and not hero.visible, road.ports.busy() and road.ports.out_t >= 0, road.ports.choosing][k])
		game.ending = game.SHUT
		for i in 160:
			seen()
			if game.ending == 0:
				break
		seen(30)
		truth("  and a new run begins in the light, with her in it", game.ending == 0 and hero.visible and not road.ports.busy() and not road.ports.choosing and game.hud.iris > 0.4 and game.frozen == 0 and game.here == 0 and road.ports.all.all(func(q: Ports.Port) -> bool: return q.t < 0))
	# ---- once a new run is on its way the key opens no map any more
	alone()
	var last: Ports.Port = road.ports.all.filter(func(q: Ports.Port) -> bool: return q.home != null)[0]
	_wakes(last, last.home)
	hero.stand_at(last.at)
	step(12)
	var asked_before := road.ports.usable()
	game.ending = game.SHUT
	var opened_late := false
	for i in 160:
		hands.take = i % 3 == 2
		seen()
		opened_late = opened_late or road.ports.choosing
		if game.ending == 0:
			break
	hands.take = false
	seen(30)
	truth("once a new run is on its way the key opens no map any more", asked_before and not opened_late and game.ending == 0 and hero.visible and not road.ports.choosing)
	# ---- dying
	hero.hp = 1.0
	while hero.state != Hero.S.DEAD:
		hero.hurt(200.0, 1.0, hero.pos)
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
	var same: bool = not game.run.by_hand.is_empty() or game.run.which.is_valid_int()          # one that is asked for comes every time
	truth("the key for a new run brings %s district, made in the dark (%s after %s, in the light: %d)" % ["the same" if same else "another", str(game.run.layout.get("id", 0)), str(map), in_light], game.ending == 0 and (game.run.layout.get("id", 0) == map) == same and in_light == 0 and hero.state == Hero.S.MOVE)
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)
