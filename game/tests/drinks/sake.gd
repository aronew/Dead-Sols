extends RefCounted
## Hot Sake: with a pale part in her life she runs and cuts faster, everything keeps step, and it ends in the same tick as the pale part.

const MOVES := [["katana", 51], ["giant", 0], ["twin", 0], ["long", 0], ["whip", 0], ["motor", 0]]
var t: Node


func run(scene: Node) -> void:
	t = scene
	_ends()
	_legs()
	_swings()
	_rounds()
	_guns()
	_saw()
	_real()


## She stands there with a wound of this size, for as long as the test says.
func _hot(on: bool, sword := "katana", ids := "sake") -> void:
	t._with(sword)
	t.with_drinks(ids)
	if on:
		_burns()


func _burns() -> void:
	t.h.hp = 60.0
	t.h.rally = 72.0
	t.h.rally_wait = Hero.RALLY_WAIT


## A blow of 16 leaves so much pale. How long it lasts, that the lamps show the same, and that nothing of it is left afterwards.
func _ends() -> void:
	var h: Hero = t.h
	var d: Drink = null
	for power: float in [16.0, 30.0]:
		_hot(false)
		d = t.main.drinks.of("sake")
		h.safe = 0
		h.hurt(power, h.pos.x + 1.0, h.pos - Vector2(0, 1))
		var n := 0
		var apart := 0
		var shown := 0
		while n < 600:
			t.step()
			var pale := h.hp_shown > h.hp + 0.2
			n += int(d.call("hot"))
			apart += int(pale and not d.call("hot"))
			shown += int(pale)
			if not d.call("hot") and n > 0 and not pale:
				break
		t.truth("a blow of %.0f: she is hot for %.2f s, and the lamps show it as long (%d ticks more or less)" % [power, n / 60.0, shown - n], n > 60 and apart == 0 and absi(shown - n) < 4)
		if power == 16.0:
			t.check("  after a blow of 16 it is", n / 60.0, 2.0, 0.15, "s")
	# what she wins back ends it too, in the same tick
	_hot(true)
	d = t.main.drinks.of("sake")
	h.hp = 71.9
	t.step(2)
	var before: bool = d.call("hot")
	h.hp = h.rally
	t.step()
	t.truth("won back, it is over, and the lamps know: %.2f shown, %.2f there" % [h.hp_shown, h.hp], before and not d.call("hot") and h.hp_shown <= h.hp + 0.01)
	# while she keeps hitting it stays
	_hot(true)
	h.hp = 20.0
	h.rally = 90.0
	var foe: Mob = t.dummy(15.8)
	var least := 99.0
	for i in 300:
		t._asleep(foe)
		h.safe = 5
		h.hp = 20.0                                                 # else the blows would win it back
		h.rally = maxf(h.rally, 20.0)
		t.pad.attack = i % 3 == 0
		t.step()
		least = minf(least, h.rally)
	t.truth("while she keeps hitting the pale part does not fade: %.1f of 90 after five seconds" % least, least > 85.0)
	t.with_drinks("")
	h.rally = 90.0
	least = 99.0
	for i in 300:
		t._asleep(foe)
		h.safe = 5
		h.hp = 20.0
		h.rally = maxf(h.rally, 20.0)
		t.pad.attack = i % 3 == 0
		t.step()
		least = minf(least, h.rally)
	t.truth("  without the drink it does: %.1f" % least, least < 70.0)


func _legs() -> void:
	var h: Hero = t.h
	var speed := func(ids: String, hot: bool, flow: float) -> float:
		t._with("katana", 5.0)
		t.with_drinks(ids)
		if hot:
			_burns()
		t.pad.x = 1.0
		var x := 0.0
		for i in 62:
			if hot:
				h.rally_wait = 24
			h.flow = flow
			if i == 50:
				x = h.pos.x
			t.step()
		t.pad.clear()
		return (h.pos.x - x) * 5.0
	var plain: float = speed.call("sake", false, 0.0)
	t.check("cold she runs as ever", plain, 9.86, 0.1, "cells/s")
	t.check("hot she runs as after two kills", speed.call("sake", true, 0.0), 12.8, 0.3, "cells/s")
	t.check("  and two kills on top of it add nothing", speed.call("sake", true, 1.0), 12.8, 0.3, "cells/s")
	t.check("with the wound but without the drink", speed.call("", true, 0.0), 9.86, 0.1, "cells/s")
	speed.call("sake", true, 1.0)
	var echoes: Array = t.main.fx.bits.filter(func(b: Fx.Bit) -> bool: return b.kind == "ghost")
	t.truth("what runs behind her then has the colour of the drink, and no other (%d)" % echoes.size(), echoes.size() > 0 and echoes.all(func(b: Fx.Bit) -> bool: return b.col.is_equal_approx(Color(t.main.drinks.of("sake").colour, b.col.a))))


