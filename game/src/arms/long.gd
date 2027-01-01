extends Arm
## The long katana. It waits in its scabbard, and every cut begins and ends there. Whoever it cuts does not know it yet: a hairline of
## light stays on the body, and when the sword clicks back into the scabbard, all of them open at once. The first cut, straight out of
## the scabbard, is the hardest. Round: the draw, a rising cut on her toes, a cut down with both hands, and then, in all peace, the
## sword goes back in. For whoever is marked the world stands still until it clicks.

const OPENS := [0.0, 20.0, 34.0, 60.0]       ## what one, two and three cuts are worth when they open (an archer she dashes through falls apart at the click),
const GRAND := 1.40                          ## and how much more it is after the whole round
const WAITS := 190                           ## ticks a cut waits for the click. Then it opens by itself
const LEVEL := 0.0                           ## the way the hairlines run, in degrees, for a hero who faces right
const RISING := -34.0
const FALLING := 38.0
const WAYS := {"atk1": LEVEL, "rush": LEVEL, "air1": LEVEL, "atk2": RISING, "atk3": FALLING, "air2": FALLING}
const IN := {"atk1": 25, "atk2": 23, "atk3": 24, "atk4": 22, "rush": 31, "air1": 16, "air2": 17}      ## the tick it is back in the scabbard

var out := false                             ## is it out of the scabbard?
var opening: Array = []                      ## [who, ticks still to wait, how much, by which click]
var soon := 0                                ## in this swing it goes back in as early as this (drinks/chaser.gd). 0: as always (IN)
var again: Array = []                        ## her shadow makes a cut of hers once more (drinks/double.gd): [which one, the way she looked]. Its mark runs as that one did


func _init() -> void:
	name = "long"
	title = "LONG KATANA"
	tells = "all her cuts open when it clicks back into the sheath"
	art = "hero_long"
	flick = false
	rise = -1
	chaser = "atk1"
	swings = {
		"atk1": {hit = 4, next = 17, free = 19, power = 46.0, reach = Rect2(-0.4, -2.1, 3.9, 1.9), lunge = 0.52, stop = 6, kick = 0.10, cut = 2.0,
			does = [[1, "sound", "sheath", -9.0, 1.45], [3, "slash", -0.55, -1.16, 3.75, -1.44, 0.035, 0.17, 13], [3, "sound", "swing3", -5.0, 1.32], [3, "dust", -0.6, -1.0, 1.0], [4, "wind", 4, 1.0, 3.4]]},
		"atk2": {hit = 4, next = 15, free = 18, power = 28.0, reach = Rect2(-0.4, -4.3, 3.5, 4.4), lunge = 0.20, stop = 4, kick = 0.06, cut = -64.0,
			does = [[3, "slash", 0.75, -0.06, 2.55, -4.05, 0.17, 0.15, 13], [3, "sound", "swing2", -5.0, 0.92], [4, "dust", 0.7, 1.0, 0.6]]},
		"atk3": {hit = 5, next = 16, free = 19, power = 34.0, reach = Rect2(-0.4, -4.0, 3.9, 4.1), lunge = 0.24, stop = 6, kick = 0.12, cut = 62.0,
			does = [[4, "slash", 0.95, -4.00, 3.10, -0.30, -0.19, 0.17, 14], [4, "sound", "swing3", -4.0, 1.08], [5, "dust", 2.6, 1.0, 0.8], [5, "shake", 0.02, 0.07]]},
		"atk4": {hit = 999, last = 22, next = 29, free = 27, power = 0.0, reach = Rect2(), lunge = 0.0, stop = 0, kick = 0.0, cut = 0.0, jump = 2,
			does = [[1, "sound", "swing1", -15.0, 1.5]]},
		"rush": {hit = 5, next = 18, free = 21, through = [0, 15], power = 50.0, reach = Rect2(-1.6, -2.1, 5.2, 2.0), lunge = 0.0, stop = 7, kick = 0.14, cut = -3.0, glide = [1, 13, 0.52, 0.12],
			does = [[2, "sound", "sheath", -9.0, 1.5], [4, "slash", -2.05, -1.12, 3.30, -1.30, 0.030, 0.18, 14], [4, "sound", "swing3", -4.0, 1.38], [3, "wind", 7, 1.6, 3.6], [3, "dust", 0.0, -1.0, 1.1]]},
		"air1": {hit = 4, next = 12, free = 14, power = 38.0, reach = Rect2(-0.4, -2.4, 3.7, 2.4), lunge = 0.0, stop = 5, kick = 0.08, cut = 2.0,
			does = [[1, "sound", "sheath", -10.0, 1.5], [3, "slash", -0.45, -1.42, 3.45, -1.52, 0.035, 0.15, 12], [3, "sound", "swing3", -6.0, 1.36]]},
		"air2": {hit = 5, next = 14, free = 15, power = 34.0, reach = Rect2(-0.5, -3.7, 3.6, 4.6), lunge = 0.0, stop = 5, kick = 0.10, cut = 66.0,
			does = [[4, "slash", 0.95, -3.85, 2.55, 0.35, -0.18, 0.16, 13], [4, "sound", "swing3", -5.0, 1.12]]},
	}
	slam = {power = [48.0, 92.0], wide = [1.9, 2.6], ahead = 1.3, crack = 2.2, shake = [0.12, 0.22], stop = [4, 8], jump = 7, next = 12, free = 15}


