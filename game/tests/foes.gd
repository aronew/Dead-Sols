extends "res://tests/feel.gd"
## What the enemies share: a blow that travels with the body, marks on the floor, a beam, one striker at a time, kinds without drawings, and who
## waits where in the places of the districts.
##   godot --headless --path game --fixed-fps 60 res://tests/foes.tscn -- --rooms=harbour

const RUN := Rect2(-0.6, -0.95, 1.9, 0.95)


## Walks nowhere by himself. Told to, he runs into her.
class Ram extends Walker:
	var out := ""
	var long := 0
	var fast := 0.24

	func _init() -> void:
		kind = "runner"
		half = 0.85
		tall = 1.4

	func act() -> void:
		if state == "ram":
			out = carried(RUN, fast, long, 14.0)
			if out:
				go("stand")

	func danger() -> Array:
		return [0, ahead(RUN)] if state == "ram" else super()


## After every part a picture goes by: only then are those who were taken out of the game really gone.
func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["harbour"]
	main.only = PackedStringArray(["none"])
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	var one := ""                                           # --kind=orb: only that one
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--kind="):
			one = a.get_slice("=", 1)
	if one in ["", "all"]:
		_carried()
		_marks()
		_straight()
		_turns()
		_names()
	if one in ["", "spots"]:
		_spots()
		_stays()
		await get_tree().process_frame
	if one in ["", "orb"]:
		_orb()
		await get_tree().process_frame
	if one in ["", "spare"]:
		_spare()
		await get_tree().process_frame
	if one in ["", "runner"]:
		_runner()
		await get_tree().process_frame
	if one in ["", "first"]:
		_first()
		await get_tree().process_frame
	if one in ["", "thug"]:
		_thug()
		await get_tree().process_frame
	if one in ["", "after"]:
		_after()
		await get_tree().process_frame
	if one in ["", "bailiff"]:
		_bailiff()
		await get_tree().process_frame
	if one in ["", "cantor"]:
		_cantor()
		await get_tree().process_frame
	if one in ["", "ronin"]:
		_ronin()
		await get_tree().process_frame
		_ronin_steps()
		await get_tree().process_frame
	if one in ["", "duelist"]:
		_duelist()
		await get_tree().process_frame
	if one in ["", "rack"]:
		_rack()
		await get_tree().process_frame
	if one in ["", "marshal"]:
		_marshal()
		await get_tree().process_frame
	if one in ["", "clerk"]:
		_clerk()
		await get_tree().process_frame
	if one in ["", "clerk", "clerk_group"]:
		_clerk_group()
		await get_tree().process_frame
	if one in ["", "porter"]:
		_porter()
		await get_tree().process_frame
	if one in ["", "widow"]:
		_widow()
		await get_tree().process_frame
	if one in ["", "ferryman"]:
		_ferryman()
		await get_tree().process_frame
	if one in ["", "keeper"]:
		_keeper()
	print("all good" if fails == 0 else "%d FAILED" % fails)
	get_tree().quit(1 if fails else 0)


func _ram(x: float, y: float, way: float, ticks: int, fast := 0.24) -> Ram:
	var m := Ram.new()
	m.game = main
	m.level = main.level
	m.hero = h
	m.pos = Vector2(x, y)
	m.last = m.pos
	m.dir = way
	m.long = ticks
	m.fast = fast
	main.mobs.append(m)
	main.actors.add_child(m)
	m.go("stand", "idle")
	step(2)
	m.go("ram")
	return m


## Runs until it stops. Returns [how far it came, what it says, how often she was hurt].
func _go(m: Ram, watch := Vector2.ZERO) -> Array:
	var from := m.pos.x
	var hits := 0
	var hp := h.hp
	for i in 200:
		h.safe = 0
		if watch != Vector2.ZERO:                          # she hangs over it, where it cannot reach her, or it would be asleep
			h.pos = m.pos + watch
			h.vel = Vector2.ZERO
		step()
		if h.hp < hp:
			hits += 1
			hp = h.hp
		if m.out:
			break
	return [absf(m.pos.x - from), m.out, hits]


func _carried() -> void:
	fresh(12.0, 27.0)
	var r := _go(_ram(5.0, 27.0, 1.0, 40))
	truth("a run of 40 ticks: %.2f cells, \"%s\", it hits her %d time" % r, absf(r[0] - 9.6) < 0.01 and r[1] == "over" and r[2] == 1)
	fresh(12.0, 27.0)
	r = _go(_ram(5.0, 27.0, 1.0, 8, 1.6))
	truth("nobody is passed by between two ticks at 1.6 a tick (%d)" % r[2], r[2] == 1)
	var ends := {"wall": [69.0, 34.0, 69.99 - 0.85, 1.0], "wall the other way": [76.0, 34.0, 74.01 + 0.85, -1.0], "ramp up": [30.0, 28.0, 0.0, 1.0], "ramp down": [20.0, 27.0, 0.0, 1.0],
		"edge": [40.0, 20.0, 0.0, -1.0], "shaft of a lift": [68.5, 34.0, 65.0 + 0.85, -1.0], "steep ramp": [42.0, 11.0, 0.0, 1.0]}
	for n: String in ends:
		var e: Array = ends[n]
		fresh(e[0], e[1])
		var m := _ram(e[0], e[1], e[3], 70)
		var free := m.clear_run(e[3], 0.24 * 70)
		var why := m.stopped
		r = _go(m, Vector2(0.0, -4.0))
		var feet: float = main.level.floor_below(m.pos.x, m.pos.y - 0.4)
		truth("%-20s it could go %5.2f cells and goes %5.2f, \"%s\", and stands on the floor at %.2f, %.2f" % [n, free, r[0], r[1], m.pos.x, m.pos.y],
			absf(free - r[0]) < 0.03 and (why if why else "over") == r[1] and absf(feet - m.pos.y) < 0.05 and m.grounded and (e[2] == 0.0 or absf(m.pos.x - e[2]) < 0.03))


func _marks() -> void:
	fresh(12.0, 27.0)
	var m := _ram(20.0, 27.0, 1.0, 1)
	m.pos = Vector2(20.0, 27.0)
	m.out = ""
	m.go("stand")
	var far := m.clear_run(1.0, 20.0)
	var l: PackedVector2Array = main.marks.line(m.pos, far)
	var off := 0.0
	for p in l:
		off = maxf(off, absf(main.level.floor_below(p.x, p.y - 0.3) - p.y))
	truth("a strip of %.1f cells goes down one ramp and up the next, never further than %.3f from the floor" % [far, off], off < 0.02 and absf(absf(l[-1].x - 20.0) - far) < 0.01 and l.size() > 20)
	main.lands = main.beat - 999
	main.marks.runs(m, m.pos, 5.0, true, 30)
	truth("a mark counts for whose turn it is", main.lands == main.beat + 30 and main.lands_by == m)
	main.marks.falls(m, Vector2(24.0, 27.0), 0.6, 1.0, 10)
	truth("there are two", main.marks.laid.size() == 2)
	step()
	truth("and in the next tick nobody has asked for one", main.marks.laid.is_empty())
	l = main.marks.line(Vector2(26.5, 20.0), -9.0)
	truth("where the floor ends the mark ends (%.2f)" % l[-1].x, l[-1].x >= 25.0 and l[-1].x < 26.5)


func _straight() -> void:
	var to: Vector2 = main.level.first_solid(Vector2(12.0, 22.0), Vector2(0.0, 1.0))
	check("a line straight down ends on the floor", to.y, 27.0, 0.06)
	to = main.level.first_solid(Vector2(12.0, 22.0), Vector2(0.0, -1.0), 9.0)
	check("one that meets nothing ends where it is told to", to.y, 13.0, 0.01)
	var b := Beam.new()
	truth("a beam is pale outside and white inside, if nobody says otherwise", b.rim == Fx.PALE and b.heart == Fx.FOAM)
	b.free()


func _turns() -> void:
	fresh(12.5, 27.0)
	var them: Array[Mob] = []
	for q: Array in [["tech", 17.0], ["riot", 7.5], ["tech", 20.0], ["drone", 9.0]]:
		var m := foe(q[0], q[1], 27.0 if q[0] != "drone" else 23.5)
		m.threat = 9.0
		m.hp = 1e6
		m.hp_max = 1e6
		them.append(m)
	var both := 0
	var early := 0
	var blows := 0
	var by := {}
	var was := {}
	var end := -999
	var last: Mob = null
	for i in 1800:
		h.safe = 9
		h.pos.x = 12.5
		step()
		var now := them.filter(func(m: Mob) -> bool: return m.winding_up())
		both += int(now.size() > 1)
		for m in them:
			m.threat = 9.0
			if m.strikes():
				if not was.get(m, false):
					blows += 1
					by[m] = by.get(m, 0) + 1
					early += int(last != null and last != m and main.beat + m.quick - end < main.APART)
				end = main.beat
				last = m
			was[m] = m.strikes()
	truth("four of them in half a minute: %d blows, by %s" % [blows, them.map(func(m: Mob) -> String: return "%s %d" % [m.kind, by.get(m, 0)])], blows > 24 and by.size() == 4)
	truth("never two warnings at once (%d), and she can always roll again in between (%d)" % [both, early], both == 0 and early == 0)


func _names() -> void:
	for kind: String in Art.FOES:
		fresh(12.5, 27.0)
		var m := foe(kind, 17.0, 27.0 if not kind in Run.AIR else 23.0)
		m.threat = 9.0
		step(240)
		var there := ResourceLoader.exists("res://art/%s/%s.json" % [kind, kind])
		m.sprite.play("no such clip")
		step(3)
		m.sure = true
		m.take(9999.0, 1.0, 0.2, 0.0, false, true)
		truth("%-7s %s, comes, and goes" % [kind, "with its drawings" if there else "as a box, without drawings"], m.dead and Art.sets.has(kind))
		step(30)


## Whoever has a place of his own ("stay") paces only near it while she is on her way, however long she takes.
func _stays() -> void:
	fresh(12.5, 27.0)
	h.pos = Vector2(26.0, 27.0)
	main.calm = false
	for far: float in [3.0, INF]:
		var m := foe("rack", 12.0, 27.0) as Walker
		m.roams = far
		m.dir = 1.0
		var most := [0.0, 0.0]
		for i in 1500:
			h.pos = Vector2(26.0, 20.0)
			h.vel = Vector2.ZERO
			m.threat = 0.0
			step()
			most = [minf(most[0], m.pos.x - 12.0), maxf(most[1], m.pos.x - 12.0)]
		truth("told to stay within %.0f she paces from %.1f to %.1f" % [far, most[0], most[1]], (most[0] > -3.3 and most[1] < 3.3 and most[1] > 2.0 and most[0] < -2.0) if far < INF else most[1] > 4.0 or most[0] < -4.0)
		main.mobs.erase(m)
		m.queue_free()
	for flip: String in ["", "~"]:
		var q := Run.new()
		q.begin(1)
		var who: Array = q.foes(Room.new("oldtown_01" + flip), 0).filter(func(e: Dictionary) -> bool: return e.kind == "rack")
		truth("oldtown%s  the Rackmother is told to stay: %s" % [flip, who[0].get("stay", "no") if who else "nobody"], who.size() == 1 and who[0].has("stay"))


## The first of a new kind she meets has nobody near it, whichever way the room stands, and later one comes in company. Only a Cantor that comes
## first has somebody with it, one: whom else should it sing? And a Clerk is never alone: he has one with him who strikes, and there is one of him.
## And the Porter sleeps on through a fight in front of his house: two she has met before.
func _spots() -> void:
	for q: Array in [["towers", "orb"], ["oldtown", "spare"], ["harbour", "runner"], ["oldtown", "thug"], ["harbour", "after"], ["towers", "bailiff"], ["harbour", "cantor"], ["oldtown", "ronin"], ["towers", "duelist"], ["oldtown", "rack"], ["harbour", "marshal"], ["towers", "clerk"], ["village", "porter"], ["village", "widow"], ["village", "ferryman"], ["village", "keeper"]]:
		var both := 0
		for flip: String in ["", "~"]:
			var r := Room.new(q[0] + "_01" + flip)
			var first: Dictionary = {}
			var pair := true
			for e: Dictionary in r.data.spots:
				if q[1] in e.who and (first.is_empty() or (pair and e.has("alone"))):
					first = e
					pair = not e.has("alone")
			var led: bool = r.data.spots.any(func(e: Dictionary) -> bool: return e.has("guest") and absf(float(e.x) - first.x) < 8.0 and absf(float(e.y) - first.y) < first.get("rows", 7.0))
			pair = pair or led
			var alone := 99.0
			var many := 0
			var with := 99
			var in_air := 0
			var company := [99, 0]
			var names := {}
			for s in 40:
				var run := Run.new()
				run.begin(s)
				var all := run.foes(r, s % 3 * 3)
				many = maxi(many, all.size())
				var near := 0
				for e: Dictionary in all:
					names[e.kind] = names.get(e.kind, 0) + 1
					in_air += int(not e.kind in Run.AIR and absf(_floor(r, e.x, e.y) - float(e.y)) > 0.05)
					if (e.x != first.x or e.y != first.y) and absf(float(e.y) - first.y) < first.get("rows", 7.0) and not (pair and q[1] == "cantor" and e.y < first.y - 1.0):      # the Cantor hangs under the ceiling: whoever stands higher has a floor between
						var far := Vector2(float(e.x) - first.x, (float(e.y) - first.y) * 2.0).length()
						alone = minf(alone, far)
						near += int(far < 12.0 or (q[1] == "clerk" and absf(float(e.x) - first.x) < 8.0))      # an Orb hangs over him
				company = [mini(company[0], near), maxi(company[1], near)]
				with = mini(with, all.filter(func(e: Dictionary) -> bool: return e.kind == q[1]).size())
			both += with
			var how := "the first one with %s beside it" % [company] if pair else "the first one alone for %.0f cells" % alone
			truth("%-8s%1s  %-6s at least %d in the room, %s; up to %d in all, nobody in the air (%d): %s" % [q[0], flip, q[1], with, how, many, in_air, names],
				with >= 1 and in_air == 0 and (alone >= 12.0 if not pair else (q[1] in ["cantor", "clerk"] and company == [1, 1]) or (q[1] == "porter" and company == [2, 2])))
		truth("%-8s   %-6s %d of them, both ways together" % [q[0], q[1], both], both >= (3 if not q[1] in ["rack", "marshal", "clerk", "runner", "ronin", "porter", "keeper"] else 2))      # of the big ones one a room is enough, the Runner wants a long roof to himself, and the Ronin gives way to nobody: one stage each way


func _floor(r: Room, x: float, y: float) -> float:
	var l := Level.new()
	l.add(r)
	return l.floor_below(x + 0.5, y - 0.3)


# ------------------------------------------------------------------ Prism Orb
## A player who sees the line stand still and does something about it after so many ticks. Every second time it hangs on her other side.
func _orb_aims(s: int, sword := "") -> Orb:
	main.rng.seed = s
	var side := 1.0 if s % 2 == 0 else -1.0
	fresh(12.5, 27.0)
	if sword:
		h.take_up(sword, true, true)
	h.dir = side
	var o: Orb = foe("orb", 12.5 + 6.0 * side, 22.5)
	for i in 400:
		h.safe = 0
		o.threat = 9.0
		if o.state == "aim":
			break
		step()
	return o


## Returns [life lost, was it a perfect roll, ticks of the thin line, of the thick one, how far the thick one moved].
func _orb_blow(o: Orb, how: String, after: int) -> Array:
	var hp := h.hp
	var perfect := false
	var thin := 0
	var thick := 0
	var line := Vector2.ZERO
	var moved := 0.0
	var away := signf(h.pos.x - o.pos.x)
	while o.state in ["aim", "lock", "fire"]:
		pad.x = 0.0
		if o.state == "aim":
			thin += 1
		else:
			if o.state == "lock":
				thick += 1
				line = o.foot if thick == 1 else line
				moved = maxf(moved, o.foot.distance_to(line))
			if how != "" and thick > after:
				pad.x = away if "from" in how else -away
				pad.dodge = "roll" in how and thick == after + 1 and o.state == "lock"
		step()
		perfect = perfect or h.edge > 0
	pad.clear()
	return [hp - h.hp, perfect, thin, thick, moved]


func _orb() -> void:
	print("\n-- Prism Orb")
	var r := _orb_blow(_orb_aims(1), "", 0)
	truth("the thin line follows her for %d ticks, the thick one stands for %d and never moves (%.3f)" % [r[2], r[3], r[4]], absi(r[2] - Orb.AIM) <= 1 and absi(r[3] - Orb.LOCK) <= 1 and r[4] == 0.0)
	check("standing still costs her", r[0], 12.0, 0.1, "life")
	for q: Array in [["walks to it", 15, true], ["walks from it", 15, true], ["rolls to it", 15, true], ["rolls from it", 15, true], ["rolls to it", 34, true], ["rolls from it", 34, true],
			["walks from it", 28, false], ["walks to it", 28, false], ["rolls from it", 46, false]]:
		var hurt := 0
		var edge := 0
		for s in 4:
			r = _orb_blow(_orb_aims(s), q[0], q[1])
			hurt += int(r[0] > 0.0)
			edge += int(r[1])
		truth("she %-13s after %2d ticks: hit %d times out of 4, %d perfect rolls" % [q[0], q[1], hurt, edge], (hurt == 0 if q[2] else hurt == 4) and (q[1] != 34 or edge == 4))
	for sword: String in Arm.SWORDS:
		var cut := 0
		var hurt := 0
		var first := 0
		for s in 4:
			var o := _orb_aims(s, sword)
			hurt += int(_orb_blow(o, ["walks to it", "walks from it"][s / 2], 15)[0] > 0.0)
			for i in Orb.COOL:
				if not is_instance_valid(o) or not o.alive() or o.hp < o.hp_max:
					cut += 1
					first = maxi(first, i)
					break
				var d := o.pos.x - h.pos.x
				pad.x = signf(d) if absf(d) > 1.7 or signf(d) != h.dir else 0.0
				pad.attack = i > 6 and absf(d) < 2.6 and i % 8 == 0
				pad.attack_held = pad.attack
				step()
			pad.clear()
		truth("%-7s reaches it %d times out of 4 while it is burnt out, at the latest after %d ticks" % [sword, cut, first], cut == 4 and hurt == 0)
	for when: String in ["aim", "lock"]:
		var o := _orb_aims(2)
		while o.state != when or o.st < 5:
			step()
		o.take(9.0, 1.0, 0.1, 0.0, false, false)
		step(2)
		var state := o.state
		var hp := h.hp
		step(40)
		truth("any blow in \"%s\" puts it off its line: %s, and no beam comes" % [when, state], state == "stagger" and h.hp == hp and not o.beam.on())
	var one := _orb_aims(0)
	var two: Orb = foe("orb", 6.5, 22.5)
	var near := 99.0
	var both := 0
	for i in 1500:
		h.safe = 9
		one.threat = 9.0
		two.threat = 9.0
		h.pos.x = 12.5
		step()
		both += int(one.winding_up() and two.winding_up())
		near = minf(near, one.pos.distance_to(two.pos)) if i > 120 else near
	truth("two of them take turns (%d ticks together) and keep apart (%.1f cells)" % [both, near], both == 0 and near > 1.0)


# ------------------------------------------------------------------ Sparehand
## She does one thing against its leap, counted from the first finger that moves, and then no more. Returns what came of it: what she lost, and
## when it lay on its back, was gone, was down on its knuckles and spread its fingers again (-1: never).
func _leapt_at(gap: float, she: Callable, long := 400) -> Dictionary:
	fresh(12.5, 27.0)
	main.rng.seed = 3
	main.lands = -999
	h.dir = 1.0
	var m := foe("spare", 12.5 + gap, 27.0)
	m.dir = -1.0
	m.threat = 9.0
	m.go("chase", "idle")
	for i in 60:
		step()
		if m.state == "spread":
			break
	var out := {lost = 0.0, back = -1, up = -1, dead = -1, land = -1, again = -1, mark = 0, moved = 0.0, gap = 0.0}
	var hp := h.hp
	var t := 0
	for i in long:
		if main.frozen <= 0:
			t += 1
			she.call(t, m)
		var goal: Vector2 = m.goal
		var was: String = m.state
		step()
		if h.state != Hero.S.DEAD:
			out.lost = maxf(out.lost, hp - h.hp)
		if m.dead:
			out.dead = t
			break
		if m.winding_up() and was == m.state and main.frozen <= 0:
			out.moved = maxf(out.moved, goal.distance_to(m.goal))
			if not main.marks.laid.is_empty():
				out.mark += 1
		if m.state == "land" and out.land < 0:
			out.land = t
			out.gap = absf(m.pos.x - m.goal.x)
		if m.state == "stagger" and not m.thrown and out.back < 0:
			out.back = t
		if out.back > 0 and out.up < 0 and m.state != "stagger":
			out.up = t
		if out.land + out.back > 0 and m.state == "spread":
			out.again = t
			break
	pad.clear()
	return out


func _spare() -> void:
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for gap: float in [2.0, 3.2, 4.3, 5.5, 6.4]:
		var o := _leapt_at(gap, still)
		truth("spare %.1f  whoever stands still is hit once (%.0f), down after %d, %.2f from its shadow, which lay there for %d ticks and moved %.2f" % [gap, o.lost, o.land, o.gap, o.mark, o.moved],
			o.lost == 10.0 and o.land == Sparehand.SPREAD + Sparehand.LEAP and o.gap < 0.1 and o.mark >= 62 and o.moved == 0.0)
		o = _leapt_at(gap, func(t: int, m: Mob) -> void:
			if t >= 15 and m.winding_up() or m.state == "stagger":
				pad.x = signf(m.pos.x - h.pos.x) if absf(m.pos.x - h.pos.x) > 3.2 else 0.0
				if pad.x == 0.0 and (t - 15) % 6 == 0:
					pad.attack = true)
		truth("spare %.1f  struck at after 15 ticks: nothing lost (%.0f), and gone after %d" % [gap, o.lost, o.dead], o.lost == 0.0 and o.dead > 0 and o.dead < 90)
		for at: int in [41, 46, 50]:
			o = _leapt_at(gap, func(t: int, _m: Mob) -> void: pad.attack = t == at)
			truth("spare %.1f  one cut into the air, pressed at %d: nothing lost (%.0f), on its back at %d for %d ticks" % [gap, at, o.lost, o.back, o.up - o.back], o.lost == 0.0 and o.back > 0 and absi(o.up - o.back - Sparehand.ON_BACK) <= 1)
		o = _leapt_at(gap, func(t: int, _m: Mob) -> void: pad.x = -1.0 if t >= 15 and t < 40 else 0.0)
		truth("spare %.1f  away from the shadow after 15 ticks: nothing lost (%.0f)" % [gap, o.lost], o.lost == 0.0 and o.land > 0)
		for at: int in [15, 32, 51]:
			o = _leapt_at(gap, func(t: int, _m: Mob) -> void:
				pad.dodge = t == at
				pad.x = 1.0 if t >= at and t < at + 4 else 0.0)
			truth("spare %.1f  rolled under it at %d: nothing lost (%.0f)" % [gap, at, o.lost], o.lost == 0.0)
	var late := _leapt_at(3.2, func(t: int, _m: Mob) -> void: pad.attack = t == 54)
	truth("spare      a cut pressed at 54 comes too late (%.0f)" % late.lost, late.lost == 10.0)
	late = _leapt_at(2.0, func(t: int, _m: Mob) -> void: pad.x = -1.0 if t >= 55 else 0.0)
	truth("spare      running at 55 as well (%.0f)" % late.lost, late.lost == 10.0)
	var calm_ := _leapt_at(4.3, still)
	var busy := _leapt_at(4.3, func(t: int, _m: Mob) -> void: pad.x = 0.0 if t < 15 else (-1.0 if t / 16 % 2 == 0 else 1.0))
	truth("spare      it leaps again %d ticks after landing at somebody who stands still, %d at somebody who keeps moving" % [calm_.again - calm_.land, busy.again - busy.land], calm_.again > 0 and (busy.again < 0 or busy.again - busy.land > calm_.again - calm_.land + 8))
	_spare_arms()
	_spare_places()


## Every weapon stops it, if she begins while the fingers are spread.
func _spare_arms() -> void:
	for n: String in Arm.SWORDS + Arm.GUNS:
		h.take_up(n, true)
		if n in Arm.GUNS:
			h.gun.rested()
		var o := _leapt_at(3.0, func(t: int, m: Mob) -> void:
			if t < 17:
				return
			if n in Arm.GUNS:
				pad.shoot = t % 40 == 17
				pad.shoot_held = t % 40 in range(17, 36)
				if n == "laser":                             # it goes off when it is let go
					pad.shoot_held = t % 40 in range(17, 22)
			else:
				pad.x = signf(m.pos.x - h.pos.x) * 0.3 if absf(m.pos.x - h.pos.x) > 2.6 else 0.0
				pad.attack = t == 17 or (h.state == Hero.S.MOVE and t % 8 == 0)
				pad.attack_held = true)
		truth("spare      with the %-7s: lost %.0f, on its back at %d, gone after %d" % [n, o.lost, o.back, o.dead], o.lost == 0.0 and (o.back > 0 or o.dead > 0))
	h.take_up("katana", true)


## In its own district it leaps from every floor to every other in reach, and comes down in its shadow.
func _spare_places() -> void:
	for flip: String in ["", "~"]:
		var r := Room.new("oldtown_01" + flip)
		var l := Level.new()
		l.add(r)
		var at: Array[Vector2] = []
		for x in range(1, r.w - 1):
			var y := 0.0
			while y < r.h:
				var f := l.floor_below(x + 0.5, y)
				if f >= r.h:
					break
				at.append(Vector2(x + 0.5, f))
				y = f + 1.2
		fresh(12.5, 27.0)
		var m: Sparehand = foe("spare", 17.0, 27.0)
		m.level = l
		var could := 0
		var beside := 0
		for a in at:
			if l.inside(a + Vector2(-0.55, -0.3)) or l.inside(a + Vector2(0.55, -0.3)):
				continue
			for b in at:
				if absf(a.x - b.x) > Sparehand.FAR or absf(a.x - b.x) < 1.0 or absf(a.y - b.y) > Sparehand.HIGH:
					continue
				m.pos = a
				m.last = a
				m.grounded = true
				h.pos = b
				if not m.begin():
					continue
				could += 1
				m._leaps()
				m.met = true
				for i in 40:
					m.st = i + 1
					m._flies()
					if m.state != "leap":
						break
				if m.state != "land" or m.pos.distance_to(m.goal) > 0.35:
					beside += 1
		truth("spare      in oldtown%s it can do %d leaps, and %d end beside its shadow, on the edge of a step" % [flip, could, beside], could > 1500 and beside * 50 < could)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ the Sweep Runner
## One run at her from so far away, and what she answers. She reacts 15 ticks after the sign. Returns [hurt, the state it ends in, its life].
func _swept(way: float, gap: float, answer: String, first := false) -> Array:
	var x := 11.5 if way > 0.0 else 13.0
	fresh(x, 27.0)
	var m := foe("runner", x - way * gap, 27.0) as Runner
	m.dir = way
	m.threat = 9.0
	m.go("chase", "idle")
	m.close_for = 99
	m.news = first
	main.met.erase("runner")
	h.dir = -way
	h.hp = h.hp_max
	if not m.begin():
		return [false, "does not start", m.hp]
	var end := m.pos.x + way * m.long
	var pressed := -1
	for i in 200:
		var eta: int = m.danger()[0]
		var sign_ := m.state == "charge" or m.st >= Runner.TILT + 15
		var go_ := pressed < 0 and sign_ and (answer.ends_with("glint") or eta <= (1 if answer.ends_with("late") else 9))
		pad.x = way if answer == "away" and sign_ else 0.0
		if go_ and not answer in ["stand", "away"]:
			pressed = i
			pad.jump = not answer.begins_with("roll")
			pad.dodge = not pad.jump
			if pad.dodge: pad.x = -way
		pad.jump_held = pressed >= 0 and i - pressed < 10
		pad.attack = answer == "drop" and pressed >= 0 and i - pressed == 6
		step()
		if h.hp < h.hp_max or m.state in ["brake", "stagger"]:
			break
	pad.clear()
	if m.state == "brake" and absf(m.pos.x - end) > 0.02:
		return [h.hp < h.hp_max, "ends %.2f from the end of its strip" % (m.pos.x - end), m.hp]
	return [h.hp < h.hp_max, m.state, m.hp]


func _runner() -> void:
	for answer: String in ["jump", "jump at the glint", "roll", "roll at the glint", "drop", "stand", "away", "jump late"]:
		var right := not answer in ["stand", "away", "jump late"]
		var ok := 0
		var n := 0
		var other := ""
		for way: float in [1.0, -1.0]:
			for gap: float in [2.0, 3.0, 4.0, 5.0, 6.0, 6.2]:
				var r := _swept(way, gap, answer)
				var good: bool = r[0] != right and (not right or r[1] == ("stagger" if answer == "drop" else "brake"))
				n += 1
				ok += int(good)
				if not good:
					other += "  %+.1f: %s" % [way * gap, r]
		truth("the Runner, and she answers with %-18s %d of %d%s" % ["\"" + answer + "\"", ok, n, other], ok == n)
	fresh(12.0, 27.0)                                         # a big blow, or enough small ones, before it sets off
	var m := foe("runner", 7.0, 27.0) as Runner
	m.dir = 1.0
	m.threat = 9.0
	m.go("chase", "idle")
	truth("it starts from five cells away", m.begin())
	step(20)
	m.take(20.0, 1.0, 0.1, 0.0, false, false)
	step(2)
	truth("20 damage in the warning do not stop it (%s)" % m.state, m.state == "windup")
	m.take(26.0, 1.0, 0.1, 0.0, false, false)
	step(2)
	truth("46 do (%s)" % m.state, m.state == "stagger")
	fresh(12.0, 27.0)
	m = foe("runner", 7.0, 27.0) as Runner                     # and it bursts into its pieces, in full run
	m.dir = 1.0
	m.go("charge", "charge")
	m.long = 9.0
	step(6)
	m.hp = 5.0
	m.take(20.0, 1.0, 0.2, 0.0, false, true)
	step(2)
	truth("cut down in full run it leaves %d pieces" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() == Art.chunks["runner"].size())
	fresh(66.5, 30.0)                                         # against a wall it does itself harm
	m = foe("runner", 66.4, 34.0) as Runner
	m.dir = 1.0
	m.go("charge", "charge")
	m.long = 20.0
	for i in 60:
		h.vel = Vector2.ZERO
		h.pos = Vector2(m.pos.x, 30.0)
		step()
		if m.state != "charge":
			break
	truth("against the wall it goes down (%s at %.1f)" % [m.state, m.pos.x], m.state == "stagger" and m.pos.x > 69.0)
	_runner_slopes()
	_runner_struck_first()


## Wherever it stands on a roof that falls away, its strip is as long as its run. The point of the Glass Duelist's line begins on the floor too.
func _runner_slopes() -> void:
	fresh(12.0, 27.0)
	h.safe = 99
	var tried := 0
	var steep := 0
	var short := ""
	for i in 68:
		var x := 29.0 + i * 0.5
		var y: float = main.level.floor_below(x, 6.0)
		if y > 14.0:
			continue
		var m := foe("runner", x, y) as Runner
		m.grounded = true
		for way: float in [1.0, -1.0]:
			m.dir = way
			m.long = m.clear_run(way, 8.0, Runner.SHORT)
			if m.long < Runner.LEAST:
				continue
			tried += 1
			steep += int(absf(m.along(m.pos.x + way * Runner.LAMP) - m.pos.y) > 0.2)
			m.state = "windup"
			m.st = 20
			main.marks.wipe()
			m._warns()
			var l: PackedVector2Array = main.marks.laid[-1][0]
			main.marks.aims(m, m.pos + Vector2(way * 0.95, 0), way * m.long, 1.0, true, -1.0, 0)
			var g: PackedVector2Array = main.marks.fine[-1][0]
			if absf(l[-1].x - m.pos.x) < m.long - 0.1 or absf(g[-1].x - g[0].x) < m.long - 1.1:
				short += "  %.1f %+.0f: runs %.1f, strip to %.1f" % [x, way, m.long, absf(l[-1].x - m.pos.x)]
		main.mobs.erase(m)
		m.free()
	truth("on the roof its strip is there from %d places, %d of them on a slope%s" % [tried, steep, short], tried > 60 and steep > 15 and short == "")


## The first one of a run is struck all the time from the moment it sees her: it runs all the same. The next one does not.
func _runner_struck_first() -> void:
	for first: bool in [true, false]:
		fresh(12.5, 27.0)
		main.met.clear()
		main.lands = -999
		if not first:
			main.met["runner"] = true
		var m := foe("runner", 16.0, 27.0) as Runner
		m.news = true
		m.dir = -1.0
		m.hp = 400.0
		var ran := false
		for i in 200:
			h.safe = 9
			step()
			if m.aware() and i % 14 == 0 and m.state != "stagger":
				m.take(12.0, 1.0, 0.0, 0.0, false, false)
			ran = ran or m.state == "charge"
		truth("the %s, struck every 14 ticks from the first on, %s" % ["first Runner" if first else "next one", "runs" if ran else "does not get to it"], ran == first)


