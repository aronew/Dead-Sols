extends "res://tests/arms.gd"
## Nagi's drinks (docs/drinks.md): what stands on her tray over thousands of runs, what a blow gives back, whether a drink is told of every moment and asked every question,
## and then what each of them does, from a file of its own (tests/drinks/ID.gd).
##   godot --headless --path game --fixed-fps 60 res://tests/drinks.tscn
##   ... -- --part=pinwheel,hops          only these: table, mend, moments, questions, ride, or a drink
##   ... -- --part=pairs --share=1/3      any two of them together, with random hands (tests/drinks/pairs.gd). Only when it is asked for: it takes minutes
## A file of its own has one function, run(t: Node). t is this scene, with everything it has: t.fresh(), t.foe(), t.step(), t.check(), t.truth(), t.with_drinks("hops").

const OWN := ["table", "mend", "moments", "questions"]
const LAST := ["ride"]                   ## after it she is in the train, and there is no floor here any more
const ASKED := ["pairs"]
const RUNS := 3000


## A drink that writes down everything it is told, and answers what it is asked to answer.
class Probe extends Drink:
	var said: Array = []                 ## [which moment, what came with it ...]
	var life := []                       ## the ticks the three of every tick came in, one after the other
	var answers := {}

	func many(what: String) -> int:
		return said.filter(func(q: Array) -> bool: return q[0] == what).size()

	func one(what: String) -> Array:
		for q: Array in said:
			if q[0] == what:
				return q
		return []

	func order() -> Array:
		return said.map(func(q: Array) -> String: return q[0])

	func dropped() -> void: said.append(["dropped"])
	func over() -> void: said.append(["over"])
	func before() -> void: life.append("before")
	func tick() -> void: life.append("tick")
	func world() -> void: life.append("world")
	func jumped(second: bool) -> void: said.append(["jumped", second])
	func lands() -> void: said.append(["lands", hero.air_jumps])
	func enters(room: int) -> void: said.append(["enters", room])
	func will_roll() -> void: said.append(["will_roll", hero.state, hero.swing, hero.st, hero.dir])
	func rolled() -> void: said.append(["rolled", hero.state, hero.dir])
	func rolling() -> bool:
		said.append(["rolling", hero.st])
		return answers.get("rolling", false)
	func meets_wall() -> bool:
		said.append(["meets_wall", hero.wall, hero.st])
		return answers.get("meets_wall", false)
	func roll_over() -> void: said.append(["roll_over", hero.st])
	func swings(n: String) -> void: said.append(["swings", n])
	func blow(area: Rect2, power: float, angle: float, big: bool, crit: bool, met: int) -> void: said.append(["blow", area, power, angle, big, crit, met])
	func bites(area: Rect2, power: float, met: int) -> void: said.append(["bites", area, power, met])
	func slammed(area: Rect2, power: float, crit: bool, met: int) -> void: said.append(["slammed", area, power, crit, met])
	func shoots(gun: Arm) -> void: said.append(["shoots", gun.name])
	func hit(m: Mob, power: float, by: Arm) -> void: said.append(["hit", m, power, by.is_gun, hero.grounded])
	func stopped(m: Mob) -> void: said.append(["stopped", m])
	func opened(m: Mob, power: float, _by: Arm) -> void: said.append(["opened", m, power])
	func killed(m: Mob) -> void: said.append(["killed", m])
	func hurt(power: float, from: float) -> void: said.append(["hurt", power, from, hero.state])
	func slipped(by: Mob, area: Rect2, what: Shot, first: bool) -> void: said.append(["slipped", by, area, what, first])
	func spared() -> void: said.append(["spared"])
	func slips(t: int) -> int: return answers.get("slips", t)
	func hit_box(r: Rect2) -> Rect2: return r.merge(answers.get("hit_box", r))
	func dives(yes: bool) -> bool: return answers.get("dives", yes)
	func passes(yes: bool) -> bool: return answers.get("passes", yes)
	func keeps(yes: bool) -> bool: return answers.get("keeps", yes)
	func breaks_off(yes: bool) -> bool: return answers.get("breaks_off", yes)
	func pace(much: float) -> float: return maxf(much, answers.get("pace", 0.0))
	func waits(t: int, s: Dictionary) -> int:
		var from: int = s.get("hit", 0)
		return from + (t - from) / 2 if answers.has("waits") else t
	func every(n: int) -> int: return answers.get("every", n)
	func opens(n: String, _out: bool) -> String: return answers.get("opens", n)
	func floats(n: int) -> int: return answers.get("floats", n)
	func lifts(much: float) -> float: return answers.get("lifts", much)
	func weighs(power: float, _m: Mob) -> float: return power * answers.get("weighs", 1.0)
	func bends(by: Arm, from: Vector2, way: Vector2, _far: float) -> Bend:
		if answers.has("bends"):
			said.append(["bends", by.name])
		return Bend.find(game, from, way, answers.bends, [2.6, 1.3]) if answers.has("bends") else null


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["station"]
	main.only = PackedStringArray(["none"])
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	var parts := PackedStringArray(OWN + Drinks.LIST.keys() + LAST)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--part="):
			parts = a.get_slice("=", 1).split(",")
	for p in parts:
		await get_tree().process_frame                          # what the last one has put away goes now: all of it at once at the end takes many minutes
		if p in ASKED:
			print("\n-- %s" % p)
			await (load("res://tests/drinks/%s.gd" % p) as GDScript).new().run(self)
		elif p in OWN + LAST:
			print("\n-- %s" % p)
			call("_" + p)
		elif Drinks.LIST.has(p) and ResourceLoader.exists("res://tests/drinks/%s.gd" % p):
			print("\n-- %s: %s" % [Drinks.about(p).name, Drinks.about(p).rule])
			(load("res://tests/drinks/%s.gd" % p) as GDScript).new().run(self)
			_with("katana")
			h.take_up("smg", true, false)
			with_drinks("")
		elif not Drinks.LIST.has(p) or parts.size() < 5:
			truth("there is something to check for %s" % p, false)
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## She has drunk these and nothing else: "hops,pinwheel". "": none. What she carries and where she stands stays as it is.
func with_drinks(ids: String) -> void:
	main.drinks.gone()
	for id in Drinks.known(ids):
		main.drinks.take(id)


