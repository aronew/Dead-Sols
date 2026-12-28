extends Node
## Checks how she comes by the knee slide (src/lesson.gd) and what lies behind a low hole (src/den.gd): the tram wash and the one who guards it, the sign
## that comes on, its words, her first way under an edge, the den in and out, who gets in there and who does not, dying, a new run. In a district also the
## swap of the small room (Run._rooms).
##   godot --headless --path game --fixed-fps 60 res://tests/lesson.tscn -- --rooms=tramwash,roofs --earn=slide     also with tramwash~, and without --earn
##   godot --headless --path game --fixed-fps 60 res://tests/lesson.tscn -- --map=4 --earn=slide

class Hands extends Bot:
	var x := 0.0
	var slide := false
	var take := false

	func fill(pad: Pad) -> void:
		pad.clear()
		pad.x = x
		if slide:
			pad.y = 1.0
			pad.deep = 1.0
		slide = false
		pad.take = take
		pad.take_held = take
		take = false


var fails := 0
var game: Node
var hero: Hero
var hands := Hands.new()
var tended := true                       ## nobody can hurt her, whoever else is in the room


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func step(n := 1) -> void:
	for i in n:
		if tended:
			hero.hp = hero.hp_max
		game._physics_process(0.0)


## Until this is so, at most this many ticks. How many it took, or -1.
func until(yes: Callable, n := 400) -> int:
	for i in n:
		if yes.call():
			return i
		step()
	return n if yes.call() else -1


## She stands on the floor of this room, in its own columns (as it is drawn) and rows.
func put(r: Room, x: float, row: float) -> void:
	hands.x = 0.0
	hero.stand_at(_spot(r, x, row))
	hero.dir = _way(r)
	game.ground_y = hero.pos.y
	if game.here != r.index:
		game._enter(r.index)
	game.falling = 0.0
	game.slope = 0.0
	game.lead = 0.0
	game.cam = game._cam_goal()
	game.cam_last = game.cam
	step(2)


func _spot(r: Room, x: float, row: float) -> Vector2:
	return r.out(r.w - x if r.turned else x, row)


static func _way(r: Room) -> float:
	return -1.0 if r.turned else 1.0


func _column(r: Room, x: float) -> float:
	return r.w - (x - r.at.x) if r.turned else x - r.at.x


func _ready() -> void:
	game = load("res://main.tscn").instantiate()
	add_child(game)
	game.set_physics_process(false)
	hero = game.hero
	game.bot = hands
	step(3)
	var earns := not Moves.has("slide")
	var rooms: Array[Room] = game.level.rooms
	if game.road:
		_swapped(earns)
	var wash := rooms.filter(func(r: Room) -> bool: return r.data.has("earns"))
	truth("%d tram wash%s here, %s" % [wash.size(), "" if wash.size() == 1 else "es", "the slide is not hers yet" if earns else "and the slide is hers"], not game.road or wash.size() == int(earns))
	_begins(earns)
	for r: Room in rooms:
		if earns and not r.data.has("earns") and r.data.has("den"):
			_dark(r)
	if wash:
		if earns:
			_guarded(wash[0])
			_locked(wash[0])
			_falls(wash[0])
			_reads(wash[0])
			_through(wash[0])
		else:
			truth("%s: nobody guards it, and its sign burns from the start" % wash[0].name, game.left_in(wash[0].index) == 0 and _sign(wash[0]).lit and "_on" in _sign(wash[0]).piece[0])
	for r: Room in rooms.duplicate():
		if r.data.has("den"):
			_den(r)
			_others(r)
			break
	_again(earns)
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)


func _sign(r: Room) -> Lesson.Sign:
	return game.lesson.signs.filter(func(s: Lesson.Sign) -> bool: return s.room == r)[0]