# ------------------------------------------------------------------ the first one of a kind, small shots, rings
## Whoever meets a kind for the first time gets to see its blow, and can answer it as ever.
func _first() -> void:
	print("\n-- the first one")
	for q: Array in [["orb", 17.5, 22.5, "aim", "fire"], ["spare", 19.0, 27.0, "spread", "leap"], ["runner", 19.0, 27.0, "windup", "charge"], ["after", 18.5, 27.0, "windup", "thrust"], ["thug", 18.5, 27.0, "back", "punch"], ["ronin", 18.5, 27.0, "sink", "cut"], ["duelist", 18.5, 27.0, "aim", "lunge"], ["rack", 16.4, 27.0, "raise", "grab"], ["marshal", 16.0, 27.0, "windup", "down"], ["clerk", 19.0, 27.0, "call", "shut"], ["porter", 17.5, 27.0, "windup", "slam"], ["widow", 14.5, 27.0, "scrape", "drop"], ["ferryman", 18.0, 27.0, "wind", "sweep"], ["keeper", 18.5, 27.0, "lift", "strike"]]:
		var let := 0
		_beamed(5.0 if q[0] == "widow" else 0.0)
		for hard: bool in [false, true]:                     # untouched, and struck as soon as it begins
			fresh(12.5, 27.0)
			main.met.clear()
			main.lands = -999
			var m := foe(q[0], q[1], q[2])
			m.news = true
			m.dir = -1.0
			var began := -1
			var struck := 0
			for i in 260:
				h.safe = 9
				step()
				if m.state == q[3] and began < 0:
					began = i
				if hard and began >= 0 and struck < 2 and i - began == 8 + struck * 8:
					struck += 1
					m.take(21.0, 1.0, 0.0, 0.0, false, struck == 2)
				if m.state == q[4] and (q[0] != "marshal" or not m.debut()):      # his blow is over with the pulse
					let += 1
					break
			var goes: bool = m.state == q[4]
			step(6)                                              # with some of them the blade is there a few ticks later
			truth("%-7s begins %d ticks after she is there%s, and lets go" % [q[0], began, ", is struck twice" if hard else ""], began >= 0 and began < 75 and goes and not m.debut())
	_beamed()
	var ok := 0
	var other := ""
	for way: float in [1.0, -1.0]:
		for gap: float in [2.0, 3.0, 4.2, 5.4, 6.4]:
			for answer: String in ["jump", "jump at the glint", "roll"]:
				var r := _swept(way, gap, answer, true)
				ok += int(not r[0])
				if r[0]:
					other += "  %+.1f %s: %s" % [way * gap, answer, r]
	truth("the first run of a Runner, answered: %d of 30%s" % [ok, other], ok == 30)
	for q: Array in [["spare", 0.27], ["runner", 0.45], ["orb", 0.6], ["ronin", 0.45]]:
		fresh(12.5, 27.0)
		var m := foe(q[0], 17.5, 27.0 if q[0] != "orb" else 24.0)
		m.dir = -1.0
		m.go("chase" if q[0] != "orb" else "hunt", "idle")
		var was := m.hp
		m.pricked(10.0, 1.0, m.middle(), 0.0, 0.0, false)
		var front := was - m.hp
		m.go("stagger", "stagger")
		was = m.hp
		m.pricked(10.0, 1.0, m.middle(), 0.0, 0.0, false)
		truth("%-7s a small shot of 10 does %.1f to it on its feet and %.1f when it is off balance" % [q[0], front, was - m.hp], absf(front - 10.0 * q[1]) < 0.01 and absf(was - m.hp - 10.0) < 0.01)
	fresh(12.5, 27.0)
	var m := foe("runner", 16.0, 27.0)
	m.take(9999.0, 1.0, 0.0, 0.0, false, true)
	var rings: Array = main.gore.pieces.filter(func(p: Gore.Piece) -> bool: return p.chunk.hoop)
	var from: float = rings[0].pos.x
	var gone := 0
	for i in 500:
		step()
		if rings.all(func(p: Gore.Piece) -> bool: return p.still):
			gone = i
			break
	truth("its two rings roll apart (%.1f cells) and lie flat after %d ticks (%.2f, %.2f)" % [absf(rings[0].pos.x - rings[1].pos.x), gone, rings[0].stands, rings[1].stands],
		gone > 0 and rings.all(func(p: Gore.Piece) -> bool: return p.stands <= Gore.LIES + 0.01) and absf(rings[0].pos.x - rings[1].pos.x) > 2.0)
	var both := 0                                            # two of them for forty seconds: nobody warns out of the other
	var near := 0
	for side: float in [-1.0, 1.0]:
		fresh(14.0, 27.0)
		var a := foe("runner", 20.0, 27.0)
		var b := foe("runner", 14.0 + 7.0 * side, 27.0)
		for i in 1200:
			h.safe = 9
			h.pos.x = 14.0
			a.threat = 9.0
			b.threat = 9.0
			step()
			var off := absf(a.pos.x - b.pos.x)
			near += int(off < 1.0 and a.state != "charge" and b.state != "charge")
			both += int(off < 1.2 and (a.winding_up() or b.winding_up()))
	truth("two Runners: %d ticks of a warning out of one another, %d of 2400 in one another apart from a run through" % [both, near], both == 0 and near < 60)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ the Socket Thug
## One punch from so far away, on level ground. she: what she does at each tick, counted from the first notch of the elbow. Returns what came of it.
func _punched(gap: float, way: float, she: Callable, long := 150) -> Dictionary:
	fresh(12.5, 27.0)
	main.rng.seed = 5
	main.lands = -999
	h.dir = -way
	var m := foe("thug", 12.5 - way * gap, 27.0) as Thug
	m.dir = way
	m.threat = 9.0
	m.go("chase", "idle")
	var out := {lost = 0.0, hits = 0, perfect = false, began = -1, over = -1, dead = -1, flinched = -1, taken = 0.0, landed = [], again = -1, went = 0.0, from = 0.0, kept = true}
	for i in 60:
		if m.begin():
			out.began = i
			break
		step()
	out.from = m.pos.x
	var lane: Rect2 = m.strike_at
	var hp := h.hp
	var foe_hp := m.hp
	var t := 0
	for i in 600:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m)
		var was := m.state
		step()
		out.perfect = out.perfect or h.edge > 0
		if h.hp < hp:
			out.hits += 1
			out.lost += hp - h.hp
			hp = h.hp
		if m.dead:
			out.dead = t
			break
		if m.hp < foe_hp:
			out.landed.append(t)
			out.taken += foe_hp - m.hp
			foe_hp = m.hp
		if m.state == "flinch" and out.flinched < 0:
			out.flinched = t
		if m.state == "back" and m.strike_at != lane:
			out.kept = false
		if was == "punch" and m.state == "spent":
			out.went = absf(m.pos.x - out.from)
		if m.state == "rest" and out.over < 0:
			out.over = t
		if was != "back" and m.state == "back" and t > 40:
			out.again = t
			break
	pad.clear()
	return out


func _thug() -> void:
	print("\n-- Socket Thug")
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for gap: float in [1.2, 2.0, 3.0, 3.5, 4.2, 5.0]:
			var o := _punched(gap, way, still)
			truth("thug %+.1f  whoever stands still is hit %d time for %.0f; he slides %.2f and hangs there until %d" % [way * gap, o.hits, o.lost, o.went, o.over], o.hits == 1 and o.lost == 20.0 and absf(o.went - Thug.SLIDE) < 0.02 and absi(o.over - Thug.OVER) <= 2 and o.kept)
			var tried := []
			for at: int in [30, 33]:                             # 15 ticks after the glint, and later
				o = _punched(gap, way, func(t: int, _m: Mob) -> void:
					pad.dodge = t == at
					pad.x = -way if t >= at and t < at + 4 else 0.0)
				tried.append(o.lost == 0.0 and (o.perfect or gap < 1.5))          # from close by she is behind him before the fist moves
			truth("thug %+.1f  rolled through him at 30 and at 33: never hurt, always perfect %s" % [way * gap, tried], not false in tried)
		for gap: float in [2.6, 3.0, 4.0, 5.0]:
			var o := _punched(gap, way, func(t: int, _m: Mob) -> void: pad.x = way if t >= 15 and t < 60 else 0.0)
			truth("thug %+.1f  running out of the lane when the elbow moves: nothing lost (%.0f)" % [way * gap, o.lost], o.lost == 0.0)
		var late := _punched(2.0, way, func(t: int, _m: Mob) -> void: pad.x = way if t >= 34 and t < 60 else 0.0)
		truth("thug %+.1f  running at 34 is too late (%.0f)" % [way * 2.0, late.lost], late.lost == 20.0)
		for q: Array in [[30, 12, 0.0], [30, 1, 20.0], [35, 12, 20.0]]:         # it is as high as she is: only a whole leap in time goes over it
			late = _punched(3.0, way, func(t: int, _m: Mob) -> void:
				pad.jump = t == q[0]
				pad.jump_held = t >= q[0] and t < q[0] + q[1])
			truth("thug %+.1f  a jump pressed at %d and held for %d ticks costs her %.0f" % [way * 3.0, q[0], q[1], late.lost], late.lost == q[2])
		late = _punched(3.0, way, func(t: int, _m: Mob) -> void:
			pad.dodge = t == 4
			pad.x = -way if t < 8 and t >= 4 else 0.0)
		truth("thug %+.1f  a roll at the first notch ends beside him before the punch, behind his back (%.0f)" % [way * 3.0, late.lost], late.lost == 0.0)
	_thug_struck()
	_thug_punished()
	_thug_places()


## Until the glint any blow stops him, afterwards none.
func _thug_struck() -> void:
	for at: int in [3, 9, 13]:
		var o := _punched(2.2, 1.0, func(t: int, m: Mob) -> void:
			if t == at: m.take(9.0, 1.0, 0.1, 0.0, false, false))
		truth("thug       a small blow after %2d ticks stops him (flinch at %d), and no fist comes (%.0f)" % [at, o.flinched, o.lost], o.flinched >= 0 and o.lost == 0.0)
	main.met.erase("thug")
	var first := _punched(2.2, 1.0, func(t: int, m: Mob) -> void:
		if t == 1: m.news = true
		if t == 9: m.take(9.0, 1.0, 0.1, 0.0, false, false))
	truth("thug       only the first one of a run lets go all the same (%.0f), and then she has seen it (%s)" % [first.lost, main.met.has("thug")], first.lost == 20.0 and main.met.has("thug"))
	for at: int in [16, 25, 40]:
		var o := _punched(3.0, 1.0, func(t: int, m: Mob) -> void:
			if t == at: m.take(20.0, 1.0, 0.1, 0.0, false, true))
		truth("thug       a big one after %2d does not (%.0f)" % [at, o.lost], o.lost == 20.0 and o.flinched < 0)
	fresh(12.5, 27.0)
	var m := foe("thug", 9.5, 27.0) as Thug
	m.dir = 1.0
	m.threat = 9.0
	m.go("chase", "idle")
	truth("thug       he begins", m.begin())
	step(18)
	m.take(81.0, 1.0, 0.1, 0.0, false, false)
	step(2)
	truth("thug       but 80 damage in the warning bring him to his knees (%s), and he can be cut through" % m.state, m.state == "stagger" and m.open())


## Rolled through after the glint, she strikes as he hangs there. A perfect roll makes the first of them the cut straight through.
func _thug_punished() -> void:
	for gap: float in [1.6, 2.0, 3.5, 5.0]:
		for at: int in [30, 34]:
			var o := _punched(gap, 1.0, func(t: int, m: Mob) -> void:
				pad.dodge = t == at
				pad.x = -1.0 if t >= at and t < at + 4 else 0.0
				if t >= at + 15:
					var d := m.pos.x - h.pos.x
					pad.x = signf(d) if absf(d) > 2.4 or h.dir != signf(d) else 0.0
					pad.attack = t % 5 == 0 and absf(d) < (4.4 if h.edge > 0 else 3.2), 170)
			truth("thug %.1f   rolled through at %d, and struck: blows at %s, %s, never hurt (%.0f), next punch at %d" % [gap, at, o.landed, "gone at %d" % o.dead if o.dead > 0 else "%.0f damage" % o.taken, o.lost, o.again],
				o.lost == 0.0 and (o.dead > 0 or o.taken >= 85.0) and (o.again < 0 or o.again >= Thug.OVER + 50))
	for sword: String in Arm.SWORDS:                          # without the great cut: the roll at the first notch, and then the chain
		h.take_up(sword, true)
		var o := _punched(3.5, 1.0, func(t: int, m: Mob) -> void:
			pad.dodge = t == 30
			pad.x = -1.0 if t >= 30 and t < 34 else 0.0
			h.edge = 0
			if t >= 46:
				var d := m.pos.x - h.pos.x
				pad.x = signf(d) if absf(d) > 2.2 or h.dir != signf(d) else 0.0
				pad.attack = t % 6 == 0 and absf(d) < 3.0
				pad.attack_held = pad.attack, 170)
		var inside: int = o.landed.filter(func(t: int) -> bool: return t < Thug.OVER).size()
		truth("thug       with the %-7s and no perfect roll: %s of it while he hangs there, blows at %s, lost %.0f" % [sword, inside, o.landed, o.lost], inside >= 1 and o.lost == 0.0)
	h.take_up("katana", true)


## Edges, walls and whom he protects; and what is left of him.
func _thug_places() -> void:
	fresh(44.0, 20.0)
	var m := foe("thug", 40.0, 20.0) as Thug                   # an edge a few cells behind her
	m.dir = -1.0
	h.pos = Vector2(37.2, 20.0)
	h.last = h.pos
	m.threat = 9.0
	m.go("chase", "idle")
	step()
	m.cooldown = 0
	m.global_cd = 0
	var edge := absf(m.clear_run(-1.0, 9.0))
	truth("thug       near an edge he begins (%s), and would slide %.2f of the %.2f there are" % [m.begin(), m.long, edge], m.state == "back" and m.long <= edge + 0.001)
	h.safe = 999
	var from := m.pos
	for i in 90:
		h.safe = 99
		step()
	truth("thug       and he stays on his floor (%.2f cells on)" % absf(m.pos.x - from.x), absf(m.pos.y - 20.0) < 0.1)
	fresh(68.6, 34.0)                                         # a wall behind her
	m = foe("thug", 66.6, 34.0) as Thug
	m.dir = 1.0
	m.threat = 9.0
	m.go("chase", "idle")
	step()
	m.cooldown = 0
	m.global_cd = 0
	var yes := m.begin()
	var wall: float = main.level.first_solid(m.pos + Vector2(0, -1.25), Vector2(1, 0)).x
	var hp := h.hp
	step(80)
	truth("thug       the wall stops his fist (begins %s, slides %.2f, she loses %.0f), and his fist ends %.2f from it" % [yes, m.long, hp - h.hp, wall - m.pos.x - Thug.REACH], yes and hp - h.hp == 20.0 and m.long < 2.5)
	fresh(12.5, 27.0)                                         # he stands guard at 6
	m = foe("thug", 8.0, 27.0) as Thug
	m.post = 4.0
	m.dir = 1.0
	var far := 0.0
	for i in 900:
		h.safe = 9
		h.pos.x = 14.5
		m.threat = 9.0
		step()
		far = maxf(far, m.pos.x - m.post)
	truth("thug       he never goes further than %.1f from whom he protects" % far, far < Thug.GUARDS + 0.2)
	h.take_up("smg", true)
	for i in 90:
		h.safe = 9
		h.pos.x = 17.0
		m.threat = 9.0
		pad.shoot = i == 0
		pad.shoot_held = i < 40
		step()
	pad.shoot_held = false
	truth("thug       unless she pulls a gun on him from out there: then he comes (%.1f)" % (m.pos.x - 4.0), m.pos.x - 4.0 > Thug.GUARDS + 1.0 or m.dead)
	m.threat = 0.0
	m.go("patrol", "walk")
	step(2)
	truth("thug       and when it is over he stands guard again (%.0f)" % m.post, m.post == 4.0)
	for x in range(8, 13):                                    # she stands two rows over him, where his fist does not reach
		main.level.stands[Vector2i(x, 25)] = true
	for way: float in [1.0, -1.0]:
		var her := 12.4 if way > 0.0 else 8.6
		fresh(her, 25.0)
		m = foe("thug", her + way * 1.6, 27.0) as Thug
		m.dir = -way
		m.go("chase", "idle")
		for i in 110:
			h.pos = Vector2(her, 25.0)
			m.threat = 9.0
			m.cooldown = 30
			step()
		truth("thug       she stands two rows over him: he does not wait under her blade (%.1f cells off)" % absf(m.pos.x - her), absf(m.pos.x - her) > Thug.BACK - 0.3 and absf(m.pos.x - her) < 6.0)
	for x in range(8, 13):
		main.level.stands.erase(Vector2i(x, 25))
	h.take_up("katana", true)
	h.pos = Vector2(12.5, 27.0)
	m = foe("thug", 14.0, 27.0) as Thug
	step(2)
	m.hp = 5.0
	m.take(20.0, 1.0, 0.2, 0.0, false, true)
	step(2)
	truth("thug       cut down he leaves %d pieces" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() >= Art.chunks["thug"].size())


# ------------------------------------------------------------------ Afterimage
## He begins at this distance, and she does one thing about it. Returns [was she hurt, what he does then, did the picture stand behind her].
func _imaged(way: float, gap: float, answer: String) -> Array:
	var x := 12.0
	fresh(x, 27.0)
	main.pictures.clear()
	var m := foe("after", x - way * gap, 27.0) as Afterimage
	m.dir = way
	m.threat = 9.0
	m.go("chase", "idle")
	h.dir = -way
	h.hp = h.hp_max
	if not m.begin():
		return [false, "does not start", false]
	var behind := false
	var pressed := false
	for i in 90:
		var t := m.st if m.state == "windup" else 99
		var on := signf(m.pos.x - h.pos.x)
		pad.x = 0.0
		pad.jump_held = answer.begins_with("jump")
		if t == Afterimage.CROSSED:
			behind = is_instance_valid(m.ghost) and (m.ghost.pos.x - h.pos.x) * way > 2.0
		match answer:
			"roll": pressed = t == 36
			"roll at the glint", "jump at the glint": pressed = t == Afterimage.SET + 15
			"roll into the picture": pressed = t == 36
			"jump": pressed = t == 36
			"roll from the light": pressed = t == 14
			"roll at once": pressed = t == 6
			"jump late": pressed = t == 42
			_: pressed = false
		if pressed:
			pad.jump = answer.begins_with("jump")
			pad.dodge = not pad.jump
			if pad.dodge:
				pad.x = way if answer == "roll into the picture" else on
		if answer == "goes at once" and t >= 10:
			pad.x = way
		if answer == "goes at the glint" and t >= Afterimage.SET + 15:
			pad.x = way
		step()
		if h.hp < h.hp_max or m.state == "recover":
			break
	pad.clear()
	return [h.hp < h.hp_max, m.state, behind]


func _after() -> void:
	for answer: String in ["roll", "roll at the glint", "roll into the picture", "jump", "jump at the glint", "goes at once", "stand", "goes at the glint", "roll from the light", "roll at once", "jump late"]:
		var right := not answer in ["stand", "goes at the glint", "roll from the light", "roll at once", "jump late"]
		var ok := 0
		var n := 0
		var there := 0
		var other := ""
		for way: float in [1.0, -1.0]:
			for gap: float in [1.0, 1.6, 2.2, 2.8, 3.2, 3.5]:
				var r := _imaged(way, gap, answer)
				var good: bool = r[0] != right and r[1] != "does not start"
				n += 1
				ok += int(good)
				there += int(r[2])
				if not good:
					other += "  %+.1f: %s" % [way * gap, r]
		truth("the Afterimage, and she answers with %-24s %d of %d, the picture behind her in %d%s" % ["\"" + answer + "\"", ok, n, there, other], ok == n and (there == n or right or answer.begins_with("roll")))
	var m := _image(3.0)                                       # the picture is nothing: no blow ends in it, and it hurts nobody
	step(14)
	var g := m.ghost
	truth("nobody can aim at his picture, it is no enemy", is_instance_valid(g) and main.mobs.size() == 1 and main.mobs[0] == m)
	h.pos = g.pos + Vector2(0.0, -4.0)
	h.vel = Vector2.ZERO
	step(6)
	truth("where it strikes nobody is hurt", h.hp == h.hp_max and g.t >= 18)
	m = _image(3.0)
	step(12)
	g = m.ghost
	main.strike(g.box(), 30.0, 1.0, 0.1, {})
	truth("one touch, and it falls apart, and the world does not stop for it (%d)" % main.frozen, g.torn > 0 and main.frozen == 0 and m.hp == m.hp_max)
	m = _image(3.0)
	step(12)
	g = m.ghost
	m.take(20.0, 1.0, 0.1, 0.0, false, false)
	step(2)
	truth("a blow before he holds makes him flinch, and his picture is gone (%s)" % m.state, m.state == "flinch" and g.torn > 0 and m.cooldown > 30)
	m = _image(3.0)
	step(16)
	g = m.ghost
	m.take(20.0, 1.0, 0.1, 0.0, false, false)
	step(2)
	truth("after that he goes on, but without it (%s)" % m.state, m.state == "windup" and g.torn > 0)
	m.take(42.0, 1.0, 0.1, 0.0, false, false)
	step(2)
	truth("62 damage in his warning throw him down (%s)" % m.state, m.state == "stagger" and m.open())
	main.met.erase("after")
	m = _image(3.0, true, true)
	step(5)
	m.take(62.0, 1.0, 0.0, 0.0, false, false)
	step(2)
	var goes := m.state
	step(42)
	truth("but the first one she meets goes on (%s), and has then shown it" % goes, goes == "windup" and main.met.has("after") and not m.debut())
	m = _image(3.0)
	step(30)
	m.hp = 5.0
	m.take(20.0, 1.0, 0.2, 0.0, false, true)
	step(2)
	truth("cut down he leaves %d pieces, and nothing of his picture" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() == Art.chunks["after"].size() and main.pictures.all.all(func(d: Decoy) -> bool: return d.torn > 0))
	fresh(27.6, 20.0)                                          # nothing but a wall behind her
	main.pictures.clear()
	m = foe("after", 30.6, 20.0) as Afterimage
	m.dir = -1.0
	m.threat = 9.0
	m.go("chase", "idle")
	truth("with a wall behind her it stays in front of him", m.begin() and is_instance_valid(m.ghost) and absf(m.ghost.goal.x - (m.pos.x - Afterimage.BESIDE)) < 0.01)
	var many := 0
	for s in 3:
		var q := _image(3.0, s == 0)
		many = maxi(many, main.pictures.all.size())
		q.name = "q%d" % s
	truth("never more than %d of them in a room" % many, many <= Afterimage.AT_ONCE)
	for x: float in [6.0, 9.0, 12.0]:                          # she stands at the door and keeps the trigger down: the first one gets to her all the same
		fresh(x, 27.0)
		h.take_up("smg", true)
		h.dir = 1.0
		main.met.clear()
		main.lands = -999
		m = foe("after", 18.5, 27.0) as Afterimage
		m.news = true
		m.dir = -1.0
		var hp := h.hp
		pad.shoot = true
		for i in 400:
			pad.shoot = pad.shoot or i % 40 == 0
			pad.shoot_held = true
			step()
			if m.dead or h.hp < hp:
				break
		pad.clear()
		truth("shot at all the way from %.1f the first one strikes her once (%.0f), he has %.0f of his life" % [x, hp - h.hp, m.hp], h.hp < hp and not m.dead)
	h.take_up("smg", true)
	m = _image(3.0)
	var was := m.hp
	m.pricked(10.0, 1.0, m.middle(), 0.0, 0.0, false)
	truth("and later ones take all of a small shot (%.0f)" % (was - m.hp), absf(was - m.hp - 10.0) < 0.01)


func _image(gap: float, new := true, first := false) -> Afterimage:
	if new:
		fresh(12.0, 27.0)
		main.pictures.clear()
	var m := foe("after", 12.0 - gap, 27.0) as Afterimage
	m.dir = 1.0
	m.threat = 9.0
	m.news = first
	m.go("chase", "idle")
	m.begin()
	return m


# ------------------------------------------------------------------ the Gate Bailiff
## His shield goes up, and she does one thing: she.call(tick since the first dip, him). Returns what came of it until he stands again: what she lost
## and what he lost, whether a dodge was a perfect one, whether he went down and for how long.
func _under_shield(way: float, gap: float, she: Callable, sword := "katana", long := 400) -> Dictionary:
	fresh(12.5, 27.0)
	main.rng.seed = 3
	h.take_up(sword, true, true)
	h.dir = -way
	var m := foe("bailiff", 12.5 - way * gap, 27.0) as Bailiff
	m.dir = way
	m.threat = 9.0
	m.go("chase", "idle")
	var out := {lost = 0.0, his = 0.0, cuts = 0, edge = false, down = 0, behind = false, starts = m.begin() and m.state == "windup"}
	var hp := h.hp
	var his := m.hp
	var t := 0
	for i in long:
		if main.frozen <= 0:
			t += 1
			pad.x = 0.0
			pad.attack_held = false
			she.call(t, m)
		step()
		out.lost = maxf(out.lost, hp - h.hp)
		out.edge = out.edge or h.edge > 0
		out.down += int(m.state in ["stagger", "rise"] and main.frozen <= 0)
		if m.hp < his:
			out.cuts += 1
			his = m.hp
		if m.state in ["stuck", "stagger"]:
			out.behind = out.behind or (h.pos.x - m.pos.x) * way < 0.0
		if m.dead or m.state in ["rest", "chase"]:
			break
	out.his = m.hp_max - m.hp
	pad.clear()
	return out


## She gets behind him, or does not, and then she cuts at him as long as it is worth it.
func _cuts_back(t: int, m: Mob, from: int) -> void:
	var d := m.pos.x - h.pos.x
	if t < from or h.state != Hero.S.MOVE:
		return
	if d * m.dir < 0.0 and m.state != "stagger":
		return
	if absf(d) > 1.7 or signf(d) != h.dir:
		pad.x = signf(d)
	if absf(d) < 2.8 and signf(d) == h.dir and t % 4 == 0:
		pad.attack = true
	pad.attack_held = true


func _bailiff() -> void:
	print("\n-- Gate Bailiff")
	var plans := {
		"stands still": [[1.5, 2.0, 3.0, 3.5], 22.0, func(_t: int, _m: Mob) -> void: pass],
		"runs from it after 15": [[1.6, 2.0, 3.0, 3.5], 0.0, func(t: int, m: Mob) -> void: pad.x = m.dir if t >= 15 and m.state != "stuck" else 0.0],
		"runs from it after 38, close by": [[1.6, 2.0], 22.0, func(t: int, m: Mob) -> void: pad.x = m.dir if t >= 38 and m.state == "windup" else 0.0],
		"rolls through 10 after the glint": [[1.6, 2.0, 2.5, 3.0], 0.0, _rolls.bind(35)],
		"rolls through at the last moment": [[1.6, 2.0, 2.5, 3.0], 0.0, _rolls.bind(43)],
		"rolls away at the last moment": [[1.6, 2.0, 3.0], 0.0, _rolls.bind(43, 1.0)],
		"rolls long before": [[1.6, 2.0, 2.5], 0.0, _rolls.bind(16)],
		"rolls too late": [[1.6, 2.0, 3.0], 22.0, _rolls.bind(50)],
		"jumps over him, twice": [[2.5, 3.0, 3.5], 0.0, _over.bind(15, 12)],
		"jumps over him, once": [[2.5, 3.0], 22.0, _over.bind(15, 999)],
		"jumps over him too late": [[2.5, 3.0, 3.5], 22.0, _over.bind(36, 12)],
	}
	for n: String in plans:
		var ok := 0
		var all := 0
		var other := ""
		for way: float in [1.0, -1.0]:
			for gap: float in plans[n][0]:
				var o := _under_shield(way, gap, plans[n][2])
				all += 1
				ok += int(o.starts and o.lost == plans[n][1])
				if o.lost != plans[n][1] or not o.starts:
					other += "  %+.1f: -%.0f%s" % [way * gap, o.lost, "" if o.starts else " he does not begin"]
		truth("bailiff    she %-38s costs her %2.0f: %d of %d%s" % [n, plans[n][1], ok, all, other], ok == all)
	for way: float in [1.0, -1.0]:                            # what the answer is worth
		for sword: String in Arm.SWORDS:
			var o := _under_shield(way, 2.2, func(t: int, m: Mob) -> void:
				_rolls(t, m, 32)
				_cuts_back(t, m, 48), sword)
			truth("bailiff    %+.0f %-7s rolls through, then into his back: %3.0f in %d blows%s, and he costs her %.0f" % [way, sword, o.his, o.cuts, " and he goes down" if o.down else "", o.lost], o.his >= 50.0 and o.lost == 0.0)
	for way: float in [1.0, -1.0]:                            # behind him at once, and cutting while he still lifts his shield: her blows do not carry her out in front of him
		for sword: String in Arm.SWORDS:
			var least := 999.0
			var lost := []
			for from: int in [18, 24, 30, 36, 5]:             # 5: straight out of the dodge
				var o := _under_shield(way, 1.8, func(t: int, m: Mob) -> void:
					_rolls(t, m, 12)
					if t >= from and (h.state in [Hero.S.MOVE, Hero.S.ATTACK] or from == 5 and h.state == Hero.S.DODGE) and (h.pos.x - m.pos.x) * m.dir < 0.0:
						pad.x = m.dir                         # and she presses on
						pad.attack = t % 4 == 0
						pad.attack_held = true, sword)
				least = minf(least, o.his)
				lost.append(o.lost)
			truth("bailiff    %+.0f %-7s cuts into his back before the shield falls: %3.0f at least, and he costs her %s" % [way, sword, least, lost], least >= 40.0 and lost.max() == 0.0)
	for sword: String in Arm.SWORDS:
		var o := _under_shield(1.0, 2.0, func(t: int, m: Mob) -> void:
			_rolls(t, m, 43)
			if h.edge > 0 and h.state == Hero.S.MOVE and h.st > 3:
				pad.attack = true
			elif m.state == "stagger":
				_cuts_back(t, m, 0), sword)
		truth("bailiff    %-7s last moment, then a blow: his guard is torn, he is down for %d ticks and loses %.0f in %d" % [sword, o.down, o.his, o.cuts], o.edge and o.down > 90 and o.his >= 150.0 and o.lost == 0.0)
	_bailiff_front()
	_bailiff_places()


## Through him: towards him, or away from him.
func _rolls(t: int, m: Mob, at: int, away := -1.0) -> void:
	if t == at:
		pad.dodge = true
	if t >= at and t < at + 3:
		pad.x = m.dir * signf(away)
	elif away == -1.0 and t > at and m.state in ["windup", "slam"] and (h.pos.x - m.pos.x) * m.dir > -1.4 and h.state == Hero.S.MOVE:
		pad.x = -m.dir


func _over(t: int, m: Mob, at: int, again: int) -> void:
	pad.jump = t == at or t == at + again
	pad.jump_held = t >= at and t < at + 10 or t >= at + again and t < at + again + 14
	if t >= at and (h.pos.x - m.pos.x) * m.dir > -1.6:
		pad.x = -m.dir


