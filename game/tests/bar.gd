extends "res://tests/road.gd"
## Nagi's tray on the train (src/bar.gd, src/menu.gd, src/sip.gd, docs/drinks.md): that the glasses stand on it, that only the key that uses things takes one, that nobody has to
## wait for anything, and that what she has drunk is hers, however she leaves.
##   godot --headless --path game --fixed-fps 60 res://tests/bar.tscn -- --map=30 --seed=32 --rooms=train --only=none

const TRAYS := [["pinwheel", "chaser", "double"], ["hops", "hisround", "sake"], ["express", "rebound", "hang"]]

class Both extends Hands:
	var shoot := false                                    ## the key that shoots and nothing else
	var jump := false
	var heal := false

	func fill(pad: Pad) -> void:
		super(pad)
		pad.shoot = pad.shoot or shoot
		pad.jump = jump
		pad.heal = heal
		shoot = false
		jump = false
		heal = false


var bar: Bar
var drinks: Drinks
var both := Both.new()
var lay := Vector2.INF                                    ## where the glass was a tick ago that is on its way to her,
var leapt := 0.0                                          ## and how far it has gone at most in one tick
var late := false                                         ## a drawing was to be seen that is not read with the others (Art.brings)
var twice := false                                        ## words over Nagi stood in front of others


func _ready() -> void:
	Engine.max_fps = 0
	game = (load("res://main.tscn") as PackedScene).instantiate()
	for t: Array in TRAYS:
		var three: Array[String] = []
		three.assign(t)
		game.drinks.told.append(three)
	add_child(game)
	game.set_physics_process(false)
	hands = both
	both.walks_on = false
	hands.game = game
	game.bot = hands
	hero = game.hero
	bar = game.bar
	drinks = game.drinks
	step(2)
	truth("she is on the train, on her first ride, and Nagi carries %s" % [bar.tray()], game.run.riding and drinks.ride == 1 and bar.tray() == drinks.told[0] and bar.foot != Vector2.INF)
	await _asked()
	_stand()
	await _takes()
	await _wrong_keys()
	await _hammered_on()
	await _walks_on()
	await _runs_past()
	await _every_weapon()
	await _nods()
	await _fingers()
	await _devices()
	await _no_gun()
	await _rides()
	await _ends()
	truth("a glass on its way to her never leaps, at most %.2f cells in a tick" % leapt, leapt > 0.1 and leapt < 0.75)
	truth("nothing Nagi does has to be read first", not late)
	truth("over Nagi there is never more than one thing to be read", not twice)
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## With the glass drawn as well.
func step(n := 1) -> void:
	for i in n:
		super(1)
		late = late or (game.people.drawn.has("nagi") and (game.people.drawn.nagi as InkSprite).frame().late != "")
		hero.place(1.0)
		bar.show_at(1.0)
		var at := bar.glass.position / Art.CELL if bar.glass.visible else Vector2.INF
		if at != Vector2.INF and lay != Vector2.INF:
			leapt = maxf(leapt, at.distance_to(lay))
		lay = at
		var named: int = game.people.told.get("nagi", 0)
		twice = twice or int(bar.shown > 0.3) + int(bar.says != "" and bar.says_t > 20) + int(named > 20 and named < People.TOLD - 8) > 1


func _count() -> void:
	if hero.gun:
		super()


## The same ride once more: nothing is drunk, and she stands in front of the tray.
func fresh(off := 0.0, ride := 1) -> void:
	await get_tree().process_frame                              # so many sounds in a single picture, and the engine takes minutes to put them away
	hands.x = 0.0
	alone()
	drinks.begins()
	drinks.ride = ride - 1
	drinks.boards()
	game.people.calls.erase("nagi")
	game.people.offered = false
	game.people.play("nagi", ["near"])
	bar.begin()
	lay = Vector2.INF
	step()
	hero.spawn(bar.foot + Vector2(off - Bar.STANDS, 0))
	hero.dir = 1.0
	hero.draw_arm(hero.sword)
	step(50)


func press(n := 1) -> void:
	hands.take = true
	step(n)


func push(way: float, n := 3) -> void:
	hands.x = way
	step(n)
	hands.x = 0.0
	step(2)


