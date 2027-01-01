extends "res://src/main.gd"
## The test player goes through every map of the areas behind the city, with everybody who waits there, from the spot where she gets out of the train to the next train: does it get there,
## and how long does it take, how often does she fall, and how much gold and how many sols are there? Each map begins as in a real run: after as many trains as it takes to get there, and everybody as strong.
##   godot --headless --path game --fixed-fps 60 res://tests/areas.tscn -- --bot=play --in=oldtown,village
##   ... --only_maps=201,205              only these maps
##   ... --part=2/3                       the second third of them, so that no part takes long
##   ... --passes=3                       every map so many times, each time with others who wait there
##   ... --bot=clumsy                     a middling player. Then a fall is no mistake, it is counted: --bot=play has to get through every map
##   ... --book=res://tests/old.json --light=1      other maps than those of the game, and how much an area behind her counts
const LONG := 60 * 60 * 4                 ## ticks until it has to be at the train
const AGAIN := 4                          ## so often the good player may begin anew on one map

var long := LONG
var maps: Array = []                      ## what is still to be walked: [map, which time]
var now := []                             ## the one she is in
var since := 0                            ## ticks since she got out of the train
var tries := 0
var gold := 0                             ## what the fallen had, in this map,
var suns := 0                             ## the sols they had,
var fell := 0                             ## how many they were,
var life := 0.0                           ## and how much life they have cost her
var had := 0.0
var sums := {}                            ## of every area: [passes, falls, seconds of those that came through, gold of those, how many came through, what life it cost, how often the player lost its way, sols of those that came through, and sols on all the maps]
var spots := {}                           ## where she fell: the room, how often
var spot := ""
var fails := 0
var done := false


## A run in which the areas behind her count for less or more.
class Other extends Run:
	var light := LIGHT

	func far(r: Room) -> int:
		return super(r) + (light - LIGHT) * range(legs).filter(func(i: int) -> bool: return _leads(i) != "station").size()


func _init() -> void:
	var of: PackedStringArray = Run.ROUTE.slice(1)
	var these: PackedStringArray = []
	var passes := 1
	var part := [1, 1]
	for a in OS.get_cmdline_user_args():
		var what := a.get_slice("=", 1)
		match a.get_slice("=", 0):
			"--in": of = what.split(",")
			"--only_maps": these = what.split(",")
			"--passes": passes = int(what)
			"--part": part = [int(what.get_slice("/", 0)), int(what.get_slice("/", 1))]
			"--light":
				var o := Other.new()
				o.light = int(what)
				o.areas = run.areas
				run = o
			"--book": run.areas = Art.read_json(what).maps
	for time in passes:
		for m: Dictionary in run._all_areas():
			if m.area in of and (these.is_empty() or str(int(m.id)) in these):
				maps.append([m, time])
	maps = range(maps.size()).filter(func(i: int) -> bool: return i % int(part[1]) == int(part[0]) - 1).map(func(i: int) -> Array: return maps[i])


func _ready() -> void:
	Engine.max_fps = 0
	run.sets_out(Run.ROUTE)
	run.with_ride = false
	_next()
	super()
	drinks.all = false


## The next map. again: the same one, because she fell.
func _next(again := false) -> void:
	if not again:
		if maps.is_empty():
			_ends()
			return
		now = maps.pop_front()
		tries = 0
	tries += 1
	run.ahead = Run.ROUTE.find(String(now[0].area))
	run.legs = run.ahead
	run.which = str(int(now[0].id))
	seed_ = hash([int(now[0].id), now[1], tries])


func start(on := false, aboard := false) -> void:
	if done:
		return
	if on or aboard:
		_says("at the train", true)
		_next()
	if done:
		return
	super(false, false)
	rng.seed = seed_
	if bot:
		bot.rng.seed = seed_ + 1
	since = ticks
	gold = 0
	suns = 0
	fell = 0
	life = 0.0
	had = hero.hp


func restart() -> void:
	var again := (bot != null and bot.script_name == "play" and tries < AGAIN)
	_says("she fell in %s" % spot, false)
	_next(again)
	super()


func hero_died() -> void:
	spot = "%s in column %.0f" % [level.rooms[here].name, hero.pos.x - level.rooms[here].at.x]
	spots[spot] = spots.get(spot, 0) + 1
	super()


func mob_died(m: Mob) -> void:
	super(m)
	gold += m.gold
	suns += m.sols
	fell += 1


func _physics_process(d: float) -> void:
	if done:
		return
	super(d)
	life += maxf(had - hero.hp, 0.0)
	had = hero.hp
	if ticks - since > long:
		_says("she is still in %s at %.0f, %.0f" % [level.rooms[here].name, hero.pos.x, hero.pos.y], false, true)
		_next()
		if not done:
			super.restart()


## lost: the player does not get on. The good one must not. The middling one sometimes dances before somebody who hangs there and waits for her: that is no fall.
func _says(how: String, there: bool, lost := false) -> void:
	var seconds := (ticks - since) / 60.0
	var names: Array = run.layout.rooms.map(func(r: Dictionary) -> String: return r.get("name", r.get("room", "")))
	var waited := fell + mobs.filter(func(m: Mob) -> bool: return m.alive()).size() + due.size()
	var bad := not there and bot != null and (bot.script_name == "play" and (lost or tries >= AGAIN) or bot.script_name == "run")
	fails += int(bad)
	var s: Array = sums.get_or_add(String(now[0].area), [0, 0, 0.0, 0, 0, 0.0, 0, 0, 0])
	s[0] += 1
	s[1] += int(not there and not lost)
	s[6] += int(lost)
	s[5] += life
	if there:
		s[2] += seconds
		s[3] += gold
		s[4] += 1
		s[7] += suns
	var there_were := suns
	for m: Mob in mobs:
		there_were += m.sols if m.alive() else 0
	for q: Array in due:
		there_were += Sols.WORTH.get(q[1].kind, 0) * (Sols.FURTHER if run.legs > 0 else 1)
	s[8] += there_were
	print("%s  %d %s: %s, %.0f s, %d of %d have fallen, %d gold, %d of %d sols, lost %.0f life, %.0f and %d flasks left" % ["FAIL" if bad else ("ok  " if there else "    "), int(now[0].id), ", ".join(PackedStringArray(names.slice(0, -1))), how, seconds, fell, waited, gold, suns, there_were, life, hero.hp, hero.flasks])


func _ends() -> void:
	done = true
	for a: String in sums:
		var s: Array = sums[a]
		print("%s: %d times, she fell %d times (%.0f %%), %.0f seconds from train to train, %.0f gold, %.0f of %.0f sols, %.0f life lost%s" % [Run.CALLED[a], s[0], s[1], 100.0 * s[1] / s[0], s[2] / maxi(s[4], 1), float(s[3]) / maxi(s[4], 1), float(s[7]) / maxi(s[4], 1), float(s[8]) / s[0], s[5] / s[0], ". It lost its way %d times" % s[6] if s[6] else ""])
	print("she fell in %s" % str(spots))
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)