func probe(answers := {}) -> Probe:
	with_drinks("")
	var p := Probe.new()
	p.id = "probe"
	p.game = main
	p.hero = h
	p.answers = answers
	main.drinks.works.append(p)
	return p


# ------------------------------------------------------------------ the list, and what stands on the tray
func _table() -> void:
	var all: Array = Drinks.LIST.keys()
	var of := func(what: Callable) -> int: return all.filter(func(id: String) -> bool: return what.call(Drinks.LIST[id])).size()
	truth("fifteen of them, five of each mood", all.size() == 15 and Drinks.MOODS.all(func(m: String) -> bool: return of.call(func(q: Dictionary) -> bool: return q.mood == m) == 5))
	truth("nine from the start, three of each mood", Drinks.MOODS.all(func(m: String) -> bool: return of.call(func(q: Dictionary) -> bool: return q.mood == m and not q.later) == 3))
	truth("five need a gun", of.call(func(q: Dictionary) -> bool: return q.gun) == 5)
	truth("each has its rule and Nagi's words in full sentences", all.all(func(id: String) -> bool: return Drinks.LIST[id].rule.ends_with(".") and Drinks.LIST[id].says.ends_with(".")))
	var gun := h.gun
	for q: Array in [[false, true], [true, true], [false, false], [true, false]]:
		h.gun = gun if q[1] else null
		_runs(q[0], q[1])
	h.gun = gun
	_told()
	main.run.riding = false


## Thousands of runs, each with six rides. At every tray she takes one of them or none.
func _runs(later: bool, armed: bool) -> void:
	var d := Drinks.new()
	d.game = main
	d.all = later
	var bad := {}
	var note := func(what: String, yes: bool) -> void:
		if not yes:
			bad[what] = bad.get(what, 0) + 1
	var seen := {}
	var rows: Array = []                 # what the first ride of every run has shown
	var fell := RandomNumberGenerator.new()      # what she does
	fell.seed = 4
	seed(77)
	main.rng.seed = 5
	var was := [main.run.rng.state, main.rng.state]
	for i in RUNS:
		d.begins()
		note.call("a run begins with nothing in her", d.had.is_empty() and d.ride == 0)
		var stood := {}
		for ride in range(1, 7):
			main.run.riding = true
			d.boards()
			var tray := d.serves().duplicate()
			note.call("the same as long as the ride lasts", d.serves() == tray)
			if ride > Drinks.RIDES:
				note.call("from the fourth ride on there is no tray", tray.is_empty())
				continue
			note.call("three glasses", tray.size() == 3)
			for id: String in tray:
				var a := Drinks.about(id)
				seen[id] = seen.get(id, 0) + 1
				note.call("no two the same", tray.count(id) == 1)
				note.call("nothing she has drunk", not d.has(id))
				note.call("nothing that needs a gun she has not got", armed or not a.gun)
				note.call("nothing that only comes later", later or not a.later)
				note.call("never one of a pair when the other one has been served in this run", not (Drinks.never_with(id) in stood) and not (Drinks.never_with(id) in tray))
			if ride == 1:
				rows.append(tray)
				note.call("the first ride: one of each mood, in their order", tray.map(func(id: String) -> String: return Drinks.about(id).mood) == Drinks.MOODS)
			else:
				var could: Array = Drinks.LIST.keys().filter(func(id: String) -> bool:
					var a := Drinks.about(id)
					return not stood.has(id) and (armed or not a.gun) and (later or not a.later) and not stood.has(Drinks.never_with(id)))
				var again := tray.filter(func(id: String) -> bool: return stood.has(id))
				note.call("one she has left comes back only when there is nothing new", again.is_empty() or could.filter(func(id: String) -> bool: return not id in tray and not Drinks.never_with(id) in tray).is_empty())
			for id: String in tray:
				stood[id] = true
			var k := fell.randi_range(0, 3)
			if k < 3:
				var id: String = tray[k]
				note.call("she may take one", d.may_take(id) and d.take(id) and d.taken == id and d.has(id))
				note.call("but only one, and none twice", not tray.any(func(o: String) -> bool: return d.may_take(o)) and not d.take(id))
				note.call("and the tray stays as it was", d.serves() == tray)
			main.run.riding = false
			note.call("no tray where there is no train", d.serves().is_empty())
	truth("%d runs%s%s: every tray as it should be" % [RUNS, ", all fifteen" if later else "", "" if armed else ", without a gun"] + ("" if bad.is_empty() else " " + str(bad)), bad.is_empty())
	var least: int = seen.values().min()
	truth("  each that suits her comes up: %d of them, the rarest %d times, the most common %d times" % [seen.size(), least, seen.values().max()],
		seen.size() == (15 if later else 9) - (0 if armed else (5 if later else 2)) and least > RUNS / 4)
	truth("  the dice of the run, of the fights and of chance itself have not moved", was == [main.run.rng.state, main.rng.state] and randi() == _next_after(77))
	if armed:
		var n := 5 if later else 3
		var short := 0
		for i in range(0, rows.size() - n + 1, n):
			var all := {}
			for r: Array in rows.slice(i, i + n):
				for id: String in r:
					all[id] = true
			short += int(all.size() != n * 3)
		truth("  %d first rides in a row show all %d of them, always" % [n, n * 3], short == 0)
	var a := _first_rides(later, 31)
	truth("  the same number of a run deals the same, another one something else", a == _first_rides(later, 31) and a != _first_rides(later, 32))


