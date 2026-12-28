extends "res://tests/gold.gd"
## Every blow of her nine weapons as they are, with + and with ++, tick by tick, and the books of a whole run: what she has, what each thing is worth, that
## nothing she has paid for is ever lost, and that nothing comes to her for nothing.
##   godot --headless --path game --fixed-fps 60 res://tests/purse.tscn -- --map=30 --seed=32
##   ... --part=blows,shots               only these: blows, shots, guards, foes, books, keys, moments, ends, rare, seen, wild, maps
## rare is what hardly ever happens, seen what she sees while it does. All of them together take about four minutes, each one alone less than one.

const LIFE := 1000000.0
const HARDER := [1.0, 1.2, 1.4]          ## what was agreed: plain, + and ++
const EXACT := 0.00001                   ## so little a blow may differ from what it should be, as a share of it
const TABLE := {"drone": 5, "tech": 10, "archer": 10, "wire": 10, "riot": 20, "press": 25, "cantor": 10, "after": 15, "runner": 20, "marshal": 30, "orb": 10, "duelist": 15, "bailiff": 30,
	"clerk": 30, "spare": 10, "thug": 15, "ronin": 20, "rack": 30, "widow": 15, "ferryman": 15, "porter": 25, "keeper": 30}      ## what was agreed for each of them. Not read from the game
const EVERY := ["blows", "shots", "guards", "foes", "books", "keys", "moments", "ends", "rare", "seen", "wild", "maps"]
const QUIET := 45                        ## when nothing has happened for so many ticks, nothing more will
## What she does with a sword, or with a gun: how far away he stands, how high above the floor she begins, and for how many ticks it is watched at most.
const CUTS := {"round": [1.8, 0.0, 500], "held": [1.8, 0.0, 500], "rush": [4.6, 0.0, 300], "air": [1.8, 0.0, 300], "slam": [1.8, 0.0, 300], "high slam": [1.4, 8.0, 300], "late roll": [2.2, 0.0, 500],
	"one": [1.8, 0.0, 300], "two": [1.8, 0.0, 300]}
const SHOTS := {
	"laser": {"taps": [6.0, 0.0, 200], "two lamps": [6.0, 0.0, 120], "three lamps": [6.0, 0.0, 120], "four lamps": [6.0, 0.0, 140], "all lamps": [6.0, 0.0, 160], "in the air": [3.0, 3.0, 160], "late roll": [2.2, 0.0, 300]},
	"smg": {"taps": [6.0, 0.0, 120], "held": [6.0, 0.0, 200], "runs": [6.8, 0.0, 40], "over her shoulder": [-3.0, 0.0, 120], "slide": [8.0, 0.0, 90], "somersault": [3.0, 0.0, 120], "in the air": [5.0, 0.0, 90], "late roll": [2.2, 0.0, 300]},
	"double": {"taps": [1.7, 0.0, 120], "held": [1.7, 0.0, 160], "far": [3.4, 0.0, 60], "in the air": [0.3, 4.2, 120], "late roll": [2.2, 0.0, 300]},
}


class All extends Hands:
	var once := {}                       ## what goes down in the next tick, as the pad calls it,
	var down := {}                       ## and what stays down

	func fill(pad: Pad) -> void:
		super(pad)
		for k: String in once:
			pad.set(k, true)
		once.clear()
		for k: String in down:
			pad.set(k, true)


class Try:
	var weapon := ""
	var way := ""
	var over := false                    ## she has done what she wanted to do
	var said := {}                       ## the moves in which something was hit
	var all := []                        ## [tick, what it cost him, or the wall, what it cost his shield, what it gave back to her]


var keys := All.new()
var from := Vector2.ZERO                 ## where she stands when a weapon is tried


func _ready() -> void:
	part = PackedStringArray(EVERY)
	hands = keys
	await super()


# ------------------------------------------------------------------ her weapons
func _place() -> void:
	game.start()
	alone()
	var r: Room = level.rooms.filter(func(q: Room) -> bool: return q.bare() == "station")[0]
	from = r.out(14.0, 17.0)
	step(60)


## Presses this key on these ticks.
func _taps(t: int, on: Array, what := "attack") -> void:
	if t in on:
		keys.once[what] = true


func _cuts(q: Try, t: int, m: Mob) -> void:
	match q.way:
		"one": _taps(t, [1])
		"two": _taps(t, [1, 9])
		"round":
			q.over = q.over or (hero.state == Hero.S.ATTACK and hero.swing == hero.sword.chain[-1])
			hero.attack_buf = 0 if q.over else hero.attack_buf
			if t % 3 == 1 and not q.over:
				keys.once.attack = true
		"held":
			_taps(t, [1])
			keys.down = {attack_held = true} if t < 150 else {}
		"rush":
			_taps(t, [1], "dodge")
			_taps(t, [13])
		"air":
			_taps(t, [1], "jump")
			keys.down = {jump_held = true} if t < 20 else {}
			_taps(t, [6, 16])
		"slam", "high slam":
			var at := 17 if q.way == "slam" else 3
			if q.way == "slam":
				_taps(t, [1], "jump")
				keys.down = {jump_held = true} if t < 16 else {}
			keys.y = 1.0 if t >= at - 1 and t < at + 3 else 0.0
			_taps(t, [at])
		"late roll": _rolls(q, m, "attack")


func _shoots(q: Try, t: int, m: Mob) -> void:
	var gun := hero.gun
	match q.way:
		"taps": _taps(t, [1, 7, 14, 40, 47, 80], "shoot")
		"two lamps", "three lamps", "four lamps", "all lamps":
			var many: int = ["", "", "two lamps", "three lamps", "four lamps", "all lamps"].find(q.way)
			_taps(t, [1], "shoot")
			q.over = q.over or gun.get("fill") >= many
			keys.down = {} if q.over else {shoot_held = true}
		"held":
			_taps(t, [1], "shoot")
			keys.down = {shoot_held = true} if t < 130 else {}
		"runs", "over her shoulder":
			keys.x = 1.0
			keys.down = {shoot_held = true}
		"slide":
			_taps(t, [1], "dodge")
			keys.x = 1.0 if t < 3 else 0.0
			keys.down = {shoot_held = true} if t < 24 else {}
		"somersault":
			_taps(t, [1, 16], "jump")
			keys.down = {jump_held = true, shoot_held = true} if t >= 16 and t < 40 else {jump_held = true} if t < 14 else {}
		"far": _taps(t, [1], "shoot")
		"in the air":
			if gun.name == "smg":
				_taps(t, [1], "jump")
			_taps(t, [2, 16] if gun.name == "double" else [2], "shoot")
			keys.down = {shoot_held = true} if gun.name != "double" and t < 30 else {}
		"late roll": _rolls(q, m, "shoot")


