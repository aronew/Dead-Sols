extends RefCounted
## His Round, kind by kind and blow by blow: he strikes, she rolls at the last moment, and a friend of his stands beside her, or further away.

const X := 9.0                   ## where she stands
## How far away he begins, how many ticks before his blow she rolls, and in which states of his (any, if there is nothing). A second word behind the kind says
## which of its blows is meant.
const BLOWS := {
	"tech": [1.5, 3], "tech low": [1.5, 3, "sweep"], "riot": [1.6, 3, "windup strike"], "riot push": [1.0, 3, "bash"], "press": [2.0, 3, "windup slam"], "press back": [1.0, 3, "sweep"],
	"press wave": [4.6, 6, "shot"], "archer rod": [1.1, 3, "rod"], "wire hook": [5.0, 3, "shot"], "wire kick": [1.2, 3, "kick"], "after": [2.4, 3], "drone": [4.0, 3],
	"thug": [3.4, 4], "ronin": [4.5, 4], "duelist": [4.5, 4], "runner": [6.0, 4], "spare": [5.0, 4], "bailiff": [1.9, 3], "bailiff push": [1.6, 3, "shove"],
	"marshal": [2.4, 3, "windup strike"], "marshal pulse": [2.0, 3, "down"], "rack": [2.9, 3, "raise swing"], "rack grab": [2.6, 3, "open grab"], "rack butt": [1.2, 3, "butt"],
	"ferryman": [3.4, 3, "wind thrust"], "ferryman low": [1.7, 3, "shift sweep"], "porter": [1.6, 3, "windup slam"], "porter wave": [4.4, 6, "shot"], "keeper": [5.5, 3], "orb": [5.0, 3],
	"widow": [0.4, 3], "clerk": [5.0, 3]}
const TRAVELS := ["press wave", "wire hook", "drone", "thug", "ronin", "duelist", "runner", "spare", "orb", "porter wave"]      ## these do not say where: it is around her
const FLIES := {"drone": 14.6, "orb": 13.6}
const SIDE := {"clerk": 1.0, "drone": 1.0}      ## where his friend stands: the drone meets her far into the roll, and through the wall of the Clerk she rolls away from whoever stands behind it now

var t: Node


func run(to: Node) -> void:
	t = to
	t._with("katana")
	for one: String in BLOWS:
		var plain := _round(one, "", 0.0)
		var o := _round(one, "hisround", 0.0)
		var far := _round(one, "hisround", maxf(o.off, 1.2))
		t.truth("%s: she is through, his friend beside her loses %.0f, he himself %.0f" % [one, o.friend, o.him],
			o.came and o.she == 0.0 and absf(o.friend - 90.0) < 7.4 and o.him > 25.0 and o.nods)
		t.truth("  %s, and without it nothing happens to either" % ("around her" if one in TRAVELS else "where his blow lands"),
			plain.came and plain.friend == 0.0 and plain.him == 0.0 and plain.she == 0.0 and (o.area as Rect2).has_area() == not one in TRAVELS)
		t.truth("  one sees that it was his: nothing red is left of his swing, and a stroke goes on through his friend", not o.red and o.line)
		t.truth("  another one further off loses %.0f" % far.friend, far.came and far.friend == 0.0 and far.him > 25.0 and (not far.line or one == "orb"))
	_arrow()
	_twice()
	_nothing()


## An arrow is no blow that lands anywhere: it is his friends' now, from the other side.
func _arrow() -> void:
	t.fresh(X)
	t.with_drinks("hisround")
	var m: Mob = t.foe("archer", X + 9.0, 17.0)
	var f: Mob = t.dummy(X - 3.0)
	t.h.dir = 1.0
	var s := Shot.new()
	s.fire(t.main, m, "arrow", Vector2(X + 3.0, 16.0), Vector2(-0.62, 0.0), 13.0)
	t.pad.x = 1.0
	t.pad.dodge = true
	var gold := false
	for i in 60:
		t._asleep(f)
		t._asleep(m)
		t.step()
		t.pad.x = 0.0
		gold = gold or f.sprite.clip.name == "crit"
		if f.hp < 10000.0:
			break
	t.check("an arrow flies on through her: his friend behind her loses", 10000.0 - f.hp, 13.0 * 4.0, 0.01, "life")
	t.truth("  he himself nothing, and she nothing", m.hp == m.hp_max and t.h.hp == t.h.hp_max)
	t.truth("  it was his work, and the glass nods", t.main.drinks.nod("hisround") > 0.0)


