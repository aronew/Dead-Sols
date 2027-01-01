extends RefCounted
## Drinks on Me: with every sword and for every kind: who comes to her feet, how far, and where nobody goes.

const SIX := ["katana", "giant", "twin", "long", "whip", "motor"]
const X := 14.0
const ALL := ["tech", "archer", "wire", "thug", "ronin", "duelist", "spare", "after", "ferryman", "widow"]
const HALF := ["riot", "runner", "keeper", "clerk"]
const QUARTER := ["press", "porter", "marshal", "rack"]
const NOT := ["bailiff", "drone", "orb", "cantor"]
## In these nothing brings him off it, or he is not on his feet.
const SURE := {"tech": ["strike"], "riot": ["strike", "bash"], "press": ["windup", "slam"], "thug": ["punch"], "ronin": ["cut"], "duelist": ["lunge"], "runner": ["charge"], "spare": ["spread", "leap"], "after": [],
	"ferryman": ["thrust"], "keeper": ["lift"], "marshal": ["windup", "strike", "down"], "rack": ["raise", "open", "swing", "grab"], "porter": ["windup", "slam", "stuck"]}

var t: Node


func run(to: Node) -> void:
	t = to
	_swords()
	_kinds()
	_breath()
	_places()


## She jumps and comes down with her sword. Returns the ticks from the blow on the floor until everybody stands.
func _slam(watch := Callable()) -> void:
	t.pad.jump = true
	t.pad.jump_held = true
	t.step(14)
	t.pad.jump_held = false
	t.pad.y = 1.0
	t.pad.attack = true
	for i in 90:
		t.step()
		if watch.is_valid():
			watch.call(i)
		if t.h.grounded and i > 6 and i > 45:
			break
	t.pad.y = 0.0


func _swords() -> void:
	for n: String in SIX:
		t._with(n)
		t.fresh(X)
		t.with_drinks("onme")
		var m: Array[Mob] = []
		for at: float in [-5.5, -3.6, 3.4, 5.0]:
			var one: Mob = t.foe("tech", X + at, 17.0)
			one.hp = 5000.0
			one.meek = true
			m.append(one)
		var hp := m.map(func(a: Mob) -> float: return a.hp)
		var nods := [false]
		_slam(func(_i: int) -> void:
			nods[0] = nods[0] or t.main.drinks.nod("onme") > 0.0
			for a in m: a.cooldown = 99)
		var d := m.map(func(a: Mob) -> float: return snappedf(a.pos.x - t.h.pos.x, 0.01))
		var at := d.duplicate()                                  # whoever the blow has thrown up comes down behind the one who slides past under him
		at.sort()
		var hurt := m.filter(func(a: Mob) -> bool: return a.hp < 5000.0).size()
		t.truth("%s: from -5.5, -3.6, 3.4 and 5 cells they come to %s, and it hurts %d of them" % [n, d, hurt], at[1] < -0.5 and at[1] > -1.9 and at[2] > 0.5 and at[2] < 1.9 and at[0] < at[1] and at[0] > -2.9 and at[3] > at[2] and at[3] < 2.9)
		t.truth("  and the glass nods", nods[0])


func _kinds() -> void:
	t._with("katana")
	for kind: String in ALL + HALF + QUARTER + NOT:
		for how: String in ["stands", "winds up", "strikes"]:
			t.fresh(X)
			t.with_drinks("onme")
			t.main.rng.seed = 5
			t.main.lands = -999
			t.main.met = {kind: true}
			var m: Mob = t.foe(kind, X + 4.6, 15.0 if kind in ["drone", "orb", "cantor"] else 17.0)
			m.hp = 5000.0
			m.dir = -1.0
			m.news = false
			var began := false
			if how != "stands":
				if kind == "porter":
					m.go("chase", "idle")
				for i in 900:
					m.threat = 9.0
					t.h.safe = 9
					t.h.pos = Vector2(X, 17.0)
					t.h.vel = Vector2.ZERO
					t.step()
					began = m.winding_up() if how == "winds up" else (m.strikes() and not m.winding_up())
					if began:
						break
				if not began:
					continue
			t.h.safe = 0
			t.h.pos = Vector2(m.pos.x - 4.6, 17.0) if how != "stands" else t.h.pos
			var from := m.pos
			var was := m.state
			var arm := m.armoured()
			t.main.drinks.works[0].slammed(Rect2(), 45.0, false, 0)
			t.step(1)
			var then := m.state
			var held := m.held
			t.step(14)
			var way := from.x - m.pos.x
			var comes: bool = not (kind in NOT or was in SURE.get(kind, []))
			t.truth("%s, %s (%s): %s" % [kind, how, was, "he comes %.1f cells nearer, up to %.1f from her" % [way, m.pos.x - t.h.pos.x] if comes else "he goes on with it"],
				((t.main.drinks.nod("onme") > 0.0) == comes) and (not comes or (held > 0 and absf(way - _far(kind, m)) < 0.35)))
			if comes and how != "stands" and not arm:
				t.truth("  he has forgotten his blow (%s)" % then, not m.winding_up() and not m.strikes())