## He strikes at her, she rolls through him at the last moment, and then she strikes back.
func _rolls(q: Try, m: Mob, what: String) -> void:
	keys.x = 0.0
	if hero.edge == 0 and not q.over:
		if m.state not in ["chase", "windup", "strike"]:
			m.go("chase", "walk")
		m.cooldown = 0
		m.global_cd = 0
		m.threat = 5.0
		if m.state == "windup" and m.danger()[0] <= 9 and hero.state == Hero.S.MOVE:
			keys.once.dodge = true
			keys.x = 1.0
		return
	if q.over:
		return
	var d := m.pos.x - hero.pos.x
	if hero.state != Hero.S.MOVE:
		return
	if what == "shoot" and (absf(d) > 1.6 or hero.dir != signf(d)):
		keys.x = signf(d)
		return
	keys.once[what] = true
	q.said["critically"] = true
	q.over = true


## One try from the same beginning: the same place, the same dice, a weapon nobody has used yet.
func _try(weapon: String, way: String, plus: int, who: String) -> Try:
	var q := Try.new()
	q.weapon = weapon
	q.way = way
	var gun: bool = weapon in Arm.GUNS
	var how: Array = SHOTS[weapon][way] if gun else CUTS[way]
	keys.x = 0.0
	keys.y = 0.0
	keys.down = {}
	alone()
	for w: Barrier in game.walls:
		w.gone()
	game.walls.clear()
	game.cuts.clear()
	game.gore.clear()
	(hero.gun if gun else hero.sword).plus = -1                 # whatever she has, this is another one
	hero.take_up(weapon, true, true, plus)
	var a := hero.gun if gun else hero.sword
	hero.spawn(from)
	hero.draw_arm(a)
	hero.dir = 1.0
	game.cam = game._cam_goal()
	step(12)
	var m: Mob = null
	var w: Barrier = null
	if who == "wall":
		w = Barrier.call_up(game, null, floori(from.x + minf(how[0], 6.0)), from.y, 1.0, 1)
		w.shuts()
		w.life = LIFE
	else:
		m = game.make("tech" if who in ["heavy", "light"] else who, from + Vector2(how[0], 0))
		m.hp = LIFE
		m.hp_max = LIFE
		m.dir = -1.0
		if who != "light":
			m.heavy = 1000.0
	hero.pos.y -= how[1]
	hero.last = hero.pos
	hero.fall_from = hero.pos.y
	hero.grounded = how[1] == 0.0
	hero.edge = 0
	hero.combo = 0
	hero.air_swings = 0
	hero.dodge_wait = 0
	game.ticks = 0
	game.frozen = 0
	game.slow_left = 0
	game.acc = 0.0
	seed(11)
	game.rng.seed = 11
	var was := 0.0
	var quiet := 0
	for t in range(1, how[2] + 1):
		if m and way != "late roll" or m and (hero.edge > 0 or q.over):
			m.go("rest", "idle")
			m.cooldown = 99
			m.threat = 0.0
		if who == "riot":                                      # his shield is as good as new in every tick, and turned to her
			m.dir = -1.0
			m.set("guard", LIFE)
		hero.hp = 40.0
		hero.rally = 100.0
		hero.safe = 9 if way != "late roll" or q.over else 0
		if gun:
			_shoots(q, t, m)
		else:
			_cuts(q, t, m)
		step()
		var cost: float = LIFE - (w.life if w else m.hp) - was
		var shield: float = LIFE - m.get("guard") if who == "riot" else 0.0
		if shield > LIFE * 0.5:                                 # it is torn aside: then it begins again with what it has
			q.said["torn aside"] = true
			shield = 0.0
		was += cost
		if cost != 0.0 or shield != 0.0 or hero.hp != 40.0:
			q.all.append([t, cost, shield, hero.hp - 40.0])
			var name: String = hero.swing if hero.state == Hero.S.ATTACK else "slam" if hero.state in [Hero.S.SLAM, Hero.S.SLAM_LAND] else "cut" if hero.state == Hero.S.CUT else ""
			if name:
				q.said[name] = true
			quiet = 0
		quiet = 0 if hero.state != Hero.S.MOVE or keys.down or keys.x != 0.0 or t < 20 or way == "late roll" and not q.over else quiet + 1
		if quiet > QUIET:
			break
	return q


## The same three times: plain, + and ++. Every blow on the same tick, each exactly so much harder, and what each gives back to her is the same.
func _three(weapon: String, way: String, who := "heavy") -> Try:
	var all: Array[Try] = []
	for plus in 3:
		all.append(_try(weapon, way, plus, who))
	var plain := all[0]
	var wrong := []
	var sum := [0.0, 0.0, 0.0]
	var back := 0.0
	var shield := 0.0
	for plus in 3:
		if all[plus].all.size() != plain.all.size():
			wrong.append("%d blows, not %d, with %s" % [all[plus].all.size(), plain.all.size(), "+".repeat(plus)])
			continue
		for i in plain.all.size():
			var a: Array = plain.all[i]
			var b: Array = all[plus].all[i]
			sum[plus] += b[1] + b[2]
			shield += a[2] if plus == 0 else 0.0
			back += a[3] if plus == 0 else 0.0
			if a[0] != b[0] or absf(b[1] - a[1] * HARDER[plus]) > EXACT * maxf(a[1], 1.0) or absf(b[2] - a[2] * HARDER[plus]) > EXACT * maxf(a[2], 1.0) or absf(b[3] - a[3]) > EXACT:
				wrong.append([plus, a, b])
	truth("%s, %s%s: %d times, %.1f in all%s, %.4f and %.4f times as hard, %.2f back each time%s" % [weapon, way, {"heavy": "", "wall": " against a wall"}.get(who, " against somebody " + who if who == "light" else " against a shield"), plain.all.size(), sum[0],
			", %.1f of it to the shield%s" % [shield, ", and it is torn aside" if plain.said.has("torn aside") else ""] if who == "riot" else "", sum[1] / maxf(sum[0], 0.001), sum[2] / maxf(sum[0], 0.001), back,
			"" if wrong.is_empty() else " " + str(wrong.slice(0, 4))], wrong.is_empty() and plain.all.size() > 0)
	return plain


func _blows() -> void:
	_place()
	for n: String in Arm.SWORDS:
		var said := {}
		var least := 0.0
		for way: String in CUTS:
			if way in ["one", "two"] and n != "long":              # that one opens one cut, or two of them, in another way than all of them
				continue
			var q := _three(n, way)
			said.merge(q.said)
			var most: float = q.all.reduce(func(b: float, e: Array) -> float: return maxf(b, e[1]), 0.0)
			if way == "slam":
				least = most
			elif way == "high slam":
				truth("  from high above it is the great one: %.0f, not %.0f" % [most, least], most > least * 1.5)
		said.merge(_three(n, "round", "light").said)
		var wants: Array = Array(Arm.known(n).chain) + Array(Arm.known(n).air) + ["rush", "slam", "cut"]
		if n == "giant":
			wants.erase("atk3")                                 # that one is only the leap to her last blow, which is a slam
		var not_seen := wants.filter(func(k: String) -> bool: return not said.has(k))
		truth("%s: every move there is has hit him: %s %s" % [n, said.keys(), "" if not_seen.is_empty() else "but not %s" % str(not_seen)], not_seen.is_empty())


