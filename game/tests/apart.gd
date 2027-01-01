extends "res://tests/areas.gd"
## Do enemies stand inside each other? The test player goes through maps of the city and of every area, and every pair of them that is nearer than CLOSE is counted, step by step.
## And is everybody drawn where he stands, also those who sleep?
##   godot --headless --path game --fixed-fps 60 res://tests/apart.tscn -- --bot=play
##   ... --only_maps=30,221               only these maps
##   ... --passes=3 --part=1/2            and everything else tests/areas.gd knows
##   ... --who                            which kinds, and what they were doing
const CLOSE := 0.7                       ## nearer than this they are one shape
const CITY := 60 * 60 * 5                ## a map of the city is longer than one of an area
const MAPS := [30, 13, 201, 206, 211, 214, 217, 224, 227, 230]

var who := false
var pairs := {}                           ## of each pair that is so near now: for how many steps already
var steps := 0                            ## steps of pairs that are so near, as long as she is there to see them,
var flying := 0                           ## those of them that fly,
var longest := 0                          ## the longest that one pair stayed so,
var long_by := ""
var often := 0                            ## how many times it happened
var with_any := 0                         ## steps in which there was such a pair,
var two := 0                              ## of so many in which two enemies fought her
var turns := 0                            ## steps in which somebody shook: to one side, and back in the next
var stays := Vector2.ZERO                 ## where she was when she last got on,
var stays_since := 0
var mixed := 0                            ## steps in which one that flies hung in one that walks
var moved_off := 0                        ## living ones who stood on a floor and had none under them when the others had made room, or stood in a wall
var fell_off := 0                         ## living ones who were on a floor and went over its edge without a leap
var down_shafts := 0                      ## and those who lie at the bottom of a lift's shaft and live
var hung := {}                            ## of whom the picture hung somewhere else than where he stood: for how many steps
var blows := 0                            ## how often somebody began a blow
var wide := [0, 0, 0, 0, 0, 0]            ## steps of pairs nearer than 0.4, 0.7, 1.0, 1.3, 1.6 and 2.0
var kinds := {}
var moved := {}                           ## the last step of each
var stood := {}                           ## the row in which each of them stood last


func _init() -> void:
	super()
	var args := OS.get_cmdline_user_args()
	who = "--who" in args
	if not Array(args).any(func(a: String) -> bool: return a.begins_with("--only_maps") or a.begins_with("--in=")):
		maps = maps.filter(func(q: Array) -> bool: return int(q[0].id) in MAPS)
	var city: Array = MAPS.filter(func(k: int) -> bool: return k <= 200)
	var passes := 1
	var part := [1, 1]
	for a in args:
		if a.begins_with("--only_maps="):
			city = Array(a.get_slice("=", 1).split(",")).map(func(n: String) -> int: return int(n)).filter(func(k: int) -> bool: return k <= 200)
		elif a.begins_with("--in=") and not "station" in a:
			city = []
		elif a.begins_with("--passes="):
			passes = int(a.get_slice("=", 1))
		elif a.begins_with("--part="):
			part = [int(a.get_slice("=", 1).get_slice("/", 0)), int(a.get_slice("/", 1))]
	for time in passes:
		for k in city.size():
			if (k + time) % int(part[1]) == int(part[0]) - 1:
				maps.append([{"id": city[k], "area": "station"}, time])


func start(on := false, aboard := false) -> void:
	super(on, aboard)
	long = CITY if String(now[0].area) == "station" else LONG


func _spread() -> void:
	if hero.pos.distance_to(stays) > 5.0:
		stays = hero.pos
		stays_since = ticks
	if ticks - stays_since > 60 * 12 and ticks % 120 == 0:       # she does not get on: who holds her up?
		print("%d  she %s at %.1f, %.1f in %s: %s" % [(ticks - since) / 60, Hero.S.keys()[hero.state], hero.pos.x - level.rooms[here].at.x, hero.pos.y - level.rooms[here].at.y, level.rooms[here].name,
			", ".join(PackedStringArray(mobs.filter(func(m: Mob) -> bool: return m.alive() and m.pos.distance_to(hero.pos) < 16.0).map(func(m: Mob) -> String: return "%s %s %.1f, %.1f dir %d aware %s" % [m.kind, m.state, m.pos.x - level.rooms[here].at.x, m.pos.y - level.rooms[here].at.y, m.dir, m.aware()])))])
	var was := {}
	for m in mobs:
		if m.alive() and awake(m) and m.grounded and not m.flies and level.goes_on(m.pos, m.pos.x + 0.01):
			was[m] = m.pos
	super()
	for m: Mob in was:
		if absf(m.pos.x - was[m].x) > 0.0001 and (not level.goes_on(was[m], m.pos.x) or level.inside(m.middle()) or (m.strays(m.pos.x) and not m.strays(was[m].x))):
			moved_off += 1
			print("      FAIL  %s %s is moved off its floor from %.3f to %.3f, in the wall %s, at %.1f, %.1f in %s" % [m.kind, m.state, was[m].x, m.pos.x, level.inside(m.middle()), m.pos.x - level.rooms[here].at.x, m.pos.y - level.rooms[here].at.y, level.rooms[here].name])