## The front rings off everything, and whoever goes on knocking is pushed away. The roof rings off a blow from above.
func _bailiff_front() -> void:
	for n: String in Arm.SWORDS + Arm.GUNS:
		for from: float in [1.0, -1.0]:                       # at his shield, and in his back
			fresh(12.5, 27.0)
			h.take_up(n, true, true)
			if n in Arm.GUNS:
				h.gun.rested()
			h.dir = -1.0
			var m := foe("bailiff", 12.5 - 2.4, 27.0) as Bailiff
			m.dir = from
			m.cooldown = 999
			m.go("rest", "idle")
			for i in 90:
				m.st = 0
				m.breach = 0.0
				pad.x = -0.3 if absf(h.pos.x - m.pos.x) > 2.3 and h.state == Hero.S.MOVE else 0.0
				if n in Arm.GUNS:
					pad.shoot = i % 40 == 3
					pad.shoot_held = i % 40 in range(3, 22)
				else:
					pad.attack = i % 8 == 2
				step()
				m.go(m.state if m.state != "chase" else "rest", m.sprite.clip.name)
			pad.clear()
			var lost := m.hp_max - m.hp
			if from > 0.0:
				truth("bailiff    %-7s at his front shield takes %.0f from him" % [n, lost], lost == 0.0 or (n in ["giant", "laser"] and lost < 80.0 and not m.state in ["stagger", "rise"]))
			else:
				truth("bailiff    %-7s into his back %.0f" % [n, lost], lost > 20.0)
	fresh(12.5, 27.0)                                         # she stays at his shield and knocks
	var b := foe("bailiff", 10.6, 27.0) as Bailiff
	b.dir = 1.0
	b.threat = 9.0
	b.cooldown = 300
	b.go("chase", "idle")
	h.dir = -1.0
	var hp := h.hp
	var pushed := -1
	var x := 0.0
	var far := 0.0
	for i in 200:
		pad.x = -1.0 if h.pos.x - b.pos.x > 2.3 and h.state == Hero.S.MOVE else 0.0
		pad.attack = i % 9 == 0 and h.pos.x - b.pos.x < 2.5
		step()
		if h.hp < hp and pushed < 0:
			pushed = i
			x = h.pos.x
		if pushed > 0:
			pad.x = 0.0
			far = maxf(far, h.pos.x - x)
			if i > pushed + 40:
				break
	pad.clear()
	truth("bailiff    whoever stays at his shield is pushed away after %d ticks, for %.0f, %.1f cells far" % [pushed, hp - h.hp, far], pushed > 30 and hp - h.hp == 8.0 and far > 2.0)
	fresh(12.5, 22.0)                                         # from above
	b = foe("bailiff", 12.4, 27.0) as Bailiff
	b.dir = 1.0
	b.cooldown = 999
	var high := 99.0
	pad.y = 1.0
	pad.attack = true
	step()
	pad.clear()
	var rang := false
	for i in 90:
		step()
		rang = rang or b.rung > 0
		high = minf(high, h.pos.y) if rang else high
	truth("bailiff    a fall onto his roof rings off (%.0f), and throws her %.1f cells up again, over his back (%.1f)" % [b.hp_max - b.hp, 27.0 - Bailiff.ROOF - high, b.pos.x - h.pos.x], rang and b.hp == b.hp_max and high < 27.0 - Bailiff.ROOF - 0.3)
	fresh(4.0, 27.0)                                          # enough into his back while he hangs over it, and he goes down. Nothing else does it
	for s: String in ["chase", "stuck"]:
		b = foe("bailiff", 12.0, 27.0) as Bailiff
		b.dir = 1.0
		b.cooldown = 999
		b.go(s, "idle" if s == "chase" else "stuck")
		step()
		for i in 6:
			b.take(23.0, 1.0, 0.1, 0.0, false, true)
			step(2)
		truth("bailiff    138 into his back in \"%s\": %s" % [s, b.state], (b.state == "stagger") == (s == "stuck"))
		b.hp = 3.0
		b.take(20.0, 1.0, 0.2, 0.0, false, true)
		step(2)
		if s == "stuck":
			truth("bailiff    and he falls apart into %d pieces" % main.gore.pieces.size(), b.dead and main.gore.pieces.size() >= Art.chunks["bailiff"].size())
		fresh(4.0, 27.0)
	b = foe("bailiff", 12.0, 27.0) as Bailiff                 # he needs time to turn, and meanwhile his back is open
	b.dir = 1.0
	b.threat = 9.0
	b.cooldown = 300
	b.go("chase", "idle")
	var open := 0
	for i in 200:
		h.pos.x = b.pos.x - 2.2
		h.safe = 9
		step()
		open += int(b.dir > 0.0 and not b.guards(1.0, false))
		if b.dir < 0.0 and b.turn == 0:
			break
	truth("bailiff    from behind he can be cut for %d ticks before the shield stands there" % open, open >= Bailiff.SWAP - 1 and open < 60)


## Where he waits he stays: not over the edge, not into the shaft of the lift, not where nobody gets over him.
## Somebody who shoots through his shield from where he cannot get at her: he goes back, it costs him little, and then he comes on again.
func _bailiff_shot() -> void:
	for way: float in [1.0, -1.0]:
		fresh(9.0 if way > 0.0 else 18.0, 27.0)
		var m := foe("bailiff", h.pos.x + way * 6.0, 27.0) as Bailiff
		m.dir = -way
		m.threat = 9.0
		m.go("chase", "idle")
		step(2)
		var was := m.hp
		m.past = true
		m.take(230.0, way, 0.0, 0.0, false, true)
		m.past = false
		var cost := was - m.hp
		var from := m.pos.x
		var most := 0.0
		for i in 200:
			h.safe = 9
			m.threat = 9.0
			step()
			most = maxf(most, (m.pos.x - from) * way)
		var there := m.pos.x
		for i in 420:
			h.safe = 9
			m.threat = 9.0
			step()
		truth("bailiff    (%+d) a laser from six cells takes %.0f through his shield, he goes back %.1f cells, and then comes on %.1f" % [way, cost, most, (there - m.pos.x) * way], cost < 70.0 and most > 2.0 and (there - m.pos.x) * way > 1.5)
	for way: float in [1.0, -1.0]:                                # always behind him: the third time he does not turn any more
		fresh(14.0, 27.0)
		main.lands = -999
		var m := foe("bailiff", 14.0 + way * 1.4, 27.0) as Bailiff
		m.dir = way
		m.threat = 9.0
		m.go("chase", "idle")
		var turns := 0
		var at := -1
		for i in 400:
			h.safe = 9
			m.threat = 9.0
			h.pos.x = m.pos.x - m.front() * 1.4
			h.last = h.pos
			turns += int(m.turn == m.turn_time - 1)
			step()
			if m.state == "windup":
				at = i
				break
		truth("bailiff    (%+d) whoever is always behind his back sees him turn %d times and then lift the shield after %d ticks" % [way, turns, at], at > 0 and turns <= 3)
	fresh(12.5, 27.0)


func _bailiff_places() -> void:
	_bailiff_shot()
	for flip: String in ["", "~"]:
		var r := Room.new("towers_01" + flip)
		var l := Level.new()
		l.add(r)
		for e: Dictionary in r.data.spots:
			if not "bailiff" in e.who:
				continue
			fresh(12.5, 27.0)
			var m := foe("bailiff", e.x, e.y) as Bailiff
			m.level = l
			var ends := []
			var worst := 0.0
			for way: float in [1.0, -1.0]:
				for i in 700:
					h.pos = Vector2(m.pos.x + way * 6.0, e.y)
					h.safe = 9
					m.threat = 9.0
					m.cooldown = 99
					step()
					worst = maxf(worst, absf(m.pos.y - e.y))
				ends.append(m.pos.x)
			h.pos = Vector2(m.pos.x - 2.0, m.pos.y)
			truth("bailiff    towers%-1s at %4.1f,%2.0f he comes as far as %.1f and %.1f, and climbs %.2f" % [flip, e.x, e.y, ends[1], ends[0], worst], worst < 1.05 and ends[0] - ends[1] > 5.0)
		if flip == "":
			continue
		var gap := 65.4                                        # she comes over the gap between the two roofs: he is not there, and does not push her down
		fresh(12.5, 27.0)
		var b := foe("bailiff", gap - 7.0, 10.0) as Bailiff
		b.level = l
		b.dir = 1.0
		var near := 99.0
		var shoves := 0
		for i in 900:
			h.pos = Vector2(gap + 2.0 if i < 500 else gap - 0.8, 10.6)
			h.last = h.pos
			h.grounded = i >= 500
			h.safe = 9
			b.threat = 9.0
			step()
			near = minf(near, absf(b.pos.x - gap))
			shoves += int(b.state == "shove")
		truth("bailiff    towers%-1s at the gap he stops %.1f before it and never shoves her (%d)" % [flip, near, shoves], near > 3.0 and shoves == 0)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ the Relay Cantor
## It has thrown its pictures, and he whom it sings is about to strike: he waits so far from her, on this side. kind "": she is alone with it.
func _sung(kind: String, way: float, gap := 2.6) -> Cantor:
	var x := 12.5
	main.pictures.clear()
	fresh(x, 27.0)
	h.hp = h.hp_max
	h.dir = way
	main.rng.seed = 4
	var a: Mob = null
	if kind:
		a = foe(kind, x + way * gap, 27.0)
		a.dir = -way
		a.hp = 1e5
		a.hp_max = 1e5
		a.threat = 9.0
	var c := foe("cantor", x + way * (gap + 2.0), 23.7) as Cantor
	c.dir = -way
	c.threat = 9.0
	c.go("hunt", "idle")
	step(13)
	for i in 90:
		h.safe = 9
		h.pos.x = x
		if a:
			a.cooldown = 40                                      # he waits for them
			a.global_cd = 0
			a.threat = 9.0
		c.threat = 9.0
		step()
		if c.state == "sing" and c.st > 14:
			break
	c.call_wait = 0
	if a:
		a.cooldown = 6
	h.safe = 0
	return c


## What she does, so many ticks after the pictures begin (at < 0: that many before his blow). Returns [life lost, ticks from their blow to his,
## did he strike].
func _answers(kind: String, way: float, gap: float, at: int, what: String) -> Array:
	var c := _sung(kind, way, gap)
	var a := c.whom
	var light := -1
	var real := -1
	var t := 0
	var begun := -1
	var hp := h.hp
	for i in 260:
		a.threat = 9.0
		var act: Array = main.pictures.all.filter(func(d: Decoy) -> bool: return d is Cantor.Lure and not (d as Cantor.Lure).act_.is_empty())
		if begun < 0 and not act.is_empty():
			begun = i
			light = i + int(Cantor.ACTS[kind].blow / (act[0] as Cantor.Lure).pace)
		t = i - begun if begun >= 0 else -1
		var left: int = a.danger()[0]
		if a.winding_up() and left < 900:
			real = maxi(real, i + left)
		var now := t == at if at >= 0 else (left == -at and begun >= 0)
		pad.dodge = now and what == "roll"
		pad.jump = now and what == "jump"
		pad.jump_held = what == "jump"
		pad.x = way if now and what == "roll" else 0.0
		step()
		if real >= 0 and i > real + 14:
			break
	pad.clear()
	return [hp - h.hp, real - light, real >= 0]


func _cantor() -> void:
	print("\n-- Relay Cantor")
	h.take_up("katana", true)
	for way: float in [1.0, -1.0]:
		var c := _sung("", way)
		var hp := h.hp
		var struck := 0
		var many := 0
		var up := 0.0
		step(20)
		for i in 280:
			h.safe = 0
			c.threat = 9.0
			h.pos.x = 12.5
			step()
			many = maxi(many, main.pictures.all.filter(func(d: Decoy) -> bool: return d.torn + d.fading == 0).size())
			struck += int(main.pictures.all.any(func(d: Decoy) -> bool: return d is Cantor.Lure and d.sprite.clip.name == "strike" and d.sprite.time == 4))
			up = 27.0 - c.pos.y
		truth("alone with it (%+d): %d pictures of the Hollow Tech strike %d times and take %.0f life; it hangs %.1f high, where she can stand and cut it" % [way, many, struck, hp - h.hp, up], many == 2 and struck >= 3 and h.hp == hp and up < 2.6)
	for q: Array in [["tech", 2.6, 30, "", true, "stands still"], ["tech", 2.6, 26, "roll", false, "rolls past him at once"], ["riot", 2.4, 24, "roll", false, "rolls past him at once"], ["tech", 2.6, 26, "jump", true, "jumps at the picture"], ["tech", 2.6, -4, "roll", false, "rolls at the real one"],
			["riot", 2.4, -4, "roll", false, "rolls at the real one"], ["riot", 2.4, 24, "jump", true, "jumps at the picture"],
			["runner", 5.0, 44, "", true, "stands still"], ["press", 4.0, 38, "", true, "stands still"], ["press", 4.0, -5, "roll", false, "rolls at the real one"], ["press", 4.0, -9, "jump", false, "jumps at the real one"], ["wire", 6.0, 30, "roll", true, "rolls at the picture"], ["archer", 8.0, 40, "roll", true, "rolls at the picture"], ["runner", 5.0, 44, "jump", true, "jumps at the picture"], ["runner", 5.0, -9, "jump", false, "jumps at the real one"]]:
		var hurt := 0
		var after: Array = []
		for way: float in [1.0, -1.0]:
			var r := _answers(q[0], way, q[1], q[2], q[3])
			hurt += int(r[0] > 0.0)
			after.append(r[1])
		truth("a sung %-7s she %-22s hurt %d times out of 2, his blow %s ticks after theirs" % [q[0], q[5] + ":", hurt, after], hurt == (2 if q[4] else 0) and (q[0] in ["wire", "archer"] or after.all(func(n: int) -> bool: return n >= 24 and n <= 40)))
	_cantor_struck()
	_cantor_first()


## The first of a run: he whom it hides walks up to her and is struck every 15 ticks. The light strikes, then he does, and only then he is as weak as
## ever. Later ones do not have that.
func _cantor_first() -> void:
	for kind: String in ["tech", "riot"]:
		for first: bool in [true, false]:
			main.pictures.clear()
			fresh(12.5, 27.0)
			main.met.clear()
			main.lands = -999
			main.rng.seed = 4
			if not first:
				main.met["cantor"] = true
			var a := foe(kind, 20.0, 27.0) as Walker
			a.dir = -1.0
			a.hp = 400.0
			var c := foe("cantor", 22.5, 23.7) as Cantor
			c.news = true
			c.dir = -1.0
			var light := -1
			var real := -1
			var shaken := 0
			var after := 0
			for i in 420:
				h.safe = 9
				h.pos.x = 12.5
				step()
				if main.frozen > 0:
					continue
				if absf(a.pos.x - h.pos.x) < 3.6 and i % 15 == 0 and a.state != "stagger":
					var side := signf(a.pos.x - h.pos.x)
					a.past = true
					a.take(12.0, side, 0.0, 0.0, false, false)
					a.past = false
				if light < 0 and main.pictures.all.any(func(d: Decoy) -> bool: return d is Cantor.Lure and d.sprite.clip.name == "strike"):
					light = i
				if a.state == "flinch":
					shaken += int(real < 0)
					after += int(real >= 0)
				if real < 0 and a.state in ["strike", "bash"]:
					real = i
			if first:
				truth("the first Cantor sings a %-5s who is struck all the time: the light at %d, he at %d, shaken for %d ticks before, %d after" % [kind, light, real, shaken, after], light > 0 and real > light and real - light < 60 and shaken == 0 and after > 0 and not c.debut())
			else:
				truth("a later one lets him be shaken (%d ticks)" % shaken, shaken > 0)
	main.pictures.clear()
	fresh(12.5, 27.0)                                         # he has not seen her yet, it has: it tells him, and does not sing to nobody
	main.met.clear()
	var b := foe("tech", 24.0, 27.0) as Walker
	b.dir = 1.0
	b.home = b.pos
	var q := foe("cantor", 26.0, 23.7) as Cantor
	q.news = true
	q.dir = -1.0
	var alone := 0
	for i in 200:
		h.safe = 9
		h.pos.x = 12.5
		step()
		alone += int(q.sings() and q.whom == null)
	truth("the first one tells him whom it hides (%s), and never sings to nobody meanwhile (%d)" % [b.state, alone], b.aware() and alone == 0 and main.met.has("cantor") or b.aware() and alone == 0)


## What her blade does to it and to its pictures.
func _cantor_struck() -> void:
	for way: float in [1.0, -1.0]:                                # one jump, two blows in the air
		var c := _sung("tech", way)
		var a := c.whom
		c.call_wait = 999
		h.pos.x = c.pos.x - way * 1.6
		h.dir = way
		var hits := 0
		var hp := c.hp
		var over := -1
		var tall := 0.0
		for i in 60:
			a.cooldown = 40
			pad.jump = i == 0
			pad.jump_held = true
			pad.attack = i >= 9 and i % 4 == 1
			step()
			tall = maxf(tall, 27.0 - h.pos.y)
			if not is_instance_valid(c) or c.dead:
				over = i
				hits += 1
				break
			if c.hp < hp:
				hits += 1
				hp = c.hp
		pad.clear()
		truth("one jump (%.1f high) and %d blows in the air: gone after %d ticks" % [tall, hits, over], over > 0 and hits == 2 and tall < 2.5)
		var there := 0
		var dazed := 0
		for i in 90:
			step()
			var goes := int(main.frozen <= 0)
			there += goes * int(not main.pictures.all.is_empty())
			dazed += goes * int(a.state == "stagger")
			a.cooldown = maxi(a.cooldown, 20)
		truth("its pictures are gone %d ticks later, and he stands dazed for %d, but cannot be cut through (%s)" % [there, dazed, not a.open()], there <= Decoy.TORN + 1 and absi(dazed - Cantor.DAZE) <= 2)
	var c := _sung("tech", 1.0)                                  # one small blow
	c.take(12.0, 1.0, 0.1, 0.0, false, false)
	var away := 0
	for i in 160:
		h.safe = 9
		c.threat = 9.0
		c.whom.cooldown = 40
		step()
		if main.pictures.all.any(func(d: Decoy) -> bool: return d.torn == 0):
			break
		away += 1
	truth("any blow puts its pictures out, for %d ticks (%s, life %d)" % [away, c.state, c.hp], away >= Cantor.DUMB and away < 130)
	c = _sung("tech", 1.0)                                       # her blade in a picture
	var one: Decoy = c.lures[0]
	h.pos.x = one.pos.x + 1.8
	h.dir = -1.0
	c.whom.cooldown = 400
	var still := 0
	pad.attack = true
	for i in 16:
		step()
		still += int(main.frozen > 0)
	truth("a cut through a picture: torn (%s), and the world does not stop for it (%d)" % [one.torn > 0 if is_instance_valid(one) else true, still], (not is_instance_valid(one) or one.torn > 0) and still == 0)
	c = _sung("tech", 1.0)
	one = c.lures[0]
	c.whom.cooldown = 400
	var hp := h.hp
	pad.x = -1.0
	for i in 40:
		pad.dodge = i == 2
		step()
	pad.clear()
	truth("rolled into, it tears as well, and costs nothing (%.0f)" % (hp - h.hp), (not is_instance_valid(one) or one.torn > 0) and h.hp == hp)
	truth("nobody aims at a picture and no room waits for one", main.mobs.size() == 2)
	c = _sung("tech", 1.0)                                       # both torn: it has nothing left to sing
	for l: Decoy in c.lures.duplicate():
		l.tear(1.0)
	step(12)
	truth("both torn: it folds its panels (%s)" % c.state, c.state == "shut")
	c = _sung("tech", 1.0)
	c.whom.pos.x = c.lures[0].pos.x + 0.5
	c.whom.go("windup", "windup")
	for i in 14:
		c.whom.pos.x = c.lures[0].pos.x + 0.5
		step()
	truth("where the real one winds up a picture steps back: %.2f of its strength" % c.lures[0].dim, c.lures[0].dim < 0.45)
	for kind: String in ["tech", "after"]:                       # he whom it sang is dead and taken out of the game, and so are its pictures
		for hit_first: bool in [true, false]:
			c = _sung(kind, 1.0)
			var gone: Array = [c.whom]
			gone.append_array(c.lures)
			if hit_first:
				c.take(12.0, 1.0, 0.1, 0.0, false, false)
				step(2)
			else:
				c.whom.hp = 1.0
			c.whom.take(1e6, 1.0, 0.0, 0.0, false, true)
			step(26)
			for q in gone:
				if is_instance_valid(q):
					main.mobs.erase(q)
					main.pictures.all.erase(q)
					q.free()
			var was := c.st
			var how := c.state
			step(6)
			var goes_on: bool = c.state != how or c.st > was or main.frozen > 0
			var begins := c.sings()
			c.take(50.0, 1.0, 0.0, 0.0, false, true)
			truth("its %-5s is taken out of the game%s: it lives on (%s, %s), sings for nobody (%s), and one blow of 50 ends it (%d)" % [kind, " after a first blow" if hit_first else "", goes_on, c.state, not begins, c.hp], goes_on and not begins and c.dead)
			step(2)
	c = _sung("tech", 1.0)                                       # one picture is torn and gone: it sings on with the other
	one = c.lures[0]
	one.tear(1.0)
	step(24)
	if is_instance_valid(one):
		main.pictures.all.erase(one)
		one.free()
	var on := c.st
	step(10)
	truth("one picture gone for good: it sings on with the other (%s, %d ticks)" % [c.state, c.st - on], c.state == "sing" and c.st == on + 10)
	main.pictures.clear()
	fresh(12.5, 27.0)
	var two: Array[Cantor] = [foe("cantor", 16.0, 23.7) as Cantor, foe("cantor", 9.0, 23.7) as Cantor]
	var both := 0
	var sang := [0, 0]
	for i in 1500:
		h.safe = 9
		h.pos.x = 12.5
		step()
		for k in 2:
			two[k].threat = 9.0
			sang[k] += int(two[k].sings())
		both += int(two[0].sings() and two[1].sings())
	truth("two of them sing in turn (%d and %d ticks, %d together)" % [sang[0], sang[1], both], both == 0 and sang[0] > 200 and sang[1] > 200)
	for n: String in Arm.SWORDS + Arm.GUNS:                      # with everything she can carry, jumping at it from below
		h.take_up(n, true)
		var low := n in ["laser", "double"]                      # in the air these two shoot at the floor: they are for when it has nobody left
		c = _sung("" if low else "tech", 1.0)
		if low:
			step(120)
		var a := c.whom
		c.call_wait = 999
		var gone := -1
		for i in 420:
			h.safe = 9
			if a:
				a.cooldown = 60
				a.pos.x = 15.1
			c.threat = 9.0
			if n in Arm.GUNS and i % 60 == 0:
				h.gun.rested()
			var d := c.pos.x - h.pos.x
			var gun := n in Arm.GUNS
			pad.x = signf(d) if (absf(d) > (0.25 if low else 4.0 if gun else 1.6) or signf(d) != h.dir and not low) else 0.0
			pad.jump = h.grounded and i % 6 == 0 or (h.air_jumps > 0 and h.vel.y > 0.02 and not h.grounded and h.pos.y > c.pos.y + 2.2)
			pad.jump_held = true
			pad.attack = not gun and not h.grounded and i % 8 == 0
			pad.attack_held = not gun
			pad.shoot = gun and not h.grounded and (h.pos.y < c.pos.y + 1.4 and i % 8 == 0 or low and h.air_jumps == 0 and h.vel.y > -0.05)
			pad.shoot_held = gun and not h.grounded and (h.pos.y < c.pos.y + 1.4 or n == "laser" and h.vel.y < 0.06)
			step()
			if not is_instance_valid(c) or c.dead:
				gone = i
				break
		pad.clear()
		truth("with the %-7s it is gone after %d ticks" % [n, gone], gone > 0)
	h.take_up("katana", true)


# ------------------------------------------------------------------ Rackmother
## One of her blows from so far away, on level ground. grabs: with the hands on her back. she: what she does at each tick, counted from the
## first of the warning; in the hands of the Rackmother it is told how long she has been held (0: she is not).
func _racked(grabs: bool, gap: float, way: float, she: Callable, long := 200) -> Dictionary:
	fresh(12.5, 27.0)
	main.rng.seed = 5
	main.lands = -999
	h.dir = -way
	var m := foe("rack", 12.5 - way * gap, 27.0) as Rackmother
	m.dir = way
	m.threat = 9.0
	m.grabs = grabs
	m.go("chase", "idle")
	var out := {lost = 0.0, hits = 0, perfect = false, what = "", over = -1, held = 0, landed = [], taken = 0.0, broke = -1, again = -1, moved = 0.0, dead = -1, m = m, thrown = 0.0}
	for i in 60:
		if m.begin():
			out.what = m.state
			break
		step()
	var hp := h.hp
	var foe_hp := m.hp
	var t := 0
	for i in 900:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m.st if m.holds else 0, m)
		var was := m.state
		var from := m.pos.x
		step()
		out.perfect = out.perfect or h.edge > 0
		out.held += int(m.holds and main.frozen <= 0)
		if h.hp < hp:
			out.hits += 1
			out.lost += hp - h.hp
			hp = h.hp
		if m.dead:
			out.dead = t
			break
		if m.hp < foe_hp:
			out.landed.append(t)
			out.taken += foe_hp - m.hp
			foe_hp = m.hp
		if m.winding_up() or m.state == "stuck":
			out.moved = maxf(out.moved, absf(m.pos.x - from))
		if out.broke < 0 and m.state == "stagger":
			out.broke = t
		if out.over < 0 and m.state == "rest":
			out.over = t
		if was != m.state and m.winding_up() and t > 30:
			out.again = t
			break
	pad.clear()
	out.thrown = absf(h.pos.x - m.pos.x)
	return out


func _rack() -> void:
	print("\n-- Rackmother")
	h.take_up("katana", true)
	var still := func(_t: int, _held: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for gap: float in [1.0, 2.0, 3.0]:
			var o := _racked(false, gap, way, still)
			truth("rack %+.1f  the bar: whoever stands still is hit %d time for %.0f; she is over it at %d" % [way * gap, o.hits, o.lost, o.over], o.what == "raise" and o.hits == 1 and o.lost == 18.0 and absi(o.over - 69) <= 2)
			var tried := []
			for at: int in [26, 34]:
				o = _racked(false, gap, way, func(t: int, _held: int, _m: Mob) -> void:
					pad.dodge = t == at
					pad.x = -way if t >= at and t < at + 4 else 0.0)
				tried.append(o.lost == 0.0)
			truth("rack %+.1f  rolled through at 26 and at 34: %s" % [way * gap, tried], not false in tried)
		for gap: float in [2.0, 3.0]:
			var o := _racked(false, gap, way, func(t: int, _held: int, _m: Mob) -> void: pad.x = way if t >= 18 and t < 60 else 0.0)
			truth("rack %+.1f  walking out of the bar's way when it glints (%.0f)" % [way * gap, o.lost], o.lost == 0.0)
		var late := _racked(false, 2.0, way, func(t: int, _held: int, _m: Mob) -> void: pad.x = way if t >= 32 and t < 60 else 0.0)
		truth("rack %+.1f  walking at 32 is too late (%.0f)" % [way * 2.0, late.lost], late.lost == 18.0)
		for gap: float in [1.6, 2.2, 3.2]:
			var o := _racked(true, gap, way, still)
			truth("rack %+.1f  the hands: they have her for %d ticks, and then the butt: %d hits, %.0f; she lands %.1f away" % [way * gap, o.held, o.hits, o.lost, o.thrown], o.what == "open" and o.hits == 2 and o.lost == 22.0 and o.held >= Rackmother.HOLD - 2 and o.thrown > 3.0)
			o = _racked(true, gap, way, func(t: int, _held: int, _m: Mob) -> void: pad.x = way if t >= (27 if gap > 2.0 else 17) and t < 60 else 0.0)
			truth("rack %+.1f  she walks out of the shadow in time: nothing (%.0f), and they are stuck until %d" % [way * gap, o.lost, o.over], o.lost == 0.0 and absi(o.over - Rackmother.FREE) <= 2)
			o = _racked(true, gap, way, func(t: int, _held: int, _m: Mob) -> void:
				pad.dodge = t == 42
				pad.x = way if t >= 42 and t < 46 else 0.0)
			truth("rack %+.1f  a roll away at 42: nothing (%.0f)" % [way * gap, o.lost], o.lost == 0.0)
			o = _racked(true, gap, way, func(t: int, _held: int, _m: Mob) -> void:
				pad.dodge = t == 40
				pad.x = -way if t >= 40 and t < 44 else 0.0)
			truth("rack %+.1f  a roll between them to her back at 40: nothing (%.0f), perfect %s" % [way * gap, o.lost, o.perfect], o.lost == 0.0)
			o = _racked(true, gap, way, func(t: int, _held: int, _m: Mob) -> void:
				pad.jump = t == 38
				pad.jump_held = t >= 38 and t < 56)
			truth("rack %+.1f  a jump does not help: %.0f" % [way * gap, o.lost], o.lost == 22.0)
		late = _racked(true, 2.2, way, func(t: int, _held: int, _m: Mob) -> void: pad.x = way if t >= 40 and t < 60 else 0.0)
		truth("rack %+.1f  walking at 40 is too late (%.0f)" % [way * 2.2, late.lost], late.lost == 22.0)
		for q: Array in [[4, 8.0], [10, 8.0], [24, 8.0]]:            # out of the hands by a roll; one that comes too early waits
			var o := _racked(true, 2.2, way, func(_t: int, held: int, _m: Mob) -> void:
				pad.dodge = held > 0 and (held == q[0])
				pad.x = way if held >= q[0] - 1 else 0.0)
			truth("rack %+.1f  held, a roll at %d: she loses %.0f" % [way * 2.2, q[0], o.lost], o.lost == q[1])
		var o := _racked(true, 2.2, way, func(_t: int, held: int, _m: Mob) -> void: pad.attack = held in [12, 20])
		truth("rack %+.1f  held, two blows into the fingers: she loses %.0f, is free after %d, and one of them is worn (%.0f)" % [way * 2.2, o.lost, o.held, o.m.left[o.m.near]], o.lost == 8.0 and o.held < 24 and o.m.left[o.m.near] < Rackmother.HAND and o.landed.size() > 0)
		o = _racked(true, 2.2, way, func(_t: int, held: int, _m: Mob) -> void: pad.attack = held == 12)
		truth("rack %+.1f  one is not enough (%.0f)" % [way * 2.2, o.lost], o.lost == 22.0)
		o = _racked(true, 1.0, way, still)
		truth("rack %+.1f  on her toes: the butt of the bar (%s, %.0f)" % [way, o.what, o.lost], o.what == "butt" and o.lost == 14.0)
		for to: float in [way, -way]:
			o = _racked(true, 1.0, way, func(t: int, _held: int, _m: Mob) -> void:
				pad.dodge = t == 22
				pad.x = to if t >= 22 and t < 26 else 0.0)
			truth("rack %+.1f  a roll %s, 14 ticks after it glints (%.0f)" % [way, "away" if to == way else "past her", o.lost], o.lost == 0.0)
	_rack_punished()
	_rack_struck()
	_rack_places()


## Out of the shadow, and back in while the hands are in the ground.
func _rack_punished() -> void:
	var back := func(t: int, _held: int, m: Mob) -> void:
		var d := m.pos.x - h.pos.x
		if t < 47:
			pad.x = 1.0 if t >= 14 and h.pos.x < 14.7 else 0.0
		else:
			h.edge = 0
			pad.x = signf(d) if absf(d) > 3.0 or h.dir != signf(d) else 0.0
			pad.attack = t % 5 == 0 and absf(d) < 4.2
			pad.attack_held = pad.attack
	for sword: String in Arm.SWORDS:
		h.take_up(sword, true)
		var o := _racked(true, 2.4, 1.0, back, 104)
		truth("rack       with the %-7s: blows at %s, %.0f damage, a hand breaks at %d, she loses %.0f" % [sword, o.landed, o.taken, o.broke, o.lost], o.landed.size() >= 2 and o.taken >= 40.0 and o.lost == 0.0)
	h.take_up("katana", true)
	var o := _racked(true, 2.4, 1.0, back, 104)
	truth("rack       three good blows break it (at %d), and she can be cut through" % o.broke, o.broke > 60 and o.broke < 100 and o.m._hands() == 1)
	o = _racked(true, 2.4, 1.0, func(t: int, _held: int, m: Mob) -> void: pad.x = 1.0 if t >= 14 and t < 50 else 0.0, 190)
	truth("rack       unanswered she is up again, and next it is the bar's turn (%s)" % not o.m.grabs, not o.m.grabs and o.m._hands() == 2 and (o.again < 0 or o.again > 140))


func _rack_struck() -> void:
	fresh(12.5, 27.0)
	var m := foe("rack", 10.0, 27.0) as Rackmother
	m.dir = 1.0
	m.threat = 9.0
	m.go("chase", "idle")
	m.begin()
	step(12)
	var x := m.pos.x
	m.take(24.0, 1.0, 0.3, 0.0, false, true)
	step(20)
	truth("rack       a blow in her warning does not move her (%.2f cells, %s)" % [absf(m.pos.x - x), m.state], m.state == "raise" and absf(m.pos.x - x) < 0.12)
	m.take(67.0, 1.0, 0.3, 0.0, false, false)
	step(2)
	truth("rack       but 91 in one warning bring her to her knees (%s, %s)" % [m.state, m.open()], m.state == "stagger" and m.open())
	fresh(12.5, 27.0)
	m = foe("rack", 8.0, 27.0) as Rackmother
	m.dir = 1.0
	m.go("chase", "idle")
	var was := m.hp
	m.pricked(10.0, -1.0, m.middle(), PI, 0.0, false)
	var front := was - m.hp
	was = m.hp
	m.pricked(10.0, 1.0, m.middle(), 0.0, 0.0, false)
	truth("rack       a small shot of 10 does %.1f into her hands and %.1f into her back" % [front, was - m.hp], absf(front - 10.0 * Rackmother.PALMS) < 0.01 and absf(was - m.hp - 10.0) < 0.01)
	fresh(12.5, 27.0)
	main.met.erase("rack")
	m = foe("rack", 10.0, 27.0) as Rackmother
	m.news = true
	m.dir = 1.0
	m.threat = 9.0
	m.go("chase", "idle")
	m.begin()
	step(12)
	m.take(100.0, 1.0, 0.1, 0.0, false, true)
	h.safe = 99
	step(60)
	truth("rack       only the first one of a run lets go all the same, and the bar is not all there is to see (%s, met %s)" % [m.state, main.met.has("rack")], not main.met.has("rack") and m.state in ["swing", "rest"])
	m.hp = m.hp_max
	var saw := []
	for i in 400:                                             # she stands before her and strikes without a pause
		h.safe = 99
		h.pos = Vector2(m.pos.x + 1.3, 27.0)
		if i % 12 == 0 and not m.dead:
			m.hp = maxf(m.hp, 60.0)
			m.take(24.0, -1.0, 0.1, 0.0, false, false)
		step()
		if not m.state in saw:
			saw.append(m.state)
		if m.state == "stuck":
			break
	truth("rack       struck without a pause the first one still shows her hands: %s, met %s" % [saw, main.met.has("rack")], "grab" in saw and not "stagger" in saw and main.met.has("rack"))
	fresh(12.5, 27.0)
	m = foe("rack", 10.0, 27.0) as Rackmother
	m.dir = 1.0
	m.threat = 9.0
	m.grabs = true
	m.go("chase", "idle")
	m.begin()
	step(12)
	m.take(100.0, 1.0, 0.1, 0.0, false, true)
	h.safe = 99
	step(4)
	truth("rack       hands that open come down whatever happens, later ones too (%s)" % m.state, m.state == "open")
	var gone := []
	for shot in [false, true]:                                # behind her palms she comes faster
		fresh(18.0, 27.0)
		m = foe("rack", 6.0, 27.0) as Rackmother
		m.dir = 1.0
		m.go("chase", "idle")
		for i in 90:
			m.threat = 9.0
			if shot and i % 10 == 0:
				m.pricked(1.0, -1.0, m.middle(), PI, 0.0, false)
			step()
		gone.append(m.pos.x - 6.0)
	truth("rack       who shoots at her has her there sooner: %.1f cells instead of %.1f in 90 ticks" % [gone[1], gone[0]], gone[1] > gone[0] * 1.45)
	fresh(12.5, 27.0)
	m = foe("rack", 10.0, 27.0) as Rackmother
	step(3)
	for n in 2:
		m._shatters(m._first_hand())
		step(20)
		m.go("chase", "idle")
	m.dir = 1.0
	m.turn = 0
	m.grabs = true
	m.butted = true
	h.pos = Vector2(12.4, 27.0)
	step(1)
	var yes := m.begin()
	truth("rack       both hands gone: she goes on with the bar (%s, %s)" % [yes, m.state], yes and m.state == "raise" and m._hands() == 0)
	main.gore.clear()
	m.sure = true
	m.take(9999.0, 1.0, 0.2, 0.0, false, true)
	truth("rack       and leaves %d pieces, no hand among them" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() == Art.chunks["rack"].size() - 2)
	step(60)
	fresh(12.5, 27.0)
	m = foe("rack", 10.4, 27.0) as Rackmother                 # she dies while she holds somebody
	m.dir = 1.0
	m.threat = 9.0
	m.grabs = true
	m.go("chase", "idle")
	m.begin()
	for i in 140:
		step()
		if m.holds and m.st == 10:
			break
	var held := m.holds
	m.sure = true
	m.take(9999.0, 1.0, 0.2, 0.0, false, true)
	step(40)
	truth("rack       she is cut down with somebody in her hands (%s): who is free again (%s) and stands (%.2f)" % [held, h.state == Hero.S.MOVE, h.pos.y], held and h.state == Hero.S.MOVE and absf(h.pos.y - 27.0) < 0.05)


## Edges and walls: the hands need floor to come down on, and nobody is thrown off it.
func _rack_places() -> void:
	fresh(40.0, 20.0)
	var edge: float = 40.0 - (foe("rack", 40.0, 20.0) as Rackmother).clear_run(-1.0, 20.0)
	for q: Array in [["an edge", edge + 1.9, 20.0, -1.0, 2.0], ["a wall", 67.0, 34.0, 1.0, 2.2]]:
		fresh(q[1] + q[3] * q[4], q[2])
		var m := foe("rack", q[1], q[2]) as Rackmother
		m.dir = q[3]
		m.threat = 9.0
		m.grabs = true
		m.go("chase", "idle")
		h.pos = Vector2(q[1] + q[3] * q[4], q[2])
		h.last = h.pos
		step(1)
		m.cooldown = 0
		m.global_cd = 0
		m.begin()
		var hp := h.hp
		var what := m.state
		var foot := h.pos.y
		for i in 130:
			step()
		truth("rack       near %s she takes the bar (%s), stays where there is floor (%.2f), and throws nobody off it (she loses %.0f and stands at %.2f)" % [q[0], what, m.pos.y, hp - h.hp, h.pos.y], what == "raise" and absf(m.pos.y - q[2]) < 0.1 and absf(h.pos.y - foot) < 0.1)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ the Backstreet Ronin
## One cut from so far away, on level ground, after so long a wait. she: what she does at each tick, counted from the glint: it comes 25 ticks before
## the cut, so the sinking lies before 0. Returns what came of it.
func _drawn(gap: float, way: float, wait: int, she: Callable, long := 170) -> Dictionary:
	fresh(12.5, 27.0)
	main.rng.seed = 5
	main.lands = -999
	h.dir = -way
	var m := foe("ronin", 12.5 - way * gap, 27.0) as Ronin
	m.dir = way
	m.threat = 9.0
	m.go("chase", "idle")
	var out := {lost = 0.0, hits = 0, perfect = false, dead = -1, flinched = 999, taken = 0.0, landed = [], again = -1, went = 0.0, over = -1, kept = true, bad = 0, cut = false, broke = -1, behind = false, past = 0.0}
	var began := false
	for i in 60:
		if m.begin():
			began = true
			break
		step()
	if not began:
		return out
	m.still = wait
	var from := m.pos.x
	var hp := h.hp
	var foe_hp := m.hp
	var t := Ronin.GLINT - wait - Ronin.SINK
	for i in 700:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m)
		var was := m.state
		step()
		out.perfect = out.perfect or h.edge > 0
		if h.hp < hp:
			out.hits += 1
			out.lost += hp - h.hp
			hp = h.hp
		if m.dead:
			out.dead = t
			break
		if m.hp < foe_hp:
			out.landed.append(t)
			out.taken += foe_hp - m.hp
			foe_hp = m.hp
		if m.state == "flinch" and out.flinched == 999:
			out.flinched = t
		if m.state == "stagger" and out.broke < 0:
			out.broke = t
		if not out.cut and m.dir != way:
			out.kept = false
		out.cut = out.cut or m.state == "cut"
		out.bad += int(m.state == "sheathe" and m.sprite.clip.name in ["hurt", "hurt2"])
		if was == "cut" and m.state == "sheathe":
			out.went = absf(m.pos.x - from)
			out.behind = (m.pos.x - h.pos.x) * way > 0.0
			out.past = absf(m.pos.x - h.pos.x)
		if m.state == "rest" and out.over < 0:
			out.over = t
		if was != "sink" and m.state == "sink":
			out.again = t
			break
	pad.clear()
	return out


