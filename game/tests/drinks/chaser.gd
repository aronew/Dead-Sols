extends RefCounted
## Chaser: which sword has which big one, how much time there is for each of the three, and where it does not come.

const BIG := {"katana": "atk4", "giant": "atk3", "twin": "atk3", "long": "atk1", "whip": "atk4", "motor": "atk4"}
const GUNS := ["smg", "double", "laser"]

var t: Node


func run(test: Node) -> void:
	t = test
	for s: String in BIG:
		for g: String in GUNS:
			var q := _three(s, g, "chaser")
			t.truth("%s and %s: cut, shot, and the big one (%s) %d ticks after the shot, %.0f in all" % [s, g, q.swing, q.after, q.much], q.swing == BIG[s] and q.big and q.after <= 45)
		if s != "long":                                  # hers is the one her round begins with anyway
			t.truth("%s: without the glass it is a small one" % s, _three(s, "smg", "").swing != BIG[s])
	_leap()
	_pounce()
	_click()
	_in_time()
	_waits()
	_not_there()
	_wheel()
	_clicks_early()
	_again()
	_beside_others()
	_its_own_light()


## She cuts somebody, shoots him as soon as she can, and strikes as soon as that has hit him. wait: ticks more before the shot, and before the last cut.
func _three(s: String, g: String, ids: String, wait := [0, 0], how := Callable()) -> Dictionary:
	t._with(s)
	t.h.take_up(g, true, false)
	t.with_drinks(ids)
	var d: Mob = t.dummy(15.6)
	var shot := 0
	var cut := 0
	var out := {swing = "", big = false, after = 999, much = 0.0, ready = false, foe = d}
	t.pad.attack = true
	for i in 260:
		t._asleep(d)
		t.h.safe = 5
		var beat: int = t.main.beat
		if cut == 0 and d.hp < d.hp_max:
			cut = beat
		elif cut > 0 and shot == 0 and t.main.beat - cut >= wait[0]:
			t.pad.shoot = t.h.arm != t.h.gun and t.h.shoot_buf <= 0
			t.pad.shoot_held = t.h.arm != t.h.gun or g == "laser" and t.h.arm.fill < 1.0
		var was: float = d.hp
		if shot > 0 and t.main.beat - shot >= wait[1] and out.swing == "":
			if how.is_valid():
				how.call(t.main.beat - shot - wait[1])
			else:
				t.pad.attack = t.h.attack_buf <= 0
		t.step()
		if cut > 0 and shot == 0 and t.h.arm == t.h.gun and d.hp < was:
			shot = t.main.beat
			t.pad.shoot_held = false
		if ids:
			out.ready = out.ready or t.main.drinks.of("chaser").ready > 0
		if shot > 0 and t.h.arm == t.h.sword and t.h.state == Hero.S.ATTACK:
			if out.swing == "":
				out.swing = t.h.swing
				out.big = ids != "" and t.main.drinks.of("chaser").big == t.h.swing
				d.hp = d.hp_max
				d.bleed = 0
				d.marks.clear()
				was = d.hp
		if out.swing != "" and out.after == 999 and d.hp < was:
			out.after = t.main.beat - shot
		if out.swing != "" and t.h.state in [Hero.S.MOVE, Hero.S.DODGE]:
			break
	out.much = d.hp_max - d.hp
	return out


## Of two whom she lands on the one she has shot gets all of it, and she leaps after him although the other one is nearer.
func _leap() -> void:
	var q := _three("giant", "smg", "chaser")
	t.check("the leap of the giant sword comes down on him as at the end of a whole round", q.much, 160.0, 14.0, "damage")
	t._with("giant")
	t.with_drinks("chaser")
	var x: Drink = t.main.drinks.of("chaser")
	var near: Mob = t.dummy(16.4)
	var far: Mob = t.dummy(18.0)
	x.cut = 20
	x.hit(far, 6.0, t.h.gun)
	t.pad.attack = true
	for i in 90:
		t._asleep(near)
		t._asleep(far)
		t.step()
	t.check("  the one she has shot, and he stands behind another one", far.hp_max - far.hp, 160.0, 14.0, "damage")
	t.check("  that other one", near.hp_max - near.hp, 105.0, 9.0, "damage")
	t._with("giant")
	t.with_drinks("chaser")
	x = t.main.drinks.of("chaser")
	near = t.dummy(15.2)
	far = t.dummy(19.6)
	x.cut = 20
	x.hit(far, 6.0, t.h.gun)
	t.pad.attack = true
	for i in 90:
		t._asleep(near)
		t._asleep(far)
		t.step()
	t.check("  and he is out of reach from the nearer one: she goes all the way to him", far.hp_max - far.hp, 160.0, 14.0, "damage")


