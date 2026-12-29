extends "res://tests/arms.gd"
## A weapon that has been worked on hits harder in every way it has, by exactly what Arm.HARDER says, and in nothing else: a blow gives no more life back to her
## than the plain weapon does. From somebody who has hardly any life left it gives back no more than a share of that, however hard it hits.
##   godot --headless --path game --fixed-fps 60 res://tests/harder.tscn
## The same keys on the same ticks and the same dice, three times: plain, + and ++.

const LIFE := 100000.0
const LONG := 200                        ## ticks of one try
const LEFT := 5.0                        ## so much life has somebody who is as good as dead
const WAYS := {                          ## what she does: [tick, key], and "x", "y" for the stick from there on
	"round": [[1, "attack"], [9, "attack"], [18, "attack"], [27, "attack"], [36, "attack"], [45, "attack"], [54, "attack"], [63, "attack"], [80, "attack"], [100, "attack"]],
	"rush": [[1, "dodge"], [13, "attack"]],
	"in the air": [[1, "jump"], [6, "attack"], [16, "attack"]],
	"from above": [[1, "jump"], [16, "y", 1.0], [17, "attack"]],
	"holding on": [[1, "attack"], [1, "holds"]],
	"shoot": [[1, "shoot"], [30, "shoot"], [60, "shoot"]],
	"shoot and hold": [[1, "shoot"], [1, "pulls"], [90, "lets go"]],
	"shoot in the air": [[1, "jump"], [3, "shoot"], [38, "shoot"]],
	"critical": [[1, "edge"], [2, "attack"]],
	"shoot critically": [[1, "edge"], [2, "shoot"]],
}


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["station"]
	main.only = PackedStringArray(["none"])
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	for n: String in Arm.SWORDS + Arm.GUNS:
		print("\n-- %s" % Arm.known(n).title)
		for way: String in WAYS:
			if way.begins_with("shoot") != (n in Arm.GUNS):
				continue
			_same(n, way, false)
			_same(n, way, false, LEFT)
		_same(n, "round" if n in Arm.SWORDS else "shoot and hold", true)
	print("\n-- the cut that opens later, and the small ones that go on bleeding")
	for late: bool in [true, false]:
		var got := []
		for plus in 3:
			_with("katana" if late else "twin")
			h.sword.plus = plus
			var d := dummy(16.0)
			d.hp = LIFE
			main.rng.seed = 5
			if late:
				main.cut_later(d, 3, 100.0, 1.0, h.sword)
			else:
				(h.sword as Arm).struck(d, 1.0)
			step(400)
			got.append(LIFE - d.hp)
		truth("%s: %s" % ["a late cut" if late else "four seconds of bleeding", _says(got)], _right(got))
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


func _right(got: Array) -> bool:
	return got[0] > 0.0 and range(3).all(func(i: int) -> bool: return absf(got[i] / got[0] - Arm.HARDER[i]) < 0.002)


func _says(got: Array) -> String:
	return "%.1f, with + %.1f, with ++ %.1f: %.3f and %.3f times as hard" % [got[0], got[1], got[2], got[1] / maxf(got[0], 0.001), got[2] / maxf(got[0], 0.001)]


## wall: a wall of light stands there, and nobody. life: how much he has.
func _same(n: String, way: String, wall: bool, life := LIFE) -> void:
	var got := []
	var back := []
	for plus in 3:
		h.take_up(("laser" if n == "smg" else "smg") if n in Arm.GUNS else ("giant" if n == "katana" else "katana"), true)      # each time a new one: a saw that has run goes on differently
		_with(n)
		main.ticks = 0
		var a := h.gun if n in Arm.GUNS else h.sword
		a.plus = plus
		h.draw_arm(a)
		step(20)
		h.safe = 9999
		h.combo = 0
		h.air_swings = 0
		h.edge = 0
		h.hp = 1.0
		h.rally = 100.0
		var one: Variant = _stands(wall, 18.6 if way == "rush" else 15.8)      # a roll would take her past him
		if not wall:
			(one as Mob).hp = life
		seed(11)
		main.rng.seed = 11
		var healed := 0.0
		for t in LONG:
			for q: Array in WAYS[way]:
				if q[0] == t + 1:
					_does(q)
			if not wall and (one as Mob).alive():
				_asleep(one)
			h.rally = 100.0
			step()
			healed = maxf(healed, h.hp)
			if not wall and not (one as Mob).alive():          # nothing more to win from him
				break
		got.append(LIFE - one.life if wall else life - maxf(one.hp, 0.0))
		back.append(healed)
		pad.clear()
		if wall:
			(one as Barrier).gone()
			main.walls.clear()
	if got[0] == 0.0 and not wall:                              # that weapon does not have this one, or it does not reach him from there
		print("      %s: not from there" % way)
		return
	if life < LIFE:
		truth("  he has only %d left: it gives her %.2f, %.2f, %.2f" % ([life] + back.map(func(b: float) -> float: return b - 1.0)), range(3).all(func(i: int) -> bool: return got[i] == life and absf(back[i] - 1.0 - life * Hero.RALLY_HIT) < 0.001))
		return
	truth("%s%s: %s" % ["against a wall of light, " if wall else "", way, _says(got)], _right(got))
	if not wall:
		truth("  and it gives her back the same: %.2f, %.2f, %.2f" % back, absf(back[1] - back[0]) < 0.001 and absf(back[2] - back[0]) < 0.001)


func _stands(wall: bool, at: float) -> Variant:
	if not wall:
		var d := dummy(at)
		d.hp = LIFE
		d.hp_max = LIFE
		return d
	var w := Barrier.call_up(main, null, 16, 17.0, 1.0, 1)
	w.shuts()
	w.life = LIFE
	return w


func _does(q: Array) -> void:
	match q[1]:
		"attack": pad.attack = true
		"holds":
			pad.attack_held = true
		"jump":
			pad.jump = true
			pad.jump_held = true
		"dodge": pad.dodge = true
		"shoot": pad.shoot = true
		"pulls": pad.shoot_held = true
		"lets go": pad.shoot_held = false
		"y": pad.y = q[2]
		"edge": h.edge = 30
