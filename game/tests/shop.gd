extends "res://tests/road.gd"
## Momo's shop (src/shop.gd, src/boiler.gd, src/jars.gd, docs/sols.md): which jars stand there, that only the key that uses things pays, that what is paid stays paid, what every
## thing does, and the plans.
##   godot --headless --path game --fixed-fps 60 res://tests/shop.tscn -- --map=30 --seed=32 --rooms=train --only=none --shop=     on the train
##   ... --part=rows,pays                 only these: rows, asked, pays, every, wrong, hammered, past, walks, fingers, devices, ends, plans_here, feeds
##   godot --headless --path game --fixed-fps 60 res://tests/shop.tscn -- --route=all --map=30 --seed=32 --only=none --shop= --part=lies,borne,runs,whole,rack     in the run as it is meant

class All extends Hands:
	var also := ""                                        ## one more key: shoot, jump, heal

	func fill(pad: Pad) -> void:
		super(pad)
		pad.shoot = also == "shoot"
		pad.shoot_held = pad.shoot
		pad.jump = also == "jump"
		pad.heal = also == "heal"
		also = ""


var part: PackedStringArray = ["rows", "asked", "pays", "every", "wrong", "hammered", "past", "walks", "fingers", "devices", "ends", "plans_here", "feeds"]
var momo: Boiler
var sols: Sols
var purse: Purse
var all := All.new()


func _ready() -> void:
	Engine.max_fps = 0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--part="):
			part = a.get_slice("=", 1).split(",")
	game = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(game)
	game.set_physics_process(false)
	hands = all
	all.walks_on = false
	hands.game = game
	game.bot = hands
	hero = game.hero
	sols = game.road.sols
	momo = game.road.boiler
	purse = sols.purse
	step(2)
	for p in part:
		await call("_" + p)
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## A new beginning in front of Momo: she has so many sols, so much is paid for, and these plans are with Momo.
func fresh(has: int, paid := {}, plans := [], off := 0.0) -> void:
	await get_tree().process_frame                              # so many sounds in a single picture, and the engine takes minutes to put them away
	hands.x = 0.0
	alone()
	if not game.people.drawn.has("momo"):                       # she has got off
		game.start()
		step(3)
	Shop.tried = paid.duplicate()
	Shop.tried_plans = plans.duplicate()
	sols.plans.clear()
	momo.begin()
	game.people.play("momo", ["idle"])
	game.people.told["momo"] = People.TOLD
	step()
	hero.spawn(Vector2(momo.foot.x - Boiler.STANDS + off, momo.foot.y))
	hero.dir = 1.0
	hero.flasks = 2
	purse.empty(has)
	step(24)


func press(n := 1) -> void:
	hands.take = true
	step(n)


func push(way: float, n := 3) -> void:
	hands.x = way
	step(n)
	hands.x = 0.0
	step(2)


## The key, and then this one marked.
func opens(id := "") -> void:
	press()
	step(Boiler.EARLY + 1)
	for i in 8:
		var to := momo.them.find(id)
		if id == "" or to == momo.marked:
			break
		push(signf(to - momo.marked))


## All that was ever paid.
func paid() -> int:
	return Shop.tried.values().reduce(func(a: int, b: int) -> int: return a + b, 0) as int


# ------------------------------------------------------------------ which jars stand there
func _rows() -> void:
	var sum: int = Shop.LIST.values().reduce(func(a: int, b: Dictionary) -> int: return a + int(b.cost), 0)
	truth("%d things for %d sols" % [Shop.LIST.size(), sum], Shop.LIST.size() == 12 and sum == 1570)
	truth("  all of them have a picture", Shop.LIST.values().all(func(q: Dictionary) -> bool: return (q.shows as Array).all(func(n: String) -> bool: return Jars._picture(n) != null)))
	for plans: Array in [[], ["long"], Shop.PLANS.duplicate()]:
		Shop.tried = {}
		Shop.tried_plans = plans.duplicate()
		var row := Shop.row()
		var bad := []
		var seen_ := {}
		var bought := 0
		for i in 60:
			for id in row:
				seen_[id] = true
			var dark := row.filter(func(id: String) -> bool: return Shop.is_dark(id))
			if row.size() > 5 or dark.size() > 1 or dark.size() == 1 and row[-1] != dark[0] or row.any(func(id: String) -> bool: return Shop.bought(id)):
				bad.append(row.duplicate())
			var uniq := {}
			for id in row:
				uniq[id] = true
			if uniq.size() != row.size():
				bad.append(["twice", row.duplicate()])
			var open := row.filter(func(id: String) -> bool: return not Shop.is_dark(id))
			if open.is_empty():
				break
			var id: String = open[i % open.size()]                    # one after the other, first a part of it and then the rest
			var before := row.duplicate()
			if Shop.paid(id) == 0:
				Shop.pays(id, 7)
			else:
				Shop.pays(id, Shop.needs(id))
				bought += 1
			row = Shop.row(row)
			for k in mini(row.size(), before.size()):
				if before[k] != id and before[k] in row and row[k] != before[k] and row.size() == 5 and before.size() == 5:
					bad.append(["moved", before, row.duplicate()])
		truth("with the plans %s: %d bought one after the other, %d of the jars seen, never more than five, one dark one at the end, none twice, and as long as there are five, what stands there stays where it is %s" % [plans, bought, seen_.size(), bad.slice(0, 2)],
				bad.is_empty() and bought == 8 + plans.size())
	Shop.tried = {}
	Shop.tried_plans = []
	truth("nothing bought: %s" % [Shop.row()], Shop.row().size() == 5 and Shop.row()[-1] == "long")
	Shop.tried = {"motor": 0, "drinks_2": 3}
	truth("what cannot be paid for yet is never offered, only half paid it stays: %s" % [Shop.row()], not "gold_500" in Shop.row() and not "flask_4" in Shop.row() and not "first_gun" in Shop.row())


