extends RefCounted
## Corkscrew: her shots bend towards the last one she has cut.

var t: Node
var h: Hero


func run(t_: Node) -> void:
	t = t_
	h = t.h
	_mark()
	_smg()
	_walls()
	_laser()
	_double()


func _with(gun: String, drink := "corkscrew", x := 11.0) -> void:
	t.fresh(x)
	h.take_up("katana", true, false)
	h.take_up(gun, true)
	t.with_drinks(drink)
	h.gun.rested()
	h.dir = 1.0
	t.step(2)


func _drink() -> Drink:
	return t.main.drinks.of("corkscrew")


func _cut(m: Mob) -> void:
	t.main.drinks.hit(m, 10.0, h.sword)
	t.step()


## Everybody stands still for so many ticks. Returns what each of them has lost.
func _still(ticks: int, them: Array) -> Array:
	var at := them.map(func(m: Mob) -> Vector2: return m.pos)
	var had := them.map(func(m: Mob) -> float: return m.hp)
	for i in ticks:
		for k in them.size():
			them[k].pos = at[k]
			them[k].vel = Vector2.ZERO
			them[k].bump = Vector2.ZERO
			t._asleep(them[k])
		t.step()
	return range(them.size()).map(func(k: int) -> float: return had[k] - them[k].hp)


func _mark() -> void:
	_with("smg")
	h.draw_arm(h.sword)
	var a: Mob = t.dummy(12.4)
	var b: Mob = t.dummy(13.2)
	var d := _drink()
	t.truth("nobody is marked before she has cut him", d.who == null and not d.light.visible)
	t.pad.attack = true
	t.step(20)
	t.truth("a cut marks him, and of two at once the nearer one", d.who == a and d.light.visible)
	t.step(60)
	t.truth("  the light stays on him", d.light.position.distance_to(a.middle() * Art.CELL) < 1.0)
	_cut(b)
	t.truth("  the next cut takes it to the next one", d.who == b)
	t.main.drinks.hit(a, 10.0, h.gun)
	t.step()
	t.truth("  a shot does not", d.who == b)
	a.pos.x = 9.0
	b.hp = 1.0
	t.main.strike(b.box(), 60.0, 1.0, 0.0, {}, 0.0, false, false, h.sword)
	t.step(2)
	t.truth("  it goes out when he dies", d.who == null and not d.light.visible)
	_cut(a)
	t.main.drinks.dropped()
	t.truth("  and when she is put somewhere else", d.who == null and not d.light.visible)
	for sword: String in Arm.SWORDS:
		_with("smg")
		h.take_up(sword, true)
		h.draw_arm(h.sword)
		var m: Mob = t.dummy(12.6)
		t.pad.attack = true
		t.step()
		for i in 60:
			t._asleep(m)
			t.step()
		t.truth("  %s marks him too" % sword, m.hp < 10000.0 and _drink().who == m)


func _smg() -> void:
	for q: Array in [["behind her", 6.0, 17.0], ["up on the boards", 16.5, 13.0], ["right behind her", 9.6, 17.0], ["ahead of her", 17.0, 17.0]]:
		var hurts := []
		for drink: String in ["", "corkscrew"]:
			_with("smg", drink)
			var m: Mob = t.dummy(q[1], q[2])
			_cut(m)
			t.pad.shoot = true
			t.pad.shoot_held = false
			hurts.append(_still(60, [m])[0])
		t.truth("the red SMG, he is %s: %.0f without it, %.0f with it" % [q[0], hurts[0], hurts[1]], hurts[1] > 15.0 and (hurts[0] == 0.0 or q[1] == 17.0) and hurts[1] < 30.0)
	_with("smg")
	var far: Mob = t.dummy(24.2)
	far.pos.y = 13.0
	_cut(far)
	t.pad.shoot = true
	t.step()
	t.truth("  further than twelve cells away: straight on", h.gun.shots.rounds.is_empty() or h.gun.shots.rounds[0].bend == null)

	_with("smg")
	var runs: Mob = t.dummy(6.5)
	_cut(runs)
	t.pad.shoot = true
	var hp := runs.hp
	for i in 60:
		t._asleep(runs)
		runs.pos.x = 6.5 - 0.12 * minf(i, 20.0)
		t.step()
	t.truth("  he runs away from them: they go after him (%.0f)" % (hp - runs.hp), hp - runs.hp > 20.0)

	_with("smg")
	var near: Mob = t.dummy(13.0)
	var up: Mob = t.dummy(16.5, 13.0)
	_cut(up)
	t.pad.shoot = true
	var got := _still(50, [near, up])
	t.truth("  who stands in its way before it has turned gets it (%.0f, %.0f)" % got, got[0] > 0.0)


