extends RefCounted
## Upside Down: does a jump protect her exactly as her roll does without it, does the roll not protect her any more, and does the cut straight through find its man from above?

const LOW := Rect2(-1.5, -0.6, 3.0, 0.6)       ## a blow along the floor
const HERE := Rect2(-2.0, -3.6, 4.0, 3.6)      ## and one that is all over her


## A blow of his that lands right now.
func _blow(m: Mob, at: Vector2, r := HERE) -> void:
	(m as Walker).hit(10.0, Rect2(at + r.position, r.size))


## She presses, and so many ticks later a blow lands. Returns [life lost, was it the last moment].
func _answer(t: Node, how: String, late: int, r := HERE) -> Array:
	t.fresh(14.0)
	var m: Mob = t.dummy(15.6)
	t.pad.set(how, true)
	t.pad.jump_held = how == "jump"
	for i in late + 1:
		t._asleep(m)
		t.step()
	var life: float = t.h.hp
	_blow(m, t.h.pos if r == HERE else Vector2(14.0, 17.0), r)
	t.pad.jump_held = false
	return [life - t.h.hp, t.h.edge > 60]


func run(t: Node) -> void:
	var d: Drinks = t.main.drinks
	# the same numbers, on another button
	var most := {}
	for q: Array in [["", "dodge"], ["upside", "jump"], ["upside", "dodge"], ["", "jump"]]:
		t.with_drinks(q[0])
		t._with("katana")
		var safe := 0
		var last := 0
		for late in 30:
			var a := _answer(t, q[1], late)
			safe += int(a[0] == 0.0)
			last += int(a[1])
		most[q[0] + q[1]] = [safe, last]
	t.truth("a jump protects as long as the roll does without it, and has as long a last moment: %s, %s" % [most.upsidejump, most.dodge], most.upsidejump == most.dodge and most.dodge[0] == Hero.DODGE_TICKS and most.dodge[1] > 12)
	t.truth("  her roll does not, and without it a jump does not: %s, %s" % [most.upsidedodge, most.jump], most.upsidedodge == [0, 0] and most.jump == [0, 0])

	t.with_drinks("upside")
	d._did.clear()
	var a := _answer(t, "jump", 9, LOW)
	t.truth("a blow along the floor passes under her in the last moment: that counts (%s), and the glass nods" % [a], a == [0.0, true] and t.main.slow_left > 0 and d._did.has("upside"))
	d._did.clear()
	a = _answer(t, "jump", 20)
	t.truth("later than that it only does her nothing, and the glass nods all the same", a == [0.0, false] and d._did.has("upside"))
	d._did.clear()
	_answer(t, "jump", 40)
	t.truth("it does not nod when she is hit", not d._did.has("upside"))
	t.with_drinks("")
	a = _answer(t, "jump", 9, LOW)
	t.truth("without it a blow along the floor just misses her", a == [0.0, false])

	for id: String in ["upside", ""]:
		t.with_drinks(id)
		t.fresh(14.0)
		t.main.fx.bits.clear()
		t.pad.dodge = true
		t.step(10)
		var left: int = t.main.fx.bits.filter(func(b: Fx.Bit) -> bool: return b.kind == "ghost").size()
		t.truth("a roll %s" % ("leaves no trail, for it does not protect her" if id else "without it leaves one"), (left > 0) == (id == ""))

	# one press, once
	var up: Drink = null
	for q: Array in [["upside", 24, 22], ["", 0, 0]]:
		t.with_drinks(q[0])
		t.fresh(14.0)
		var n := 0
		var gap := 0
		for i in 60:
			t.pad.jump = i in [0, 12, 24, 30, 38] or i >= 40        # both her jumps, and whatever else is pressed
			t.step()
			n += int(t.h.slips() >= 0 and i < 40)
			gap += int(t.h.slips() < 0 and gap < 22 and i >= 24)
		t.truth("%s: however often she presses, one jump makes her safe for %d ticks, and the next one not before %d more" % [q[0] if q[0] else "without", n, gap], n == q[1])
	t.with_drinks("upside")
	up = d.of("upside")
	t.fresh(14.0)
	t.pad.jump = true
	t.step(26)
	var waits := 0
	while up.wait > 0:
		waits += 1
		t.step()
	t.check("ticks until a jump protects her again", waits, Hero.DODGE_WAIT, 1.0, "ticks")
	t.fresh(14.0)
	t.pad.dodge = true
	t.step(12)
	t.pad.jump = true
	t.step(2)
	t.truth("a jump out of a roll protects her", t.h.state == Hero.S.MOVE and t.h.slips() >= 0)

	# what ends it
	for n: String in t.SIX:
		t._with(n)
		t.fresh(14.0)
		t.pad.jump = true
		t.step(5)
		var was: int = t.h.slips()
		t.pad.attack = true
		t.step(2)
		var after: int = t.h.slips()
		t.pad.jump = true                                          # and her second jump does not bring it back
		t.step(3)
		t.truth("%s: a blow ends it" % n, was > 0 and after < 0 and not t.h.invulnerable() and t.h.slips() < 0)
	t._with("katana")
	t.fresh(14.0)
	t.pad.jump = true
	t.pad.jump_held = true
	t.step(10)
	var had: bool = t.h.slips() > 0
	t.pad.y = 1.0
	t.pad.attack = true
	t.step(2)
	t.truth("a slam ends it too", had and t.h.state == Hero.S.SLAM and t.h.slips() < 0)
	t.pad.clear()
	t.step(60)
	for n: String in t.THREE:
		t.fresh(14.0)
		t.h.take_up(n, true)
		t.h.draw_arm(t.h.gun)
		t.step(20)
		t.pad.jump = true
		t.step(4)
		var was: int = t.h.slips()
		t.pad.shoot = true
		t.pad.shoot_held = true
		t.step(6)
		t.truth("%s: and a shot, or filling it up for one" % n, was > 0 and t.h.slips() < 0)
		t.pad.clear()
		t.step(60)
	t._with("katana")

	# what the jump breaks off
	for n: String in t.SIX:
		for id: String in ["upside", ""]:
			t._with(n)
			t.with_drinks(id)
			t.fresh(14.0)
			t.pad.attack = true
			t.step(3)
			var swings: bool = t.h.state == Hero.S.ATTACK
			t.pad.jump = true
			t.step(2)
			t.truth("%s: a jump %s off the third tick of a swing" % [n, "breaks" if id else "without it does not break"], swings and (t.h.state == Hero.S.MOVE and t.h.slips() >= 0) == (id != ""))
			t.pad.clear()
	# what she pressed before she jumped does not come out of the jump and end it
	t.with_drinks("upside")
	for n: String in t.SIX:
		t._with(n)
		var kept: Array[bool] = []
		for gap: int in [1, 4, 8]:
			t.fresh(14.0)
			t.pad.attack = true
			t.step(4)
			t.pad.attack = true                                    # the next blow of the chain, still waiting for its turn
			t.step(gap)
			t.pad.jump = true
			t.step(12)
			kept.append(t.h.state == Hero.S.MOVE and t.h.slips() >= 0)
			t.pad.clear()
			t.step(60)
		t.truth("%s: a blow that waited when she jumped does not end it, pressed 1, 4 or 8 ticks before: %s" % [n, kept], not kept.has(false))
	t._with("katana")
	t.with_drinks("upside")
	t.fresh(14.0, 11.0)
	t.h.pos.y = 10.0
	t.h.grounded = false
	t.pad.y = 1.0
	t.pad.attack = true
	t.step(4)
	var slams: bool = t.h.state == Hero.S.SLAM
	t.pad.y = 0.0
	t.pad.jump = true
	t.step(2)
	t.truth("it breaks off a slam, and that is her second jump", slams and t.h.state == Hero.S.MOVE and t.h.air_jumps == 0 and t.h.slips() >= 0)
	t.fresh(14.0)
	t.h.hp = 40.0
	t.h.flasks = 1
	t.pad.heal = true
	t.step(6)
	var drinks: bool = t.h.state == Hero.S.HEAL
	t.pad.jump = true
	t.step(2)
	t.truth("and a drink out of her bottle", drinks and t.h.state == Hero.S.MOVE and t.h.hp <= 40.0)
	t.h.hp = 100.0
	for id: String in ["upside", ""]:
		t.with_drinks(id)
		t.fresh(14.0)
		t.h.hurt(5.0, 1.0, t.h.pos)
		var free_ := -1
		for i in 30:
			t.pad.jump = true
			t.step()
			if t.main.frozen == 0 and t.h.state == Hero.S.MOVE:
				free_ = t.h.slips()
				break
		t.truth("hit, she %s" % ("jumps out of it after 8 ticks, and that protects her" if id else "cannot jump out of it without it"), (free_ >= 0) == (id != ""))
		t.step(60)

	# people, and the cut straight through
	t.with_drinks("upside")
	t.fresh(14.0)
	var before: bool = t.h.passing()
	t.pad.jump = true
	t.step(3)
	t.truth("she passes through people as long as it protects her", not before and t.h.passing())
	t.step(24)
	t.truth("  and no longer", not t.h.passing())
	for id: String in ["upside", ""]:
		for n: String in t.SIX:
			t._with(n)
			t.with_drinks(id)
			t.fresh(14.0)
			var m: Mob = t.dummy(16.0)
			t.pad.jump = true
			t.pad.jump_held = true
			t._asleep(m)
			t.step(5)
			if id:
				_blow(m, Vector2(14.0, 17.0), Rect2(-0.6, -1.4, 1.2, 1.4))
			else:                                                  # won by a roll, before she jumped
				t.h.edge = 75
				t.h.rival = m
			t.pad.jump_held = false
			t.step(10)
			t.pad.jump = true
			t.step(8)
			var high: float = 17.0 - t.h.pos.y
			t.pad.attack = true
			var life := m.hp
			var cuts := false
			for i in 40:
				t._asleep(m)
				t.step()
				cuts = cuts or t.h.state == Hero.S.CUT
			if id:
				t.truth("%s: %.1f cells above him she cuts straight through him, and stands behind him (%.1f) on the floor, he loses %.0f" % [n, high, t.h.pos.x - m.pos.x, life - m.hp], high > 2.0 and cuts and t.h.pos.x > m.pos.x + 0.8 and t.h.pos.y == 17.0 and life - m.hp > 80.0)
			else:
				t.truth("%s: without it she does not from up there" % n, high > 2.0 and not cuts)
			t.pad.clear()
	_from_any_height(t)
	_in_order(t)
	t._with("katana")
	t.with_drinks("upside")
	var edge: float = t._wall_left()
	while not t.main.level.solid(floori(edge) - 1, 15):
		edge -= 1.0
	t.fresh(edge + 2.6)
	var m: Mob = t.dummy(edge + 0.9)
	t.pad.jump = true
	t.pad.jump_held = true
	t._asleep(m)
	t.step(5)
	_blow(m, Vector2(edge + 2.6, 17.0), Rect2(-0.6, -1.4, 1.2, 1.4))
	t.step(12)
	t.pad.attack = true
	var least := INF
	for i in 40:
		t._asleep(m)
		t.step()
		least = minf(least, t.h.pos.x)
	t.truth("with a wall right behind him she stops at it (%.2f cells from it)" % (least - edge), least >= edge + t.h.half - 0.01 and least < edge + 1.5 and t.h.grounded)
	t.pad.clear()

	# the hands of the Rackmother, and a wall of light that shuts where she is
	for id: String in ["upside", ""]:
		t.with_drinks(id)
		t.fresh(12.0)
		var r: Rackmother = t.foe("rack", 9.8, 17.0)
		r.dir = 1.0
		r.threat = 9.0
		r.grabs = true
		r.go("chase", "idle")
		t.h.dir = -1.0
		t.main.lands = -999
		var begun := false
		for i in 200:
			begun = begun or r.begin()
			t.step()
			if r.holds and t.h.state == Hero.S.HURT and t.main.frozen == 0:
				break
		var held: bool = r.holds
		var hp: float = t.h.hp
		t.step(12)
		t.h.air_jumps = 0                                          # she had none left when they closed round her
		t.pad.jump = true
		var opens := 0.0
		for i in 4:
			var was: float = r.near.vel.y
			t.step()
			opens = minf(opens, r.near.vel.y - was)
		t.truth("in the hands of the Rackmother %s" % ("a jump gets her out, as a roll does, and they spring open" if id else "a jump does not help without it"), held and r.holds == (id == "") and t.h.hp == hp and (opens < -0.15) == (id != ""))
		t.pad.clear()
		t.fresh(14.0)
		var by: Mob = t.dummy(24.0)
		var w := Barrier.call_up(t.main, by, 15, 17.0, -1.0, 30)
		t.pad.x = 1.0
		t.pad.jump = true
		t.step(4)
		t.h.pos.x = 15.2
		t.h.last.x = 15.2
		hp = t.h.hp
		w.shuts()
		t.truth("a wall of light shuts round her in a jump: %s" % ("she gets through, unhurt" if id else "without it she is hurt, and on this side of it"), (t.h.pos.x > w.mid()) == (id != "") and (t.h.hp == hp) == (id != ""))
		t.pad.clear()
		w.gone()
		t.main.walls.erase(w)
		t.step(60)
	t.with_drinks("upside")

	# the trail tells the truth, whatever she does
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	t.fresh(14.0)
	m = t.dummy(17.0)
	var lies := 0
	var on := 0
	for i in 3000:
		t.pad.x = float(dice.randi_range(-1, 1)) if i % 20 == 0 else t.pad.x
		t.pad.y = 1.0 if dice.randf() < 0.1 else 0.0
		t.pad.jump = dice.randf() < 0.06
		t.pad.dodge = dice.randf() < 0.03
		t.pad.attack = dice.randf() < 0.03
		t.pad.shoot = dice.randf() < 0.01
		t.pad.heal = dice.randf() < 0.01
		if dice.randf() < 0.01:
			_blow(m, t.h.pos)
		t.h.hp = 60.0
		var stands: bool = t.main.frozen > 0
		t.step()
		if not stands and up_is(d).veil.on != (t.h.slips() >= 0):
			lies += 1
		on += int(up_is(d).veil.on)
	t.truth("in 3000 ticks of anything the trail is there for %d, and never at the wrong time" % on, lies == 0 and on > 200 and on < 1600)
	t.pad.clear()
	t.fresh(14.0)
	t.pad.jump = true
	t.step(4)
	t.h.stand_at(Vector2(10.0, 17.0))
	t.truth("put somewhere else she has none of it, and the next jump protects her", t.h.slips() < 0 and up_is(d).wait == 0 and up_is(d).veil.was.is_empty())
	var veil: Node = up_is(d).veil
	t.with_drinks("")
	t.truth("when the run is over nothing of it stays in the picture", veil.is_queued_for_deletion())