func _shots() -> void:
	_place()
	for n: String in Arm.GUNS:
		for way: String in SHOTS[n]:
			_three(n, way)


func _guards() -> void:
	_place()
	for n: String in Arm.SWORDS + Arm.GUNS:
		for who: String in ["riot", "wall"]:
			for way: String in (["round", "rush", "air", "slam"] if n in Arm.SWORDS else ["held"] if n != "laser" else ["all lamps"]):
				_three(n, way, who)


## Everybody there is, struck once in five ways while he stands about: a blow, a great one, a critical one, one shot, a saw. Some have a rule of their own for what a
## blow costs them, and it goes by its strength; but nobody is ever hurt less by a better weapon, and what it gives back to her does not change.
func _foes() -> void:
	_place()
	Art.call_for(TABLE.keys(), true)
	var a := hero.sword
	for kind: String in TABLE:
		var own := []
		var bad := []
		for how: String in ["blow", "great", "critical", "shot", "saw"]:
			for side: float in [1.0, -1.0]:                      # from the front, and from behind
				var got := []
				for plus in 3:
					alone()
					for w: Barrier in game.walls:
						w.gone()
					game.walls.clear()
					var m: Mob = game.make(kind, from + Vector2(2.0, 0))
					m.hp = LIFE
					m.hp_max = LIFE
					m.dir = -side
					hero.spawn(from)
					hero.hp = 40.0
					hero.rally = 100.0
					game.rng.seed = 11
					seed(11)
					a.plus = plus
					var area := m.box().grow(0.1)
					match how:
						"blow": game.strike(area, 30.0, side, 0.0, {}, 0.0, false, false, a)
						"great": game.strike(area, 30.0, side, 0.0, {}, 0.0, false, true, a)
						"critical": game.strike(area, 30.0, side, 0.0, {}, 0.0, true, false, a)
						"shot": game.shot(Vector2(area.get_center().x - side * (area.size.x * 0.5 + 0.5), area.get_center().y), area.get_center(), 30.0, 0.0, false, a)
						"saw": game.saw(area, 30.0, side, 1.0, a)
					got.append([LIFE - m.hp, hero.hp - 40.0])
				if range(3).any(func(i: int) -> bool: return absf(got[i][0] - got[0][0] * HARDER[i]) > 0.001):
					own.append("%s %s %.1f %.1f %.1f" % [how, "from behind" if side < 0.0 else "", got[0][0], got[1][0], got[2][0]])
				if got[1][0] < got[0][0] - 0.001 or got[2][0] < got[1][0] - 0.001 or got[1][1] != got[0][1] or got[2][1] != got[0][1]:
					bad.append([how, side, got])
		truth("%s: %s" % [kind, "each blow exactly so much harder" if own.is_empty() else "his own rule, " + ", ".join(own)] + ("" if bad.is_empty() else " " + str(bad)), bad.is_empty())
	a.plus = 0
	alone()


# ------------------------------------------------------------------ what she has paid for
func _spot(gun: bool) -> Bench.Spot:
	return game.road.bench.spots.filter(func(s: Bench.Spot) -> bool: return s.gun == gun)[0]


## A whole run on paper: what lies where, what it costs, what she carries, how far each thing has been worked on, and how much gold she has.
class Books:
	var game: Node
	var lies := {}                       ## case: [name, how far it has been worked on]
	var cost := {}                       ## case: its price
	var shut := {}
	var mine := []                       ## her sword and her gun
	var has := 0
	var says := {buys = 0, refused = 0, swaps = 0, upgrades = 0, "no upgrade" = 0, "nothing left to make better" = 0}

	func _init(g: Node, free: Callable) -> void:
		game = g
		mine = [[g.hero.sword.name, 0], [g.hero.gun.name, 0]]
		for f: Road.Find in g.road.finds:
			lies[f] = [f.what.name, 0]
			cost[f] = 0 if free.call(f) else 200

	func takes(f: Road.Find) -> void:
		if shut.has(f):
			return
		if cost[f] > has:
			says.refused += 1
			return
		has -= cost[f]
		says["buys" if cost[f] else "swaps"] += 1
		if cost[f] and f.other:
			shut[f.other] = true
		cost[f] = 0
		var k := int(lies[f][0] in Arm.GUNS)
		var it: Array = lies[f]
		lies[f] = mine[k]
		mine[k] = it

	func betters(gun: bool) -> void:
		var it: Array = mine[int(gun)]
		var sum: int = [300, 600, 0][it[1]]
		if sum == 0:
			says["nothing left to make better"] += 1
		elif sum > has:
			says["no upgrade"] += 1
		else:
			has -= sum
			it[1] += 1
			says.upgrades += 1

	## Everything in which the game is not what stands here.
	func differ() -> Array:
		var out := []
		for k in 2:
			var a: Arm = game.hero.carries(k == 1)
			if a.name != mine[k][0] or a.plus != mine[k][1]:
				out.append("she has %s, not %s" % [Arm.named(a, a.plus), mine[k]])
		for f: Road.Find in game.road.finds:
			if f.what.name != lies[f][0] or f.plus != lies[f][1]:
				out.append("in %s lies %s, not %s" % [f.room.name, Arm.named(f.what, f.plus), lies[f]])
			if f.price != cost[f] and not shut.has(f):
				out.append("%s costs %d, not %d" % [f.room.name, f.price, cost[f]])
			if (f.shut >= 0) != shut.has(f):
				out.append("%s is %s" % [f.room.name, "shut" if f.shut >= 0 else "open"])
		if game.road.gold.purse.has != has:
			out.append("she has %d gold, not %d" % [game.road.gold.purse.has, has])
		return out


## A hidden one, or one behind a low hole.
func _is_free(f: Road.Find) -> bool:
	return f.hidden or game.dens.any(func(d: Den) -> bool: return d.room == f.room and d.find == f.at)


## She goes there, however hidden it is, and waits until she can take it.
func _goes_to(f: Road.Find) -> bool:
	for q: Secret in game.secrets:
		if q.room == f.room and q.open == 0:
			q.open = 1
	return _before(f)