# ------------------------------------------------------------------ asked, and paid
func _asked() -> void:
	await fresh(80)
	game.people.told.erase("momo")                                # as if she had never met her
	momo.shown = 0.0
	momo.stood = 0
	step(10)
	truth("she stands in front of Momo: she can ask her, and nothing is open by itself", momo.at_hand and not momo.open)
	var at_once := false
	for i in Boiler.NAMED + 60:
		step()
		at_once = at_once or (momo.shown > 0.3 and int(game.people.told.get("momo", 0)) < People.TOLD - 8)
	truth("  her name first, then the words, and never both together", momo.shown == 1.0 and not at_once)
	press()
	truth("  the key opens the jars and costs nothing: %s" % [momo.them], momo.open and purse.has == 80 and paid() == 0 and momo.them.size() == 5)
	truth("  marked is one she can fill", not Shop.is_dark(momo.them[momo.marked]) and Shop.needs(momo.them[momo.marked]) <= 80)
	step(200)
	truth("  they stay as long as she stands there, and the world goes on", momo.open and purse.has == 80)
	hands.dodge = true
	step(3)
	truth("  the key that dodges leaves, and she does not roll", not momo.open and hero.state == Hero.S.MOVE)


func _pays() -> void:
	await fresh(80)
	opens("flask_3")
	press()
	truth("more than enough: 30 go into it in the same tick, and it is hers", purse.has == 50 and Shop.bought("flask_3") and Shop.flasks() == 3 and hero.flasks == 3)
	step(Boiler.MAKES + 4)
	truth("  the jars make room for what she has got", not momo.open and momo.won == "flask_3")
	step(Boiler.PICTURE)
	truth("  and that is gone after %.1f seconds. She has never been kept" % (Boiler.PICTURE / 60.0), momo.won == "" and hero.state == Hero.S.MOVE)
	truth("  the next one stands in its place: %s" % [momo.them], not "flask_3" in momo.them and momo.them.size() == 5)
	await fresh(30)
	opens("flask_3")
	press()
	truth("exactly enough: hers, and she has 0", purse.has == 0 and Shop.bought("flask_3"))
	await fresh(29)
	opens("flask_3")
	press()
	truth("one too few: all 29 are in it, it is not hers yet, and the jars stay", purse.has == 0 and Shop.needs("flask_3") == 1 and not Shop.bought("flask_3") and momo.open and Shop.flasks() == 2)
	step(60)
	press()
	step(5)
	truth("  with nothing it shakes its head and nothing happens", momo.open and Shop.paid("flask_3") == 29 and momo.no > 0.0)
	purse.has = 1
	step(40)
	press()
	truth("  the last one: hers", Shop.bought("flask_3") and purse.has == 0)
	await fresh(0)
	step(60)
	press()
	step(30)
	truth("with no sols at all she can still look: they open, and nothing is paid", momo.open and paid() == 0)
	press()
	step(3)
	truth("  and it shakes its head", momo.no > 0.0 and paid() == 0)
	await fresh(200)
	opens(momo.them[-1])
	truth("the dark one can be marked: %s" % momo.them[momo.marked], Shop.is_dark(momo.them[momo.marked]))
	press()
	step(3)
	truth("  but nothing goes into it", purse.has == 200 and paid() == 0 and momo.no > 0.0)
	for gap in [1, 2, 4, 8, 12, 16, 20]:
		await fresh(200)
		press(gap)
		press(gap)
		step(12)
		if purse.has != 200 or not momo.open:
			truth("  pressed twice with %d ticks between" % gap, false)
	truth("pressed twice by mistake it pays nothing, however fast", purse.has == 200)


