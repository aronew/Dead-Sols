extends "res://tests/road.gd"
## The gold of a district (src/gold.gd, docs/gold.md): who has any, that none of it is ever lost, what it buys, and when all of it is gone.
##   godot --headless --path game --fixed-fps 60 res://tests/gold.tscn -- --map=30 --seed=32
##   ... --part=who,cases                 only these: sums, rooms, lifts, races, front, doors, many, who, cases, falls, train
##   ... --rooms=yard,canal               without a map there is no road, and then there must not be any gold at all

const MOST_SEEN := 116                   ## so many plates one sum may fall into
var part: PackedStringArray = ["sums", "rooms", "lifts", "races", "front", "doors", "many", "who", "cases", "falls", "train"]
var gold: Gold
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
		gold = game.road.gold
		for p in part:
			await call("_" + p)
	else:
		_nothing()
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## She stands there, and nothing else happens: for all that only asks the gold.
func _her(at: Vector2) -> void:
	hero.pos = at
	hero.last = at
	game.ground_y = at.y


func _wipe() -> void:
	gold.pieces.clear()
	gold.purse.empty()


func _worth() -> int:
	return gold.pieces.reduce(func(sum: int, p: Gold.Piece) -> int: return sum + p.worth, 0) as int


## Until all of it lies still.
func _all_down(most := 600) -> int:
	var n := 0
	while n < most and gold.pieces.any(func(p: Gold.Piece) -> bool: return p.t <= 0 or not p.lies):
		gold.tick()
		n += 1
	return n


# ------------------------------------------------------------------ without a road
## Pages and runs without a district are what they were: no gold, no number, no price, no bench.
func _nothing() -> void:
	step(30)
	truth("there is no road here, and so nobody carries gold: %d enemies" % game.mobs.size(), game.road == null and game.mobs.size() > 0 and find_children("*", "Gold", true, false).is_empty() and find_children("*", "Bench", true, false).is_empty())
	for m: Mob in game.mobs.duplicate():
		m.sure = true
		m.take(9999.0, 1.0, 0.1, 0.0, false, false)
	step(60)
	truth("she strikes them down, and nothing breaks", hero.state != Hero.S.DEAD)
	hero.hurt(9999.0, 1.0, hero.pos)
	step(300)
	truth("she falls and begins again with plain weapons", hero.state != Hero.S.DEAD and hero.sword.plus == 0 and hero.gun.plus == 0)


# ------------------------------------------------------------------ how it falls and comes to her
func _sums() -> void:
	var ok := true
	for n in range(1, 401):
		var q := Gold.split(n)
		ok = ok and q.x + q.y * Gold.BUNDLE == n and q.x + q.y <= MOST_SEEN
	truth("every sum from 1 to 400 falls into pieces that add up to it, never more than %d of them" % MOST_SEEN, ok)


## In every room, over every floor there is, 30 gold are lost with her far away. Where does it end up, and does she get all of it once she comes near?
func _rooms() -> void:
	alone()
	for r: Room in level.rooms:
		game.here = r.index
		var spots: Array[Vector2] = []
		for x in range(r.at.x + 2, r.at.x + r.w - 2, 3):
			for y in range(r.at.y, r.at.y + r.h):
				if (level.solid(x, y) or level.one_way(x, y)) and not level.solid(x, y - 1) and not level.solid(x, y - 2) and not level.shut.has(Vector2i(x, y - 1)):
					spots.append(Vector2(x + 0.5, y))
		var lost := 0
		var in_wall := 0
		var hidden := 0
		var out := 0
		var slow := 0
		var next_door := 0
		for at in spots:
			_wipe()
			_her(at + Vector2(9.0, 0))
			gold.burst(at + Vector2(0, -1.0), 30, at.y)
			slow = maxi(slow, _all_down())
			for p in gold.pieces:
				in_wall += int(level.solid(floori(p.pos.x), floori(p.pos.y - 0.12)) and not level.sloped(p.pos))
				hidden += int(level.shut.has(Vector2i(floori(p.pos.x), floori(p.pos.y - 0.12))))
				if not Rect2(r.at, Vector2(r.w, r.h + 1)).grow(1.0).has_point(p.pos):
					next_door += 1
					out += int(level.room_at(p.pos) == r.index or not p.lies or absf(level.floor_below(p.pos.x, p.pos.y - 0.3) - p.pos.y) > 0.1)
			for k in 40:                                           # she comes by where it lies
				if gold.pieces.is_empty():
					break
				_her(gold.pieces[0].pos)
				for j in 90:
					gold.tick()
			lost += 30 - gold.purse.has
		truth("%s: %d places, 30 gold each. Lost %d, in a wall %d, in a hidden room %d, outside %d (%d plates lie next door, on its floor). All of it lies after %d ticks at most" % [r.name, spots.size(), lost, in_wall, hidden, out, next_door, slow],
				lost == 0 and in_wall == 0 and hidden == 0 and out == 0)
		await get_tree().process_frame
	_wipe()


