extends RefCounted
## Swap Seats: which pull of the trigger counts, with whom she changes places, and with whom she never does.

const GUNS := ["smg", "double", "laser"]
const X := 9.0

var t: Node


func run(to: Node) -> void:
	t = to
	_pulls()
	_faces()
	_keeps()
	_shields()
	_thrown()
	_ring()
	_cloth()
	_kinds()
	_places()


## She rolls and pulls the trigger at that tick of the roll. held: for so many ticks. Returns where both stand, and where they stood.
func _shoots(gun: String, m: Mob, at := 5, held := 2, after := 60, watch := Callable()) -> Dictionary:
	var out := {was = Vector2.ZERO, his = m.pos, swap = -1, had = m.hp, she = 0.0, dir = 0.0, his_dir = m.dir}
	t.h.dir = 1.0
	t.pad.x = 1.0
	t.pad.dodge = at >= 0
	for i in after:
		if i == maxi(at, 0):
			t.pad.shoot = true
		t.pad.shoot_held = i >= maxi(at, 0) and i < maxi(at, 0) + held
		if m.kind == "tech" and m.heavy > 100.0:
			t._asleep(m)
		out.was = t.h.pos
		var his := m.pos
		t.step()
		if i == 2:
			t.pad.x = 0.0
		if watch.is_valid():
			watch.call(i)
		if out.swap < 0 and t.h.pos.distance_to(out.was) > 1.3:
			out.swap = i
			out.his = his
			out.she = t.h.pos.distance_to(his)
			out.him = m.pos.distance_to(out.was) if is_instance_valid(m) else INF
			break
	return out


func _dummy(x: float) -> Mob:
	var m: Mob = t.dummy(x)
	m.heavy = 1.0
	return m


func _pulls() -> void:
	for gun: String in GUNS:
		t._with(gun)
		for at: int in [0, 1, 4, 9, 15]:
			t.fresh(X)
			t.with_drinks("swap")
			var m: Mob = t.dummy(X + (6.4 if gun == "double" else 8.0))
			m.heavy = 1.0
			m.meek = true
			var o := _shoots(gun, m, at, 3 if gun != "laser" else 14)
			t.truth("%s, a pull at tick %d of the roll: they change places after %d ticks (%.2f and %.2f from there)" % [gun, at, o.swap - at, o.she, o.get("him", 99.0)],
				o.swap > 0 and o.she < 0.65 and o.him < 0.65 and m.hp < 10000.0 and t.main.drinks.nod("swap") > 0.0)
		for how: String in ["no roll", "held since before it", "without the drink", "far too late"]:
			t.fresh(X)
			t.with_drinks("" if how == "without the drink" else "swap")
			var m: Mob = t.dummy(X + (2.0 if gun == "double" else 5.0) + (0.0 if how == "no roll" else 4.5))
			m.heavy = 1.0
			m.meek = true
			var swapped := false
			var fired := false
			for i in 150:
				t._asleep(m)
				t.pad.dodge = i == 40 and how != "no roll"
				t.pad.x = 1.0 if i == 40 else 0.0
				match how:
					"no roll": t.pad.shoot = i == 42
					"without the drink": t.pad.shoot = i == 45
					"far too late": t.pad.shoot = i == 85
					_: t.pad.shoot = i == 10
				t.pad.shoot_held = (i >= 10 and i < 110) if how == "held since before it" else (gun == "laser" and i > 40 and i < 100)
				var from: Vector2 = t.h.pos
				t.step()
				swapped = swapped or t.h.pos.distance_to(from) > 1.3
				fired = fired or m.hp < 10000.0
			t.pad.shoot_held = false
			t.truth("  %s, %s: a shot, and nobody changes places" % [gun, how], (fired or (gun == "laser" and how == "held since before it")) and not swapped)


## She looks at his back, also with the stick still where it was in the roll. As soon as it is moved she goes where it points.
func _faces() -> void:
	for gun: String in GUNS:
		t._with(gun)
		for moved: bool in [false, true]:
			t.fresh(X)
			t.with_drinks("swap")
			var m := _dummy(X + (6.4 if gun == "double" else 8.0))
			m.meek = true
			var o := _shoots(gun, m, 5, 3 if gun != "laser" else 14, 60, func(_i: int) -> void: t.pad.x = 1.0)
			var there: Vector2 = t.h.pos
			var looks: bool = o.swap > 0 and t.h.dir < 0.0
			for i in 12:
				t.pad.x = 0.0 if moved and i == 6 else 1.0
				t.step()
				looks = looks and (t.h.dir < 0.0 or (moved and i >= 6))
			t.pad.x = 0.0
			if moved:
				for i in 30:
					t.pad.x = 1.0
					t.step()
				t.pad.x = 0.0
				t.truth("%s: and with the stick moved she goes where it points" % gun, looks and t.h.dir > 0.0 and t.h.pos.x > there.x + 0.3)
			else:
				t.truth("%s: she looks at his back" % gun, looks and absf(t.h.pos.x - there.x) < 0.6)


