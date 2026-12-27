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
	if one in ["", "orb"]:
		_orb()
	if one in ["", "spare"]:
		_spare()
	if one in ["", "runner"]:
		_runner()
	if one in ["", "first"]:
		_first()
	if one in ["", "thug"]:
		_thug()
	if one in ["", "after"]:
		_after()
	if one in ["", "bailiff"]:
		_bailiff()
	if one in ["", "cantor"]:
		_cantor()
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


## The first of a new kind she meets has nobody near it, whichever way the room stands, and later one comes in company. Only a Cantor that comes
## first has somebody with it, one: whom else should it sing?
func _spots() -> void:
	for q: Array in [["towers", "orb"], ["oldtown", "spare"], ["harbour", "runner"], ["oldtown", "thug"], ["harbour", "after"], ["towers", "bailiff"], ["harbour", "cantor"]]:
		var both := 0
		for flip: String in ["", "~"]:
			var r := Room.new(q[0] + "_01" + flip)
			var first: Dictionary = {}
			var pair := true
			for e: Dictionary in r.data.spots:
				if q[1] in e.who and (first.is_empty() or (pair and e.has("alone"))):
					first = e
					pair = not e.has("alone")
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
					if (e.x != first.x or e.y != first.y) and absf(float(e.y) - first.y) < first.get("rows", 7.0) and not (pair and e.y < first.y - 1.0):      # the Cantor hangs under the ceiling: whoever stands higher has a floor between
						var far := Vector2(float(e.x) - first.x, (float(e.y) - first.y) * 2.0).length()
						alone = minf(alone, far)
						near += int(far < 12.0)
				company = [mini(company[0], near), maxi(company[1], near)]
				with = mini(with, all.filter(func(e: Dictionary) -> bool: return e.kind == q[1]).size())
			both += with
			var how := "the first one with %s beside it" % [company] if pair else "the first one alone for %.0f cells" % alone
			truth("%-8s%1s  %-6s at least %d in the room, %s; up to %d in all, nobody in the air (%d): %s" % [q[0], flip, q[1], with, how, many, in_air, names],
				with >= 1 and in_air == 0 and (alone >= 12.0 if not pair else q[1] == "cantor" and company == [1, 1]))
		truth("%-8s   %-6s %d of them, both ways together" % [q[0], q[1], both], both >= 3)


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


# ------------------------------------------------------------------ the first one of a kind, small shots, rings
## Whoever meets a kind for the first time gets to see its blow, and can answer it as ever.
func _first() -> void:
	print("\n-- the first one")
	for q: Array in [["orb", 17.5, 22.5, "aim", "fire"], ["spare", 19.0, 27.0, "spread", "leap"], ["runner", 19.0, 27.0, "windup", "charge"], ["after", 18.5, 27.0, "windup", "thrust"], ["thug", 18.5, 27.0, "back", "punch"]]:
		var let := 0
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
				if m.state == q[4]:
					let += 1
					break
			var goes: bool = m.state == q[4]
			step(6)                                              # with some of them the blade is there a few ticks later
			truth("%-7s begins %d ticks after she is there%s, and lets go" % [q[0], began, ", is struck twice" if hard else ""], began >= 0 and began < 75 and goes and not m.debut())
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
	for q: Array in [["spare", 0.27], ["runner", 0.45], ["orb", 0.6]]:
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
func _bailiff_places() -> void:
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