## The key, and then the glass marked that is wanted.
func opens(i := 1) -> void:
	press()
	step(Bar.EARLY + 1)
	while bar.marked != i:
		push(signf(i - bar.marked))


## Nothing of it is on its way any more.
func over() -> bool:
	return bar.drinks == "" and bar.goes == "" and bar.sip.t < 0 and hero.sprite.cut == -INF and not bar.glass.visible


# ------------------------------------------------------------------
func _asked() -> void:
	await fresh()
	truth("she stands in front of her: she can ask her, and nothing is open by itself", bar.at_hand and not bar.open and over())
	var both_at_once := false
	for i in Bar.NAMED + 40:
		step()
		both_at_once = both_at_once or (bar.shown > 0.3 and int(game.people.told.get("nagi", 0)) < People.TOLD - 8)
	truth("  her name first, then the words, and never both together", bar.shown == 1.0 and not both_at_once)
	truth("  and the tray is held out", game.people.does("nagi") in ["offer", "wait"] and (game.people.does("nagi") == "wait" or game.people.since("nagi") >= People.DOWN))
	step(600)
	truth("  for as long as she stands there", game.people.does("nagi") == "wait" and bar.shown == 1.0)
	press()
	truth("  the key opens three cards, the one in the middle is marked, and nothing is drunk", bar.open and bar.marked == 1 and bar.menu.them == bar.tray() and drinks.had.is_empty())
	push(-1.0)
	var left := bar.marked
	push(1.0)
	push(1.0)
	truth("  left and right mark the others", left == 0 and bar.marked == 2)
	push(1.0)
	truth("  and at the end nothing comes after the last one", bar.marked == 2 and bar.open)
	for from: float in [Bar.STANDS - Bar.REACH.y + 0.1, Bar.STANDS + Bar.REACH.x - 0.1]:
		await fresh(from)
		press()
		var asked := bar.open
		step(120)
		truth("  asked from %.1f cells off she takes the last steps herself, and turns to her (%.2f)" % [from, hero.pos.x - bar.foot.x + Bar.STANDS], asked and bar.open and hero.dir > 0.0 and hero.pos.x > bar.foot.x - Bar.STANDS - Bar.ROOM.y - 0.1 and hero.pos.x < bar.foot.x - Bar.STANDS + Bar.ROOM.x + 0.1)
	await fresh(Bar.STANDS - Bar.REACH.y - 0.4)
	press(3)
	truth("  from further away she cannot be asked", not bar.open and not bar.at_hand)
	await fresh(Bar.STANDS + Bar.REACH.x + 0.3)
	var fired: int = hero.gun.fired
	press(8)
	truth("  and a little past her the key is only a greeting", not bar.open and hero.gun.fired == fired and (game.people.calls.has("nagi") or game.people.does("nagi") in ["busy", "greet"]))
	# how soon: she runs up, stops, and presses in the tick in which she lets go
	var most := 0
	for t in 12:
		await fresh(-9.0)
		hands.x = 1.0
		until(func() -> bool: return hero.pos.x > bar.foot.x - 3.4 + t * 0.12, 300)
		hands.x = 0.0
		step(1)
		press()
		var n := 1
		while not bar.open and n < 90:
			step()
			n += 1
		most = maxi(most, n)
	truth("she runs up, lets go and presses in the next tick: the cards are open after %d ticks at most, whatever Nagi is doing" % most, most <= 22)


## In every drawing Nagi has: the glasses stand on the tray, in the order of the cards.
func _stand() -> void:
	var s: InkSprite = game.people.drawn.nagi
	var off := 0.0
	var out := 0.0
	var wrong := []
	var least := 9.0
	for c: String in s.clips:
		game.people.play("nagi", [c])
		var t := 0
		for f: Art.Frame in s.clips[c].frames:
			s.seek(t)
			t += f.ticks
			var a := s.anchor("trayA")
			var b := s.anchor("trayB")
			var x := range(3).map(func(i: int) -> Vector2: return bar._stands(s, i))
			for i in 3:
				var near := Geometry2D.get_closest_point_to_segment(x[i], a, b)
				off = maxf(off, near.distance_to(x[i]))
				out = maxf(out, maxf(minf(a.x, b.x) - x[i].x, x[i].x - maxf(a.x, b.x)))
			least = minf(least, minf(x[1].x - x[0].x, x[2].x - x[1].x))
			if not (x[0].x < x[1].x and x[1].x < x[2].x):
				wrong.append([c, s.index])
	game.people.play("nagi", ["near"])
	truth("in every drawing the glasses stand on the tray, %.3f cells off its line at most and %.3f beyond its end, from left to right, at least %.3f apart %s" % [off, out, least, wrong], wrong.is_empty() and off < 0.05 and out < 0.02 and least > 0.12)