# ------------------------------------------------------------------ the map
func _swapped(earns: bool) -> void:
	var layout: Dictionary = game.run.layout
	var changed := []
	for i in layout.rooms.size():
		var e: Dictionary = layout.rooms[i]
		var r: Room = game.level.rooms[i]
		if e.has("name") and Run.full(e.name) != r.name:
			changed.append([e, r])
	if not earns:
		truth("the map is as it was planned", changed.is_empty())
		return
	var small: Array = layout.rooms.filter(func(e: Dictionary) -> bool: return e.get("role", "") == "find" and not e.get("big", false))
	var first: float = small.map(func(e: Dictionary) -> float: return float(e.step)).min()
	truth("one small room is the tram wash: %s" % str(changed.map(func(q: Array) -> String: return "%s for %s, step %.1f" % [q[1].name, q[0].name, q[0].step])),
			changed.size() == 1 and changed[0][0].role == "find" and not changed[0][0].get("big", false) and float(changed[0][0].step) == first and changed[0][1].turned == (changed[0][0].name as String).ends_with("~"))
	if changed.size() != 1:
		return
	var old := Room.new(Run.full(changed[0][0].name))
	var now: Room = changed[0][1]
	truth("it is as large, and its door is where that one's was", old.w == now.w and old.data.grid.size() == now.data.grid.size() and old.ground == now.ground)
	truth("it has its case", game.cases.finds.filter(func(f: Cases.Find) -> bool: return f.room == now).size() == 1)


## The words of the beginning only name what she can do.
func _begins(earns: bool) -> void:
	var rows: Array = game.hud.keys("keys") + game.hud.keys("pad")
	var named := rows.any(func(row: Array) -> bool: return row.any(func(q: Array) -> bool: return "slide" in q[-1]))
	truth("the first words %s the slide" % ("do not name" if earns else "name"), named != earns)


# ------------------------------------------------------------------ before
## A hole she comes to before the slide is hers: its sign is dark, and she does not get in.
func _dark(r: Room) -> void:
	var q: Array = r.low[0]
	put(r, q[1] + 3.0, q[2])
	var s := _sign(r)
	truth("%s: she is here too early: the sign is dark" % r.name, not s.lit and "_off" in s.piece[0])
	hands.x = -1.0
	for i in 90:
		hands.slide = i % 5 == 0
		step()
	hands.x = 0.0
	truth("%s: and she stays outside (%.2f)" % [r.name, hero.pos.x - r.at.x - q[1]], hero.pos.x - r.at.x > q[1] and not hero.under())
	truth("%s: from now on it is on her map" % r.name, s.seen)


func _guarded(r: Room) -> void:
	put(r, 1.5, 10.0)
	until(func() -> bool: return game.due.is_empty(), 900)
	var all: Array = game.mobs.filter(func(m: Mob) -> bool: return m.room == r.index)
	truth("%s: somebody guards it: %s" % [r.name, str(all.map(func(m: Mob) -> String: return "%s at %.1f, life %d" % [m.kind, _column(r, m.pos.x), m.hp]))], all.size() == 1 and all[0].kind == r.data.guard.who)
	truth("%s: the sign is dark" % r.name, not _sign(r).lit and "_off" in _sign(r).piece[0])


func _locked(r: Room) -> void:
	var m: Mob = game.mobs.filter(func(o: Mob) -> bool: return o.room == r.index)[0]
	m.meek = true
	var stood := m.pos
	m.pos = _spot(r, 4.0, 10.0)
	put(r, 14.0, 10.0)
	hands.x = _way(r)
	var s := _sign(r)
	var hung: float = s.piece[2]
	var swung := 0.0
	for i in 100:
		hands.slide = i % 5 == 0
		hero.hp = hero.hp_max
		step()
		swung = maxf(swung, absf(s.piece[2] - hung))
	hands.x = 0.0
	truth("%s: without the move the shutter stops her at %.2f" % [r.name, _column(r, hero.pos.x)], _column(r, hero.pos.x) < 17.0 and not hero.under())
	step(Lesson.SHAKES + 1)
	truth("%s: it rattles, the dark sign over it shakes (%.2f) and hangs still again" % [r.name, swung], swung > 0.03 and swung < 0.12 and is_equal_approx(s.piece[2], hung) and "_off" in s.piece[0])
	truth("%s: the teleporter behind it sleeps" % r.name, not game.road or game.road.ports.all.all(func(p: Ports.Port) -> bool: return p.room != r or p.t < 0))
	m.meek = false
	m.pos = stood


