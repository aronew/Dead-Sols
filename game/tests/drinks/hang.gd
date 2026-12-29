extends RefCounted
## Hang Time: she does not fall while she shoots.

var t: Node
var h: Hero


func run(t_: Node) -> void:
	t = t_
	h = t.h
	_smg()
	_points_down()
	_laser()
	_double()
	_breaks_off()
	_goes_out()


## Up in the air, two jumps high, with her second jump gone or not.
func _up(gun: String, drink := "hang", twice := false) -> void:
	t.fresh(9.0)
	h.take_up("katana", true, false)
	h.take_up(gun, true)
	t.with_drinks(drink)
	h.gun.rested()
	t.step(2)
	t.pad.jump = true
	t.pad.jump_held = true
	t.step(15)
	if twice:
		t.pad.jump = true
		t.step(15)


func _drink() -> Drink:
	return t.main.drinks.of("hang")


## So many ticks until she is down again, at most.
func _down(most := 400) -> int:
	for i in most:
		if h.grounded:
			return i
		t.step()
	return most


func _smg() -> void:
	var falls := []
	for drink: String in ["", "hang"]:
		_up("smg", drink)
		t.pad.shoot_held = true
		var from := h.pos.y
		t.step(100)
		falls.append(h.pos.y - from)
	t.truth("the red SMG: without the drink she is down long before", falls[0] > 2.0)
	t.check("  with it she does not sink", falls[1], 0.0, 0.35, "cells")
	t.truth("  and its glass nods once, not all the time", t.main.drinks.nod("hang") == 0.0)
	t.pad.shoot_held = false
	t.step(1)
	t.truth("  she lets go of the trigger, and falls", h.vel.y >= 0.0 and _down() < 40)

	_up("smg")
	t.pad.shoot_held = true
	t.check("  one magazine holds her", _down(), 170, 12, "ticks")
	t.pad.shoot_held = false

	_up("smg")
	var n := 0
	for i in 400:                                                # in short bursts: it is one float, however she divides it
		t.pad.shoot_held = i % 20 < 12
		h.gun.rounds = 30
		n += 1 if _drink().on else 0
		h.pos.y = minf(h.pos.y, 12.0)
		t.step()
	t.truth("  a magazine that never ends does not hold her longer (%d ticks)" % n, n <= 152 and n > 120)
	h.gun.rounds = 30
	t.pad.shoot_held = false
	_down()
	t.step(2)
	t.truth("  the floor gives it back", _drink().left == 150 and not _drink().spent)

	_up("smg", "hang", true)
	while h.vel.y < 0.2:
		t.step()
	var fast := h.vel.y
	var y := h.pos.y
	t.pad.shoot_held = true
	t.step(30)
	t.truth("  it catches her in a fall (%.2f cells a tick)" % fast, fast > 0.1 and absf(h.vel.y) < 0.02)
	t.check("  within", h.pos.y - y, 0.25, 0.25, "cells")

	var ways := []
	for shoots: bool in [false, true]:
		_up("smg")
		t.pad.shoot_held = shoots
		t.pad.x = 1.0
		for i in 60:
			h.pos.y = 11.0
			t.step()
		var x := h.pos.x
		t.step(5)
		ways.append((h.pos.x - x) / 5.0)
		t.pad.clear()
	t.check("  she drifts at half her speed", ways[1] / ways[0], 0.5, 0.03, "")


## Down goes the gun, at whoever is there, and he is hit.
func _points_down() -> void:
	for q: Array in [[1.6, "hang_near"], [4.6, "hang"], [10.5, "hang_far"]]:
		_up("smg", "hang", true)
		h.pos = Vector2(9.0, 13.2)
		var m: Mob = t.dummy(9.0 + q[0])
		t.pad.shoot_held = true
		var clips := {}
		for i in 90:
			t._asleep(m)
			t.step()
			clips[h.sprite.clip.name] = true
		t.truth("somebody %.1f cells ahead and below: %s, and he is hit (%.0f)" % [q[0], h.sprite.clip.name, 10000.0 - m.hp], h.sprite.clip.name == q[1] and m.hp < 9960.0)
		t.pad.shoot_held = false
		t.step(9)
		t.truth("  she lets go: it comes up again", not h.sprite.clip.name.begins_with("hang"))
	_up("smg", "hang", true)
	h.pos = Vector2(9.0, 13.2)
	var up: Mob = t.foe("drone", 13.0, 12.6)
	up.hp = 10000.0
	t.pad.shoot_held = true
	for i in 60:
		up.pos = Vector2(13.0, 12.6)
		t.step()
	t.truth("somebody who flies ahead of her: it stays level (%s)" % h.sprite.clip.name, not h.sprite.clip.name.begins_with("hang") and up.hp < 9960.0)
	t.pad.shoot_held = false