## Who keeps his seat says so: a line in the colour of the drink that breaks off before him, a ring round his feet, and the glass does not nod.
func _keeps() -> void:
	t._with("smg")
	for kind: String in ["marshal", "tech"]:
		t.fresh(X)
		t.with_drinks("swap")
		t.main.lands = -999
		var m: Mob = t.foe(kind, X + 5.0, 17.0)
		m.dir = -1.0
		m.meek = true
		var d: Drink = t.main.drinks.works[0]
		for i in 40:                                             # the glass has nodded once when she drank it
			t.step()
		t.main.fx.clear()
		d.gun = t.h.gun
		d.watch = 3
		d.hit(m, 10.0, t.h.gun)
		var her: Vector2 = t.h.pos
		var line := false
		var ring := false
		for i in 5:
			t.step()
			for b in t.main.fx.bits:
				line = line or (b.kind == "path" and b.tone == d.colour and absf(b.pts[1].x - m.pos.x) > m.half and absf(b.pts[1].x - m.pos.x) < m.half + 0.8)
				ring = ring or (b.kind == "ring" and b.col == d.colour and absf(b.pos.x - m.pos.x) < 0.3)
		var stays: bool = t.h.pos.distance_to(her) < 1.3
		if kind == "marshal":
			t.truth("%s keeps his seat, and one sees it" % kind, stays and line and ring and t.main.drinks.nod("swap") == 0.0)
		else:
			t.truth("  %s does not, and there is no such sign" % kind, not stays and not ring and t.main.drinks.nod("swap") > 0.0)


## His shield stops the shot, and she stands behind it all the same.
func _shields() -> void:
	for gun: String in GUNS:
		t._with(gun)
		for kind: String in ["riot", "runner"]:
			t.fresh(X)
			t.with_drinks("swap")
			t.main.met = {kind: true}
			t.main.lands = -999
			var m: Mob = t.foe(kind, X + 7.6, 17.0)
			m.dir = -1.0
			m.meek = true
			var stopped := false
			var o := _shoots(gun, m, 5, 3 if gun != "laser" else 14)
			stopped = m.hp == o.had
			t.truth("%s, %s with his front to her, the shot %s: she stands behind him (%.2f from there)" % [gun, kind, "is stopped" if stopped else "goes through", o.she], o.swap > 0 and o.she < 0.8 and m.dir < 0.0 and m.pos.x < t.h.pos.x)
			if kind == "riot":
				t.truth("  %s" % ("it has not gone through" if gun != "laser" else "the laser goes through every shield"), stopped == (gun != "laser"))


## The double-barrel throws him up. She comes to stand on the floor under him, ready to cut.
func _thrown() -> void:
	t._with("double")
	t.fresh(X)
	t.with_drinks("swap")
	var m: Mob = t.foe("tech", X + 6.4, 17.0)
	m.hp = 5000.0
	m.dir = -1.0
	m.meek = true
	var o := _shoots("double", m, 5, 3)
	t.truth("one who was thrown up by the shot: she stands on the floor (%.2f over it)" % (17.0 - t.h.pos.y), o.swap > 0 and t.h.grounded and absf(17.0 - t.h.pos.y) < 0.05)


## Who is off balance and can be cut through takes the ring along with him, in the same tick.
func _ring() -> void:
	t._with("double")
	t.fresh(X)
	t.with_drinks("swap")
	var m: Mob = t.foe("riot", X + 5.4, 17.0)
	m.hp_max = 5000.0
	m.hp = 5000.0
	m.dir = -1.0
	m.meek = true
	var o := _shoots("double", m, 5, 3)
	t.truth("he is off balance after the shot: the ring is on him where he stands now", o.swap > 0 and t.h.target == m and (t.main.fx.mark_at as Vector2).distance_to(m.cut_here()) < 0.3)