func _next_after(n: int) -> int:
	seed(n)
	return randi()


## What the first four runs of a game show, if the run has this number.
func _first_rides(later: bool, number: int) -> Array:
	var d := Drinks.new()
	d.game = main
	d.all = later
	var was: int = main.seed_
	main.seed_ = number
	main.run.riding = true
	var out := []
	for i in 4:
		d.begins()
		for ride in 3:
			d.boards()
			out.append(d.serves().duplicate())
	main.seed_ = was
	main.run.riding = false
	return out


func _told() -> void:
	var d := Drinks.new()
	d.game = main
	d.first = Drinks.known("pinwheel,nonsense,hops")
	for q in "pinwheel,chaser,double/swap".split("/"):
		d.told.append(Drinks.known(q))
	main.run.riding = true
	for i in 2:
		d.begins()
		truth("--drinks: she has them from the start of every run, and what there is not is left out", d.had == (["pinwheel", "hops"] as Array[String]) and d.taken == "")
		d.boards()
		truth("--serve: the first tray is exactly this", d.serves() == (["pinwheel", "chaser", "double"] as Array[String]) and not d.may_take("pinwheel") and d.may_take("chaser"))
		d.boards()
		truth("  the next one that behind the /", d.serves() == (["swap"] as Array[String]))
		d.boards()
		truth("  and after that Nagi says it herself", d.serves().size() == 3 and not "swap" in d.serves())
	main.run.riding = false


# ------------------------------------------------------------------ what a blow gives back to her
## Everybody of a row stands on the same spot. What she gets back from what do does.
func _back(many: int, life: float, weapon: String, plus: int, what: Callable, ticks := 1) -> float:
	_with(weapon)
	(h.gun if h.arm.is_gun else h.sword).plus = plus
	var them: Array[Mob] = []
	for i in many:
		var m := dummy(15.6)
		m.hp = life
		_asleep(m)
		them.append(m)
	step(1)
	h.hp = 1.0
	h.rally = 100.0
	main.rng.seed = 5
	what.call(them)
	for i in ticks:
		h.rally = 100.0
		for m in them:
			if is_instance_valid(m) and m.alive():
				_asleep(m)
		step()
	return h.hp - 1.0