## Every thing: nothing in its jar, a part, all but one. And what it does.
func _every() -> void:
	var wrong := []
	for id: String in Shop.LIST:
		var cost := Shop.price(id)
		var has: Dictionary = {}
		if Shop.LIST[id].has("after"):
			var a: String = Shop.LIST[id].after
			has[a] = Shop.price(a)
			if Shop.LIST[a].has("after"):
				has[Shop.LIST[a].after] = Shop.price(Shop.LIST[a].after)
		for of: int in [0, 7, cost - 1]:
			for with: int in [cost - of - 1, cost - of, cost - of + 25]:
				if with <= 0:
					continue
				var before: Dictionary = has.duplicate()
				before[id] = maxi(of, 1)                              # begun: then it always stands there
				await fresh(with, before, Shop.PLANS)
				before[id] = of
				Shop.tried[id] = of
				momo.them = Shop.row(momo.them)
				opens(id)
				if momo.them[momo.marked] != id:
					wrong.append([id, of, with, "not there", momo.them.duplicate()])
					continue
				press()
				step(2)
				if Shop.paid(id) != mini(of + with, cost) or purse.has != maxi(of + with - cost, 0) or Shop.bought(id) != (of + with >= cost) or (momo.won == id) != (of + with >= cost):
					wrong.append([id, of, with, Shop.paid(id), purse.has])
	truth("every thing, empty, begun and nearly full, with one too few, just enough and more: always exactly what it needs %s" % [wrong], wrong.is_empty())
	Shop.tried = {}
	Shop.tried_plans = []
	truth("nothing bought: %d flasks, %d gold outlives her, in the cases %s and %s" % [Shop.flasks(), Shop.saves(), Shop.weapons(Arm.SWORDS), Shop.weapons(Arm.GUNS)],
			Shop.flasks() == 2 and Shop.saves() == 0 and Shop.weapons(Arm.SWORDS) == ["katana", "giant", "twin"] and Shop.weapons(Arm.GUNS) == ["smg", "double"])
	truth("  and Nagi pours nine: %d" % Drinks.LIST.keys().filter(func(d: String) -> bool: return not Drinks.LIST[d].later).size(), not Drinks.LIST.keys().any(func(d: String) -> bool: return Shop.pours(d)))
	for q: Array in [["flask_3", 3, 0], ["gold_200", 2, 200]]:
		Shop.tried = {q[0]: Shop.price(q[0])}
		truth("  %s: %d flasks, %d gold" % [q[0], Shop.flasks(), Shop.saves()], Shop.flasks() == q[1] and Shop.saves() == q[2])
	Shop.tried = {}
	for id: String in Shop.LIST:
		Shop.tried[id] = Shop.price(id)
	Shop.tried_plans = Shop.PLANS.duplicate()
	truth("everything bought: %d flasks, %d gold, every weapon, all fifteen drinks" % [Shop.flasks(), Shop.saves()], Shop.flasks() == 4 and Shop.saves() == 500 and Shop.weapons(Arm.SWORDS) == Arm.SWORDS and Shop.weapons(Arm.GUNS) == Arm.GUNS
			and Drinks.LIST.keys().all(func(d: String) -> bool: return not Drinks.LIST[d].later or Shop.pours(d)))
	momo.begin()
	step(30)
	truth("  then Momo has nothing more for her, and the key is only a greeting", not momo.serves() and not momo.at_hand and momo.them.is_empty())


# ------------------------------------------------------------------ every key at every moment
func _wrong() -> void:
	var bad := []
	for what: String in ["attack", "shoot", "jump", "heal", "dodge", "left", "right"]:
		for when: int in [0, 1, 3, 8, 15, 22, 30, 50]:
			await fresh(300)
			press()
			step(when)
			match what:
				"attack": hands.attack = true
				"dodge": hands.dodge = true
				"left", "right": hands.x = -1.0 if what == "left" else 1.0
				_: all.also = what
			step(3)
			hands.x = 0.0
			step(20)
			var still: bool = what in ["dodge", "heal"]
			if purse.has != 300 or paid() != 0 or momo.open == still or hero.state != Hero.S.MOVE or hero.hp < hero.hp_max or hero.flasks != 2:
				bad.append([what, when, purse.has, momo.open, hero.state])
	truth("strike, shoot, jump, a step and a dodge at eight moments: nothing is paid, she stays where she is, only the dodge and the drink close it %s" % [bad], bad.is_empty())
	bad = []
	for when in range(0, Boiler.OVER + Boiler.RUNS_IN + 20, 3):        # after it is paid, at every moment
		await fresh(400)
		opens("flask_3")
		press()
		step(when)
		press()
		step(2)
		push(1.0)
		press()
		step(4)
		if purse.has + paid() != 400 or not Shop.bought("flask_3") or paid() > 30:
			bad.append([when, purse.has, paid(), momo.open])
	truth("  the key again at every moment after it is full: nothing more is paid by mistake %s" % [bad], bad.is_empty())