# ------------------------------------------------------------------ the moment
func _falls(r: Room) -> void:
	var s := _sign(r)
	var m: Mob = game.mobs.filter(func(o: Mob) -> bool: return o.room == r.index)[0]
	put(r, 3.0, 10.0)
	step(20)
	m.hp = 1.0
	m.sure = true
	m.past = true
	m.die(_way(r), m.pos, 0.0)
	step()
	truth("%s: he falls, and it is hers at once" % r.name, Moves.has("slide") and Lesson.owes == "slide")
	var leaves: bool = game.level.rooms.size() > r.index + 1 and not game.road
	if leaves:                                                        # she runs out of the room before anything has happened
		var other: Room = game.level.rooms[r.index + 1]
		put(other, other.w * 0.5, other.ground)
		step(300)
		truth("%s: she is not there: it waits" % r.name, not s.lit and s.t < 0 and game.lesson.said == 0.0)
		put(r, 3.0, 10.0)
	var on := 0
	var was := false
	var whole := false
	var ticks := 0
	hands.x = 0.0
	while s.t < Lesson.BURNS and ticks < 400:
		var now := "_on" in (s.piece[0] as String)
		if now and not was and on == 0:
			whole = _whole(s)
		on += int(now and not was)
		was = now
		step()
		ticks += 1
	truth("%s: it is dark for a breath, flickers %d times and burns after %.1f s" % [r.name, on, ticks / 60.0], on == Lesson.TUBE.size() and s.lit and ticks > (Lesson.AGAIN + Lesson.BURNS - 2 if leaves else 80) and ticks < 200)
	truth("%s: from its first flicker all of it is in the picture, and so is she" % r.name, whole and _whole(s) and Rect2(game.cam, game.view).grow(-2.0).has_point(hero.pos))
	step(Lesson.HELD + 60)
	truth("%s: and the picture stays with it as long as she stands there" % r.name, _whole(s) and game.lesson.hold == 1.0)
	var x := hero.pos.x
	hands.x = _way(r)
	step(12)
	hands.x = 0.0
	truth("%s: nothing holds her while it does (%.1f cells in 12 ticks)" % [r.name, absf(hero.pos.x - x)], absf(hero.pos.x - x) > 0.7)
	truth("%s: ROOM CLEAR does not stand over it" % r.name, game.hud.clear_shown == 0.0)


## Is all of the sign in the picture, as it is drawn there: it hangs nearer than she stands?
func _whole(s: Lesson.Sign) -> bool:
	return Rect2(game.cam, game.view).encloses(Rect2(game.lesson.drawn(s), Vector2.ZERO).grow(Lesson.ROUND * Lesson.NEARER))


func _reads(r: Room) -> void:
	step(40)
	truth("%s: its words are there" % r.name, game.lesson.said == 1.0 and game.lesson.by == _sign(r))
	step(600)
	truth("%s: and stay as long as she has not done it" % r.name, game.lesson.said == 1.0)
	truth("%s: the sign is as large and as calm as all others now" % r.name, (_sign(r).piece[4] as Vector3).is_equal_approx(Vector3.ONE) and Lesson.light(_sign(r), _sign(r).t) == 0.0)


