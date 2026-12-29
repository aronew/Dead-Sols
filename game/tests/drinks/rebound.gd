extends RefCounted
## Rebound: does a roll into a wall come back off it, how far, how safe is it, and can it be used to get up somewhere?

const POWER := {"katana": 36.0, "giant": 66.0, "twin": 17.0, "long": 50.0, "whip": 38.0, "motor": 11.0}

var edge := 0.0                  ## where the wall at the left end of the room is


## So far from the wall she rolls into it. held: the stick stays pushed at it. Returns the ticks from the press until she is off it, or -1.
func _roll(t: Node, off := 1.6, held := true, high := 0.0) -> int:
	t.h.stand_at(Vector2(edge + off, 17.0))
	if high > 0.0:
		t.h.pos.y = 17.0 - high
		t.h.grounded = false
	t.pad.x = -1.0
	t.pad.dodge = true
	for i in 30:
		t.step()
		if not held:
			t.pad.x = 0.0
		if t.h.state != Hero.S.DODGE:
			return i if t.h.dir > 0.0 else -1
	return -1


func run(t: Node) -> void:
	var d: Drinks = t.main.drinks
	t.with_drinks("")
	t._with("katana")
	edge = t._wall_left()
	while not t.main.level.solid(floori(edge) - 1, 15):
		edge -= 1.0
	t.truth("without it she stays at the wall", _roll(t) == -1 and t.h.pos.x < edge + 0.5)
	t.pad.clear()
	t.with_drinks("rebound")
	t._with("katana")
	d._did.clear()
	var hits := _roll(t)
	t.truth("she is off it in tick %d of the roll, facing the room, and the glass nods" % hits, hits > 3 and hits < 14 and t.h.vel.x > 0.19 and t.h.vel.y < -0.19 and d._did.has("rebound"))
	var from: float = t.h.pos.x
	var top: float = t.h.pos.y
	var safe := 0
	var over := false
	for i in 90:
		t.step()
		if t.main.frozen > 0:
			continue
		over = over or not t.h.invulnerable()
		safe += int(not over)
		top = minf(top, t.h.pos.y)
		if t.h.grounded:
			break
	t.check("how far she flies back while the stick is still pushed at the wall", t.h.pos.x - from, 5.0, 1.0, "cells")
	t.check("  and how high", 17.0 - top, 0.8, 0.2, "cells")
	t.check("roll and flight together she is safe for", hits + safe, Hero.DODGE_TICKS, 1.0, "ticks")
	t.pad.clear()

	t._with("katana")
	_roll(t, 1.6, false)
	from = t.h.pos.x
	while not t.h.grounded:
		t.step()
	t.check("  with the stick let go", t.h.pos.x - from, 5.0, 1.0, "cells")
	t._with("katana")
	_roll(t)
	t.pad.x = 0.0
	t.step(8)
	t.pad.x = -1.0
	t.step(8)
	t.truth("let go and pushed at the wall again: that press counts at once", t.h.dir == -1.0 and t.h.vel.x < 0.12)
	t.pad.clear()

	# The lunge
	for n: String in t.SIX:
		t._with(n)
		var m: Mob = t.dummy(edge + 4.6, 15.8)
		_roll(t)
		t.step(8)
		m.pos = t.h.pos + Vector2(3.0, 0.4)
		m.pos.y = minf(m.pos.y, 17.0)
		t.pad.attack = true
		var at: float = t.h.pos.x
		var y: float = t.h.pos.y
		var state := ""
		var crit: int = t.h.edge
		for i in 22:
			t._asleep(m)
			m.bleed = 0
			t.step()
			state = t.h.swing if state == "" and t.h.state == Hero.S.ATTACK else state
			if m.hp < m.hp_max and n != "motor":
				break
		t.truth("%s: a cut on the way is the lunge, away from the wall (%.1f cells in the air), and it is not golden" % [n, t.h.pos.x - at], state == "rush" and t.h.dir > 0.0 and t.h.pos.x > at + 0.8 and y < 16.6 and crit == 0)
		var cost := m.hp_max - m.hp
		t.truth("  %.0f damage" % cost, cost > POWER[n] * 0.9 and (n == "motor" or cost < POWER[n] * 1.1))
		t.pad.clear()
	t._with("katana")
	_roll(t)
	while not t.h.grounded:
		t.step()
	t.step(30)
	t.pad.attack = true
	t.step(2)
	t.truth("after 40 ticks a cut is her first one again", t.h.swing == "atk1")

	# A blow ends the safe part, and so does being hit
	t._with("katana")
	_roll(t)
	t.step(5)
	var was: bool = t.h.invulnerable()
	t.pad.attack = true
	t.step(2)
	t.truth("a blow ends what is left of the safe ticks", was and not t.h.invulnerable())

	t.with_drinks("rebound,upside")
	t._with("katana")
	_roll(t)
	t.truth("with Upside Down her roll protects nothing, and so neither does this", t.h.dir > 0.0 and not t.h.invulnerable())
	t.with_drinks("rebound")

	# Once for each time in the air, and no way up
	t._with("katana")
	var n := 0
	var all := 0
	var most := 0
	var high := 0.0
	t.h.stand_at(Vector2(edge + 1.0, 17.0))
	d._did.clear()
	for i in 400:
		t.pad.x = -1.0
		t.pad.dodge = true
		t.pad.jump = t.h.vel.y > 0.0
		t.h.pos.x = minf(t.h.pos.x, edge + 1.5)                    # as if there were another wall close by
		t.step()
		if t.h.grounded:
			n = 0
		if d._did.has("rebound"):
			n += 1
			all += 1
			d._did.clear()
		most = maxi(most, n)
		high = maxf(high, 17.0 - t.h.pos.y)
	t.truth("in a narrow shaft, with every key pressed all the time: %d kicks, never two before she has landed, and %.1f cells up" % [all, high], all > 2 and most == 1 and high < 5.2)
	t.pad.clear()
	t.step(60)
	t.truth("  on the floor it is back", _roll(t) > 0)
	t.pad.clear()
	t.step(60)
	t.truth("in the air it works as well", _roll(t, 1.6, true, 3.0) > 0)
	t.pad.clear()
	t.step(3)
	t.main.frozen = 0
	d.guard = 0
	t.h.hurt(5.0, 1.0, t.h.pos)
	t.step(14)
	t.truth("she stands upright and where she is, whatever ends it", t.h.sprite.tilt == 0.0 and t.h.aloft == Vector2.ZERO)
	t.step(80)