## Nobody is marked: then the fourth move is only a gesture, and she can walk out of it at once.
func choose(out_of_dodge: bool) -> String:
	var n := super(out_of_dodge)
	if n == "atk4":
		var any := not _marked().is_empty()
		swings.atk4.free = 27 if any else 7
		swings.atk4.next = 29 if any else 11
	return n


func _marked() -> Array:
	return game.mobs.filter(func(m: Mob) -> bool: return m.alive() and not m.marks.is_empty())


func struck(m: Mob, _force: float) -> void:
	var n := hero.swing if hero.state == Hero.S.ATTACK else "slam"
	var d := hero.dir
	if again:
		n = again[0]
		d = again[1]
	var way: float = 90.0 if n == "slam" else WAYS.get(n, FALLING)
	way = deg_to_rad(way + game.rng.randf_range(-5.0, 5.0))
	m.marked(way if d > 0.0 else PI - way, WAITS)


func swinging(s: Dictionary) -> void:
	super(s)
	if hero.swing != "atk4" or hero.st >= IN.atk4:
		return
	var them := _marked()
	if them.is_empty():
		return
	if hero.st == 1:
		Sfx.hush(IN.atk4 + 4)
	for m: Mob in them:                                              # they stand as they stood, until it clicks
		if m.pos.distance_to(hero.pos) < 12.0:
			m.held = maxi(m.held, 3)
	game.punch(0.012 + 0.0028 * hero.st, hero.pos + Vector2(hero.dir * 1.6, -1.1))


## Is the blade bare in the drawing that is shown now?
func _bare() -> bool:
	match hero.state:
		Hero.S.ATTACK: return hero.st < (soon if soon else IN[hero.swing]) and (out or hero.st >= 2)
		Hero.S.SLAM: return true
		Hero.S.SLAM_LAND: return hero.st < 23
		Hero.S.CUT: return hero.st < 38
		Hero.S.DODGE: return out and game.drinks.goes_on(false)      # in the middle of a cut that goes on after the roll
	return false


func carried() -> void:
	if hero.state == Hero.S.SLAM_LAND and hero.st == 0:
		var d := hero.dir
		game.fx.slash(hero.pos + Vector2(d * 1.0, -3.9), hero.pos + Vector2(d * 2.95, -0.05), -0.14 * d, 0.17, 13)
	var now := _bare()
	if out and not now:
		_click(hero.state == Hero.S.ATTACK and hero.swing == "atk4")
	out = now
	_open()


## A gun in her hands: the cuts she has already made open all the same. And if it was to go back in early, her hand has pushed it in on the way to the gun.
func stowed() -> void:
	if out and soon:
		_click(false)
	out = false
	_open()


func _open() -> void:
	for o: Array in opening:
		o[1] -= 1
		if is_instance_valid(o[0]) and (o[0] as Mob).alive():
			if o[1] <= 0:
				open_up(o[0], o[2], o[3])
			elif o[2] > 1.0:
				o[0].held = 2
	opening = opening.filter(func(o: Array) -> bool: return o[1] > 0)


## The sword is back in the scabbard.
func _click(grand: bool) -> void:
	var them := _marked()
	Sfx.play("click", -2.0 if not them.is_empty() else -10.0, 1.0 if grand else 1.12)
	them.sort_custom(func(a: Mob, b: Mob) -> bool: return a.pos.distance_squared_to(hero.pos) < b.pos.distance_squared_to(hero.pos))
	var blow := {}
	for i in them.size():
		if not opening.any(func(o: Array) -> bool: return is_same(o[0], them[i])):
			opening.append([them[i], (3 if grand else 1) + i * 5, GRAND if grand else 1.0, blow])


## All the cuts on somebody open at once. blow: the same one for all whom one click opens (Hero.won).
func open_up(m: Mob, much: float, blow := {}) -> void:
	var n := m.marks.size()
	if n == 0 or not m.alive():
		return
	var big := n >= 3 or much > 1.0
	var at := m.middle()
	var long := (1.05 + 0.16 * n) * (1.35 if big else 1.0)
	for i in n:
		var v := Vector2.from_angle(m.marks[i])
		game.fx.slash(at - v * long, at + v * long, 0.0, 0.13 if big else 0.09, 15 if big else 10, i * 2, big)
		if i > 0:
			game.gore.cut(at, m.marks[i], 0.9 if big else 0.6, m.machine)
	var way := m.marks[n - 1]
	m.marks.clear()
	m.held = 0
	m.past = true
	var force: float = OPENS[n] * much
	var had := m.hp
	m.take(Arm.harder(force, self), hero.dir, 0.05, way if hero.dir > 0.0 else PI - way, false, big)
	m.past = false
	hero.won(false, force, m.took(had), blow)
	game.drinks.opened(m, force, self)
	if big:
		game.fx.star(at, 1.2, true)
		game.freeze(9)
		game.impact(3)
		game.punch(0.09, at)
		game.kick(Vector2(hero.dir * 0.10, 0.03))
		Sfx.play("sever", -2.0)
	else:
		game.freeze(3)
		Sfx.play("sever", -10.0, 1.35)
