extends RefCounted
## Double Vision: when her shadow cuts, where, how hard, and what it leaves alone.

const SWINGS := {"katana": ["atk1", 25.0], "giant": ["atk1", 62.0], "twin": ["atk1", 11.0], "long": ["atk1", 46.0], "whip": ["atk1", 30.0], "motor": ["atk4", 34.0]}

var t: Node


func run(test: Node) -> void:
	t = test
	for s: String in SWINGS:
		var on := _cut(s, "double")
		var off := _cut(s, "")
		t.check("%s: her shadow cuts so long after her" % s, on[1][0] - on[0][0] if on.size() > 1 else -1, 28.0, 0.0, "ticks")
		t.check("%s: with so much of her strength" % s, on[1][1] / SWINGS[s][1] if on.size() > 1 else 0.0, 0.4, 0.04, "x")
		t.truth("%s: without the glass it does not come" % s, off.size() == 1)
	_empty()
	_left_alone()
	_her_weapons()
	_from_above()
	_forgets()
	_picture()


## One swing at somebody big, and then she only stands there. [[the tick somebody lost life in, how much] ...], without what he bleeds.
func _cut(s: String, ids: String, far := 1.8) -> Array:
	t._with(s)
	t.with_drinks(ids)
	var d: Mob = t.dummy(14.0 + far)
	t.h.combo = maxi(t.h.sword.chain.find(SWINGS[s][0]), 0)
	t.h.combo_left = 30 if t.h.combo else 0
	var out := []
	var was: float = d.hp
	t.pad.attack = true
	for i in 60:
		t._asleep(d)
		d.bleed = 0
		d.marks.clear()
		var frozen: int = t.main.frozen
		t.step()
		if frozen > 0:                                   # she stands still, and so does the world
			continue
		if d.hp < was:
			if out.is_empty() or d.hp < was - 6.0 * 0.4:
				out.append([t.main.beat, was - d.hp])
			was = d.hp
		if s in ["twin", "motor"] and out.size() == 1:   # her own next blows are not what is asked for here
			for q: Dictionary in t.h.swing_hits:
				q[d] = true
			if s == "motor":
				t.h.state = Hero.S.MOVE
	return out


## It does not matter whether her own cut has met anybody: whoever comes to that place is cut.
func _empty() -> void:
	t._with("katana")
	t.with_drinks("double")
	t.pad.attack = true
	t.step(20)
	t.pad.dodge = true
	t.pad.x = -1.0
	t.step(12)
	t.pad.x = 0.0
	var d: Mob = t.dummy(15.8)
	var was: float = d.hp
	var far := 0.0
	for i in 20:
		t._asleep(d)
		t.step()
		if d.hp < was and far == 0.0:
			far = absf(d.pos.x - t.h.pos.x)
	t.truth("a cut into thin air, a roll away, and whoever has come there since is cut (she is %.1f cells off)" % far, d.hp < was and far > 3.0)


## Nobody is pushed, no life comes back, no other drink is told, nothing stops, and a shield does not throw her back.
func _left_alone() -> void:
	t._with("katana")
	var p: Drink = t.probe()
	t.main.drinks.take("double")
	var m: Mob = t.foe("press", 15.9, 17.0)
	t.h.hp = 40.0
	t.h.rally = 90.0
	t.h.rally_wait = 999
	t.pad.attack = true
	var bump := 0.0
	var life := 0.0
	var froze := 0
	var hits := 0
	for i in 50:
		t._asleep(m)
		t.h.safe = 9
		var was := [m.hp, t.h.hp, m.bump.x, p.many("hit")]
		t.step()
		if m.hp < was[0]:
			hits += 1
			if hits == 2:
				bump = m.bump.x - was[2]
				life = t.h.hp - was[1]
				froze = t.main.frozen
	t.truth("the shadow has cut him", hits == 2)
	t.truth("and pushes nobody (%.3f)" % bump, bump <= 0.0)
	t.truth("and gives no life back (%.2f)" % life, life <= 0.0)
	t.truth("time does not stand still for it", froze == 0)
	t.truth("and no drink is told of it: no hop, no beat, no second shadow", p.many("hit") == 1 and p.many("blow") == 1)
	t._with("katana")
	t.with_drinks("double")
	var r: Mob = t.foe("riot", 15.9, 17.0)
	r.dir = -1.0
	t.pad.attack = true
	t.step(26)
	t.h.pos.x = 11.0
	var guard: float = r.guard
	var back := 0.0
	for i in 16:
		t._asleep(r)
		r.dir = -1.0
		t.h.safe = 9
		var was: float = t.h.bump.x
		t.step()
		back = minf(back, t.h.bump.x - was)
	t.truth("a shield stops it, and she is not thrown back (%.3f)" % back, r.hp == r.hp_max and r.guard < guard and back == 0.0)


