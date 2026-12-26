extends "res://tests/feel.gd"
## Measures every weapon: how fast its round is and what it does, and that what only it can do still works.
##   godot --headless --path game --fixed-fps 60 res://tests/arms.tscn

const SIX := ["katana", "giant", "twin", "long", "whip", "motor"]
const THREE := ["laser", "smg", "double"]
const LOADS := 10000                                                 ## the longest wait, in ms, until another thread has read the drawings of a weapon


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["station"]
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad

	print("\n-- one round each, the button pressed again and again: first hit, length, what it does")
	for who: Array in [["katana", 7, 0.92, 133.0], ["giant", 18, 1.57, 264.0], ["twin", 5, 3.48, 202.0], ["long", 5, 1.40, 187.0], ["whip", 8, 1.37, 178.0], ["motor", 8, 2.63, 274.0]]:
		var r := _round(who[0])
		check("%s: press to first hit" % who[0], r.first, who[1], 1.0, "ticks")
		check("%s: from there until it is all over" % who[0], r.long, who[2], 0.1, "s")
		check("%s: what a round does" % who[0], r.did, who[3], 12.0, "damage")

	print("\n-- every hit of a round lands, however far the ones before it have thrown him")
	for n: String in SIX:
		for kind: String in ["wire", "press"]:
			var missed := _misses(n, kind)
			truth("%s against %s%s" % [n, kind, "" if missed.is_empty() else ", but not " + ", ".join(missed)], missed.is_empty())

	print("\n-- the giant sword: through every shield, and nothing knocks it out of her")
	for n: String in ["katana", "giant"]:
		_with(n)
		var riot := foe("riot", 15.9, 17.0)
		riot.dir = -1.0
		_asleep(riot)
		var had := riot.hp
		pad.attack = true
		for i in 30:
			_asleep(riot)
			riot.dir = -1.0
			h.safe = 5
			step()
		truth("%s against a shield from the front: %s" % [n, "goes through" if n == "giant" else "stopped"], (riot.hp < had) == (n == "giant"))
	_with("giant")
	pad.attack = true
	step(6)
	var life := h.hp
	h.hurt(10.0, -1.0, h.pos)
	truth("hurt in the middle of a swing: it costs life, but the swing goes on", h.hp < life and h.state == Hero.S.ATTACK and h.swing == "atk1")
	for far: float in [1.0, 2.4, 3.2]:
		_with("giant")
		var w := foe("wire", 14.0 + far, 17.0)
		w.hp = 10000.0
		w.hp_max = 10000.0
		_all_of_it(w, func() -> bool: return h.state == Hero.S.SLAM_LAND)
		check("%.1f cells away at first: her leap comes down on the one she has thrown away, in front of her by" % far, (w.pos.x - h.pos.x) * h.dir, 1.9, 0.35, "cells")

	print("\n-- the twin blades: what they cut goes on bleeding, and she ends up behind it")
	_with("twin")
	var d := dummy(15.8)
	pad.attack = true
	for i in 20:
		_asleep(d)
		step()
	var then := d.hp
	for i in 120:
		_asleep(d)
		step()
	check("what two cuts bleed in the two seconds after", then - d.hp, 28.0, 4.0, "damage")
	_with("twin")
	d = dummy(15.8)
	_all_of_it(d)
	truth("after the round she stands on its other side", h.pos.x > d.pos.x + 0.5)

	print("\n-- the long katana: every cut opens at the click")
	_with("long")
	d = dummy(15.8)
	var cuts := 0.0
	var opened := 0.0
	var before := d.hp
	var marks := 0
	var done := false
	for t in 200:
		_asleep(d)
		h.safe = 5
		pad.attack = t % 3 == 0 and not done
		step()
		done = done or h.swing == "atk4"
		if d.hp < before:
			if marks > 0 and d.marks.is_empty():
				opened += before - d.hp
			else:
				cuts += before - d.hp
			before = d.hp
		marks = d.marks.size()
	check("the three cuts themselves", cuts, 103.0, 12.0, "damage")
	check("and what opens when the sword is back in", opened, 84.0, 10.0, "damage")
	_with("long", 8.0)
	main.rng.seed = 5                       # damage spreads by a twelfth either way, and once in a while that leaves an archer with a breath of life
	var archer := foe("archer", 17.4, 17.0)
	var cut := 0
	var fell := 0
	var past := 0.0
	for t in 140:
		if is_instance_valid(archer) and archer.alive():
			_asleep(archer)
		h.safe = 5
		pad.x = 1.0 if t < 41 else 0.0
		pad.dodge = t == 24
		pad.attack = t == 41
		step()
		if cut == 0 and archer.hp < archer.hp_max:
			cut = t
		if cut > 0 and not archer.alive():
			fell = t
			past = h.pos.x - archer.pos.x
			break
	truth("an archer she dashes through still stands when the cut is done, and falls apart at the click (%d ticks later)" % (fell - cut), cut > 0 and fell - cut > 15)
	truth("and then she is past him (by %.1f cells)" % past, past > 0.5)

	print("\n-- the whip sword: far, all round, and the light ones come to her")
	_with("whip")
	d = dummy(18.4)
	pad.attack = true
	for i in 20:
		_asleep(d)
		step()
	truth("the first lash hits somebody 4.4 cells away", d.hp < 10000.0)
	_with("whip")
	d = dummy(11.4)
	h.dir = 1.0
	h.combo = 1
	h.combo_left = 30
	pad.attack = true
	for i in 24:
		_asleep(d)
		step()
	truth("the ring hits somebody 2.6 cells behind her", d.hp < 10000.0)
	for who: Array in [["wire", true], ["archer", true], ["riot", false], ["press", false]]:
		_with("whip")
		var m := foe(who[0], 18.6, 17.0)
		m.hp = 5000.0
		m.dir = 1.0
		h.combo = 3
		h.combo_left = 30
		pad.attack = true
		var near := 9.0
		for i in 60:
			_asleep(m)
			h.safe = 5
			step()
			if h.swing == "atk4" and h.state == Hero.S.ATTACK and h.st < 22:
				near = minf(near, absf(m.pos.x - h.pos.x))
		truth("%s: %s (from 4.6 cells to %.1f)" % [who[0], "reeled in" if who[1] else "too heavy, it stays", near], (near < 2.6) == who[1])

	print("\n-- the motor sword: held, it keeps sawing")
	_with("motor")
	d = foe("wire", 15.8, 17.0)
	d.hp = 5000.0
	pad.attack = true
	var free := 0
	for i in 180:
		h.safe = 5
		pad.attack_held = true
		step()
		free += 1 if i > 20 and d.held == 0 else 0
	truth("three seconds later she is still at it", h.swing == "atk1" and h.state == Hero.S.ATTACK)
	truth("and who hangs on it could do nothing (free for %d ticks)" % free, free <= 4)
	check("what three seconds of it do", 5000.0 - d.hp, 350.0, 40.0, "damage")
	pad.attack_held = false
	step(20)
	truth("let go, it ends", h.state == Hero.S.MOVE)

	print("\n-- the laser cannon: the longer the trigger is held, the thicker the beam")
	for who: Array in [[1, 2, 45.0], [70, 5, 230.0]]:
		_with("laser", 5.0)
		d = dummy(10.0)
		var e := dummy(13.0)
		var r := foe("riot", 16.0, 17.0)
		r.hp = 5000.0
		r.dir = -1.0
		var x := h.pos.x
		pad.shoot = true
		for i in who[0] + 60:
			for m: Mob in [d, e, r]:
				_asleep(m)
				m.dir = -1.0
			pad.shoot_held = i < who[0]
			step()
		check("held for %d ticks: %d lamps" % [who[0], who[1]], 10000.0 - d.hp, who[2], who[2] * 0.09, "damage")
		truth("it goes through him, the next one and a shield", 10000.0 - e.hp > who[2] * 0.9 and 5000.0 - r.hp > who[2] * 0.9)
		check("and pushes her back", x - h.pos.x, [0.22, 0.90][int(who[1] == 5)], 0.08, "cells")
	_with("laser")
	pad.jump = true
	pad.jump_held = true
	step(16)
	var high := h.pos.y
	pad.shoot = true
	for i in 40:
		pad.shoot_held = true
		step()
	truth("in the air it holds her while it fills up (sank %.2f cells in 40 ticks)" % (h.pos.y - high), absf(h.pos.y - high) < 0.7 and not h.grounded)

	print("\n-- the red SMG: three shots for a tap, and it fires during everything")
	_with("laser")
	pad.shoot = true
	step(30)
	h.take_up("smg", false)
	var waited := 0
	while h.gun.name != "smg" and waited < 400:
		step()
		await get_tree().process_frame
		waited += 1
	truth("she takes another gun while the last one still cools down", waited < 60 and h.arm.name == "smg")
	_with("smg")
	var smg: Arm = h.gun
	pad.shoot = true
	step(40)
	check("a tap", 30 - smg.rounds, 3, 0.0, "shots")
	for move: String in ["run", "jump", "second jump", "roll"]:
		_with("smg", 8.0)
		smg = h.gun
		smg.rested()
		pad.shoot_held = true
		pad.shoot = true
		pad.x = 1.0
		step(12)
		match move:
			"jump": pad.jump = true
			"second jump":
				pad.jump = true
				step(16)
				pad.jump = true
			"roll": pad.dodge = true
		step(2)
		var had: int = smg.rounds
		step(20)
		truth("%s: %d shots in the next 20 ticks" % [move, had - smg.rounds], had - smg.rounds >= 2)
	_with("smg")
	smg = h.gun
	smg.rested()
	pad.shoot_held = true
	pad.shoot = true
	var empty := 0
	var full := 0
	for i in 400:
		step()
		if empty == 0 and smg.rounds == 0:
			empty = i + 1
		if empty > 0 and full == 0 and smg.rounds == 30:
			full = i + 1
			break
	check("a magazine lasts", empty / 60.0, 2.5, 0.2, "s")
	check("a new one takes", (full - empty) / 60.0, 0.68, 0.1, "s")

	print("\n-- the double-barrel: near is everything, and it lifts her once")
	for who: Array in [[15.9, 100.0], [17.2, 60.0], [19.5, 0.0]]:
		_with("double")
		h.gun.rested()
		d = dummy(who[0])
		pad.shoot = true
		for i in 12:
			_asleep(d)
			step()
		check("somebody %.1f cells away" % (who[0] - 14.0), 10000.0 - d.hp, who[1], 14.0, "damage")
	_with("double")
	h.gun.rested()
	var riot_ := foe("riot", 15.9, 17.0)
	riot_.dir = -1.0
	riot_.hp = 5000.0
	pad.shoot = true
	for i in 40:
		_asleep(riot_)
		step()
	truth("a shield does not help from so near, and he is thrown back (%.1f cells)" % (riot_.pos.x - 15.9), riot_.hp < 5000.0 and riot_.pos.x > 16.8)
	var tops: Array[float] = []
	for shots in 3:
		_with("double")
		h.gun.rested()
		pad.jump = true
		pad.jump_held = true
		var top := 99.0
		for i in 150:
			if (shots > 0 and i == 18) or (shots > 1 and i == 40):
				pad.shoot = true
			step()
			top = minf(top, h.pos.y)
			if i > 5 and h.grounded:
				break
		tops.append(17.0 - top)
	check("a jump", tops[0], 2.33, 0.1, "cells")
	check("a jump and a shot at the ground", tops[1], 4.35, 0.2, "cells")
	truth("a second shot only slows the fall (%.2f and %.2f cells)" % [tops[1], tops[2]], tops[2] < tops[1] + 0.4)

	print("\n-- one sword, one gun, any of them at any time")
	_with("katana")
	h.take_up("smg", true)
	fresh()
	step(300)
	await get_tree().process_frame
	var had_nodes := _nodes()
	h.take_up("giant")
	h.take_up("laser")
	await _loaded()
	truth("a sword and a gun asked for at once: she has both", h.sword.name == "giant" and h.gun.name == "laser" and h.arm == h.gun)
	for n: String in SIX + THREE + SIX + THREE:
		h.take_up(n)
		await _loaded()
		pad.x = 1.0 if h.pos.x < 20.0 else -1.0
		for i in 60:
			pad.jump = i == 10
			pad.attack = i == 30
			pad.shoot = i == 45
			step()
		pad.clear()
		if n in SIX and h.sword.name != n or n in THREE and h.gun.name != n:
			truth("%s is in her hands or on her back" % n, false)
	truth("two of each are drawn, nothing else is kept (%s)" % ", ".join(Art.sets.keys().filter(func(k: String) -> bool: return k.begins_with("hero"))), Art.sets.keys().filter(func(k: String) -> bool: return k.begins_with("hero_")).size() == 2)
	h.take_up("katana", true)
	h.take_up("smg", true)
	fresh()
	step(300)
	await get_tree().process_frame                               # what was thrown away is gone after a frame
	await get_tree().process_frame
	truth("no weapon leaves anything behind (%d things on the stage before, %d now)" % [had_nodes, _nodes()], _nodes() == had_nodes)

	print("\n-- a gamepad")
	await _gamepad()

	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## Every button of a gamepad, sent the way a real one sends them.
