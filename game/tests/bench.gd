extends "res://tests/road.gd"
## The smith's workbench before the train (src/bench.gd, docs/gold.md): what it costs, how long it takes, and that she never has to wait for it.
##   godot --headless --path game --fixed-fps 60 res://tests/bench.tscn -- --map=30 --seed=32

class Both extends Hands:
	var shoot := false                                    ## the key that shoots and nothing else

	func fill(pad: Pad) -> void:
		super(pad)
		pad.shoot = pad.shoot or shoot
		shoot = false


var bench: Bench
var purse: Purse


func _ready() -> void:
	Engine.max_fps = 0
	game = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(game)
	game.set_physics_process(false)
	hands = Both.new()
	hands.game = game
	game.bot = hands
	hero = game.hero
	bench = game.road.bench
	purse = game.road.gold.purse
	truth("there is one bench in a district, on the platform before the train, and it has a spot for her sword and one for her gun", bench.spots.size() == 2 and bench.spots.all(func(s: Bench.Spot) -> bool: return s.room.role == "train") and bench.spots[0].gun != bench.spots[1].gun)
	_pays()
	_early()
	_runs()
	_both()
	await _ends()
	await _all()
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


func spot(gun: bool) -> Bench.Spot:
	return bench.spots.filter(func(s: Bench.Spot) -> bool: return s.gun == gun)[0]


## A new beginning beside one of the two spots, with so much gold and plain weapons.
func fresh(gun: bool, has: int) -> void:
	hands.x = 0.0
	alone()
	bench.begin()
	var s := spot(gun)
	hero.sword.plus = 0
	hero.gun.plus = 0
	put(s.room, s.at.x - s.room.at.x, s.at.y - s.room.at.y)
	hero.draw_arm(hero.sword)
	purse.has = has
	step(40)


func press(n := 1) -> void:
	hands.take = true
	step(n)


func _pays() -> void:
	for gun: bool in [false, true]:
		var n := "the gun" if gun else "the sword"
		fresh(gun, 299)
		var s := spot(gun)
		var a: Arm = hero.gun if gun else hero.sword
		truth("%s: + is offered for 300" % n, bench.at_hand == s and bench.price(s) == 300)
		press(3)
		truth("  with 299 she gets nothing and pays nothing", purse.has == 299 and a.plus == 0 and hero.lent == null)
		purse.has = 950
		step(40)
		hero.draw_arm(a)
		press()
		step()
		truth("  with 950 she has 650 left, and holds the other one meanwhile", purse.has == 650 and hero.lent == a and hero.arm != a)
		truth("  %d plates, all of them on the bed before the hammer falls" % s.gold.size(), s.gold.all(func(q: Array) -> bool: return q[0] + Bench.LANDS < Bench.FALLS))
		var from := s.t
		var on_back := 0
		var k := 0
		while hero.lent == a and k < 200:
			on_back += int(hero.worn.visible and hero.worn.what == a.name)
			press()                                              # and all the while she presses the same key
			k += 1
		truth("  it is back after %d ticks, and did not hang on her back meanwhile" % (from + k), from + k == Bench.HERS and on_back == 0)
		truth("  in the same tick it is in her hand, with +", hero.arm == a and a.plus == 1 and hero.sprite.who == a.art and hero.sprite.plus == 1)
		truth("  the key pressed on all %d ticks has bought nothing more" % k, purse.has == 650)
		until(func() -> bool: return bench.at_hand == s, 200)
		truth("  then ++ is offered for 600", bench.price(s) == 600)
		press()
		step(120)
		truth("  and is hers for it, 50 are left", purse.has == 50 and a.plus == 2 and hero.arm == a and hero.sprite.plus == 2)
		purse.has = 5000
		press(3)
		truth("  after that there is nothing more to buy", bench.at_hand == s and bench.price(s) == 0 and purse.has == 5000 and hero.lent == null)


