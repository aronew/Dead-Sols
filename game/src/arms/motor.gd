extends Arm
## The motor sword: a chainsaw with a blade as long as a sword. She does not swing it, she hangs on to it. Round: she yanks the chain
## alive and it drags her at them point first, rips up out of the floor, goes once around her, and comes down with her whole weight on
## it, a boot on the blade.
## It never lands one blow but many small bites. While the button is held, the first and the last of the four go on sawing: the longer,
## the deeper, and the bigger the mess. Whoever hangs on the chain cannot do anything about it, unless he is too heavy.

const AHEAD := Rect2(0.0, -1.75, 2.35, 1.5)
const LIGHT := 1.6               ## nobody heavier than that is held by the chain
const DEEP := 90.0               ## ticks of sawing until it bites as hard as it can
const EVERY := 5                 ## ticks between two bites of the first move
const PRESS := 33                ## how long she stands on it if nobody holds the button
const FINS := 0.17
const NOSE := 0.14               ## that deep the point of it goes into a shield

var on := 0.0                    ## how fast it runs, 0 to 1
var biting := 0                  ## ticks for which it still sounds as if it were in something
var at_it := 0                   ## ticks this move has been sawing
var rests := 0                   ## ticks until the first move bites again
var met := 0                     ## ticks since it last had somebody
var wall: Mob = null             ## whose shield is in the way
var tug := 0                     ## the shield has just given way: ticks for which it pulls her in


func _init() -> void:
	name = "motor"
	title = "MOTOR SWORD"
	tells = "hold the button and it keeps sawing"
	art = "hero_motor"
	flick = false
	swings = {
		"atk1": {hit = 999, last = 26, next = 28, free = 31, jump = 13, power = 8.0, reach = AHEAD, lunge = 0.0, stop = 1, kick = 0.0, cut = -30.0, glide = [5, 18, 0.31, 0.17],
			does = [[2, "sound", "motor_on", -9.0], [5, "dust", -0.5, -1.0, 1.1], [5, "wind", 6, 1.5, 3.0], [6, "sound", "swing3", -10.0, 0.8], [18, "dust", 0.4, 1.0, 0.8], [18, "stones", 0.5, 1.0, 3, 0.10]]},
		"atk2": {hit = 7, next = 19, free = 21, power = 36.0, reach = Rect2(-0.3, -3.3, 3.0, 3.4), lunge = 0.20, stop = 5, kick = 0.08, cut = -72.0, big = true, teeth = FINS, arc = [3.0, 13.0, 1.05, 0.62, 7.0],
			does = [[2, "shower", 1.36, -0.05, -150.0, 0.30, 5, 0.34], [3, "shower", 1.40, -0.08, -70.0, 0.36, 7, 0.46], [4, "stones", 1.4, 0.4, 4, 0.12], [4, "dust", 1.3, 1.0, 0.7], [5, "shower", 1.60, -0.40, -75.0, 0.30, 8, 0.52], [5, "sound", "swing2", -9.0, 0.74]]},
		"atk3": {hit = 5, next = 28, free = 30, power = 18.0, reach = Rect2(-0.4, -2.0, 3.1, 1.6), lunge = 0.10, stop = 3, kick = 0.06, cut = 5.0, flat = true, teeth = FINS, arc = [1.0, 22.0, 1.05, 0.44, 9.0], glide = [3, 21, 0.045, 0.045],
			also = [{hit = 11, reach = Rect2(-2.8, -2.0, 3.1, 1.6)}, {hit = 19, power = 26.0, reach = Rect2(-0.4, -2.0, 3.2, 1.6), stop = 4}],
			does = [[3, "sound", "swing2", -9.0, 0.66], [6, "dust", 0.0, 1.0, 0.5], [13, "dust", 0.0, -1.0, 0.6], [15, "sound", "swing2", -8.0, 0.76], [19, "shake", 0.06, 0.0]]},
		"atk4": {hit = 12, last = 21, next = 27, free = 29, jump = 15, power = 34.0, reach = Rect2(-0.2, -3.0, 2.9, 3.1), lunge = 0.30, stop = 8, kick = 0.04, cut = 80.0, teeth = FINS, arc = [8.0, 14.0, 1.05, 0.80, 6.0],
			does = [[8, "sound", "swing3", -7.0, 0.72], [12, "dust", 1.5, 1.0, 1.2], [12, "dust", 1.0, -1.0, 0.8], [12, "quake", 1.5, 0.9], [12, "shake", 0.03, 0.15], [12, "stones", 1.5, 0.3, 6, 0.15], [12, "shower", 1.55, -0.10, -55.0, 0.40, 12, 0.56], [12, "sound", "thud", -6.0, 0.8]]},
		"rush": {hit = 999, last = 16, next = 18, free = 19, jump = 9, through = [0, 18], power = 11.0, reach = Rect2(-0.4, -1.8, 2.8, 1.85), lunge = 0.0, stop = 1, kick = 0.0, cut = -20.0, glide = [2, 17, 0.35, 0.22],
			does = [[2, "wind", 6, 1.4, 3.0], [2, "dust", 0.0, -1.0, 1.0], [2, "sound", "swing3", -8.0, 0.9], [16, "stones", 1.4, 1.0, 5, 0.12], [17, "shower", 1.55, -0.5, -70.0, 0.35, 8, 0.46]]},
		"air1": {hit = 5, next = 13, free = 14, power = 34.0, reach = Rect2(-0.5, -3.0, 3.3, 3.8), lunge = 0.0, stop = 4, kick = 0.08, cut = 62.0, teeth = FINS, arc = [1.0, 9.0, 1.05, 0.72, 6.0],
			does = [[3, "sound", "swing1", -8.0, 0.74]]},
		"air2": {hit = 4, next = 20, free = 20, power = 15.0, reach = Rect2(-2.1, -3.8, 4.2, 4.8), lunge = 0.0, stop = 2, kick = 0.03, cut = -80.0, weight = 0.40, teeth = FINS, arc = [1.0, 19.0, 1.05, 0.50, 9.0],
			also = [{hit = 10, cut = 180.0}, {hit = 16, cut = 60.0, power = 18.0}],
			does = [[2, "sound", "swing2", -9.0, 0.7], [11, "sound", "swing2", -8.0, 0.8]]},
	}
	slam = {power = [36.0, 74.0], wide = [1.8, 2.7], ahead = 0.5, crack = 0.8, shake = [0.18, 0.30], stop = [4, 7], jump = 12, next = 14, free = 17, hit = 1, last = 10}