func _hammered() -> void:
	var bad := []
	for every in [2, 3, 5, 9, 15, 21, 27]:
		await fresh(400)
		var sum := 400
		var first := -1
		for n in 700:
			if n % every == 0:
				hands.take = true
			step()
			if first < 0 and paid() > 0:
				first = n
			if purse.has + paid() != sum:
				bad.append([every, n, purse.has, paid()])
				break
		if first < Boiler.EARLY - 1:
			bad.append([every, "too soon", first])
	truth("the key hammered on in seven ways: never a sol lost or doubled %s" % [bad], bad.is_empty())
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	for round_ in 12:                                                  # any keys at all, for ten seconds each
		await fresh(260, {}, Shop.PLANS.slice(0, round_ % 5))
		for n in 600:
			match rng.randi_range(0, 15):
				0, 1, 2: hands.take = true
				3: hands.attack = true
				4: hands.dodge = rng.randf() < 0.3
				5: all.also = ["shoot", "jump", "heal"][rng.randi_range(0, 2)]
				6, 7: hands.x = [-1.0, 0.0, 1.0][rng.randi_range(0, 2)]
				8, 9, 10: hands.x = 0.0
			if momo.foot != Vector2.INF and absf(hero.pos.x - momo.foot.x) > 9.0 and hero.state == Hero.S.MOVE and hero.grounded:
				hero.spawn(Vector2(momo.foot.x - 3.0, momo.foot.y))
			step()
			if purse.has + paid() != 260 or momo.them.size() > 5:
				bad.append([round_, n, purse.has, paid()])
				break
		hands.x = 0.0
	truth("  any keys, two minutes of them: every sol is in her hand or in a jar %s" % [bad], bad.is_empty())


# ------------------------------------------------------------------ she only runs past
func _past() -> void:
	for way: float in [1.0, -1.0]:
		await fresh(300)
		hero.spawn(Vector2(momo.foot.x - 11.0 * way, momo.foot.y))
		momo.shown = 0.0
		hands.x = way
		var asked := 0.0
		for n in 120:
			step()
			asked = maxf(asked, momo.shown)
			if (hero.pos.x - momo.foot.x) * way > 2.0:
				break
		truth("she runs past %s: nobody asks her anything" % ("to the door" if way > 0 else "back"), asked == 0.0 and not momo.open)
		hands.x = 0.0
	var opened := 0
	for when in range(0, 60, 2):                                       # with the key, somewhere on her way
		await fresh(300)
		hero.spawn(Vector2(momo.foot.x - 9.0, momo.foot.y))
		hands.x = 1.0
		for n in 60:
			if n == when:
				hands.take = true
			step()
			opened += int(momo.open)
		hands.x = 0.0
	truth("  also with the key pressed on her way, at thirty moments: nothing opens", opened == 0 and paid() == 0)
	await fresh(300)
	hero.spawn(Vector2(momo.foot.x - 6.0, momo.foot.y))
	hands.x = 1.0
	step(8)
	hands.x = 0.0
	hands.take = true                                                  # pressed while she still slides to a stop
	step(26)
	truth("she stops, and the key was a little too early: it counts", momo.open)


func _walks() -> void:
	for way: float in [-1.0, 1.0]:
		await fresh(300, {}, ["long"])
		opens("flask_3")
		press()                                                         # paid
		step(4)
		hands.x = way
		step(150 if way < 0.0 else 60)                                  # not as far as the door
		hands.x = 0.0
		truth("she pays and holds %s: she is gone, %.1f cells on, and it is hers" % ["left" if way < 0 else "right", hero.pos.x - (momo.foot.x - Boiler.STANDS)], absf(hero.pos.x - (momo.foot.x - Boiler.STANDS)) > 3.0 and Shop.bought("flask_3") and purse.has == 270 and not momo.open)
	await fresh(300)
	press(30)
	hands.x = 1.0
	var n := 0
	while momo.open and n < 400:
		step()
		n += 1
	hands.x = 0.0
	truth("held to one side she marks one, and then she goes on by herself after %d ticks. Nothing is paid" % n, not momo.open and n < 90 and paid() == 0)
	await fresh(300)
	press(30)
	var was := momo.marked
	push(1.0)
	push(1.0)
	truth("one push is one step: %d to %d" % [was, momo.marked], momo.marked == was + 2)


# ------------------------------------------------------------------ a finger, a mouse, the keyboard, a gamepad
func _boxes() -> void:
	if momo.jars.boxes.size() < momo.them.size():                      # nothing is drawn without a screen
		momo.jars.boxes.clear()
		for i in momo.them.size():
			momo.jars.boxes.append(Rect2(300 + 230 * i, 200, 200, 330))