func _her_weapons() -> void:
	t._with("long")
	t.with_drinks("double")
	var d: Mob = t.dummy(15.8)
	var ways := []
	var seen := 0
	var opened := 0.0
	for i in 150:
		t._asleep(d)
		t.pad.attack = i in [0, 110]
		t.pad.dodge = i == 9
		t.pad.x = -1.0 if i in range(9, 46) else (1.0 if i in range(46, 96) and t.h.pos.x < 14.0 else 0.0)
		var had := [d.hp, d.marks.size()]
		t.step()
		if d.marks.size() > seen:
			ways.append([d.marks[-1], t.h.dir])
		if d.marks.is_empty() and had[1] > 1:
			opened = had[0] - d.hp
		seen = d.marks.size()
	t.truth("the long katana: her shadow leaves a mark that runs as hers did, although she looks the other way by then", ways.size() == 3 and ways[0][1] != ways[1][1] and absf(wrapf(ways[0][0] - ways[1][0], -PI, PI)) < deg_to_rad(11.0))
	t.check("and with that of her next cut it opens for", opened, 34.0, 3.5, "damage")
	var bleeds := []
	for ids: String in ["", "double"]:
		t._with("twin")
		t.with_drinks(ids)
		d = t.dummy(15.8)
		t.pad.attack = true
		var top := 0
		for i in 60:
			t._asleep(d)
			t.step()
			top = maxi(top, d.bleed)
		bleeds.append(top)
	t.check("the twin blades: what is cut twice bleeds twice as much", bleeds[1], bleeds[0] * 2, 0, "cuts")
	t._with("whip")
	t.with_drinks("double")
	d = t.dummy(18.4)
	t.pad.attack = true
	var was: float = d.hp
	var hits := 0
	for i in 50:
		t._asleep(d)
		t.step()
		if d.hp < was:
			hits += 1
			was = d.hp
	t.check("the whip: its shadow reaches as far, 4.4 cells", hits, 2, 0, "blows")
	var saws := []
	for ids: String in ["", "double"]:
		t._with("motor")
		t.with_drinks(ids)
		d = t.dummy(15.6)
		t.main.rng.seed = 3
		was = d.hp
		for i in 200:
			t._asleep(d)
			t.pad.attack = i == 0
			t.pad.attack_held = i < 160
			t.step()
		saws.append(was - d.hp)
	t.check("the motor sword: all her sawing with its shadow", saws[1] / saws[0], 1.4, 0.07, "x")


func _from_above() -> void:
	for s: String in ["katana", "giant"]:
		t._with(s)
		t.with_drinks("double")
		var d: Mob = t.dummy(15.2)
		t.pad.jump = true
		t.pad.jump_held = true
		t.step(14)
		t.pad.y = 1.0
		t.pad.attack = true
		var out := []
		var was: float = d.hp
		for i in 110:
			t._asleep(d)
			t.step()
			t.pad.y = 0.0
			t.pad.jump_held = false
			if d.hp < was:
				out.append(was - d.hp)
				was = d.hp
		t.check("%s from above: her shadow comes down there too, with" % s, out[1] / t.h.sword.slam.power[0] if out.size() > 1 else 0.0, 0.4, 0.04, "x")


## She is put somewhere else, or the run is over: what has not come yet does not come any more.
func _forgets() -> void:
	t._with("katana")
	t.with_drinks("double")
	t.pad.attack = true
	t.step(10)
	var x: Drink = t.main.drinks.of("double")
	t.truth("one blow waits", x.todo.size() == 1)
	t.main.drinks.dropped()
	t.truth("and is forgotten when she is put somewhere else", x.todo.is_empty() and x.shows.is_empty() and x.seen.is_empty())
	t.step(60)
	t.truth("whoever only stands there is not written down", x.seen.is_empty())


## Where it lies in the picture: behind the red signs on the floor, and so behind everybody.
func _picture() -> void:
	t._with("katana")
	t.with_drinks("double")
	var x: Drink = t.main.drinks.of("double")
	var shade: Node2D = x.shade
	t.truth("it lies behind the red signs on the floor", shade.get_index() < t.main.marks.get_index() and shade.get_index() > t.main.shade.get_index())
	t.pad.attack = true
	var from := -1
	var to := -1
	for i in 70:
		t.step()
		if shade.visible and shade.now:
			from = i if from < 0 else from
			to = i
	t.truth("it is seen a little before its cut until a little after it (ticks %d to %d)" % [from, to], from >= 26 and from <= 30 and to - from >= 12 and to - from <= 18)
	t.with_drinks("")
	t.truth("and is gone with the glass", shade.is_queued_for_deletion())
	var line := _print(0.061)
	t.truth("it is a drawing and no cloud: its line is dark, her hair has the colour of the drink, and her jacket, her blade and her trail are cream",
		line < 0.5 and absf(_print(0.197) - 1.0) < 0.01 and _print(0.865) == 3.0 and _print(Fx.FOAM.get_luminance()) == 3.0 and x.MOST > 0.9)
	t.truth("  and the other half of her trail has the colour too", _print(x.TONE.r) < 1.7 and _print(x.TONE.r) >= 1.0)


## How light shadow.gdshader prints a tone of the drawing: 0 is its line, 1 the colour of the drink, 3 cream. The steps are read from the shader itself.
func _print(lum: float) -> float:
	var code := FileAccess.get_file_as_string("res://src/shadow.gdshader")
	var r := RegEx.create_from_string("smoothstep\\(([0-9.]+), ([0-9.]+), lum\\)")
	var on: Array[float] = []
	for q in r.search_all(code):
		on.append(smoothstep(q.get_string(1).to_float(), q.get_string(2).to_float(), lum))
	if on.size() != 5:
		return -1.0
	var c := on[0]                                           # in the order in which they are written there
	c = lerpf(c, 1.0 + 0.55 * 2.0, on[1])
	c = lerpf(c, 1.0, on[2])
	c = lerpf(c, 1.0 + 0.70 * 2.0, on[3])
	return lerpf(c, 3.0, on[4])