## That leap is a pounce, low and short, however far away he is and with whatever she shot him. Nothing of it stays in the sword.
func _pounce() -> void:
	for g: String in GUNS:
		var q := _down(3.0, 0.0, g)
		t.truth("%s, and the giant sword is down on him %d ticks after she strikes, off the floor after %d, and never higher than %.2f" % [g, q.hit, q.lift, q.top], q.hit >= 18 and q.hit <= 22 and q.lift <= 3 and q.top < 1.2)
	var gaps := [0.7, 2.0, 5.0, 7.0].map(func(gap: float) -> Array: return [gap, _down(gap)])
	t.truth("  near or far: %s" % ", ".join(gaps.map(func(e: Array) -> String: return "%.1f: %d ticks, %d" % [e[0], e[1].hit, e[1].much])),
		gaps.all(func(e: Array) -> bool: return e[1].hit <= 22 and absf(e[1].much - 160.0) < 14.0))
	t.truth("  the next shot comes %d ticks after that" % (gaps[1][1].shot - gaps[1][1].hit), gaps[1][1].shot - gaps[1][1].hit <= 8)
	var up := _down(2.6, 3.5)
	t.check("  somebody who flies in front of her, 3.5 over the floor, is in its way", up.much, 160.0, 14.0, "damage")
	var big: Dictionary = t.h.sword.slam
	var plain := _down(2.6, 0.0, "smg", false)
	t.truth("the glass still in her, but no shot: the leap of her round is as high and as slow as ever (%.2f, %d ticks), and so is the way out of the floor" % [plain.top, plain.hit],
		plain.hit >= 33 and plain.top > 1.5 and big.has("over") and not t.h.sword.slam.has("over") and not t.h.sword.slam.has("shoot"))
	t.truth("  and up there it meets nobody", _down(2.6, 3.5, "smg", false).much == 0.0)
	_down(2.0)
	t.main.drinks.gone()
	t.truth("the glass is gone in the middle of it: the sword has its own leap again", not t.h.sword.pounces and t.h.sword.first == null and not t.h.sword.slam.has("over"))


## She has shot somebody so far away and so high up, and strikes, and shoots again as soon as she can. Or she leaps as in her round, without the shot.
func _down(gap: float, high := 0.0, g := "smg", beat := true) -> Dictionary:
	t._with("giant")
	t.h.take_up(g, true, false)
	t.with_drinks("chaser")
	var d: Mob = t.dummy(14.0 + gap)
	if high > 0.0:
		d = t.foe("drone", 14.0 + gap, 17.0 - high)
		d.hp = 10000.0
		d.hp_max = 10000.0
	if beat:
		var x: Drink = t.main.drinks.of("chaser")
		x.cut = 20
		x.hit(d, 6.0, t.h.gun)
		t.pad.attack = true
	else:
		t.h.draw_arm(t.h.sword)
		t.h._swing("atk3")
	var out := {lift = 0, hit = 0, top = 0.0, much = 0.0, shot = 0}
	var from: int = t.main.beat
	for i in 110:
		t._asleep(d)
		t.h.safe = 5
		if high > 0.0:
			d.pos = Vector2(14.0 + gap, 17.0 - high)
		t.pad.shoot = out.hit > 0
		t.step()
		var n: int = t.main.beat - from
		out.top = maxf(out.top, 17.0 - t.h.pos.y)
		if out.lift == 0 and not t.h.grounded:
			out.lift = n
		if out.hit == 0 and d.hp < d.hp_max:
			out.hit = n
			out.much = d.hp_max - d.hp
		if out.shot == 0 and t.h.arm == t.h.gun and out.hit > 0:
			out.shot = n
			break
	t.pad.shoot = false
	return out


## The long katana clicks right after it, and two marks open: that of the first cut and that of this one.
func _click() -> void:
	t._with("long")
	t.h.take_up("smg", true, false)
	t.with_drinks("chaser")
	var d: Mob = t.dummy(15.6)
	t.pad.attack = true
	t.step(8)
	d.marks.clear()
	d.marked(0.0, 200)                                   # that of the first cut
	var x: Drink = t.main.drinks.of("chaser")
	x.ready = 20
	while t.h.state != Hero.S.MOVE:
		t.step()
	d.marks.clear()
	d.marked(0.0, 200)
	x.ready = 20
	t.pad.attack = true
	var cut := 0
	var open := 0
	var much := 0.0
	for i in 40:
		t._asleep(d)
		var had := [d.hp, d.marks.size()]
		t.step()
		if d.marks.size() == 2 and cut == 0:
			cut = t.h.st
		if had[1] == 2 and d.marks.is_empty() and open == 0:
			open = t.h.st
			much = had[0] - d.hp
	t.check("the long katana: from its cut to the opening of both", open - cut, 9.0, 1.0, "ticks")
	t.check("and that costs", much, 34.0, 3.5, "damage")