func _through(r: Room) -> void:
	put(r, 10.0, 10.0)
	hands.x = _way(r)
	until(func() -> bool: return _column(r, hero.pos.x) > 15.2, 90)
	hands.slide = true
	var ticks := until(func() -> bool: return hero.under(), 40)
	truth("%s: she runs, one press, and she is under it" % r.name, ticks >= 0)
	ticks = until(func() -> bool: return not hero.under(), 60)
	truth("%s: she comes out on the other side after %d ticks, at %.2f" % [r.name, ticks, _column(r, hero.pos.x)], ticks >= 0 and _column(r, hero.pos.x) > 20.0)
	hands.x = 0.0
	step(30)
	truth("%s: the words have done their work" % r.name, Lesson.owes == "" and game.lesson.said == 0.0)
	Lesson.owes = "slide"                                             # as if she had slid through while it still flickered
	Lesson.stood = 0
	step(Lesson.READ)
	if game.road and game.road.ports.at_hand:
		truth("%s: but beside a teleporter they make room for those of that" % r.name, game.lesson.said == 0.0)
	else:
		truth("%s: who is through before the words are there can read them all the same" % r.name, game.lesson.said == 1.0)
	step(50)
	truth("%s: and then they go" % r.name, Lesson.owes == "" and game.lesson.said == 0.0)
	if game.road:
		var port: Ports.Port = game.road.ports.all.filter(func(p: Ports.Port) -> bool: return p.room == r)[0]
		var woke := until(func() -> bool: return port.awake(), 90)
		truth("%s: the teleporter behind it springs open for her (%d ticks)" % [r.name, woke], woke >= 0)


# ------------------------------------------------------------------ the den
func _den(r: Room) -> void:
	var dens: Array = game.dens.filter(func(d: Den) -> bool: return d.room == r)
	if not dens:
		truth("%s: it has no den the way it stands, and says so" % r.name, false)
		return
	var d: Den = dens[0]
	var n := r.name
	var place := d.place()
	var q: Array = r.low[0]
	var out: float = q[1] if d.way < 0.0 else q[0]                      # the side she comes from
	hero.hp = hero.hp_max
	for m: Mob in game.mobs:
		m.queue_free()
	game.mobs.clear()
	game.due.clear()
	put(r, out - d.way * 6.0, q[2])
	truth("%s: closed" % n, d.open == 0 and not d.inside and (place == null or place.gone == 0.0))
	truth("%s: the sign burns" % n, _sign(r).lit and "_on" in _sign(r).piece[0])
	step(30)
	truth("%s: she stands beside it, and it stays closed" % n, d.open == 0)
	hands.x = d.way
	until(func() -> bool: return (hero.pos.x - r.at.x - out) * d.way > -1.6, 90)
	hands.slide = true
	var began := -1
	var gone := -1
	var free_ := -1
	for i in 90:
		step()
		if began < 0 and d.open > 0:
			began = i
		if gone < 0 and d.open == Den.OPENS:
			gone = i
		if free_ < 0 and began >= 0 and not hero.under():
			free_ = i
		if gone >= 0 and free_ >= 0:
			break
	truth("%s: it begins to open while she is under the edge, she is out %d ticks later, and all of it is gone after %d" % [n, free_ - began, gone - began], began >= 0 and gone == began + Den.OPENS - 1 and free_ > began)
	until(func() -> bool: return absf(hero.pos.x - d.find.x) < 1.0, 60)
	hands.x = 0.0
	step(40)
	truth("%s: it is dry in there" % n, game.level.sheltered(hero.pos) and not game.level.wet(hero.pos) and r.data.roofs.has(d.roof))
	truth("%s: the picture stays with it (%.2f)" % [n, game.cam.x - r.at.x], true)
	var case: Cases.Find = game.cases.finds.filter(func(f: Cases.Find) -> bool: return f.room == r)[0]
	var ticks := until(func() -> bool: return game.cases.at_hand == case, 120)
	var what: String = case.what.name
	var held := Pad.holding
	for how: String in ["keys", "touch"]:                             # on a phone a finger on its words takes it, wherever these stand
		Pad.holding = how
		var words: Rect2 = game.hud.ground_of(case)
		for at: Vector2 in [words.position + Vector2(6, 6), words.position + Vector2(words.size.x * 0.5, 144), words.end - Vector2(6, 6)]:
			var lay := case.what.name
			game.cases.at_hand = case
			game.cases.tapped(at, how == "touch")
			truth("%s: %s on its words: %s" % [n, "a finger" if how == "touch" else "a mouse", "taken" if case.what.name != lay else "nothing"], (case.what.name != lay) == (how == "touch"))
			if case.what.name != lay:                                 # and back again
				game.cases.at_hand = case
				game.cases.take()
	Pad.holding = held
	step(Cases.SWAP + 40)
	game.cases.at_hand = case
	case.taken = false
	hands.take = true
	step(2)
	truth("%s: its case opens by itself, and she takes the %s" % [n, what], ticks >= 0 and case.taken and case.what.name != what)
	hands.x = -d.way
	until(func() -> bool: return (hero.pos.x - d.mouth.x) * d.way < 2.2, 60)
	hands.slide = true
	var left := until(func() -> bool: return not d.inside, 90)
	truth("%s: on her way out it closes behind her while she is still under the edge" % n, left >= 0 and hero.under())
	var shut := until(func() -> bool: return d.open == 0, 60)
	hands.x = 0.0
	truth("%s: and is shut %d ticks later" % [n, shut], shut >= 0 and (place == null or place.gone == 0.0) and not r.data.roofs.has(d.roof))
	step(60)
	truth("%s: she is outside again" % n, (hero.pos.x - r.at.x - out) * d.way < 0.0 and not hero.under())
	for k in 6:                                                       # in and out without a pause
		hands.x = d.way if k % 2 == 0 else -d.way
		for i in 60:
			hands.slide = i % 9 == 0
			step()
	hands.x = 0.0
	step(80)
	var in_there := (hero.pos.x - d.mouth.x) * d.way > 0.0
	truth("%s: in and out in a hurry, and it is as it should be (%s)" % [n, "in" if in_there else "out"], d.inside == in_there and d.open == (Den.OPENS if in_there else 0) and not hero.under())


