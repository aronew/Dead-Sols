extends RefCounted
## Barrel Roll: every roll loads her gun.

var t: Node
var h: Hero


func run(t_: Node) -> void:
	t = t_
	h = t.h
	_double()
	_smg()
	_laser()
	_seen()
	_beat()


func _with(gun: String, sword := "katana", x := 14.0) -> void:
	t.fresh(x)
	h.take_up(sword, true, false)
	h.take_up(gun, true)
	t.with_drinks("barrel")
	h.gun.rested()
	t.step(2)


func _roll(ticks := 1) -> void:
	h.dodge_wait = 0
	t.pad.dodge = true
	t.step(ticks)


func _double() -> void:
	_with("double")
	for q: Array in [[0, 2], [1, 2], [2, 2]]:
		h.gun.loaded = q[0]
		h.gun.loading = -1
		_roll()
		t.truth("the double-barrel: %d shells in it, she rolls, %d" % q, h.state == Hero.S.DODGE and h.gun.loaded == q[1])
		t.step(60)
		h.gun.loaded = 2
	h.gun.loaded = 0
	h.gun.loading = 12
	_roll()
	t.truth("  in the middle of a reload: both are in, and it is shut", h.gun.loaded == 2 and h.gun.loading == -1)
	t.step(60)
	_with("double")
	h.gun.loaded = 0
	_roll(11)
	t.pad.jump = true
	t.step(2)
	t.truth("  a leap out of the roll has it too", h.state == Hero.S.MOVE and not h.grounded and h.gun.loaded == 2)
	_with("double")
	h.gun.loaded = 0
	_roll(16)
	t.pad.shoot = true
	t.step(2)
	t.truth("  and so has a shot straight out of it", h.state == Hero.S.ATTACK and h.swing.begins_with("blast"))
	_with("double")
	h.draw_arm(h.sword)
	h.gun.loaded = 0
	_roll()
	t.truth("  also while it hangs on her back", h.arm == h.sword and h.gun.loaded == 2)
	_with("double")
	t.with_drinks("")
	h.gun.loaded = 0
	h.gun.loading = -1
	_roll(3)
	t.truth("  without the drink nothing of it", h.gun.loaded == 0)


func _smg() -> void:
	_with("smg")
	for q: int in [0, 7, 29]:
		h.gun.rounds = q
		h.gun.loading = 20 if q == 0 else -1
		_roll()
		t.truth("the red SMG with %d rounds: all thirty" % q, h.gun.rounds == 30 and h.gun.loading == -1)
		t.step(60)
	h.gun.rounds = 0
	_roll()
	t.pad.shoot_held = true
	var before: int = h.gun.fired
	t.step(20)
	t.pad.shoot_held = false
	t.check("  it fires on in the same roll", h.gun.fired - before, 4, 1, "shots")


func _laser() -> void:
	_with("laser")
	for q: Array in [[0.0, 1.0], [1.4, 2.4], [2.0, 3.0], [2.5, 3.0], [3.0, 3.0], [4.2, 4.2]]:
		h.gun.fill = q[0]
		_roll()
		t.check("the laser cannon with %.1f lamps" % q[0], h.gun.fill, q[1], 0.05, "lamps")
		t.step(60)
	_with("laser", "katana", 6.0)
	_roll(24)
	t.step(20)
	var d: Mob = t.dummy(h.pos.x + 4.0)
	t.pad.shoot = true
	t.step(1)
	t.step(12)
	t.truth("  a roll and one tap: a beam of three lamps", h.gun.lit == 3)
	t.check("  it does", 10000.0 - d.hp, 85.0, 7.0, "damage")
	h.gun.rested()
	_roll()
	t.step(180)
	t.check("  what she does not fire runs out again", h.gun.fill, 2.0, 0.01, "lamps")


## Something flies into the gun, it clicks, and its glass nods: inside the roll, and only when there was room for it.
func _seen() -> void:
	for gun: String in Arm.GUNS:
		_with(gun)
		var d: Drink = t.main.drinks.of("barrel")
		var at := -1
		t.main.hud.arms_shown[1] = 0.0
		h.gun.set({"smg": "rounds", "double": "loaded", "laser": "fill"}[gun], 1)
		_roll()
		var shown: bool = d.flies.visible
		for i in 24:
			if t.main.drinks.nod("barrel") > 0.0 and at < 0:
				at = h.st
			t.step()
		t.truth("%s: the load is seen on its way" % gun, shown)
		t.check("  and clicks in the roll", at, 8, 1, "ticks")
		t.truth("  the card jumps, and then all is still", t.main.hud.arms_shown[1] > 0.0 and not d.flies.visible)
		_with(gun)
		h.gun.set("fill", 3.0)
		_roll(24)
		t.truth("  a full one: nothing", t.main.drinks.nod("barrel") == 0.0)
	_with("double")
	h.gun.loaded = 0
	_roll(3)
	t.main.drinks.dropped()
	t.truth("put somewhere else in the middle of it: nothing flies on", not t.main.drinks.of("barrel").flies.visible)
	t.step(10)
	t.truth("  and nothing clicks", t.main.drinks.nod("barrel") == 0.0)


## Somebody who stands there and has life enough: what she does to him in twenty seconds with the double-barrel. She fires whenever she can.
func _beat() -> void:
	var got := []
	for how: Array in [["", false], ["", true], ["barrel", true]]:
		var drink: String = how[0]
		_with("double")
		t.with_drinks(drink)
		var d: Mob = t.dummy(15.6)
		d.hp = 100000.0
		for i in 1200:
			t._asleep(d)
			h.safe = 5
			var side := signf(d.pos.x - h.pos.x)
			var gap := absf(d.pos.x - h.pos.x)
			t.pad.x = side if gap > 1.9 or side != h.dir else 0.0
			t.pad.shoot = gap < 2.6 and side == h.dir and (drink == "" or h.gun.loaded > 0)
			t.pad.dodge = how[1] and h.gun.loaded == 0 and h.state != Hero.S.DODGE
			t.step()
		t.pad.clear()
		got.append((100000.0 - d.hp) / 20.0)
	print("        the double-barrel alone: %.0f a second when she waits for it, %.0f when she rolls meanwhile, %.0f with the drink" % got)
	t.truth("rolling beats waiting, but not by much", got[2] > maxf(got[0], got[1]) * 1.1 and got[2] < maxf(got[0], got[1]) * 1.45)