## Boxes of ground all over the place, she and he anywhere: no shot is ever in the ground, and most of them arrive.
func _walls() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var bad := 0
	var bent := 0
	var came := 0
	_with("smg")
	var levels := [h.level, t.main.hers]
	var stood := [h.level.stands, t.main.hers.stands]          # they get their own back: it is one and the same for more than these two
	for i in 300:
		var ground := {}
		for k in 7:
			var c := Vector2i(rng.randi_range(4, 24), rng.randi_range(6, 16))
			for x in rng.randi_range(1, 4):
				for y in rng.randi_range(1, 3):
					ground[c + Vector2i(x, y)] = true
		for l: Level in levels:
			l.stands = ground
		var from := Vector2(rng.randf_range(5.0, 24.0), rng.randf_range(6.0, 16.0))
		var to := Vector2(rng.randf_range(5.0, 24.0), rng.randf_range(6.0, 16.0))
		if h.level.inside(from) or h.level.inside(to):
			continue
		var b := Bend.find(t.main, from, Vector2(1.0 if i % 2 else -1.0, 0.0), to, [2.6, 1.9, 1.3])
		if b == null:
			continue
		bent += 1
		for k in 90:
			var was: Vector2 = b.pts[-1]
			b.grow()
			if t.main.hers.inside(b.pts[-1]) or t.main.hers.inside((was + b.pts[-1]) * 0.5):
				bad += 1
				break
			if b.there:
				came += 1
				break
	for k in 2:
		levels[k].stands = stood[k]
	t.truth("%d ways between walls: none of them in the ground, and all of them arrive" % bent, bent > 60 and bad == 0 and came == bent)

	_with("smg")
	var m: Mob = t.dummy(6.0)
	_cut(m)
	var wall := {}
	for y in range(4, 17):
		wall[Vector2i(8, y)] = true
	for l: Level in levels:
		l.stands = wall
	t.pad.shoot = true
	var got: float = _still(50, [m])[0]
	for k in 2:
		levels[k].stands = stood[k]
	t.truth("he is behind a wall: nothing gets to him", got == 0.0)


## One tap with one lamp, so that it is 22 for each of them.
func _beam(them: Array, lamps := 1.02) -> Array:
	h.gun.fill = lamps
	t.pad.shoot = true
	t.pad.shoot_held = true
	t.step(8)
	t.pad.shoot_held = false
	return _still(60, them)


func _laser() -> void:
	for q: Array in [["behind her", 6.0, 17.0], ["up on the boards", 16.5, 13.0]]:
		_with("laser")
		var m: Mob = t.dummy(q[1], q[2])
		_cut(m)
		t.check("the laser cannon, he is %s" % q[0], _beam([m])[0], 24.0, 4.0, "damage")
	_with("laser", "")
	var alone: Mob = t.dummy(6.0)
	t.truth("  without the drink nothing", _beam([alone])[0] == 0.0)

	_with("laser")
	var first: Mob = t.dummy(14.0)
	var next: Mob = t.dummy(17.5)
	var up: Mob = t.dummy(16.5, 13.0)
	_cut(up)
	var got := _beam([first, next, up])
	t.truth("  it turns after the first one it meets: %.0f, %.0f, %.0f" % got, got[0] > 18.0 and got[1] == 0.0 and got[2] > 18.0)

	_with("laser")
	var all: Array = [t.dummy(12.9), t.dummy(6.0), t.dummy(7.0), t.dummy(8.0), t.dummy(9.4)]
	_cut(all[1])
	var each := _beam(all, 3.02)
	t.truth("  nobody has it twice, however it goes round them (%s)" % str(each.map(func(x: float) -> int: return int(x))), each.max() < 98.0 and each[1] > 70.0)

	_with("laser")
	var straight: Mob = t.dummy(16.0)
	_cut(straight)
	_beam([straight])
	t.truth("  he stands right ahead: a straight one", h.gun.beam.path.is_empty() and straight.hp < 9985.0)


func _double() -> void:
	for q: Array in [["behind her", 7.0, 17.0, 50.0], ["up on the boards", 14.5, 13.0, 50.0], ["too far away", 20.5, 13.0, 0.0]]:
		_with("double")
		var m: Mob = t.dummy(q[1], q[2])
		_cut(m)
		t.pad.shoot = true
		t.check("the double-barrel, he is %s" % q[0], _still(60, [m])[0], q[3], 5.0, "damage")
	_with("double")
	var near: Mob = t.dummy(12.7)
	var up: Mob = t.dummy(14.5, 13.0)
	_cut(up)
	t.pad.shoot = true
	var got := _still(60, [near, up])
	t.truth("  the blast for the one, the streak for the other (%.0f, %.0f)" % got, got[0] > 90.0 and absf(got[1] - 50.0) < 5.0)
	var alone := []
	for drink: String in ["", "corkscrew"]:
		_with("double", drink)
		var m: Mob = t.dummy(12.7)
		_cut(m)
		t.pad.shoot = true
		alone.append(_still(60, [m])[0])
	t.check("  he has had the blast himself: no streak on top", alone[1], alone[0], 20.0, "damage")
