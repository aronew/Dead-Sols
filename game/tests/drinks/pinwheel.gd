extends RefCounted
## Pinwheel: is her second jump a cut, how far, how strong, when, and with whatever she has in her hands?

const Whirl := preload("res://src/drinks/whirl.gd")
const POWER := {"katana": 26.0, "giant": 58.0, "twin": 22.0, "long": 38.0, "whip": 28.0, "motor": 34.0}


## Everybody at his place, seen from where she stands. She jumps, and in the air once more. What it has cost each of them in so many ticks.
func _spin(t: Node, sword: String, at: Array, kind := "", ticks := 24, gun := "", held := false, rises := 5) -> Array:
	t._with(sword)
	if gun:
		t.h.take_up(gun, true)
	var them: Array[Mob] = []
	for x: float in at:
		var m: Mob = t.dummy(14.0 + x) if kind == "" else t.foe(kind, 14.0 + x, 17.0)
		m.hp = 10000.0
		m.dir = -signf(x)
		them.append(m)
	t.pad.jump = true
	t.pad.jump_held = true
	for i in rises:
		_still(t, them)
		t.step()
	t.pad.jump_held = false
	t.pad.shoot_held = held
	t.pad.jump = true
	for i in ticks:
		_still(t, them)
		t.step()
	t.pad.shoot_held = false
	return them.map(func(m: Mob) -> float: return 10000.0 - m.hp)


func _still(t: Node, them: Array[Mob]) -> void:
	for m in them:
		t._asleep(m)
		m.bleed = 0


func run(t: Node) -> void:
	var d: Drinks = t.main.drinks
	t.with_drinks("")
	t.truth("without it a second jump cuts nobody", _spin(t, "katana", [1.2, -1.2]) == [0.0, 0.0])
	t.with_drinks("pinwheel")
	for n: String in t.SIX:
		var did := _spin(t, n, [1.2, -1.2], "", 60)
		for i in 2:
			t.check("%s: as strong as its first cut in the air, %s" % [n, ["before her", "behind her"][i]], did[i], POWER[n], POWER[n] * 0.081, "damage")
		t.truth("  and the glass has nodded", d._did.has("pinwheel"))

	# When, and only once
	t._with("katana")
	d._did.clear()
	var m: Mob = t.dummy(15.2)
	t.pad.jump = true
	t.step(5)
	var life := m.hp
	var when := -1
	var blows := 0
	t.pad.jump = true
	for i in 70:
		t._asleep(m)
		t.step()
		if m.hp < life:
			blows += 1
			when = i if when < 0 else when
			life = m.hp
	t.check("from the second jump to the blow", when, 4.0, 0.0, "ticks")
	t.truth("one second jump, one blow", blows == 1)
	t.truth("nobody near: the glass stands still", _nobody(t))

	# How far. A Tech is 0.42 wide to each side.
	var edge := func(x: float) -> bool: return _spin(t, "katana", [x])[0] > 0.0
	var far := 0.0
	for i in 60:
		far = 1.0 + i * 0.05
		if not edge.call(far):
			break
	t.check("how far to the side it still finds somebody", far, 2.45, 0.30, "cells")
	t.truth("as far behind her as before her", edge.call(-far + 0.15) and not edge.call(-far - 0.05))

	# She rises while the ring opens: whoever it has gone over has had it, all of it
	for q: Array in [["katana", 1.9], ["twin", 1.0]]:
		var n: String = q[0]
		var got := []
		for rises in range(5, 16):
			got.append(roundi(_spin(t, n, [q[1]], "", 24, "", false, rises)[0]))
		var whole := got.filter(func(a: int) -> bool: return a > POWER[n] * 0.85).size()
		t.truth("%s, he stands %.1f cells away and her second jump comes 5 to 15 ticks after the first: %s. All of it, always" % [n, q[1], got], whole == got.size())

	# The same with a gun in her hands
	for gun: String in t.THREE:
		var did := _spin(t, "katana", [1.2], "", 10, gun)
		var drawn: bool = t.h.arm == t.h.sword
		t.check("%s in her hands: the sword does it" % gun, did[0], 26.0, 2.2, "damage")
		for i in 20:
			t.step()
		t.truth("  while she turns it is the sword that is seen, then the gun is in her hand again", drawn and t.h.arm == t.h.gun and not t.h.grounded)
	var shots := _spin(t, "katana", [1.2], "", 24, "smg", true)
	t.truth("and a gun that is firing goes on firing while the spin cuts", t.h.arm == t.h.gun and (t.h.gun as Arm).get("rounds") < 28 and shots[0] > 24.0)
	t.h.take_up("smg", true, false)

	# What belongs to the swords
	_spin(t, "long", [1.2, -1.2])
	t.truth("the long katana leaves a mark on both", t.main.mobs.all(func(o: Mob) -> bool: return o.marks.size() == 1))
	t.truth("over a shield, as when she comes down with it", _spin(t, "katana", [1.3], "riot")[0] > 20.0)

	# What it does not do
	t.with_drinks("pinwheel,hops")
	_spin(t, "katana", [1.2, -1.2], "", 12)
	t.truth("it gives no jump from Extra Hops", t.h.air_jumps == 0)
	t.with_drinks("pinwheel")
	t._with("katana")
	m = t.dummy(15.2)
	t.pad.jump = true
	t.step(5)
	t.pad.jump = true
	t.step(2)
	t.h.hurt(5.0, -1.0, t.h.pos)
	t.step(12)
	t.truth("hit before it comes: there is no blow", m.hp == 10000.0)
	t._with("katana")
	m = t.dummy(15.2)
	t.pad.jump = true
	t.step(5)
	t.pad.jump = true
	t.step(2)
	t.pad.attack = true
	t.step(4)
	t.truth("a cut pressed at once begins at once, and the spin still cuts", t.h.state == Hero.S.ATTACK and m.hp < 10000.0)
	t._with("katana")
	m = t.dummy(15.2)
	var other: Mob = t.dummy(12.8)
	t.pad.jump = true
	t.step(5)
	t.pad.jump = true
	while m.hp == 10000.0 and not t.h.grounded:
		t.step()
	var once := other.hp
	t.main.mobs.erase(m)
	m.free()
	var late: Mob = t.dummy(15.2)                                 # and somebody else comes into it after that
	t.step(24)
	t.truth("one of them is gone in the middle of it: everybody else has it only once (%.0f, %.0f)" % [10000.0 - other.hp, 10000.0 - late.hp], once < 10000.0 and other.hp == once and late.hp < 10000.0 and late.hp > 10000.0 - 30.0)
	t.step(50)
	var ring: Node2D = d.of("pinwheel").get("ring")
	t.truth("nothing of it is left in the air", ring == null or ring.is_queued_for_deletion())
	for what: String in ["one more jump", "a roll"]:
		t._with("katana")
		t.step(60)
		t.pad.jump = true
		t.step(5)
		t.pad.jump = true
		t.step(8 if what == "one more jump" else 1)
		t.h.air_jumps = 1                                          # as Extra Hops gives it back
		t.pad.jump = what == "one more jump"
		t.pad.dodge = what == "a roll"
		t.step(120)
		var left: int = t.main.fx.get_children().filter(func(o: Node) -> bool: return o is Whirl and not o.is_queued_for_deletion()).size()
		t.truth("nor when %s comes in the middle of it" % what, left == 0)


func _nobody(t: Node) -> bool:
	t.main.drinks._did.clear()
	_spin(t, "katana", [])
	return t.main.drinks._did.is_empty()