func let_go() -> void:
	if hero:
		hero.sprite.jolt = Vector2.ZERO


func stowed() -> void:
	if on > 0.0:
		on = 0.0
		hero.sprite.jolt = Vector2.ZERO


## Held, the first and the last move go on by themselves, so holding the button does not lead to the next one.
func goes_on() -> bool:
	return not hero.swing in ["atk1", "atk4", "rush"]


# ------------------------------------------------------------------ the moves that saw
func swinging(s: Dictionary) -> void:
	super(s)
	if hero.st == 1:
		at_it = 0
		rests = 0
		met = 0
		wall = null
		tug = 0
	met += 1
	match hero.swing:
		"atk1": _thrust()
		"atk2":
			if hero.st in [5, 10]:
				_bite(s.reach, 5.0, 0.7)
		"atk4": _press()
		"rush": _tow()
	if hero.st >= 5 and hero.swing in ["atk1", "atk4"]:
		_kicks_back()


## It takes her along with both feet off the floor. Whoever is in the way rides on it, and there it stays as long as she wants.
func _thrust() -> void:
	var t := hero.st
	if t >= 5 and t < 18:
		_carry(1.25)
	if t < 7 or t > 26:
		return
	at_it += int(t >= 20)
	if at_it == 1 and rests < EVERY - 1:                         # she stands, and leans on it: it bites at once, if it has not just done so
		rests = 1
	rests -= 1
	if rests <= 0:
		var deep := minf(at_it / DEEP, 1.0)
		rests = game.drinks.every(EVERY)
		_bite(AHEAD, lerpf(8.0, 14.0, deep), lerpf(0.8, 2.2, deep))
	if t < 20:
		return
	if hero.grounded and hero.level.goes_on(hero.pos, hero.pos.x + hero.dir * (hero.half + 0.3)):
		hero.vel.x = hero.dir * (0.045 if hero.pad.x == hero.dir else 0.018 if hero.pad.x == 0.0 else 0.0)
		_carry(1.2)
	if t == 26 and hero.pad.attack_held:
		_back_to(20)


