extends RefCounted
## No Spill: she rolls in the middle of a swing, and the blow comes after the roll. For all six swords, every swing, and early and late in each of them.

const PRESS := 19                ## So many ticks after the roll was pressed the blow lands: in the 18th tick of the roll, three after she can leave it
var t: Node


func run(scene: Node) -> void:
	t = scene
	_table()
	_over_her_head()
	_goes_on()
	_turns()
	_yields()
	_wins_nothing()
	_its_own_light()


## One swing, broken off by a roll at this tick of it. What comes of it: {landed: [ticks after the press], did, swing, at, tick, dir}
func _try(sword: String, n: String, at: int, on := true, foe := 16.2, x := 14.0) -> Dictionary:
	var h: Hero = t.h
	t._with(sword, x)
	h.draw_arm(h.sword)                                          # she may still have a gun in her hands from before
	t.with_drinks("nospill" if on else "")
	var air: bool = n in h.sword.air
	if air:
		h.pos.y -= 3.0
		h.last = h.pos
		h.grounded = false
		h.vel.y = -0.12
	var d: Mob = t.dummy(foe) if not air else t.foe("drone", foe, 14.4)
	d.hp = 10000.0
	d.hp_max = 10000.0
	h.combo = maxi(h.sword.chain.find(n), 0)
	h._swing(n)
	while h.st < at and h.state == Hero.S.ATTACK:
		t._asleep(d)
		h.safe = 5
		t.step()
	return _rolls(d, 45 if n != "atk3" or sword != "giant" else 60)


func _rolls(d: Mob, long: int) -> Dictionary:
	var h: Hero = t.h
	var out := {landed = [], did = 0.0, had = 10000.0 - d.hp, dir = h.dir, safe = 0}
	var last := d.hp
	h.safe = 0
	t.pad.dodge = true
	for i in long:
		t._asleep(d)
		t.step()
		while t.main.frozen > 0:
			t.step()
		out.safe += int(h.invulnerable())
		if d.hp < last - 4.0:
			out.landed.append(i + 1)
			out.did += last - d.hp
		last = d.hp
		if i > 2 and h.state in [Hero.S.ATTACK, Hero.S.SLAM] and not out.has("swing"):
			out.swing = h.swing if h.state == Hero.S.ATTACK else "slam"
			out.at = h.st
			out.tick = i + 1
			out.dir = h.dir
			out.bare = h.invulnerable()
	return out


## Every swing, rolled out of in its first tick, in the last one before its last blow, and once that has landed.
func _table() -> void:
	for sword: String in t.SIX:
		t._with(sword)
		var a: Arm = t.h.sword
		var line := ""
		var good := true
		for n: String in a.swings:
			if n == "slam":
				continue
			var s: Dictionary = a.swings[n]
			var end := 0
			for b: Dictionary in a.blows(s):
				end = maxi(end, b.hit)
			var whole: bool = end > 900 or s.has("again")
			if n == "atk4" and sword == "long":                    # nobody is marked here: it is only a gesture (see below)
				continue
			end = int(s.get("last", 6)) if end > 900 else end
			var early := _try(sword, n, 1)
			var late := _try(sword, n, end - 1)
			var gone := _try(sword, n, end + 1)
			var first := early.landed[0] as int if early.landed else 0
			line += "\n        %-5s blow at %-7s rolled at 1: goes on in tick %s at %s, lands %s   at %d: %s, lands %s   at %d: %s" % [n,
				",".join(a.blows(s).map(func(b: Dictionary) -> String: return str(b.hit) if b.hit < 900 else "-")), early.get("tick", "-"), early.get("at", "-"),
				early.landed.slice(0, 4), end - 1, late.get("at", late.get("swing", "-")), late.landed.slice(0, 4), end + 1, gone.get("swing", "nothing")]
			var due: bool = first in [PRESS - 2, PRESS] if n in a.air or not whole else first >= PRESS
			var rips: bool = s.get("last", 0) > end                 # the saw stands on them, and what is to come is still the best of it
			if not (due and early.tick == 16 and late.has("swing") and (not gone.has("swing") or gone.swing == "slam" or rips)):
				good = false
				line += "   <-- "
		t.truth("%s: %d ticks after the roll the blow lands, whichever swing it was, and nothing comes when it had landed already%s" % [sword, PRESS, line], good)
	var off := _try("katana", "atk1", 3, false)
	t.truth("without the drink nothing comes after the roll", off.landed.is_empty() and not off.has("swing"))
	var on := _try("katana", "atk1", 3)
	t.check("the blow is as hard as ever (atk1: 23 to 30)", on.did, 26.5, 4.0)
	t.truth("the roll protects her until she takes the blow up again, %d ticks, and without the drink %d" % [on.safe, off.safe], on.safe == Hero.PERFECT and off.safe > on.safe)
	t.truth("  and nothing does when she takes the blow up again", not on.bare)

	# whoever had the first blow of a swing does not get it twice
	var two := _try("twin", "atk1", 5)
	t.truth("rolled between two blows only the second one is still to come: %s" % [two.landed], two.landed.size() == 1 and two.had > 4.0)

	# the click of the long katana: what is marked stays marked while she rolls, and opens when it clicks
	var h: Hero = t.h
	t._with("long")
	t.with_drinks("nospill")
	var d: Mob = t.dummy(16.2)
	h._swing("atk1")
	for i in 25:
		t._asleep(d)
		h.safe = 5
		t.step()
	h.combo = 3
	h._swing("atk4")
	while h.st < 6:
		t._asleep(d)
		t.step()
	var marks := d.marks.size()
	var r := _rolls(d, 60)
	t.truth("the long katana: %d marks stay shut in the roll and open %s ticks after it was pressed" % [marks, r.landed], marks > 0 and r.landed.size() == 1 and r.landed[0] > PRESS)