func _fingers() -> void:
	var was := Pad.holding
	Pad.holding = "touch"
	await fresh(200)
	step(30)
	game.hud._process(1.0 / 60.0)
	momo.words = Rect2(game.on_screen(momo.foot) + Vector2(-150, -330), Vector2(300, 80))
	game.road.tapped(momo.words.get_center(), true)
	truth("a finger on the words opens the jars", momo.open)
	step(Boiler.EARLY + 2)
	_boxes()
	var to := momo.them.find("long") if "long" in momo.them else 1
	to = 1 if to == momo.marked else to
	game.road.tapped(momo.jars.boxes[to].get_center(), true)
	truth("  on another jar: it is marked, and nothing is paid", momo.marked == to and purse.has == 200)
	to = momo.them.find("flask_3")
	game.road.tapped(momo.jars.boxes[to].get_center(), true)
	game.road.tapped(momo.jars.boxes[to].get_center(), false)
	truth("  a click never pays", momo.marked == to and purse.has == 200 and momo.open)
	game.road.tapped(momo.jars.boxes[to].get_center(), true)
	step(3)
	truth("  on the marked one: paid", purse.has == 170 and Shop.bought("flask_3"))
	await fresh(200)
	press(30)
	_boxes()
	game.road.tapped(Vector2(60, 950), true)
	truth("  beside them: she leaves", not momo.open and paid() == 0)
	await fresh(200)
	press()
	step(3)
	_boxes()
	game.road.tapped(momo.jars.boxes[momo.marked].get_center(), true)
	step(8)
	game.road.tapped(momo.jars.boxes[momo.marked].get_center(), true)
	step(30)
	truth("  twice at once: nothing is paid", purse.has == 200 and momo.open)
	Pad.holding = was


## A key or a button of the real thing, down or up, and one picture of the engine for every tick.
func _does(what: String, down: bool, n: int) -> void:
	match what:
		"E", "D", "A", "K": _key({"E": KEY_E, "D": KEY_D, "A": KEY_A, "K": KEY_K}[what], down)
		"Y", "B":
			var b := InputEventJoypadButton.new()
			b.button_index = JOY_BUTTON_Y if what == "Y" else JOY_BUTTON_B
			b.pressed = down
			Input.parse_input_event(b)
		_: _stick((1.0 if what == "right" else -1.0) if down else 0.08)      # the stick, never quite still
	Input.flush_buffered_events()
	for i in n:
		await get_tree().physics_frame
		step()


func _devices() -> void:
	for q: Array in [["on the keyboard", "E", "D", "A", "K"], ["on the pad", "Y", "right", "left", "B"]]:
		await fresh(200)
		game.bot = null
		await _does(q[1], true, 3)
		await _does(q[1], false, 30)
		var opened := momo.open
		var first := momo.marked
		await _does(q[2], true, 5)
		await _does(q[2], false, 20)
		var next := momo.marked
		await _does(q[3], true, 5)
		await _does(q[3], false, 20)
		var back := momo.marked
		await _does(q[4], true, 3)
		await _does(q[4], false, 30)
		truth("%s: %s opens it, %s and %s choose, %s leaves it. Nothing is paid, and she does not roll" % q, opened and next == first + 1 and back == first and not momo.open and purse.has == 200 and hero.state == Hero.S.MOVE)
		await _does(q[1], true, 3)
		await _does(q[1], false, 30)
		await _does(q[1], true, 3)
		await _does(q[1], false, 3)
		truth("  and once more %s: paid" % q[1], purse.has == 170 and Shop.bought("flask_3"))
		game.bot = hands
	await fresh(200)
	game.bot = null
	press(0)
	var e := InputEventMouseButton.new()
	momo.asks()
	step(30)
	_boxes()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = true
	e.position = momo.jars.boxes[2].get_center()
	game._input(e)
	truth("a click on another jar marks it, and pays nothing", momo.marked == 2 and purse.has == 200)
	game.bot = hands


# ------------------------------------------------------------------ however it ends
func _ends() -> void:
	for when: int in [2, 10, 30, 44, 60, 100, 150]:
		await fresh(100)
		opens("flask_3")
		press()
		step(when)
		hero.safe = 0
		hero.hurt(9999.0, 1.0, hero.pos)
		step(2)
		if Shop.paid("flask_3") != 30 or momo.open or purse.has != 0:
			truth("  she falls %d ticks after she has paid" % when, false)
		for i in 900:
			seen()
			if game.ending == 0 and hero.state != Hero.S.DEAD and game.hud.iris > 0.5:
				break
		if Shop.paid("flask_3") != 30 or purse.has != 0 or hero.flasks != 3:
			truth("  and what is paid is paid in the next run: %d flasks, %d sols" % [hero.flasks, purse.has], false)
	truth("she falls at seven moments after she has paid: it is hers, also in the next run, and the sols in her hand are gone", true)
	# ---- the train arrives while she stands there
	await fresh(100, {"long": 10}, ["long"])
	opens("long")
	press()
	step(4)
	truth("40 more into a jar that had 10: hers", Shop.bought("long") and purse.has == 60)