## Two of them at the same moment, and a drink that gives nothing back.
func _twice() -> void:
	t.fresh(X)
	t.with_drinks("hisround")
	var a: Mob = t.dummy(X - 1.0)
	var b: Mob = t.dummy(X + 1.4)
	t.h.hp = 50.0
	t.h.rally = 90.0
	t.pad.x = 1.0
	t.pad.dodge = true
	t.step(3)
	t.pad.x = 0.0
	a.lands_in = Rect2(X - 1.0, 14.0, 3.0, 3.0)
	for k in 3:                                               # one that lasts
		a.hero.slipped(a, a.lands_in)
	b.hero.slipped(b, a.lands_in)
	var had: float = t.h.hp
	t.step(4)
	t.check("two who strike at the same moment: each loses his own share and that of the other", 10000.0 - a.hp, 70.0, 6.0, "life")
	t.check("  and so does he", 10000.0 - b.hp, 70.0, 6.0, "life")
	t.truth("  it gives her no life back", t.h.hp <= had + 0.001)
	a.hero.slipped(a, a.lands_in)
	t.step(4)
	t.check("  in the same roll it does not come again", 10000.0 - a.hp, 70.0, 6.0, "life")


func _nothing() -> void:
	t.fresh(X)
	t.with_drinks("hisround")
	var f: Mob = t.dummy(X - 1.0)
	t._asleep(f)
	t.pad.x = 1.0
	t.pad.dodge = true
	t.step(18)
	t.h.slipped(f, Rect2(X - 1.0, 14.0, 3.0, 3.0))
	t.step(4)
	t.truth("late in the roll it is a roll and nothing else", f.hp == 10000.0 and t.main.drinks.nod("hisround") == 0.0)
	t.fresh(X)
	f = t.dummy(X - 1.0)
	t.pad.dodge = true
	t.step(3)
	t.h.slipped(null, Rect2())
	t.step(2)
	t.truth("whose blow it was is gone already: his friends get it all the same", f.hp < 10000.0 and f.hp > 9940.0)