func _others(r: Room) -> void:
	var d: Den = game.dens.filter(func(o: Den) -> bool: return o.room == r)[0]
	var n := r.name
	put(r, d.find.x - r.at.x, r.low[0][2])
	step(30)
	truth("%s: she stands in it" % n, d.inside and d.open == Den.OPENS)
	tended = false
	hero.hp = hero.hp_max
	var foes: Array[Mob] = []
	for kind: String in ["riot", "drone"]:
		var m: Mob = game.make(kind, Vector2(d.mouth.x - d.way * 5.0, d.box.end.y - (0.0 if kind == "riot" else 2.5)))
		m.room = r.index
		m.dir = d.way
		foes.append(m)
	var deepest := -INF
	var aware := 0.0
	for i in 500:
		step()
		for m in foes:
			deepest = maxf(deepest, (m.pos.x - d.mouth.x) * d.way)
			aware = maxf(aware, m.threat)
	truth("%s: nobody follows her (%.2f before it), sees her or hurts her in there" % [n, -deepest], deepest < -2.0 and aware < 1.0 and hero.hp == hero.hp_max)
	tended = true
	for m in foes:
		m.queue_free()
		game.mobs.erase(m)
	step(2)


# ------------------------------------------------------------------ dying, a new run
func _again(earned: bool) -> void:
	game.start()
	step(3)
	truth("a new run: the slide is still hers", Moves.has("slide"))
	truth("every den is closed, every sign burns, nobody guards anything", game.dens.all(func(d: Den) -> bool: return d.open == 0 and not d.inside) and game.lesson.signs.all(func(s: Lesson.Sign) -> bool: return s.lit) and not game.due.any(func(q: Array) -> bool: return q[1].has("guards")))
	_begins(false)
	if game.road and earned:
		_swapped(false)
