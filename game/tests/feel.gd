extends Node
## Measures how the hero actually moves and fights, and fails if a change drifts from the numbers the game is tuned to.
##   godot --headless --path game --fixed-fps 60 res://tests/feel.tscn

var fails := 0
var main: Node
var h: Hero
var pad: Pad


func check(what: String, got: float, want: float, slack: float, unit := "") -> void:
	var ok := absf(got - want) <= slack
	if not ok:
		fails += 1
	print("%s  %-52s %8.3f %-8s target %.3f ± %.3f" % ["ok  " if ok else "FAIL", what, got, unit, want, slack])


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func step(n := 1) -> void:
	for i in n:
		main.ticks += 1
		main.fx.tick()
		main.gore.tick()
		if main.frozen > 0:
			main.frozen -= 1
			h.remember_only()
		else:
			main._world_tick()
		pad.jump = false
		pad.attack = false
		pad.dodge = false
		pad.heal = false
		pad.shoot = false


func fresh(x := 14.0, y := 17.0) -> void:
	for m: Mob in main.mobs:
		m.queue_free()
	main.mobs.clear()
	for s: Shot in main.shots_in_air:
		s.queue_free()
	main.shots_in_air.clear()
	for w: Barrier in main.walls:
		w.gone()
	main.walls.clear()
	main.gore.clear()
	pad.clear()
	h.spawn(Vector2(x, y))
	main.frozen = 0
	main.slow_left = 0
	main.ending = 0
	main.calm = false
	step(3)


func foe(kind: String, x: float, y: float) -> Mob:
	return main.make(kind, Vector2(x, y))


## Something to hit that never fights back.
func dummy(x: float, y := 17.0) -> Mob:
	var m := foe("tech", x, y)
	m.hp = 10000.0
	m.hp_max = 10000.0
	m.heavy = 1000.0
	return m


## How far a held jump goes at full speed, straight or out of a roll.
func _leap(rolled: bool) -> float:
	fresh(2.0)
	pad.x = 1.0
	step(40)
	if rolled:
		pad.dodge = true
		step(11)
	var from := h.pos.x
	pad.jump = true
	pad.jump_held = true
	step(1)
	for i in 120:
		if h.grounded:
			break
		step()
	pad.clear()
	return h.pos.x - from