func _gamepad() -> void:
	for w: Array in [["A", JOY_BUTTON_A, "jump"], ["X", JOY_BUTTON_X, "attack"], ["B", JOY_BUTTON_B, "dodge"], ["RB", JOY_BUTTON_RIGHT_SHOULDER, "dodge"], ["LB", JOY_BUTTON_LEFT_SHOULDER, "heal"], ["Y", JOY_BUTTON_Y, "shoot"]]:
		var e := InputEventJoypadButton.new()
		e.button_index = w[1]
		e.pressed = true
		var came: bool = await _sent(e, w[2])
		e = e.duplicate()
		e.pressed = false
		truth("%s: %s" % [w[0], w[2]], came and not await _sent(e, w[2]))
	for w: Array in [["left stick to the right: run", JOY_AXIS_LEFT_X, 1.0, "x", 1.0], ["to the left", JOY_AXIS_LEFT_X, -1.0, "x", -1.0], ["right trigger: shoot, and hold it", JOY_AXIS_TRIGGER_RIGHT, 1.0, "shoot_held", true]]:
		var e := InputEventJoypadMotion.new()
		e.axis = w[1]
		e.axis_value = w[2]
		var got: Variant = await _sent(e, w[3])
		e = e.duplicate()
		e.axis_value = 0.0
		truth(w[0], got == w[4] and await _sent(e, w[3]) != w[4])
	_with("katana")
	h.take_up("laser", true)
	step(2)
	var left := InputEventJoypadMotion.new()
	left.axis = JOY_AXIS_TRIGGER_LEFT
	left.axis_value = 1.0
	await _sent(left, "x")
	var press := InputEventJoypadButton.new()
	press.button_index = JOY_BUTTON_RIGHT_STICK
	press.pressed = true
	await _sent(press, "x")
	await _loaded()
	truth("left trigger: the next sword, %s" % h.sword.name, h.sword.name == "giant")
	truth("right stick pressed: the next gun, %s" % h.gun.name, h.gun.name == "smg")
	truth("and the hints name its buttons", Pad.holding == "pad")
	left = left.duplicate()
	left.axis_value = 0.0
	await _sent(left, "x")
	Pad.holding = "keys"