func _ronin() -> void:
	print("\n-- Backstreet Ronin")
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for gap: float in [1.2, 2.5, 4.0, 5.0, 6.0]:
			for wait: int in Ronin.STILL:
				var o := _drawn(gap, way, wait, still)
				truth("ronin %+.1f after %d  whoever stands still is hit %d time for %.0f; he goes %.2f, ends %.1f behind her (%s) and is done at %d" % [way * gap, wait, o.hits, o.lost, o.went, o.past, o.behind, o.over],
					o.hits == 1 and o.lost == 22.0 and absf(o.went - clampf(gap + Ronin.PAST, 3.4, Ronin.STEP * Ronin.CUT)) < 0.2 and o.kept and (o.behind or gap > 4.5) and absi(o.over - Ronin.GLINT - Ronin.CUT - Ronin.AWAY) <= 4)
				var tried := []
				for at: int in ([14, 17, 20, 23] if gap < 3.0 else [17, 20, 23, 25]):        # through him, at the last moment
					o = _drawn(gap, way, wait, func(t: int, _m: Mob) -> void:
						pad.dodge = t == at
						pad.x = -way if t >= at and t < at + 4 else 0.0)
					tried.append(o.lost == 0.0 and (o.perfect or gap < 1.5))          # from close by she is behind him before the blade moves
				truth("ronin %+.1f after %d  rolled through him that late: never hurt, always perfect %s" % [way * gap, wait, tried], not false in tried)
				var over := []
				for at: int in [13, 15, 17]:
					o = _drawn(gap, way, wait, func(t: int, _m: Mob) -> void:
						pad.jump = t == at
						pad.jump_held = t >= at and t < at + 14)
					over.append(o.lost)
				truth("ronin %+.1f after %d  jumped over at 13, 15, 17 after the glint: %s lost" % [way * gap, wait, over], over == [0.0, 0.0, 0.0])
		for q: Array in [[-31, 46, 1.5], [-26, 46, 2.0], [-20, 46, 3.0], [-14, 30, 1.5]]:      # through him while he only stands there: he turns with her, and she cannot roll again before it glints
			var early := _drawn(q[2], way, q[1], func(t: int, _m: Mob) -> void:
				pad.dodge = t == q[0]
				pad.x = -way if t >= q[0] and t < q[0] + 4 else 0.0)
			truth("ronin %+.1f  rolled through him %d ticks too early: he turns with her (%s) and she is hit for %.0f" % [way * q[2], -q[0], not early.kept, early.lost], early.lost == 22.0 and not early.kept)
			var twice := _drawn(q[2], way, q[1], func(t: int, m: Mob) -> void:
				pad.dodge = t == q[0] or (m.state == "still" and t > q[0] + 12 and m.st == (m as Ronin).still - 6)
				pad.x = -way if t >= q[0] and t < q[0] + 4 else (way if pad.dodge else 0.0))
			truth("ronin %+.1f  but the roll she still has for the cut itself saves her (%.0f)" % [way * q[2], twice.lost], twice.lost == 0.0)
		var o := _drawn(3.0, way, 46, func(t: int, _m: Mob) -> void:
			pad.jump = t == -8
			pad.jump_held = t >= -8 and t < 4)
		truth("ronin %+.1f  a jump before the glint comes down into the cut (%.0f)" % [way * 3.0, o.lost], o.lost == 22.0)
		o = _drawn(3.0, way, 46, func(t: int, _m: Mob) -> void: pad.jump = t == 22)
		truth("ronin %+.1f  a hop at 22 is too late and too low (%.0f)" % [way * 3.0, o.lost], o.lost == 22.0)
		o = _drawn(2.0, way, 46, func(t: int, m: Mob) -> void: pad.x = -way if (h.pos.x - m.pos.x) * way > -1.4 and t > -30 and t < 0 else 0.0)
		truth("ronin %+.1f  walking past him while he stands: he turns with her (%s) and she is hit for %.0f" % [way * 2.0, not o.kept, o.lost], o.lost == 22.0 and not o.kept)
		o = _drawn(1.5, way, 46, func(t: int, _m: Mob) -> void: pad.x = -way if t >= 3 and t < 26 else 0.0)
		truth("ronin %+.1f  running past him once it has glinted: he cuts where she was (%.0f)" % [way * 1.5, o.lost], o.lost == 0.0 and o.cut and o.kept)
	_ronin_struck()
	_ronin_punished()
	_ronin_places()


## In the sinking any blow costs him his stance. Afterwards none does, but 60 damage bring him down.
func _ronin_struck() -> void:
	for at: int in [-33, -28, -23]:
		var o := _drawn(2.0, 1.0, 46, func(t: int, m: Mob) -> void:
			if t == at: m.take(9.0, 1.0, 0.1, 0.0, false, false))
		truth("ronin       a small blow %d ticks before the glint costs him his stance (flinch at %d, no cut: %s)" % [-at, o.flinched, not o.cut], o.flinched == at and not o.cut and o.lost == 0.0)
	for at: int in [-12, 5, 20]:
		var o := _drawn(2.0, 1.0, 46, func(t: int, m: Mob) -> void:
			if t == at: m.take(25.0, 1.0, 0.1, 0.0, false, true))
		truth("ronin       a big one of 25 at %d does not move him (%.0f)" % [at, o.lost], o.flinched == 999 and o.cut and o.lost == 22.0)
	var o := _drawn(2.0, 1.0, 46, func(t: int, m: Mob) -> void:
		if t in [-12, 0, 12]: m.take(21.0, -1.0, 0.1, 0.0, false, false))
	truth("ronin       but 63 damage while he stands still break him (at %d), and he can be cut through" % o.broke, o.broke >= 12 and not o.cut and o.lost == 0.0)
	truth("ronin       and he lives: his steel arm takes the better part of them (%.1f of 63 come through)" % o.taken, absf(o.taken - 63.0 * Ronin.STEEL) < 0.1 and o.dead < 0)
	o = _drawn(2.0, 1.0, 46, func(t: int, m: Mob) -> void:
		if t == 0: m.take(20.0, 1.0, 0.1, 0.0, false, false))
	truth("ronin       from behind nothing stops a blow (%.0f of 20)" % o.taken, o.taken == 20.0)
	main.met.erase("ronin")
	o = _drawn(2.0, 1.0, 46, func(t: int, m: Mob) -> void:
		if t == -34: m.news = true
		if t in [-30, -12, 0]: m.take(18.0, 1.0, 0.1, 0.0, false, false))
	truth("ronin       only the first one of a run lets go all the same (%.0f), and then she has seen it (%s)" % [o.lost, main.met.has("ronin")], o.lost == 22.0 and main.met.has("ronin"))


## Her time is while he puts the blade away.
func _ronin_punished() -> void:
	for gap: float in [1.6, 2.5, 4.0, 5.5]:
		for at: int in [17, 23]:
			var o := _drawn(gap, 1.0, 46, func(t: int, m: Mob) -> void:
				pad.dodge = t == at
				pad.x = -1.0 if t >= at and t < at + 4 else 0.0
				if t >= at + 15:
					_goes_for(t, m, 4.4 if h.edge > 0 else 3.0))
			truth("ronin %.1f   rolled through at %d, and struck: blows at %s, %s, never hurt (%.0f), %d wrong drawings" % [gap, at, o.landed, "gone at %d" % o.dead if o.dead > 0 else "%.0f damage" % o.taken, o.lost, o.bad],
				o.lost == 0.0 and (o.dead > 0 or o.taken >= 85.0) and o.bad == 0)
	for gap: float in [2.5, 4.0]:
		var o := _drawn(gap, 1.0, 46, func(t: int, m: Mob) -> void:
			pad.jump = t == 15
			pad.jump_held = t >= 15 and t < 27
			if t >= 34:
				_goes_for(t, m, 2.8))
		var inside: int = o.landed.filter(func(t: int) -> bool: return t <= Ronin.GLINT + Ronin.CUT + Ronin.AWAY + 4).size()
		truth("ronin %.1f   jumped over, and struck: %d of the blows at %s while he puts it away, %s, never hurt (%.0f)" % [gap, inside, o.landed, "gone at %d" % o.dead if o.dead > 0 else "%.0f damage" % o.taken, o.lost], inside >= 2 and o.lost == 0.0 and o.bad == 0)
	for sword: String in Arm.SWORDS:
		h.take_up(sword, true)
		var o := _drawn(4.0, 1.0, 46, func(t: int, m: Mob) -> void:
			pad.dodge = t == 20
			pad.x = -1.0 if t >= 20 and t < 24 else 0.0
			h.edge = 0
			if t >= 36:
				_goes_for(t, m, 2.8))
		var inside: int = o.landed.filter(func(t: int) -> bool: return t <= Ronin.GLINT + Ronin.CUT + Ronin.AWAY + 4).size()
		truth("ronin       with the %-7s and no perfect roll: %d blows while he puts it away, at %s, lost %.0f" % [sword, inside, o.landed, o.lost], inside >= 1 and o.lost == 0.0 and o.bad == 0)
	h.take_up("katana", true)


## She runs after him and strikes when he is near enough.
func _goes_for(t: int, m: Mob, near: float) -> void:
	var d := m.pos.x - h.pos.x
	pad.x = signf(d) if absf(d) > minf(near, 2.4) or h.dir != signf(d) else 0.0
	pad.attack = t % 5 == 0 and absf(d) < near
	pad.attack_held = pad.attack


## Edges, walls, and floors that are too short for him.
func _ronin_places() -> void:
	fresh(44.0, 20.0)
	var m := foe("ronin", 40.5, 20.0) as Ronin                 # an edge a few cells behind her
	m.dir = -1.0
	h.pos = Vector2(38.6, 20.0)
	h.last = h.pos
	m.threat = 9.0
	m.go("chase", "idle")
	step()
	m.cooldown = 0
	m.global_cd = 0
	var edge := absf(m.clear_run(-1.0, 9.0, Ronin.EDGE))
	var yes := m.begin()
	truth("ronin       near an edge he draws only with three cells of floor (%s with %.2f)" % [yes, edge], yes == (edge >= Ronin.LEAST) and (not yes or m.room_ahead <= edge + 0.001))
	for i in 300:
		h.safe = 99
		h.pos = Vector2(38.6, 20.0)
		m.threat = 9.0
		step()
		if absf(m.pos.y - 20.0) > 0.1:
			break
	truth("ronin       and he stays on his floor (%.2f, %.2f)" % [m.pos.x, m.pos.y], absf(m.pos.y - 20.0) < 0.1)
	for y in range(29, 34):                                   # her back to a wall, and he stands close: he makes himself room
		main.level.stands[Vector2i(70, y)] = true
	fresh(69.2, 34.0)
	m = foe("ronin", 67.6, 34.0) as Ronin
	m.dir = 1.0
	m.threat = 9.0
	m.go("chase", "idle")
	var hp := h.hp
	var drew := -1
	for i in 300:
		h.pos.x = 69.2
		step()
		if m.state == "sink" and drew < 0:
			drew = i
		if m.state == "sheathe":
			break
	truth("ronin       her back to the wall: he steps back, draws after %d ticks, and the wall stops him (%.2f, she loses %.0f)" % [drew, m.pos.x, hp - h.hp], drew >= 0 and hp - h.hp == 22.0 and m.pos.x < 70.0)
	for y in range(29, 34):
		main.level.stands.erase(Vector2i(70, y))
	var long := [0, 0]
	var row := 0
	var most := 0
	var last := 0
	fresh(12.5, 27.0)
	m = foe("ronin", 8.0, 27.0) as Ronin
	for i in 60:
		var w := m.picks()
		m.draws(w)
		long[Ronin.STILL.find(w)] += 1
		row = row + 1 if w == last else 1
		last = w
		most = maxi(most, row)
	truth("ronin       short and long pauses: %s, never more than %d of a kind in a row" % [long, most], long[0] > 15 and long[1] > 15 and most == 2)
	fresh(12.5, 27.0)
	m = foe("ronin", 14.0, 27.0) as Ronin
	step(2)
	m.hp = 5.0
	m.take(20.0, 1.0, 0.2, 0.0, false, true)
	step(2)
	truth("ronin       cut down he leaves %d pieces" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() >= Art.chunks["ronin"].size())


## A flat cart stands on the rails, one row high and eight cells long. Wherever she waits, on it or beside it, he comes to her and draws.
func _ronin_steps() -> void:
	var cart: Array[Vector2i] = []
	for x in range(10, 18):
		cart.append(Vector2i(x, 26))
		main.level.stands[Vector2i(x, 26)] = true
	for way: float in [1.0, -1.0]:
		for q: Array in [[14.0, 26.0, 8.0, 27.0], [17.4, 26.0, 8.0, 27.0], [10.5, 26.0, 5.0, 27.0], [21.0, 27.0, 15.0, 26.0], [23.5, 27.0, 13.0, 26.0], [20.0, 27.0, 7.5, 27.0]]:
			var her := Vector2(q[0] if way > 0.0 else 28.0 - q[0], q[1])
			var him := Vector2(q[2] if way > 0.0 else 28.0 - q[2], q[3])
			fresh(her.x, her.y)
			h.pos = her
			h.last = her
			main.rng.seed = 5
			var m := foe("ronin", him.x, him.y) as Ronin
			m.dir = way
			var hp := h.hp
			var drew := -1
			var inside := 0
			for i in 420:
				h.pos.x = her.x if hp == h.hp else h.pos.x
				m.threat = 9.0
				step()
				if m.state == "sink" and drew < 0:
					drew = i
				inside += int(cart.has(Vector2i(floori(m.pos.x), floori(m.pos.y - 0.1))))
				if m.state == "rest":
					break
			var on := absf(main.level.floor_below(m.pos.x, m.pos.y - 0.3) - m.pos.y) < 0.05
			truth("ronin       she waits at %.1f,%.0f, he comes from %.1f,%.0f over a cart one row high: draws after %d ticks, she loses %.0f; he stands on a floor (%s) and never in the cart (%d)" % [her.x, her.y, him.x, him.y, drew, hp - h.hp, on, inside],
				drew >= 0 and drew < 300 and hp - h.hp == 22.0 and on and inside == 0)
			for how: String in ["roll", "jump"]:                     # and the same answers as on flat ground, at the same moments
				var lost := []
				for at: int in ([17, 20] if how == "roll" else [13, 16]):
					fresh(her.x, her.y)
					h.pos = her
					h.last = her
					main.rng.seed = 5
					m = foe("ronin", him.x, him.y) as Ronin
					m.dir = way
					hp = h.hp
					for i in 420:
						m.threat = 9.0
						var t := m.st - m.still + Ronin.GLINT if m.state == "still" else -1
						if main.frozen <= 0:
							pad.dodge = how == "roll" and t == at
							pad.x = -way if pad.dodge else 0.0
							pad.jump = how == "jump" and t == at
							pad.jump_held = how == "jump" and t >= at or (pad.jump_held and m.state == "cut" and m.st < 4)
						step()
						if m.state == "rest":
							break
					lost.append(hp - h.hp)
				truth("ronin       she waits at %.1f,%.0f, he comes from %.1f,%.0f: a %s saves her (%s)" % [her.x, her.y, him.x, him.y, how, lost], lost == [0.0, 0.0])
	pad.clear()
	for c in cart:
		main.level.stands.erase(c)


# ------------------------------------------------------------------ Glass Duelist
## One lunge from so far away, on level ground. she: what the hero does at each tick, counted from the first drawing of the kneel.
func _fenced(gap: float, way: float, she: Callable, long := 190, x := 12.5, y := 27.0) -> Dictionary:
	fresh(x, y)
	main.rng.seed = 5
	main.lands = -999
	h.dir = -way
	var m := foe("duelist", x - way * gap, y) as Duelist
	m.greeted = true
	m.dir = way
	m.threat = 9.0
	m.go("chase", "guard")
	var out := {lost = 0.0, hits = 0, perfect = false, began = false, over = -1, dead = -1, flinched = -1, taken = 0.0, landed = [], again = -1, went = 0.0, kept = true, end = 0.0, stuck = 0, ledge = 99.0, m = m}
	step()
	m.cooldown = 0
	m.global_cd = 0
	out.began = m.begin()
	if not out.began:
		return out
	var lane := m.strike_at
	var start := m.pos.x
	var hp := h.hp
	var foe_hp := m.hp
	var t := 0
	for i in 900:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m)
		var was := m.state
		step()
		out.perfect = out.perfect or h.edge > 0
		if h.hp < hp:
			out.hits += 1
			out.lost += hp - h.hp
			hp = h.hp
		if m.dead:
			out.dead = t
			break
		if m.hp < foe_hp:
			out.landed.append(t)
			out.taken += foe_hp - m.hp
			foe_hp = m.hp
		if m.state == "flinch" and out.flinched < 0:
			out.flinched = t
		if m.state == "aim" and t <= Duelist.WIND and m.strike_at != lane:
			out.kept = false
		if was == "lunge" and m.state == "stuck":
			out.went = absf(m.pos.x - start)
			out.end = absf(m.pos.x + way * Duelist.REACH - (lane.end.x if way > 0.0 else lane.position.x))
			out.stuck = t
		if m.state == "rest" and out.over < 0:
			out.over = t
		if was != "aim" and m.state == "aim" and t > 40:
			out.again = t
			break
	pad.clear()
	return out


func _duelist() -> void:
	print("\n-- Glass Duelist")
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for gap: float in [0.9, 2.0, 3.0, 4.5, 6.0]:
			var o := _fenced(gap, way, still)
			truth("duelist %+.1f  whoever stands still is hit %d time for %.0f; she goes %.2f, her point ends %.3f from the end of the line, she stands again at %d" % [way * gap, o.hits, o.lost, o.went, o.end, o.over],
				o.hits == 1 and o.lost == 15.0 and absf(o.went - Duelist.RUN) < 0.04 and o.end < 0.04 and absi(o.over - (Duelist.WIND + Duelist.LIVE + Duelist.STUCK + Duelist.UP)) <= 3 and o.kept)
			var tried := []
			for at: int in [30, 33, 36]:                         # 15 ticks after the glint, and later
				o = _fenced(gap, way, func(t: int, _m: Mob) -> void:
					pad.dodge = t == at
					pad.x = -way if t >= at and t < at + 4 else 0.0)
				tried.append(o.lost == 0.0 and (o.perfect or gap < 2.5))        # from close by she is behind her before the blade moves
			truth("duelist %+.1f  rolled through her at 30, 33 and 36: never hurt, always perfect %s" % [way * gap, tried], not false in tried)
			tried = []
			for at: int in [30, 32]:
				o = _fenced(gap, way, func(t: int, _m: Mob) -> void:
					pad.jump = t == at
					pad.jump_held = t >= at and t < at + 14)
				tried.append(o.lost)
			truth("duelist %+.1f  a leap 15 ticks after the glint, and two later, goes over the needle %s" % [way * gap, tried], tried == [0.0, 0.0])
		for gap: float in [5.0, 6.0]:
			var o := _fenced(gap, way, func(t: int, _m: Mob) -> void: pad.x = way if t >= 15 and t < 60 else 0.0)
			truth("duelist %+.1f  walking out at the far end of the line as soon as she kneels: nothing lost (%.0f)" % [way * gap, o.lost], o.lost == 0.0)
		var late := _fenced(4.5, way, func(t: int, _m: Mob) -> void: pad.x = way if t >= 30 and t < 60 else 0.0)
		truth("duelist %+.1f  walking at the glint is too late (%.0f)" % [way * 4.5, late.lost], late.lost == 15.0)
		late = _fenced(4.5, way, func(t: int, _m: Mob) -> void:
			pad.jump = t == 6
			pad.jump_held = t >= 6 and t < 18)
		truth("duelist %+.1f  so is a leap at the kneel: she comes down on it (%.0f)" % [way * 4.5, late.lost], late.lost == 15.0)
		late = _fenced(4.5, way, func(t: int, _m: Mob) -> void:
			pad.dodge = t == 2
			pad.x = way if t >= 2 and t < 6 else 0.0)
		truth("duelist %+.1f  a roll at the kneel, away from her, is out of it (%.0f)" % [way * 4.5, late.lost], late.lost == 0.0)
	_duelist_struck()
	_duelist_punished()
	_duelist_places()
	h.take_up("katana", true)


## Until the glint any blow stops her, afterwards none. Stuck she is weak behind and above, and stays where she is.
func _duelist_struck() -> void:
	for at: int in [3, 9, 13]:
		var o := _fenced(2.2, 1.0, func(t: int, m: Mob) -> void:
			if t == at: m.take(9.0, 1.0, 0.1, 0.0, false, false), 60)
		truth("duelist    a small blow after %2d ticks stops her (flinch at %d), and no blade comes (%.0f)" % [at, o.flinched, o.lost], o.flinched >= 0 and o.lost == 0.0)
	main.met.erase("duelist")
	var first := _fenced(2.2, 1.0, func(t: int, m: Mob) -> void:
		if t == 1: m.news = true
		if t == 9: m.take(9.0, 1.0, 0.1, 0.0, false, false), 60)
	truth("duelist    only the first one of a run lets go all the same (%.0f), and then she has been seen (%s)" % [first.lost, main.met.has("duelist")], first.lost == 15.0 and main.met.has("duelist"))
	for at: int in [17, 30]:
		var o := _fenced(3.0, 1.0, func(t: int, m: Mob) -> void:
			if t == at: m.take(20.0, 1.0, 0.1, 0.0, false, true), 60)
		truth("duelist    a big one after %2d does not (%.0f)" % [at, o.lost], o.lost == 15.0 and o.flinched < 0)
	var down := _fenced(3.0, 1.0, func(t: int, m: Mob) -> void:
		if t in [18, 24]: m.take(26.0, 1.0, 0.1, 0.0, false, false), 60)
	truth("duelist    but two of 26 in the warning bring her to her knees (%s, %.0f)" % [down.m.state, down.lost], down.m.state == "stagger" and down.m.open() and down.lost == 0.0)
	for q: Array in [["from the front", 1.0, 0.0, 1.0], ["from behind", -1.0, 0.0, 1.5], ["from above", 0.6, -2.0, 1.5]]:
		fresh(20.0, 27.0)
		var m := foe("duelist", 14.0, 27.0) as Duelist
		m.dir = 1.0
		m.go("stuck", "stuck")
		step(3)
		h.pos = m.pos + Vector2(q[1] * 1.4, q[2])
		var was := m.hp
		var at := m.pos.x
		m.take(20.0, -q[1], 0.3, 0.0, false, false)
		var lost := was - m.hp
		step(12)
		truth("duelist    stuck, a blow of 20 %-14s takes %.0f; she does not turn and stays where she is (%.2f, %s)" % [q[0], lost, absf(m.pos.x - at), m.state], absf(lost - 20.0 * q[3]) < 0.01 and absf(m.pos.x - at) < 0.03 and m.state == "stuck" and m.dir == 1.0)


## Rolled through, she strikes while the blade is in the floor. A perfect roll makes the first of them the cut straight through.
func _duelist_punished() -> void:
	for gap: float in [2.0, 3.5, 5.5]:
		for at: int in [30, 34]:
			var o := _fenced(gap, 1.0, func(t: int, m: Mob) -> void:
				pad.dodge = t == at
				pad.x = -1.0 if t >= at and t < at + 4 else 0.0
				if t >= at + 15:
					var d := m.pos.x - h.pos.x
					pad.x = signf(d) if absf(d) > 2.4 or h.dir != signf(d) else 0.0
					pad.attack = t % 5 == 0 and absf(d) < (4.4 if h.edge > 0 else 3.2))
			truth("duelist %.1f  rolled through at %d, and struck: blows at %s, %s, never hurt (%.0f)" % [gap, at, o.landed, "gone at %d" % o.dead if o.dead > 0 else "%.0f damage" % o.taken, o.lost],
				o.lost == 0.0 and (o.dead > 0 or o.taken >= 75.0))
	for sword: String in Arm.SWORDS:                          # without the great cut: over her with a leap, and then the chain
		h.take_up(sword, true)
		var o := _fenced(3.5, 1.0, func(t: int, m: Mob) -> void:
			pad.jump = t == 31
			pad.jump_held = t >= 31 and t < 45
			h.edge = 0
			if t >= 50:
				var d := m.pos.x - h.pos.x
				pad.x = signf(d) if absf(d) > 2.0 or h.dir != signf(d) else 0.0
				pad.attack = t % 6 == 0 and absf(d) < 3.0
				pad.attack_held = pad.attack)
		var inside: int = o.landed.filter(func(t: int) -> bool: return t < 40 + 8 + 48 + 12).size() + int(o.dead > 0 and o.dead < 108)
		truth("duelist    with the %-7s, over her with a leap: %s of it while she is stuck, blows at %s, %s, lost %.0f" % [sword, inside, o.landed, "gone at %d" % o.dead if o.dead > 0 else "%.0f damage" % o.taken, o.lost], inside >= 1 and o.lost == 0.0)
	h.take_up("katana", true)


## Walls, edges, the greeting, and what is left of her.
## The first one of a run, under fire from the moment she bows: nobody kills her before she has shown her lunge, and then anybody can.
func _duelist_first() -> void:
	for q: Array in [["far off", 22.0, false], ["on the other side of a gap", 19.0, true]]:
		for hard: float in [9.0, 75.0]:
			fresh(12.5, 27.0)
			main.met.clear()
			main.lands = -999
			var m := foe("duelist", q[1], 27.0) as Duelist
			m.news = true
			m.dir = -1.0
			var lunged := -1
			var her := 12.5
			for i in 700:
				h.safe = 9
				h.pos = Vector2(her, 27.0)
				h.grounded = true
				if q[2]:                                       # she is always out of reach, whatever the Duelist does
					her = m.pos.x - 8.5
				if m.state != "patrol" and m.state != "" and i % (5 if hard < 20.0 else 40) == 0:
					if hard < 20.0:
						m.pricked(hard, 1.0, m.middle(), 0.0, 0.0, false)
					else:
						m.take(hard, 1.0, 0.1, 0.0, false, true)
				if m.dead:
					break
				if m.state == "lunge" and lunged < 0:
					lunged = i
				step()
			truth("duelist    the first one, shot at with %2.0f by somebody %s: lunges after %d ticks, and then she dies: %s" % [hard, q[0], lunged, m.dead], lunged > 0 and m.dead)
	for way: float in [1.0, -1.0]:                                # a wall shuts in her line while she aims: her blade sticks in it, deep
		fresh(14.0 + way * 3.2, 27.0)
		main.lands = -999
		var d := foe("duelist", 14.0 - way * 2.0, 27.0) as Duelist
		d.dir = way
		d.threat = 9.0
		d.go("chase", "idle")
		var begun := d.begin()
		step(4)
		var c := foe("clerk", 14.0 - way * 6.0, 27.0) as Clerk
		c.meek = true
		var at := floori(14.0 + way * 1.5)
		Barrier.call_up(main, c, at, 27.0, way, 4)
		step(4)
		for w: Barrier in main.walls:
			w.shuts()
		for i in 90:
			h.safe = 9
			if d.state == "stuck":
				break
			step()
		truth("duelist    (%+d) a wall shuts while she aims (%s): she sticks in it (%s, %s), before it at %.1f of %.1f" % [way, begun, d.state, d.into_wall, d.pos.x, at + 0.5], begun and d.state == "stuck" and d.into_wall and (at + 0.5 - d.pos.x) * way > 0.0)
	fresh(12.5, 27.0)
	main.hud.began = h.pos.x                                    # parts that ran before may have left her somewhere else
	main.hud.moved = false
	main.hud._process(0.02)
	var still: bool = main.hud.moved
	var m := foe("duelist", 18.0, 27.0)
	m.threat = 5.0
	main.hud._process(0.02)
	truth("duelist    the title goes as soon as somebody has seen her (%s, %s)" % [still, main.hud.moved], not still and main.hud.moved)
	fresh(12.5, 27.0)