func _mend() -> void:
	var most := Hero.RALLY_MOST
	check("no blow gives more than", most, 15.0, 0.0, "life")
	var area := Rect2(13.0, 14.0, 6.0, 4.0)
	var strike := func(_them: Array) -> void: main.strike(area, 60.0, 1.0, 0.0, {}, 0.0, false, false, h.sword)
	var ways := {                        # [with what, how, ticks, by one of them who has life enough]
		"a blow": ["katana", strike, 1, 7.2],
		"a beam": ["laser", func(_them: Array) -> void: main.pierce(Vector2(13, 16), Vector2(18, 16), 0.3, 60.0, 0.0, {}, false, false, h.gun), 1, 7.2],
		"a bite of the saw": ["motor", func(_them: Array) -> void: main.saw(area, 60.0, 1.0, 1.0, h.sword), 1, 7.2],
		"a load of shot": ["double", func(_them: Array) -> void: pad.shoot = true, 12, -1.0],
		"a cut that goes straight": ["katana", func(them: Array) -> void: h._cut_through(them[0]), 160, 11.4],
		"the click of the long katana": ["long", func(them: Array) -> void:
			for m: Mob in them:
				for k in 3:
					m.marked(0.0, 190)
			(h.sword as Arm).call("_click", true), 160, 10.08],
	}
	for n: String in ways:
		var w: Array = ways[n]
		var alone := _back(1, 10000.0, w[0], 0, w[1], w[2])
		if w[3] > 0.0:
			check("%s through somebody with life enough: 12 percent of its strength" % n, alone, w[3], w[3] * 0.081, "life")
		for plus in [1, 2]:
			check("  with %s the same" % "+".repeat(plus), _back(1, 10000.0, w[0], plus, w[1], w[2]), alone, 0.0001, "life")
		for plus in 3:
			check("  he has only 5 left%s: 12 percent of these" % ["", ", with +", ", with ++"][plus], _back(1, 5.0, w[0], plus, w[1], w[2]), 0.6, 0.0001, "life")
		check("  six at once: no more than for one blow", _back(6, 10000.0, w[0], 2, w[1], w[2]), most, 0.0001, "life")
		check("  six at once with 5 left each", _back(6, 5.0, w[0], 0, w[1], w[2]), 3.6, 0.0001, "life")
	var shot := func(them: Array) -> void: main.shot(Vector2(13, 16), Vector2(18, 16), 9.0, 0.0, false, h.gun)
	check("one shot of the SMG", _back(1, 10000.0, "smg", 0, shot), 1.08, 1.08 * 0.081, "life")
	check("  he has only 5 left, with ++", _back(1, 5.0, "smg", 2, shot), 0.6, 0.0001, "life")
	var trip := func(them: Array) -> void: (them[0] as Mob).trip(1.0)
	check("the knees that take his feet away", _back(1, 10000.0, "katana", 0, trip), 1.2, 0.0001, "life")
	check("  he has only 5 left", _back(1, 5.0, "katana", 0, trip), 0.6, 0.0001, "life")
	check("two blows, two shares", _back(1, 10000.0, "katana", 0, func(them: Array) -> void: strike.call(them); strike.call(them)), 14.4, 14.4 * 0.081, "life")
	_with("twin")
	var d := dummy(15.6)
	h.hp = 1.0
	h.rally = 100.0
	h.sword.struck(d, 1.0)
	for i in 60:
		h.rally = 100.0
		_asleep(d)
		step()
	truth("what only bleeds gives nothing back", h.hp == 1.0 and d.hp < 10000.0)