func _sent(e: InputEvent, what: String) -> Variant:
	Input.parse_input_event(e)
	Input.flush_buffered_events()
	pad.read()
	var got: Variant = pad.get(what)
	await get_tree().process_frame
	pad.clear()
	return got


func _with(n: String, x := 14.0, y := 17.0) -> void:
	fresh(x, y)
	h.take_up(n, true)
	step(2)


## Presses strike until the last move of the round is over, or until something else is the case.
func _all_of_it(d: Mob, enough := Callable()) -> void:
	var over := false
	for t in 400:
		_asleep(d)
		h.safe = 5
		pad.attack = t % 3 == 0 and not over
		step()
		over = over or (h.state == Hero.S.ATTACK and h.swing == h.sword.chain[-1])
		h.attack_buf = 0 if over else h.attack_buf
		if over and h.state == Hero.S.MOVE or enough.is_valid() and enough.call():
			return


## Everything the hero and the effects have on the stage.
func _nodes() -> int:
	return h.find_children("*", "", true, false).size() + main.fx.get_child_count() + h.behind.get_child_count() + h.before.get_child_count()


## The moves of a round that did not touch somebody who stood two cells away when it began. The leap of the giant sword is only the way to its last blow.
func _misses(n: String, kind: String) -> Array:
	_with(n)
	var d := foe(kind, 16.0, 17.0)
	d.hp = 10000.0
	d.hp_max = 10000.0
	var last := d.hp
	var hits := {}
	_all_of_it(d, func() -> bool:
		var now := "slam" if h.state in [Hero.S.SLAM, Hero.S.SLAM_LAND] else h.swing if h.state == Hero.S.ATTACK else ""
		if now != "" and now != "atk3" or now == "atk3" and n != "giant":
			hits[now] = hits.get(now, false) or d.hp < last - 4.0           # what only bleeds loses less
		last = d.hp
		return false)
	return hits.keys().filter(func(k: String) -> bool: return not hits[k])


func _round(n: String) -> Dictionary:
	_with(n)
	var d := dummy(15.8)
	var got := {first = 0, long = 0.0, did = 0.0}
	var last := d.hp
	var end := 0
	var over := false                                          # the last of the round has begun
	for t in 600:
		_asleep(d)
		h.safe = 5
		pad.attack = t % 3 == 0 and not over
		step()
		over = over or (h.state == Hero.S.ATTACK and h.swing == h.sword.chain[-1])
		h.attack_buf = 0 if over else h.attack_buf
		if d.hp < last - 0.01:
			if got.first == 0:
				got.first = t + 1
			end = t
			last = d.hp
		if over and h.state == Hero.S.MOVE and t > end + 90:
			break
	got.long = (end - got.first + 1) / 60.0
	got.did = 10000.0 - d.hp
	print("        ", n, " ", got)
	return got


## Waits until she has the weapons she asked for: another thread reads their drawings.
func _loaded() -> void:
	var last := Time.get_ticks_msec() + LOADS
	while (h.coming[0] or h.coming[1]) and Time.get_ticks_msec() < last:
		step()
		await get_tree().process_frame