## She walks to and fro between all cases and the bench as nobody ever would, and takes, pays and swaps whatever comes. After each time everything is as it stands in the books.
func _books() -> void:
	var dice := RandomNumberGenerator.new()
	for round in 2:
		game.start()
		alone()
		var road: Road = game.road
		dice.seed = 40 + round
		var books := Books.new(game, _is_free)
		truth("she begins with two plain weapons, no gold, %d cases, of which %d cost nothing" % [road.finds.size(), road.finds.filter(_is_free).size()], books.differ().is_empty() and gold.purse.has == 0 and road.finds.filter(_is_free).size() > 0)
		var wrong := []
		for n in 90:
			books.has = [0, 199, 200, 299, 300, 599, 600, 900][dice.randi_range(0, 7)]
			gold.purse.has = books.has
			var said := ""
			if dice.randf() < 0.3:
				var s := _spot(dice.randf() < 0.5)
				said = "bench, %s" % ("gun" if s.gun else "sword")
				put(s.room, s.at.x - s.room.at.x, s.at.y - s.room.at.y)
				if not until(func() -> bool: return road.bench.at_hand == s, 300):
					wrong.append([n, said, "is not offered"])
				books.betters(s.gun)
				_takes()
			else:
				var f: Road.Find = road.finds[dice.randi_range(0, road.finds.size() - 1)]
				if books.shut.has(f):
					continue
				said = "%s, %s" % [f.room.name, f.what.name]
				if dice.randf() < 0.15:                             # another one of the name she carries lies there
					var k := int(f.what.is_gun)
					var one := [books.mine[k][0], dice.randi_range(0, 2)]
					road._hold(f, one[0], one[1])
					books.lies[f] = one
					said += ", now %s" % str(one)
				if not _goes_to(f):
					wrong.append([n, said, "cannot be taken"])
					continue
				books.takes(f)
				_takes()
			if books.differ():
				wrong.append([n, said, books.differ()])
				break
			if dice.randf() < 0.6:                                  # or she goes on before its drawings are there
				for k in 2:
					await holds(k, books.mine[k][0])
				step(dice.randi_range(1, 90))
				if books.differ():
					wrong.append([n, said, "a while later", books.differ()])
					break
		truth("ninety times she pays, takes, swaps or has something made better, and all of it is as it should be: %s %s" % [books.says, "" if wrong.is_empty() else str(wrong.slice(0, 4))], wrong.is_empty() and books.says.values().all(func(v: int) -> bool: return v > 0))
		for k in 2:
			await holds(k, books.mine[k][0])
		game.start(true)
		alone()
		step(30)
		truth("the train: she has %s and %s, as before, and %d gold" % [books.mine[0], books.mine[1], gold.purse.has], hero.sword.name == books.mine[0][0] and hero.sword.plus == books.mine[0][1] and hero.gun.name == books.mine[1][0] and hero.gun.plus == books.mine[1][1] and gold.purse.has == books.has)
		await get_tree().process_frame


## A case or a bench as it was in the first minute, whatever has been bought there.
func _anew(f: Road.Find) -> void:
	for q: Road.Find in ([f, f.other] if f.other else [f]):
		q.price = Road.PRICE
		q.taken = false
		q.hers = false
		q.shut = -1
		q.wait = 0
	var bag: Array = Arm.GUNS if f.what.is_gun else Arm.SWORDS
	hero.take_up(bag.filter(func(n: String) -> bool: return n != f.what.name)[0], true, true, 0)


func _at_bench(gun: bool, plus: int) -> Bench.Spot:
	var s := _spot(gun)
	hero.sword.plus = 0
	hero.gun.plus = 0
	(hero.gun if gun else hero.sword).plus = plus
	put(s.room, s.at.x - s.room.at.x, s.at.y - s.room.at.y)
	until(func() -> bool: return game.road.bench.at_hand == s, 300)
	return s


func _singles() -> Array:
	return game.road.finds.filter(func(f: Road.Find) -> bool: return not _is_free(f) and f.other == null)


func _pairs() -> Array:
	return game.road.finds.filter(func(f: Road.Find) -> bool: return f.other != null)


# ------------------------------------------------------------------ one press, one thing
func _keys() -> void:
	game.start()
	alone()
	var road: Road = game.road
	var pair := _pairs()
	# ---- one piece of gold too few, and exactly enough
	for f: Road.Find in [_singles()[0]] + pair:
		var got := []
		for has: int in [199, 200, 399]:
			_anew(f)
			gold.purse.has = has
			_goes_to(f)
			_takes()
			got.append([gold.purse.has, f.price])
		truth("%s for 200: with 199, 200 and 399 gold she has %s left and it costs %s" % [f.what.name, got.map(func(q: Array) -> int: return q[0]), got.map(func(q: Array) -> int: return q[1])], got == [[199, 200], [0, 0], [199, 0]])
	for gun: bool in [false, true]:
		var got := []
		for q: Array in [[0, 299], [0, 300], [1, 599], [1, 600], [2, 9000]]:
			var s := _at_bench(gun, q[0])
			gold.purse.has = q[1]
			_takes()
			got.append([gold.purse.has, s.what.plus])
			step(120)
		truth("the bench, her %s: with 299, 300, 599, 600 and at last 9000 gold: %s" % ["gun" if gun else "sword", got], got == [[299, 0], [0, 1], [599, 1], [0, 2], [9000, 2]])
	# ---- the key stays down
	for how: String in ["stays down", "is pressed in every tick"]:
		for f: Road.Find in [_singles()[0], pair[0], pair[1]]:
			_anew(f)
			gold.purse.has = 1000
			_goes_to(f)
			hands.take = true
			hands.holds = 400 if how == "stays down" else 0
			for t in 400:
				hands.take = hands.take or how != "stays down"
				step()
			hands.holds = 0
			truth("%s: the key %s for 400 ticks, and she has paid once: %d left%s" % [f.what.name, how, gold.purse.has, "" if f.other == null else ", and the other one is shut"], gold.purse.has == 800 and f.price == 0 and (f.other == null or f.other.shut > 0 and f.other.price == 200))
		for gun: bool in [false, true]:
			var s := _at_bench(gun, 0)
			gold.purse.has = 2000
			hands.take = true
			hands.holds = 400 if how == "stays down" else 0
			var first := 0
			for t in 400:
				hands.take = hands.take or how != "stays down"
				step()
				first = t if first == 0 and gold.purse.has < 1700 else first
			hands.holds = 0
			if how == "stays down":
				truth("the bench, her %s: the key stays down for 400 ticks, and she has paid once: %d left" % ["gun" if gun else "sword", gold.purse.has], gold.purse.has == 1700 and s.what.plus == 1)
			else:
				truth("the bench, her %s: pressed in every tick + is hers, and ++ not before %d ticks later, and then no more: %d left" % ["gun" if gun else "sword", first, gold.purse.has], gold.purse.has == 1100 and s.what.plus == 2 and first > 90)
	# ---- the real key, which shoots as well, and tells again and again that it is down
	var f: Road.Find = pair.filter(func(q: Road.Find) -> bool: return not q.what.is_gun)[0]
	_anew(f)
	hero.take_up("smg", true)
	gold.purse.has = 1000
	_goes_to(f)
	hero.draw_arm(hero.gun)
	game.bot = null
	_key(KEY_E, true)
	for t in 200:
		step()
		if t % 3 == 0:
			var e := InputEventKey.new()
			e.physical_keycode = KEY_E
			e.pressed = true
			e.echo = true
			Input.parse_input_event(e)
			Input.flush_buffered_events()
	_key(KEY_E, false)
	step(2)
	game.bot = hands
	truth("the key on the keyboard, down for 200 ticks: one thing, %d gold left, and all %d rounds are still in her gun" % [gold.purse.has, hero.gun.get("rounds")], gold.purse.has == 800 and f.price == 0 and hero.gun.get("rounds") == 30)
	await get_tree().process_frame