func _takes() -> void:
	for i in 3:
		await fresh()
		var life := [hero.hp, hero.flasks]
		var fired: int = hero.gun.fired
		opens(i)
		var id := bar.tray()[i]
		var name_: String = Drinks.about(id).name
		var marked := bar.marked == i
		var who := [hero.sprite.who, hero.sprite.clip.name, hero.sprite.index]
		press()
		truth("%s: taken in the tick of the key, and the cards close" % name_, marked and drinks.had == [id] and drinks.taken == id and not bar.open and bar.drinks == id)
		truth("  the tray stays the same, and nothing more on it is for her", bar.tray().size() == 3 and not bar.serves())
		step()
		truth("  Nagi draws the tray back at once", game.people.does("nagi") == "taken")
		var same := true
		var sips := 0
		var n := 1
		while not over() and n < 200:
			press()                                             # and all the while she presses the same key
			n += 1
			sips += int(bar.sip.t >= 0)
			same = same and [hero.sprite.who, hero.sprite.clip.name, hero.sprite.index] == who and not hero.sprite.gone
		truth("  she drinks it out of her hand (%d ticks), and her weapon stays as it is in every one. After %d ticks all of it is over" % [sips, n], same and sips == Sip.total() and n < 90)
		step(400)
		press(30)
		truth("  the key takes nothing more, and no cards open", drinks.had == [id] and not bar.open and not bar.at_hand and hero.gun.fired == fired and [hero.hp, hero.flasks] == life)
		truth("  what she said has gone again", bar.says == "")
	await fresh()
	game.people.play("nagi", ["near"])
	press()
	truth("the tray is not down yet when she presses: the cards are open all the same", bar.open)
	for t in 30:
		await fresh()
		game.people.offered = false
		game.people.play("nagi", ["near"])
		press()
		bar.open_t = Bar.EARLY
		step(t)
		press()
		var ok := drinks.had.size() == 1
		if not until(func() -> bool: return game.people.does("nagi") == "taken", 60) or not ok:
			truth("  taken %d ticks after that: Nagi does not draw it back" % t, false)
	truth("  and taken 1 to 30 ticks later it is hers, and Nagi draws the tray back when it is down", true)
	for t in 150:
		step()
	truth("  then she stands there as before", game.people.does("nagi") in ["near", "busy", "idle"])
	truth("Nagi's words stay long enough: at least %.1f seconds for the shortest" % (_shortest() / 60.0), _shortest() >= 150.0)


func _shortest() -> float:
	return Drinks.LIST.values().map(func(q: Dictionary) -> float: return Bar.TOLD.x + Bar.TOLD.y * q.says.length()).min()


func _wrong_keys() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	await fresh()
	hero.hp = 40.0
	opens(1)
	var at := hero.pos
	var states := {}
	for i in 240:
		hands.attack = rng.randf() < 0.3
		both.shoot = rng.randf() < 0.3
		both.jump = rng.randf() < 0.3
		step()
		states[hero.state] = 1
	truth("strike, shoot and jump, 240 ticks long: nothing is taken, she stays where she is and does none of it, the cards stay", drinks.had.is_empty() and bar.open and states.keys() == [Hero.S.MOVE] and hero.pos.distance_to(at) < 0.1)
	hands.dodge = true
	step()
	truth("the key that dodges leaves the cards, and she does not roll", not bar.open and hero.state == Hero.S.MOVE and drinks.had.is_empty())
	step(20)
	press()
	step(5)
	var flasks := hero.flasks
	both.heal = true
	step()
	truth("  so does the one that drinks from her flask, and it stays full", not bar.open and hero.flasks == flasks and hero.state == Hero.S.MOVE)
	hero.hp = 100.0
	await fresh()
	hands.take = true
	hands.holds = 400
	step(400)
	hands.holds = 0
	truth("the key stays down for 400 ticks: the cards are open, and nothing is taken", bar.open and drinks.had.is_empty())


