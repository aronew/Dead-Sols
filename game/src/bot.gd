class_name Bot
extends RefCounted
## Plays the room by itself, for recording and for checking that the whole loop works. Run with:  godot --path game -- --bot
## --bot=idle stands still, --bot=run tours the room.
## --bot=clumsy misses about half the warnings, to exercise getting hurt, drinking, dying and starting over.
## It only presses buttons a player could press, and it reads the same warnings.

var game: Node
var script_name := "play"
var t := 0
var think := 0
var press_wait := 0
var jump_hold := 0
var want_x := 0.0
var rng := RandomNumberGenerator.new()
var missed := {}             ## attacks the clumsy bot has decided not to see


func fill(pad: Pad) -> void:
	t += 1
	pad.clear()
	var h: Hero = game.hero
	if h.state == Hero.S.DEAD or t < 110:          # long enough to read the title
		return
	press_wait = maxi(press_wait - 1, 0)
	if script_name == "idle":
		return
	if script_name == "run":
		_run_only(pad, h)
		return
	var foe := _nearest(h)
	if jump_hold > 0:
		jump_hold -= 1
		pad.jump_held = true
	# danger first
	for m: Mob in game.mobs:
		if m is Zealot:
			var left := 999
			if m.state == "windup":
				left = Zealot.WIND - m.st
			elif m.state == "strike" and m.st < Zealot.SWING_LEAD:
				left = Zealot.SWING_LEAD - m.st
			elif m.state == "sweep" and m.st < 20:
				left = 20 - m.st
			if left < 12 and _sees(m) and (m as Zealot).area.grow(0.3).intersects(h.box()) and h.dodge_wait == 0 and h.state != Hero.S.DODGE:
				pad.dodge = true
				pad.x = signf(m.pos.x - h.pos.x)
				return
		elif m is Wisp and (m.state == "dash" or (m.state == "charge" and m.st > 26)) and m.pos.distance_to(h.pos + Vector2(0, -1)) < 4.0 and h.dodge_wait == 0 and _sees(m):
			pad.dodge = true
			pad.x = signf(m.pos.x - h.pos.x)
			return
	if h.hp < 45.0 and h.flasks > 0 and h.grounded and (foe == null or foe.pos.distance_to(h.pos) > 5.0):
		pad.heal = true
		return
	if foe == null:
		_go_to(pad, h, game.dial.at.x)
		if game.dial.near and game.clear_time > 150:
			pad.use = true
		return
	var d := foe.pos - h.pos
	var gap := absf(d.x)
	var high := h.pos.y - foe.pos.y
	if h.state == Hero.S.ATTACK or h.state == Hero.S.SLAM:
		if press_wait == 0 and gap < 3.0 and absf(high) < 2.6:
			pad.attack = true
			press_wait = 7
		if signf(d.x) != h.dir and gap > 0.4:
			pad.x = signf(d.x)
		return
	if not h.grounded:
		pad.x = signf(d.x) if gap > 0.5 else 0.0
		if high < -1.6 and gap < 1.6 and h.vel.y > -0.05:
			pad.y = 1.0
			pad.attack = true
		elif absf(high) < 2.6 and gap < 2.4 and press_wait == 0:
			pad.attack = true
			press_wait = 12
		elif high > 1.0 and h.vel.y > -0.02 and h.air_jumps > 0:
			pad.jump = true
			pad.jump_held = true
		return
	if gap < 2.3 and absf(high) < 1.9:
		if press_wait == 0:
			pad.attack = true
			press_wait = 7
		if signf(d.x) != h.dir:
			pad.x = signf(d.x)
		return
	if high < -2.2 and gap < 3.0 and h.grounded and press_wait == 0:       # it is below: drop through the boards
		pad.y = 1.0
		pad.jump = true
		press_wait = 14
		return
	_go_to(pad, h, foe.pos.x - signf(d.x) * 1.6)
	if high > 1.4 and gap < 3.4 and press_wait == 0:
		pad.jump = true
		pad.jump_held = true
		jump_hold = 8
		press_wait = 20
	elif foe is Zealot and gap > 4.2 and gap < 5.6 and high > -0.6 and int(foe.hp) % 2 == 0 and press_wait == 0:
		pad.jump = true
		pad.jump_held = true
		jump_hold = 8
		press_wait = 40


func _nearest(h: Hero) -> Mob:
	var best: Mob = null
	var score := 1e9
	for m: Mob in game.mobs:
		var s := absf(m.pos.x - h.pos.x) + absf(m.pos.y - h.pos.y) * 1.4 + (0.0 if m.aware() else 2.0)
		if s < score:
			score = s
			best = m
	return best


func _go_to(pad: Pad, h: Hero, x: float) -> void:
	var d := x - h.pos.x
	pad.x = signf(d) if absf(d) > 0.3 else 0.0
	if pad.x != 0.0 and h.wall != 0 and h.grounded:
		pad.jump = true
		pad.jump_held = true
		jump_hold = 8


## A tour of the movement: run, hop, double jump, platforms, slam, dodge.
func _run_only(pad: Pad, h: Hero) -> void:
	pad.x = 1.0
	var plan := {70: "jump", 96: "jump", 150: "dodge", 200: "jump", 222: "jump", 262: "jump", 284: "jump", 330: "slam", 400: "dodge", 440: "jump", 462: "jump", 500: "attack", 540: "jump", 562: "jump"}
	if plan.has(t):
		match plan[t]:
			"jump":
				pad.jump = true
				jump_hold = 8
			"dodge": pad.dodge = true
			"attack": pad.attack = true
			"slam":
				pad.y = 1.0
				pad.attack = true
	if jump_hold > 0:
		jump_hold -= 1
		pad.jump_held = true


## One decision per attack, made the moment it starts to matter.
func _sees(m: Mob) -> bool:
	if script_name != "clumsy":
		return true
	var key := m.get_instance_id()
	var old: Array = missed.get(key, [-999, true])
	if t - old[0] > 45:
		old = [t, rng.randf() < 0.45]
	missed[key] = [t, old[1]]
	return old[1]