func _duelist_places() -> void:
	_duelist_first()
	var o := _fenced(2.4, 1.0, func(_t: int, _m: Mob) -> void: pass, 190, 68.8, 34.0)      # a wall behind the hero
	var m: Duelist = o.m
	var wall: float = main.level.first_solid(Vector2(68.8, 33.7), Vector2(1, 0)).x
	truth("duelist    the wall stops her point (goes %.2f, %.2f from it, costs %.0f), and there she tugs until %d" % [o.went, wall - 66.4 - o.went - Duelist.REACH, o.lost, o.over],
		o.lost == 15.0 and wall - 66.4 - o.went - Duelist.REACH > -0.01 and wall - 66.4 - o.went - Duelist.REACH < 0.2 and absi(o.over - (48 + Duelist.DEEP + Duelist.UP)) <= 3)
	o = _fenced(3.5, -1.0, func(_t: int, _m: Mob) -> void: pass, 190, 33.0, 20.0)          # an edge a few cells behind the hero
	m = o.m
	truth("duelist    near an edge she begins (%s), goes %.2f, stays on her floor, and there is floor under her point (%.2f)" % [o.began, o.went, main.level.floor_below(m.pos.x - 1.45, 19.5)],
		o.began and o.went < Duelist.RUN and absf(m.pos.y - 20.0) < 0.1 and absf(main.level.floor_below(m.pos.x - 1.45, 19.5) - 20.0) < 0.1)
	for gap: float in [3.4, 5.6, 6.4]:                       # nobody is thrown off
		o = _fenced(gap, 1.0, func(_t: int, _m: Mob) -> void: pass, 190, 52.0, 19.0)
		truth("duelist    whoever is hit %.1f from her at an edge stays up there (%.1f, lost %.0f)" % [gap, h.pos.y, o.lost], o.lost == 15.0 and absf(h.pos.y - 19.0) < 0.2)
	fresh(12.5, 27.0)                                         # she greets, once, keeps her distance, and never leaves it for long
	m = foe("duelist", 5.5, 27.0) as Duelist
	m.dir = 1.0
	var greets := 0
	var near := 0
	var warns := 0
	var state_ := ""
	for i in 1500:
		h.safe = 9
		h.pos.x = 14.5
		m.hp = m.hp_max
		step()
		greets += int(m.state == "salute" and state_ != "salute")
		warns += int(m.state == "aim" and state_ != "aim")
		if i > 200 and m.state == "chase":
			near += int(absf(m.pos.x - h.pos.x) < 2.4)
		state_ = m.state
	truth("duelist    she greets %d time, lunges %d times in 25 seconds, and is closer than she likes in %d ticks of them" % [greets, warns, near], greets == 1 and warns >= 5)
	m = foe("duelist", 17.0, 27.0) as Duelist
	step(2)
	m.hp = 5.0
	m.take(20.0, 1.0, 0.2, 0.0, false, true)
	step(2)
	truth("duelist    cut down she leaves %d pieces" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() >= Art.chunks["duelist"].size())


# ------------------------------------------------------------------ the Signal Marshal
## One round of his, begun so far from her. she: what she does at each tick, counted from the first of his warning. The blade lands at 46, the
## pulse comes 80 after the last blow. Returns what came of it.
func _marshalled(gap: float, way: float, she: Callable, life := 1.0, long := 230, sword := "katana") -> Dictionary:
	fresh(18.5, 27.0)
	h.take_up(sword, true)
	main.rng.seed = 5
	main.lands = -999
	h.dir = -way
	var m := foe("marshal", 18.5 - way * gap, 27.0) as Marshal
	m.dir = way
	m.threat = 9.0
	m.hp = m.hp_max * life
	m.go("chase", "idle")
	m.aloft = true
	var out := {blade = 0, pulse = 0, lost = 0.0, perfect = 0, landed = [], took = 0.0, blows = [], pulsed = -1, warned = [], broken = -1, dead = -1, over = -1, m = m, x = 0.0}
	var yes := m.begin()
	truth("marshal    he begins", yes) if not yes else null
	var hp := h.hp
	var life_ := m.hp
	var had_edge := false
	var t := 0
	for i in 900:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			pad.dodge = false
			pad.attack = false
			she.call(t, m)
		var was := m.state
		var was_st := m.st
		step()
		if h.edge > 0 and not had_edge:
			out.perfect += 1
		had_edge = h.edge > 0
		if m.dead:
			out.dead = t
			break
		if m.state == "down" and was == "strike":
			out.blows.append(t)
		if m.state == "down" and not m.twice and m.st == Marshal.PULSE and was_st != m.st:
			out.pulsed = t
			out.x = h.pos.x - m.pos.x
		if (m.state == "windup" and m.st == Marshal.WIND + Marshal.LEAD - m.warn or m.state == "again" and was == "down") and main.frozen <= 0:
			out.warned.append(t)
		if h.hp < hp:
			out.lost += hp - h.hp
			if out.pulsed == t:
				out.pulse += 1
			else:
				out.blade += 1
			hp = h.hp
		if m.hp < life_:
			out.landed.append(t)
			out.took += life_ - m.hp
			life_ = m.hp
		if m.state == "stagger" and out.broken < 0:
			out.broken = t
		if m.state == "rest" and out.over < 0:
			out.over = t
	pad.clear()
	return out


## She runs out of the fan of light, on the side she is on.
func _leaves(m: Mob) -> void:
	var off := h.pos.x - (m.pos.x + Marshal.HEART.x * m.dir)
	if absf(off) < Marshal.REACH + h.half + 0.15:
		pad.x = signf(off)


func _marshal() -> void:
	print("\n-- Signal Marshal")
	var still := func(_t: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for gap: float in [0.9, 1.6, 2.6, 3.6]:
			var o := _marshalled(gap, way, still)
			truth("marshal %+.1f  whoever stands still is hit by the blade at 46 (%d, blow at %s), warned %s, pulse at %d, he stands again at %d" % [way * gap, o.blade, o.blows, o.warned, o.pulsed, o.over],
				o.blade == 1 and o.blows == [46] and o.warned == [27] and o.pulsed == 126 and absi(o.over - 172) <= 1)
			var tried := []
			for at: int in [42, 44]:                             # 15 ticks after the glint, and later
				o = _marshalled(gap, way, func(t: int, m: Mob) -> void:
					pad.dodge = t == at
					if t >= at and t < at + 4: pad.x = -way
					elif t >= 46 + Marshal.DRAWS + 15: _leaves(m))
				tried.append([o.lost, o.perfect])
			truth("marshal %+.1f  rolled through the blade at 42 and 44, out of the light when it stands: %s" % [way * gap, tried], tried.all(func(q: Array) -> bool: return q[0] == 0.0) and (gap < 1.5 or tried.all(func(q: Array) -> bool: return q[1] >= 1)))
		var o := _marshalled(2.6, way, func(t: int, _m: Mob) -> void: if t > 1 and t < 60: pad.x = way)
		truth("marshal %+.1f  whoever walks away when the blade goes up is out of it (%.0f)" % [way * 2.6, o.lost], o.lost == 0.0)
		o = _marshalled(1.6, way, func(t: int, _m: Mob) -> void: if t >= 42 and t < 60: pad.x = way)
		truth("marshal %+.1f  and whoever only walks when it glints is not (%d)" % [way * 1.6, o.blade], o.blade == 1)
		o = _marshalled(2.0, way, func(t: int, _m: Mob) -> void:
			pad.jump = t == 30
			pad.jump_held = t >= 30 and t < 44)
		truth("marshal %+.1f  a leap does not carry her over it (%d)" % [way * 2.0, o.blade], o.blade == 1)
		for side: float in [1.5, -1.5]:                         # she stands before him or behind him while he leans on it, and sees the light 15 ticks after it stands
			var put := func(t: int, m: Mob) -> void:
				if t < 47 + Marshal.DRAWS + 14:
					h.pos = Vector2(m.pos.x + m.dir * side, 27.0)
					h.last = h.pos
					h.vel = Vector2.ZERO
					h.safe = 2
			var got := []
			for how: String in ["stays", "runs", "rolls", "late", "rolls through"]:
				o = _marshalled(3.0, way, func(t: int, m: Mob) -> void:
					put.call(t, m)
					var seen := 47 + Marshal.DRAWS + 15
					if how in ["runs", "rolls"] and t >= seen or how == "late" and t >= 46 + Marshal.PULSE - 14:
						_leaves(m)
						pad.dodge = how == "rolls" and t == seen
					elif how == "rolls through" and t >= 112:
						pad.x = -signf(h.pos.x - m.pos.x) if t < 118 else 0.0
						pad.dodge = t == 114)
				got.append([how, o.pulse, "%.1f" % o.x])
			truth("marshal %+.1f  the pulse, she %s: %s" % [way * side, "before him" if side > 0.0 else "behind him", got], got[0][1] == 1 and got[1][1] == 0 and got[2][1] == 0 and got[3][1] == 1 and got[4][1] == 0)
	_marshal_edge()
	_marshal_struck()
	_marshal_twice()
	_marshal_owes()
	_marshal_fought()
	_marshal_places()
	h.take_up("katana", true)


## What is drawn is what hurts: a hand's breadth outside of the light nothing happens, a hand's breadth inside it does.
func _marshal_edge() -> void:
	for way: float in [1.0, -1.0]:
		var o := _marshalled(3.0, way, func(_t: int, _m: Mob) -> void: h.safe = 9, 1.0, 100)
		var m: Marshal = o.m
		var left := m.pos.x + m.fan[0].x
		var right := m.pos.x + m.fan[m.fan.size() - 1].x
		var c := m.heart()
		var body := func(x: float, y := 27.0) -> Rect2: return Rect2(x - h.half, y - h.tall, h.half * 2.0, h.tall)
		truth("marshal    the light stands on the floor from %.2f to %.2f of him, and hurts as far as that" % [left - m.pos.x, right - m.pos.x],
			m.in_pulse(body.call(left - h.half + 0.1)) and not m.in_pulse(body.call(left - h.half - 0.05)) and m.in_pulse(body.call(right + h.half - 0.1)) and not m.in_pulse(body.call(right + h.half + 0.05))
			and absf(left - c.x + Marshal.REACH) < 0.02 and absf(right - c.x - Marshal.REACH) < 0.02)
		truth("marshal    over his head too: feet %.1f above the floor are out of it, %.1f are not" % [5.6, 5.3], not m.in_pulse(body.call(c.x, 27.0 - 5.6)) and m.in_pulse(body.call(c.x, 27.0 - 5.3)))


## He never flinches. 110 in the warning bring him down, and then there is no pulse. The first of a run shows it in any case.
func _marshal_struck() -> void:
	for q: Array in [[54.0, false], [56.0, true]]:
		var o := _marshalled(2.6, 1.0, func(t: int, m: Mob) -> void:
			h.safe = 9
			if t in [10, 20]: m.take(q[0], 1.0, 0.1, 0.0, false, true))
		truth("marshal    %.0f damage in the warning: %s, blows at %s, pulse at %d" % [q[0] * 2.0, "broken at %d" % o.broken if o.broken > 0 else "he goes on", o.blows, o.pulsed], (o.broken > 0) == q[1] and (o.pulsed < 0) == q[1])
	main.met.erase("marshal")
	var first := _marshalled(2.6, 1.0, func(t: int, m: Mob) -> void:
		h.safe = 9
		if t == 1:
			m.news = true
			m.breach_at = 9999.0
		if t in [10, 20]: m.take(60.0, 1.0, 0.1, 0.0, false, true))
	truth("marshal    the first one shows his pulse all the same (%d), and then she has seen it (%s)" % [first.pulsed, main.met.has("marshal")], first.pulsed == 126 and main.met.has("marshal"))
	var o := _marshalled(2.6, 1.0, func(t: int, m: Mob) -> void:
		h.safe = 9
		if t == 100:
			m.sure = true
			m.take(20.0, 1.0, 0.1, 0.0, false, true)
			m.sure = false)
	truth("marshal    the one great cut while he draws in ends that too (broken at %d, pulse %d)" % [o.broken, o.pulsed], o.broken >= 100 and o.broken < 102 and o.pulsed < 0)
	for q: Array in [[50, -1.0, 20.0], [100, -1.0, 25.0], [100, 1.0, 20.0], [150, -1.0, 25.0]]:
		o = _marshalled(2.6, 1.0, func(t: int, m: Mob) -> void:
			h.safe = 9
			if t == q[0]: m.take(20.0, q[1] * m.dir, 0.0, 0.0, false, false))
		truth("marshal    a blow of 20 at %d from %s does %.0f" % [q[0], "the front" if q[1] < 0.0 else "behind", o.took], absf(o.took - q[2]) < 0.01)


## Below half of his life the blade comes twice. The warning of the second one is there before it leaves the floor, and only the last is followed by a pulse.
func _marshal_twice() -> void:
	for way: float in [1.0, -1.0]:
		var o := _marshalled(2.6, way, func(_t: int, _m: Mob) -> void: h.safe = 9, 0.45, 300)
		truth("marshal %+.0f  below half: warned at %s, blows at %s, one pulse at %d" % [way, o.warned, o.blows, o.pulsed], o.blows == [46, 94] and o.warned.size() == 2 and absi(o.warned[1] - 75) <= 1 and absi(o.pulsed - 174) <= 1)
		for gap: float in [1.6, 3.0]:
			o = _marshalled(gap, way, func(t: int, m: Mob) -> void:      # through the first one and through the second one
				pad.dodge = t == 42 or t == 90
				if t in range(42, 46): pad.x = -way
				elif t in range(90, 94): pad.x = way
				elif t in range(66, 89): pad.x = signf(m.pos.x - h.pos.x) if absf(m.pos.x - h.pos.x) > 1.2 else 0.0
				elif t >= 94 + Marshal.DRAWS + 15: _leaves(m), 0.45, 300)
			truth("marshal %+.1f  she rolls through both and leaves: lost %.0f" % [way * gap, o.lost], o.lost == 0.0 and o.blows.size() == 2)


## The first of a run shows her the second blow too: once below half of his life he stands blows that would otherwise end him, until it has come down.
func _marshal_owes() -> void:
	for first: bool in [true, false]:
		fresh(18.5, 27.0)
		h.take_up("katana", true)
		main.met.clear()
		main.lands = -999
		if not first:
			main.met["marshal"] = true
		var m := foe("marshal", 16.0, 27.0) as Marshal
		m.news = true
		m.dir = 1.0
		m.threat = 9.0
		var knees := 0
		var again := -1
		var kneeling := 0
		var full := 0.0
		for i in 1500:
			h.safe = 9
			h.pos.x = clampf(m.pos.x + 2.4, 14.0, 24.0)
			var was := m.state
			step()
			if main.frozen > 0:
				continue
			if m.dead:
				break
			knees += int(m.state == "stagger" and was != "stagger")
			kneeling += int(m.state == "stagger" and knees == 1)
			if m.state == "again" and again < 0:
				again = i
			if m.state == "down" and m.st == 110 and knees == 0 and not m.twice:         # the one great cut, after the pulse
				m.hp = minf(m.hp, m.hp_max * 0.5 + 40.0)
				m.sure = true
				m.take(95.0, 1.0, 0.0, 0.0, false, true)
				m.sure = false
				knees += int(m.state == "stagger")
			elif i % 15 == 0 and knees > 0:
				var had := m.hp
				m.take(27.0, 1.0, 0.0, 0.0, false, false)
				if again >= 0 and not m.owes and full == 0.0 and m.alive():
					full = had - m.hp
		if first:
			truth("marshal    the first one goes down (%d), is up after %d ticks, and his second blow comes at %d; after it a blow does %.0f" % [knees, kneeling, again, full], knees >= 1 and kneeling < 70 and again > 0 and full >= 27.0)
		else:
			truth("marshal    a later one ends on his knees (%s)" % ("no second blow" if again < 0 else "second blow"), again < 0 and m.dead)
	var two := Level.new()                                    # he guards one place, and does not follow her through its door
	for n in 2:
		two.add(Room.new("harbour_01"))
	fresh(12.5, 27.0)
	var g := foe("marshal", 84.0, 34.0) as Marshal
	g.level = two
	g.room = 0
	var far := 0.0
	for i in 900:
		h.pos = Vector2(96.0, 34.0)
		h.last = h.pos
		h.vel = Vector2.ZERO
		h.safe = 9
		g.threat = 9.0
		step()
		far = maxf(far, g.pos.x)
	truth("marshal    he stays in his own place: as far as %.1f, the door is at %d" % [far, two.rooms[1].at.x], far < two.rooms[1].at.x and far > two.rooms[1].at.x - 3.0 and absf(g.pos.y - 34.0) < 1.0)
	fresh(12.5, 27.0)


## The round as it is meant: through the blade, strike while he leans on it, away from the light, back for one more. And what greed costs.
func _marshal_fought() -> void:
	for sword: String in Arm.SWORDS:
		var got := []
		for greedy: bool in [false, true]:
			var o := _marshalled(2.4, 1.0, func(t: int, m: Mob) -> void:
				pad.dodge = t == 43
				if t in range(43, 47): pad.x = -1.0
				pad.attack_held = false
				if t < 60: return
				h.edge = 0                                            # without the one great cut
				var d := m.pos.x - h.pos.x
				if not greedy and t >= 46 + Marshal.DRAWS + 14 and t < 46 + Marshal.PULSE + 2:
					_leaves(m)
					pad.dodge = h.state == Hero.S.ATTACK and pad.x != 0.0       # out of the blow with a roll
					return
				pad.x = signf(d) if absf(d) > 1.9 or h.dir != signf(d) else 0.0
				pad.attack = t % 6 == 0 and absf(d) < 3.0
				pad.attack_held = pad.attack, 1.0, 200, sword)
			got.append(o)
		truth("marshal    with the %-7s %.0f damage a round and nothing lost (%.0f), blows at %s; whoever stays pays %.0f" % [sword, got[0].took, got[0].lost, got[0].landed, got[1].lost], got[0].lost == 0.0 and got[0].took >= 40.0 and got[1].pulse == 1)
	var rounds := 0                                            # and to the end, with the great cut
	var t0 := 0
	fresh(18.5, 27.0)
	h.take_up("katana", true)
	main.lands = -999
	var m := foe("marshal", 9.5, 27.0) as Marshal
	m.dir = 1.0
	var hp := h.hp
	for i in 4000:
		pad.x = 0.0
		pad.dodge = false
		pad.attack = false
		var d := m.pos.x - h.pos.x
		var due: int = m.danger()[0]
		var inside: bool = (m.danger()[1] as Rect2).grow(0.3).intersects(h.box())
		if m.state in ["windup", "strike", "again"] and due in range(0, 5) and inside or h.state == Hero.S.DODGE:
			pad.dodge = main.frozen <= 0 and h.state != Hero.S.DODGE
			pad.x = signf(d)
		elif m.state == "down" and not m.twice and m.st > Marshal.DRAWS + 14 and m.st <= Marshal.PULSE:
			_leaves(m)
			pad.dodge = h.state == Hero.S.ATTACK and pad.x != 0.0
		elif m.winding_up():
			pad.x = 0.0 if absf(d) < 3.0 else signf(d)
		else:
			pad.x = signf(d) if absf(d) > 1.9 or h.dir != signf(d) else 0.0
			pad.attack = i % 6 == 0 and absf(d) < (4.4 if h.edge > 0 else 2.9)
		var was := m.state
		step()
		if m.dead:
			t0 = i
			break
		rounds += int(m.state == "windup" and was != "windup")
	pad.clear()
	truth("marshal    a good player needs %d rounds and %.0f seconds, and loses %.0f" % [rounds, t0 / 60.0, hp - h.hp], m.dead and rounds >= 2 and rounds <= 6 and hp - h.hp <= 22.0)
	truth("marshal    he leaves %d pieces" % main.gore.pieces.size(), main.gore.pieces.size() >= Art.chunks["marshal"].size())


## Edges, a wall, and who else may strike.
func _marshal_places() -> void:
	fresh(38.0, 20.0)
	var m := foe("marshal", 41.0, 20.0) as Marshal              # an edge behind her
	var low := 0.0
	var near := 99.0
	for i in 1500:
		h.pos = Vector2(33.0, 18.0)
		h.last = h.pos
		h.vel = Vector2.ZERO
		h.safe = 9
		m.threat = 9.0
		step()
		near = minf(near, m.pos.x)
		low = maxf(low, m.pos.y)
	truth("marshal    he comes to the edge as far as %.2f and stays on his floor (%.2f)" % [near, low], absf(low - 20.0) < 0.1)
	fresh(68.6, 34.0)                                         # a wall behind her: the light ends there
	m = foe("marshal", 68.6, 34.0) as Marshal
	m.dir = 1.0
	m.threat = 9.0
	m.go("chase", "idle")
	m.aloft = true
	step()
	m.cooldown = 0
	m.global_cd = 0
	m.begin()
	for i in 200:
		h.safe = 9
		h.pos.x = 66.6
		step()
		if m.state == "down" and m.st == Marshal.DRAWS + 1:
			break
	var wall: float = main.level.first_solid(m.heart(), Vector2(1, 0)).x
	truth("marshal    a wall stops the light: it ends at %.2f, the wall stands at %.2f" % [m.pos.x + m.fan[m.fan.size() - 1].x, wall], absf(m.pos.x + m.fan[m.fan.size() - 1].x - wall) < 0.1 and not m.in_pulse(Rect2(wall + 0.8, 32.0, 0.6, 1.7)))
	for other: String in ["tech", "runner", "after"]:          # nobody else strikes while he does
		fresh(18.5, 27.0)
		main.lands = -999
		m = foe("marshal", 15.5, 27.0) as Marshal
		m.dir = 1.0
		var o := foe(other, 23.0, 27.0)
		var both := 0
		var his := 0
		var theirs := 0
		var beats := []
		for i in 2400:
			h.pos.x = clampf(h.pos.x, 17.5, 19.5)
			h.safe = 9
			m.threat = 9.0
			o.threat = 9.0
			var a := m.state
			var b := o.winding_up()
			step()
			his += int(m.state == "windup" and a != "windup")
			theirs += int(o.winding_up() and not b)
			both += int(m.strikes() and o.strikes())
		truth("marshal    beside a %-6s: he begins %d times, the other %d, both at once for %d ticks" % [other, his, theirs, both], both == 0 and his >= 4 and theirs >= 2)
	for flip: String in ["", "~"]:                             # his places in the harbour
		var r := Room.new("harbour_01" + flip)
		var l := Level.new()
		l.add(r)
		for e: Dictionary in r.data.spots:
			if not "marshal" in e.who:
				continue
			fresh(12.5, 27.0)
			m = foe("marshal", e.x + 0.5, e.y) as Marshal
			m.level = l
			var ends := []
			for way: float in [1.0, -1.0]:
				for i in 1100:
					h.pos = Vector2(m.pos.x + way * 6.0, e.y)
					h.last = h.pos
					h.safe = 9
					m.threat = 9.0
					m.cooldown = 99
					step()
				ends.append(m.pos.x)
			var high := 9.0
			for x in range(int(ends[1]), int(ends[0]) + 1):
				var foot := m.along(x + 0.5)                       # under his own feet there: the roof may fall away
				high = minf(high, foot - l.first_solid(Vector2(x + 0.5, foot - 0.3), Vector2.UP, 9.0).y)
			truth("marshal    harbour%-1s at %4.1f,%2.0f he has the floor from %.1f to %.1f, and at least %.1f over his feet" % [flip, e.x, e.y, ends[1], ends[0], high], ends[0] - ends[1] > 9.0 and high > 3.4)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ the Continuity Clerk
## He stands so far from her and has just begun to write. behind: the wall comes up behind her, not between them.
func _writes(way: float, gap: float, behind := false, first := false) -> Clerk:
	fresh(12.5, 27.0)
	main.rng.seed = 5
	main.lands = -999
	main.met.clear()
	h.take_up(_with, true, true)
	h.dir = way
	var c := foe("clerk", 12.5 + way * gap, 27.0) as Clerk
	c.dir = -way
	c.threat = 9.0
	c.news = first
	c.last_side = 1.0 if behind else 0.0
	c.go("chase", "idle")
	if _beside:
		foe("orb", c.pos.x, 22.0).held = 9999                    # it is there, and does nothing
	for i in 60:
		h.safe = 0
		if c.state == "call":
			break
		step()
	return c


var _with := "katana"
var _beside := false


## What she does, tick by tick from the first of his call. Returns what came of it.
func _call_met(way: float, gap: float, she: Callable, behind := false, first := false, long := 70) -> Dictionary:
	var c := _writes(way, gap, behind, first)
	var out := {lost = 0.0, took = 0.0, stood = 0, broke = -1, shut = -1, at = 0.0, inside = 0, perfect = false}
	var hp := h.hp
	var his := c.hp
	var w := c.wall_
	if w == null:
		out.broke = -2
		return out
	out.at = (w.mid() - h.pos.x) * way
	var t := 0
	for i in 400:
		pad.x = 0.0
		she.call(t, c)
		step()
		if main.frozen <= 0:
			t += 1
		if w.state == "stands":
			out.stood += 1
			out.shut = t if out.shut < 0 else out.shut
			out.inside += int(w._in_it(h) and h.pos.y > w.row - 2.9)
		if w.state in ["fallen", "broken"] and out.broke < 0:
			out.broke = t
		out.perfect = out.perfect or h.edge > 0
		if t >= long:
			break
	pad.clear()
	pad.jump_held = false
	out.lost = hp - h.hp
	out.took = his - (c.hp if is_instance_valid(c) and not c.dead else 0.0)
	return out


func _none(_t: int, _m: Mob) -> void:
	pass


## A roll at him at that tick, and the button.
func _rolls_at(t: int, m: Mob, at: int) -> void:
	if t < at:
		return
	pad.x = signf(m.pos.x - h.pos.x)
	pad.dodge = t == at
	pad.attack = t > at + 14 and t % 4 == 0


## On foot, and the button as soon as he is near enough.
func _walks_at(t: int, m: Mob, at: int) -> void:
	if t < at:
		return
	pad.x = signf(m.pos.x - h.pos.x)
	pad.attack = absf(m.pos.x - h.pos.x) < 4.3 and t % 4 == 0


func _clerk() -> void:
	print("\n-- Continuity Clerk")
	_with = "katana"
	for way: float in [1.0, -1.0]:                                # with somebody who strikes for him behind her back, alone where she stands
		for helped: bool in [false, true]:
			_beside = helped
			var r := _call_met(way, 7.0 if way > 0.0 else 6.0, _none)
			_beside = false
			truth("she only watches (%+d%s): it shuts after %d ticks, %.1f cells before her, and costs %.0f" % [way, ", an Orb with him" if helped else "", r.shut, r.at, r.lost],
				absi(r.shut - Clerk.CALL) <= 1 and r.inside == 0 and (r.lost == 0.0 and r.at < -2.4 if helped else r.lost == Barrier.HURTS and absf(r.at) <= 0.5))
	for way: float in [1.0, -1.0]:                                # how long it stands, and when the next one comes
		var c := _writes(way, 7.0)
		var w := c.wall_
		var stood := 0
		var cells := 0
		var rest := 0
		for i in 460:
			h.safe = 9
			h.pos.x = 12.5
			c.threat = 9.0
			step()
			if w.state == "stands":
				stood += 1
				cells = maxi(cells, main.level.stands.size())
			rest += int(w.state == "stands" and (c.wall_ == null or c.wall_ == w) and i - stood < 60 and rest == stood - 1)
			if w.over:
				break
		truth("it stands for %d ticks as %d cells, and he writes again %d ticks after it shut" % [stood, cells, rest], absi(stood - Barrier.LASTS) <= 2 and cells >= 3 and absi(rest - Clerk.NEXT) <= 12)
	var hurt := 0                                                # in its way
	var beside := 0
	for way: float in [1.0, -1.0]:
		for off: float in [-0.2, 0.2]:
			var r := _call_met(way, 7.0, func(_t: int, c: Clerk) -> void: h.pos.x = c.wall_.mid() + off if c.wall_ else h.pos.x, false, false, 50)
			hurt += int(r.lost == Barrier.HURTS)
			beside += int(r.inside == 0)
	truth("whoever stays in its place: hurt %d times of 4 for %d, and stands beside it %d times" % [hurt, Barrier.HURTS, beside], hurt == 4 and beside == 4)
	var safe := 0
	for way: float in [1.0, -1.0]:
		for on: float in [1.0, -1.0]:
			var r := _call_met(way, 7.0, func(t: int, c: Clerk) -> void:
				if t < 26 and c.wall_:
					h.pos.x = c.wall_.mid()                      # the glint is 11 ticks in, and she needs 15 to see it
				else:
					pad.x = on, false, false, 50)
			safe += int(r.lost == 0.0 and r.inside == 0)
	truth("whoever walks out of it on the glint is out, on either side (%d of 4)" % safe, safe == 4)
	var slips := 0
	for way: float in [1.0, -1.0]:
		var r := _call_met(way, 7.0, func(t: int, c: Clerk) -> void:
			if t < 40 and c.wall_:
				h.pos.x = c.wall_.mid() - way * 1.4
			pad.x = way
			pad.dodge = t == 41, false, false, 50)
		slips += int(r.lost == 0.0 and r.perfect and r.inside == 0)
	truth("a roll through it at the last moment: a perfect one (%d of 2)" % slips, slips == 2)
	for q: Array in [["rolls", 6.0, true], ["rolls", 8.0, true], ["rolls", 9.0, true], ["walks", 6.0, true], ["walks", 9.5, false]]:
		var broke: Array = []
		var good := 0
		for way: float in [1.0, -1.0]:
			for behind: bool in [false, true]:
				var r := _call_met(way, q[1], _rolls_at.bind(15) if q[0] == "rolls" else _walks_at.bind(15), behind, false, 52)
				broke.append(r.broke)
				good += int((r.broke > 0 and r.stood == 0 and r.took > 0.0) == q[2])
		truth("she %s at him from %.1f cells: his line is cut after %s ticks" % [q[0], q[1], broke], good == 4)
	for sword: String in Arm.SWORDS:
		_with = sword
		var r := _call_met(1.0, 7.5, _rolls_at.bind(15), true, false, 56)
		truth("   with the %-6s cut after %d ticks, he loses %.0f" % [sword, r.broke, r.took], r.broke > 0 and r.stood == 0)
	_with = "katana"
	var c := _writes(1.0, 6.0)
	c.take(20.0, 1.0, 0.1, 0.0, false, false)
	truth("one small blow is enough: %s, and he can be struck for %d ticks more" % [c.state, Clerk.UNDONE], c.state == "undone" and c.wall_ == null and main.walls.all(func(w: Barrier) -> bool: return w.state == "fallen"))
	c = _writes(1.0, 6.0)
	c.take(64.0, 1.0, 0.3, 0.0, false, true)
	step(8)
	truth("a heavy one brings him to his knees (%s), and he stays on the ground" % c.state, c.state == "stagger" and c.grounded)
	c = _writes(1.0, 6.0, false, true)
	c.take(25.0, 1.0, 0.1, 0.0, false, false)
	step(3)
	c.take(50.0, 1.0, 0.1, 0.0, false, true)
	var w := c.wall_
	step(50)
	truth("the first half of the very first one is there whatever she does (%s, %s)" % [c.state, w.state], w.state == "stands" and not c.debut())
	c = _writes(1.0, 6.0, false, true)
	w = c.wall_
	while c.st < Clerk.SHOWN + 1 and c.state == "call":
		step()
	c.take(25.0, 1.0, 0.1, 0.0, false, false)
	truth("   and then a blow cuts it like any other (%s, %s)" % [c.state, w.state], c.state == "undone" and w.state == "fallen" and not c.debut())
	_clerk_slips()
	_clerk_wall()
	_clerk_places()


## Whoever only hits and hits finds him gone at the third blow, five cells away and writing.
func _clerk_slips() -> void:
	for q: Array in [[1.0, 14.0, "back"], [-1.0, 15.0, "back"], [-1.0, 1.6, "past her"]]:
		fresh(q[1] - q[0] * 1.8, 27.0)
		main.lands = -999
		var c := foe("clerk", q[1], 27.0) as Clerk
		c.dir = -q[0]
		c.threat = 9.0
		c.go("chase", "idle")
		var blows := 0
		var from := 0.0
		for i in 90:
			h.safe = 9
			h.pos.x = c.pos.x - q[0] * 1.8
			c.cooldown = 99
			if i % 15 == 0:
				from = c.pos.x
				blows += 1
				c.take(20.0, q[0], 0.1, 0.0, false, false)
			if c.state == "slip":
				break
			step()
		var her := h.pos.x
		step(6)
		h.pos.x = c.pos.x + c.dir * 1.5
		var was := c.hp
		c.take(20.0, -c.dir, 0.1, 0.0, false, false)
		var held := c.hp == was
		h.pos.x = her
		for i in 60:
			h.pos.x = her
			h.safe = 9
			step()
			if c.state != "slip":
				break
		var far := absf(c.pos.x - from)
		var side: bool = signf(c.pos.x - her) == (q[0] if q[2] == "back" else -q[0])
		step(3)
		truth("beaten at %4.1f (%+d) he goes %s at blow %d, %.1f cells, nothing reaches him from the front (%s), and he is at it again: %s, from %.1f to %.1f, she at %.1f" % [q[1], q[0], q[2], blows, far, held, c.state, from, c.pos.x, her],
			blows == Clerk.BEARS + 1 and far > 3.9 and side and held and (c.state == "call" or q[2] != "back"))
	fresh(12.5, 27.0)
	var c := foe("clerk", 16.0, 27.0) as Clerk                    # small shots: he bears a magazine
	c.threat = 9.0
	c.go("chase", "idle")
	step(2)
	for i in 30:
		c.pricked(9.0, 1.0, c.middle(), 0.0, 0.0, false)
		step(2)
	truth("one magazine of the SMG does not end him (%.0f left)" % c.hp, c.alive() and c.hp > 60.0)


## A wall that stands: what gets through, what breaks it.
func _walled(way: float) -> Barrier:
	fresh(12.5, 27.0)
	h.dir = way
	var c := foe("clerk", 12.5 + way * 6.5, 27.0) as Clerk
	c.dir = -way
	c.go("rest", "idle")
	c.meek = true
	var w := Barrier.call_up(main, c, floori(12.5 + way * 3.0), 27.0, way, 4)
	step(3)
	w.shuts()
	return w


func _clerk_wall() -> void:
	for way: float in [1.0, -1.0]:
		var w := _walled(way)
		pad.x = way
		step(60)
		truth("(%+d) she runs against it and stands %.2f before it" % [way, absf(w.mid() - h.pos.x)], absf(absf(w.mid() - h.pos.x) - 0.84) < 0.02 and h.grounded)
		for how: String in ["held", "twice"]:
			w = _walled(way)
			var over := -1
			var top := 0.0
			pad.jump_held = true
			for i in 90:
				pad.x = way
				pad.jump = i == 8 or (how == "twice" and i == 20)
				step()
				top = maxf(top, 27.0 - h.pos.y)
				if (h.pos.x - w.mid()) * way > 0.84 and h.grounded and h.pos.y > 26.9:
					over = i - 8
					break
			pad.clear()
			pad.jump_held = false
			truth("(%+d) a jump %s: over it after %d ticks, %.1f high" % [way, how, over, top], over > 0 and over < 62)
	for q: Array in [["katana", 3], ["giant", 2], ["twin", 8], ["long", 3], ["whip", 5], ["motor", 40]]:
		_with = q[0]
		var w := _walled(1.0)
		h.take_up(q[0], true, true)
		h.pos.x = w.mid() - 1.6
		var last := w.life
		var blows := 0
		var t := -1
		pad.attack = true
		pad.attack_held = true
		for i in 200:
			step()
			if w.life < last:
				blows += 1
				last = w.life
			if w.state == "broken":
				t = i
				break
		pad.clear()
		pad.attack_held = false
		truth("the %-6s breaks it with %d blows in %d ticks, and then nothing is solid there (%d)" % [q[0], blows, t, main.level.stands.size()], t > 0 and t < 110 and blows <= q[1] and main.level.stands.is_empty())
	h.take_up("katana", true, true)
	for gun: String in ["smg", "laser", "double"]:
		var w := _walled(1.0)
		h.take_up(gun, true, true)
		h.pos.x = w.mid() - (1.6 if gun == "double" else 2.4)
		var c: Mob = main.mobs[0]
		c.pos.x = w.mid() + 1.0
		var his := c.hp
		var first := -1
		var t := -1
		for i in 260:
			pad.shoot = i % 30 == 0 if gun == "double" else i == 0
			pad.shoot_held = gun != "laser" or i < 90
			step()
			if c.hp < his and first < 0 and w.state == "stands":
				first = i
			if w.state == "broken":
				t = i
				break
		pad.clear()
		pad.shoot_held = false
		truth("the %-6s goes no further than the wall (%s) and breaks it after %d ticks" % [gun, first < 0, t], first < 0 and t > 0 and t < 200)
	h.take_up("katana", true, true)
	var w := _walled(1.0)                                         # their blows end at it too
	var c: Mob = main.mobs[0]
	c.pos.x = w.mid() + 5.0
	var tech := foe("tech", w.mid() + 1.0, 27.0)
	tech.threat = 9.0
	h.pos.x = w.mid() - 0.9
	var hp := h.hp
	var blows := 0
	for i in 200:
		h.safe = 0
		tech.threat = 9.0
		step()
		blows += int(tech.state == "windup" and tech.st == 1)
	truth("a Hollow Tech right behind it strikes %d times and she loses %.0f" % [blows, hp - h.hp], h.hp == hp)
	w = _walled(1.0)
	var a := Shot.new()
	a.fire(main, main.mobs[0], "arrow", Vector2(w.mid() + 3.0, 25.9), Vector2(-0.4, 0.0), 10.0)
	step(12)
	truth("an arrow stays in it (%.2f)" % (a.pos.x - w.mid()), a.stuck > 0 and a.pos.x > w.mid())
	w = _walled(1.0)
	truth("the beam of an Orb ends at it", absf(main.level.first_solid(Vector2(w.mid() + 4.0, 23.6), Vector2(-1.0, 0.5).normalized()).x - w.mid() - 0.5) < 0.1)
	main.mobs[0].take(9999.0, 1.0, 0.0, 0.0, false, true)
	step(2)
	truth("he dies, and it falls (%s, %d cells)" % [w.state, main.level.stands.size()], w.state == "fallen" and main.level.stands.is_empty())
	step(90)
	truth("and nothing of it is left", main.walls.is_empty())
	w = _walled(1.0)
	h.pos = Vector2(w.mid(), 24.0)
	h.vel = Vector2.ZERO
	step(20)
	var on := h.grounded and h.pos.y == 24.0
	step(260)
	truth("she can stand on its edge (%s), and when it goes she is on the floor (%.1f)" % [on, h.pos.y], on and h.pos.y == 27.0 and h.grounded)
	fresh(12.5, 27.0)


## Wherever one may stand in the White Towers and the other two districts there is a way over it, and it shuts nothing off.
func _clerk_places() -> void:
	for place: String in ["towers", "towers~"]:
		main.run.fixed = [place, "yard"]                         # another room behind it, as in a run
		main.start()
		var c: Clerk = null
		var way := 1.0                                               # she comes from where he looks
		for e: Dictionary in main.run.foes(main.level.rooms[0], 0):
			if e.kind == "clerk":
				c = foe("clerk", float(e.x) + 0.5, float(e.y)) as Clerk
				way = -float(e.dir)
		var good: Array = []
		for x in range(1, main.level.rooms[0].w - 1):
			if c.fits(x):
				good.append(x)
		truth("%-8s the Clerk at %.1f, %.1f: walls may stand in %d columns, %s to %s" % [place, c.pos.x, c.pos.y, good.size(), good.min(), good.max()], good.size() >= 7 and good.any(func(x: int) -> bool: return absf(x + 0.5 - c.pos.x) < 6.0))
		var called := 0
		var tried := 0
		for off: float in [-10.0, -9.0, -8.0, -7.0, -6.0, -5.0]:
			for s: float in [0.0, 1.0, -1.0]:
				h.pos = Vector2(c.pos.x + off * way, main.level.floor_below(c.pos.x + off * way, c.pos.y - 1.0))
				c.last_side = s
				tried += 1
				called += int(c._place() >= 0)
		truth("         and as she comes to him he finds a place %d times out of %d" % [called, tried], called >= tried * 0.6)
		var out := 1.0                                           # both ways round it lies on the right. Wherever she lands after the leap, the first wall shuts the way on
		var shut := 0
		var where: Array = []
		c.news = true
		main.met.clear()
		for x: float in ([73.0, 74.0, 75.0, 76.0, 77.0, 78.0, 79.0, 80.0] if place == "towers" else [68.0, 70.0, 71.0, 72.0, 73.0, 75.0, 77.0, 79.0]):
			h.pos = Vector2(x, main.level.floor_below(x, c.pos.y - 2.0))
			h.grounded = true
			c.last_side = 0.0
			var at := c._place()
			where.append(at)
			shut += int((at + 0.5 - x) * out > 2.0 and at < main.level.rooms[0].w - 4)
		truth("         the first one stands between her and the way out %d times of 8: %s" % [shut, where], shut == 8)
		main.level.rooms[0].onward = 0                            # in a district the road may leave on the left
		var left := c._way_on(9.0)
		main.level.rooms[0].onward = -1
		truth("         and where the road leaves on the left, there (%d), in a row on the right (%d)" % [left, c._way_on(9.0)], left == -1.0 and c._way_on(9.0) == 1.0)
		var mate := foe("duelist", c.pos.x + 4.0, c.pos.y) as Duelist      # he shuts nobody out who strikes for him
		var parted := 0
		var waits := 0
		c.news = false
		for x in range(int(c.pos.x) - 6, int(c.pos.x) + 14):
			h.pos = Vector2(x + 0.5, main.level.floor_below(x + 0.5, c.pos.y - 2.0))
			for m: float in [2.0, 4.0, 7.0, 10.0]:
				mate.pos.x = c.pos.x + m
				var at := c._place()
				waits += int(at < 0)
				parted += int(at >= 0 and minf(h.pos.x, mate.pos.x) < at + 0.5 and maxf(h.pos.x, mate.pos.x) > at + 0.5)
		truth("         a Duelist with him is never shut out (%d of 80), %d times he waits" % [parted, waits], parted == 0 and waits < 60)
		main.mobs.erase(mate)
		mate.queue_free()
		h.pos = Vector2(c.pos.x + 7.0, c.pos.y)                  # the lift is an edge to him, also when he is pushed
		h.grounded = true
		c.go("chase", "idle")
		for i in 400:
			h.safe = 9
			h.pos = Vector2(c.pos.x + 1.8, c.pos.y)
			c.threat = 9.0
			c.borne = 0
			c.cooldown = 99
			if i % 16 == 0 and place == "towers":
				c.take(0.1, -1.0, 0.3, 0.0, false, true)
			step()
		if place == "towers":
			truth("         beaten towards the lift he ends at %.1f, not in its shaft" % c.pos.x, c.pos.x > 65.0 + c.half - 0.05)
		for w: Barrier in main.walls:                             # he does not forget her behind his own wall
			w.gone()
		main.walls.clear()
		var at := floori(c.pos.x) + 3
		h.pos = Vector2(at + 3.5, main.level.floor_below(at + 3.5, c.pos.y - 1.0))
		c.go("chase", "idle")
		c.threat = 1.2
		var wall := Barrier.call_up(main, c, at, c.pos.y, 1.0, 4)
		step(3)
		wall.shuts()
		var forgot := 0
		for i in 200:
			h.safe = 9
			h.pos = Vector2(at + 3.5, h.pos.y)
			c.cooldown = 99
			step()
			forgot += int(not c.aware() or c.state == "patrol")
		truth("         behind his own wall he does not forget her (%d ticks)" % forgot, forgot == 0)
	main.run.fixed = ["harbour"]
	main.start()


## With those who strike for him: two minutes, and nobody is ever in a wall or thrown somewhere by one.
func _clerk_group() -> void:
	for with: Array in [["orb"], ["duelist"], ["tech"], ["bailiff"]]:
		fresh(12.5, 27.0)
		var c := foe("clerk", 19.0, 27.0) as Clerk
		var them: Array[Mob] = [c]
		for k: String in with:
			them.append(foe(k, 16.5, 27.0 if not k in Run.AIR else 23.0))
		for m in them:
			m.hp = 1e6
			m.hp_max = 1e6
		var calls := 0
		var theirs := 0
		var stuck := 0
		var both := 0
		var most := 0
		var split := 0
		var up := 0
		var was := ""
		for i in 2400:
			h.safe = 9
			h.pos.x = clampf(h.pos.x + sin(i * 0.013) * 0.05, 6.0, 17.0)
			for m in them:
				m.threat = 9.0
			step()
			calls += int(c.state == "call" and was != "call")
			was = c.state
			theirs += int(them[1].winding_up() and them[1].st == 1)
			both += int(c.winding_up() and them[1].winding_up())
			var now: Array = main.walls.filter(func(w: Barrier) -> bool: return w.stands())
			most = maxi(most, now.size())
			up += int(not now.is_empty())
			split += int(not them[1].flies and now.any(func(w: Barrier) -> bool: return (w.mid() - h.pos.x) * (w.mid() - them[1].pos.x) < 0.0))
			for b: Body in [h] + them:
				stuck += int(now.any(func(w: Barrier) -> bool: return b.box().grow(-0.05).intersects(w.box())))
		truth("with a %-7s forty seconds: %d calls, %d blows of the other, both at once %d, at most %d walls, one stands %d %% of the time, between her and the other %d %%, somebody inside %d" % [with[0], calls, theirs, both, most, up / 24, split / 24, stuck],
			calls >= 5 and theirs >= 4 and both == 0 and most <= 2 and stuck == 0 and split < 120)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ Drowned Porter
## He raises himself so far beside her. way: the side of him she stands on; he looks to her, or away from her. she: what she does at each tick, counted
## from the dip before he comes up. first: the first one of a run.
func _raised(gap: float, way: float, she: Callable, long := 200, away := false, first := false, x := 14.0, y := 27.0) -> Dictionary:
	fresh(x + way * gap, y)
	main.rng.seed = 5
	main.lands = -999
	h.dir = -way
	var m := foe("porter", x, main.level.floor_below(x, y - 0.3)) as Porter
	m.news = first
	if first:
		main.met.erase("porter")
	m.dir = -way if away else way
	m.threat = 9.0
	m.go("chase", "idle")
	step()
	m.cooldown = 0
	m.global_cd = 0
	var out := {began = m.begin(), lost = 0.0, hits = [], landed = [], taken = 0.0, broke = -1, fell = -1, up = -1, again = -1, dead = -1, perfect = false, m = m}
	var hp := h.hp
	var his := m.hp
	var t := 0
	for i in 700:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m)
		var was := m.state
		step()
		out.perfect = out.perfect or h.edge > 0
		if h.hp < hp:
			out.hits.append(t)
			out.lost += hp - h.hp
			hp = h.hp
		if m.dead:
			out.dead = t
			break
		if m.hp < his - 0.01:
			out.landed.append(t)
			out.taken += his - m.hp
			his = m.hp
		if was != m.state:
			match m.state:
				"stagger": out.broke = t
				"stuck": out.fell = t
				"lift": out.up = t
				"windup": out.again = t
	pad.clear()
	return out