func _asleep(m: Mob) -> void:
	m.go("rest", "idle")
	m.cooldown = 99
	m.threat = 0.0


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["station"]
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad

	print("\n-- running")
	fresh(5.0)
	pad.x = 1.0
	step(1)
	truth("moves on the very tick of the press", h.pos.x > 5.0 or absf(h.vel.x) > 0.0)
	step(50)
	var x0 := h.pos.x
	step(12)
	check("run speed", (h.pos.x - x0) * 5.0, 9.86, 0.25, "cells/s")
	pad.x = 0.0
	x0 = h.pos.x
	step(20)
	# 0.163 cells a tick, times 0.548 every tick, adds up to 0.36
	check("slide after letting go", h.pos.x - x0, 0.36, 0.06, "cells")

	print("\n-- jumping")
	var tap := _jump(false, false)
	var full := _jump(true, false)
	var two := _jump(true, true)
	check("tapped jump", tap.x, 1.42, 0.08, "cells")
	check("held jump", full.x, 2.33, 0.08, "cells")
	check("time in the air", full.y, 0.583, 0.035, "s")
	check("second jump on top", two.x, 4.37, 0.12, "cells")

	fresh(29.4, 15.0)
	pad.x = 1.0
	while h.grounded:
		step()
	step(5)
	pad.jump = true
	pad.jump_held = true
	step()
	truth("a jump still works on the 7th tick after a ledge", h.vel.y < -0.2 and h.air_jumps == 1)
	fresh()
	pad.jump = true
	step(20)
	h.air_jumps = 0
	var early := -1
	for i in 40:
		if early < 0 and h.floor_gap() < 0.9 and h.vel.y > 0.0:
			pad.jump = true
			early = 0
		step()
		if early >= 0:
			if h.vel.y < -0.15:
				break
			early += 1
	truth("a jump pressed 7 ticks before landing counts", early in [7, 8] and h.vel.y < -0.15)
	fresh(43.0, 16.0)
	pad.x = 1.0
	pad.jump = true
	pad.jump_held = true
	step(60)
	check("a jump at a two-cell wall pulls you up", h.pos.y, 14.0, 0.01, "row")
	fresh(24.0, 11.0)
	pad.x = -1.0
	var fell_far := false
	for i in 90:
		step()
		fell_far = fell_far or h.tumble > 0
	truth("a long fall while running ends in a roll, not a stop", fell_far)
	fresh()
	h.pos = Vector2(21.87, 15.003)                            # she hardly falls, a hair under the top of the boxes
	h.last = h.pos
	h.grounded = false
	h.dir = 1.0
	h._go(Hero.S.DODGE)
	h.vel = Vector2(0.2, -0.003)
	step(10)
	truth("in over an edge while she hardly falls: she stands on it", h.grounded and h.pos.y == 15.0 and h.pos.x > 23.0)

	print("\n-- rolling")
	fresh(12.0)
	pad.dodge = true
	pad.x = 1.0
	step()
	truth("safe on the very tick of the press", h.invulnerable())
	pad.x = 0.0
	x0 = h.pos.x
	var n := 1
	while h.state == Hero.S.DODGE:
		step()
		n += 1
	check("length of a roll", n / 60.0, 0.4, 0.034, "s")
	check("distance of a roll", h.pos.x - x0, 5.6, 0.5, "cells")

	var plain := _leap(false)
	var far := _leap(true)
	check("a running jump", plain, 5.69, 0.25, "cells")
	check("a jump out of a roll keeps its speed", far, 8.23, 0.35, "cells")

	print("\n-- striking")
	fresh(14.0)
	var d := dummy(15.8)
	var hits: Array[int] = []
	var last_hp := d.hp
	var t := 0
	pad.attack = true
	while hits.size() < 4 and t < 260:
		_asleep(d)
		h.safe = 5
		pad.attack_held = true
		step()
		t += 1
		if d.hp < last_hp - 1.0:
			hits.append(t)
			last_hp = d.hp
	check("press to first hit", hits[0] if hits.size() > 0 else 99, 7, 0.0, "ticks")
	check("first to fourth hit, button held", (hits[3] - hits[0]) / 60.0 if hits.size() == 4 else 9.0, 0.92, 0.10, "s")
	check("the four blows together", 10000.0 - d.hp, 135.0, 9.0, "damage")
	pad.attack_held = false
	fresh(14.0)
	d = dummy(18.6)
	pad.dodge = true
	pad.x = 1.0
	step(16)
	pad.attack = true
	last_hp = d.hp
	for i in 16:
		_asleep(d)
		step()
	truth("strike out of a roll becomes a rush", h.swing == "rush" and d.hp < last_hp)
	fresh(14.0)
	d = foe("tech", 15.7, 17.0)
	d.hp = 400.0
	var rose := 0.0
	pad.attack_held = true
	pad.attack = true
	for i in 90:
		if d.grounded:
			_asleep(d)
		h.safe = 5
		step()
		rose = maxf(rose, 17.0 - d.pos.y)
	pad.attack_held = false
	check("the fourth blow lifts a light enemy", rose, 1.2, 0.2, "cells")

	print("\n-- the promise of a fight: every blow is announced, every blow can be rolled through")
	for who: Array in [["tech", 2.2, 36, 18.0], ["riot", 2.4, 31, 16.0], ["press", 2.6, 48, 24.0]]:
		main.rng.seed = 7
		var got := _windup(who[0], who[1], "windup", false)
		check("%s: from raising the arm to the blow" % who[0], got.x, who[2], 2.0, "ticks")
		check("%s: what it costs to stand still" % who[0], got.y, who[3], 0.01, "life")
		got = _windup(who[0], who[1], "windup", true)
		check("%s: what it costs to roll on the red glint" % who[0], got.y, 0.0, 0.0, "life")
	truth("a blow rolled through at the last moment arms the double hit", h.edge > 0)

	print("\n-- the cut straight through")
	for who: Array in [["tech", 2.2], ["riot", 2.4], ["press", 2.6]]:
		main.rng.seed = 7
		_windup(who[0], who[1], "windup", true)
		var c := _cut()
		truth("%s: striking after a roll at the last moment cuts straight through" % who[0], c.cut)
		truth("%s: nothing can touch him on the way, and nobody moves" % who[0], c.safe and c.still)
		check("%s: from the strike to standing behind it" % who[0], c.passed, 8, 1.0, "ticks")
		check("%s: the cut opens after he has passed" % who[0], c.opened, 14, 2.0, "ticks")
		check("%s: what it does" % who[0], c.power, 95.0, 0.01, "damage")
	fresh(14.0)
	d = dummy(16.4)
	d.go("stagger", "stagger")
	truth("anybody off balance can be cut through as well", _cut().cut)
	step(20)
	h.dir = signf(d.pos.x - h.pos.x)
	pad.attack = true
	step(3)
	truth("but only once for every time they lose their balance", d.state == "stagger" and h.state != Hero.S.CUT)
	fresh(26.6, 15.0)
	d = dummy(28.8, 15.0)
	d.go("stagger", "stagger")
	var c1 := _cut()
	truth("he stops where the floor ends", c1.cut and h.grounded and h.pos.y == 15.0 and h.pos.x < 30.0)
	fresh(52.4, 14.0)
	d = dummy(54.4, 14.0)
	d.go("stagger", "stagger")
	c1 = _cut()
	truth("he stops in front of a wall", c1.cut and h.pos.x < 56.0 and h.pos.y == 14.0)

	print("\n-- enemies turn round, fall to their knees and get up again")
	for who: String in ["tech", "riot", "wire", "press", "archer"]:
		fresh(14.0)
		var w: Walker = foe(who, 17.0, 17.0)
		w.dir = 1.0
		w.threat = 5.0
		w.go("chase", "walk")
		var ticks := 0
		var seen_turning := 0
		while w.dir > 0.0 and ticks < 200:
			h.safe = 5
			w.cooldown = 9
			step()
			ticks += 1
			seen_turning += 1 if w.sprite.clip.name == "turn" else 0
		check("%s: time to turn round, with drawings of its own" % who, minf(ticks, seen_turning), w.turn_time, 1.0, "ticks")
	for who: String in ["tech", "press"]:
		fresh(5.0)
		var w: Walker = foe(who, 24.0, 15.0)
		w.broken()
		main.slow_left = 0
		var knelt := 0
		var rose_ := 0
		for i in 200:
			step()
			knelt += 1 if w.state == "stagger" else 0
			rose_ += 1 if w.state == "rise" else 0
			if w.state not in ["stagger", "rise"]:
				break
		check("%s: how long it stays off balance" % who, knelt / 60.0, 1.4, 0.1, "s")
		truth("%s: it gets up before it fights on" % who, rose_ >= 10)

	print("\n-- arrows and hooks can be struck back")
	for kind: String in ["archer", "wire"]:
		fresh(14.0)
		var a := foe(kind, 21.0, 17.0)
		a.dir = -1.0
		a.threat = 5.0
		var before := a.hp
		var sent := false
		for i in 400:
			for s: Shot in main.shots_in_air:
				if s.by == a and absf(s.pos.x - h.pos.x) < 2.4 + absf(s.vel.x) * 4.0 and h.state == Hero.S.MOVE:
					pad.attack = true
			h.dir = 1.0
			h.safe = 5
			step()
			sent = sent or (a.hp < before if kind == "archer" else a.state == "stagger")
			if sent:
				break
		truth("the archer is hit by its own arrow" if kind == "archer" else "a struck hook tears the Wire Jack off his feet", sent)

	for kind: String in ["archer", "wire"]:
		fresh(14.0)
		var a := foe(kind, 21.0, 17.0)
		a.dir = -1.0
		a.threat = 5.0
		for i in 400:
			h.safe = 5
			step()
			if a.winding_up() and a.st > 20:
				break
		var aimed := a.winding_up()
		a.die(1.0, a.middle(), 0.0)
		step(60)
		truth("%s: beaten while taking aim, both it and the aim are gone" % kind, aimed and main.mobs.is_empty())

	print("\n-- winning life back, and speed after a kill")
	fresh(14.0)
	d = dummy(15.8)
	_asleep(d)
	h.hurt(20.0, -1.0, h.pos)
	step(20)
	h.dir = 1.0
	var low := h.hp
	for i in 6:
		h.won(false, 30.0)
	check("life won back by striking after a wound", h.hp - low, 16.0, 2.6, "life")
	for left: float in [10000.0, 5.0]:
		fresh(14.0)
		d = dummy(15.8)
		_asleep(d)
		d.hp = left
		h.hp = 1.0
		h.rally = 100.0
		main.rng.seed = 5
		main.strike(d.box(), 60.0, 1.0, 0.0, {}, 0.0, false, false, h.sword)
		check("a blow of 60 for somebody who has %d life left: 12 percent of what it took" % left, h.hp - 1.0, 0.12 * minf(left - maxf(d.hp, 0.0), 60.0 * 1.08), 0.0001, "life")
	truth("  which is not 12 percent of the blow", h.hp - 1.0 < 0.7)
	fresh(5.0)
	h.won(true, 0.0)
	h.won(true, 0.0)
	pad.x = 1.0
	step(50)
	x0 = h.pos.x
	step(12)
	check("run speed after two quick kills", (h.pos.x - x0) * 5.0, 12.8, 0.3, "cells/s")

	print("\n-- whoever falls, falls apart")
	for kind: String in ["riot", "wire", "archer", "tech", "press", "drone", "orb", "thug"]:
		fresh(14.0)
		var m := foe(kind, 16.0, 15.4 if kind in Run.AIR else 17.0)
		_asleep(m)
		m.sure = true
		step(2)
		m.heavy = 1000.0
		m.hp = 5000.0
		for i in 5:
			m.sure = true
			m.take(3.0, 1.0, 0.0, 0.4, false, i % 2 == 0)
			step(3)
		var open_: int = m.wounds.size()
		m.hp = 1.0
		m.sure = true
		m.take(50.0, 1.0, 0.2, 0.3, false, true)
		var parts: int = main.gore.pieces.size()
		var most := 0
		var spent := 0
		var ticks := 300
		for i in ticks:
			var t0 := Time.get_ticks_usec()
			main.gore.tick()
			main.gore.body_tick()
			main.gore.show_at(1.0, 1.0, h.pos, Color.WHITE, main.stage, main.world)
			spent = maxi(spent, Time.get_ticks_usec() - t0)
			most = maxi(most, main.gore.drops.size())
		for p: Gore.Piece in main.gore.pieces:
			if not p.still or absf(main.level.floor_below(p.pos.x, p.pos.y) - p.pos.y - p.low.y) >= 0.06:
				print("        %s: still %s, at %.2f %.2f, lowest point %.2f, floor %.2f" % [p.chunk.name, p.still, p.pos.x, p.pos.y, p.pos.y + p.low.y, main.level.floor_below(p.pos.x, p.pos.y)])
		var lie: bool = main.gore.pieces.all(func(p: Gore.Piece) -> bool: return p.still and absf(main.level.floor_below(p.pos.x, p.pos.y) - p.pos.y - p.low.y) < 0.06)
		truth("%-7s %d wounds, %2d pieces that all come to rest on a floor; up to %d drops, %.1f ms for the worst tick" % [kind, open_, parts, most, spent / 1000.0], open_ == 3 and parts == (Art.chunks[kind] as Array).size() and lie and main.gore.drops.is_empty())

	print("\n-- every platform can be reached")
	for p in [[11.0, 17.0, 14.5, 13.0], [18.0, 13.0, 23.6, 11.0], [36.0, 17.0, 36.0, 13.0], [38.0, 13.0, 40.6, 9.0], [47.0, 14.0, 49.0, 10.0]]:
		truth("from row %d up to %d, %d" % [p[1], p[2], p[3]], _reach(p))

	print("\n-- the long ones on her back trail behind her until she stands or turns")
	for w: String in ["giant", "long", "whip"]:
		h.take_up(w, true)
		h.draw_arm(h.gun)
		var o := _swaps(w)
		truth("%-5s running, jumping twice, rolling and shooting: its end goes over to the other side %d times" % [w, o.y], o.y == 0 and o.x > 200)
	h.take_up("katana", true)

	print("\n-- peace until the first move")
	main.start_at = Vector2.ZERO
	main.start()
	pad.clear()
	step(600)
	check("life lost by standing still for 10 seconds", 100.0 - h.hp, 0.0, 0.0)
	pad.x = 1.0
	step(20)
	truth("the station wakes up on the first move", not main.calm)

	print("\n-- the last press wins")
	fresh(14.0)
	h.hp = 40.0
	h.rally = 40.0
	pad.attack = true
	pad.attack_held = true
	step(2)
	pad.heal = true
	step(1)
	for i in 14:
		if h.state != Hero.S.HEAL:
			step(1)
	truth("a drink pressed in the middle of a swing comes right after it", h.state == Hero.S.HEAL)
	pad.clear()
	var keys := Pad.new()
	Input.action_press("right")
	keys.read()
	var before := keys.x
	await get_tree().process_frame
	Input.action_press("left")
	keys.read()
	truth("left pressed while right is still held: he turns at once", before == 1.0 and keys.x == -1.0)
	await get_tree().process_frame
	Input.action_release("left")
	keys.read()
	truth("left let go again: he runs right again", keys.x == 1.0)
	Input.action_release("right")

	print("\n-- the picture")
	fresh(14.0)
	var by := foe("archer", h.pos.x + 5.0, 17.0)
	var off := foe("archer", h.pos.x + 24.0, 17.0)
	step(2)
	main._process(1.0 / 60.0)
	var held_back := off.cloth.all(func(s: Sash) -> bool: return s.stale) and not by.cloth.any(func(s: Sash) -> bool: return s.stale)
	off.pos.x = h.pos.x + 7.0
	off.last = off.pos
	main._process(1.0 / 60.0)
	truth("a sash is drawn when it can be seen, and in the very picture in which it comes into sight", held_back and not off.cloth.any(func(s: Sash) -> bool: return s.stale))
	var turned: Array = get_window().size_changed.get_connections().filter(func(c: Dictionary) -> bool: return c.callable == main._fit)
	truth("a window that changes its shape is measured after the change, not in the middle of it", turned.size() == 1 and turned[0].flags & CONNECT_DEFERRED)

	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## She runs, jumps, jumps again in the air, comes down, rolls and shoots, all in one go: how many ticks the weapon hangs on her back (Worn), and how often its lower end