# ------------------------------------------------------------------ the plans, with Momo
func _plans_here() -> void:
	await fresh(0)
	sols.plans.assign(["whip"])
	hero.spawn(Vector2(momo.foot.x - 14.0, momo.foot.y))
	step(5)
	truth("she carries a plan and is far from Momo: it stays with her", sols.plans == ["whip"] and Shop.plans().is_empty())
	hands.x = 1.0
	var n := 0
	while sols.plans.size() > 0 and n < 200:
		step()
		n += 1
	var far := momo.foot.x - hero.pos.x
	truth("she runs past: %.1f cells before Momo it flies to her by itself, and is hers for good in the same tick" % far, sols.plans.is_empty() and Shop.plans() == ["whip"] and far > 4.0)
	var took := false
	var laughs := false
	var most := 0
	for i in 400:
		step()
		if i == 40:
			hands.x = 0.0
		took = took or game.people.drawn.momo.clip.name == "take"
		laughs = laughs or game.people.drawn.momo.clip.name == "greet"
		most = maxi(most, i if not momo.feeds.is_empty() else 0)
	truth("  Momo takes it, looks at it and laughs, and has put it away after %.1f seconds" % (most / 60.0), took and laughs and momo.feeds.is_empty() and most < 330)
	truth("  its jar stands there now: %s" % [Shop.row()], "whip" in Shop.row() and not Shop.is_dark("whip"))
	await fresh(0)
	sols.plans.assign(["long", "whip", "laser", "motor"])
	step(2)
	truth("four at once: all of them are with her", Shop.plans().size() == 4 and sols.plans.is_empty())
	step(900)
	truth("  and one after the other out of the air", momo.feeds.is_empty())


## What was in the jar goes into Momo's hand and then into the fire, without a leap.
func _feeds() -> void:
	var worst := 0.0
	var seen_ := {}
	for start: String in ["idle", "offer", "back", "knock", "greet"]:
		for at: int in [0, 20, 60, 100, 160]:
			await fresh(200)
			opens("flask_3")
			press()
			game.people.play("momo", [start])
			game.people.drawn.momo.seek(at)
			var hand: InkSprite = game.people.drawn.momo
			var last := Vector2.INF
			var gone := -1
			for i in 700:
				step()
				if not momo.feeds.is_empty():
					var f := momo.feeds[0]
					seen_[f.how] = true
					if last != Vector2.INF:
						worst = maxf(worst, last.distance_to(f.pos) if f.how != Boiler.HELD else f.pos.distance_to(hand.position / Art.CELL + hand.anchor("hand")))      # as long as she holds it, it is where her hand is
					last = f.pos
				elif last != Vector2.INF:
					gone = i
					break
			if gone < 0 or momo.sun_t < 0:
				truth("  it never comes to the fire, from %s at %d" % [start, at], false)
	truth("whatever Momo is doing: it flies into her hand, she looks at it and throws it into the fire, at most %.2f cells in a tick" % worst, seen_.size() == 3 and worst < 0.75)
	step(Boiler.LONG + 5)
	var right := true
	for p: Place in game.scenery.stock.values():
		for q in p.figures:
			right = right and is_equal_approx(q.scale.y, float(q.says.high))
	truth("  the small sun is as large again as it was", right and momo.sun_t < 0)


# ------------------------------------------------------------------ in the run as it is meant
func _again() -> void:
	game.start()
	alone()


func _lies() -> void:
	Shop.opens("")
	_again()
	var r: Array = sols.rolls.filter(func(q: Sols.Roll) -> bool: return q.road)
	truth("the first plan lies on the road of the first district", r.size() == 1 and r[0].what == "long")
	var a: Room = game.level.rooms[0]
	truth("  on a floor, in the hall she leaves the station by", absf(game.level.floor_below(r[0].pos.x, r[0].pos.y - 1.0) - r[0].pos.y) < 0.05)
	put(a, Sols.LIES.x - 6.0, Sols.LIES.y)
	hands.x = 1.0
	until(func() -> bool: return not sols.plans.is_empty(), 120)
	hands.x = 0.0
	truth("  she runs over it and has it", sols.plans == ["long"] and sols.said == "long" and sols.rolls.is_empty())
	hero.safe = 0
	hero.hurt(9999.0, 1.0, hero.pos)
	for i in 900:
		seen()
		if game.ending == 0 and hero.state != Hero.S.DEAD and game.hud.iris > 0.5:
			break
	truth("  she falls before the train: it lies there again", sols.plans.is_empty() and sols.rolls.size() == 1 and Shop.plans().is_empty())
	Shop.brings("long")
	_again()
	truth("  once Momo has it, no more", sols.rolls.is_empty())
	Shop.opens("long")
	_again()
	truth("  nor when it is bought", sols.rolls.is_empty())


func _borne() -> void:
	for kind: String in Shop.BEARERS:
		var what: String = Shop.BEARERS[kind]
		Shop.opens("")
		_again()
		put(game.level.rooms[0], Sols.LIES.x - 4.0, Sols.LIES.y)
		sols.rolls.clear()
		var m: Mob = game.make(kind, hero.pos + Vector2(-5.0, 0))
		m.plan = sols.borne_by(kind)
		m.sols = 3
		truth("%s has the plan of the %s in his belt" % [kind, what], m.plan == what)
		m.sure = true
		m.take(9999.0, 1.0, 0.1, 0.0, false, false)
		step(30)
		truth("  it falls out of him, no luck in it", sols.rolls.size() == 1 and sols.rolls[0].what == what or sols.plans.has(what))
		var n := 0
		while not sols.plans.has(what) and n < 400:
			step()
			n += 1
		truth("  and comes to her by itself after %.1f seconds" % ((n + 30) / 60.0), sols.plans.has(what) and sols.rolls.is_empty() and n < 200)
		truth("  the next one of them has none", sols.borne_by(kind) == "")
		sols.plans.clear()
		truth("  she has lost it: he has it again", sols.borne_by(kind) == what)
		Shop.brings(what)
		truth("  and when Momo has it, never more", sols.borne_by(kind) == "")
	Shop.opens("")
	_again()
	sols._drops("whip", hero.pos + Vector2(5.0, -1.0))
	step(10)
	sols.begin(true)
	truth("it is still in the air when the train goes: it is hers", sols.plans == ["whip"])
	Shop.on = false
	truth("where there is no shop nobody carries any", Shop.BEARERS.keys().all(func(k: String) -> bool: return sols.borne_by(k) == ""))
	Shop.on = true