func _in_time() -> void:
	t.truth("a shot 34 ticks after the cut is still in time", _three("katana", "smg", "chaser", [33, 0]).big)
	t.truth("one 42 ticks after it is not", not _three("katana", "smg", "chaser", [42, 0]).ready)
	t.truth("the last cut 36 ticks after the shot is still in time", _three("katana", "smg", "chaser", [0, 36]).big)
	t.truth("54 ticks after the first of three, 44 after the last of them, it is a small one", not _three("katana", "smg", "chaser", [0, 54]).big)


## The trigger is pulled in time, and then it takes its time. Or the finger stays on it.
func _waits() -> void:
	for lamps: float in [2.0, 5.0]:
		t._with("katana")
		t.h.take_up("laser", true, false)
		t.with_drinks("chaser")
		var d: Mob = t.dummy(16.6)
		var x: Drink = t.main.drinks.of("chaser")
		x.cut = x.ROW
		t.h.gun.fill = 0.0
		t.pad.shoot = true
		var n := 0
		while x.ready == 0 and n < 200:
			n += 1
			t._asleep(d)
			t.pad.shoot_held = t.h.gun.fill < lamps or t.h.arm != t.h.gun
			t.step()
		t.truth("the laser cannon fills up to %d lamps first, %d ticks: still in time" % [lamps, n], x.ready > 0 and n > x.ROW)
	t._with("katana")
	t.h.take_up("smg", true, false)
	t.with_drinks("chaser")
	var m: Mob = t.dummy(16.6)
	var c: Drink = t.main.drinks.of("chaser")
	c.cut = c.ROW
	for i in 90:
		t._asleep(m)
		t.pad.shoot_held = true
		t.step()
	t.pad.shoot_held = false
	t.truth("90 ticks on the trigger of the red SMG: it is ready, and the light stands on her sword", c.ready > 30 and c.light.visible)
	t.pad.attack = true
	t.step(2)
	t.truth("  and her next cut is the big one (%s), and the light is gone" % t.h.swing, t.h.swing == "atk4" and c.big == "atk4" and not c.light.visible)
	t._with("katana")
	c = t.main.drinks.of("chaser")
	c.cut = 30
	c.hit(m if is_instance_valid(m) else t.dummy(16.6), 6.0, t.h.gun)
	t.step(c.ROW + 1)
	t.truth("nobody strikes: after %d ticks it goes out" % c.ROW, c.ready == 0 and not c.light.visible)


## The wheel of the twin blades takes them off the floor. A shot out of it, and the next one is a wheel again, up there.
func _wheel() -> void:
	t._with("twin")
	t.with_drinks("chaser")
	var x: Drink = t.main.drinks.of("chaser")
	t.pad.jump = true
	t.step(9)
	x.ready = 20
	t.pad.attack = true
	t.step(2)
	t.truth("the twin blades have a big one in the air too (%s)" % t.h.swing, not t.h.grounded and t.h.swing == "air2" and x.big == "air2")
	t.step(60)
	t._with("twin")
	t.h.take_up("smg", true, false)
	t.with_drinks("chaser")
	x = t.main.drinks.of("chaser")
	var d: Mob = t.dummy(15.4)
	x.ready = 20
	t.pad.attack = true
	var cuts := 0
	var last := d.hp
	for i in 60:
		t._asleep(d)
		t.pad.shoot = t.h.st == 8 and t.h.swing == "atk3"
		t.step()
		if d.hp < last and t.h.arm == t.h.sword:
			cuts += 1
		last = d.hp
		if t.h.arm == t.h.gun:
			break
	t.truth("she pulls the trigger in the middle of the wheel: first come all four cuts (%d), then the shot" % cuts, cuts == 4 and t.h.arm == t.h.gun)
	t.step(40)
	t.h.draw_arm(t.h.sword)
	x.ready = 0
	t.h._swing("atk3")
	t.truth("  a wheel of her round lets the shot go as early as ever", not t.h.sword.swings.atk3.has("shoot"))
	t.step(60)