## Held until she comes down again.
func _leaps(t: int, at: int, long := 26) -> void:
	pad.jump = t == at
	pad.jump_held = t >= at and t < at + long


## To him, and at him.
func _at_him(t: int, m: Mob, near := 2.9) -> void:
	var d := m.pos.x - h.pos.x
	pad.x = signf(d) if absf(d) > near or h.dir != signf(d) else 0.0
	pad.attack = t % 5 == 0 and absf(d) < near + 1.0
	pad.attack_held = pad.attack


func _porter() -> void:
	print("\n-- Drowned Porter")
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for away: bool in [false, true]:
			var side := "to his face" if not away else "behind him "
			for q: Array in [[0.6, 22.0], [1.6, 22.0], [2.6, 14.0], [4.0, 14.0], [4.9, 14.0]]:
				var o := _raised(q[0], way, still, 180, away)
				truth("porter %+.1f  %s, standing still: hit at %s for %.0f, he is stuck from %d to %d" % [way * q[0], side, o.hits, o.lost, o.fell, o.up],
					o.began and o.hits.size() == 1 and o.lost == q[1] and o.fell in [48, 49] and absi(o.up - o.fell - Porter.HELD) <= 1 and o.hits[0] <= 66)
			for gap: float in [2.4, 3.0, 4.0, 4.9]:
				var tried := []
				for at: int in [36, 41, 46]:
					tried.append(_raised(gap, way, func(t: int, _m: Mob) -> void: _leaps(t, at), 100, away).lost)
				truth("porter %+.1f  %s, she jumps at 36, 41, 46: %s" % [way * gap, side, tried], tried == [0.0, 0.0, 0.0])
				var o := _raised(gap, way, func(t: int, _m: Mob) -> void: _leaps(t, 6, 14), 100, away)
				truth("porter %+.1f  %s, a jump at 6 is long over: she loses %.0f" % [way * gap, side, o.lost], o.lost == 14.0)
			for gap: float in [1.4, 3.0, 4.6]:
				var tried := []
				for at: int in [38, 44]:
					tried.append(_raised(gap, way, func(t: int, _m: Mob) -> void:
						pad.dodge = t == at
						pad.x = -way if t >= at and t < at + 4 else 0.0, 100, away).lost)
				truth("porter %+.1f  %s, she rolls through at 38, 44: %s" % [way * gap, side, tried], tried == [0.0, 0.0])
		var o := _raised(6.3, way, still, 100)
		truth("porter %+.1f  too far away for his short wave: he does not even begin (%s)" % [way * 6.3, o.began], not o.began)
		o = _raised(3.0, way, func(t: int, _m: Mob) -> void: pad.x = way if t >= 30 and t < 70 else 0.0, 100)
		truth("porter %+.1f  running away at 30: the wave is short (%.0f)" % [way * 3.0, o.lost], o.lost == 0.0)
		o = _raised(3.0, way, func(t: int, _m: Mob) -> void: pad.x = way if t >= 50 and t < 90 else 0.0, 100)
		truth("porter %+.1f  running away at 50 is too late (%.0f)" % [way * 3.0, o.lost], o.lost == 14.0)
	_porter_punished()
	_porter_broken()
	_porter_first()
	_porter_shot()
	_porter_places()


## Over the wave and at him while his hands are in the boards.
func _porter_punished() -> void:
	for way: float in [1.0, -1.0]:
		for gap: float in [2.6, 4.0]:
			var o := _raised(gap, way, func(t: int, m: Mob) -> void:
				_leaps(t, 41, 22)
				if t > 48:
					_at_him(t, m), 109)
			truth("porter %+.1f  she jumps at 41 and goes at him: blows at %s, %.0f, she loses %.0f" % [way * gap, o.landed, o.taken, o.lost], o.landed.size() >= 3 and o.lost == 0.0)
	for sword: String in Arm.SWORDS:
		h.take_up(sword, true)
		var o := _raised(3.0, 1.0, func(t: int, m: Mob) -> void:
			_leaps(t, 41, 22)
			if t > 48:
				_at_him(t, m), 109)
		truth("porter       with the %-7s: blows at %s, %.0f before his hands are out, she loses %.0f" % [sword, o.landed, o.taken, o.lost], o.taken >= 45.0 and o.lost == 0.0)
	h.take_up("katana", true)
	var again := _raised(3.0, 1.0, func(t: int, _m: Mob) -> void: _leaps(t, 41, 22), 240)
	truth("porter       left alone he comes up again %d ticks after his hands are out" % [again.again - again.up], again.again - again.up >= 34 and again.again - again.up <= 44)


## Only while his body is up there can he be broken, and nothing else holds him up.
func _porter_broken() -> void:
	fresh(18.0, 27.0)
	var heavy := foe("porter", 14.0, 27.0) as Porter
	heavy.threat = 9.0
	heavy.go("chase", "idle")
	step()
	heavy.begin()
	var at := heavy.pos.x
	for i in 90:
		if i % 5 == 0:
			heavy.pricked(1.0, -1.0, heavy.middle(), 0.0, 0.03, false)
			heavy.take(1.0, -1.0, 0.2, 0.0, false, true)
		step()
	truth("porter       struck and shot at while he strikes he does not move from the spot (%.3f)" % absf(heavy.pos.x - at), absf(heavy.pos.x - at) < 0.02)
	for way: float in [1.0, -1.0]:
		var o := _raised(2.2, way, func(t: int, m: Mob) -> void:
			if t >= 15:
				_at_him(t, m), 100)
		truth("porter %+.1f  three blows into the raised body: blows at %s, broken at %d, no wave (%d), she loses %.0f" % [way * 2.2, o.landed, o.broke, o.fell, o.lost], o.broke > 15 and o.broke < 45 and o.fell < 0 and o.lost == 0.0)
		o = _raised(2.2, way, func(t: int, m: Mob) -> void:
			if t >= 32:
				_at_him(t, m), 100)
		truth("porter %+.1f  the same begun at 32: he comes down all the same (%d), she loses %.0f" % [way * 2.2, o.fell, o.lost], o.broke < 0 and o.fell > 0 and o.lost >= 14.0)
	fresh(12.0, 27.0)
	var m := foe("porter", 14.0, 27.0) as Porter
	m.threat = 9.0
	m.go("chase", "idle")
	step()
	m.begin()
	step(4)
	for i in 3:
		m.take(26.0, 1.0, 0.0, 0.0, false, false)
	truth("porter       his hands are still on the boards: three blows then do not shake him (%s, %.0f)" % [m.state, m.breach], m.state == "windup")
	step(60)
	truth("porter       and he comes down (%s)" % m.state, m.state == "stuck")
	var states := {}
	for i in 5:
		m.take(20.0, 1.0, 0.0, 0.0, false, i == 3)
		step(7)
		states[m.state] = true
	truth("porter       struck five times while he hangs there: %s, %.0f left" % [states.keys(), m.hp], states.keys() == ["stuck"])
	m.hp = 900.0
	m.go("chase", "idle")
	m.cooldown = 90
	states.clear()
	for i in 6:
		m.take(20.0, 1.0, 0.0, 0.0, false, i == 3)
		m.pricked(60.0, 1.0, m.middle(), 0.0, 0.0, false)
		step(7)
		states[m.state] = true
	truth("porter       and on his hands and feet: %s" % [states.keys()], states.keys() == ["chase"])
	m.breach = 0.0
	m.go("windup", "windup")
	while m.st < 30:
		step()
	m.take(80.0, 1.0, 0.0, 0.0, false, true)
	var down := m.state
	var least := 99.0
	while m.st < 26:
		step()
		least = minf(least, -m.sprite.anchor("handN").y)
	truth("porter       broken he goes down on his hands (%s, lowest hand %.2f up) and can be cut through (%s)" % [down, least, m.open()], down == "stagger" and least < 0.4 and m.open())
	m.go("stuck", "stuck")
	step(20)
	m.sure = true
	m.take(95.0, 1.0, 0.0, 0.0, false, true)
	m.sure = false
	truth("porter       cut through while his hands are in the boards he does not come up first (%s, drawing %d)" % [m.state, m.sprite.index], m.state == "stagger" and m.sprite.index >= 8)
	m.hp = 5.0
	m.take(50.0, 1.0, 0.0, 0.0, false, true)
	step(2)
	truth("porter       cut down he leaves %d pieces" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() >= Art.chunks["porter"].size())


## The first one sleeps, wakes, and has come down once before anything can kill or break him.
func _porter_first() -> void:
	fresh(2.5, 27.0)
	main.met.erase("porter")
	var m := foe("porter", 14.0, 27.0) as Porter
	m.news = true
	step(120)
	truth("porter       eleven cells away he sleeps (%s), and nobody counts him in (%s)" % [m.state, m.aware()], m.state == "asleep" and not m.aware())
	h.pos.x = 5.0
	step(3)
	truth("porter       at nine he wakes up (%s)" % m.state, m.state == "wake")
	for sword: String in Arm.SWORDS + ["smg", "double"]:
		var gun: bool = not sword in Arm.SWORDS
		h.take_up(sword if not gun else "katana", true)
		if gun:
			h.take_up(sword, true)
		fresh(6.0, 27.0)
		main.met.erase("porter")
		main.lands = -999
		main.rng.seed = 5
		m = foe("porter", 14.0, 27.0) as Porter
		m.news = true
		var came := -1
		var up := -1
		var least := 999.0
		for i in 600:
			h.safe = 9
			var d := m.pos.x - h.pos.x
			pad.clear()
			if gun:
				pad.x = signf(d) if absf(d) > 6.0 else 0.0
				pad.shoot = i % 8 == 0
				pad.shoot_held = true
			else:
				_at_him(i, m, 2.6)
			step()
			if m.state == "windup" and up < 0:
				up = i
			least = minf(least, m.hp)
			if m.state == "stuck" or m.dead or m.state == "stagger":
				came = i
				break
		pad.clear()
		truth("porter       the first one against the %-7s from the door on: up after %d, down after %d with %.0f of his life (%s)" % [sword, up, came, least, m.state], m.state == "stuck" and came < 420 and least >= Porter.KEEPS - 0.1 and not m.debut())
	h.take_up("katana", true)


## Nobody shoots him for nothing.
func _porter_shot() -> void:
	for q: Array in [["chase", Porter.SHELL], ["ducks", Porter.DUCKED], ["stuck", 1.0], ["slam", 1.0], ["stagger", 1.0]]:
		fresh(8.0, 27.0)
		var m := foe("porter", 14.0, 27.0) as Porter
		m.dir = -1.0
		m.go(q[0], "idle")
		var was := m.hp
		m.pricked(10.0, 1.0, m.middle(), 0.0, 0.0, false)
		truth("porter       %-7s a small shot of 10 does %.1f" % [q[0], was - m.hp], absf(was - m.hp - 10.0 * float(q[1])) < 0.01)
	h.take_up("smg", true)
	fresh(4.0, 27.0)
	main.lands = -999
	var m := foe("porter", 14.0, 27.0) as Porter
	m.dir = -1.0
	m.threat = 9.0
	m.go("chase", "idle")
	var began := -1
	for i in 600:
		pad.shoot = i % 8 == 0
		pad.shoot_held = true
		step()
		if m.state == "windup":
			began = i
			break
	truth("porter       shot at from ten cells he is there after %d ticks, with %.0f left" % [began, m.hp], began > 0 and began < 190 and m.hp > m.hp_max * 0.6)
	pad.clear()
	fresh(12.0, 27.0)                                        # she stands high over him
	for x in range(8, 13):
		main.level.stands[Vector2i(x, 22)] = true
	h.pos = Vector2(10.5, 22.0)
	h.last = h.pos
	m = foe("porter", 15.0, 27.0) as Porter
	m.dir = -1.0
	m.threat = 9.0
	m.go("chase", "idle")
	var ducked := -1
	for i in 260:
		m.threat = 9.0
		if i % 5 == 0 and i > 20:
			m.pricked(9.0, 1.0, m.middle(), 0.0, 0.0, false)
		step()
		if m.state == "ducks" and ducked < 0:
			ducked = i
	truth("porter       shot at from a roof five cells up he pulls his head in after %d ticks, and has %.0f of %.0f left after 48 shots" % [ducked, m.hp, m.hp_max], ducked > 0 and ducked < 80 and m.hp > m.hp_max * 0.65)
	h.pos = Vector2(8.0, 27.0)
	h.last = h.pos
	step(60)
	truth("porter       and comes up again when she is down (%s)" % m.state, m.state in ["wake", "chase", "windup", "notice"])
	for x in range(8, 13):
		main.level.stands.erase(Vector2i(x, 22))
	h.take_up("katana", true)


## Boards one can jump up through, in a room that has none there (2), and away again (0).
func _hood(from: int, to: int, y: int, what: int) -> void:
	for x in range(from, to):
		var r: Room = main.level.of(x, y)
		r.cells[(y - r.at.y) * r.w + x - r.at.x] = what


func _porter_places() -> void:
	var level: Level = main.level                            # a step on his right, one row high, and a wall on his left
	for x in range(17, 24):
		level.stands[Vector2i(x, 26)] = true
	var o := _raised(4.0, 1.0, func(_t: int, _m: Mob) -> void: pass, 100, false, false, 14.0, 27.0)
	truth("porter       a step one row high ends the wave: she stands on it, and he does not begin (%s, %.0f)" % [o.began, o.lost], not o.began or o.lost == 0.0)
	for x in range(17, 24):
		level.stands.erase(Vector2i(x, 26))
	for way: float in [1.0, -1.0]:                            # she stands on a hood two rows over his floor, and cuts at him from there
		fresh(16.0, 27.0)
		_hood(15, 18, 25, 2)
		var under := foe("porter", 16.0 + way * 3.6, 27.0) as Porter
		under.dir = -way
		under.threat = 9.0
		under.go("chase", "idle")
		h.pos = Vector2(16.0 + way * 1.2, 25.0)
		h.last = h.pos
		h.dir = way
		var cuts := 0
		var left := under.hp
		for i in 400:
			h.dir = way
			pad.attack = i % 14 == 0
			under.threat = 9.0
			step()
			cuts += int(under.hp < left - 0.1)
			left = under.hp
		pad.clear()
		truth("porter %+.0f    cut at from a hood two rows up he goes out of her reach: %d blows in 400 ticks, %.1f from her (%s)" % [way, cuts, absf(under.pos.x - h.pos.x), under.state], cuts <= 4 and absf(under.pos.x - h.pos.x) > 3.6)
		_hood(15, 18, 25, 0)
	h.take_up("smg", true)                                   # between them a hood he cannot get under, and she shoots past it
	fresh(8.0, 27.0)
	main.lands = -999
	h.dir = 1.0
	_hood(10, 13, 25, 2)
	var behind := foe("porter", 14.6, 27.0) as Porter
	behind.dir = -1.0
	behind.threat = 9.0
	behind.go("chase", "idle")
	for i in 400:
		behind.threat = 9.0
		pad.shoot = i % 8 == 0
		pad.shoot_held = true
		step()
	pad.clear()
	h.take_up("katana", true)
	truth("porter       shot at past a hood he cannot get under: %s, %.0f of %.0f left after 400 ticks of it" % [behind.state, behind.hp, behind.hp_max], behind.state == "ducks" and behind.hp > behind.hp_max * 0.6)
	_hood(10, 13, 25, 0)
	fresh(4.0, 27.0)                                         # a low ceiling
	for x in range(3, 10):
		level.stands[Vector2i(x, 23)] = true
	h.pos.x = 4.0
	var m := foe("porter", 14.0, 27.0) as Porter
	m.dir = -1.0
	m.threat = 9.0
	m.go("chase", "idle")
	var least := 99.0
	for i in 900:
		h.safe = 9
		h.pos.x = 4.0
		m.threat = 9.0
		m.shot_at = 20
		step()
		least = minf(least, m.pos.x)
	truth("porter       he does not go in where he could not stand up (%.1f)" % least, least > 10.4)
	for x in range(3, 10):
		level.stands.erase(Vector2i(x, 23))
	fresh(20.0, 27.0)                                        # she is gone: he goes home and sleeps
	m = foe("porter", 10.0, 27.0) as Porter
	m.news = true
	step(2)
	m.go("chase", "walk")
	m.pos.x = 12.5
	m.threat = 0.0
	for i in 900:
		h.pos = Vector2(24.0, 19.0)
		h.vel = Vector2.ZERO
		m.threat = 0.0
		step()
	truth("porter       when she is gone he goes back to his place and sleeps (%s, %.2f from it)" % [m.state, absf(m.pos.x - 10.0)], m.state == "asleep" and absf(m.pos.x - 10.0) < 0.6)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ Eave Widow
## A beam over the floor of the first long street: its underside so many cells up. Without a number it is taken away.
func _beamed(up := 0.0, from := 3, to := 22) -> void:
	for c: Vector2i in main.level.stands.keys():
		main.level.stands.erase(c)
	for x in range(from, to + 1) if up > 0.0 else []:
		main.level.stands[Vector2i(x, 27 - int(up) - 1)] = true


## One Widow under a beam, somewhere beside the hero, who stands there until the claws dig in. she: what she does at each tick from then on.
## before: what she does until then. Returns what came of it.
func _hung(up: float, gap: float, she: Callable, long := 200, before := Callable(), news := false) -> Dictionary:
	_beamed(up)
	fresh(12.5, 27.0)
	main.met.clear()
	if not news:
		main.met["widow"] = true
	main.rng.seed = 5
	main.lands = -999
	var m := foe("widow", 12.5 + gap, 27.0) as Widow
	m.news = news
	m.threat = 9.0
	var out := {lost = 0.0, hits = 0, perfect = false, dug = -1, at = -1, off = 0.0, moved = 0.0, dead = -1, taken = 0.0, landed = [], fell = -1, floor = -1, up = -1, m = m, pale = 0.0, dark = 0.0, soft = true}
	var t := 0
	for i in 900:
		if m.state == "scrape":
			break
		out.pale = maxf(out.pale, m.dark)
		out.soft = out.soft and not m.hard
		m.threat = 9.0
		h.safe = 9
		if before.is_valid() and main.frozen <= 0:
			if i < 75 and not news:                        # it is somebody else's turn
				main.lands = main.beat + 40
			before.call(i, m)
		step()
		if m.state in ["fall", "stagger"] or m.dead:
			break
	pad.clear()
	h.safe = 0
	out.off = m.pos.x - h.pos.x
	out.dug = 1 if m.state == "scrape" else -1
	var from := m.pos.x
	var hp := h.hp
	var hers := m.hp
	var was := m.state
	for i in 900:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m)
		step()
		out.dark = maxf(out.dark, m.dark)
		out.perfect = out.perfect or h.edge > 0
		if h.hp < hp:
			out.hits += 1
			out.lost += hp - h.hp
			hp = h.hp
		if m.dead:
			out.dead = t
			break
		if m.hp < hers:
			out.landed.append(t)
			out.taken += hers - m.hp
			hers = m.hp
		if m.state in ["scrape", "drop"]:
			out.moved = maxf(out.moved, absf(m.pos.x - from))
		if m.state != was:
			if m.state == "land":
				out.at = t
			elif m.state == "fall":
				out.fell = t
			elif m.state == "stagger":
				out.floor = t
			elif m.state == "rise" and out.floor >= 0:
				out.up = t - out.floor
			was = m.state
	pad.clear()
	return out