## Down it goes, a boot on it, and it eats its way in. Then she tears it out.
func _press() -> void:
	var t := hero.st
	var d := hero.dir
	if t < 15:
		return
	if t <= 20:
		at_it += 1
		hero.vel.x = 0.0
		var nose := hero.pos + Vector2(d * 1.55, -0.06)
		if at_it % 3 == 0:
			_bite(Rect2(0.2, -2.0, 2.5, 2.1), 5.0 + 4.0 * minf(maxf(at_it - PRESS, 0.0) / DEEP, 1.0), 1.0 + minf(at_it / DEEP, 1.0))
			game.fx.shower(nose, Vector2(d * 0.75, -1.0).angle(), 0.42, 4, 0.50)
			game.kick(Vector2(0.0, 0.020 if at_it % 2 == 0 else -0.020))
		if at_it % 6 == 0:
			game.fx.shards(nose, d * 0.5, 2, game.fx.dust_light, 0.11)
			game.gore.spray(nose, Vector2(d * 0.5, -1.0).angle(), 0.5, 3, 0.26, 0.035, true)
		if t == 20 and (hero.pad.attack_held or (at_it < PRESS and met < 14)):
			_back_to(14)
	elif t == 21:
		_bite(Rect2(-0.2, -3.0, 2.9, 3.1), 44.0, 1.8, true)
		game.fx.shower(hero.pos + Vector2(d * 1.5, -0.1), Vector2(d * 0.35, -1.0).angle(), 0.34, 11, 0.60)
		game.fx.shards(hero.pos + Vector2(d * 1.5, -0.1), d * 0.4, 6, game.fx.dust_light, 0.15)
		game.fx.kick_up(hero.pos + Vector2(d * 1.5, 0), d, 1.1)
		Sfx.play("swing3", -6.0, 0.86)


## Out of a roll the nose bites into the floor and tows her along on her heels, through everybody.
func _tow() -> void:
	var t := hero.st
	if t < 3 or t > 17:
		return
	if (t - 4) % 3 == 0:
		_bite(Rect2(-0.4, -1.8, 2.8, 1.85), 11.0, 0.9)
	if hero.grounded:
		var nose := hero.pos + Vector2(hero.dir * 1.45, -0.04)
		game.fx.shower(nose, Vector2(-hero.dir * 1.0, -0.85).angle(), 0.30, 2, 0.40)
		if t % 4 == 0:
			game.fx.kick_up(hero.pos, -hero.dir, 0.5)


## She stays on the same drawings until there is a reason to go on.
func _back_to(tick: int) -> void:
	hero.st = tick
	hero.sprite.seek(tick)


## One bite of the chain, for everybody within reach.
func _bite(r: Rect2, power: float, mess: float, big := false) -> void:
	if hero.dir < 0.0:
		r.position.x = -r.position.x - r.size.x
	r.position += hero.pos
	game.swat(r, hero.dir)
	var crit := hero.edge > 0                  # what a perfect roll is worth goes into the first bite
	var n: int
	if big or crit:
		n = game.strike(r, power * (2.0 if crit else 1.0), hero.dir, 0.16 if big else 0.04, {}, -62.0 if big else -20.0, crit, big, self)
		if n > 0:
			game.freeze(7 if big else 4)
			game.punch(0.035, hero.pos + Vector2(hero.dir * 1.4, -1.0))
	else:
		n = game.saw(r, power, hero.dir, mess, self)
	game.drinks.bites(r, power, n)
	if n > 0:
		hero.edge = 0


## Whoever is in front of her comes along on the chain. Somebody heavy stops her.
func _carry(room: float) -> void:
	var d := hero.dir
	var gap: float = game.gap_ahead(hero.pos, d)
	if gap >= room:
		return
	var goes := hero.vel.x
	for m: Mob in game.mobs:
		if m.alive() and m.held > 0 and m.heavy < LIGHT and (m.pos.x - hero.pos.x) * d > 0.0 and absf(m.pos.x - hero.pos.x) < room + m.half + 0.5:
			m.step_x(goes * 0.72)
			goes *= 0.72 if m.wall == 0 else 0.0
			hero.vel.x = goes
			return
	hero.vel.x = goes * 0.12


