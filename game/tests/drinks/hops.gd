extends RefCounted
## Extra Hops: does a hit in the air give one more jump, and is nobody a ladder?

const TALLEST := [7.4, 9.4]      ## how high one alone may lift her, and two, whatever she has in her hands: they are always just where she needs them


## She jumps twice, and cuts or shoots. What she has left of her jumps when the first one is hit, before it and after it.
func _hop(t: Node, m: Mob, how := "attack") -> Array:
	t.pad.jump = true
	t.step(6)
	t.pad.jump = true
	t.step(4)
	var before: int = t.h.air_jumps
	t.pad.set(how, true)
	_until_hit(t, m, how)
	return [before, t.h.air_jumps]


func _until_hit(t: Node, m: Mob, how := "attack") -> void:
	var life := m.hp
	for i in 24:
		t._asleep(m)
		if how == "shoot":                                        # the double-barrel points down as long as she is in the air
			m.pos = t.h.pos + (Vector2(0.0, 2.6) if t.h.gun.name == "double" else Vector2(2.0, 0.0))
			m.vel = Vector2.ZERO
		t.step()
		if m.hp < life:
			return


## So many who are always beside her, however high she is, one after the other. She strikes and jumps as fast as she can. How high she gets before she lands.
func _climbs(t: Node, sword: String, many: int, gun := "") -> float:
	t._with(sword)
	if gun:
		t.h.take_up(gun, true)
	var them: Array[Mob] = []
	for i in many:
		them.append(t.dummy(15.0))
	var top := 0.0
	for i in 600:
		for k in many:
			var m := them[k]
			t._asleep(m)
			m.pos = t.h.pos + (Vector2(0.3, 2.2) if gun == "double" else Vector2(1.2, 0.0)) if k == (i / 6) % many else Vector2(14.0, 60.0)
			m.vel = Vector2.ZERO
			m.bump = Vector2.ZERO
		t.pad.attack = gun == "" and i > 3
		t.pad.shoot = gun != "" and i > 3
		t.pad.shoot_held = gun != "" and (gun != "laser" or i % 70 > 10)
		t.pad.jump = i == 0 or (t.h.air_jumps > 0 and t.h.vel.y > -0.02)
		t.step()
		t.h.pos.x = 14.0
		if t.h.grounded and i > 5:
			break
		top = maxf(top, 17.0 - t.h.pos.y)
	t.pad.clear()
	return top


func run(t: Node) -> void:
	var d: Drinks = t.main.drinks
	t.with_drinks("")
	t._with("katana")
	t.truth("without it a hit in the air gives no jump", _hop(t, t.dummy(15.2)) == [0, 0])
	t.with_drinks("hops")
	for n: String in t.SIX + t.THREE:
		t._with(n)
		d._did.clear()
		var got := _hop(t, t.dummy(15.2), "attack" if n in t.SIX else "shoot")
		t.truth("%s: none left, a hit, and in the same tick there is one more. The glass nods" % n, got == [0, 1] and d._did.has("hops"))

	# It is a real jump, and it can be pressed a moment too soon
	t._with("katana")
	var m: Mob = t.dummy(15.2)
	_hop(t, m)
	t.step(8)
	t.pad.jump = true
	t.step(2)
	t.truth("the jump works", t.h.vel.y < -0.25 and t.h.air_jumps == 0)

	# On the floor, and with one to spare
	t._with("katana")
	m = t.dummy(15.2)
	t.h.air_jumps = 0
	t.pad.attack = true
	_until_hit(t, m)
	t.truth("on the floor a hit gives none", m.hp < m.hp_max and d.of("hops").get("from").is_empty())
	t._with("katana")
	m = t.dummy(15.2)
	t.pad.jump = true
	t.step(6)
	t.pad.attack = true
	_until_hit(t, m)
	var foam: Node2D = d.of("hops").get("foam")
	t.truth("she still has her second jump: this one comes on top of it, and one sees it at her heels", m.hp < m.hp_max and t.h.air_jumps == 2 and foam.get("age") >= 0)
	d.hit(t.dummy(15.2), 1.0, t.h.sword)
	t.truth("  but never more than one of them to spare", t.h.air_jumps == 2)
	var ups := 0
	for i in 60:                                                  # she only presses jump, whenever it goes down again
		t.pad.jump = t.h.vel.y > 0.0 and not t.h.grounded
		var was: int = t.h.air_jumps
		t.step()
		ups += int(t.h.air_jumps < was and not t.h.grounded)
		if ups == 1 and was == 2:
			t.truth("  her own goes first, the bubbles stay for the other", foam.get("burst") < 0 and foam.get("age") >= 0)
	t.truth("  so she jumps twice more", ups == 2)

	# The same one, another one, after the floor
	t._with("katana")
	m = t.dummy(15.2)
	var other: Mob = t.dummy(15.3)
	_hop(t, m)
	var from: Dictionary = d.of("hops").get("from")
	t.truth("two hit by one cut: one jump, and only one of them has given it", from.size() == 1 and t.h.air_jumps == 1)
	var used: Mob = from.keys()[0]
	var fresh: Mob = other if used == m else m
	t.h.air_jumps = 0
	d.hit(used, 1.0, t.h.sword)
	t.truth("the same one again at once: nothing", t.h.air_jumps == 0)
	d.hit(fresh, 1.0, t.h.sword)
	t.truth("another one: yes", t.h.air_jumps == 1)
	t.h.air_jumps = 0
	t.main.frozen = 0
	for i in 45:
		t.h.vel.y = 0.0
		t.step()
	d.hit(used, 1.0, t.h.sword)
	t.truth("the first one again after 45 ticks: yes", not t.h.grounded and t.h.air_jumps == 1)
	t.h.air_jumps = 0
	for i in 46:
		t.h.vel.y = 0.0
		t.step()
	t.h.pos.y = float(from[used][1]) - 1.2
	d.hit(used, 1.0, t.h.sword)
	t.truth("  but not from higher up", t.h.air_jumps == 0)
	t.step(60)                                              # a good while on her feet, and nobody has got to her yet
	t.truth("on the floor they are all as new, and nothing is left at her heels", t.h.grounded and d.of("hops").get("from").is_empty() and d.of("hops").get("foam").get("age") == -1)

	# A shot that was still on its way when she fell
	t._with("katana")
	m = t.dummy(15.2)
	t.pad.jump = true
	t.step(8)
	t.h.air_jumps = 0
	var state: int = t.h.state
	t.h.state = Hero.S.DEAD
	d.hit(m, 1.0, t.h.gun)
	t.truth("she has fallen: nobody gives her a jump any more", t.h.air_jumps == 0)
	t.h.state = state

	# Nobody is a ladder
	for many in [1, 2]:
		var most := 0.0
		var with := ""
		for n: String in t.SIX + t.THREE:
			var high := _climbs(t, n if n in t.SIX else "katana", many, "" if n in t.SIX else n)
			if high > most:
				most = high
				with = n
		t.truth("%d of them, never dead and always at her side for ten seconds: they lift her %.1f cells and no further (%s)" % [many, most, with], most > 3.0 and most < TALLEST[many - 1])
	t.h.draw_arm(t.h.sword)