func _widow() -> void:
	print("\n-- Eave Widow")
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for up: float in [4.0, 5.0, 7.0, 8.0]:
		var over_ := []
		var at_ := []
		var good := true
		for gap: float in [0.0, 0.7, -1.5, 3.0, -5.0, 8.0]:
			var o := _hung(up, gap, still, 70)
			over_.append(snappedf(o.off, 0.01))
			at_.append(o.at)
			good = good and o.dug > 0 and o.hits == 1 and o.lost == 15.0 and absf(o.off) <= Widow.OVER + 0.01 and o.at >= Widow.WARNS - 1 and o.moved < 0.001 and o.soft and o.pale < 0.4 and o.dark > 0.8
		truth("widow      beam %.0f up: from six places she comes to be over her (%s), falls on her after %s ticks, straight down, once, for 15; her shadow is pale before and dark then" % [up, over_, at_], good)
	_widow_steps_out()
	_widow_lies()
	_widow_brought_down()
	_widow_first()
	_widow_shuts()
	_widow_two()
	_widow_goes_on()
	_widow_places()
	_beamed()
	h.take_up("katana", true)
	fresh(12.5, 27.0)


## Out of the shadow, to either side, from a stand and out of a run the wrong way; and too late.
func _widow_steps_out() -> void:
	for up: float in [4.0, 5.0, 8.0]:
		for way: float in [1.0, -1.0]:
			var lost := []
			for q: Array in [[16, 0.0], [Widow.GLINT + 15, 0.0], [Widow.GLINT + 15, -way]]:
				var o := _hung(up, -2.0 * way, func(t: int, _m: Mob) -> void:
					if t == q[0] and q[1] != 0.0: h.vel.x = 0.163 * q[1]
					pad.x = way if t >= q[0] and t < 75 else 0.0, 90)
				lost.append(o.lost)
			truth("widow      beam %.0f up, she walks %+.0f: when the scraping begins, at the glint, at the glint out of a full run the other way: %s" % [up, way, lost], lost == [0.0, 0.0, 0.0])
	for ago: int in [6, 10]:
		var o := _hung(5.0, 3.0, func(t: int, _m: Mob) -> void: pad.x = 1.0 if t >= Widow.WARNS - ago else 0.0, 90)
		truth("widow      she only walks %d ticks before it lands: %.0f" % [ago, o.lost], o.lost == 15.0)
	var rolls := []
	for at: int in [16, 26, 34, 38, 44]:
		var o := _hung(5.0, 3.0, func(t: int, _m: Mob) -> void:
			pad.dodge = t == at
			pad.x = -1.0 if t >= at and t < at + 4 else 0.0, 90)
		rolls.append([at, o.lost, o.perfect])
	truth("widow      a roll at any of these ticks saves her, and in the last moment it is a perfect one: %s" % [rolls], rolls.all(func(q: Array) -> bool: return q[1] == 0.0) and rolls[-1][2])
	var up_ := _hung(7.0, 3.0, func(t: int, m: Mob) -> void:                    # a jump is no way out of a shadow
		pad.jump = t == 34
		pad.jump_held = t >= 34 and t < 60, 90)
	truth("widow      she only jumps, straight up into her: %.0f, %d time" % [up_.lost, up_.hits], up_.lost == 15.0 and up_.hits == 1)
	var back := _hung(5.0, 3.0, func(t: int, _m: Mob) -> void: pad.x = 1.0 if t >= 14 and t < 26 else (-1.0 if t >= 26 and t < 38 else 0.0), 90)
	truth("widow      out of the shadow and back into it costs her %.0f" % back.lost, back.lost == 15.0)


## Spread out on the floor she is open to everything, for 48 ticks; then she runs, and hurts nobody.
func _widow_lies() -> void:
	for sword: String in Arm.SWORDS:
		h.take_up(sword, true)
		var o := _hung(5.0, 2.0, func(t: int, m: Mob) -> void:
			var d := m.pos.x - h.pos.x
			if t >= 16 and t < 34:
				pad.x = 1.0
			elif t >= Widow.WARNS + 10 and m.grounded:
				pad.x = signf(d) if absf(d) > 2.2 or h.dir != signf(d) else 0.0
				pad.attack = t % 6 == 0 and absf(d) < 3.2
				pad.attack_held = pad.attack, 150)
		truth("widow      with the %-7s: out of the shadow, back, and at her: blows at %s, gone at %d (she lies until %d), lost %.0f" % [sword, o.landed, o.dead, Widow.WARNS + 4 + Widow.LIES, o.lost], (o.dead > 0 and o.dead <= Widow.WARNS + 4 + Widow.LIES) and o.lost == 0.0)
	h.take_up("katana", true)
	var o := _hung(5.0, 2.0, func(t: int, m: Mob) -> void:                      # she stands in her way wherever she goes
		if t >= 16 and t < 34:
			pad.x = 1.0
		elif m.state in ["about", "run", "leap"] and t > Widow.WARNS:
			h.pos.x = m.pos.x + 0.3 * m.dir, 175)
	truth("widow      on the floor and on her way up she hurts nobody (%.0f), and then she hangs again (%s)" % [o.lost, o.m.state], o.lost == 0.0 and (o.m as Widow).under_beam())
	o = _hung(5.0, 2.0, func(t: int, _m: Mob) -> void: pad.x = 1.0 if t >= 16 and t < 34 else 0.0, 420)
	truth("widow      whoever leaves her alone and stands is asked again: %d time in seven seconds" % o.hits, o.hits >= 1)


## Any shot, or a blow out of the second jump, brings her down before she comes.
func _widow_brought_down() -> void:
	for up: float in [5.0, 7.0, 8.0]:
		for sword: String in ["katana", "giant"]:
			h.take_up(sword, true)
			var o := _hung(up, 1.4, func(t: int, m: Mob) -> void: pad.attack = m.state == "stagger" and t % 4 == 0, 200, func(i: int, m: Mob) -> void:
				var g := i - 40
				pad.jump = g == 0 or (g > 6 and h.vel.y > -0.02 and h.air_jumps > 0 and not h.grounded)
				pad.jump_held = g >= 0
				pad.attack = g > 12 and h.pos.y < 27.0 - up + 4.6 and i % 3 == 0)
			truth("widow      beam %.0f up, %-6s out of the second jump: she falls (dug in: %d), no blow (%.0f), the cut goes straight through her (gone at %d)" % [up, sword, o.dug, o.lost, o.dead], o.dug < 0 and o.lost == 0.0 and o.dead >= 0)
	h.take_up("katana", true)
	h.take_up("smg", true, true)
	for q: Array in [[4.0, 5.5], [5.0, 5.5], [6.0, 6.0]]:
		var o := _hung(q[0], q[1], func(_t: int, _m: Mob) -> void: pass, 80, func(i: int, m: Mob) -> void:
			h.dir = signf(m.pos.x - h.pos.x)
			pad.jump = i == 30 or (i == 50 and q[0] > 5.0)
			pad.jump_held = i >= 30 and i < 80
			pad.shoot = i % 4 == 0 and i > 34
			pad.shoot_held = i > 34 and i < 85)
		truth("widow      beam %.0f up, the SMG out of a jump: a shot brings her down (dug in: %d, %.0f life left), and nothing falls on anybody (%.0f)" % [q[0], o.dug, o.m.hp, o.lost], o.dug < 0 and o.lost == 0.0 and (o.m.dead or o.floor > 0))
	for how: String in ["a beam", "a load of shot"]:
		var o := _hung(5.0, 2.0, func(t: int, m: Mob) -> void:
			if t == 20:
				main.pierce(Vector2(m.pos.x - 6.0, m.middle().y), Vector2(m.pos.x + 6.0, m.middle().y), 0.14, 22.0, 0.1, {}, false, how != "a beam"), 150)
		truth("widow      %s through her brings her down (at %d), no blow (%.0f)" % [how, o.fell, o.lost], o.fell == 20 and o.lost == 0.0)
	h.take_up("smg", true, true)
	h.take_up("katana", true)
	for at: int in [5, 20, 34, 42]:
		var o := _hung(5.0, 2.0, func(t: int, m: Mob) -> void:
			if t == at: m.take(12.0, 1.0, 0.05, 0.0, false, false), 150)
		truth("widow      struck %2d ticks after her claws dug in: over she goes (at %d), lies on her back for %d, no blow (%.0f)" % [at, o.fell, o.up, o.lost], o.fell == at and o.lost == 0.0 and (o.up == Widow.ON_BACK or o.up < 0))


## The first one of a run: held triggers and the heaviest sword do not stop her before she has shown it; and whoever runs in sees her come down.
func _widow_first() -> void:
	for how: String in ["smg", "blows"]:
		var o := _hung(5.0, 5.0, func(t: int, m: Mob) -> void:
			if how == "blows" and t % 11 == 0 and m.state in ["scrape", "drop"]: m.take(60.0, 1.0, 0.1, 0.0, false, true)
			if how == "smg" and t % 5 == 0 and m.state in ["scrape", "drop"]: m.pricked(9.0, 1.0, m.middle(), 0.0, 0.03, false)
			, 70, func(i: int, m: Mob) -> void:
				if how == "blows" and i % 11 == 0: m.take(60.0, 1.0, 0.1, 0.0, false, true)
				if how == "smg" and i % 5 == 0: m.pricked(9.0, 1.0, m.middle(), 0.0, 0.03, false), true)
		truth("widow      the first one under %-5s all the time: digs in all the same, and lands at %d (%.0f left of her)" % [how, o.at, o.m.hp], o.dug > 0 and o.at > 0 and o.m.hp >= Widow.KEEPS - 0.1 and o.lost == 15.0)
	for way: float in [1.0, -1.0]:
		_beamed(5.0, 3, 22)
		fresh(12.5 - 9.5 * way, 27.0)
		h.pos = Vector2(12.5 - 9.5 * way, 27.0)
		main.met.clear()
		main.lands = -999
		var m := foe("widow", 12.5 + 1.0 * way, 27.0) as Widow
		m.news = true
		var hp := h.hp
		var dug := -1
		var lands := Vector2.INF
		for i in 200:
			pad.x = way
			step()
			if m.state == "scrape" and dug < 0:
				dug = i
			if m.state == "land" and lands == Vector2.INF:
				lands = Vector2(m.pos.x - h.pos.x, i)
				break
		truth("widow      she runs in at full speed %+.0f: the first one digs in at %d and lands %.1f cells in front of her at %.0f (she loses %.0f)" % [way, dug, lands.x * way, lands.y, hp - h.hp], dug > 0 and lands != Vector2.INF and lands.x * way > -1.6 and lands.x * way < 4.0)
	pad.clear()


## Whoever she cannot come to cannot shoot her for nothing: she pulls her shells together and goes.
func _widow_shuts() -> void:
	_beamed(5.0, 12, 30)
	fresh(8.0, 27.0)
	main.met["widow"] = true
	var m := foe("widow", 15.0, 27.0) as Widow
	m.threat = 9.0
	for i in 160:
		h.pos = Vector2(8.0, 27.0)
		m.threat = 9.0
		step()
	var near := m.pos.x
	var under := m.under_beam()
	for i in 90:
		h.pos = Vector2(8.0, 27.0)
		if i % 5 == 0:
			m.pricked(9.0, 1.0, m.middle(), 0.0, 0.03, false)
		if i == 40:
			m.take(60.0, 1.0, 0.1, 0.0, false, true)
		step()
	truth("widow      she stands outside, the Widow waits at %.1f under her beam (%s); shots glance off (%.0f left) and she draws back to %.1f" % [near, under, m.hp, m.pos.x], under and near > 12.0 and m.hp == 55.0 and m.pos.x > near + 2.0 and m.under_beam())


## Two of them: one comes, the other only creeps.
func _widow_two() -> void:
	_beamed(5.0)
	fresh(12.5, 27.0)
	main.met["widow"] = true
	var a := foe("widow", 8.0, 27.0) as Widow
	var b := foe("widow", 17.0, 27.0) as Widow
	var both := 0
	var falls := 0
	var by := {}
	for i in 1800:
		h.safe = 9
		h.pos = Vector2(12.5, 27.0)
		for m: Widow in [a, b]:
			m.threat = 9.0
			if m.state == "land" and m.st == 1:
				falls += 1
				by[m] = by.get(m, 0) + 1
		step()
		both += int(a.state in ["scrape", "drop", "land", "lie"] and b.state in ["scrape", "drop", "land", "lie"])
	truth("widow      two of them for half a minute: %d falls, by both (%s), never both at once (%d)" % [falls, by.values(), both], falls >= 6 and by.size() == 2 and both == 0)


## She runs to and fro under her as it comes, for a minute: the Widow never hangs in one thing for good.
func _widow_goes_on() -> void:
	_beamed(5.0)
	fresh(12.5, 27.0)
	main.met["widow"] = true
	main.rng.seed = 11
	var m := foe("widow", 12.5, 27.0) as Widow
	var most := {}
	var falls := 0
	var way := 1.0
	for i in 3600:
		h.safe = 9
		m.threat = 9.0
		if i % 37 == 0:
			way = [1.0, -1.0, 0.0, 0.0][main.rng.randi() % 4]
		pad.x = way if h.pos.x > 5.0 and h.pos.x < 20.0 else signf(12.5 - h.pos.x)
		step()
		falls += int(m.state == "land" and m.st == 1)
		most[m.state] = maxi(most.get(m.state, 0), m.st)
	pad.clear()
	truth("widow      she runs to and fro under her for a minute: %d falls, and she is never stuck: %s" % [falls, most], falls >= 5 and most.turnup < 30 and most.creep < 900 and most.catch < 30 and most.get("run", 0) < 125)


## In her own place: where she may come down, both ways round; that she never leaves her beam; and what is left of her.
func _widow_places() -> void:
	_beamed()
	for q: Array in [["village", 1.0], ["village~", -1.0]]:
		main.run.fixed = PackedStringArray([q[0]])
		main.start()
		main.frozen = 0
		var wide: int = main.level.rooms[0].w
		for spot: Array in [[36.5, 28.0], [37.8, 19.0]]:
			var x: float = spot[0] if q[1] > 0.0 else wide - spot[0]
			h.pos = Vector2(x, spot[1])
			for m: Mob in main.mobs:
				m.queue_free()
			main.mobs.clear()
			var m := foe("widow", x, spot[1]) as Widow
			m.roams = 7.0
			step()
			var bad := 0
			for s in m.spots:
				var off: float = main.level.floor_below(s.x, m.beam + 1.0) - s.y
				bad += int(absf(off) > 0.01 or main.lifts.any(func(l: Lift) -> bool: return s.x > l.x0 - 0.9 and s.x < l.x1 + 1.9))
			var from: float = m.spots[0].x if m.spots else 0.0
			var to: float = m.spots[-1].x if m.spots else 0.0
			var out_ := 0
			var lands := 0
			main.met["widow"] = true
			for i in 1500:                                     # she goes up and down under her, and she comes after her
				h.safe = 9
				h.vel = Vector2.ZERO
				var u := clampf(0.5 + 0.7 * sin(i * 0.004), 0.0, 1.0)
				h.pos = Vector2(lerpf(from, to, u), 0.0)
				h.pos.y = main.level.floor_below(h.pos.x, m.beam + 1.0)
				h.last = h.pos
				m.threat = 9.0
				step()
				lands += int(m.state == "land" and m.st == 1)
				out_ += int(m.under_beam() and (m.pos.x < m.from_x - 0.1 or m.pos.x > m.to_x + 0.1 or main.level.inside(m.pos + Vector2(0, -0.3))))
			truth("widow      %-8s beam at row %.0f from %.1f to %.1f, she drops between %.1f and %.1f, none of it at an edge or a lift (%d); %d falls in 25 seconds, never beside her beam (%d)" % [q[0], m.beam, m.from_x, m.to_x, from, to, bad, lands, out_],
				m.has_beam and m.spots.size() > 20 and bad == 0 and lands >= 3 and out_ == 0)
	main.run.fixed = PackedStringArray(["harbour"])
	main.start()
	_beamed(5.0)
	fresh(12.5, 27.0)
	var m := foe("widow", 13.0, 27.0) as Widow
	step(3)
	m.hp = 5.0
	m.take(20.0, 1.0, 0.2, 0.0, false, true)
	step(2)
	truth("widow      cut down she leaves %d pieces, and nothing of her shadow" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() >= Art.chunks["widow"].size())


# ------------------------------------------------------------------ Pole Ferryman
## His hands go to the rear end of the pole while she is so far from him. way: the side of him she stands on. she: what she does at each tick, counted from there: the
## thrust comes at 34, his hands slide from 90 on, the sweep comes at 120. first: the first one of a run.
func _poled(gap: float, way: float, she: Callable, long := 172, first := false, life := 110.0, x := 14.0, y := 27.0) -> Dictionary:
	fresh(x + way * gap, y)
	main.rng.seed = 5
	main.lands = -999
	main.met["ferryman"] = true
	h.dir = -way
	var m := foe("ferryman", x, main.level.floor_below(x, y - 0.3)) as Ferryman
	if first:
		main.met.erase("ferryman")
		m.news = true
	m.dir = way
	m.threat = 9.0
	m.hp = life
	m.go("chase", "idle")
	step()
	m.cooldown = 0
	m.global_cd = 0
	h.pos.x = x + way * gap
	h.last = h.pos
	var out := {began = m.begin(), lost = 0.0, hits = [], landed = [], taken = 0.0, broke = -1, thrust = -1, shift = -1, sweep = -1, rest = -1, dead = -1, perfect = false, m = m}
	if not out.began or m.state != "wind":
		m.from = m.pos
		m.slope = 0.0
		m.step = Ferryman.STEP
		var r := Ferryman.THRUST
		r.position.x += Ferryman.STEP
		m.draws(r)
	var hp := h.hp
	var his := m.hp
	var t := 0
	for i in 900:
		var was := m.state
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m)
		step()
		out.perfect = out.perfect or h.edge > 0
		if h.hp < hp:
			out.hits.append(t)
			out.lost += hp - h.hp
		hp = h.hp
		if m.dead:
			out.dead = t
			out.landed.append(t)
			out.taken += his
			break
		if m.hp < his - 0.01:
			out.landed.append(t)
			out.taken += his - m.hp
			his = m.hp
		if was != m.state:
			match m.state:
				"stagger": out.broke = t
				"thrust": out.thrust = t
				"shift": out.shift = t
				"sweep": out.sweep = t
				"rest": out.rest = t
	pad.clear()
	return out


## Out of his reach, so far.
func _off_him(m: Mob, far: float) -> void:
	pad.x = signf(h.pos.x - m.pos.x) if absf(h.pos.x - m.pos.x) < far else 0.0


func _ferryman() -> void:
	print("\n-- Pole Ferryman")
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for gap: float in [2.4, 3.2, 4.3]:
			var o := _poled(gap, way, still)
			truth("ferryman %+.1f  standing at the end of the pole: hit at %s for %.0f; thrust %d, hands %d, sweep %d, done %d" % [way * gap, o.hits, o.lost, o.thrust, o.shift, o.sweep, o.rest],
				o.began and o.hits == [34] and o.lost == 14.0 and o.thrust == 34 and o.shift == 90 and o.sweep == 120 and o.rest == 164)
		for gap: float in [0.9, 1.25]:                         # his chest is safe
			var o := _poled(gap, way, still)
			truth("ferryman %+.1f  standing at his chest: the thrust goes past her, the sweep does not: %s for %.0f" % [way * gap, o.hits, o.lost], o.hits == [120] and o.lost == 11.0)
		var o := _poled(4.9, way, still)
		truth("ferryman %+.1f  that far away he does not begin (%s), and it would not reach her (%.0f)" % [way * 4.9, o.began, o.lost], not o.began and o.lost == 0.0)
	_ferryman_answers()
	_ferryman_sweep()
	_ferryman_blows()
	_ferryman_first()
	_ferryman_landing()
	_ferryman_guns()
	_ferryman_turns()
	_ferryman_places()


## In through the thrust, or out of its reach and in after it: three blows, and there is no sweep.
func _ferryman_answers() -> void:
	for way: float in [1.0, -1.0]:
		for at: int in [16, 22, 26]:
			var o := _poled(4.2, way, func(t: int, m: Mob) -> void:
				pad.dodge = t == at
				pad.x = -way if t >= at and t < at + 4 else 0.0
				if t > 38:
					_at_him(t, m, 1.9), 135)
			truth("ferryman %+.1f  she rolls in at %d (perfect: %s): blows at %s, broken at %d, sweep %d, she loses %.0f" % [way * 4.2, at, o.perfect, o.landed, o.broke, o.sweep, o.lost],
				o.lost == 0.0 and o.sweep < 0 and (o.dead > 0 or (o.broke > 34 and o.broke < 90)) and (not o.perfect or o.landed.size() == 1 or o.broke == o.landed[0]))
		for far: float in [4.9, 5.9]:
			var o := _poled(4.2, way, func(t: int, m: Mob) -> void:
				if t >= 18 and t < 36:
					_off_him(m, far)
				elif t >= 36:
					_at_him(t, m, 1.9), 135)
			truth("ferryman %+.1f  she waits %.1f away and goes in: blows at %s, broken at %d, sweep %d, she loses %.0f" % [way * 4.2, far, o.landed, o.broke, o.sweep, o.lost],
				o.lost == 0.0 and o.landed.size() >= 3 and o.sweep < 0 and o.broke > 34 and o.broke < 113)
		var o := _poled(4.2, way, func(t: int, m: Mob) -> void: pad.x = -way if t >= 15 else 0.0, 60)
		truth("ferryman %+.1f  she only runs in from the glint on: she loses %.0f, that is too late" % [way * 4.2, o.lost], o.lost == 14.0)
		o = _poled(2.6, way, func(t: int, m: Mob) -> void: pad.x = -way if t >= 15 and absf(m.pos.x - h.pos.x) > 1.1 else 0.0, 60)
		truth("ferryman %+.1f  the same from half as far is in time (%.0f)" % [way * 2.6, o.lost], o.lost == 0.0)


## The low one: over it, or it takes her feet away. Whoever stops after two blows has to think of it; from the third on there is none.
func _ferryman_sweep() -> void:
	for way: float in [1.0, -1.0]:
		for gap: float in [0.9, 1.25]:
			var tried := []
			for at: int in [104, 109, 113, 116]:
				tried.append(_poled(gap, way, func(t: int, _m: Mob) -> void: _leaps(t, at), 140).lost)
			truth("ferryman %+.1f  she jumps 14, 19, 23, 26 ticks into the change of hands: %s" % [way * gap, tried], tried == [0.0, 0.0, 0.0, 0.0])
			var o := _poled(gap, way, func(t: int, _m: Mob) -> void: _leaps(t, 92, 4), 140)
			truth("ferryman %+.1f  a small jump before it glints is long over: she loses %.0f" % [way * gap, o.lost], o.lost == 11.0)
			tried.clear()
			for at: int in [104, 112]:
				tried.append(_poled(gap, way, func(t: int, _m: Mob) -> void:
					pad.dodge = t == at
					pad.x = way if t >= at and t < at + 4 else 0.0, 140).lost)
			truth("ferryman %+.1f  or rolls away at 104, 112: %s" % [way * gap, tried], tried == [0.0, 0.0])
		var two := func(t: int, _m: Mob) -> void:
			pad.attack = t in [44, 55]
			pad.attack_held = pad.attack
		var o := _poled(1.25, way, two, 172)
		truth("ferryman %+.1f  two blows (%s), and she stands there: she loses %.0f at %s" % [way * 1.25, o.landed, o.lost, o.hits], o.landed.size() == 2 and o.hits == [120] and o.lost == 11.0 and o.broke < 0)
		o = _poled(1.25, way, func(t: int, m: Mob) -> void:
			two.call(t, m)
			_leaps(t, 113, 20)
			if t > 122:
				_at_him(t, m, 1.9), 164)
		truth("ferryman %+.1f  two blows, over the pole, and at him again: blows at %s, she loses %.0f" % [way * 1.25, o.landed, o.lost], o.landed.size() >= 3 and o.lost == 0.0 and o.broke < 0)
		o = _poled(4.2, way, func(t: int, _m: Mob) -> void:      # in one roll through him to his back
			pad.dodge = t == 16
			pad.x = -way if t >= 16 and t < 40 else 0.0, 172)
		truth("ferryman %+.1f  she has got behind him and waits there: he turns with the pole, she loses %.0f at %s" % [way * 4.2, o.lost, o.hits], o.hits == [120] and signf(h.pos.x - o.m.pos.x) == o.m.dir)
	var tried := []
	for side: float in [-1.1, 0.0, 1.0, 2.0, 3.0, 3.5]:         # how far it reaches: in front of him, and a little behind
		fresh(14.0 + side, 27.0)
		var m := foe("ferryman", 14.0, 27.0) as Ferryman
		m.dir = 1.0
		m.from = m.pos
		m.strike_at = m.ahead(Ferryman.SWEEP)
		tried.append(m._where().intersects(h.box()))
	truth("ferryman       the sweep gets her from 1.1 behind him to 3.5 before him: %s" % [tried], tried == [true, true, true, true, true, true])


## Until his hands glint any blow stops him, after that none does; a third one behind his pole brings him down, and so does one after a perfect dodge.
func _ferryman_blows() -> void:
	for q: Array in [[8, false], [20, true]]:
		fresh(12.0, 27.0)
		main.met["ferryman"] = true
		var m := foe("ferryman", 16.0, 27.0) as Ferryman
		m.dir = -1.0
		m.threat = 9.0
		m.go("chase", "idle")
		step()
		m.global_cd = 0
		main.lands = -999
		m.begin()
		step(q[0])
		m.take(26.0, 1.0, 0.0, 0.0, false, true)
		var after := m.state
		step(40)
		truth("ferryman       struck %d ticks into the warning: %s, then %s" % [q[0], after, m.state], (after == "wind") == q[1] and (m.state in ["thrust", "spent"]) == q[1])
	var out := []
	for crit: bool in [false, true]:
		var o := _poled(1.2, 1.0, func(t: int, m: Mob) -> void:
			if t in ([50, 61, 72] if not crit else [50]):
				m.take(26.0, -1.0, 0.0, 0.0, crit, false), 100)
		out.append(o.broke)
	truth("ferryman       ordinary blows break him with the third, at %d; one after a perfect dodge at once, at %d" % out, out == [72, 50])
	var o := _poled(1.2, 1.0, func(t: int, m: Mob) -> void:
		if t in [50, 61]:
			m.take(26.0, -1.0, 0.3, 0.0, false, true)
			m.pricked(1.0, -1.0, m.middle(), 0.0, 0.3, false), 128, false, 400.0)
	truth("ferryman       two of them shake him, but he goes on with what he does: hands %d, sweep %d, he has not moved from his %.2f" % [o.shift, o.sweep, absf(o.m.pos.x - o.m.from.x)], o.shift == 90 and o.sweep == 120)
	o = _poled(1.2, 1.0, func(_t: int, _m: Mob) -> void: pass, 40)
	var m: Ferryman = o.m
	m.hp = 5.0
	m.take(50.0, -1.0, 0.0, 0.0, false, true)
	step(2)
	truth("ferryman       cut down he leaves %d pieces" % main.gore.pieces.size(), m.dead and main.gore.pieces.size() >= Art.chunks["ferryman"].size())
	for sword: String in Arm.SWORDS:
		h.take_up(sword, true)
		o = _poled(4.2, 1.0, func(t: int, q: Mob) -> void:
			if t >= 18 and t < 36:
				_off_him(q, 4.9)
			elif t >= 36:
				_at_him(t, q, 1.9), 126)
		truth("ferryman       with the %-7s: blows at %s, %.0f, broken at %d, dead at %d, she loses %.0f" % [sword, o.landed, o.taken, o.broke, o.dead, o.lost], o.taken >= 45.0 and o.lost == 0.0)
	h.take_up("katana", true)


## The first one of a run shows both his blows, whatever hits him meanwhile. Unless she has found the answer: then he is broken like all of them.
func _ferryman_first() -> void:
	for sword: String in Arm.SWORDS + ["smg", "double", "laser"]:
		var gun: bool = not sword in Arm.SWORDS
		h.take_up(sword if not gun else "katana", true)
		if gun:
			h.take_up(sword, true, true)
		for gap: float in [5.0, 9.0] + ([13.0] if gun else []):
			fresh(18.0, 27.0)
			main.met.erase("ferryman")
			main.lands = -999
			var m := foe("ferryman", 18.0 - gap, 27.0) as Ferryman
			m.news = true
			m.dir = 1.0
			h.dir = -1.0
			var at := -1
			for i in 700:
				h.safe = 9
				var d := m.pos.x - h.pos.x
				if gun:                                         # the laser has to be let go to fire
					pad.shoot = i % (90 if sword == "laser" else 6) == 0
					pad.shoot_held = sword != "laser" or i % 90 < 70
				else:
					pad.attack = i % 6 == 0
					pad.x = signf(d) if absf(d) > 1.6 or signf(d) != h.dir else 0.0
				step()
				if m.dead:
					break
				if m.state == "thrust" and at < 0:
					at = i
				if m.state == "sweep" or m.state == "stagger":
					break
			truth("ferryman       the first one, with the %-7s from %4.1f away, held down: thrust after %d ticks, then %s with %.0f left" % [sword, gap, at, m.state, m.hp], at > 0 and at < 330 and not m.dead and m.state in ["sweep", "stagger"] and (m.hp < 110.0 or sword == "double"))      # its shot ends before his pole does
	h.take_up("katana", true, true)
	pad.clear()


## Where she meets the first one he stands on a landing, one row above the stones she comes over: he makes room for her, and the long one comes first. If she
## will not come up he does something about it all the same.
func _ferryman_landing() -> void:
	for way: float in [1.0, -1.0]:
		for comes: bool in [true, false]:
			fresh(14.0 - way * 5.6, 27.0)
			var boards: Array[Vector2i] = []
			for x in range(12, 17):
				boards.append(Vector2i(x, 26))
				main.level.stands[boards[-1]] = true
			main.met.erase("ferryman")
			main.lands = -999
			h.dir = way
			var m := foe("ferryman", 14.5, 26.0) as Ferryman
			m.news = true
			m.dir = -way
			m.roams = 1.5
			var said := []
			var at := -1
			var hp := h.hp
			for i in 800:
				m.threat = 9.0
				if i > 60 and comes:                            # up on it, and there she stops
					pad.x = way if (h.pos.x - 14.5) * way < -2.2 else 0.0
					pad.jump = i % 30 == 0 and h.pos.y > 26.5
					pad.jump_held = h.pos.y > 25.6 and h.vel.y < 0.0
				step()
				if m.state in ["wind", "shift"] and not m.state in said:
					said.append(m.state)
				if h.hp < hp:
					at = i
					break
			pad.clear()
			truth("ferryman %+.0f    the first one on his landing, she %s: he begins with %s, she is hit after %d ticks" % [way, "comes up to him" if comes else "stays below", said, at],
				at > 0 and (said[0] == "wind" and at < 400 if comes else at > Ferryman.WAITS and at < 500))
			for c in boards:
				main.level.stands.erase(c)


