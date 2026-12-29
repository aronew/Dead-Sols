extends "res://tests/road.gd"
## Kuri's trade on the train (src/forge.gd, src/choice.gd, docs/gold.md): what it costs, that only the key that uses things pays, that she never has to wait, and
## that whatever he has of hers is hers again, however she leaves.
##   godot --headless --path game --fixed-fps 60 res://tests/forge.tscn -- --map=30 --seed=32 --rooms=train --only=none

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


var forge: Forge
var purse: Purse
var both := Both.new()
var lay := Vector2.INF                                    ## where her weapon was drawn a tick ago while he has it,
var jumped := 0.0                                         ## and how far it has gone at most in one tick, with her standing before him


func _ready() -> void:
	Engine.max_fps = 0
	game = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(game)
	game.set_physics_process(false)
	hands = both
	both.walks_on = false
	hands.game = game
	game.bot = hands
	hero = game.hero
	forge = game.road.forge
	purse = game.road.gold.purse
	step(2)
	truth("he is on the train, with his anvil in front of him, and it is he who knows the prices: %s" % [Forge.PRICE], game.run.riding and forge.foot.x > forge.anvil.x and Forge.PRICE == [300, 600])
	await _asked()
	await _pays()
	await _wrong_keys()
	await _runs_past()
	await _at_once()
	await _changes_her_mind()
	await _early()
	await _empty_hands()
	await _walks_off()
	await _second()
	await _in_the_air()
	await _fingers()
	await _devices()
	await _ends()
	await _all()
	truth("whatever he has of hers goes from place to place without a leap, at most %.2f cells in a tick" % jumped, jumped > 0.1 and jumped < 1.4)              # 1.4: she turns round just when it comes to her
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## With all of it drawn as well: what he has of hers never leaps from one place to another.
func step(n := 1) -> void:
	for i in n:
		super(1)
		forge.show_at(1.0)
		var at := forge.pics[0].position / Art.CELL if forge.pics.size() and forge.pics[0].visible and forge.air.visible else Vector2.INF
		if at != Vector2.INF and lay != Vector2.INF and forge.beside(hero.pos):
			jumped = maxf(jumped, at.distance_to(lay))
		lay = at


func arm(gun: bool) -> Arm:
	return hero.gun if gun else hero.sword


## A new beginning in front of his anvil, with so much gold and plain weapons.
func fresh(has: int, plus := [0, 0], off := 0.0) -> void:
	await get_tree().process_frame                              # so many sounds in a single picture, and the engine takes minutes to put them away
	hands.x = 0.0
	alone()
	forge.begin()
	game.people.play("kuri", ["idle"])
	hero.sword.plus = plus[0]
	hero.gun.plus = plus[1]
	step()
	hero.spawn(Vector2(forge.anvil.x - Forge.STANDS + off, forge.foot.y))
	hero.dir = 1.0
	hero.draw_arm(hero.sword)
	purse.has = has
	step(24)


func press(n := 1) -> void:
	hands.take = true
	step(n)


## The key, and then the one that is wanted marked, and with him.
func opens(gun: bool, waits := true) -> void:
	press()
	step(Forge.EARLY + 1)
	if forge.gun != gun:
		push(1.0 if gun else -1.0)
	if waits:
		until(func() -> bool: return forge.held == arm(gun) and forge.how == Forge.THERE and game.people.may("kuri"), 200)


func push(way: float, n := 3) -> void:
	hands.x = way
	step(n)
	hands.x = 0.0
	step(2)


## Everything is hers, and nothing is left with him.
func hers() -> bool:
	return hero.lent == null and forge.held == null and forge.pics.is_empty() and not forge.open