# ------------------------------------------------------------------ is a drink told of everything, in its moment?
func _moments() -> void:
	_with("katana")
	var p := probe()
	step(3)
	truth("every tick: before her step, after it, and at the end of the world", p.life == ["before", "tick", "world", "before", "tick", "world", "before", "tick", "world"])

	pad.jump = true
	step(12)
	pad.jump = true
	step(80)
	truth("a jump, a second one in the air, a landing", p.said == [["jumped", false], ["jumped", true], ["lands", 1]])
	p.said.clear()
	pad.jump = true
	pad.jump_held = true
	step(8)
	pad.jump_held = false
	h.stand_at(h.pos)
	step(3)
	truth("put somewhere else in the air: everything is dropped, and that is no landing", p.said == [["jumped", false], ["dropped"]])

	p.said.clear()
	pad.x = 1.0
	pad.dodge = true
	step(1)
	pad.x = 0.0
	step(40)
	truth("a roll begins, goes on for %d ticks and is over" % p.many("rolling"), p.order().slice(0, 3) == ["will_roll", "rolled", "rolling"] and p.many("rolling") == Hero.DODGE_TICKS and p.order()[-1] == "roll_over" and p.one("roll_over")[1] == Hero.DODGE_TICKS)
	truth("  before it she is still doing what she did", p.one("will_roll")[1] == Hero.S.MOVE and p.one("rolled")[1] == Hero.S.DODGE)
	_with("katana")
	p = probe()
	pad.attack = true
	step(4)
	pad.x = -1.0
	pad.dodge = true
	step(1)
	pad.x = 0.0
	truth("  also in the middle of a swing, looking the way she looked", p.one("will_roll") == ["will_roll", Hero.S.ATTACK, "atk1", 4, 1.0] and p.one("rolled")[2] == -1.0)
	step(9)
	pad.jump = true
	step(2)
	truth("  a jump out of it ends it", p.order().slice(-2) == ["roll_over", "jumped"])

	var edge := _wall_left()
	fresh(edge + 1.2)
	p = probe()
	pad.x = -1.0
	pad.dodge = true
	step(24)
	truth("a roll into a wall: it is told, on the side of the wall", p.many("meets_wall") > 3 and p.one("meets_wall")[1] == -1)
	fresh(edge + 1.2)
	p = probe({meets_wall = true})
	pad.x = -1.0
	pad.dodge = true
	step(40)
	truth("  and if a drink ends the roll there, nothing else ends it", h.state == Hero.S.DODGE and h.st > Hero.DODGE_TICKS + 4)
	pad.x = 0.0
	fresh()

	for n: String in SIX:
		_with(n)
		p = probe()
		var d := dummy(15.6)
		_asleep(d)
		pad.attack = true
		for i in 24:
			_asleep(d)
			step()
		var first: String = h.sword.chain[0]
		var hits := p.said.filter(func(q: Array) -> bool: return q[0] == "hit")
		if n == "motor":
			truth("motor: the swing, its bites, and whom they go through", p.order()[0] == "swings" and p.many("bites") >= 3 and p.one("bites")[3] == 1 and hits.size() == p.many("bites") and hits[0][2] == 8.0)
			continue
		var blows: Array = h.sword.blows(h.sword.swings[first])
		truth("%s: the swing, then its %d blows, and for each whom it goes through" % [n, blows.size()], p.said[0] == ["swings", first] and p.many("blow") == blows.size() and hits.size() == blows.size()
			and hits[0][1] == d and hits[0][2] == h.sword.swings[first].power and not hits[0][3] and hits[0][4])
		truth("  where it lands, how strong and how many", (p.one("blow")[1] as Rect2).intersects(d.box()) and p.one("blow")[2] == h.sword.swings[first].power and p.one("blow")[6] == 1)
	_with("katana")
	p = probe()
	pad.attack = true
	step(12)
	truth("a blow into thin air is told as well", p.many("blow") == 1 and p.one("blow")[6] == 0 and p.many("hit") == 0)
	_with("katana")
	p = probe()
	var riot := foe("riot", 15.2, 17.0)
	riot.dir = -1.0
	riot.cooldown = 999
	pad.attack = true
	step(16)
	truth("a blow against a shield: it is told that he has stopped it, and no hit", p.many("blow") == 1 and p.said.has(["stopped", riot]) and p.many("hit") == 0)

	for n: String in ["smg", "double", "laser"]:
		_with(n)
		p = probe()
		var d := dummy(16.0)
		pad.shoot = true
		pad.shoot_held = n == "laser"
		for i in 40:
			_asleep(d)
			if i == 20:
				pad.shoot_held = false
			step()
		truth("%s: a shot leaves it, and then it hits: %d and %d" % [n, p.many("shoots"), p.many("hit")], p.order().slice(0, 2) == ["shoots", "hit"] and p.one("hit")[3] and p.many("shoots") == (3 if n == "smg" else 1) and p.many("hit") == p.many("shoots"))

	_with("katana")
	p = probe()
	var d := dummy(14.6)
	_asleep(d)
	pad.jump = true
	pad.jump_held = true
	step(16)
	pad.jump_held = false
	pad.y = 1.0
	pad.attack = true
	step(30)
	pad.y = 0.0
	truth("down with it: it begins, it hits, and where", p.many("slammed") == 1 and ["swings", "slam"] in p.said and p.one("slammed")[4] == 1 and (p.one("slammed")[1] as Rect2).intersects(d.box()) and p.order().find("hit") < p.order().find("slammed"))
	truth("  in the air she had hit nobody", p.said.all(func(q: Array) -> bool: return q[0] != "hit" or q[4]))

	_with("katana")
	p = probe()
	d = dummy(16.0)
	_asleep(d)
	h.edge = 60
	pad.attack = true
	step(60)
	truth("straight through him: it begins, and opens later", ["swings", "cut"] in p.said and p.one("opened") == ["opened", d, Hero.CUT_POWER])
	_with("long")
	p = probe()
	d = dummy(15.6)
	pad.attack = true
	for i in 60:
		_asleep(d)
		step()
	truth("the click of the long katana", p.many("opened") == 1 and p.one("opened")[2] == 20.0)

	_with("katana")
	p = probe()
	d = dummy(15.0)
	d.hp = 5.0
	main.strike(d.box(), 30.0, 1.0, 0.0, {}, 0.0, false, false, h.sword)
	truth("somebody dies, and the blow that did it is told after that", p.order() == ["killed", "hit"])
	p.said.clear()
	h.hurt(12.0, -1.0, h.pos)
	truth("she is hit", p.said == [["hurt", 12.0, -1.0, Hero.S.MOVE]] and h.hp == 88.0)

	_slips()
	_own()
	_guard()

	fresh()
	p = probe()
	main._enter(main.here)
	truth("another room is told, and drops nothing", p.said == [["enters", main.here]])
	p.said.clear()
	h.hp = 1.0
	h.hurt(50.0, 1.0, h.pos)
	truth("she dies: everything unfinished is dropped", p.order() == ["hurt", "dropped"])
	main.frozen = 0
	p.life.clear()
	step(3)
	truth("  and nothing goes on but the world", p.life == ["world", "world", "world"])
	main.drinks.had.append("hops")
	main.ending = 0
	main.start(true)
	truth("on into the next district: she keeps them, and what was unfinished there is dropped", main.drinks.has("hops") and p in main.drinks.works and p.order()[-1] == "dropped")
	main.start()
	truth("a new run: nothing is left of them", main.drinks.had.is_empty() and main.drinks.works.is_empty() and p.order()[-1] == "over")
	step(3)


## The column of the wall at the left end of the room.
func _wall_left() -> float:
	var x := 14.0
	while x > 0.0 and not main.level.solid(floori(x), 16) and not main.level.solid(floori(x), 15):
		x -= 1.0
	return floorf(x) + 1.0