## changes from behind her to ahead of her or back.
func _swaps(n: String) -> Vector2i:
	var o := Vector2i.ZERO
	var was := 0.0
	var stood := 0                                                      ## it still swings back from how it hung while she stood
	fresh(2.0)
	for t in 230:
		pad.x = 1.0
		pad.jump = t in [30, 48, 150]
		pad.jump_held = t in range(30, 70) or t in range(150, 156)
		pad.dodge = t in [90, 185]
		pad.shoot = t in [112, 160, 205]
		step()
		if h.worn.what != n:
			continue
		var end := cos(deg_to_rad(Worn.HANGS[n][0][1]) + h.worn.turn)
		stood = 12 if h.grounded and absf(h.pos.x - h.last.x) < 0.01 else stood - 1
		if stood > 0:
			was = 0.0
		elif absf(end) > 0.12:
			o.y += int(was * end < 0.0)
			was = end
		o.x += 1
	pad.clear()
	return o


## Stands in front of an enemy and lets it wind up. Returns how long that took, and what it cost.
func _windup(kind: String, gap: float, s: String, roll: bool) -> Vector2:
	fresh(14.0)
	var m := foe(kind, 14.0 + gap, 17.0)
	m.dir = -1.0
	m.threat = 5.0
	m.go("chase", "walk")
	var t := 0
	while m.state != s and t < 600:
		if m.state not in ["chase", s]:
			m.go("chase", "walk")
			m.cooldown = 0
			m.global_cd = 0
		step()
		t += 1
	var life := h.hp
	h.safe = 0
	var n := 0
	while h.hp == life and n < 70:
		if roll and m.danger()[0] <= 9 and h.state == Hero.S.MOVE:
			pad.dodge = true
			pad.x = 1.0
		step()
		n += 1
		if roll and h.edge > 0:
			break
	return Vector2(n, life - h.hp)