# ------------------------------------------------------------------ and something else happens at that moment
## What she has and what lies there, as one line.
func _stands(f: Road.Find) -> Array:
	return [gold.purse.has, f.price, f.what.name, f.plus, hero.carries(f.what.is_gun).name, hero.carries(f.what.is_gun).plus]


func _moments() -> void:
	game.start()
	alone()
	var road: Road = game.road
	var f: Road.Find = _singles()[0]
	var what: String = f.what.name
	var k := int(f.what.is_gun)
	# ---- somebody hits her
	var wrong := []
	for off in range(-14, 15):
		if f.what.name != what:                                     # hers lies there: both as they were
			road._hold(f, what)
		_anew(f)
		var old := hero.carries(k == 1)
		old.plus = 2
		gold.purse.has = 215
		_goes_to(f)
		hero.hp = hero.hp_max
		hero.safe = 0
		if off <= 0:
			hero.hurt(10.0, 1.0, hero.pos)
			step(-off)
			hands.take = true
			step(1)
		else:
			hands.take = true
			step(off)
			hero.hurt(10.0, 1.0, hero.pos)
		step(20)
		var now := _stands(f)
		if now not in [[215, 200, what, 0, old.name, 2], [15, 0, old.name, 2, what, 0]] or off > 0 and now[0] != 15:
			wrong.append([off, now])
		await holds(k, hero.carries(k == 1).name)
	truth("somebody hits her in any of the 14 ticks before she pays, in the same one or in the 14 after it: she has paid and has it, or neither %s" % str(wrong), wrong.is_empty())
	wrong.clear()
	for off in range(-14, 60, 3):
		var s := _at_bench(true, 1)
		gold.purse.has = 700
		hero.hp = hero.hp_max
		hero.safe = 0
		if off <= 0:
			hero.hurt(10.0, 1.0, hero.pos)
			step(-off)
			hands.take = true
			step(1)
		else:
			hands.take = true
			step(off)
			hero.hurt(10.0, 1.0, hero.pos)
		step(130)
		if [gold.purse.has, hero.gun.plus] not in [[700, 1], [100, 2]] or off > 0 and hero.gun.plus != 2 or hero.lent != null or s.what != hero.gun:
			wrong.append([off, gold.purse.has, hero.gun.plus])
	truth("the same at the bench, and until he gives it back %s" % str(wrong), wrong.is_empty())
	# ---- she takes a teleporter
	var ports: Ports = road.ports
	wrong.clear()
	for off: int in [1, 5, 12, 14, 30, 50, 56]:
		_at_bench(false, 0)
		gold.purse.has = 900
		var a: Ports.Port = ports.all.filter(func(p: Ports.Port) -> bool: return p.room == level.rooms[game.here])[0]
		var b: Ports.Port = ports.all.filter(func(p: Ports.Port) -> bool: return p != a)[0]
		_wakes(a, b)
		hands.take = true
		step(off)
		hero.pos.x = a.at.x + 0.3
		hero.last = hero.pos
		ports._goes(a, b)
		var n := 0
		while ports.busy() and n < 300:
			hands.take = true                                       # all the way she presses the same key
			step()
			n += 1
		step(80)
		if gold.purse.has != 600 or hero.sword.plus != 1 or hero.lent != null or hero.pos.distance_to(b.at) > 3.0:
			wrong.append([off, gold.purse.has, hero.sword.plus, hero.lent])
		if ports.choosing:
			ports.stays()
	truth("she pays at the bench and is gone by teleporter 1 to 56 ticks later, the key pressed all the way: + is hers, 600 left %s" % str(wrong), wrong.is_empty())
	# ---- and the train
	wrong.clear()
	for off: int in [1, 5, 14, 30, 45, 56]:
		_at_bench(false, 1)
		gold.purse.has = 900
		hands.take = true
		step(off)
		_at_train()
		var n := 0
		while game.run.legs == 0 and n < 900:
			hands.take = true
			seen()
			n += 1
		alone()
		step(5)
		if gold.purse.has != 300 or hero.sword.plus != 2 or hero.lent != null:
			wrong.append([off, gold.purse.has, hero.sword.plus])
		game.start()
		alone()
	truth("she pays 600 and stands in the train 1 to 56 ticks later, the key pressed all the way: ++ goes with her, 300 left %s" % str(wrong), wrong.is_empty())
	# ---- she falls, or begins again
	for key: bool in [false, true]:
		wrong.clear()
		for off: int in [-20, -9, -3, -1, 0, 1, 3, 9]:
			f = _singles()[0]
			what = f.what.name
			k = int(f.what.is_gun)
			gold.purse.has = 450
			_goes_to(f)
			if off > 0:
				hands.take = true
				step(off)
			if key:
				game.bot = null
				_key(KEY_R, true)
				step(1)
				_key(KEY_R, false)
				step(1)
				game.bot = hands
			else:
				hero.hurt(9999.0, 1.0, hero.pos)
			var lost := _worth()
			if off <= 0:
				step(-off)
				hands.take = true
				step(1)
			for t in 20:                                            # and she goes on pressing it
				hands.take = true
				step()
			if gold.purse.has != 0 or lost != (250 if off > 0 else 450) or (off <= 0 and (f.price != 200 or f.what.name != what)):
				wrong.append([off, lost, gold.purse.has, f.price])
			_begins_again()
			if gold.purse.has != 0 or hero.sword.plus + hero.gun.plus != 0 or [hero.sword.name, hero.gun.name] != ["katana", "smg"] or game.road.finds.any(func(q: Road.Find) -> bool: return q.taken or q.hers or q.shut >= 0 or q.plus > 0 or q.price != (0 if _is_free(q) else 200)):
				wrong.append([off, "she begins with", gold.purse.has, hero.sword.name, hero.gun.name])
			alone()
			step(5)
		truth("%s 20 ticks before she pays 200 of her 450, or up to 9 after it: nothing is sold any more, all of it is gone, and the next run begins as every run %s" % ["she begins again by the key" if key else "she falls", str(wrong)], wrong.is_empty())
	await get_tree().process_frame


func _at_train() -> void:
	var t: Room = level.rooms.filter(func(r: Room) -> bool: return r.role == "train")[0]
	hero.pos = Vector2(t.at.x + float(t.data.train[0]) + 4.0, t.at.y + t.left)
	hero.last = hero.pos
	hero.vel = Vector2.ZERO
	game._picture_to_her()