## Everything that can pass through her roll.
func _slips() -> void:
	fresh()
	var p := probe()
	var m := foe("thug", 15.4, 17.0)
	_asleep(m)
	pad.dodge = true
	step(1)
	var area := h.box().grow(0.4)
	(m as Walker).hit(10.0, area)
	truth("a blow through her roll: whose, and where it lands", p.one("slipped") == ["slipped", m, area, null, true] and h.edge == 75)
	(m as Walker)._lands(10.0)
	truth("  another one in the same roll: told too, but it is not the first, and it has no place of its own", p.said[-1] == ["slipped", m, Rect2(), null, false])
	p.said.clear()
	step(Hero.PERFECT + 1)
	p.said.clear()
	(m as Walker).hit(10.0, h.box())
	truth("  too late in the roll it is only a roll", p.many("slipped") == 0 and p.many("spared") == 1 and h.state == Hero.S.DODGE)
	fresh()
	p = probe()
	var a := foe("archer", 20.0, 17.0)
	_asleep(a)
	pad.dodge = true
	step(1)
	var s := Shot.new()
	s.game = main
	s.by = a
	s.kind = "arrow"
	s.damage = 13.0
	s.pos = h.pos + Vector2(0.2, -1.0)
	s.last = s.pos
	s.vel = Vector2(-0.3, 0.0)
	main.world.add_child(s)
	main.shots_in_air.append(s)
	step(1)
	truth("an arrow: the arrow itself comes with it", p.one("slipped").slice(0, 4) == ["slipped", a, Rect2(), s])
	h.safe = 0
	fresh()
	p = probe()
	h.safe = 9
	m = foe("thug", 15.4, 17.0)
	(m as Walker).hit(10.0, h.box())
	truth("only just hurt, a blow passes too: that is no move of hers", p.many("slipped") == 0 and h.hp == h.hp_max)


## A drink's own blow.
func _own() -> void:
	fresh()
	var p := probe()
	var d := dummy(15.0)
	h.hp = 50.0
	h.rally = 100.0
	h.edge = 40
	main.rng.seed = 5
	var n: int = main.drinks.strike(d.box(), 45.0, 1.0, 0.0, {}, 0.0, false, h.sword)
	var cost := 10000.0 - d.hp
	truth("a drink's own blow: it lands (%.1f), but no drink is told, no life comes back, and it takes nothing of a perfect roll" % cost, n == 1 and p.many("hit") == 0 and h.hp == 50.0 and h.edge == 40 and absf(cost - 45.0) < 45.0 * 0.081)
	main.drinks.strike(d.box(), 45.0, 1.0, 0.0, {}, 0.0, false, h.sword, true)
	truth("  unless it says that it gives life back", h.hp > 54.0)
	main.strike(d.box(), 45.0, 1.0, 0.0, {}, 0.0, false, false, h.sword)
	truth("  after it hers count again", p.many("hit") == 1)


## A few safe ticks from a drink.
func _guard() -> void:
	fresh()
	probe()
	main.drinks.guards(5)
	var safe := 0
	while h.invulnerable() and safe < 99:
		safe += 1
		step()
	check("safe for as long as a drink says", safe, 5.0, 0.0, "ticks")
	for n: String in ["katana", "smg", "double", "laser"]:
		_with(n)
		main.drinks.guards(500)
		pad.attack = n == "katana"
		pad.shoot = n != "katana"
		pad.shoot_held = n == "laser"
		step(3 if n == "katana" else 9)
		if n == "laser":
			truth("  the laser only fills up: nothing has been shot yet", h.invulnerable())
			pad.shoot_held = false
			step(20)
		truth("  %s: a blow or a shot ends it" % n, not h.invulnerable())
	fresh()
	main.drinks.guards(500)
	h.stand_at(h.pos)
	truth("  and so does whatever drops the rest", not h.invulnerable())


# ------------------------------------------------------------------ is a drink asked everything, and does the answer count?
## The ticks from one press to the next blow, with the button pressed again and again.
func _beat() -> int:
	var starts := []
	for i in 90:
		var was := [h.swing, h.st]
		pad.attack = true
		step()
		if h.state == Hero.S.ATTACK and (h.swing != was[0] or h.st < was[1]):
			starts.append(i)
		if starts.size() == 2:
			return starts[1] - starts[0]
	return -1