## A shield: only the point of it bites, and the chain kicks her back until there is room for the blade. Then the shield gives way,
## and it pulls her in.
func _kicks_back() -> void:
	var d := hero.dir
	var tip: float = hero.pos.x + hero.sprite.anchor("tip").x
	var was := wall
	wall = null
	for m: Mob in game.mobs:
		if not m.alive() or m.past or not m.guards(d, false) or (m.pos.x - hero.pos.x) * d < 0.0 or absf(m.pos.y - hero.pos.y) > 1.6:
			continue
		var over: float = (tip - m.pos.x) * d + m.half + 0.31 - NOSE
		if over < -0.6:
			continue
		wall = m
		if over <= 0.0:
			hero.vel.x = d * minf(hero.vel.x * d, -over)
		elif not hero.grounded or hero.level.goes_on(hero.pos, hero.pos.x - d * (hero.half + 0.3)):
			hero.vel.x = -d * minf(over * 0.5, 0.24)
		return
	if is_instance_valid(was) and was.alive():
		tug = 10
	if tug > 0:
		tug -= 1
		if game.gap_ahead(hero.pos, d) > 1.15:
			hero.vel.x = d * 0.15


## Where the chain meets him.
func where(m: Mob) -> Vector2:
	var a := hero.pos + hero.sprite.anchor("hand")
	var b := hero.pos + hero.sprite.anchor("tip")
	var u := 0.8 if absf(b.x - a.x) < 0.2 else clampf((m.pos.x - m.half * 0.5 * hero.dir - a.x) / (b.x - a.x), 0.35, 1.0)
	return a.lerp(b, u)


func struck(m: Mob, _force: float) -> void:
	if game.drinks.own:                    # that was not the chain in her hands
		return
	biting = 9
	met = 0
	var hangs := hero.state == Hero.S.ATTACK and (hero.swing == "atk1" or hero.swing == "atk4" and hero.st != 21)      # the last blow of all throws him off
	if hangs and m.alive() and m.heavy < LIGHT and not m.armoured():
		m.held = EVERY + 3


## It is in something that does not give way.
func stopped(_m: Mob) -> void:
	biting = 9
	met = 0


# ------------------------------------------------------------------ the engine
func carried() -> void:
	var s := hero.sprite
	if s.who != art or hero.state == Hero.S.DEAD:
		on = 0.0
		s.jolt = Vector2.ZERO
		return
	var works := hero.state in [Hero.S.ATTACK, Hero.S.SLAM, Hero.S.SLAM_LAND, Hero.S.CUT]
	on = move_toward(on, 1.0 if works else 0.0, 0.30 if works else 0.035)
	biting = maxi(biting - 1, 0)
	var t: int = game.ticks
	if on > 0.55 or (on > 0.15 and t % 2 == 0):
		s.turn += 1
	var hard := 1.7 if biting > 0 else 0.8 * on
	s.jolt = Vector2(game.rng.randf_range(-hard, hard), game.rng.randf_range(-hard, hard) * 0.6) if on > 0.3 else Vector2.ZERO
	if biting > 0:
		Sfx.hold("motor_cut", -9.0, 0.94 - 0.10 * minf(at_it / DEEP, 1.0) + 0.05 * sin(t * 0.55))
		if t % 6 == 0:
			game.kick(Vector2(game.rng.randf_range(-1.0, 1.0), game.rng.randf_range(-1.0, 1.0)) * 0.022)
			game.rumble(0.45, 0.25, 0.14)
	elif on > 0.25:
		Sfx.hold("motor_rev", lerpf(-24.0, -13.0, on), 0.72 + 0.34 * on)
	else:
		Sfx.hold("motor", -23.0, 1.0)
	if t % (5 if on > 0.5 else 17) == 0:
		game.fx.puff(hero.pos + s.anchor("pipe"), 0.075 + 0.055 * on, Vector2(-hero.dir * 0.035, -0.032) * (0.6 + on), 24 + int(8.0 * on))
	if hero.state == Hero.S.SLAM_LAND and hero.st in [4, 7, 10]:        # it goes on drilling where she landed
		_bite(Rect2(-0.8, -1.8, 2.8, 2.1), 8.0, 1.0)
		game.fx.shower(hero.pos + Vector2(hero.dir * 0.75, -0.06), -PI * 0.5, 0.62, 7, 0.48)
		game.fx.shards(hero.pos + Vector2(hero.dir * 0.75, -0.06), hero.dir * 0.2, 2, game.fx.dust_light, 0.12)