## What is bought counts in the next run, and what a run has can be kept and taken up again.
func _runs() -> void:
	Shop.opens("")
	for k in 12:
		_again()
		if game.road.finds.any(func(f: Road.Find) -> bool: return not f.what.name in ["katana", "giant", "twin", "smg", "double"]):
			truth("  a weapon lies there that nobody has built: %s" % [game.road.finds.map(func(f: Road.Find) -> String: return f.what.name)], false)
	truth("nothing bought: in twelve districts only the three that are there from the beginning lie in the cases, and %d flasks" % hero.flasks, hero.flasks == 2 and not game.road.finds.is_empty())
	Shop.opens("flask_3,flask_4,long,laser,whip,motor")
	var there := {}
	for k in 30:
		_again()
		for f: Road.Find in game.road.finds:
			there[f.what.name] = true
	truth("bought: %s have been seen in thirty districts, and she has %d flasks" % [there.keys(), hero.flasks], hero.flasks == 4 and ["long", "laser", "whip", "motor"].all(func(n: String) -> bool: return there.has(n)))
	for q: Array in [["", 340, 0], ["gold_200", 340, 200], ["gold_200", 90, 90], ["gold_200,gold_500", 777, 500]]:
		Shop.opens(q[0])
		_again()
		var gold: Gold = game.road.gold
		gold.purse.empty(q[1])
		hero.safe = 0
		hero.hurt(9999.0, 1.0, hero.pos)
		step()
		var out: int = gold.pieces.reduce(func(a: int, p: Gold.Piece) -> int: return a + p.worth, 0)
		for i in 900:
			seen()
			if game.ending == 0 and hero.state != Hero.S.DEAD and game.hud.iris > 0.5:
				break
		truth("%d gold with %s: %d burst out of her, and the next run begins with %d" % [q[1], q[0] if q[0] else "nothing", out, gold.purse.has], out == q[1] - q[2] and gold.purse.has == q[2])
	Shop.opens("")
	_again()
	sols.purse.has = 23
	sols.plans.assign(["whip"])
	var d := sols.keeps()
	var back: Dictionary = JSON.parse_string(JSON.stringify(d))
	_again()
	sols.takes(back)
	truth("what belongs to a run can be written down and taken up again: %s" % [d], sols.purse.has == 23 and sols.plans == ["whip"] and sols.keeps() == d)