## Nobody shoots him for nothing: he comes behind his pole, and he gets there. The ones after the first too.
func _ferryman_guns() -> void:
	h.take_up("smg", true, true)
	for gap: float in [5.0, 8.0, 12.0]:
		fresh(18.0, 27.0)
		main.met["ferryman"] = true
		main.lands = -999
		var m := foe("ferryman", 18.0 - gap, 27.0) as Ferryman
		m.dir = 1.0
		h.dir = -1.0
		var hp := h.hp
		var at := -1
		for i in 500:
			pad.shoot = i % 6 == 0
			pad.shoot_held = true
			step()
			if m.dead or h.hp < hp:
				at = i if h.hp < hp else -1
				break
		truth("ferryman       she stands there and holds the SMG on him from %.0f away: he is at her after %d ticks, with %.0f left" % [gap, at, m.hp], at > 0 and m.hp < 110.0)
	for way: float in [1.0, -1.0]:                             # from below, where he cannot get down to her: he does not stand there and take it
		fresh(14.0 - way * 6.5, 27.0)
		h.dir = way
		var boards: Array[Vector2i] = []
		for x in range(12, 24) if way > 0.0 else range(4, 16):
			boards.append(Vector2i(x, 25))
			main.level.stands[boards[-1]] = true
		var up := foe("ferryman", 14.0, 25.0) as Ferryman
		up.dir = -way
		up.hp = 400.0
		var stood := 0
		var most := 0
		for i in 900:
			h.pos.x = 14.0 - way * 6.5
			up.threat = 9.0
			pad.shoot = i % 6 == 0
			pad.shoot_held = true
			step()
			stood = stood + 1 if absf(up.pos.x - up.last.x) < 0.004 and up.shot_at > 0 and absf(up.pos.x - h.pos.x) < 8.0 else 0
			most = maxi(most, stood)
		truth("ferryman %+.0f    shot at from below for 15 seconds, and no way down: he stands there at most %d ticks, and loses %.0f" % [way, most, 400.0 - up.hp], most < 40 and up.hp > 100.0)
		for c in boards:
			main.level.stands.erase(c)
		pad.clear()
	var m := foe("ferryman", 20.0, 27.0) as Ferryman
	m.dir = 1.0
	m.state = "chase"
	var front := m.soaks(-1.0)
	var back := m.soaks(1.0)
	m.state = "spent"
	truth("ferryman       of a small shot from the front %.2f gets past the pole he carries, from behind %.2f, and %.2f while he hangs behind it" % [front, back, m.soaks(-1.0)], front < 0.4 and back == 1.0 and m.soaks(-1.0) == 1.0)
	h.take_up("katana", true, true)
	pad.clear()


## With others. His two blows lie 86 ticks apart; if somebody strikes in between, there are 46 to each side. And there are never two poles at once.
func _ferryman_turns() -> void:
	for begins: int in [35, 38, 44, 52]:                      # somebody slow begins right after his thrust, and strikes 47 later
		var other := {at = -1}
		var o := _poled(1.2, 1.0, func(t: int, m: Mob) -> void:
			if t >= begins and other.at < 0 and main.may_strike(other.m):
				other.at = t + 47
			if other.at >= t:
				main.book(other.m, other.at - t + 1)
			if t == 1:
				other.m = main.make("tech", Vector2(30.0, 27.0))
				other.m.meek = true
				other.m.quick = 47, 260)
		var fell: int = other.at
		truth("ferryman       somebody would begin at %d: his blow falls at %d, the thrust at %d, the sweep at %d" % [begins, fell, o.thrust, o.sweep],
			(fell >= o.thrust + 46 and o.sweep >= fell + 46 and o.sweep <= o.thrust + 106) if begins < 47 else (fell < 0 or fell >= o.sweep + 42) and o.sweep == 120)
	fresh(14.0, 27.0)
	main.lands = -999
	var one := foe("ferryman", 10.0, 27.0) as Ferryman
	var two := foe("ferryman", 18.4, 27.0) as Ferryman
	one.dir = 1.0
	two.dir = -1.0
	var both := 0
	var blows := {}
	var last := -99
	var least := 999
	var was := ["", ""]
	for i in 2400:
		h.safe = 9
		h.pos.x = 14.0
		step()
		both += int(one._busy() and two._busy())
		for k in 2:
			var m: Ferryman = [one, two][k]
			m.threat = 9.0
			if m.state != was[k] and m.state in ["thrust", "sweep"]:
				blows[str(k) + m.state] = blows.get(str(k) + m.state, 0) + 1
				least = mini(least, main.beat - last)
				last = main.beat
			was[k] = m.state
	truth("ferryman       two of them, one on each side: both at once %d ticks, %s, at least %d ticks between two blows" % [both, blows, least], both == 0 and least >= 46 and blows.size() == 4)


## Where the floor is not a street: against a wall, on slopes, over an edge, a step below him, on something above him, with a lift beside him.
func _ferryman_places() -> void:
	for way: float in [1.0, -1.0]:                             # she stays at his chest wherever he goes: his hands slide to the middle at once
		fresh(14.0, 27.0)
		main.met["ferryman"] = true
		main.lands = -999
		var m := foe("ferryman", 14.0 - way * 1.0, 27.0) as Ferryman
		m.dir = way
		m.threat = 9.0
		m.go("chase", "idle")
		var hp := h.hp
		var at := -1
		var seen := {}
		for i in 400:
			h.pos.x = m.pos.x + way * 1.0
			m.threat = 9.0
			step()
			seen[m.state] = true
			if h.hp < hp:
				at = i
				break
		truth("ferryman %+.0f    she keeps to his chest and does nothing: he sweeps at %d, without a thrust: %s" % [way, at, seen.keys()], at > 30 and at < 100 and not seen.has("thrust") and seen.has("shift"))
	for x: float in [0.8, 27.2]:                                # his back to a wall, and she before him
		fresh(12.5, 27.0)
		var way := 1.0 if x < 10.0 else -1.0
		var wall: Array[Vector2i] = []
		for y in range(20, 27):
			wall.append(Vector2i(8 if way > 0.0 else 20, y))
			main.level.stands[wall[-1]] = true
		main.met["ferryman"] = true
		main.lands = -999
		var m := foe("ferryman", 9.6 if way > 0.0 else 19.4, 27.0) as Ferryman
		m.dir = way
		m.threat = 9.0
		m.go("chase", "idle")
		h.pos.x = m.pos.x + way * 1.6
		var hp := h.hp
		var at := -1
		for i in 400:
			h.pos.x = m.pos.x + way * 1.6
			m.threat = 9.0
			step()
			if h.hp < hp:
				at = i
				break
		truth("ferryman %+.0f    with a wall behind him he does not wait there either: she is hit at %d" % [way, at], at > 20 and at < 110)
		for gap: float in [7.0, 2.9, 2.2]:                          # and now she stands against that wall. From near by the pole ends in it
			fresh(12.5, 27.0)
			h.pos.x = 9.5 if way > 0.0 else 19.5
			h.last = h.pos
			m = foe("ferryman", h.pos.x + way * gap, 27.0) as Ferryman
			m.dir = -way
			m.threat = 9.0
			m.go("chase", "idle")
			main.lands = -999
			hp = h.hp
			at = -1
			for i in 400:
				step()
				if h.hp < hp:
					at = i
					break
			var end := 0.0
			for i in 12:
				end = maxf(end, ((9.0 if way > 0.0 else 20.0) - m._at("tip").x) * way)
				step()
			truth("ferryman %+.0f    she has her back to the wall, he comes from %.1f away: hit at %d for %.0f by the %s, the pole ends at the wall (%s), %.2f of it inside" % [way, gap, at, hp - h.hp, m.state, m.into_wall, end],
				at > 20 and at < 200 and hp - h.hp == 14.0 and (m.into_wall or gap > 5.0) and end < 0.3)
		for c in wall:
			main.level.stands.erase(c)
	_ferryman_slopes()
	_ferryman_steps()


## On the sloping roofs of the harbour, up and down: he gets to thrust, and it goes along the floor and hits her who stands there.
func _ferryman_slopes() -> void:
	var tried := 0
	var got := 0
	var chest := 0
	var bad := ""
	for i in 34:
		var x := 29.0 + i
		var y: float = main.level.floor_below(x, 6.0)
		if y > 14.0:
			continue
		for way: float in [1.0, -1.0]:
			for gap: float in [3.4, 1.1]:
				fresh(x, y)
				main.lands = -999
				main.met["ferryman"] = true
				var m := foe("ferryman", x, y) as Ferryman
				m.grounded = true
				m.dir = way
				var hx := x + way * gap
				var hy := m.along(hx)
				if not main.level.goes_on(m.pos, hx) or absf(main.level.floor_below(hx, hy - 0.5) - hy) > 0.05 or absf(hy - y) < 0.3:
					continue
				h.pos = Vector2(hx, hy)
				h.last = h.pos
				h.grounded = true
				tried += 1
				m.from = m.pos
				m.slope = m._runs()
				var r := Ferryman.THRUST
				r.position.x += Ferryman.STEP
				m.strike_at = m.ahead(r)
				var thrust: bool = m._where().intersects(h.box())
				m.strike_at = m.ahead(Ferryman.SWEEP)
				var sweep: bool = m._where().intersects(h.box())
				got += int(gap > 2.0 and thrust and sweep)
				chest += int(gap < 2.0 and not thrust and sweep)
				if not sweep or thrust != (gap > 2.0):
					bad += "  %.0f %+.1f (%.2f): %s %s" % [x, way * gap, m.slope, thrust, sweep]
	truth("ferryman       on the slopes of the roof, %d places: the thrust along the floor gets her at %d, goes past her at his chest at %d, and the sweep gets her at all%s" % [tried, got, chest, bad], tried > 20 and got + chest == tried)


## One row lower or higher: his thrust goes over her head there, his sweep does not. If she stays away he keeps his floor for a while, then he comes, over the step.
func _ferryman_steps() -> void:
	var cart: Array[Vector2i] = []
	for x in range(3, 12):
		cart.append(Vector2i(x, 26))
		main.level.stands[cart[-1]] = true
	for q: Array in [[12.8, 27.0, 8.0, 26.0, "a step below him, right under his feet"], [15.6, 27.0, 8.0, 26.0, "a step below him, too far for the sweep"], [19.0, 27.0, 8.0, 26.0, "a step below him, seven cells away"], [8.0, 26.0, 18.0, 27.0, "a step above him"]]:
		fresh(q[0], q[1])
		h.pos = Vector2(q[0], q[1])
		h.last = h.pos
		main.lands = -999
		main.met["ferryman"] = true
		var m := foe("ferryman", q[2], q[3]) as Ferryman
		m.dir = signf(q[0] - q[2])
		m.roams = 2.0
		var hp := h.hp
		var at := -1
		var how := ""
		for i in 700:
			m.threat = 9.0
			step()
			if h.hp < hp:
				at = i
				how = m.state
				break
		truth("ferryman       she stands %s: hit by the %s after %d ticks" % [q[4], how, at], at > 30 and at < 600)
		if q[0] == 19.0:                                        # and home again when she is gone
			main.calm = true
			for i in 1500:
				h.pos = Vector2(26.0, 27.0)
				h.safe = 9
				m.threat = 0.0
				step()
			truth("ferryman       she is gone: he is back on his own floor (%.1f, %.0f)" % [m.pos.x, m.pos.y], m.pos.y < 26.1 and absf(m.pos.x - 8.0) < 3.6)
			main.calm = false
	for c in cart:
		main.level.stands.erase(c)
	fresh(12.5, 27.0)


# ------------------------------------------------------------------ Lantern Keeper
## She stands at 12.5, and so far from her, on this side, the Keeper, who begins to look for her at once. she: what the player does at every tick, counted
## from the moment in which the ring stands still; below 0 it still creeps. low: below half of her life, so there are two rings.
func _lit(gap: float, way: float, she: Callable, long := 130, low := false, x := 12.5, y := 27.0) -> Dictionary:
	fresh(x, y)
	for i in 120:                                            # until the picture is where she is: the Keeper strikes nobody from outside of it
		if Rect2(main.cam, main.view).grow(-0.4).has_point(Vector2(x + way * gap, y - 1.6)):
			break
		step()
	main.rng.seed = 5
	main.lands = -999
	h.dir = way
	var m := foe("keeper", x + way * gap, main.level.floor_below(x + way * gap, y - 0.3)) as Keeper
	m.dir = -way
	m.threat = 9.0
	if low:
		m.hp = m.hp_max * 0.45
	m.go("chase", "idle")
	step()
	m.cooldown = 0
	m.global_cd = 0
	var began := m._may_strike()
	if began:
		m._seeks()
	var out := {began = began, lost = 0.0, hits = [], landed = [], taken = 0.0, broke = -1, fell = [], out = -1, on = -1, dead = -1, perfect = false, off = 99.0, m = m}
	var hp := h.hp
	var his := m.hp
	var t := -Keeper.SEEK
	var many := 0
	for i in 700:
		if main.frozen <= 0:
			t += 1
			if t > long:
				break
			pad.x = 0.0
			she.call(t, m)
		var lit := m.lamp.lit
		many = m.rings.filter(func(r: Keeper.Ring) -> bool: return r.fell < 0).size()
		step()
		out.perfect = out.perfect or h.edge > 0
		if h.hp < hp:
			out.hits.append(t)
			out.lost += hp - h.hp
			hp = h.hp
		if m.dead:
			out.dead = t
			break
		if t == 0 and not m.rings.is_empty():
			out.off = absf(m.rings[0].at.x - h.pos.x)
		if m.rings.filter(func(r: Keeper.Ring) -> bool: return r.fell < 0).size() < many and m.state in ["lift", "strike"]:
			out.fell.append(t)
		if m.hp < his - 0.01:
			out.landed.append(t)
			out.taken += his - m.hp
			his = m.hp
		if lit and not m.lamp.lit:
			out.out = t
		if not lit and m.lamp.lit and out.on < 0:
			out.on = t
		if m.state == "stagger" and out.broke < 0:
			out.broke = t
	pad.clear()
	return out


func _keeper() -> void:
	print("\n-- Lantern Keeper")
	h.take_up("katana", true)
	var still := func(_t: int, _m: Mob) -> void: pass
	for way: float in [1.0, -1.0]:
		for gap: float in [1.2, 3.0, 5.5, 8.0]:
			var o := _lit(gap, way, still)
			truth("keeper %+.1f  she stands still: the ring is %.2f from her, the light falls at %s and hits her at %s for %.0f, the lantern is out from %d to %d" % [way * gap, o.off, o.fell, o.hits, o.lost, o.out, o.on],
				o.began and o.off < 0.1 and o.fell == [42] and o.hits == [42] and o.lost == 18.0 and o.out == 42 and o.on >= 100 and o.on <= 116)
		for to: float in [1.0, -1.0]:
			var tried := []
			for at: int in [8, 15, 20, 24]:
				tried.append(_lit(5.5, way, func(t: int, _m: Mob) -> void: pad.x = way * to if t >= at and t < at + 20 else 0.0).lost)
			truth("keeper %+.1f  she walks out %s her after 8, 15, 20, 24: %s" % [way * 5.5, "towards" if to > 0.0 else "away from", tried], tried == [0.0, 0.0, 0.0, 0.0])
			var late := _lit(5.5, way, func(t: int, _m: Mob) -> void: pad.x = way * to if t >= 33 and t < 60 else 0.0)
			truth("keeper %+.1f  and after 33 it is too late (%.0f)" % [way * 5.5, late.lost], late.lost == 18.0)
		var rolls := []
		var clean := 0
		for at: int in [22, 30, 35, 40]:
			var o := _lit(5.5, way, func(t: int, _m: Mob) -> void:
				pad.dodge = t == at
				pad.x = way if t >= at and t < at + 4 else 0.0)
			rolls.append(o.lost)
			clean += int(o.perfect)
		truth("keeper %+.1f  she rolls at 22, 30, 35, 40: %s, %d of them at the last moment" % [way * 5.5, rolls, clean], rolls == [0.0, 0.0, 0.0, 0.0] and clean >= 2)
		var jumps := []
		for at: int in [16, 24, 30, 38]:                       # one jump, and another one in the air
			jumps.append(_lit(5.5, way, func(t: int, _m: Mob) -> void:
				pad.jump = t == at or t == at + 13
				pad.jump_held = t >= at and t < at + 30).lost)
		truth("keeper %+.1f  jumping up where she stands does not help: %s" % [way * 5.5, jumps], jumps == [18.0, 18.0, 18.0, 18.0])
		var runs := _lit(5.5, way, func(_t: int, _m: Mob) -> void: pad.x = -way if h.pos.x > 3.0 and h.pos.x < 22.0 else 0.0, 60)
		truth("keeper %+.1f  she never stands still: the ring is %.1f behind her (%.0f)" % [way * 5.5, runs.off, runs.lost], runs.lost == 0.0)
	_keeper_punished()
	_keeper_twice()
	_keeper_broken()
	_keeper_first()
	_keeper_shot()
	_keeper_places()
	_keeper_dies()


## Out of the ring, and at her while her lantern is out.
func _keeper_punished() -> void:
	for sword: String in Arm.SWORDS:
		h.take_up(sword, true)
		for gap: float in [5.5, 8.0]:
			var o := _lit(gap, 1.0, func(t: int, m: Mob) -> void:
				if t >= 15 and t < 42:
					pad.x = 1.0 if h.pos.x < 14.1 else 0.0
				elif t >= 42:
					_at_him(t, m, 2.7), 92)
			truth("keeper       with the %-7s from %.1f, out of the ring after 15 and then at her: blows at %s, %.0f while her light is out, she loses %.0f" % [sword, gap, o.landed, o.taken, o.lost], o.taken >= (54.0 if gap < 6.0 else 38.0) and o.lost == 0.0)
	h.take_up("katana", true)
	var o := _lit(5.5, 1.0, func(t: int, m: Mob) -> void:       # through the light, and straight through her
		pad.dodge = t == 37
		pad.x = 1.0 if t >= 37 and t < 41 else 0.0
		pad.attack = t > 60 and t % 4 == 0 and m.state != "stagger", 92)
	truth("keeper       rolled through the light at 37 and cut straight through her: %.0f at %s, she is down at %d" % [o.taken, o.landed, o.broke], o.lost == 0.0 and o.perfect and o.taken >= 90.0 and o.broke > 42)


## Below half of her life: a second ring where she is then, never a third.
func _keeper_twice() -> void:
	for way: float in [1.0, -1.0]:
		var o := _lit(5.5, way, func(t: int, _m: Mob) -> void: pad.x = way if t >= 15 and t < 34 else 0.0, 170, true)
		truth("keeper %+.1f  low: they fall at %s; who leaves the first one and stands is hit by the second (%s, %.0f), and her lantern goes out with that one (%d)" % [way * 5.5, o.fell, o.hits, o.lost, o.out], o.fell == [42, 68] and o.hits == [68] and o.out == 68)
		var tried := []
		for at: int in [34, 40, 46, 50]:
			tried.append(_lit(5.5, way, func(t: int, _m: Mob) -> void: pad.x = way if (t >= 15 and t < 34) or (t >= at and t < at + 20) else 0.0, 100, true).lost)
		truth("keeper %+.1f  low: out of the first at 15, and out of the second at 34, 40, 46, 50: %s" % [way * 5.5, tried], tried == [0.0, 0.0, 0.0, 0.0])
		o = _lit(5.5, way, func(t: int, _m: Mob) -> void: pad.x = -way if t >= 10 and h.pos.x > 3.0 and h.pos.x < 22.0 else 0.0, 100, true)
		truth("keeper %+.1f  low: who runs on is out of both (%.0f)" % [way * 5.5, o.lost], o.lost == 0.0)
	var o := _lit(5.5, 1.0, func(t: int, m: Mob) -> void:
		if t == 20:
			m.hp = m.hp_max * 0.3, 170)
	truth("keeper       what has begun with one ring stays one ring (%s)" % [o.fell], o.fell == [42])


## What holds her up and what does not.
func _keeper_broken() -> void:
	for way: float in [1.0, -1.0]:
		var o := _lit(1.9, way, func(t: int, m: Mob) -> void:
			if t == -20:
				m.take(25.0, way, 0.0, 0.0, false, false), 60)
		truth("keeper %+.1f  one blow while the ring still creeps, and it is gone (%s, %.0f)" % [way * 1.9, o.fell, o.lost], o.fell.is_empty() and o.lost == 0.0)
		for at: int in [7, 10]:
			o = _lit(1.9, way, func(t: int, m: Mob) -> void:
				if t >= at:
					pad.attack = (t - at) % 5 == 0
					pad.x = way if absf(m.pos.x - h.pos.x) > 2.4 else 0.0, 80)
			truth("keeper %+.1f  three blows from the first knock on (begun at %d): at %s, broken at %d, nothing falls (%s), she loses %.0f" % [way * 1.9, at, o.landed, o.broke, o.fell, o.lost], o.broke > 12 and o.broke < 42 and o.fell.is_empty() and o.lost == 0.0)
		o = _lit(1.9, way, func(t: int, _m: Mob) -> void:
			if t >= 22:
				pad.attack = t % 5 == 0, 50)
		truth("keeper %+.1f  the same begun at 22: the light falls (%s), she loses %.0f" % [way * 1.9, o.fell, o.lost], o.broke < 0 and o.fell == [42] and o.lost == 18.0)
	fresh(12.0, 27.0)
	var m := foe("keeper", 14.0, 27.0) as Keeper
	m.dir = -1.0
	m.threat = 9.0
	m.go("chase", "idle")
	step()
	m._lifts(m._place(h.pos.x))
	step(14)
	for i in 3:
		m.take(30.0, 1.0, 0.0, 0.0, false, false)
	truth("keeper       broken with the lantern up: %s, it is dark (%s), no ring (%d, %d on the floor), open to a cut straight through (%s)" % [m.state, not m.lamp.lit, m.rings.size(), main.marks.round_.size(), m.open()],
		m.state == "stagger" and not m.lamp.lit and m.rings.is_empty() and m.open())
	step()
	truth("keeper       and in the same tick nothing lies on the floor any more (%d)" % main.marks.round_.size(), main.marks.round_.is_empty())
	var up := -1
	var on := -1
	for i in 260:
		h.safe = 9
		if i in [30, 40, 50, 60]:
			m.take(26.0, 1.0, 0.0, 0.0, false, false)
		step()
		if m.lamp.lit and on < 0:
			on = i
		if m.state == "rise" and up < 0:
			up = i
	truth("keeper       struck on her knees she is up again after %d ticks, and her lantern burns after %d" % [up, on], up > 40 and up < 70 and on > up and on < up + 50)
	var worst := 0                                           # somebody who does nothing but strike, from right beside her
	var lost := 0.0
	for way: float in [1.0, -1.0]:
		fresh(12.5, 27.0)
		main.rng.seed = 7
		m = foe("keeper", 12.5 + 2.0 * way, 27.0) as Keeper
		m.hp = 9000.0
		m.dir = -way
		m.threat = 9.0
		var wait := 0
		var hp := h.hp
		for i in 1500:
			h.hp = 100.0
			_at_him(i, m, 2.6)
			step()
			lost += 100.0 - h.hp
			wait = 0 if m.state in ["lift", "strike", "dark", "stagger", "rise"] else wait + 1
			worst = maxi(worst, wait)
		pad.clear()
		h.hp = hp
	truth("keeper       somebody who only strikes and strikes loses %.0f in fifty seconds; she goes without her light for %d ticks at most" % [lost, worst], lost >= 90.0 and worst < 170)


## The first one of a run lets her light fall once before anything can kill or break her.
func _keeper_first() -> void:
	for sword: String in Arm.SWORDS + ["smg", "double", "laser"]:
		var gun: bool = not sword in Arm.SWORDS
		h.take_up(sword if not gun else "katana", true)
		if gun:
			h.take_up(sword, true)
		fresh(4.0, 27.0)
		main.met.erase("keeper")
		main.lands = -999
		main.rng.seed = 5
		var m := foe("keeper", 14.0, 27.0) as Keeper
		m.news = true
		m.roams = 3.0
		var set_ := -1
		var came := -1
		var least := 999.0
		for i in 600:
			h.safe = 9
			var d := m.pos.x - h.pos.x
			pad.clear()
			if gun:
				pad.x = signf(d) if absf(d) > (7.0 if sword != "double" else 3.0) else 0.0
				pad.shoot = i % (8 if sword != "laser" else 90) == 0
				pad.shoot_held = sword != "laser" or i % 90 < 80
			else:
				_at_him(i, m, 2.6)
			step()
			if m.state == "lift" and set_ < 0:
				set_ = i
			least = minf(least, m.hp)
			if m.state == "strike" or m.dead or m.state == "stagger":
				came = i
				break
		pad.clear()
		truth("keeper       the first one against the %-7s from the door on: the ring stands after %d, the light falls after %d with %.0f of her life (%s)" % [sword, set_, came, least, m.state], m.state == "strike" and came < 330 and least >= Keeper.KEEPS - 0.1 and not m.debut())
		var two := -1                                        # and then the two rings, before she falls
		var end := -1
		for i in 1400:
			h.safe = 9
			var d := m.pos.x - h.pos.x
			pad.clear()
			if gun:
				pad.x = signf(d) if absf(d) > (7.0 if sword != "double" else 3.0) else 0.0
				pad.shoot = i % (8 if sword != "laser" else 90) == 0
				pad.shoot_held = sword != "laser" or i % 90 < 80
			else:
				_at_him(i, m, 2.6)
			step()
			if m.dead:
				end = i
				break
			if two < 0 and m.twice and m.state in ["lift", "strike", "stagger"]:
				two = i
		pad.clear()
		truth("keeper       and against the %-7s two rings after another %d, and she falls after %d" % [sword, two, end], two > 0 and end > two and end < 1000)
	h.take_up("katana", true)


## Nobody shoots her for nothing.
func _keeper_shot() -> void:
	for q: Array in [["chase", 6.0, Keeper.SHELL], ["lift", 6.0, Keeper.SHELL], ["dark", 6.0, 1.0], ["stagger", 6.0, 1.0], ["chase", 13.5, 0.59 * Keeper.BEYOND]]:
		fresh(5.0, 27.0)
		var m := foe("keeper", 5.0 + q[1], 27.0) as Keeper
		m.dir = -1.0
		m.go(q[0], "idle")
		var was := m.hp
		m.pricked(10.0, 1.0, m.middle(), 0.0, 0.0, false)
		truth("keeper       %-7s a small shot of 10 from %.1f cells does %.2f" % [q[0], q[1], was - m.hp], absf(was - m.hp - 10.0 * float(q[2])) < 0.12)
	h.take_up("smg", true)
	for far: float in [5.0, 8.0, 10.5]:
		fresh(6.0, 27.0)
		main.lands = -999
		var m := foe("keeper", 6.0 + far, 27.0) as Keeper
		m.dir = -1.0
		m.threat = 9.0
		m.go("chase", "idle")
		var falls := 0
		var lost := 0.0
		var hp := h.hp
		for i in 420:
			pad.shoot = i % 8 == 0
			pad.shoot_held = true
			var was := m.state
			h.pos.x = 6.0
			step()
			falls += int(m.state == "strike" and was != "strike")
			lost += maxf(hp - h.hp, 0.0)
			hp = h.hp
			if m.dead:
				break
		truth("keeper       shot at from %.1f cells without a pause: %d times her light falls, %.0f hers, %.0f of the Keeper's left after 7 s" % [far, falls, lost, m.hp], falls >= 2 and lost >= 18.0)
	pad.clear()
	h.take_up("katana", true)


## Steps, slopes, boards, a hole in the wall, an edge, and her own place.
func _keeper_places() -> void:
	var level: Level = main.level
	for q: Array in [[12.5, 27.0, 1], [26.5, 27.3, 1], [48.5, 24.5, 1]]:
		fresh(q[0], q[1])
		var at := Vector2(q[0], level.floor_below(q[0], q[1] - 0.6))
		var l: Array[PackedVector2Array] = main.marks.floors(at, 1.05)
		var from := l[0][0]
		var to := l[-1][-1]
		var off := 0.0
		for f in l:
			for p in f:
				off = maxf(off, absf(level.floor_below(p.x, p.y - 0.2) - p.y))
		truth("keeper       a ring at %.1f lies on %d floor(s) from %.2f, %.2f to %.2f, %.2f, never more than %.2f off the ground" % [q[0], l.size(), from.x, from.y, to.x, to.y, off], l.size() == q[2] and absf(to.x - from.x - 2.1) < 0.02 and off < 0.06)
	for x in range(13, 20):
		level.stands[Vector2i(x, 26)] = true                  # a step beside her, one row high
	var l: Array[PackedVector2Array] = main.marks.floors(Vector2(12.6, 27.0), 1.05)
	truth("keeper       a ring half on a step: %d floors, %s" % [l.size(), l.map(func(f: PackedVector2Array) -> String: return "%.2f to %.2f at %.1f" % [f[0].x, f[-1].x, f[0].y])], l.size() == 2 and l[1][0].y == 26.0)
	var o := _lit(5.5, -1.0, func(_t: int, _m: Mob) -> void: pass, 60, false, 13.4, 26.0)
	truth("keeper       she stands on the step: %.0f" % o.lost, o.lost == 18.0)
	for x in range(13, 20):
		level.stands.erase(Vector2i(x, 26))
	for x: int in [10, 11, 14, 15]:                          # a hole in the floor of two cells, she in it
		for y in [25, 26]:
			level.stands[Vector2i(x, y)] = true
	fresh(13.0, 27.0)
	main.lands = -999
	var m := foe("keeper", 19.0, 27.0) as Keeper
	m.dir = -1.0
	m.threat = 9.0
	m.go("chase", "idle")
	var held := 0
	for i in 300:
		h.pos.x = 13.0
		m.threat = 9.0
		step()
		held += int(m.state == "lift")
	truth("keeper       where nobody could step out no ring stands still (%d), and she goes on (%s)" % [held, m.state], held == 0 and m.state in ["seek", "rest", "chase"])
	for x: int in [10, 11, 14, 15]:
		for y in [25, 26]:
			level.stands.erase(Vector2i(x, y))
	_hood(11, 15, 25, 2)
	o = _lit(5.5, 1.0, func(_t: int, _m: Mob) -> void: pass, 60, false, 12.8, 25.0)
	truth("keeper       she stands on a hood two rows up: the ring is up there with her (%.0f)" % o.lost, o.lost == 18.0)
	_hood(11, 15, 25, 0)
	for way: float in [1.0, -1.0]:                            # she stays where the place has put her
		fresh(12.5 - way * 2.0, 27.0)
		m = foe("keeper", 12.5, 27.0) as Keeper
		m.news = true
		m.roams = 2.0
		main.met.keeper = true
		var most := 0.0
		for i in 900:
			h.safe = 9
			h.pos.x = clampf(12.5 - way * (2.0 + 5.0 * absf(sin(i * 0.01))), 2.0, 23.0)
			m.threat = 9.0
			step()
			most = maxf(most, absf(m.pos.x - 12.5))
		truth("keeper %+.0f    she stays within %.2f cells of her place" % [way, most], most < 2.6)
		h.pos = Vector2(40.0, 24.0)
		h.last = h.pos
		m.pos.x = 12.5 + way * 1.8
		m.go("patrol", "walk")
		for i in 400:
			h.pos = Vector2(58.0, 21.0)
			h.vel = Vector2.ZERO
			m.threat = 0.0
			step()
		truth("keeper %+.0f    nobody there: she paces up and down before it (%s, %.2f)" % [way, m.state, absf(m.pos.x - 12.5)], m.state == "patrol" and absf(m.pos.x - 12.5) < 2.6)
	fresh(12.5, 27.0)                                        # nobody else strikes into her ring
	main.lands = -999
	m = foe("keeper", 18.0, 27.0) as Keeper
	var t := foe("tech", 8.0, 27.0)
	for q: Mob in [m, t]:
		q.threat = 9.0
		q.dir = signf(12.5 - q.pos.x)
	var both := 0
	var falls := 0
	var theirs := 0
	for i in 2400:
		h.safe = 9
		h.pos.x = clampf(h.pos.x + sin(i * 0.013) * 0.05, 9.0, 16.0)
		m.threat = 9.0
		t.threat = 9.0
		var was := [m.state, t.winding_up()]
		step()
		both += int(m.state in ["seek", "lift"] and t.winding_up())
		falls += int(m.state == "strike" and was[0] != "strike")
		theirs += int(t.winding_up() and not was[1])
	truth("keeper       forty seconds with a tech: %d times light, %d blows of his, both at once %d" % [falls, theirs, both], falls >= 5 and theirs >= 5 and both == 0)


## Every ring is gone with her, and her lantern goes on for two seconds.
func _keeper_dies() -> void:
	fresh(12.5, 27.0)
	var m := foe("keeper", 15.0, 27.0) as Keeper
	m.dir = -1.0
	m.threat = 9.0
	m.hp = 100.0
	m.go("chase", "idle")
	step()
	m._lifts(m._place(h.pos.x))
	step(34)
	var lay: int = main.marks.round_.size()
	var hp := h.hp
	m.take(150.0, 1.0, 0.0, 0.0, false, true)
	step(20)
	var left: int = main.marks.round_.size()
	step(40)
	for n: Node in main.fx.get_children():
		if n is Lamp.Fallen:
			n._process(0.0)
	var f: Array = main.fx.get_children().filter(func(n: Node) -> bool: return n is Lamp.Fallen and not n.is_queued_for_deletion())
	var names: Array = main.gore.pieces.map(func(p: Gore.Piece) -> String: return p.chunk.name)
	truth("keeper       cut down with %d rings on the floor: %d left, nothing falls (%.0f), %d pieces, her lantern lies there and burns (%s)" % [lay, left, hp - h.hp, names.size(), f.size() == 1 and f[0].on],
		lay == 2 and left == 0 and hp == h.hp and names.size() == 8 and f.size() == 1 and f[0].on)
	truth("keeper       and no light stands there (%d)" % m.shafts.size(), m.shafts.is_empty())
	if f:
		main.beat += 100
		f[0]._process(0.0)
		truth("keeper       two seconds later it is out (%s)" % f[0].on, not f[0].on)
	fresh(12.5, 27.0)