## She reaches for it before it is ready.
func _early() -> void:
	for gun: bool in [false, true]:
		var wrong := []
		var from := 2 if gun else 1                                # the tick after the press belongs to the key that pays, which shoots elsewhere
		for t in range(from, Bench.HERS):
			fresh(gun, 300)
			var a: Arm = hero.gun if gun else hero.sword
			hero.draw_arm(a)
			press()
			var s := spot(gun)
			while s.t < t:
				step()
			hands.attack = not gun
			(hands as Both).shoot = gun
			step(2)
			if hero.arm != a or a.plus != 1 or hero.lent != null or not s.gone or hero.sprite.who != a.art or purse.has != 0:
				wrong.append([t, hero.arm.name, a.plus, hero.state])
		truth("%s: pressed on any of the ticks %d to %d it is hers at once, with + %s" % ["shoot" if gun else "strike", from, Bench.HERS - 1, wrong], wrong.is_empty())


## It never holds her up: the same way as without it, tick by tick.
func _runs() -> void:
	var ways := []
	for pays: bool in [false, true]:
		var way := []
		fresh(false, 300)
		hero.dir = 1.0
		hands.take = pays
		hands.x = 1.0
		for i in 70:
			if i == 20:
				hands.dodge = true
			step()
			way.append(hero.pos - spot(false).at)
		hands.x = 0.0
		ways.append(way)
		if pays:
			truth("she runs on and rolls from the tick she pays: it is in her hand %.1f cells further on" % (hero.pos.x - spot(false).at.x), hero.lent == null and hero.sword.plus == 1 and hero.arm == hero.sword)
	var far := 0.0
	for i in ways[0].size():
		far = maxf(far, (ways[0][i] as Vector2).distance_to(ways[1][i]))
	truth("  and no step of hers differs from the same run without it (%.5f)" % far, far < 0.0001)


## The sword is paid, and before she has it the gun too.
func _both() -> void:
	fresh(false, 600)
	press(11)
	hero.pos = spot(true).at
	hero.last = hero.pos
	step(3)
	press(3)
	truth("both are paid: she has the sword back, with +, and he has the gun", hero.lent == hero.gun and hero.arm == hero.sword and hero.sword.plus == 1 and purse.has == 0)
	step(80)
	truth("  and then both are hers, with +", hero.lent == null and hero.gun.plus == 1 and hero.sword.plus == 1)


func _ends() -> void:
	fresh(false, 300)
	press(9)
	game.start(true)
	truth("a train takes her to the next district meanwhile: it is with her, with +", hero.lent == null and hero.sword.plus == 1)
	fresh(false, 300)
	press(9)
	hero.take_up("giant", true)                                 # out of a case, or by a trick of the test: anyhow, another thing
	step(70)
	truth("she takes another sword meanwhile: that one has no +", hero.lent == null and hero.sword.name == "giant" and hero.sword.plus == 0 and hero.arm == hero.sword)
	hero.take_up("katana", true)
	fresh(false, 300)
	press(9)
	hero.hurt(9999.0, 1.0, hero.pos)
	for i in 700:
		seen()
		if hero.state != Hero.S.DEAD and game.ending == 0:
			break
	truth("she falls meanwhile: a new run begins without it", hero.lent == null and hero.sword.plus == 0 and hero.sword.name == "katana" and purse.has == 0)
	await get_tree().process_frame


func _all() -> void:
	for n: String in Arm.SWORDS + Arm.GUNS:
		var gun: bool = n in Arm.GUNS
		hero.take_up(n, true)
		fresh(gun, 900)
		var a: Arm = hero.gun if gun else hero.sword
		hero.draw_arm(a)
		var ok := a.name == n
		for k in 2:
			press(2)
			until(func() -> bool: return hero.lent == null, 200)
			ok = ok and a.plus == k + 1 and hero.arm == a and hero.sprite.who == a.art
			step(80)
		truth("%s: + and ++" % n, ok and purse.has == 0)
		await get_tree().process_frame