# ------------------------------------------------------------------
func _asked() -> void:
	await fresh(900)
	truth("she stands in front of him: she can ask him, and nothing is open by itself", forge.at_hand and not forge.open and hers())
	var at_once := false
	for i in Forge.NAMED + 40:                                   # who he is comes first, and what the key is for after it
		step()
		at_once = at_once or (forge.shown > 0.3 and int(forge.game.people.told.get("kuri", 0)) < People.TOLD - 8)
	truth("  his name first, then the words, and never both together", forge.shown == 1.0 and not at_once)
	press()
	truth("  the key opens the two cards and costs nothing", forge.open and not forge.gun and purse.has == 900)
	step(60)
	truth("  the marked one is with him, and she holds the other one", forge.held == hero.sword and hero.lent == hero.sword and hero.arm == hero.gun and forge.how == Forge.THERE)
	for from: float in [-Forge.REACH.x + 0.1, Forge.REACH.y - 0.1]:
		await fresh(900, [0, 0], from)
		press()
		var asked := forge.open
		until(func() -> bool: return forge.how == Forge.THERE and forge.held != null, 200)
		truth("  asked from %.1f cells off she takes the last steps herself, and turns to him (%.2f)" % [from, hero.pos.x - forge.anvil.x + Forge.STANDS], asked and forge.held == hero.sword and hero.dir > 0.0 and absf(hero.pos.x - forge.anvil.x + Forge.STANDS) < 1.0)
	await fresh(900, [0, 0], -Forge.REACH.x - 0.5)
	truth("  and from further away he cannot be asked", not forge.at_hand)
	press(3)
	truth("  there the key does nothing with him", not forge.open)
	# whoever runs by is not asked anything, and nothing holds her up
	var ways := []
	for with_him: bool in [true, false]:
		await fresh(900, [0, 0], -9.0)
		if not with_him:
			forge.foot = Vector2(1e6, 0)
		hands.x = 1.0
		var way := []
		var asked := false
		for i in 150:
			step()
			asked = asked or forge.at_hand or forge.shown > 0.0 or forge.open
			way.append(hero.pos)
		ways.append([way, asked])
	truth("she runs past: he asks her nothing, and no step of hers is another one", not ways[0][1] and ways[0][0] == ways[1][0])


func _pays() -> void:
	for gun: bool in [false, true]:
		var n := "the gun" if gun else "the sword"
		for plus in 2:
			var sum: int = Forge.PRICE[plus]
			var a := arm(gun)
			var had := [0, 0]
			had[int(gun)] = plus
			await fresh(sum - 1, had)
			opens(gun)
			truth("%s, step %d: marked, it costs %d" % [n, plus + 1, sum], forge.gun == gun and forge.price(gun) == sum)
			press(3)
			truth("  with one too few she gets nothing and pays nothing, and he is sorry", purse.has == sum - 1 and a.plus == plus and forge.no > 0.5 and forge.open and game.people.does("kuri") == "sorry")
			purse.has = sum
			until(func() -> bool: return forge.how == Forge.THERE and game.people.does("kuri") == "holds", 300)
			press()
			truth("  exactly enough: paid, and nothing is left. The cards close", purse.has == 0 and a.plus == plus + 1 and forge.work >= 0 and not forge.open)
			truth("  until it is done the picture of it says what it was", forge.owes(a) == 1)
			purse.has = 5000
			var k := forge.work
			while hero.lent == a and k < 200:
				press()                                          # and all the while she presses the same key
				k += 1
			truth("  it is back after %d ticks, in her hand, as strong as it is now" % k, k == Forge.HERS and hero.arm == a and hero.sprite.who == a.art and hero.sprite.plus == plus + 1 and forge.owes(a) == 0)
			truth("  the key pressed on all of them has bought nothing more", purse.has == 5000 and not forge.open and hers())
			step(200)
			truth("  and the cards do not open again by themselves", not forge.open and forge.at_hand)
		# as strong as it gets
		var full := [0, 0]
		full[int(gun)] = 2
		await fresh(5000, full)
		press(20)
		truth("%s is ++: the other one is marked, and this one cannot be" % n, forge.open and forge.gun == not gun and forge.price(gun) == 0)
		push(1.0 if gun else -1.0)
		truth("  not even with the key for it", forge.gun == not gun and forge.open)
	await fresh(5000, [2, 2])
	truth("both are ++: he has nothing left to do for her", not forge.at_hand and not forge.open)
	press(3)
	truth("  and the key does nothing", not forge.open and purse.has == 5000)
	await fresh(300, [1, 0])
	press(20)
	truth("only the gun is within her means: it is marked first", forge.open and forge.gun)