func _laser() -> void:
	var rows := []
	for drink: String in ["", "hang"]:
		_up("laser", drink)
		var from := h.pos.y
		t.pad.shoot = true
		t.pad.shoot_held = true
		var most := 0.0
		for i in 145:
			t.step()
			most = maxf(most, h.gun.fill)
			if h.grounded:
				break
		rows.append([h.pos.y - from, most, h.grounded])
		t.pad.shoot_held = false
	t.truth("the laser cannon: without the drink she lands with it", rows[0][2])
	t.check("  with it she does not sink", rows[1][0], 0.0, 0.35, "cells")
	t.truth("  and all five lamps come on in one jump (%.1f)" % rows[1][1], rows[1][1] >= 5.0 or absf(h.gun.fill) > 4.0)
	t.step(3)
	t.truth("  she lets go: the beam", h.swing == "air_fire" and _drink().spent)
	t.step(30)
	t.pad.shoot = true
	t.pad.shoot_held = true
	h.pos.y = 9.0
	t.step(8)
	var y := h.pos.y
	t.step(30)
	t.truth("  and until she lands there is no second one", h.pos.y > y + 1.5)
	t.pad.shoot_held = false


func _double() -> void:
	var ups := []
	for drink: String in ["", "hang"]:
		for shots in [1, 2]:
			_up("double", drink)
			var y := 0.0
			for k in shots:
				if k == 1:                                          # both of them at the top, or one would measure the first one too
					while h.vel.y < 0.0:
						t.step()
				y = h.pos.y
				t.pad.shoot = true
				t.pad.y = 1.0
				t.step(2)
				t.pad.y = 0.0
				t.step(6)
			while h.vel.y < 0.0:
				t.step()
			ups.append(y - h.pos.y)
	t.check("the double-barrel, straight down: the first shot is what it was", ups[2], ups[0], 0.02, "cells")
	t.check("  the second one lifts her", ups[3] - ups[1], 0.9, 0.35, "cells more")
	_up("double")
	for k in 6:
		h.gun.loaded = 2
		h.gun.loading = -1
		h.pos.y = 12.0
		t.pad.shoot = true
		t.pad.y = 1.0
		t.step(12)
		t.pad.y = 0.0
	t.truth("  only once in the air, whatever she loads", _drink().lifted and t.main.drinks.lifts(0.09) == 0.09)


## The last key counts: a jump, a cut, a blow straight down, a roll.
func _breaks_off() -> void:
	for q: Array in [["jump", func() -> bool: return h.vel.y < -0.08], ["attack", func() -> bool: return h.state == Hero.S.ATTACK], ["dodge", func() -> bool: return h.state == Hero.S.DODGE]]:
		_up("smg")
		t.pad.shoot_held = true
		t.step(30)
		var was: bool = _drink().on
		t.pad.set(q[0], true)
		t.step(3)
		t.truth("%s breaks it off at once" % q[0], was and q[1].call())
		t.pad.clear()
		t.step(40)
	_up("smg")
	t.pad.shoot_held = true
	t.step(20)
	t.main.drinks.dropped()
	t.truth("put somewhere else: nothing holds her any more", not _drink().on and not h.gun.hangs)
	t.pad.clear()
	t.step(5)
	t.with_drinks("")
	t.step(2)
	t.truth("the run is over: its strokes go with it", h.behind.get_children().all(func(n: Node) -> bool: return not (n is Node2D and n.draw.get_connections().any(func(c: Dictionary) -> bool: return c.callable.get_object() is Drink))))


## The picture stands still when she is hit, and she lies back in it: the flame of her last shot must not stand before her chest.
func _goes_out() -> void:
	for gun: String in ["smg", "double"]:
		_up(gun)
		var burns := 0
		for i in 40:
			t.pad.shoot = i == 0
			t.pad.shoot_held = true
			t.step()
			burns = burns + 1 if h.gun.flare.visible else 0
			if burns == 2:
				break
		t.pad.shoot_held = false
		h.safe = 0
		h.hurt(5.0, -1.0, h.pos)
		var seen := 0
		for i in 12:
			seen += int(h.gun.flare.visible)
			t.step()
		t.truth("%s: she is hit, and the flame is out (seen for %d ticks)" % [gun, seen], burns == 2 and h.state == Hero.S.HURT and seen == 0)