## Her sash, and whatever he has tied to him, are where the two are in the very tick they change places, and hang on them: not through the floor.
func _cloth() -> void:
	for gun: String in ["smg", "double"]:
		t._with(gun)
		t.fresh(X)
		t.with_drinks("swap")
		var m: Mob = t.foe("archer", X + 4.6, 17.0)
		m.hp_max = 5000.0
		m.hp = 5000.0
		m.meek = true
		var o := _shoots(gun, m)
		var far := 0.0
		var low := 0.0
		for i in 12:
			for one: Array in [[t.h, t.h.sash], [m, m.cloth[0]]]:
				far = maxf(far, (one[1].origin as Vector2).distance_to(one[0].pos))
				for q: Sash.Tail in one[1].tails:
					for p in q.p:
						far = maxf(far, p.distance_to(one[0].pos + Vector2(0, -1.1)) - 1.6)
						low = maxf(low, p.y - 17.0)
			t.step()
		t.truth("%s: sash and ribbons come along (%.2f too far away, %.2f under the floor)" % [gun, far, low], o.swap > 0 and far < 0.5 and low < 0.15)


## Everybody there is, in the middle of his blow, and before he has seen her. What is written here is the whole list.
const ALWAYS := ["tech", "riot", "press", "archer", "wire", "drone", "thug", "ronin", "duelist", "runner", "spare", "after", "ferryman", "cantor", "orb", "porter"]
const NEVER := ["marshal", "rack", "bailiff", "clerk", "keeper"]


func _kinds() -> void:
	for kind: String in ALWAYS + NEVER:
		for how: String in ["stands", "winds up", "strikes"]:
			var gun := "laser" if kind != "drone" else "smg"
			t._with(gun)
			t.fresh(X)
			t.with_drinks("swap")
			t.main.met = {kind: true}
			t.main.rng.seed = 5
			t.main.lands = -999
			var up := kind in ["drone", "orb", "cantor"]
			var m: Mob = t.foe(kind, X + 8.0, 15.4 if up else 17.0)
			var hp := m.hp
			m.hp = 5000.0
			m.dir = -1.0
			var began := false
			if how != "stands":
				if kind == "porter":
					m.go("chase", "idle")
				t.h.pos.x = X + 5.0
				for i in 900:                                    # until he is about to, or in the middle of it
					m.threat = 9.0
					t.h.safe = 9
					t.h.pos = Vector2(X + 5.0, 17.0)
					t.h.vel = Vector2.ZERO
					t.step()
					if kind == "porter" and i == 5:
						m.cooldown = 0
						m.pos.x = X + 6.8
						m.dir = -1.0
						m.begin()
					began = m.winding_up() if how == "winds up" else (m.strikes() and not m.winding_up())
					if began:
						break
				t.h.safe = 0
				t.h.pos = Vector2(maxf(m.pos.x - 6.0, 6.0), 17.0)
				t.h.last = t.h.pos
			t.h.dir = 1.0
			t.h.vel = Vector2.ZERO
			var was_state := m.state
			var d: Drink = t.main.drinks.works[0]
			t.step()
			d.gun = t.h.gun                                      # the shot has hit him
			d.watch = 3
			d.hit(m, 10.0, t.h.gun)
			var her: Vector2 = t.h.pos
			var his := m.pos
			var tag := ""
			var swapped := false
			for i in 12:
				t.step()
				if t.h.pos.distance_to(her) > 1.3:
					swapped = true
					break
			tag = "%s -> %s" % [was_state, m.state]
			var ends: bool = not swapped or (t.h.pos.distance_to(his) < 1.4 and m.pos.distance_to(her) < 1.4 and not m.strikes() and not m.winding_up() and _free(t.h) and _free(m))
			t.truth("%s, he %s: %s" % [kind, how, ("they change places" + ("" if how == "stands" else ", and his blow is forgotten")) if swapped else "she stays where she is"], ends and swapped == (kind in ALWAYS))
			t.h.hp = 100.0
			var lost := 0.0
			for i in 9:
				t.step()
			t.truth("  and in the first moment there nothing hits her", t.h.hp == 100.0)


func _free(b: Body) -> bool:
	var low := 0.7 if range(-1, 2).any(func(i: int) -> bool: return b.level.slants.has(floori(b.pos.x) + i)) else 0.1      # on stairs one of the feet is always in them
	for y: float in [low, b.tall * 0.5, b.tall]:
		for x: float in [-b.half + 0.02, b.half - 0.02]:
			if b.level.inside(b.pos + Vector2(x, -y)):
				return false
	return true