## Whatever she presses, only that one key pays.
func _wrong_keys() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	await fresh(5000)
	var at := hero.pos
	opens(false)
	var states := {}
	for i in 240:
		hands.attack = rng.randf() < 0.3
		both.shoot = rng.randf() < 0.3
		both.jump = rng.randf() < 0.3
		step()
		states[hero.state] = 1
	truth("strike, shoot and jump, 240 ticks long: nothing is paid, she stays where she is and does none of it, the cards stay", purse.has == 5000 and forge.open and hero.sword.plus + hero.gun.plus == 0 and states.keys() == [Hero.S.MOVE] and hero.pos.distance_to(at) < 0.1)
	hands.dodge = true
	step()
	truth("the key that dodges leaves the cards, and she does not roll", not forge.open and hero.state == Hero.S.MOVE and purse.has == 5000)
	step(60)
	truth("  and what he had is hers, as it was", hers() and hero.sword.plus == 0 and hero.arm == hero.sword)
	await fresh(5000)
	press()
	for i in Forge.EARLY - 1:
		press()
	truth("the key hammered on: as long as the cards have only just opened it buys nothing", purse.has == 5000 and forge.open)
	for how: String in ["stays down", "is pressed in every tick"]:
		await fresh(2000)
		hands.take = true
		hands.holds = 400 if how == "stays down" else 0
		for t in 400:
			hands.take = hands.take or how != "stays down"
			step()
		hands.holds = 0
		truth("  the key %s for 400 ticks: the cards are open, and nothing is paid" % how, forge.open and purse.has == 2000)
	await fresh(5000)
	press()
	step(Forge.EARLY + 2)
	press(40)
	truth("  and once it does, one of them and not two", purse.has == 4700 and hero.sword.plus + hero.gun.plus == 1)


## The key that shoots elsewhere, pressed all the way while she runs past him: with every rhythm, on the keyboard and on the pad.
func _runs_past() -> void:
	for q: Array in [["on the keyboard, E", "E", "D"], ["on the pad, Y", "Y", "right"]]:
		var wrong := []
		var free := 0
		for every in range(4, 34, 4):
			await fresh(5000, [0, 0], -9.0)
			game.bot = null
			await _does(q[2], true, 1)
			var asked := false
			var shots := 0
			var n := 1
			while hero.pos.x < forge.anvil.x + 9.0 and n < 400:
				var fired: int = hero.gun.get("fired")
				if every == 4:                                      # for comparison: without the key
					await _does(q[2], true, 1)
				else:
					await _does(q[1], n % every < 4, 1)
				asked = asked or forge.open or forge.at_hand
				shots += int(hero.gun.get("fired")) - fired if absf(hero.pos.x - forge.foot.x) < People.CLOSE else 0
				n += 1
			await _does(q[1], false, 1)
			await _does(q[2], false, 1)
			game.bot = hands
			free = n if every == 4 else free
			if asked or purse.has != 5000 or n != free or shots:
				wrong.append([every, asked, purse.has, n, shots])
		truth("she runs past him with a direction held, and %s goes down every 8 to 32 ticks: nothing opens, nothing is paid, no shot at him, and she needs the same %d ticks %s" % [q[0], free, wrong], wrong.is_empty())
		# the direction held on, and she stops nevertheless: at a wall, or because a roll is over
		await fresh(5000, [0, 0], 0.0)
		game.bot = null
		await _does(q[2], true, 1)
		for i in 60:
			hero.pos.x = forge.anvil.x - Forge.STANDS
			hero.vel.x = 0.0
			await _does(q[1], i % 12 < 4, 1)
		truth("  and as long as she holds a direction he is not asked, wherever she is", not forge.open and purse.has == 5000)
		await _does(q[1], false, 1)
		await _does(q[2], false, 1)
		game.bot = hands
	await fresh(5000)
	forge.stood = 0
	press()
	var opened := until(func() -> bool: return forge.open, 30)
	truth("pressed a few ticks before the words are there it still counts", opened)
	shuts_by(1.0)
	truth("  and when she has gone on to the right nothing opens again before she has let go", not forge.open and purse.has == 5000)