## Every swing: when the next blow may come, cold and hot, and that nothing of it is lost: the same blows in the same ticks.
func _swings() -> void:
	var h: Hero = t.h
	var one := func(sword: String, n: String, hot: bool) -> Dictionary:
		_hot(hot, sword)
		var air: bool = n in h.sword.air
		if air:
			h.pos.y -= 6.0
			h.last = h.pos
			h.grounded = false
			h.vel.y = -0.1
		var d: Mob = t.foe("drone", h.pos.x + 1.6, h.pos.y - 1.0) if air else t.dummy(h.pos.x + 1.8)
		d.hp = 10000.0
		d.hp_max = 10000.0
		h.combo = maxi(h.sword.chain.find(n), 0)
		h._swing(n)
		var last := d.hp
		var out := {hits = [], did = 0.0, next = -1}
		var start: int = h.st
		for i in 60:
			t._asleep(d)
			h.safe = 5
			if hot:
				h.rally_wait = 24
				h.hp = 60.0
				h.rally = 72.0
			t.pad.attack = i > 1
			t.step()
			while t.main.frozen > 0:
				t.step()
			if h.state != Hero.S.ATTACK or h.swing != n or (h.st <= 3 and start > 5 and n != "atk4"):
				out.next = i + 1
				break
			start = h.st
			if d.hp < last - 4.0:
				out.hits.append(i + 1)
				out.did += last - d.hp
			last = d.hp
		return out
	for sword: String in t.SIX:
		t._with(sword)
		var a: Arm = h.sword
		var line := ""
		var good := true
		for n: String in a.swings:
			if n == "slam" or sword == "giant" and n == "atk3" or sword == "long" and n == "atk4":
				continue
			var cold: Dictionary = one.call(sword, n, false)
			var hot: Dictionary = one.call(sword, n, true)
			var blows := a.blows(a.swings[n])
			line += "\n        %-5s blow at %-9s the next one after %d, hot %d   hits %s %s" % [n, ",".join(blows.map(func(b: Dictionary) -> String: return str(b.hit) if b.hit < 900 else "-")), cold.next, hot.next, cold.hits, hot.hits]
			var must: int = a.swings[n].get("last", 0)              # a saw bites to its end
			if hot.next > cold.next or (hot.next == cold.next and must == 0) or hot.hits.size() < cold.hits.size() or hot.next - int(hot.hits[-1]) < mini(3, cold.next - int(cold.hits[-1])):
				good = false
				line += "   <--"
		t.truth("%s: sooner, and not a blow less%s" % [sword, line], good)


## The whole round, cold and hot.
func _rounds() -> void:
	var h: Hero = t.h
	var long := func(sword: String, hot: bool) -> int:
		_hot(hot, sword)
		var d: Mob = t.dummy(h.pos.x + 1.8)
		h.combo = 0
		var from := -1
		var fell := false
		for i in 400:
			t._asleep(d)
			h.safe = 5
			if hot:
				h.rally_wait = 24
				h.hp = 60.0
				h.rally = 72.0
			t.pad.attack = i % 3 == 0
			t.step()
			while t.main.frozen > 0:
				t.step()
			if h.state == Hero.S.ATTACK and h.swing == h.sword.chain[0] and h.st <= 3:
				if from < 0:
					from = i
				elif fell:
					return i - from
			fell = fell or (h.state == Hero.S.ATTACK and h.swing == h.sword.chain[-1])
		return -1
	for sword: String in t.SIX:
		var cold: int = long.call(sword, false)
		var hot: int = long.call(sword, true)
		var want: float = 0.92 if sword in ["motor", "long"] else 0.88
		t.truth("%s: a whole round takes %d ticks, hot %d (%.0f %%)" % [sword, cold, hot, 100.0 * hot / cold], hot > 0 and hot < cold * want)
		if sword == "katana":
			t.check("  as it was planned", hot, 51.0, 1.0, "ticks")