## Whatever would not end well stays a shot.
func _places() -> void:
	t._with("smg")
	var level: Level = t.main.level
	var no := func(what: String, m: Mob) -> void:
		var d: Drink = t.main.drinks.works[0]
		t.truth("not with %s" % what, not d._may(m))
	var yes := func(what: String, m: Mob) -> void:
		var d: Drink = t.main.drinks.works[0]
		t.truth("but with %s" % what, d._may(m))
	t.fresh(X)
	t.with_drinks("swap")
	no.call("somebody more than nine cells away", t.foe("tech", X + 9.3, 17.0))
	yes.call("somebody nearer than that", t.foe("tech", X + 8.7, 17.0))
	var w := Vector2i(12, 16)
	level.stands[w] = true
	level.stands[w + Vector2i(0, -1)] = true
	no.call("somebody she does not see", t.foe("tech", X + 6.0, 17.0))
	level.stands.erase(w)
	level.shut[w] = true                                      # a low hole under a wall: a shot goes through it, but nobody gets to the other side without the slide
	no.call("somebody behind a low hole", t.foe("archer", X + 6.0, 17.0))
	level.shut.erase(w)
	level.stands.erase(w + Vector2i(0, -1))
	for y in [16]:                                            # she lies in a low hole, and he would have to stand there
		level.stands[Vector2i(8, y - 1)] = true
		level.stands[Vector2i(9, y - 1)] = true
		level.stands[Vector2i(7, y - 1)] = true
	no.call("somebody for whom there is no room where she is", t.foe("tech", X + 5.0, 17.0))
	for x in [7, 8, 9]:
		level.stands.erase(Vector2i(x, 15))
	var guard: Mob = t.foe("tech", X + 5.0, 17.0)
	guard.bounds = Vector2(X + 2.0, X + 12.0)
	no.call("somebody who guards a room she is not in", guard)
	guard.bounds = Vector2(X - 4.0, X + 12.0)
	yes.call("one who guards the room she is in", guard)
	var lift := Lift.new(13, 15, 8.0, 17.0)
	t.main.lifts.append(lift)
	no.call("somebody on a lift", t.foe("tech", 14.5, 17.0))
	t.main.lifts.erase(lift)
	yes.call("somebody in the same place without it", t.foe("tech", 14.5, 17.0))
	t.fresh(18.0)                                             # on the boxes in the station, one high and two high
	t.h.pos.y = 13.0
	yes.call("somebody four cells below her", t.foe("tech", 21.0, 17.0))
	t.fresh(X)
	var hung: Mob = t.foe("drone", X + 3.0, 12.4)
	no.call("one that flies more than four cells over the floor", hung)
	hung.pos.y = 13.4
	yes.call("one that flies not quite so high", hung)
	var root: Mob = t.foe("porter", X + 5.0, 17.0)
	for s: String in ["slam", "stuck", "lift", "asleep"]:
		root.state = s
		no.call("a porter with his hands in the floor (%s)" % s, root)
	var held: Mob = t.foe("tech", X + 5.0, 17.0)
	held.held = 5
	no.call("somebody her sword holds just then", held)
	held.held = 0
	held.die(1.0, held.middle(), 0.0)
	no.call("a dead one", held)
	all_over(500)


## Over all of the place, from every floor to every other one: nobody ends in a wall, under the floor or outside.
func all_over(n: int) -> void:
	var level: Level = t.main.level
	var deep := float(level.rooms[0].h)
	var spots: Array[Vector2] = []
	for x in range(1, level.w - 1):
		var y := 0.5
		while y < deep:
			var f := level.floor_below(x + 0.5, y)
			if f >= deep:
				break
			if not level.inside(Vector2(x + 0.5, f - 0.3)) and not level.inside(Vector2(x + 0.5, f - 1.7)):
				spots.append(Vector2(x + 0.5, f))
			y = f + 1.2
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var tried := 0
	var bad := []
	for i in n:
		var a := spots[dice.randi() % spots.size()] + Vector2(dice.randf_range(-0.5, 0.5), 0)
		var near := spots.filter(func(q: Vector2) -> bool: return q.distance_to(a) < 8.5 and q.distance_to(a) > 1.0)
		var b: Vector2 = near[dice.randi() % near.size()]
		var kind: String = ALWAYS[dice.randi() % ALWAYS.size()]
		t.fresh(a.x, a.y)
		var m: Mob = t.foe(kind, b.x, b.y)
		m.news = false
		t.step(2)
		var d: Drink = t.main.drinks.works[0]
		if not is_instance_valid(m) or not _free(t.h) or not _free(m) or not d._may(m):
			continue
		tried += 1
		d._changes(m)
		if not _free(t.h) or not _free(m):
			bad.append([kind, a, b, "at once", t.h.pos, m.pos])
		t.step(50)
		if not _free(t.h) or t.h.pos.y > deep or t.h.pos.y > maxf(a.y, b.y) + 4.1 or (is_instance_valid(m) and m.alive() and (m.pos.y > deep or (not m.flies and not _free(m)))):
			bad.append([kind, a, b, "later", t.h.pos, m.pos])
	t.truth("from floor to floor, %d of %d tries: nobody ends in a wall or under the floor%s" % [tried, n, "" if bad.is_empty() else " " + str(bad.slice(0, 5))], tried > n / 4 and bad.is_empty())