## Whoever has come looks for his balance first: until then she can cut, and he cannot. And it never adds up, however often she comes down.
func _breath() -> void:
	t._with("katana")
	for kind: String in ["tech", "thug", "ronin", "riot"]:
		var first := _strikes(kind, 1, 120)
		t.truth("%s: fetched, his next blow begins %d ticks after hers and not before the 36th" % [kind, first[0]], first[0] >= 36 and first[0] < 90)
		var often := _strikes(kind, 30, 1800)
		var alone := _strikes(kind, 30, 1800, "")
		t.truth("  she comes down twice a second, half a minute long, and he is put back each time: he begins %d blows, %d without the drink" % [often[1], alone[1]], often[1] >= 8)
	t.fresh(X)
	t.with_drinks("onme")
	var m: Mob = t.foe("tech", X + 4.6, 17.0)
	m.meek = true
	t.main.drinks.works[0].slammed(Rect2(), 45.0, false, 0)
	var sways := 0
	var most := 0.0
	for i in 60:
		t.step()
		sways += int(i > 12 and m.state == "flinch")
		most = maxf(most, absf(m.sway)) if i > 16 else 0.0
	t.truth("  one sees him sway for %d ticks (%.2f), then he stands" % [sways, most], sways > 18 and sways < 30 and most > 0.03 and absf(m.sway) < 0.03)


## She comes down every so many ticks, and he is five cells away each time. When he first begins a blow, and how many he begins.
func _strikes(kind: String, every: int, ticks: int, ids := "onme") -> Array:
	t.fresh(X)
	t.with_drinks(ids)
	t.main.rng.seed = 5
	t.main.met = {kind: true}
	var m: Mob = t.foe(kind, X + 4.6, 17.0)
	m.hp = 5000.0
	m.news = false
	var first := 999
	var n := 0
	var was := false
	for i in ticks:
		if i % every == 0 and (every > 1 or i == 0):
			if ids and i % 90 == 0:
				m.pos.x = X + 4.6
			if ids:
				t.main.drinks.works[0].slammed(Rect2(), 45.0, false, 0)
		m.threat = 9.0
		t.h.safe = 9
		t.h.pos = Vector2(X, 17.0)
		t.h.vel = Vector2.ZERO
		t.step()
		var now := m.winding_up()
		if now and not was:
			n += 1
			first = mini(first, i + 1)
		was = now
	t.h.safe = 0
	return [first, n]


## How far he comes from 4.6 cells away.
func _far(kind: String, m: Mob) -> float:
	var all: float = 4.6 - t.h.half - 0.35 - m.half
	return all * (1.0 if kind in ALL else 0.5 if kind in HALF else 0.25)