## Gold on a lift goes with it, and gold in its shaft waits at the bottom or comes out.
func _lifts() -> void:
	for l: Lift in game.lifts:
		var x := (l.x0 + l.x1 + 1) * 0.5
		l.put(l.foot)
		_wipe()
		_her(Vector2(x + 30.0, l.top))
		game.here = level.room_at(Vector2(x, l.foot - 1.0))
		gold.burst(Vector2(x, l.foot - 1.0), 5, l.foot)
		_all_down()
		var on := gold.pieces.filter(func(p: Gold.Piece) -> bool: return l.over(p.pos.x) and absf(p.pos.y - l.foot) < 0.05).size()
		while l.y > l.top:                                       # it goes up, empty
			l.last = l.y
			l.y = maxf(l.y - 0.2, l.top)
			l.slab[1] = l.y
			l.slab[3] = l.y
			gold.tick()
		var up := gold.pieces.filter(func(p: Gold.Piece) -> bool: return l.over(p.pos.x) and absf(p.pos.y - l.top) < 0.05).size()
		truth("the lift at column %d of %s: %d plates lay on it, %d have come up %.1f cells with it" % [l.x0, level.rooms[game.here].name, on, up, l.foot - l.top], on == up and on > 0)
		_wipe()                                                  # it stands at the top, and gold goes down the empty shaft
		l.put(l.top)
		_her(Vector2(x - 3.0, l.top))
		var deep := l.foot - l.top
		gold.burst(Vector2(x, l.top + 1.5), 10, l.top)
		var n := 0
		while n < 900 and gold.purse.has < 10 and gold.pieces.any(func(p: Gold.Piece) -> bool: return not p.lies or p.hers):
			gold.tick()
			n += 1
		var beside := gold.pieces.filter(func(p: Gold.Piece) -> bool: return p.on == l or p.pos.y < l.top + 0.1).size()      # they have hopped up onto it from below, or onto the floor beside it
		var down := gold.pieces.size() - beside
		truth("  under it, with her at the top: %d came out to her within %d ticks, %d lie beside her, %d at the bottom, %.1f cells down" % [gold.purse.has, n, beside, down, deep], gold.purse.has + down + beside == 10 and (deep < Gold.DEEP or down == 0))
	_wipe()