func shuts_by(way: float) -> void:
	step(Forge.EARLY)
	hands.x = way
	until(func() -> bool: return not forge.open, 200)
	for i in 12:
		press()
	hands.x = 0.0


## The key that pays is heard at once, and he does not let her wait for it, whatever he is doing.
func _at_once() -> void:
	var most := 0
	var at := ""
	var lost := []
	for what: String in ["idle", "tap", "greet", "sorry"]:
		var long: int = {"idle": 1, "tap": 113, "greet": 77, "sorry": 79}[what]
		for t in range(0, long, 5):
			await fresh(900)
			game.people.play("kuri", [what])
			(game.people.drawn.kuri as InkSprite).seek(t)
			press()
			step(Forge.EARLY + 1)
			press()
			var heard: bool = forge.agreed or forge.work >= 0
			var n := 1
			while purse.has == 900 and n < 200:
				hands.x = 1.0 if n in [2, 3, 4] else 0.0           # and a push to the side changes nothing any more
				step()
				n += 1
			hands.x = 0.0
			step(4)
			if not heard or purse.has != 600 or hero.sword.plus != 1:
				lost.append([what, t, heard, purse.has])
			if n > most:
				most = n
				at = "%s, tick %d" % [what, t]
	truth("whatever he is doing: the key is heard in the same tick, what is marked stays marked, and %d ticks later at most it is paid (%s) %s" % [most, at, lost], lost.is_empty() and most <= 24)


func _changes_her_mind() -> void:
	# marks to and fro, with so many ticks in between
	var wrong := []
	for t in range(1, 40, 2):
		await fresh(900)
		press()
		step(Forge.EARLY + t)
		for i in 5:
			push(1.0 if not forge.gun else -1.0, 2)
			step(t)
		var gun := forge.gun
		if not until(func() -> bool: return forge.held == arm(gun) and forge.how == Forge.THERE, 200) or not gun or hero.lent != hero.gun or hero.arm != hero.sword or purse.has != 900:
			wrong.append(t)
	truth("she marks the one and the other, with 1 to 39 ticks in between: he has the marked one, and she the other %s" % [wrong], wrong.is_empty())
	# pays at once, before it is with him
	wrong.clear()
	for t in range(0, 30):
		await fresh(900)
		press()
		step(Forge.EARLY + 1)
		hands.x = 1.0
		step(2)
		hands.x = 0.0
		step(1 + t)
		press()
		until(func() -> bool: return hers() and forge.work < 0, 300)
		if hero.gun.plus != 1 or hero.sword.plus != 0 or purse.has != 600 or hero.arm != hero.gun:
			wrong.append([t, hero.gun.plus, hero.sword.plus, purse.has])
	truth("the key, 1 to 30 ticks after the other card is marked: that one is worked on, and paid once %s" % [wrong], wrong.is_empty())
	# walks on, by pushing
	for way: float in [-1.0, 1.0]:
		wrong.clear()
		for t in range(0, 60, 2):
			await fresh(900)
			press()
			step(1 + t)
			hands.x = way
			var from := hero.pos.x
			step(Forge.WALKS + 40)
			if not hers() or purse.has != 900 or (hero.pos.x - from) * way < 1.5 or hero.sword.plus + hero.gun.plus > 0:
				wrong.append([t, hero.pos.x - from, purse.has])
			hands.x = 0.0
		truth("she just walks on to the %s, after 1 to 60 ticks: the cards let her go, and everything is hers %s" % ["right" if way > 0.0 else "left", wrong], wrong.is_empty())