## Edges, walls, lifts, stairs, and who has been here just now.
func _places() -> void:
	var level: Level = t.main.level
	var comes := func(what: String, m: Mob, want: bool) -> void:
		var from := m.pos
		t.main.drinks.works[0].slammed(Rect2(), 45.0, false, 0)
		var stood := true
		for i in 14:
			t.step()
			stood = stood and m.grounded
		var way := absf(m.pos.x - from.x)
		t.truth("%s: %.1f cells" % [what, way], stood and (way > 0.6) == want)
	t._with("katana")
	t.fresh(X)
	t.with_drinks("onme")
	comes.call("somebody more than six cells away", t.foe("tech", X + 6.2, 17.0), false)
	var again: Mob = t.foe("tech", X - 5.0, 17.0)
	comes.call("somebody nearer than that", again, true)
	again.pos.x = X - 5.0
	comes.call("  a moment later the same one", again, false)
	t.step(70)
	again.pos.x = X - 5.0
	comes.call("  and 90 ticks after the first time", again, true)
	t.fresh(X)
	t.with_drinks("onme")
	for y in [16, 15, 14]:
		level.stands[Vector2i(16, y)] = true
	comes.call("somebody behind a wall", t.foe("tech", X + 5.0, 17.0), false)
	for y in [16, 15, 14]:
		level.stands.erase(Vector2i(16, y))
	level.stands[Vector2i(16, 16)] = true
	comes.call("somebody behind a step one cell high", t.foe("tech", X + 5.0, 17.0), false)
	level.stands.erase(Vector2i(16, 16))
	for x in [5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]:
		level.stands[Vector2i(x, 10)] = true
	t.fresh(11.0, 10.0)
	t.with_drinks("onme")
	comes.call("somebody on the far side of a gap", t.foe("tech", 15.4, 10.0), false)
	comes.call("somebody on this side of it", t.foe("tech", 6.8, 10.0), true)
	for x in [5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]:
		level.stands.erase(Vector2i(x, 10))
	t.fresh(X)
	t.with_drinks("onme")
	var lift := Lift.new(17, 19, 8.0, 17.0)
	t.main.lifts.append(lift)
	comes.call("somebody on a lift, and she is not", t.foe("tech", 18.5, 17.0), false)
	comes.call("somebody beyond a lift", t.foe("tech", X + 5.9, 17.0), false)
	t.main.lifts.erase(lift)
	t.fresh(36.0)
	t.with_drinks("onme")
	comes.call("somebody on the stairs, and she stands at their foot", t.foe("tech", 41.0, level.floor_below(41.0, 14.0)), true)
	t.fresh(X)
	t.with_drinks("onme")
	var guard: Mob = t.foe("runner", X + 5.6, 17.0)
	guard.bounds = Vector2(X + 4.6, X + 20.0)
	comes.call("one who guards a room does not leave it", guard, false)
	all_over(500)


## She comes down anywhere, and somebody stands anywhere near: nobody loses the floor under his feet, and nobody ends in a wall.
func all_over(n: int) -> void:
	var level: Level = t.main.level
	var deep := float(level.rooms[0].h)
	var spots: Array[Vector2] = []
	for x in range(1, level.w - 1):
		var y := 0.5
		while y < deep:
			var f := level.floor_below(x + 0.5, y)
			if f >= deep:
				break
			if not level.inside(Vector2(x + 0.5, f - 0.3)) and not level.inside(Vector2(x + 0.5, f - 1.7)):
				spots.append(Vector2(x + 0.5, f))
			y = f + 1.2
	var dice := RandomNumberGenerator.new()
	dice.seed = 11
	var came := 0
	var bad := []
	for i in n:
		var a := spots[dice.randi() % spots.size()]
		var near := spots.filter(func(q: Vector2) -> bool: return absf(q.x - a.x) < 6.0 and absf(q.x - a.x) > 1.5 and absf(q.y - a.y) < 2.2)
		if near.is_empty():
			continue
		var b: Vector2 = near[dice.randi() % near.size()]
		var kind: String = (ALL + HALF)[dice.randi() % (ALL.size() + HALF.size())]
		t.fresh(a.x, a.y)
		var m: Mob = t.foe(kind, b.x, b.y)
		m.meek = true
		t.step(3)
		if not is_instance_valid(m) or not m.grounded or absf(m.pos.y - b.y) > 0.6 or _in_wall(m):
			continue
		var from := m.pos
		t.main.drinks.works[0].slammed(Rect2(), 45.0, false, 0)
		var stood := true
		for k in 13:
			t.step()
			stood = stood and m.grounded
		if m.held > 0 or absf(m.pos.x - from.x) > 0.5:
			came += 1
		var l := level.floor_below(m.pos.x, m.pos.y - 0.4)
		if not stood or absf(l - m.pos.y) > 0.3 or _in_wall(m):
			bad.append([kind, a, from, m.pos, stood])
	t.truth("from everywhere, %d of %d come: nobody goes over an edge or into a wall%s" % [came, n, "" if bad.is_empty() else " " + str(bad.slice(0, 5))], came > n / 5 and bad.is_empty())


func _in_wall(m: Mob) -> bool:
	return m.level.inside(m.pos + Vector2(m.half - 0.05, -1.0)) or m.level.inside(m.pos + Vector2(0.05 - m.half, -1.0))