## Pressed twice by mistake it takes nothing. Pressed again and again, however fast, it takes one, and soon.
func _hammered_on() -> void:
	var wrong := []
	for gap in range(1, Bar.EARLY + 1):
		await fresh()
		press(gap)
		press(60)
		if drinks.had.size() or not bar.open:
			wrong.append([gap, drinks.had, bar.open])
	truth("pressed twice, with 1 to %d ticks in between: the cards are open, and nothing is taken %s" % [Bar.EARLY, wrong], wrong.is_empty())
	wrong.clear()
	var last := 0
	for every in range(1, 31):
		await fresh()
		var at := -1
		var n := 0
		while n < 300:
			hands.take = n % every == 0
			step()
			n += 1
			if at < 0 and drinks.had.size():
				at = n
		hands.take = false
		last = maxi(last, at)
		if at <= Bar.EARLY or at > 60 or drinks.had != ["chaser"] or bar.open:
			wrong.append([every, at, drinks.had])
	truth("pressed again and again, every tick to every 30th: one glass, the one in the middle, after %d ticks at the latest %s" % [last, wrong], wrong.is_empty())


func _walks_on() -> void:
	var wrong := []
	for way: float in [-1.0, 1.0]:
		for t in range(0, 40, 3):
			await fresh()
			press()
			step(t)
			hands.x = way
			var from := hero.pos.x
			step(Bar.WALKS + 40)
			if bar.open or drinks.had.size() or (hero.pos.x - from) * way < 1.5:
				wrong.append([way, t, bar.open, hero.pos.x - from])
			press(5)
			if bar.open:
				wrong.append([way, t, "opens again"])
			hands.x = 0.0
	truth("cards open, and she just walks on, to either side, after 1 to 40 ticks: they let her go, and nothing is taken %s" % [wrong], wrong.is_empty())
	# she takes one and goes in the same tick
	wrong.clear()
	for way: float in [-1.0, 1.0]:
		for t in range(0, 60, 2):
			await fresh()
			opens(1)
			press()
			step(t)
			hands.x = way
			var from := hero.pos.x
			step(8)
			var gone := (hero.pos.x - from) * way
			step(70)
			if gone < 0.4 or not over() or drinks.had != ["chaser"] or bar.corner(0).x < 100.0:
				wrong.append([way, t, gone, bar.drinks, bar.goes, drinks.had])
			hands.x = 0.0
	truth("she takes one and runs, 0 to 60 ticks later: nothing holds her up, and it is drunk on the way %s" % [wrong], wrong.is_empty())
	wrong.clear()
	for t in range(0, 50, 4):
		await fresh()
		opens(1)
		press()
		step(t)
		both.jump = true
		step(2)
		var up := not hero.grounded
		step(60)
		if not up or not until(func() -> bool: return over(), 60):
			wrong.append(t)
	truth("  or jumps, on any tick of it %s" % [wrong], wrong.is_empty())
	# the push that has marked it is still held: it does not take her away
	await fresh()
	press()
	step(Bar.EARLY + 1)
	hands.x = 1.0
	step(4)
	press()
	var at := hero.pos.x
	step(10)
	truth("the push that has marked it is still held when she takes it: she stays", drinks.had == ["double"] and absf(hero.pos.x - at) < 0.05)
	step(Bar.WALKS + 20)
	truth("  but not for ever", hero.pos.x > at + 1.0)
	hands.x = 0.0