## She reaches for it before it is ready.
func _early() -> void:
	for gun: bool in [false, true]:
		var wrong := []
		for t in range(2, Forge.HERS):
			await fresh(300)
			opens(gun)
			press()
			while forge.work < t:
				step()
			hands.attack = not gun
			both.shoot = gun
			step(2)
			var a := arm(gun)
			if hero.arm != a or a.plus != 1 or not hers() or hero.sprite.who != a.art or purse.has != 0:
				wrong.append([t, hero.arm.name, a.plus, hero.state])
			until(func() -> bool: return forge.work < 0, 100)
			if not hers():
				wrong.append(t)
		truth("%s: pressed on any of the ticks 2 to %d it is hers at once, with + %s" % ["shoot" if gun else "strike", Forge.HERS - 1, wrong], wrong.is_empty())


## Her sword is with him, and she runs on: her hands are empty and the gun is on her back. A shot brings it out at once.
func _empty_hands() -> void:
	await fresh(300)
	opens(false)
	press()
	hands.x = 1.0
	var ran := 0
	var held_out := 0
	while hero.lent == hero.sword and forge.work < Forge.OFF:
		step()
		if hero.grounded and hero.sprite.clip.name in ["run_start", "run"]:
			ran += 1
			held_out += int(not hero.slung or hero.sprite.who != "hero" or not hero.sprite.gone)
	truth("she runs on while he has her sword: in %d ticks she holds the gun out in %d" % [ran, held_out], ran > 20 and held_out == 0)
	var fired: int = hero.gun.fired
	both.shoot = true
	step(4)
	truth("  she shoots: it is in her hands at once, and he goes on", hero.gun.fired > fired and not hero.slung and hero.sprite.who == hero.gun.art and not hero.sprite.gone and hero.lent == hero.sword)
	hands.x = 0.0
	until(func() -> bool: return forge.work < 0, 100)
	truth("  and her sword is hers, with +", hers() and hero.sword.plus == 1)


## It never holds her up.
func _walks_off() -> void:
	for gun: bool in [false, true]:
		for way: float in [-1.0, 1.0]:
			var wrong := []
			for t in range(0, Forge.OVER, 1):
				await fresh(300)
				opens(gun)
				press()
				step(t)
				hands.x = way
				var from := hero.pos.x
				var busy := false
				for i in 90:
					if i == 14:
						hands.dodge = true
					busy = busy or (forge.work == Forge.HERS - 1 and hero.state == Hero.S.DODGE)
					step()
					if i == 6 and absf(hero.pos.x - from) < 0.3:
						wrong.append("held up at %d" % t)
				if not hers() or arm(gun).plus != 1 or purse.has != 0 or (hero.arm != arm(gun) and not busy and not (gun and hero.arm == hero.sword)):      # in the middle of a roll it goes onto her back, and so does a gun while she runs in here
					wrong.append([t, hero.lent, arm(gun).plus, hero.arm.name])
				hands.x = 0.0
			truth("she runs off to the %s and rolls, on any of the %d ticks after she has paid for the %s: it comes after her %s" % ["right" if way > 0.0 else "left", Forge.OVER, "gun" if gun else "sword", wrong], wrong.is_empty())


## The second at once after the first.
func _second() -> void:
	await fresh(1800)
	var ticks := 0
	for k in 4:
		until(func() -> bool:
			hands.take = forge.at_hand and not forge.open
			return forge.open, 300)
		step(Forge.EARLY + 1)
		if forge.gun != (k >= 2):
			push(1.0 if k >= 2 else -1.0)
		press()
		until(func() -> bool: return forge.work >= 0, 60)
		ticks += 1
	until(func() -> bool: return forge.work < 0 and hers(), 300)
	truth("four steps one after the other, as fast as he can: both are ++, and 1800 are gone", hero.sword.plus == 2 and hero.gun.plus == 2 and purse.has == 0 and hers())