## She strikes somebody down and in the same tick runs off as fast as she can, in every way she has.
func _races() -> void:
	game.here = 0
	var from := level.rooms[0].begin() + Vector2(20.0, 0)
	for q: Array in [["runs", Vector2(0.164, 0)], ["slides without an end", Vector2(0.26, 0)], ["falls as fast as anybody falls", Vector2(0, 0.325)], ["is as fast as the first tick of a roll, all the time", Vector2(0.42, 0)]]:
		_wipe()
		_her(from)
		gold.burst(from + Vector2(-1.5, -1.0), 30, from.y)
		var n := 0
		var first := 0
		while gold.purse.has < 30 and n < 900:
			hero.last = hero.pos
			hero.pos += q[1]
			gold.tick()
			first = n + 1 if first == 0 and gold.purse.has > 0 else first
			n += 1
		truth("she %s: the first plate has caught her %d ticks after the blow, all of it after %d" % [q[0], first, n], gold.purse.has == 30 and n < 240)
	_wipe()
	_her(from)
	gold.burst(from + Vector2(-1.5, -1.0), 30, from.y)
	var early := 0
	for k in Gold.READY:
		hero.last = hero.pos
		gold.tick()
		early += int(gold.pieces.any(func(p: Gold.Piece) -> bool: return p.off >= 0))
	truth("she stands still: for the first %d ticks all of it only hops" % Gold.READY, early == 0)
	_wipe()
	_her(level.rooms[0].begin())
	gold.burst(hero.pos + Vector2(1.5, -1.0), 30, hero.pos.y)
	for k in Gold.READY + 40:
		gold.tick()
	_her(hero.pos + Vector2(60, 0))                             # a teleporter
	for k in 200:
		gold.tick()
	truth("a teleporter takes her 60 cells away: %d were on their way and are hers, %d lie there" % [gold.purse.has, _worth()], gold.purse.has > 0 and gold.purse.has + _worth() == 30 and gold.pieces.all(func(p: Gold.Piece) -> bool: return not p.hers))
	_wipe()


class Warns extends Mob:
	func winding_up() -> bool:
		return true
	func strikes() -> bool:
		return true


## While it bursts out of somebody it is in front of his blood. Is it ever in front of her, of somebody who is about to strike, or of a mark on the floor?
func _front() -> void:
	alone()
	_wipe()
	game.here = 0
	var from := level.rooms[0].begin() + Vector2(12.0, 0)
	var q := Warns.new()                                       # one who gives his warning all the time
	q.level = level
	q.game = game
	q.pos = from
	q.last = q.pos
	game.mobs.append(q)
	var most := 0
	var on := [0, 0, 0]
	var long := 0
	for k in 60:                                               # sixty of them, and she runs through each
		_her(from)
		q.pos.x = from.x + [2.6, 4.4, 60.0, 60.0][k % 4]               # close behind him, further off, and nobody
		gold.pieces.clear()
		gold.burst(from + Vector2(1.6, -1.0), 30, from.y)
		for t in 60:
			hero.last = hero.pos
			hero.pos.x += 0.164 if k % 4 < 3 else 0.0
			game.marks.wipe()
			if k % 4 < 2:
				game.marks.runs(q, from + Vector2(-3.0, 0), 9.0, true, 20)
			gold.tick()
			var there := 0
			for p in gold.pieces:
				if p.over and p.t > 0:
					there += 1
					on[0] += int(hero.box().grow(0.12).has_point(p.pos))
					on[1] += int(q.box().grow(0.4).has_point(p.pos))
					on[2] += int(p.pos.y > from.y - 0.4)
			most = maxi(most, there)
			long = maxi(long, t if there else 0)
	truth("sixty times 30 gold burst out of somebody, up to %d plates in front of his blood at once and for %d ticks at most. In front of her %d, of one who is about to strike %d, of the red strip on the floor %d" % ([most, long] + on), on == [0, 0, 0] and long < 40 and most > 12)
	game.marks.wipe()
	game.mobs.clear()
	q.free()
	_wipe()


## She leaves a room and what lay in it.
func _doors() -> void:
	game.here = 0
	var at := level.rooms[0].begin() + Vector2(22.0, 0)
	at.y = level.floor_below(at.x, at.y - 2.0)
	_her(at)
	for far: float in [9.5, 18.0]:
		_wipe()
		var there := Vector2(at.x - far, 0)
		there.y = level.floor_below(there.x, at.y - 3.0)
		gold.burst(there + Vector2(0, -1.0), 20, there.y)
		_all_down()
		var held := gold.purse.has
		var near := 0
		for p in gold.pieces:
			near += p.worth if p.pos.distance_to(hero.pos + Gold.HEART) < Gold.SIGHT else 0
		gold.comes_along(0)
		for k in 200:
			gold.tick()
		truth("she goes out by the door and 20 gold lie %.1f cells behind her: %d of it within %d cells, so many come along, %d stay for her" % [far, held + near, Gold.SIGHT, _worth()], gold.purse.has == held + near and _worth() == 20 - held - near)
	_wipe()