func _questions() -> void:
	_with("katana")
	probe()
	var plain := _beat()
	_with("katana")
	probe({waits = true})
	var quick := _beat()
	var a: Dictionary = h.sword.swings.atk1
	truth("how long she waits after a blow: %d ticks, not %d" % [quick, plain], plain == a.next and quick == a.hit + (int(a.next) - int(a.hit)) / 2)

	var walks := func(answers: Dictionary, down: bool) -> int:
		_with("giant")
		probe(answers)
		if down:
			pad.jump = true
			step(12)
			pad.y = 1.0
		pad.attack = true
		step(2)
		pad.y = 0.0
		for i in 200:
			if down and h.state == Hero.S.SLAM_LAND and h.st == 0:
				down = false
				main.frozen = 0
			pad.x = 0.0 if down else 1.0
			if h.state == Hero.S.MOVE:
				pad.x = 0.0
				return h.st if i < 1 else i
			step()
		return -1
	var go := [walks.call({}, false), walks.call({waits = true}, false), walks.call({}, true), walks.call({waits = true}, true)]
	truth("  how soon she can walk away from a blow: after %d ticks or %d, and from the ground she has struck: %d or %d" % go, go[1] > 0 and go[1] < go[0] and go[3] > 0 and go[3] < go[2])
	var again := func(answers: Dictionary) -> int:
		_with("katana")
		probe(answers)
		pad.jump = true
		step(12)
		pad.y = 1.0
		pad.attack = true
		step(2)
		pad.y = 0.0
		for i in 200:
			pad.attack = h.state == Hero.S.SLAM_LAND
			step()
			if h.state == Hero.S.ATTACK:
				return i
		return -1
	go = [again.call({}), again.call({waits = true})]
	truth("  and strike again after it: %d or %d" % go, go[1] > 0 and go[1] < go[0])

	var speed := func(answers: Dictionary) -> float:
		_with("katana", 5.0)
		probe(answers)
		pad.x = 1.0
		step(50)
		var x := h.pos.x
		step(12)
		pad.x = 0.0
		return (h.pos.x - x) * 5.0
	check("how fast she runs: as ever", speed.call({}), 9.86, 0.1, "cells/s")
	check("  with a drink that says so, as after two kills", speed.call({pace = 1.0}), 12.8, 0.3, "cells/s")
	check("  and how fast she slides", h.call("_pace") as float, 1.0 + Hero.FLOW_SPEED, 0.001, "times")

	var shots := func(answers: Dictionary) -> int:
		_with("smg")
		probe(answers)
		var before: int = h.gun.get("fired")
		pad.shoot = true
		pad.shoot_held = true
		step(60)
		pad.shoot_held = false
		return int(h.gun.get("fired")) - before
	var usual: int = shots.call({})
	var more: int = shots.call({every = 4})
	truth("how soon the next shot comes: %d in a second, not %d" % [more, usual], more >= usual + 2)
	var bites := func(answers: Dictionary) -> int:
		_with("motor")
		var p := probe(answers)
		pad.attack = true
		pad.attack_held = true
		step(90)
		pad.attack_held = false
		return p.many("bites")
	usual = bites.call({})
	more = bites.call({every = 4})
	truth("  and the next bite of the saw: %d, not %d" % [more, usual], more > usual)

	var hard := func(answers: Dictionary) -> float:
		_with("katana")
		probe(answers)
		var d := dummy(15.8)
		for i in 12:
			pad.attack = i == 0
			_asleep(d)
			step()
		return d.hp_max - d.hp
	check("how hard a blow hits this one", hard.call({weighs = 0.5}) / hard.call({}), 0.5, 0.1, "times")

	_with("katana")
	probe({opens = "atk4"})
	pad.attack = true
	step(1)
	truth("with which swing she begins", h.swing == "atk4")

	fresh()
	var p := probe({slips = 3})
	var m := foe("thug", 15.4, 17.0)
	_asleep(m)
	(m as Walker).hit(10.0, h.box())
	truth("which move of hers protects her: another one than the roll, and that is the last moment too", h.hp == h.hp_max and h.edge == 75 and p.many("slipped") == 1)
	var finds := []                                          # a blow that lands beside her, with and without a larger box
	for answers: Dictionary in [{slips = 3}, {slips = 3, hit_box = Rect2(12.0, 14.0, 4.0, 3.0)}]:
		fresh()
		p = probe(answers)
		m = foe("thug", 19.0, 17.0)
		(m as Walker).hit(10.0, Rect2(15.0, 15.0, 0.8, 1.0))
		finds.append(p.many("slipped"))
	truth("where a blow meets her", finds == [0, 1] and h.hp == h.hp_max)
	var cuts := []
	for yes: bool in [false, true]:
		fresh()
		probe({dives = yes})
		m = dummy(15.6)
		_asleep(m)
		h.pos.y = 14.0
		h.grounded = false
		h.edge = 75
		h.rival = m
		cuts.append(h.prey() == m)
	truth("whether the cut straight through goes down to him from above", cuts == [false, true])
	fresh()
	probe({slips = -1})
	pad.dodge = true
	step(3)
	m = foe("thug", 15.4, 17.0)
	(m as Walker).hit(10.0, h.box())
	truth("  and then the roll does not", h.hp < h.hp_max)

	var pushed := func(answers: Dictionary) -> float:
		fresh()
		probe(answers)
		var d := dummy(14.3)
		_asleep(d)
		var x := h.pos.x
		step(4)
		return absf(h.pos.x - x)
	truth("does she pass through people", pushed.call({}) > 0.05 and pushed.call({passes = true}) == 0.0)

	for yes: bool in [false, true]:
		_with("giant")
		probe({breaks_off = yes})
		pad.attack = true
		step(4)
		pad.jump = true
		step(2)
		truth("a jump %s a swing" % ("breaks off" if yes else "does not break off"), (h.state == Hero.S.MOVE and not h.grounded) == yes)
	var shut := func(answers: Dictionary) -> int:
		_with("long")
		probe(answers)
		var d := dummy(16.2)
		h._swing("atk1")
		step(12)
		pad.dodge = true
		step(4)
		return d.marks.size()
	truth("a cut of the long katana %s when she rolls" % ("stays shut" if shut.call({keeps = true}) == 1 else "opens"), shut.call({keeps = true}) == 1 and shut.call({}) == 0)

	fresh()
	probe({breaks_off = true})
	h.hurt(5.0, -1.0, h.pos)
	main.frozen = 0
	step(12)
	var hurts := h.state == Hero.S.HURT
	pad.jump = true
	step(2)
	truth("  nor would it otherwise end the moment after a hit so soon", hurts and h.state == Hero.S.MOVE and h.vel.y < 0.0)

	var sinks := func(answers: Dictionary) -> float:
		_with("laser", 14.0, 6.0)
		probe(answers)
		h.grounded = false
		h.gun.set("floated", 0)
		pad.shoot = true
		pad.shoot_held = true
		step(75)
		pad.shoot_held = false
		return h.pos.y - 6.0
	var falls := [sinks.call({}), sinks.call({floats = 150})]
	truth("how long the laser cannon holds her: %.1f cells down in 75 ticks, or %.1f" % falls, falls[1] < falls[0] - 1.0)
	var rises := func(answers: Dictionary) -> float:
		_with("double", 14.0, 11.0)
		probe(answers)
		h.grounded = false
		h.gun.set("lifted", true)
		pad.shoot = true
		step(4)
		var fast := -h.vel.y
		return fast if h.gun.get("lifted") else 0.0
	falls = [rises.call({}), rises.call({lifts = 0.225})]
	truth("how fast the second shot of the double-barrel lifts her: %.3f, or %.3f" % falls, falls[1] > falls[0] + 0.05)

	for gun: String in ["smg", "laser"]:
		falls = []
		for bends: bool in [false, true]:
			_with(gun)
			var d := dummy(9.0)
			var asked := probe({bends = d.middle()} if bends else {})
			h.dir = 1.0
			h.gun.set("fill", 1.5)
			pad.shoot = true
			pad.shoot_held = true
			step(7)
			pad.shoot_held = false
			step(45)
			falls.append([10000.0 - d.hp, asked.many("bends")])
		truth("%s: the way of a shot, straight or round to somebody behind her (%.0f, %.0f)" % [gun, falls[0][0], falls[1][0]], falls[0][0] == 0.0 and falls[1][0] > 5.0 and falls[1][1] > 0)
	with_drinks("")
	_with("katana")
	h.take_up("smg", true, false)