## The whip trails behind her when she comes up. What comes down before her has to go over her head first, not through her.
func _over_her_head() -> void:
	var h: Hero = t.h
	for n: String in ["atk1", "atk3"]:
		for one: float in [15.6, 20.0]:                              # she turns to him, and she does not
			t._with("whip")
			t.with_drinks("nospill")
			var d: Mob = t.dummy(one)
			h.combo = h.sword.chain.find(n)
			h._swing(n)
			t.step(5)
			t.pad.dodge = true
			var way := []
			for i in 40:
				t._asleep(d)
				t.pad.x = 1.0 if i > 3 and one > 18.0 else 0.0
				t.step()
				if i > 6 and h.state == Hero.S.ATTACK and h.swing == n and way.size() < 4:
					var at: Vector2 = h.sword.get("chain_").tip() - h.pos
					way.append(Vector2(snappedf(at.x * h.dir, 0.1), snappedf(-at.y, 0.1)))
			t.pad.clear()
			t.truth("the whip, %s, %s: its point goes over her head, %s" % [n, "she has turned to him" if h.dir < 0.0 else "straight on", way], way.any(func(q: Vector2) -> bool: return q.y > 2.1 and q.x < 1.6))


## After the third blow comes the fourth, although a roll lies between them.
func _goes_on() -> void:
	var h: Hero = t.h
	for on: bool in [true, false]:
		var said := []
		for sword: String in t.SIX:
			t._with(sword)
			t.with_drinks("nospill" if on else "")
			var d: Mob = t.dummy(16.2)
			h.combo = 1
			h._swing(h.sword.chain[1])
			t.step(2)
			t.pad.dodge = true
			var next := ""
			for i in 90:
				t._asleep(d)
				h.safe = 5
				t.pad.attack = i == 30
				t.step()
				if i > 24 and h.state == Hero.S.ATTACK and h.swing != h.sword.chain[1]:
					next = h.swing
					break
			said.append(next)
		if on:
			t.truth("the round goes on: a roll in the second swing, and the next strike is the third %s" % [said], said.all(func(n: String) -> bool: return n == "atk3"))
		else:
			t.truth("  without it she begins again %s" % [said], not "atk3" in said)


## Whom she has rolled past she turns to. But not away from somebody ahead, not for nobody, and not when she is asked to look elsewhere.
func _turns() -> void:
	var h: Hero = t.h
	t.truth("she turns to whom she has rolled past", _try("katana", "atk1", 3).dir == -1.0)
	t.truth("  not when nobody is within reach", _try("katana", "atk1", 3, true, 30.0).dir == 1.0)
	var ways := []
	for x: float in [1.0, -1.0]:
		t._with("katana")
		t.with_drinks("nospill")
		var a: Mob = t.dummy(15.4)
		var b: Mob = t.dummy(20.2)
		h._swing("atk1")
		t.step(3)
		t.pad.dodge = true
		for i in 17:
			t._asleep(a)
			t._asleep(b)
			t.pad.x = x if i > 3 else 0.0
			t.step()
		ways.append(h.dir)
	t.truth("  with one ahead and one behind she looks where the player points: %s" % [ways], ways == [1.0, -1.0])
	t.with_drinks("")