## The same steps, with a tray and without one, and the key pressed all the way.
func _runs_past() -> void:
	var wrong := []
	for every: int in [0, 5, 9, 14, 22]:
		var ways := []
		for ride: int in [1, 4]:
			await fresh(-12.0, ride)
			hands.x = 1.0
			var way := []
			var asked := false
			var fired: int = hero.gun.fired
			for i in 180:
				hands.take = every and i % every == 0
				step()
				asked = asked or bar.open or bar.shown > 0.0
				way.append(hero.pos)
			ways.append([way, asked, drinks.had.size()])
			hands.x = 0.0
			hands.take = false
		if ways[0][1] or ways[0][2] or ways[0][0] != ways[1][0] or (ways[0][0][-1] as Vector2).x < bar.foot.x + 8.0:
			wrong.append(every)
	truth("she runs past with the key pressed never, or every 5th to 22nd tick: she is asked nothing, and no step of hers is another one than on a ride without drinks %s" % [wrong], wrong.is_empty())

	# the direction held on, and she stands nevertheless
	await fresh()
	hands.x = 1.0
	for i in 60:
		hero.pos.x = bar.foot.x - Bar.STANDS
		hero.vel.x = 0.0
		hands.take = i % 12 == 0
		step()
	hands.take = false
	truth("  and as long as she holds a direction Nagi is not asked, wherever she is", not bar.open and drinks.had.is_empty())
	hands.x = 0.0


func _every_weapon() -> void:
	var with_hand := []
	var wrong := []
	for n: String in Arm.SWORDS + Arm.GUNS:
		var gun: bool = n in Arm.GUNS
		hero.take_up(n, true)
		for walks: bool in [false, true]:
			await fresh()
			hero.draw_arm(hero.gun if gun else hero.sword)
			step(30)
			opens(1)
			press()
			var who := hero.sprite.who
			var sips := 0
			var spills := 0
			for i in 80:
				hands.x = 1.0 if walks and i > 18 else 0.0
				step()
				sips += int(bar.sip.t >= 0)
				spills += game.fx.bits.filter(func(b: Fx.Bit) -> bool: return b.kind == "bead" and b.col == Drinks.colour("chaser") and b.t <= 1).size()
				if not walks and (hero.sprite.who != who or hero.sprite.gone):
					wrong.append([n, i, hero.sprite.who])
			if sips == Sip.total() and not walks:
				with_hand.append(n)
				if spills:
					wrong.append([n, "spills"])
			elif spills == 0:
				wrong.append([n, walks, "no splash"])
			if not over() or drinks.had != ["chaser"]:
				wrong.append([n, walks, bar.drinks, bar.goes])
			hands.x = 0.0
	hero.take_up("katana", true)
	hero.take_up("smg", true)
	truth("with every sword and every gun, whether she stays or walks: it is drunk, and the weapon stays where it was. Out of her hand with %s %s" % [with_hand, wrong], wrong.is_empty() and with_hand.size() == Arm.SWORDS.size() + Arm.GUNS.size() - 1)


func _nods() -> void:
	await fresh()
	drinks.take("double")
	step(Bar.CALM + 10)
	var still := bar._nod("double") == 0.0
	drinks.did("double")
	step(2)
	truth("its drink does something, and the glass in the corner nods at once", still and bar._nod("double") > 0.8)
	var last := bar._nod("double")
	var begins: Array[int] = []
	for i in 400:
		if i % 9 == 0:
			drinks.did("double")
		step()
		if bar._nod("double") > last:
			begins.append(i)
		last = bar._nod("double")
	var apart := range(1, begins.size()).map(func(k: int) -> int: return begins[k] - begins[k - 1])
	truth("done again and again it nods calmly, each time to the end, so many ticks apart: %s" % [apart], apart.size() >= 3 and apart.min() >= Bar.CALM and apart.max() < Bar.CALM + 12)