func _cost(n: int) -> float:
	var from := Time.get_ticks_usec()
	for k in n:
		gold.tick()
	return float(Time.get_ticks_usec() - from) / n


func _many() -> void:
	_wipe()
	game.here = 0
	_her(level.rooms[0].begin() + Vector2(200, 0))
	var at := level.rooms[0].begin() + Vector2(4.0, 0)
	for k in 12:
		gold.burst(at + Vector2(k % 4, -1.0), 100, at.y)
	truth("twelve at once with 100 gold each: %d plates (%d are allowed, and 4 more for each who falls after that), worth %d" % [gold.pieces.size(), Gold.MOST, _worth()], _worth() == 1200 and gold.pieces.size() <= Gold.MOST + 12 * 4)
	var air := _cost(20)
	_all_down()
	var lies := _cost(60)
	for p in gold.pieces:
		p.hers = true
	_her(at + Vector2(6, 0))
	var many := gold.pieces.size()
	var flies := _cost(20)
	print("      one tick of the world with %d plates: %.0f microseconds while all of them hop, %.0f while they lie, %.0f while they set off to her (a tick has 16667)" % [many, air, lies, flies])
	for k in 2000:
		gold.tick()
		if gold.pieces.is_empty():
			break
	truth("and she has all 1200", gold.purse.has == 1200)
	_wipe()


# ------------------------------------------------------------------ who has any
func _who() -> void:
	var kinds: Array = Art.FOES + ["drone", "tech", "archer", "wire", "riot", "press"]
	truth("every enemy there is has his sum: %d kinds" % kinds.size(), kinds.all(func(k: String) -> bool: return Gold.WORTH.has(k)))
	game.start()
	var all := {}
	var sum := 0
	var late := Time.get_ticks_msec() + 60000
	while not game.due.is_empty() and Time.get_ticks_msec() < late:      # their drawings are read beside the game, in real time
		hero.safe = 60
		hero.hp = hero.hp_max
		step()
		await get_tree().create_timer(0.002).timeout
	for m: Mob in game.mobs:
		all[m.kind] = m.gold
		sum += m.gold
	truth("all whom the map has placed have what stands beside their name: %s, %d gold in all" % [all, sum], game.due.is_empty() and game.mobs.size() > 10 and game.mobs.all(func(m: Mob) -> bool: return m.gold == Gold.WORTH[m.kind]))
	var one: Mob = game.mobs.filter(func(m: Mob) -> bool: return m.kind in Art.FOES or m.gold > 0)[0]
	var worth := one.gold
	_wipe()
	one.sure = true
	one.take(9999.0, 1.0, 0.1, 0.0, false, false)
	var fell := _worth()
	step(40)
	truth("one of them falls and loses his %d, once: %d" % [worth, fell], fell == worth and _worth() + gold.purse.has == worth)
	alone()
	_wipe()
	var called: Mob = game.make("tech", hero.pos + Vector2(4.0, 0))      # as a rack lets one down, or a clerk calls one
	called.sure = true
	called.take(9999.0, 1.0, 0.1, 0.0, false, false)
	step(40)
	truth("whoever is made in any other way has nothing", called.gold == 0 and _worth() + gold.purse.has == 0)
	alone()


# ------------------------------------------------------------------ what it buys
## She stands before this case, and it is open.
func _before(f: Road.Find) -> bool:
	put(f.room, f.at.x - f.room.at.x, f.at.y - f.room.at.y)
	return until(func() -> bool: return game.road.at_hand == f, 200)


func _takes() -> void:
	hands.take = true
	step(2)


func _mine(f: Road.Find) -> Arm:
	return hero.gun if f.what.is_gun else hero.sword