## The last press wins: a shot, a jump, a flask.
func _yields() -> void:
	var h: Hero = t.h
	var after := func(what: Callable, gun := "laser") -> Array:
		t._with("katana")
		h.arm = h.sword
		h.take_up(gun, true, false)
		t.step(2)
		t.with_drinks("nospill")
		h.flasks = 2
		h.hp = 50.0
		h._swing("atk1")
		t.step(3)
		t.pad.dodge = true
		for i in 40:
			t.pad.jump_held = false
			if i == 12:
				what.call()
			t.step()
			if i > 14 and h.state != Hero.S.DODGE and (h.state != Hero.S.MOVE or not h.grounded or i > 30):
				var is_ := [h.state, h.arm.name, h.swing if h.state == Hero.S.ATTACK else ""]
				t.pad.clear()
				return is_
		return []
	var none: Array = after.call(func() -> void: pass)
	t.truth("nothing pressed: she strikes %s" % [none], none == [Hero.S.ATTACK, "katana", "atk1"])
	var cut: Array = after.call(func() -> void: t.pad.attack = true)
	t.truth("a strike pressed in the roll: the same swing, no other one before it %s" % [cut], cut == [Hero.S.ATTACK, "katana", "atk1"])
	var shot: Array = after.call(func() -> void: t.pad.shoot = true)
	t.truth("a shot pressed in the roll: she shoots %s" % [shot], shot[1] == "laser")
	var jump: Array = after.call(func() -> void: t.pad.jump = true)
	t.truth("a jump: she jumps %s" % [jump], jump[0] == Hero.S.MOVE)
	var drink: Array = after.call(func() -> void: t.pad.heal = true)
	t.truth("a flask: she drinks %s" % [drink], drink[0] == Hero.S.HEAL)


## Cut and roll pressed together, over and over, against somebody who stands there, for ten seconds. It must not do more than the strikes alone, nor than the cut out of a roll that everybody has.
func _wins_nothing() -> void:
	var h: Hero = t.h
	var does := func(sword: String, ids: String, how: String) -> float:
		t._with(sword, 20.0)
		t.with_drinks(ids)
		var d: Mob = t.dummy(21.4)
		var gone := 0
		var phase := 0
		for i in 600:
			t._asleep(d)
			h.safe = 5
			phase += 1
			match how:
				"strikes":
					t.pad.attack = i % 3 == 0
				"together":
					if h.state == Hero.S.MOVE and h.dodge_wait == 0 or h.state == Hero.S.ATTACK and h.st > 8 and h.dodge_wait == 0:
						t.pad.attack = true
						phase = 0
					t.pad.dodge = phase == 1
				"rolls":
					if h.dodge_wait == 0 and h.state != Hero.S.DODGE and (h.state == Hero.S.MOVE or h.st > 8):
						t.pad.dodge = true
					t.pad.attack = h.state == Hero.S.DODGE and h.st == 10
			if h.state == Hero.S.MOVE or h.state == Hero.S.DODGE:
				t.pad.x = 0.0
			if h.state == Hero.S.MOVE and absf(d.pos.x - h.pos.x) > 0.5:
				h.dir = signf(d.pos.x - h.pos.x)
			t.step()
			gone += 1
		return (10000.0 - d.hp) / gone * 60.0
	var bad := []
	for sword: String in t.SIX:
		var a: float = does.call(sword, "", "strikes")
		var b: float = does.call(sword, "", "rolls")
		var c: float = does.call(sword, "nospill", "together")
		print("        %-7s a second: strikes %.0f, cuts out of rolls %.0f, with the drink cut and roll together %.0f" % [sword, a, b, c])
		if c > maxf(a, b) * 1.03:
			bad.append(sword)
	t.truth("cut and roll together win nothing %s" % [bad], bad.is_empty())


## The blow after the roll has the colour of the glass, and the next one, which goes straight on from it, has not. Hot Sake gives it its own.
func _its_own_light() -> void:
	var h: Hero = t.h
	for ids: String in ["nospill", "sake,nospill", "nospill,sake"]:
		t._with("katana", 14.0)
		h.draw_arm(h.sword)
		t.with_drinks(ids)
		var d: Mob = t.dummy(16.2)
		d.hp_max = 10000.0
		d.hp = 10000.0
		var tones := {}
		h._swing("atk1")
		t.step(3)
		t.pad.dodge = true
		for i in 90:
			t._asleep(d)
			h.safe = 5
			if ids != "nospill":
				h.rally = 100.0
				h.hp = 60.0
			t.pad.attack = i == 34
			t.step()
			for q: Fx.Sweep in t.main.fx.sweeps:
				if q.owner == h and i > 4:
					tones[q.clip.name] = q.tone
		var next: Color = Fx.PALE if ids == "nospill" else Color("ff77b7")
		t.truth("%s: the next swing has its own light (%s)" % [ids, tones], tones.size() == 2 and tones.get("atk2") == next)