## He strikes once, with twice his strength. off: so far beside her his friend stands; 0: right there.
func _round(one: String, ids: String, off: float) -> Dictionary:
	var kind := one.get_slice(" ", 0)
	var which := one.get_slice(" ", 1) if " " in one else ""
	var how: Array = BLOWS[one]
	var when: PackedStringArray = (how[2] as String).split(" ") if how.size() > 2 else PackedStringArray()
	var x := X
	var side: float = SIDE.get(kind, -1.0)
	for i in range(2, 21) if kind == "widow" else []:       # a beam for her
		t.main.level.stands[Vector2i(i, 12)] = true
	t.fresh(x)
	t.main.rng.seed = 5
	t.main.lands = -999
	t.main.met = {kind: true}
	t.with_drinks(ids)
	var p: Drink = t.Probe.new()
	p.game = t.main
	p.hero = t.h
	t.main.drinks.works.append(p)
	var m: Mob = t.foe(kind, x + how[0], FLIES.get(kind, 17.0))
	m.dir = -1.0
	m.threat = 9.0
	m.power = 2.0
	if kind == "porter":
		m.go("chase", "idle")
	elif kind in ["archer", "wire"]:
		m.hop_wait = 9999
	var at := x + side * (off if off > 0.0 else 0.8 if side < 0.0 else 1.8)
	var f: Mob = t.dummy(at)
	f.meek = true
	var out := {came = false, friend = 0.0, him = 0.0, she = 0.0, area = Rect2(), off = 0.0, nods = false, red = false, line = false}
	var had := m.hp
	var rolled := false
	var since := 0
	var made := false
	t.h.hp = 100.0
	for i in 900:
		if not rolled:
			t.h.pos = Vector2(x, 17.0)
			t.h.vel = Vector2.ZERO
			t.h.dir = 1.0
			t.h.safe = 2
			m.threat = 9.0
		f.pos = Vector2(at, 17.0)
		f.last = f.pos
		if not made and i > 20 and which != "":
			made = _begins(m, which)
		if not rolled and _near(m, when, how[1]):
			t.h.safe = 0
			t.pad.x = 1.0
			t.pad.dodge = true
			rolled = true
		t.step()
		t.pad.x = 0.0
		since += int(rolled)
		if p.many("slipped") > 0 or not is_instance_valid(m) or since > 40:
			break
	var there: float = t.h.pos.x
	t.step(2)
	out.came = p.many("slipped") > 0
	out.friend = 10000.0 - f.hp
	out.him = had - m.hp if is_instance_valid(m) and m.alive() else had
	out.she = 100.0 - t.h.hp
	if ids:
		out.nods = t.main.drinks.nod("hisround") > 0.0
		out.red = t.main.fx.sweeps.any(func(s: Fx.Sweep) -> bool: return s.owner == m and s.fill == Fx.RED) \
			or t.main.fx.bits.any(func(b: Fx.Bit) -> bool: return b.kind == "flash" and b.tone == Fx.RED or b.kind == "ghost" and b.col == Fx.RED and b.t > 2)
		out.line = t.main.fx.bits.any(func(b: Fx.Bit) -> bool: return b.kind == "path" and b.tone == t.main.drinks.works[0].colour \
			and (absf(b.pts[0].y - b.pts[1].y) < 0.01 and minf(b.pts[0].x, b.pts[1].x) < at - 0.5 and maxf(b.pts[0].x, b.pts[1].x) > at + 0.5 or kind == "orb" and b.pts[0] == (m as Orb).foot))      # a beam goes back the way it came
	if out.came:
		out.area = p.one("slipped")[2]
		var a: Rect2 = out.area
		var end := there + 2.0 * side if not a.has_area() else (a.position.x - 1.0 if side < 0.0 else a.end.x + 1.0)
		out.off = absf(x - end) + f.half + 0.12
	for i in range(2, 21) if kind == "widow" else []:
		t.main.level.stands.erase(Vector2i(i, 12))
	return out


## He is brought to the blow that is asked for. Returns whether it is on its way.
func _begins(m: Mob, which: String) -> bool:
	if not m.state in ["chase", "rest", "patrol", "notice"]:
		return false
	match m.kind + " " + which:
		"tech low":
			m.strike_at = m.ahead(Tech.LOW)
			m.go("sweep", "sweep")
		"riot push": m.wind("bash", "bash", Riot.PUSH)
		"press back":
			m.strike_at = Rect2(m.pos.x - 2.5, m.pos.y - 2.7, 5.0, 2.7)
			m.go("sweep", "sweep")
		"archer rod": m.wind("rod", "strike", Archer.ROD)
		"wire kick": m._kick()
		"bailiff push": m._shoves()
		"rack grab": m.wind("open", "open", Rackmother.GRAB)
		"rack butt": m.wind("butt", "butt", Rackmother.BUTT)
	return true


func _near(m: Mob, when: PackedStringArray, wait: int) -> bool:
	if "shot" in when:
		return t.main.shots_in_air.any(func(s: Shot) -> bool: return s.lands_in() <= wait)
	if when and not m.state in when:
		return false
	var d: Array = m.danger()
	return d[0] <= wait and (d[1] as Rect2).grow(0.3).intersects(t.h.box())