# ------------------------------------------------------------------ all of it is gone, or goes with her
## Somebody who is worth so much, and falls this very moment.
func _falls_here(at: Vector2, kind := "tech") -> void:
	var m: Mob = game.make(kind, at)
	m.gold = TABLE[kind]
	m.sure = true
	m.take(99999.0, 1.0, 0.1, 0.0, false, false)
	game.frozen = 0                                             # the picture does not stand still or go slowly for this one
	game.slow_left = 0


func _presses_restart() -> void:
	game.bot = null
	_key(KEY_R, true)
	step(1)
	_key(KEY_R, false)
	step(1)
	game.bot = hands


func _ends() -> void:
	# ---- she falls, or begins again: on foot, in a teleporter, in the train
	for how: String in ["falls", "begins again", "begins again while the map of a teleporter is open", "begins again on her way by teleporter", "begins again in the train, just when its doors shut", "begins again in the train, at the last moment"]:
		game.start()
		alone()
		seen(60)
		var ports: Ports = game.road.ports
		if "teleporter" in how:
			_wakes(ports.all[0], ports.all[-1])
			put(ports.all[0].room, ports.all[0].at.x - ports.all[0].room.at.x, ports.all[0].at.y - ports.all[0].room.at.y)
		elif "train" in how:
			_at_train()
		_wipe()
		hero.sword.plus = 1
		gold.purse.has = 300
		gold.purse.shown = 300.0
		if "map of" in how:
			until(func() -> bool: return ports.usable(), 200)
			_falls_here(hero.pos + Vector2(3.0, 0))                  # and somebody has just fallen beside her
			ports.use()
		elif "way" in how:
			_falls_here(hero.pos + Vector2(3.0, 0))
			ports._goes(ports.all[0], ports.all[-1])
			step(20)
		elif "train" in how:
			until(func() -> bool: return game.train.gone >= (0 if "doors" in how else Train.ON - 3), 300)
			_falls_here(hero.pos + Vector2(-3.0, 0))
		else:
			_falls_here(hero.pos + Vector2(3.0, 0))
			step(2)
		if how == "falls":
			hero.hurt(9999.0, 1.0, hero.pos)
		else:
			_presses_restart()
		var out := _worth()
		_falls_here(hero.pos + Vector2(1.5, 0), "keeper")               # somebody dies of what she has done to him before
		var had := 0
		var up := 0
		var last := gold.purse.shown
		for t in 30:
			seen()
			had = maxi(had, gold.purse.has)
			up += int(gold.purse.shown > last)
			last = gold.purse.shown
		var left := _begins_again()
		truth("she %s, with 300 and 10 on their way: %d lie about, she can pick up %d of it, the number only falls and is at %.0f when the picture is shut. Then %d gold, %d plates, %s, district %d" % [how, out, had, left, gold.purse.has, gold.pieces.size(), Arm.named(hero.sword, hero.sword.plus), game.run.legs + 1],
				out == 310 and had == 0 and up == 0 and left < 1.0 and gold.purse.has == 0 and gold.pieces.is_empty() and hero.sword.plus == 0 and game.run.legs == 0)
		await get_tree().process_frame
	# ---- the train: somebody falls beside her, a long time before the doors shut, or while they shut, or later
	var wrong := []
	for off: int in [-38, -20, -6, -1, 0, 1, 10, 30, 60, 90]:
		game.start()
		alone()
		_at_train()
		hero.pos.x += 4.0
		_wipe()
		gold.purse.has = 300
		if off < 0:
			until(func() -> bool: return game.train.stands >= Train.BOARD + off, 200)
		else:
			until(func() -> bool: return game.train.gone >= off, 300)
		_falls_here(hero.pos + Vector2(-5.0, 0), "marshal")
		_falls_here(hero.pos + Vector2(-9.0, 0), "press")
		_falls_here(hero.pos + Vector2(-26.0, 0), "tech")               # and one far away, whose gold stays where it is
		var n := 0
		while game.run.legs == 0 and n < 900:
			seen()
			n += 1
		if gold.purse.has != 355 or not gold.pieces.is_empty():
			wrong.append([off, gold.purse.has])
		await get_tree().process_frame
	truth("the train: two fall 5 and 9 cells beside her, 38 ticks before its doors shut or up to 90 after that, and their 55 gold are always hers in the next district; what lies 26 cells away is not %s" % str(wrong), wrong.is_empty())


# ------------------------------------------------------------------ whole maps
func _maps() -> void:
	truth("what each of them is worth is what was agreed: %d kinds, from %d to %d" % [TABLE.size(), TABLE.values().min(), TABLE.values().max()], Gold.WORTH == TABLE and TABLE.values().min() == 5 and TABLE.values().max() == 30)
	var which: String = game.run.which
	var all := []
	for id: int in [4, 13, 30, 38, 44, 53, 59, 63, 69, 71, 75, 79, 85]:
		for legs in 2:
			game.run.which = str(id)
			game.run.legs = legs
			hero.sword.plus = legs
			game.start(legs > 0)
			var road: Road = game.road
			var kinds: Array = game.mobs.map(func(m: Mob) -> String: return m.kind) + game.due.map(func(q: Array) -> String: return q[1].kind)
			var owed: int = kinds.reduce(func(sum: int, k: String) -> int: return sum + TABLE[k], 0)
			var late := Time.get_ticks_msec() + 30000
			while not game.due.is_empty() and Time.get_ticks_msec() < late:
				hero.safe = 60
				hero.hp = hero.hp_max
				step(4)
				if game.due.size() and not Art.here(game.due[0][1].kind):
					await get_tree().create_timer(0.002).timeout
			_wipe()
			var placed: int = game.mobs.size()
			for m: Mob in game.mobs.duplicate():
				m.sure = true
				m.take(99999.0, 1.0, 0.1, 0.0, false, false)
				m.take(99999.0, 1.0, 0.1, 0.0, false, false)            # and once more, when he is dead already
			var fell := _worth()
			step(3)
			var names := {}
			for f: Road.Find in road.finds:
				names[f.what.name] = f
			var cases: bool = names.size() == road.finds.size() and not names.has(hero.sword.name) and not names.has(hero.gun.name) and road.finds.all(func(f: Road.Find) -> bool: return f.plus == 0 and f.price == (0 if _is_free(f) else 200))
			all.append(fell)
			truth("map %d, district %d: %d enemies, worth %d by the table, and they have lost %d. %d different weapons in cases, %d for nothing%s" % [id, legs + 1, placed, owed, fell, names.size(), road.finds.filter(_is_free).size(), "" if cases else ", BUT NOT AS IT SHOULD BE"],
					placed == kinds.size() and fell == owed and _worth() + gold.purse.has == owed and cases and road.bench.spots.size() == 2)
			await get_tree().process_frame
	print("      from %d to %d gold in a district" % [all.min(), all.max()])
	game.run.which = which
	hero.sword.plus = 0
	game.start()
	alone()
	_wipe()
	for kind: String in TABLE:                                       # as the clerk calls one, or the rack lets one down, or whoever will be able to do that
		var m: Mob = game.make(kind, hero.pos + Vector2(4.0, 0))
		m.sure = true
		m.take(99999.0, 1.0, 0.1, 0.0, false, false)
	step(40)
	truth("whoever is made in any other way has nothing, whatever he is", _worth() + gold.purse.has == 0)
	alone()