func _world_tick() -> void:
	var was := {}
	for m in mobs:
		if m.alive() and m.position.distance_to(m.pos * Art.CELL) > 3.0 * Art.CELL:
			hung[m.get_instance_id()] = hung.get(m.get_instance_id(), 0) + 1
	for m in mobs:
		was[m] = [m.pos, m.grounded, m.winding_up()]
	super()
	var here_: Array = mobs.filter(func(m: Mob) -> bool: return m.alive() and awake(m) and was.has(m))
	var near_her: Array = here_.filter(func(m: Mob) -> bool: return absf(m.pos.x - hero.pos.x) < 13.0 and absf(m.pos.y - hero.pos.y) < 9.0)
	var now_ := {}
	for i in near_her.size():
		for k in range(i + 1, near_her.size()):
			var a: Mob = near_her[i]
			var b: Mob = near_her[k]
			if a.flies != b.flies and a.middle().distance_to(b.middle()) < CLOSE:
				mixed += 1
				var key_ := "in the air: " + " + ".join(PackedStringArray(["%s %s" % [a.kind, a.state], "%s %s" % [b.kind, b.state]] if a.flies else ["%s %s" % [b.kind, b.state], "%s %s" % [a.kind, a.state]]))
				if who:
					kinds[key_] = kinds.get(key_, 0) + 1
			if a.flies != b.flies or absf(a.pos.y - b.pos.y) >= 1.0:
				continue
			for w in wide.size():
				wide[w] += int(absf(a.pos.x - b.pos.x) < [0.4, CLOSE, 1.0, 1.3, 1.6, 2.0][w])
			if absf(a.pos.x - b.pos.x) >= CLOSE:
				continue
			var key := [a.get_instance_id(), b.get_instance_id()]
			key.sort()
			now_[key] = pairs.get(key, 0) + 1
			often += int(now_[key] == 1)
			steps += 1
			flying += int(a.flies)
			if now_[key] > longest:
				longest = now_[key]
				long_by = "%s %s and %s %s in %s" % [a.kind, a.state, b.kind, b.state, level.rooms[here].name]
			if who and now_[key] in [20, 40]:
				var says := func(m: Mob) -> String: return "%s %s/%d at %.1f, %.1f can go %s %s" % [m.kind, m.state, m.st, m.pos.x - level.rooms[here].at.x, m.pos.y - level.rooms[here].at.y, m.call("may_go", -1.0) if m.has_method("may_go") else "", m.call("may_go", 1.0) if m.has_method("may_go") else ""]
				print("      %d steps: %s, %s, she at %.1f, %.1f in %s" % [now_[key], says.call(a), says.call(b), hero.pos.x - level.rooms[here].at.x, hero.pos.y - level.rooms[here].at.y, level.rooms[here].name])
			if who:
				var names := ["%s %s" % [a.kind, a.state], "%s %s" % [b.kind, b.state]]
				names.sort()
				kinds[" + ".join(PackedStringArray(names))] = kinds.get(" + ".join(PackedStringArray(names)), 0) + 1
	pairs = now_
	with_any += int(not now_.is_empty())
	two += int(near_her.filter(func(m: Mob) -> bool: return m.aware()).size() > 1)
	for m: Mob in here_:
		var on: float = m.pos.x - was[m][0].x
		var last_on: float = moved.get(m.get_instance_id(), 0.0)
		turns += int(on * last_on < 0.0 and minf(absf(on), absf(last_on)) > 0.006 and m.held == 0)
		moved[m.get_instance_id()] = on
		blows += int(m.winding_up() and not was[m][2])
		if m.grounded and not m.flies:
			stood[m.get_instance_id()] = m.pos.y
		elif was[m][1] and not m.flies and m.vel.y >= 0.0 and m.vel.y < 0.05 and m.bump.y >= 0.0 and level.floor_below(m.pos.x, m.pos.y) - m.pos.y > 1.5:
			fell_off += 1
			if who:
				print("      over an edge: %s %s at %.1f, %.1f in %s, pushed by %.3f" % [m.kind, m.state, m.pos.x - level.rooms[here].at.x, m.pos.y - level.rooms[here].at.y, level.rooms[here].name, m.bump.x])


func _says(how: String, there: bool, lost := false) -> void:
	super(how, there, lost)
	for l in lifts:
		for m in mobs:
			if m.alive() and not m.flies and m.grounded and l.over(m.pos.x) and absf(m.pos.y - l.foot) < 0.1 and m.home.y < l.foot - 2.0:
				down_shafts += 1
				print("      %s lies at the bottom of a lift in %s" % [m.kind, level.rooms[m.room].name])


func _ends() -> void:
	print("two nearer than %.1f: %d steps of pairs, %d of them in the air, %d times, the longest %d steps (%s)" % [CLOSE, steps, flying, often, longest, long_by])
	print("in %d of the %d steps in which two or more were at her there was such a pair (%.1f %%)" % [with_any, two, 100.0 * with_any / maxi(two, 1)])
	print("nearer than 0.4, 0.7, 1.0, 1.3, 1.6, 2.0: %s" % str(wide))
	print("one that flies in one that walks: %d steps" % mixed)
	print("%d blows begun, %d steps to and fro, %d went over an edge, %d live at the bottom of a shaft, %d moved off their floor by another" % [blows, turns, fell_off, down_shafts, moved_off])
	print("%d were drawn somewhere else than where they stood, the longest for %d steps" % [hung.size(), 0 if hung.is_empty() else hung.values().max()])
	fails = moved_off + down_shafts + hung.size()           # whether the test player finds its way is for tests/areas.gd
	var order := kinds.keys()
	order.sort_custom(func(a: String, b: String) -> bool: return kinds[a] > kinds[b])
	for k: String in order.slice(0, 40):
		print("      %5d  %s" % [kinds[k], k])
	super()