## The rack in the station: her first sword, and her first gun.
func _rack() -> void:
	var pegs: Pegs = game.road.pegs
	var stands := func(off := 0.0) -> void:
		_again()
		put(game.level.rooms[0], Pegs.AT.x + off, Pegs.AT.y)
		step(20)
	Shop.opens("")
	stands.call()
	hands.take = true
	step(3)
	truth("nothing bought: no rack, and the key opens nothing", pegs.foot == Vector2.INF and not pegs.open and pegs.them.is_empty())
	Shop.opens("first_sword")
	_again()
	hands.x = 0.0
	step(60)
	truth("first sword: a rack with %s, and where she begins she is not asked" % [pegs.them.map(func(t: Pegs.Thing) -> String: return t.name)], pegs.them.size() == 3 and not pegs.at_hand and pegs.shown == 0.0)
	hands.x = 1.0
	hands.take = true
	step(30)
	hands.x = 0.0
	truth("  she runs on with the key pressed: nothing opens", not pegs.open)
	stands.call()
	truth("  before it she can ask", pegs.at_hand and pegs.beside(hero.pos))
	press(3)
	press(3)
	step(12)
	truth("  the key opens one card, and pressed twice by mistake it changes nothing", pegs.open and hero.carries(false).name == "katana")
	var got := []
	for i in 3:
		press()
		await _drawn()
		got.append(hero.sword.name)
	truth("  the key gives her the next one: %s" % [got], got == ["giant", "twin", "katana"] and pegs.open)
	push(1.0)
	truth("  there is no card for a gun yet", not pegs.gun and pegs.open)
	press()
	await _drawn()
	truth("  what she has does not lie there, and what she had does", pegs.them.all(func(t: Pegs.Thing) -> bool: return (t.out == 1.0) == (t.name == "giant")))
	hands.dodge = true
	step(3)
	truth("  the key that dodges leaves, and she does not roll", not pegs.open and hero.state == Hero.S.MOVE)
	hero.safe = 0
	hero.hurt(9999.0, 1.0, hero.pos)
	for i in 900:
		seen()
		if game.ending == 0 and hero.state != Hero.S.DEAD and game.hud.iris > 0.5:
			break
	truth("  she falls: the next run begins with it, %s and %s" % [hero.sword.name, hero.gun.name], hero.sword.name == "giant" and hero.gun.name == "smg" and hero.sword.plus == 0)
	Shop.opens("first_sword,first_gun,long,whip,laser,motor")
	stands.call()
	press(20)
	push(1.0)
	truth("everything bought: %d things on it, and a second card" % pegs.them.size(), pegs.them.size() == 9 and pegs.gun)
	var guns := []
	for i in 3:
		press()
		await _drawn()
		guns.append(hero.gun.name)
	truth("  the guns one after the other: %s" % [guns], guns == ["double", "laser", "smg"])
	for i in 40:                                                   # as fast as she can
		press(1 + i % 3)
	await _drawn()
	truth("  the key hammered: she has %s, and that is what is written down" % hero.gun.name, hero.gun.name == Shop.begins(true) and hero.coming[1] == null)
	hands.x = 1.0
	step(60)
	hands.x = 0.0
	truth("  held to one side she goes on", not pegs.open and hero.pos.x > pegs.foot.x + 1.0)
	stands.call(0.5)
	var was := Pad.holding
	Pad.holding = "touch"
	pegs.words = Rect2(game.on_screen(pegs.foot) + Vector2(-150, -430), Vector2(300, 80))
	game.road.tapped(pegs.words.get_center(), true)
	step(Pegs.EARLY + 2)
	pegs.boxes.assign([Rect2(400, 200, 300, 250), Rect2(720, 200, 300, 250)])
	pegs.gun = false
	var had := hero.sword.name
	game.road.tapped(pegs.boxes[0].get_center(), false)
	await _drawn()
	truth("  a finger opens it, and a click on the marked card does nothing", pegs.open and hero.sword.name == had)
	game.road.tapped(pegs.boxes[0].get_center(), true)
	await _drawn()
	truth("  but a finger does", hero.sword.name != had)
	game.road.tapped(pegs.boxes[1].get_center(), true)
	truth("  a finger on the other one marks it", pegs.gun)
	game.road.tapped(Vector2(1500, 900), true)
	truth("  and beside them she leaves", not pegs.open)
	Pad.holding = was
	put(game.level.rooms[1], 6.0, game.level.rooms[1].left if game.level.rooms[1].left >= 0 else game.level.rooms[1].right)
	step(3)
	stands.call()
	truth("  a new run: it is there again", pegs.foot != Vector2.INF)
	game._enter(1)
	step(2)
	truth("  once she has left the station it is over for this run", pegs.foot == Vector2.INF)
	Shop.on = false
	_again()
	truth("where there is no shop there is no rack, and she begins with %s and %s" % [hero.sword.name, hero.gun.name], pegs.them.is_empty() and hero.sword.name == "katana" and hero.gun.name == "smg")
	Shop.opens("")


## Her drawings are read while the game goes on: as many pictures as that takes.
func _drawn() -> void:
	for i in 3000:
		step()
		if hero.coming[0] == null and hero.coming[1] == null and i > 20:
			break
		await get_tree().process_frame


## From the first train to the next one: twice at Momo's, and what she has begun stands there half full.
func _whole() -> void:
	Shop.opens("plan:long")
	_again()
	Moves.learn("slide")
	for ride in 2:
		sols.purse.empty([42, 25][ride])
		var t: Room = game.level.rooms.filter(func(r: Room) -> bool: return r.role == "train")[-1]
		put(t, float(t.data.train[0]) + 4.0, t.left)
		game._picture_to_her()
		until(func() -> bool: return game.train.rides(), 90)
		for i in 3000:
			seen()
			if game.run.riding and game.ending == 0:
				break
		alone()
		step(5)
		truth("ride %d: she has %d sols, and the jars are %s" % [ride + 1, purse.has, momo.them], game.run.riding and purse.has == [42, 25][ride] and momo.serves() and momo.them.size() == 5)
		hero.spawn(Vector2(momo.foot.x - Boiler.STANDS, momo.foot.y))
		step(30)
		opens("long")
		press()
		step(5)
		if ride == 0:
			truth("  all 42 go into one: 8 are missing", Shop.needs("long") == 8 and purse.has == 0 and not Shop.bought("long"))
		else:
			truth("  on the next train it stands there with its 42: 8 more, and it is hers", Shop.bought("long") and purse.has == 17)
		hands.dodge = true
		step(60)
		hero.spawn(game.level.rooms[0].out(70.0, 13.0))                  # and out at the door
		all.walks_on = true
		for i in 9000:
			seen()
			if not game.run.riding and game.ending == 0:
				break
		all.walks_on = false
		alone()
		truth("  and she gets off in %s" % game.run.area(), not game.run.riding)