# ------------------------------------------------------------------ any keys at all
## All that anything is worth: her gold, what flies and lies about, what the cases have been paid for, and what has been put into each weapon.
func _wealth() -> int:
	var sum := gold.purse.has + _worth()
	for f: Road.Find in game.road.finds:
		sum += (200 if not _is_free(f) and f.price == 0 else 0) + _put_in(f.plus)
	return sum + _hers()


func _hers() -> int:
	return _put_in(hero.carries(false).plus) + _put_in(hero.carries(true).plus)


func _put_in(plus: int) -> int:
	return [0, 300, 900][plus]


## She is put down beside a case, the bench, a teleporter, the train or anywhere, with some gold and somebody who wants to kill her, and then any keys are pressed. In every
## tick all there is is worth as much as in the last one, and what those had who have just fallen.
func _wild() -> void:
	game.start()
	var dice := RandomNumberGenerator.new()
	dice.seed = 9
	var wrong := []
	var says := {kills = 0, buys = 0, "made better" = 0, "she falls" = 0, "begins again" = 0, trains = 0, teleporters = 0, "comes back" = 0}
	for n in 60:
		if game.ending > 0 or hero.state == Hero.S.DEAD:
			_begins_again()
		alone()
		if game.road.ports.choosing:
			game.road.ports.stays()
		until(func() -> bool: return not game.train.rides() and not game.road.ports.busy(), 300)
		var road: Road = game.road
		for p: Ports.Port in road.ports.all:
			_wakes(p, p)
		for q: Secret in game.secrets:
			q.open = maxi(q.open, 1)
		var where := dice.randi_range(0, 5)
		match where:
			0, 1:
				var f: Road.Find = road.finds[dice.randi_range(0, road.finds.size() - 1)]
				put(f.room, f.at.x - f.room.at.x, f.at.y - f.room.at.y)
			2:
				var s := _spot(dice.randf() < 0.5)
				put(s.room, s.at.x - s.room.at.x, s.at.y - s.room.at.y)
			3:
				var p: Ports.Port = road.ports.all[dice.randi_range(0, road.ports.all.size() - 1)]
				put(p.room, p.at.x - p.room.at.x, p.at.y - p.room.at.y)
			4: _at_train()
			5:
				var r: Room = level.rooms[dice.randi_range(0, level.rooms.size() - 1)]
				hero.spawn(r.begin())
		step(3)
		gold.purse.gets([0, 60, 250, 400, 700][dice.randi_range(0, 4)])
		hero.hp = [100.0, 12.0][dice.randi_range(0, 1)]
		hero.safe = 0
		for i in dice.randi_range(0, 2):
			var kind: String = ["tech", "drone", "wire", "riot"][dice.randi_range(0, 3)]
			var m: Mob = game.make(kind, hero.pos + Vector2(dice.randf_range(-4.0, 4.0), -2.5 if kind == "drone" else 0.0))
			m.gold = TABLE[kind]
			m.hp = 8.0
			m.threat = 5.0
		var was := _wealth()
		var better := _hers()
		var away := false
		for t in 260:
			var r0: Room = level.rooms[0]
			var before: Array = game.mobs.map(func(m: Mob) -> Array: return [m, m.gold])
			var has := gold.purse.has + gold.pieces.reduce(func(sum: int, p: Gold.Piece) -> int: return sum + (p.worth if p.hers else 0), 0) as int
			var legs: int = game.run.legs
			var sold: int = game.road.finds.filter(func(f: Road.Find) -> bool: return f.price == 0).size()
			if t % 12 == 0:
				keys.x = [-1.0, 0.0, 0.0, 1.0][dice.randi_range(0, 3)]
				keys.y = [0.0, 0.0, 1.0, -1.0][dice.randi_range(0, 3)]
				keys.down = [{}, {attack_held = true}, {shoot_held = true}, {jump_held = true}][dice.randi_range(0, 3)]
			for k: String in ["take", "take", "attack", "jump", "dodge", "shoot", "heal"]:
				if dice.randf() < 0.035:
					keys.once[k] = true
			if where == 3 and t < 120:                                    # in a teleporter she waits for the map, and goes
				keys.x = 0.0
				keys.once = {take = true} if t in [50, 90] else {}
			var dead := hero.state == Hero.S.DEAD
			if dice.randf() < 0.0008:
				hero.safe = 0
				hero.hurt(9999.0, 1.0, hero.pos)
			if dice.randf() < 0.0006:
				says["begins again"] += 1
				_presses_restart()
			else:
				seen()
			var fell := 0
			for q: Array in before:
				if not is_instance_valid(q[0]) or (q[0] as Mob).dead:
					fell += q[1]
					says.kills += 1
			says["she falls"] += int(hero.state == Hero.S.DEAD and not dead)
			says.teleporters += int(game.road.ports.busy() and not away)
			away = game.road.ports.busy()
			var now := _wealth()
			if level.rooms[0] != r0:                                      # another district
				if game.run.legs > legs:
					says.trains += 1
					if now < has + better or now > was + fell:
						wrong.append([n, t, "by train she had", has + better, "and has", now])
				elif now != 0:
					wrong.append([n, t, "a new run begins with", now])
				says["comes back"] += int(game.run.legs <= legs)
				alone()
			elif now != was + fell:
				wrong.append([n, t, "was", was, "fell", fell, "is", now])
			else:
				says.buys += game.road.finds.filter(func(f: Road.Find) -> bool: return f.price == 0).size() - sold
				says["made better"] += int(_hers() != better and gold.purse.has < has - 200)
			was = _wealth()
			better = _hers()
			if gold.purse.has < 0:
				wrong.append([n, t, "less than nothing"])
		await get_tree().process_frame
	keys.x = 0.0
	keys.y = 0.0
	keys.down = {}
	truth("sixty times any keys for 260 ticks, and in every tick the books are right: %s %s" % [says, "" if wrong.is_empty() else str(wrong.slice(0, 6))], wrong.is_empty() and says.values().all(func(v: int) -> bool: return v > 0))