## Presses strike and watches the cut: whether it is one, when he stands behind the first enemy, when it opens, what it does.
func _cut() -> Dictionary:
	var m: Mob = main.mobs[0]
	m.hp = 5000.0
	var got := {cut = false, safe = true, still = true, passed = 99, opened = 99, power = 0.0}
	var began := -1
	var behind := -1
	var side := 0.0
	var stood := 0.0
	pad.attack = true
	for i in 80:
		step()
		if began < 0 and h.state == Hero.S.CUT:
			began = i
			got.cut = true
			side = signf(m.pos.x - h.pos.x)
		if began < 0:
			continue
		if m.held > 0 and stood == 0.0:
			stood = m.pos.x
		if m.hp < 5000.0:
			got.opened = i - behind
			got.power = 5000.0 - m.hp
			break
		got.still = got.still and (stood == 0.0 or m.pos.x == stood)
		got.safe = got.safe and (h.invulnerable() or h.state != Hero.S.CUT)
		if behind < 0 and signf(h.pos.x - m.pos.x) == side and absf(h.pos.x - m.pos.x) > m.half + 0.2:
			behind = i
			got.passed = i - began
	return got


func _jump(held: bool, twice: bool) -> Vector2:
	fresh(11.0)
	pad.jump = true
	pad.jump_held = held
	var top := 0.0
	var n := 0
	var used := false
	step()
	n += 1
	while not h.grounded and n < 200:
		if twice and not used and h.vel.y >= -0.01:
			pad.jump = true
			used = true
		step()
		n += 1
		top = maxf(top, 17.0 - h.pos.y)
	return Vector2(top, n / 60.0)


func _reach(p: Array) -> bool:
	fresh(p[0], p[1])
	var used := false
	pad.jump = true
	pad.jump_held = true
	for i in 110:
		pad.x = signf(p[2] - h.pos.x) if absf(p[2] - h.pos.x) > 0.3 else 0.0
		if not used and i > 4 and h.vel.y > -0.03:
			pad.jump = true
			used = true
		step()
		if h.grounded and i > 10 and absf(h.pos.y - p[3]) < 0.01:
			return true
	return false