## However high she is just then, and however low he is: the ring is on him, she strikes, and he is cut.
func _from_any_height(t: Node) -> void:
	t._with("katana")
	t.with_drinks("upside")
	for q: Array in [["tech", 1.6], ["thug", 1.0], ["archer", 1.6], ["runner", 1.6], ["spare", 1.6], ["widow", 1.6]]:
		var kind: String = q[0]
		var there: float = 14.0 + q[1]
		for held: int in [2, 10]:
			var tried := 0
			var cut := 0
			var not_: Array[String] = []
			for at in range(1, 34):
				t.fresh(14.0)
				t.main.met = {kind: true}
				t.main.lands = -999
				var m: Mob = t.foe(kind, there, 17.0)
				m.meek = true
				m.hp_max = 5000.0
				m.hp = 5000.0
				t.pad.x = 1.0
				t.pad.jump = true
				for i in 5 + at:
					t.pad.jump_held = i < held
					if i == 4:
						t.h.slipped(m, Rect2(13.0, 14.0, 3.0, 3.0))
					m.pos.x = there
					t.step()
				if not t.h.target == m:
					t.pad.clear()
					continue
				var high: float = 17.0 - t.h.pos.y
				t.pad.attack = true
				for i in 60:
					t.step()
				t.pad.clear()
				tried += 1
				if m.hp < 4920.0:
					cut += 1
				else:
					not_.append("%d (%.2f)" % [at, high])
			t.truth("%s, a jump held for %d: she strikes with the ring on him at %d different moments, and cuts him in %d. Not at %s" % [kind, held, tried, cut, not_], tried > 8 and cut == tried)


## Three in a row, and the furthest of them came first: they open as the blade goes through them, from the near one to the far one.
func _in_order(t: Node) -> void:
	t._with("katana")
	t.with_drinks("upside")
	t.fresh(14.0)
	t.main.lands = -999
	var row: Array[Mob] = []
	for x: float in [17.0, 16.3, 15.6]:
		var m: Mob = t.foe("tech", x, 17.0)
		m.meek = true
		m.hp_max = 5000.0
		m.hp = 5000.0
		row.append(m)
	t.pad.x = 1.0
	t.pad.jump = true
	t.step(5)
	t.h.slipped(row[2], Rect2(13.0, 14.0, 3.0, 3.0))
	t.step(4)
	t.pad.attack = true
	var opened: Array[int] = []
	for i in 90:
		t.step()
		for k in 3:
			if row[k].hp < 5000.0 and k not in opened:
				opened.append(k)
	t.pad.clear()
	t.truth("three in a row open one after the other, the near one first %s" % [opened], opened == ([2, 1, 0] as Array[int]) or opened == ([2, 1] as Array[int]))


func up_is(d: Drinks) -> Drink:
	return d.of("upside")