## The key again while the one she has just marked is still in the air: paid as soon as it lies in his hands, also when she walks on meanwhile.
func _in_the_air() -> void:
	var wrong := []
	for walks: bool in [false, true]:
		for n in range(1, 30):
			await fresh(900)
			opens(false)
			hands.x = 1.0                                       # the gun is marked
			step(2)
			hands.x = 0.0
			step(n)
			press()
			var had := purse.has
			if walks:
				hands.x = 1.0
			until(func() -> bool: return not forge.open, 60)
			hands.x = 0.0
			until(func() -> bool: return hers(), 200)
			if [purse.has, hero.gun.plus, hero.sword.plus] != [600, 1, 0] or not hers():
				wrong.append([walks, n, had, purse.has, hero.gun.plus, hero.sword.plus])
	truth("she pays 1 to 29 ticks after she has marked the other one, and stays or walks on: it is that one, once %s" % [wrong], wrong.is_empty())


func _fingers() -> void:
	var was := Pad.holding
	Pad.holding = "touch"
	await fresh(900)
	step(30)
	game.hud._process(1.0 / 60.0)
	game.road.tapped(forge.words.get_center(), true)
	truth("a finger on the words opens the cards", forge.open)
	step(20)
	truth("  there are two of them", forge.choice.boxes.size() == 2 or DisplayServer.get_name() == "headless")
	if forge.choice.boxes.size() < 2:                           # nothing is drawn without a screen
		forge.choice.boxes = [Rect2(100, 200, 400, 300), Rect2(520, 200, 400, 300)]
	var cards := forge.choice.boxes
	step(10)
	game.road.tapped(cards[1].get_center(), true)
	truth("  on the other one: it is marked, and nothing is paid", forge.gun and purse.has == 900)
	game.road.tapped(cards[1].get_center(), false)
	truth("  a click never pays", purse.has == 900 and forge.open)
	step(40)
	game.road.tapped(cards[1].get_center(), true)
	step(30)
	truth("  on the marked one: paid", purse.has == 600 and hero.gun.plus == 1)
	await fresh(900)
	press(30)
	game.road.tapped(Vector2(60, 900), true)
	truth("  beside them: she leaves it", not forge.open and purse.has == 900)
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
		_:                                                      # the stick, never quite still
			var m := InputEventJoypadMotion.new()
			m.axis = JOY_AXIS_LEFT_X
			m.axis_value = ({"right": 1.0, "left": -1.0}[what] as float) if down else 0.08
			Input.parse_input_event(m)
	Input.flush_buffered_events()
	for i in n:
		await get_tree().physics_frame
		step()


func _devices() -> void:
	for q: Array in [["on the keyboard", "E", "D", "A", "K"], ["on the pad", "Y", "right", "left", "B"]]:
		await fresh(650)
		game.bot = null
		await _does(q[1], true, 3)
		await _does(q[1], false, 30)
		var opened := forge.open and not forge.gun
		await _does(q[2], true, 5)
		await _does(q[2], false, 30)
		var chosen := forge.gun and forge.held == hero.gun
		await _does(q[4], true, 3)
		await _does(q[4], false, 40)
		truth("%s: %s opens it, %s marks the other one, %s leaves it. Nothing is paid, and she does not roll" % [q[0], q[1], q[2], q[4]], opened and chosen and hers() and purse.has == 650 and hero.state == Hero.S.MOVE)
		await _does(q[1], true, 3)
		await _does(q[1], false, 20)
		await _does(q[2], true, 5)
		await _does(q[2], false, 30)
		await _does(q[3], true, 5)
		await _does(q[3], false, 30)
		await _does(q[1], true, 3)
		await _does(q[1], false, 3)
		var paid := purse.has
		await _does(q[2], true, 80)
		await _does(q[2], false, 3)
		truth("  there and back again, and once more %s: 300 for the sword, and with the way she goes held down she is gone, %.1f cells on, and has it" % [q[1], hero.pos.x - forge.anvil.x], paid == 350 and purse.has == 350 and hero.sword.plus == 1 and hero.gun.plus == 0 and hers() and hero.pos.x > forge.anvil.x + 4.0)
		game.bot = hands