# ------------------------------------------------------------------ the whole way: run, train, run, death
func _ride() -> void:
	main.run.fixed = PackedStringArray([Run.TRAIN])
	main.run.stops.clear()
	main.seed_ = 7
	main.start()
	step(5)
	var d: Drinks = main.drinks
	var one := d.serves().duplicate()
	truth("a run that begins in the train: the first tray is out, %s" % ", ".join(one), d.ride == 1 and one.size() == 3)
	truth("  she takes one", d.take(one[0]) and d.taken == one[0])
	step(30)
	truth("  the tray stays as it was", d.serves() == one)
	main.start(true, true)
	step(5)
	var two := d.serves().duplicate()
	truth("the next train: another tray, %s, and she still has the first one" % ", ".join(two), d.ride == 2 and two.size() == 3 and not one[0] in two and d.has(one[0]) and d.taken == "")
	d.take(two[1])
	main.start(true, true)
	main.start(true, true)
	truth("the fourth: only a greeting", d.ride == 4 and d.serves().is_empty() and d.had.size() == 2)
	d.gone()
	var p := probe()
	main.ride.call("_goes_out")
	truth("she steps out of the train: what is unfinished is dropped", p.said == [["dropped"]])
	p.said.clear()
	var r := Room.new(main.run.full("platform"))
	r.at.x = h.pos.x - (float(r.data.train[0]) + float(r.data.train[1])) * 0.5
	h.grounded = true
	main.train.gone = -1
	main.train.stands = Train.BOARD
	main.train.tick(r)
	truth("  and so it is when the doors of a train shut behind her", main.train.gone == 0 and p.said == [["dropped"]])
	main.train.gone = -1
	d.gone()
	main.start(true, true)
	d.take("hops")
	h.safe = 0
	h.hp = 1.0
	h.hurt(50.0, 1.0, h.pos)
	main.frozen = 0
	truth("she dies", h.state == Hero.S.DEAD and d.has("hops"))
	main.restart()
	step(2)
	truth("  and everything is gone, and a new first tray is out, %s" % ", ".join(d.serves()), d.had.is_empty() and d.works.is_empty() and d.ride == 1 and d.serves() != one and d.serves().size() == 3)