func _fingers() -> void:
	var was := Pad.holding
	Pad.holding = "touch"
	await fresh()
	step(80)
	game.hud._process(1.0 / 60.0)
	bar.tapped(game.on_screen(bar.foot + Vector2(-0.6, -1.6)))
	truth("a finger on Nagi opens the cards", bar.open)
	step(40)
	if bar.menu.boxes.size() < 3:                               # nothing is drawn without a screen
		bar.menu.boxes.assign([Rect2(40, 200, 400, 300), Rect2(460, 200, 400, 300), Rect2(880, 200, 400, 300)])
	var cards := bar.menu.boxes
	bar.tapped(cards[2].get_center())
	truth("  on another one: it is marked, and nothing is taken", bar.marked == 2 and drinks.had.is_empty() and bar.open)
	bar.tapped(cards[2].get_center(), false)
	truth("  a click never takes", drinks.had.is_empty() and bar.open)
	bar.tapped(cards[2].get_center())
	truth("  on the marked one: taken", drinks.had == ["double"])
	await fresh()
	press(30)
	bar.tapped(Vector2(60, 900))
	truth("  beside them: she leaves it", not bar.open and drinks.had.is_empty())
	await fresh()
	press()
	step(3)
	bar.tapped(cards[1].get_center())
	step(8)
	bar.tapped(cards[1].get_center())
	step(60)
	truth("  and twice at once: nothing is taken", drinks.had.is_empty() and bar.open)
	await fresh()
	hands.x = 1.0                                               # a thumb that is about to push when the finger comes down
	step()
	bar.asks()
	step(Bar.EARLY + 4)
	press()
	truth("  a direction held since before the cards opened: the key does not count until it is let go", drinks.had.is_empty() and bar.open)
	hands.x = 0.0
	step(2)
	press()
	truth("  and then it does", drinks.had == ["chaser"])
	step(60)
	truth("  elsewhere a finger is not meant for Nagi", not _elsewhere())
	Pad.holding = was


func _elsewhere() -> bool:
	bar.shuts()
	hero.spawn(bar.foot + Vector2(-20, 0))
	step(10)
	return bar.tapped(Vector2(900, 500))


## A key or a button of the real thing, down or up, and one picture of the engine for every tick.
func _does(what: String, down: bool, n: int) -> void:
	match what:
		"E", "D", "A", "K": _key({"E": KEY_E, "D": KEY_D, "A": KEY_A, "K": KEY_K}[what], down)
		"Y", "B":
			var b := InputEventJoypadButton.new()
			b.button_index = JOY_BUTTON_Y if what == "Y" else JOY_BUTTON_B
			b.pressed = down
			Input.parse_input_event(b)
		_: _stick(({"right": 1.0, "left": -1.0}[what] as float) if down else 0.08)      # never quite still
	Input.flush_buffered_events()
	for i in n:
		await get_tree().physics_frame
		step()


func _devices() -> void:
	for q: Array in [["on the keyboard", "E", "D", "A", "K"], ["on the pad", "Y", "right", "left", "B"]]:
		await fresh()
		game.bot = null
		await _does(q[1], true, 3)
		await _does(q[1], false, 30)
		var opened := bar.open and bar.marked == 1
		await _does(q[2], true, 5)
		await _does(q[2], false, 20)
		var chosen := bar.marked == 2
		await _does(q[4], true, 3)
		await _does(q[4], false, 40)
		truth("%s: %s opens it, %s marks the next one, %s leaves it. Nothing is taken, and she does not roll" % [q[0], q[1], q[2], q[4]], opened and chosen and not bar.open and drinks.had.is_empty() and hero.state == Hero.S.MOVE)
		await _does(q[1], true, 3)
		await _does(q[1], false, 20)
		for i in 2:
			await _does(q[3], true, 5)
			await _does(q[3], false, 5)
		await _does(q[1], true, 3)
		await _does(q[1], false, 3)
		var had := drinks.had.duplicate()
		var from := hero.pos.x
		await _does(q[2], true, 60)
		await _does(q[2], false, 3)
		truth("  twice %s and once more %s: %s, and with the way she goes held down she is gone, %.1f cells on" % [q[3], q[1], had, hero.pos.x - from], had == ["pinwheel"] and hero.pos.x > from + 5.0 and over())
		game.bot = hands


## Without a gun: nothing that needs one stands on the tray, and all of it works as it does elsewhere.
func _no_gun() -> void:
	var gun := hero.gun
	var told := drinks.told
	drinks.told = []
	hero.gun = null
	hero.coming[1] = null
	var wrong := []
	for ride in [1, 2, 3]:
		await _boards_without(ride)
		if bar.tray().size() != 3 or bar.tray().any(func(id: String) -> bool: return Drinks.about(id).gun):
			wrong.append([ride, bar.tray()])
		press()
		step(Bar.EARLY + 1)
		press()
		if drinks.taken == "":
			wrong.append([ride, "nothing"])
		step(120)
	truth("without a gun: three glasses on three rides, none for a gun, and one of each taken: %s %s" % [drinks.had, wrong], wrong.is_empty() and drinks.had.size() == 3)
	hero.gun = gun
	drinks.told = told


