extends Node
## Measures how the hero actually moves and fights, and fails if a change drifts from the numbers the game is tuned to.
##   godot --headless --path game res://tests/feel.tscn

var fails := 0
var main: Node
var h: Hero
var pad: Pad


func check(what: String, got: float, want: float, slack: float, unit := "") -> void:
	var ok := absf(got - want) <= slack
	if not ok:
		fails += 1
	print("%s  %-46s %8.3f %-9s target %.3f ± %.3f" % ["ok  " if ok else "FAIL", what, got, unit, want, slack])


func step(n := 1) -> void:
	for i in n:
		main.ticks += 1
		main.fx.tick()
		if main.frozen > 0:
			main.frozen -= 1
			h.remember_only()
		else:
			main._world_tick()
		pad.jump = false
		pad.attack = false
		pad.dodge = false
		pad.heal = false


func fresh(x := 14.0, y := 17.0) -> void:
	for m: Mob in main.mobs:
		m.queue_free()
	main.mobs.clear()
	pad.clear()
	h.spawn(Vector2(x, y))
	main.frozen = 0
	main.slow_left = 0
	h.dodge_wait = 0
	main.calm = false
	step(3)


func foe(kind: String, x: float, y: float) -> Mob:
	var m: Mob = Wisp.new() if kind == "wisp" else Zealot.new()
	m.game = main
	m.room = main.room
	m.hero = h
	m.pos = Vector2(x, y)
	m.last = m.pos
	m.home = m.pos
	main.mobs.append(m)
	main.actors.add_child(m)
	return m


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad

	# run
	fresh(3.0)
	pad.x = 1.0
	step(1)
	check("ticks from press to moving", 1.0 if h.pos.x > 3.0 or absf(h.vel.x) > 0.0 else 2.0, 1.0, 0.0, "ticks")
	step(50)
	var x0 := h.pos.x
	step(12)
	check("run speed", (h.pos.x - x0) * 5.0, 9.86, 0.25, "cells/s")
	pad.x = 0.0
	x0 = h.pos.x
	step(20)
	# 0.163 cells a tick, times 0.548 every tick, adds up to 0.36
	check("slide after letting go", h.pos.x - x0, 0.36, 0.06, "cells")

	# jumps
	var tap := _jump(false, false)
	var full := _jump(true, false)
	var two := _jump(true, true)
	check("tap jump height", tap.x, 1.42, 0.08, "cells")
	check("held jump height", full.x, 2.33, 0.08, "cells")
	check("held jump airtime", full.y, 0.583, 0.035, "s")
	check("double jump height", two.x, 4.37, 0.12, "cells")

	# forgiveness
	fresh(29.4, 15.0)
	pad.x = 1.0
	while h.grounded:
		step()
	step(5)
	pad.jump = true
	pad.jump_held = true
	step()
	check("jump on the 7th tick after leaving a ledge", 1.0 if h.vel.y < -0.2 and h.air_jumps == 1 else 0.0, 1.0, 0.0)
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
	check("jump pressed 6 or 7 ticks before landing", 1.0 if early in [7, 8] and h.vel.y < -0.15 else 0.0, 1.0, 0.0)

	# dodge
	fresh(12.0)
	pad.dodge = true
	pad.x = 1.0
	step()
	check("ticks from press to safe", 1.0 if h.invulnerable() else 2.0, 1.0, 0.0, "ticks")
	pad.x = 0.0
	x0 = h.pos.x
	var n := 1
	while h.state == Hero.S.DODGE:
		step()
		n += 1
	check("dodge length", n / 60.0, 0.4, 0.034, "s")
	check("dodge distance", h.pos.x - x0, 5.6, 0.5, "cells")

	# combo on something that does not fight back
	fresh(14.0)
	var dummy := foe("zealot", 15.8, 17.0)
	dummy.hp = 10000.0
	dummy.hp_max = 10000.0
	dummy.heavy = 1000.0
	var t := 0
	var hits: Array[int] = []
	var last_hp := dummy.hp
	pad.attack = true
	while hits.size() < 3 and t < 200:
		dummy.go("patrol")
		dummy.turn = 5
		dummy.threat = 0.0
		h.safe = 5
		step()
		t += 1
		if dummy.hp < last_hp - 1.0:
			hits.append(t)
			last_hp = dummy.hp
		if t % 4 == 0:
			pad.attack = true
	check("ticks from press to first hit", hits[0] if hits.size() > 0 else 99, 7, 1.0, "ticks")
	check("whole three-hit combo", (hits[2] - hits[0]) / 60.0 if hits.size() == 3 else 9.0, 0.60, 0.14, "s")
	check("combo damage", 10000.0 - dummy.hp, 95.0, 9.0)

	# the promise of the fight: the warning always leaves time, and a dodge always works
	fresh(14.0)
	var z := foe("zealot", 16.2, 17.0)
	z.threat = 5.0
	z.go("chase", "walk")
	while z.state != "windup" and t < 900:
		step()
		t += 1
	var w := 0
	var hp := h.hp
	while h.hp == hp and w < 90:
		step()
		w += 1
	check("zealot wind-up", w / 60.0, 0.6, 0.034, "s")
	check("zealot hit", hp - h.hp, 18.0, 0.01)
	fresh(14.0)
	z = foe("zealot", 16.2, 17.0)
	z.threat = 5.0
	z.go("chase", "walk")
	while z.state != "windup":
		step()
	step(Zealot.WIND - 8)
	pad.dodge = true
	pad.x = 1.0
	step(20)
	check("life lost when dodging on the warning", 100.0 - h.hp, 0.0, 0.0)
	check("perfect dodge bonus is armed", 1.0 if h.edge > 0 else 0.0, 1.0, 0.0)

	# every platform can be reached with jumps the player has
	for p in [[12.0, 17.0, 14.5, 13.0], [18.0, 13.0, 23.6, 11.0], [36.0, 17.0, 36.0, 13.0], [38.0, 13.0, 40.6, 9.0], [47.0, 14.0, 49.0, 10.0]]:
		check("reach platform at %d,%d" % [p[2], p[3]], 1.0 if _reach(p) else 0.0, 1.0, 0.0)
	# ledges
	fresh(43.0, 16.0)
	pad.x = 1.0
	pad.jump = true
	pad.jump_held = true
	step(60)
	check("a jump at a 2-cell wall ends up on top", h.pos.y, 14.0, 0.01, "row")

	# holding the strike button swings on its own, and lands the same three hits
	fresh(14.0)
	var target := foe("zealot", 15.6, 17.0)
	target.hp = 10000.0
	target.state = "rest"
	pad.attack = true
	var landed_hits := 0
	var hold_hp := target.hp
	for i in 60:
		pad.attack_held = true
		target.state = "rest"
		target.st = 0
		step(1)
		if target.hp < hold_hp:
			landed_hits += 1
			hold_hp = target.hp
	pad.attack_held = false
	check("hits in the first second of holding strike", landed_hits, 4.0, 1.0)

	# nobody attacks while the player is still reading the controls
	main.start()
	pad.clear()
	step(600)
	check("life lost by standing still for 10 seconds", 100.0 - h.hp, 0.0, 0.0)
	pad.x = 1.0
	step(20)
	check("the room wakes up on the first move", 0.0 if main.calm else 1.0, 1.0, 0.0)

	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


func _jump(held: bool, twice: bool) -> Vector2:
	fresh(11.5)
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