func _cases() -> void:
	game.start()
	alone()
	var road: Road = game.road
	var open := road.finds.filter(func(f: Road.Find) -> bool: return f.room.data.has("find") and f.at.distance_to(f.room.out(f.room.data.find[0], f.room.data.find[1])) < 6.0)
	var free := road.finds.filter(func(f: Road.Find) -> bool: return not f in open)
	truth("a weapon at the end of a side way costs %d: %d of them" % [Road.PRICE, open.size()], Road.PRICE == 200 and not open.is_empty() and open.all(func(f: Road.Find) -> bool: return f.price == 200))
	truth("a hidden one costs nothing: %d of them" % free.size(), free.all(func(f: Road.Find) -> bool: return f.price == 0))
	truth("nothing that lies there has been worked on", road.finds.all(func(f: Road.Find) -> bool: return f.plus == 0))
	for f: Road.Find in open.filter(func(q: Road.Find) -> bool: return q.other == null):
		await _single(f)
	for f: Road.Find in open.filter(func(q: Road.Find) -> bool: return q.other != null and open.find(q) < open.find(q.other)):
		await _pair(f)
	for f: Road.Find in free:
		if f.hidden:                                           # what lies behind a low hole is reached in tests/lesson.gd
			await _free(f)


func _single(f: Road.Find) -> void:
	var what: String = f.what.name
	var k := int(f.what.is_gun)
	_wipe()
	var old := _mine(f)
	old.plus = 2
	var was := old.name
	gold.purse.has = 199
	var there := _before(f)
	_takes()
	step(20)
	truth("%s: with 199 gold nothing happens but that the words shake" % what, there and gold.purse.has == 199 and _mine(f) == old and hero.coming == [null, null] and f.what.name == what and f.price == 200 and not f.taken and hero.state == Hero.S.MOVE)
	gold.purse.has = 215
	_takes()
	truth("%s: with 215 it is hers, 15 are left, also when the key is pressed twice" % what, f.price == 0 and gold.purse.has == 15)
	_takes()
	truth("%s: her %s lies there with its mark: %s" % [what, was, Arm.named(f.what, f.plus)], f.what.name == was and f.plus == 2 and f.hers and Arm.named(f.what, f.plus).ends_with(" ++"))
	truth("%s: she has it, and it is a plain one" % what, await holds(k, what) and _mine(f).plus == 0 and gold.purse.has == 15)
	step(80)
	_takes()
	truth("%s: she takes hers back for nothing, mark and all" % what, await holds(k, was) and _mine(f).plus == 2 and f.what.name == what and f.plus == 0 and gold.purse.has == 15)
	step(80)
	_takes()
	truth("%s: and changes her mind once more, for nothing" % what, await holds(k, what) and _mine(f).plus == 0 and f.plus == 2 and gold.purse.has == 15)
	step(80)
	hero.take_up(was, true, true, 1)                            # as if she had found another one of that name
	step(2)
	_takes()
	truth("%s: two of one name are two things: the one in the case is %s, the one she had %s" % [what, _mine(f).plus, f.plus], await holds(k, was) and until(func() -> bool: return _mine(f).plus == 2, 60) and f.plus == 1)
	hero.sword.plus = 0
	hero.gun.plus = 0
	await get_tree().process_frame


func _pair(f: Road.Find) -> void:
	_wipe()
	var road: Road = game.road
	var what: String = f.what.name
	var other: String = f.other.what.name
	gold.purse.has = 1000
	_before(f)
	_takes()
	truth("%s and %s stand side by side: she pays for one, 800 are left" % [what, other], await holds(int(f.what.is_gun), what) and gold.purse.has == 800)
	step(60)
	truth("  the other one is shut, and there is nothing more to find in it", f.other.shut > 0 and f.other.taken and f.other.piece[0] == "case" and f.other.up == 0)
	put(f.room, f.other.at.x - f.room.at.x, f.at.y - f.room.at.y)
	var offered := until(func() -> bool: return road.at_hand == f.other, 120)
	for i in 10:
		_takes()
	truth("  and whatever she has in her purse, it stays shut", not offered and gold.purse.has == 800 and f.other.what.name == other)
	await get_tree().process_frame