## She shoots before the long katana has clicked: her hand has pushed it in on the way, and the cut opens.
func _clicks_early() -> void:
	t._with("long")
	t.h.take_up("smg", true, false)
	t.with_drinks("chaser")
	var x: Drink = t.main.drinks.of("chaser")
	var d: Mob = t.dummy(15.6)
	x.ready = 20
	t.pad.attack = true
	t.step(6)
	var marked := d.marks.size()
	for i in 30:
		t._asleep(d)
		t.pad.shoot = i == 0
		t.step()
	t.truth("the long katana: a shot before the click does not take the cut away (%d open, then %d)" % [marked, d.marks.size()], marked == 1 and d.marks.is_empty())


func _not_there() -> void:
	var up := func(i: int) -> void:
		t.pad.jump = i == 0
		t.pad.jump_held = i < 3
		t.pad.attack = i == 5
	var q := _three("katana", "smg", "chaser", [0, 0], up)
	t.truth("not in the air (%s)" % q.swing, q.swing == "air1" and not q.big)
	var x: Drink = t.main.drinks.of("chaser")
	var lit: bool = x.light.visible
	for i in 90:
		t.step()
		if t.h.grounded:
			break
	t.step(2)
	t.truth("but the beat goes on until she stands again, and there the light is back", x.ready > 30 and not lit and x.light.visible)
	var roll := func(i: int) -> void:
		t.pad.dodge = i == 0
		t.pad.x = -1.0 if i == 0 else 0.0
		t.pad.attack = i == 14
	q = _three("katana", "smg", "chaser", [0, 0], roll)
	t.truth("not out of a roll (%s)" % q.swing, q.swing == "rush" and not q.big)


## The big one is a cut like any other: she shoots him again, and the next one is big too.
func _again() -> void:
	var q := _three("katana", "smg", "chaser")
	var x: Drink = t.main.drinks.of("chaser")
	for i in 40:
		t._asleep(q.foe)
		t.pad.shoot = x.ready == 0 and i % 6 == 0
		t.pad.shoot_held = x.ready == 0
		t.pad.attack = x.ready > 0 and t.h.attack_buf <= 0
		t.step()
		if x.big != "":
			break
	t.truth("after the big one another shot, and the next cut is the big one again (%s)" % t.h.swing, t.h.swing == "atk4" and x.big == "atk4")


## Whichever glass she had first: off a wall the lunge comes, and the big one waits for the next cut. And the twin blades are as far in it with Hot Sake.
func _beside_others() -> void:
	for ids: String in ["chaser,rebound", "rebound,chaser"]:
		_now("katana", ids)
		t.main.drinks.of("rebound").cuts = 20
		t.pad.attack = true
		t.step(2)
		var x: Drink = t.main.drinks.of("chaser")
		t.truth("%s: just off a wall, on the floor: %s, and it is %s" % [ids, t.h.swing, "still there" if x.ready > 0 else "spent"], t.h.swing == "rush" and x.ready > 0 and t.main.drinks.nod("chaser") == 0.0)
	var far := []
	for ids: String in ["chaser,sake", "sake,chaser"]:
		_now("twin", ids)
		t.h.hp = 60.0
		t.h.rally = 72.0
		t.h.rally_wait = Hero.RALLY_WAIT
		t.pad.attack = true
		t.step()
		far.append([t.h.swing, t.h.st])
	t.truth("the twin blades with Hot Sake: %s" % [far], far[0] == far[1] and far[0][0] == "atk3" and far[0][1] > 1)


## The shot has just hit him.
func _now(s: String, ids: String) -> void:
	t._with(s)
	t.with_drinks(ids)
	t.main.drinks._did.clear()
	t.h.stand_at(Vector2(12.0, 17.0))
	t.step(3)
	t.main.drinks.of("chaser").ready = 30


## Only the big one is blue. The cut that goes straight on from it is as pale as every other.
func _its_own_light() -> void:
	t._with("katana")
	t.h.draw_arm(t.h.sword)
	t.with_drinks("chaser")
	var d: Mob = t.dummy(15.6)
	var x: Drink = t.main.drinks.of("chaser")
	x.ready = 60
	var tones := {}
	for i in 110:
		t._asleep(d)
		t.h.safe = 5
		t.pad.attack = i % 8 == 0
		t.step()
		for s: Fx.Sweep in t.main.fx.sweeps:
			if s.owner == t.h and not tones.has(s.clip.name):
				tones[s.clip.name] = s.tone
	var blue: Array = tones.keys().filter(func(n: String) -> bool: return tones[n] == x.colour)
	t.truth("chaser: only the big one is blue (%s)" % [tones], blue == [BIG.katana] and tones.size() > 1)