# ------------------------------------------------------------------ what hardly ever happens
func _rare() -> void:
	game.start()
	alone()
	var road: Road = game.road
	# ---- she pays in the very tick in which it is offered, and no picture has been drawn in between, as when two ticks fall into one picture
	var s := _at_bench(false, 0)
	gold.purse.has = 300
	hands.take = true
	step(1)
	truth("she pays before the words over the bench have been drawn once: they are there all the same, to fade: %s" % [s.says], s.what.plus == 1 and not s.says.is_empty())
	s.says = ["", "", []] if s.says.is_empty() else s.says
	step(120)
	# ---- the key that begins again, right after the last one in a room has fallen, while everything still goes slowly
	seen(60)
	_wipe()
	gold.purse.has = 640
	gold.purse.shown = 640.0
	game.slow(40, 0.22)
	_presses_restart()
	var left := _begins_again()
	truth("she begins again while everything goes slowly: the number is at %.0f when the picture is shut" % left, left < 1.0)
	# ---- she has just been struck down, and the picture stands still for a moment: the key at a case that is hers
	alone()
	var f: Road.Find = _singles()[0]
	gold.purse.has = 200
	_goes_to(f)
	_takes()
	await holds(int(f.what.is_gun), hero.carries(f.what.is_gun).name)
	_goes_to(f)
	var lies: String = f.what.name
	hero.hurt(9999.0, 1.0, hero.pos)
	step(2)
	_takes()
	truth("she lies there, and changes no weapons any more: %s was in the case, and is %s" % [lies, f.what.name], hero.state == Hero.S.DEAD and f.what.name == lies)
	_begins_again()
	# ---- a weapon out of a case whose drawings are not all there yet, and the smith already gives it back
	alone()
	s = _at_bench(false, 0)
	hero.take_up("giant" if f.what.name != "giant" else "whip")
	until(func() -> bool: return road.bench.at_hand == s and s.what == hero.coming[0], 200)
	gold.purse.has = 300
	_takes()
	for t in 200:
		if hero.coming[0] == null or hero.lent == null:
			break
		step()
	truth("the smith gives her nothing back whose drawings are not there yet", hero.coming[0] == null or hero.arm != hero.coming[0])
	await holds(0, hero.carries(false).name)
	step(5)
	await get_tree().process_frame


# ------------------------------------------------------------------ what she sees
func _seen() -> void:
	game.start()
	alone()
	var road: Road = game.road
	# ---- the signs for + and ++ lie over everything else on the cards, but not over the open map of a teleporter
	var hud: Hud = game.hud
	var ports: Ports = road.ports
	hero.sword.plus = 2
	seen(60)
	await get_tree().process_frame
	await get_tree().process_frame
	var bare := hud.marks.modulate.a
	_wakes(ports.all[0], ports.all[-1])
	put(ports.all[0].room, ports.all[0].at.x - ports.all[0].room.at.x, ports.all[0].at.y - ports.all[0].room.at.y)
	until(func() -> bool: return ports.usable(), 200)
	ports.use()
	seen(60)
	await get_tree().process_frame
	await get_tree().process_frame
	truth("the marks on her cards: %.2f of them without the map, %.2f over the open one (%.2f)" % [bare, hud.marks.modulate.a, road.plan.grown], bare == 1.0 and road.plan.grown == 1.0 and hud.marks.modulate.a == 0.0)
	game.start()
	alone()
	# ---- somebody falls over a lift that has just set off, so that it catches up with gold which is still going up: all of it comes down on it
	var l: Lift = game.lifts[0]
	for q: Lift in game.lifts:
		l = q if q.foot - q.top > l.foot - l.top else l
	var most := 0
	var low := 0
	for late: float in [0.0, 0.03, 0.08, 0.15]:                 # how fast it is by then
		for high: float in [0.0, 1.0, 3.0, 6.0]:
			_wipe()
			l.put(l.foot)
			l.been = false
			hero.spawn(Vector2((l.x0 + l.x1 + 1) * 0.5 - 1.0, l.foot))
			game.here = level.room_at(hero.pos - Vector2(0, 1))
			step(3)
			until(func() -> bool: return l.vel < -late, 300)
			var m: Mob = game.make("drone", hero.pos + Vector2(0.6, -high - 0.05))
			m.meek = true
			m.gold = 15
			m.sure = true
			m.take(9999.0, 1.0, 0.1, 0.0, false, false)
			for t in 70:
				step()
				most = maxi(most, gold.pieces.size())
				low += gold.pieces.filter(func(p: Gold.Piece) -> bool: return p.t > 0 and l.over(p.pos.x) and p.pos.y > l.y + 0.02).size()
	truth("their gold over a lift that rises: %d plates at once, %d times one was under it" % [most, low], most > 9 and low == 0)
	# ---- she pays at a case: her own weapon comes up out of it when the last of her gold is in
	alone()
	var f: Road.Find = _singles()[0]
	gold.purse.has = 200
	_goes_to(f)
	until(func() -> bool: return road.at_hand == f, 200)
	hands.take = true
	step(1)
	var last := 0
	var rises := 0
	for t in range(1, 60):
		step()
		if gold.pieces.any(func(p: Gold.Piece) -> bool: return p.to != Vector2.INF):
			last = t
		if f.up > 0 and rises == 0:
			rises = t
	truth("she pays at a case: the last plate is gone after %d ticks, what she had rises out of it after %d" % [last, rises], f.taken and last > 0 and rises > last)
	# ---- a blow breaks off what she was doing: with + nothing of her sweep stays in the air
	alone()
	hero.sword.plus = 1
	hero.draw_arm(hero.sword)
	var r: Room = level.rooms.filter(func(q: Room) -> bool: return q.bare() == "station")[0]
	put(r, 14.0, 17.0)
	step(30)
	var hers := func() -> int: return game.fx.sweeps.filter(func(s: Fx.Sweep) -> bool: return s.owner == hero).size()
	keys.once.attack = true
	until(func() -> bool: return hers.call() > 0, 30)
	var had: int = hers.call()
	hero.safe = 0
	hero.hurt(1.0, 1.0, hero.pos + Vector2(1, 0))
	truth("she is hit in the middle of a swing with +: %d sweeps before, %d after" % [had, hers.call()], had > 0 and hers.call() == 0)
	# ---- the key that begins again, with as much as she can ever have
	alone()
	_wipe()
	seen(60)
	gold.purse.has = 2400
	gold.purse.shown = 2400.0
	_presses_restart()
	var left := _begins_again()
	truth("she begins again with 2400: the number is at %.0f when the picture is shut" % left, left < 1.0)
	# ---- on a phone no case she stands at lies under the buttons. With keys the picture stays where it was
	alone()
	var under := []
	for q: Road.Find in _singles() + _pairs():
		put(q.room, q.at.x - q.room.at.x, q.at.y - q.room.at.y)
		hero.dir = 1.0
		step(10)
		var plain: float = game._cam_goal().x
		Pad.holding = "touch"
		var x: float = game._cam_goal().x
		Pad.holding = "keys"
		var ends: float = (q.at.x + 1.4 - x) / game.view.y * 1080.0
		if ends > hud.size.x - SmallMap.buttons(hud) or road.clears(plain, game.view.x) != plain:
			under.append([q.room.name, snappedf(ends, 1.0)])
	truth("on a phone every one of the %d cases with a price is clear of the buttons when she stands at it %s" % [(_singles() + _pairs()).size(), under], under.is_empty())