func _boards_without(ride: int) -> void:
	await get_tree().process_frame
	if ride == 1:
		drinks.begins()
	drinks.boards()
	bar.begin()
	game.people.play("nagi", ["near"])
	step()
	hero.spawn(bar.foot + Vector2(-Bar.STANDS, 0))
	hero.draw_arm(hero.sword)
	step(40)


func again_aboard() -> void:
	game.run.riding = false
	game.start(true, true)
	await get_tree().process_frame
	step(3)


## Three rides one after the other, as they come in the game, and the fourth.
func _rides() -> void:
	await get_tree().process_frame
	game.start(false)
	drinks.ride = 0
	for ride in [1, 2, 3]:
		await again_aboard()
		truth("ride %d: %s on the tray, and %s in the corner" % [ride, bar.tray(), drinks.had], drinks.ride == ride and bar.tray().size() == 3 and drinks.had.size() == ride - 1 and drinks.taken == "")
		hero.spawn(bar.foot + Vector2(-Bar.STANDS, 0))
		step(40)
		press()
		step(Bar.EARLY + 1)
		press()
		truth("  one of them is hers", drinks.had.size() == ride and bar.tray().has(drinks.had[-1]))
		step(100)
		game.start(true)
		step(5)
		truth("  in the next district she still has it, its name stands there once, and nothing is on Nagi's tray", drinks.had.size() == ride and bar.fresh == drinks.had[-1] and bar.tray().is_empty() and not game.run.riding)
	await again_aboard()
	hero.spawn(bar.foot + Vector2(-Bar.STANDS, 0))
	var greets := false
	for i in 200:
		step()
		greets = greets or game.people.does("nagi") in ["offer", "wait", "busy", "greet"]
	press(20)
	truth("the fourth ride: Nagi greets her, and there is nothing to take. What she has drunk is still hers: %s" % [drinks.had], drinks.ride == 4 and greets and bar.tray().is_empty() and not bar.open and bar.shown == 0.0 and drinks.had.size() == 3)
	truth("  her plain glasses are on the tray again", not bar.fills(game.people.glasses, game.people.drawn.nagi))
	game.start(true)
	truth("  and after it no name stands in the corner", bar.fresh == "")


## However it ends: nothing of it is left over, and nothing on the train can kill her.
func _ends() -> void:
	var phases := {"the cards are open": [0, 30], "the glass flies to her": [1, 5], "it is in her hand": [1, 14], "it is at her lips": [1, 22], "it is on its way to the corner": [1, 45]}
	for what: String in phases:
		for how: String in ["door", "restart"]:
			drinks.ride = 0
			await again_aboard()
			await fresh()
			if phases[what][0]:
				opens(1)
			press()
			step(phases[what][1])
			var full: float = hero.hp
			var had := drinks.had.duplicate()
			game.start(how == "door")
			step(3)
			var clean := over() and not bar.open and bar.says == "" and bar.menu.shown < 1.0
			if how == "door":
				truth("%s, and she is in the next district: %s" % [what, had], clean and drinks.had == had and had.size() == phases[what][0] and hero.hp == full)
			else:
				truth("  and a new run: nothing is left of it, and nothing in the corner", clean and drinks.had.is_empty() and drinks.taken == "")
	await again_aboard()
	await fresh()
	press()
	game.ride._brakes(game.level.rooms[0], float(game.level.rooms[0].data.rides.speed) / 60.0)
	step(320)
	truth("the train comes to a stand while the cards are open: they stay, and she may still take one", game.ride.stands() and bar.open)
	press()
	truth("  and does", drinks.had.size() == 1)
	await fresh()
	hero.hp = 1.0
	opens(1)
	step(300)
	press()
	step(200)
	truth("with one point of life left, in front of the open cards and with a glass: nothing on the train takes it", hero.hp >= 1.0 and hero.state != Hero.S.DEAD)
	truth("  and a drink is no flask: it gives nothing back by itself", hero.hp == 1.0)