func _free(f: Road.Find) -> void:
	_wipe()
	var what: String = f.what.name
	for q: Secret in game.secrets:
		if q.room == f.room and q.open == 0:
			q.open = 1
	var there := _before(f)
	_takes()
	truth("%s, hidden in %s: she takes it without any gold" % [what, f.room.name], there and await holds(int(f.what.is_gun), what) and gold.purse.has == 0)


# ------------------------------------------------------------------ all of it is gone
## Until the picture is open again. Returns how much was still to be read when it had closed.
func _begins_again() -> float:
	var left := INF
	for i in 700:
		seen()
		if game.hud.iris < 0.02 and left == INF:
			left = gold.purse.shown
		if left < INF and game.ending == 0 and hero.state != Hero.S.DEAD and game.hud.iris > 0.5:
			break
	return left


func _falls() -> void:
	for key: bool in [false, true]:
		game.start()
		alone()
		seen(60)                                                # the picture opens
		_wipe()
		hero.sword.plus = 2
		hero.gun.plus = 1
		gold.purse.has = 640
		gold.purse.shown = 640.0
		gold.burst(hero.pos + Vector2(1.5, -1.0), 20, hero.pos.y)
		step(Gold.READY + 20)
		var on_way := gold.pieces.filter(func(p: Gold.Piece) -> bool: return p.off >= 0).size()
		if key:
			game.bot = null
			_key(KEY_R, true)
		else:
			hero.hurt(9999.0, 1.0, hero.pos)
		step()
		var out := _worth()
		truth("%s with 660 gold, %d plates of it on their way: %d burst out of her at once" % ["she begins again by the key" if key else "she falls", on_way, out], gold.purse.has == 0 and out == 660 and on_way > 0)
		if key:
			_key(KEY_R, false)
			step()
			game.bot = hands
		var had := gold.pieces.size()
		step(20)
		truth("  nobody picks any of it up", gold.purse.has == 0 and gold.pieces.size() == had)
		var left := _begins_again()
		truth("  the number has run down to %.0f when the picture is shut" % left, left < 1.0)
		truth("  and she begins with nothing: %d gold, %s, %s, every price is there again" % [gold.purse.has, Arm.named(hero.sword, hero.sword.plus), Arm.named(hero.gun, hero.gun.plus)],
				gold.purse.has == 0 and gold.pieces.is_empty() and hero.sword.plus == 0 and hero.gun.plus == 0 and game.road.finds.any(func(f: Road.Find) -> bool: return f.price == 200) and game.road.finds.all(func(f: Road.Find) -> bool: return f.shut < 0 and f.plus == 0))
	gold.purse.has = 199
	truth("199 do not pay for 200, and nothing is taken", not gold.purse.pays(200) and gold.purse.has == 199 and gold.purse.pays(199) and gold.purse.has == 0)


func _train() -> void:
	game.start()
	alone()
	_wipe()
	hero.sword.plus = 1
	hero.gun.plus = 2
	gold.purse.has = 333
	var sword := hero.sword.name
	var gun := hero.gun.name
	var t: Room = level.rooms.filter(func(r: Room) -> bool: return r.role == "train")[0]
	put(t, float(t.data.train[0]) + 4.0, t.left)
	game._picture_to_her()
	gold.burst(hero.pos + Vector2(-3.0, -1.0), 30, hero.pos.y)      # somebody has just fallen on the platform
	var off := until(func() -> bool: return game.train.rides(), 90)
	for i in Train.ON + 200:
		seen()
		if game.run.legs == 1:
			break
	alone()
	step(30)
	truth("the train takes her on: she has her 333 and the 30 that were still in the air: %d" % gold.purse.has, off and game.run.legs == 1 and gold.purse.has == 363 and gold.pieces.is_empty())
	truth("  and her weapons are as they were: %s, %s" % [Arm.named(hero.sword, hero.sword.plus), Arm.named(hero.gun, hero.gun.plus)], hero.sword.name == sword and hero.sword.plus == 1 and hero.gun.name == gun and hero.gun.plus == 2)
	truth("  what lies in the next district is plain, and has its price", game.road.finds.any(func(f: Road.Find) -> bool: return f.price == 200) and game.road.finds.all(func(f: Road.Find) -> bool: return f.plus == 0))