func _guns() -> void:
	var h: Hero = t.h
	var shots := func(hot: bool) -> Array:
		_hot(hot)
		h.take_up("smg", true, false)
		t.step(3)
		var before: int = h.gun.get("fired")
		var dark := 0
		var flare: Node2D = h.gun.get("flare")
		t.pad.shoot = true
		t.pad.shoot_held = true
		for i in 60:
			if hot:
				h.rally_wait = 24
			t.step()
			dark += int(i > 20 and not flare.visible)
		t.pad.clear()
		return [int(h.gun.get("fired")) - before, dark]
	var cold: Array = shots.call(false)
	var hot: Array = shots.call(true)
	t.truth("the SMG: %d shots in a second, hot %d" % [cold[0], hot[0]], hot[0] >= cold[0] + 2 and hot[0] <= cold[0] * 1.3 + 1)
	t.truth("  and its fire goes out between any two of them: dark in %d of 39 ticks, hot in %d" % [cold[1], hot[1]], cold[1] > 5 and hot[1] > 7)


## The saw held in somebody: a bite every 4 ticks instead of 5, and no two of them closer than that when it changes in the middle.
func _saw() -> void:
	var h: Hero = t.h
	var bites := func(from: int, to: int) -> Array:
		_hot(false, "motor")
		var p := t.Probe.new() as Drink
		p.id = "probe"
		p.game = t.main
		p.hero = h
		t.main.drinks.works.append(p)
		var d: Mob = t.dummy(15.6)
		t.pad.attack = true
		t.pad.attack_held = true
		var when := []
		for i in 100:
			t._asleep(d)
			h.safe = 5
			if i >= from and i < to:
				_burns()
			else:
				h.hp = 60.0
				h.rally = 60.0
			var n: int = p.call("many", "bites")
			t.step()
			while t.main.frozen > 0:
				t.step()
			if p.call("many", "bites") > n:
				when.append(i + 1)
		t.pad.clear()
		return when
	var gaps := func(q: Array) -> Array:
		var out := []
		for i in range(1, q.size()):
			out.append(q[i] - q[i - 1])
		return out
	var cold: Array = bites.call(999, 999)
	var hot: Array = bites.call(0, 999)
	t.truth("the saw, held for 100 ticks: %d bites, hot %d. Cold %s" % [cold.size(), hot.size(), cold.slice(0, 8)], cold.slice(0, 5) == [8, 13, 18, 21, 26] and hot.size() > cold.size() + 2)
	var worst := 99
	for k in 12:
		var g: Array = gaps.call(bites.call(30 + k, 55 + k))
		worst = mini(worst, g.slice(3).min())
	t.truth("  hot in the middle of it, begun and ended at every tick there is: two bites are never closer than %d" % worst, worst >= 4)


## What it does to real ones, and how much of a wound she wins back: the same as ever.
func _real() -> void:
	var h: Hero = t.h
	for q: Array in [["drone", 14.4], ["tech", 17.0], ["press", 17.0]]:
		var said := []
		for ids: String in ["", "sake"]:
			t._with("katana")
			t.with_drinks(ids)
			var m: Mob = t.foe(q[0], 15.7, 17.0)
			h.hp = 60.0
			h.rally = 80.0
			h.rally_wait = 24
			var n := 0
			while m.alive() and n < 900:
				t._asleep(m)
				h.safe = 5
				t.pad.attack = n % 3 == 0
				if h.state == Hero.S.MOVE:
					h.dir = signf(m.pos.x - h.pos.x)
				t.step()
				n += 1
			said.append([n, h.hp])
		print("        %-6s falls after %.1f s, with the drink and a wound of 20 after %.1f s. She has %.0f life then, and %.0f" % [q[0], said[0][0] / 60.0, said[1][0] / 60.0, said[0][1], said[1][1]])