## The train slows down although she is not that far yet.
func _brakes() -> void:
	if game.ride.brakes < 0:
		game.ride._brakes(game.level.rooms[0], float(game.level.rooms[0].data.rides.speed) / 60.0)


## However she leaves: it is hers.
func _ends() -> void:
	var phases := {"the cards have opened": [2, false], "it is on its way to him": [8, false], "he looks at it": [60, false], "she has paid": [1, true], "it lies on the anvil": [20, true], "it flies to her": [50, true]}
	for what: String in phases:
		for how: String in ["door", "restart", "the train brakes"]:
			await fresh(300)
			if phases[what][1]:
				opens(false)
				press()
				step(phases[what][0])
			else:
				press()
				step(phases[what][0])
			var paid: bool = phases[what][1]
			match how:
				"door":
					game.start(true)
					truth("%s, and she is in the next district: her sword is hers%s" % [what, ", with +" if paid else ""], hers() and hero.sword.plus == int(paid) and hero.arm in [hero.sword, hero.gun] and purse.has == (0 if paid else 300))
				"restart":
					game.start(false)
					truth("  and a new run: both are plain, and nothing is left with him", hers() and hero.sword.plus == 0 and hero.lent == null)
				"the train brakes":
					_brakes()
					step(320)
					truth("  and the train comes to a stand meanwhile: he goes on", game.ride.stands() and (hers() and hero.sword.plus == 1 if paid else forge.open and forge.held == hero.sword))
			if how != "the train brakes":
				game.run.riding = false
				game.start(true, true)
				await get_tree().process_frame
				step(3)
				if not game.run.riding:
					truth("  she is on a train again", false)
					return
	# through the door of the train itself while it lies on the anvil
	for t: int in [2, 20, 40, 50]:
		await fresh(300)
		_brakes()
		until(func() -> bool: return game.ride.open >= 1.0, 600)
		opens(false)
		press()
		step(t)
		hero.pos.x += -game.ride.past() - 1.0
		hero.last = hero.pos
		hands.x = 1.0
		var next := until(func() -> bool: return not game.run.riding, 900)
		hands.x = 0.0
		truth("out through the red door %d ticks after she has paid: her sword is hers, with +" % t, next and hers() and hero.sword.plus == 1 and hero.lent == null)
		await get_tree().process_frame
		game.start(true, true)
		step(3)
	await fresh(300)
	opens(false)
	press(9)
	hero.take_up("giant", true)                                 # out of a case, or by a trick of the test: anyhow, another thing
	step(90)
	truth("she takes another sword meanwhile: that one has no +", hero.lent == null and hero.sword.name == "giant" and hero.sword.plus == 0 and hero.arm == hero.sword)
	hero.take_up("katana", true)


func _all() -> void:
	for n: String in Arm.SWORDS + Arm.GUNS:
		var gun: bool = n in Arm.GUNS
		hero.take_up(n, true)
		await fresh(900)
		var a := arm(gun)
		var ok := a.name == n
		for k in 2:
			until(func() -> bool: return forge.at_hand, 200)
			opens(gun)
			press()
			until(func() -> bool: return forge.work < 0 and hers(), 200)
			ok = ok and a.plus == k + 1 and hero.arm == a and hero.sprite.who == a.art
		truth("%s: + and ++" % n, ok and purse.has == 0)
		await get_tree().process_frame
