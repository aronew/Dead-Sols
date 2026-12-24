extends Node
## Everything somebody does with a lift, with every lift of the market, in the game's own physics.
##   godot --headless --path game --fixed-fps 60 res://tests/lifts.tscn -- [--rooms=baths-1,lifthouse-3~] [--wild=8]
## Without --rooms it takes every room once, not the mirrored ones.
## She waits for it in the shaft, drops through it, standing or on its way, jumps in while it comes, hops about on it, rides with a shoulder
## over its edge, steps off at every balcony it passes, dies on it, cuts straight through from it, and presses everything at random round it.
## --wild: so many random scenes for every lift.

const Wild := preload("res://tests/wild.gd")

var game: Node
var keys: Keys
var book: Dictionary
var wild := 8
var count := 0
var finds := {}
var last := []
var lift: Lift
var room: Room
var balconies := 0
var deepest := 0                         ## ticks in a row she has been in the ground, in the scene that runs


class Keys extends Bot:
	var x := 0.0
	var y := 0.0
	var jump := false
	var held := false
	var strike := false
	var roll := false
	var random: Bot

	func fill(pad: Pad) -> void:
		if random:
			random.fill(pad)
			return
		pad.clear()
		pad.x = x
		pad.y = y
		pad.jump = jump
		pad.jump_held = jump or held
		pad.attack = strike
		pad.dodge = roll
		jump = false
		strike = false
		roll = false


func _ready() -> void:
	book = JSON.parse_string(FileAccess.get_file_as_string("res://districts/market.json"))
	var ids: Array = book.rooms.keys().filter(func(id: String) -> bool: return book.rooms[id].get("lifts", []) != [] and not id.ends_with("~"))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--rooms="):
			ids = Array(a.get_slice("=", 1).split(","))
		if a.begins_with("--wild="):
			wild = int(a.get_slice("=", 1))
	game = (load("res://district.tscn") as PackedScene).instantiate()
	game.only = PackedStringArray(["none"])
	game.market.wants = _plan(ids[0])
	add_child(game)
	game.set_physics_process(false)
	keys = Keys.new()
	keys.game = game
	game.bot = keys
	for id: String in ids:
		game.market.wants = _plan(id)
		game.start()
		await get_tree().process_frame
		for r: Room in game.level.rooms:
			if r.name == id:
				room = r
		for q: Lift in game.tall.lifts:
			if q.x0 >= room.at.x and q.x0 < room.at.x + room.w:
				lift = q
				var before := count
				var cuts: int = game.hero.cuts_done
				await _all()
				print("%s, columns %d to %d, rows %d to %d: %d scenes, %d cuts straight through" % [id, q.x0 - room.at.x, q.x1 - room.at.x, q.top, q.foot, count - before, game.hero.cuts_done - cuts])
	print("%d scenes with lifts in %d rooms, %d times off at a balcony: %s" % [count, ids.size(), balconies, "all good" if finds.is_empty() else "%d places to look at" % finds.size()])
	get_tree().quit(0 if finds.is_empty() else 1)


## The ground without its lifts.
func ground() -> Level:
	return game.tall.still


func _plan(id: String) -> int:
	for i in book.plans.size():
		if (book.plans[i].rooms as Array).has(id):
			return i
	return 0


func _all() -> void:
	var a := float(lift.x0)
	var b := float(lift.x1 + 1)
	for side: float in [-1.0, 1.0]:
		for x: float in _across():
			_waits_at_the_foot(side, x)
			for up: bool in [true, false]:
				_rides(side, x, up)
		for late in range(0, 80, 6):
			_jumps_in(side, late)
		_hops(side)
		for up: bool in [true, false]:
			_steps_off(side, up)
	for up: bool in [true, false]:
		_hops_once(up, false)
		_hops_once(up, true)
		_lets_go(up)
	await get_tree().process_frame
	for k in range(0, int(b - a) * 4):
		_drops_through(a + 0.125 + k * 0.25)
	for x: float in _across():
		for up: bool in [true, false]:
			_dies(x, up)
	await get_tree().process_frame
	for side: float in [-1.0, 1.0]:
		await _cuts(side)
	for k in wild:
		_at_random(k)
	keys.random = null
	await get_tree().process_frame


## Places in the shaft from one side to the other, the outermost right at its edge.
func _across() -> Array:
	var out := [lift.x0 + 0.02, lift.x0 + 0.2]
	for x in range(lift.x0, lift.x1 + 1):
		out.append(x + 0.5)
	return out + [lift.x1 + 0.8, lift.x1 + 0.98]


# ------------------------------------------------------------------ the scenes
## It is up. She comes along at its foot, stops somewhere in the shaft and waits.
func _waits_at_the_foot(side: float, x: float) -> void:
	_set_up(lift.top)
	if not _put(_beside(lift.foot, side)):
		return
	_run(620, func(_t: int) -> bool:
		var there := absf(x - game.hero.pos.x) < 0.3 and lift.over(game.hero.pos.x)
		keys.x = signf(x - game.hero.pos.x) if not there and game.hero.pos.y > lift.foot - 0.1 and not lift.on else 0.0
		return lift.y == lift.top and lift.on)
	_want(lift.y == lift.top and lift.on, "waits at the foot, and it does not take her up")


## She stands on it and rides.
func _rides(side: float, x: float, up: bool) -> void:
	var from := lift.foot if up else lift.top
	var to := lift.top if up else lift.foot
	_set_up(from)
	if not _put(Vector2(x, from)):
		return
	game.hero.dir = side
	_run(420, func(_t: int) -> bool: return lift.y == to)
	_want(lift.y == to and lift.on, "rides %s and does not arrive with it" % ("up" if up else "down"))


## It is at the foot. She comes along at the top and runs right in, sooner or later, while it comes up.
func _jumps_in(side: float, late: int) -> void:
	_set_up(lift.foot)
	if not _put(_beside(lift.top, side)):
		return
	var mid := (lift.x0 + lift.x1 + 1) * 0.5
	_run(700, func(t: int) -> bool:
		keys.x = signf(mid - game.hero.pos.x) if t >= late and absf(mid - game.hero.pos.x) > 0.4 else 0.0
		return lift.y == lift.foot and lift.on)
	_want(lift.y == lift.foot and lift.on, "jumps in while it comes up, and does not get down with it")


## It passes a balcony at full speed. She holds the stick that way, from near the edge, and has to get off there. On the way down she has to
## be over boards in time: whoever comes from below them falls past.
func _steps_off(side: float, up: bool) -> void:
	var rim := float(lift.x0) if side < 0.0 else float(lift.x1 + 1)
	for row in range(int(lift.top) + 2, int(lift.foot) - 1):
		if absf(ground().floor_below(rim + side * 0.5, row - 0.5) - row) > 0.01 or not game.hero._free(rim + side * 0.5, row - game.hero.tall - 0.02):
			continue
		var boards: bool = not ground().solid(floori(rim + side * 0.5), row)
		for early: float in ([1.8, 2.6] if boards and not up else [0.6, 1.2]):
			_set_up(clampf(row + (early if up else -early), lift.top, lift.foot))
			_put(Vector2(rim - side * 0.5, lift.y))
			lift.goal = lift.top if up else lift.foot
			lift.vel = -Lift.SPEED if up else Lift.SPEED
			lift.been = true
			lift.on = true
			keys.x = side
			_run(40, func(_t: int) -> bool: return game.hero.grounded and not lift.over(game.hero.pos.x))
			_want(not lift.over(game.hero.pos.x) and absf(game.hero.pos.y - row) < 0.6, "cannot step off at a balcony it passes going %s" % ("up" if up else "down"))
			balconies += 1


## She rides up, and hops all the time.
func _hops(side: float) -> void:
	_set_up(lift.foot)
	_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.foot))
	game.hero.dir = side
	_run(40, func(_t: int) -> bool: return false)
	_run(900, func(t: int) -> bool:
		keys.jump = t % 37 == 0
		return false)
	_want(absf(game.hero.pos.y - lift.top) < 5.0 and lift.y == lift.top, "hops on it, and it does not stay up with her")


## She hops once at any moment of the way, with a second jump or without, and touches no key any more. She arrives where she was going to,
## and it stays there.
func _hops_once(up: bool, twice: bool) -> void:
	var to := lift.top if up else lift.foot
	for k in range(6 if twice else 0, 200, 13):
		_set_up(lift.foot if up else lift.top)
		_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.y))
		_run(Lift.WAIT + 2 + k, func(_t: int) -> bool: return lift.y == to)
		if lift.y == to:
			return
		_run(34, func(t: int) -> bool:
			keys.jump = t == 0 or (twice and t == 20)
			keys.held = t < 14
			return false)
		keys.held = false
		var there := [0]
		_run(500, func(_t: int) -> bool:
			there[0] = there[0] + 1 if lift.on and lift.y == to else 0
			return there[0] > Lift.WAIT + 20)
		_want(there[0] > Lift.WAIT, "hops once on the way %s%s, and does not stay where it was going" % ["up" if up else "down", ", with a second jump" if twice else ""])


## Down and jump at any moment of the way: she falls out from under her feet, and it does not catch her again.
func _lets_go(up: bool) -> void:
	var to := lift.top if up else lift.foot
	for k in range(0, 200, 5):
		_set_up(lift.foot if up else lift.top)
		_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.y))
		_run(Lift.WAIT + 2 + k, func(_t: int) -> bool: return lift.y == to)
		if lift.y == to:
			return
		if lift.foot - lift.y < 1.2:                       # right over the floor there is nothing to let go of
			continue
		keys.y = 1.0
		keys.jump = true
		_run(1, func(_t: int) -> bool: return false)
		keys.y = 0.0
		var h: Hero = game.hero
		_run(60, func(_t: int) -> bool: return h.grounded or h.pos.y > lift.y + 1.0)
		_want(not lift.on and h.pos.y > lift.y + 0.5, "lets herself drop through it on the way %s, and is back on it" % ("up" if up else "down"))


## It is up with her on it. She drops through it, stands still where she comes down, and waits.
func _drops_through(x: float) -> void:
	_set_up(lift.top)
	lift.been = true
	_put(Vector2(x, lift.top))
	_run(3, func(_t: int) -> bool: return false)
	keys.y = 1.0
	keys.jump = true
	_run(1, func(_t: int) -> bool: return false)
	keys.y = 0.0
	_run(120, func(_t: int) -> bool: return game.hero.grounded)
	if absf(game.hero.pos.y - lift.foot) > 0.1:            # on a balcony on the way down
		return
	_run(600, func(_t: int) -> bool: return lift.y == lift.top and lift.on)
	_want(lift.y == lift.top and lift.on, "drops through it and waits, and it does not take her up again")


## Struck dead on the way: she stays on it.
func _dies(x: float, up: bool) -> void:
	_set_up(lift.foot if up else lift.top)
	if not _put(Vector2(x, lift.y)):
		return
	_run(60, func(_t: int) -> bool: return false)
	var h: Hero = game.hero
	h.safe = 0
	h.hp = 1.0
	h.hurt(50.0, h.pos.x - 1.0, h.pos + Vector2(0, -1))
	_want(h.state == Hero.S.DEAD, "does not die of a blow")
	_run(120, func(_t: int) -> bool: return false, true)
	_want(absf(h.pos.y - lift.y) < 0.01 or not lift.over(h.pos.x), "dies on it, and it leaves her behind")
	h.hp = h.hp_max


## Somebody beside the shaft is off balance, on every floor it passes. She cuts straight through from it, at every moment on the way.
func _cuts(side: float) -> void:
	var x := lift.x0 - 2.0 if side < 0.0 else lift.x1 + 3.0
	var row: float = ground().floor_below(x, lift.top - 1.0)
	while row <= lift.foot + 0.1:
		for up: bool in [true, false]:
			for k in 9:
				var goal := lift.top if up else lift.foot
				_set_up(clampf(row + (k - 4) * 0.37, lift.top, lift.foot))
				lift.goal = goal
				lift.been = true
				lift.vel = -Lift.SPEED if up else Lift.SPEED
				_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.y))
				lift.on = true
				game.hero.dir = side
				var m: Mob = game.make("riot", Vector2(x, row))
				m.stun_time = 100000
				m.hp = 100000.0
				m.hp_max = m.hp
				m.go("stagger", "stagger")
				_run(150, func(t: int) -> bool:
					keys.strike = t == 0
					keys.x = side if t > 60 else 0.0
					return false)
				m.dead = true
				game._physics_process(1.0 / 60.0)
			await get_tree().process_frame
		for k in 8:                                        # the same out of the air, just before she comes down on it while it rises
			_set_up(clampf(row + (k - 2) * 0.4, lift.top, lift.foot))
			lift.goal = lift.top
			lift.been = true
			lift.hop = k % 2 == 0
			lift.vel = -Lift.SPEED if lift.hop else -Lift.EMPTY
			_put(Vector2((lift.x0 + lift.x1 + 1) * 0.5, lift.y - 0.2 - 0.3 * (k % 3)))
			game.hero.grounded = false
			game.hero.vel.y = 0.15
			game.hero.dir = side
			var m: Mob = game.make("riot", Vector2(x, row))
			m.stun_time = 100000
			m.hp = 100000.0
			m.hp_max = m.hp
			m.go("stagger", "stagger")
			_run(70, func(t: int) -> bool:
				keys.strike = t == 0
				return false)
			m.dead = true
			game._physics_process(1.0 / 60.0)
		await get_tree().process_frame
		var next: float = ground().floor_below(x, row + 2.0)
		row = maxf(next, row + 1.0)


func _at_random(k: int) -> void:
	_set_up(lift.top if k % 2 else lift.foot)
	var r := Wild.Keys.new()
	r.rng.seed = hash([room.name, lift.x0, k])
	for i in 60:
		var x := r.rng.randf_range(lift.x0 - 6.0, lift.x1 + 7.0)
		if _put(Vector2(x, ground().floor_below(x, r.rng.randf_range(lift.top - 4.0, lift.foot - 0.5)))):
			break
	keys.random = r
	_run(500, func(_t: int) -> bool: return false)
	keys.random = null


# ------------------------------------------------------------------ what they are made of
func _set_up(row: float) -> void:
	lift.put(row)
	lift.been = false
	game.ending = 0                                        # whoever has died in the scene before does not start the game over in this one
	keys.x = 0.0
	keys.y = 0.0
	keys.held = false
	keys.random = null
	deepest = 0
	last.clear()
	count += 1


## As far from the shaft as the floor goes on, but not more than ten columns.
func _beside(row: float, side: float) -> Vector2:
	var x := lift.x0 - 0.6 if side < 0.0 else lift.x1 + 1.6
	for k in 10:
		var on := x + side
		if not game.hero._free(on, row - game.hero.tall - 0.02) or absf(ground().floor_below(on, row - 0.5) - row) > 0.01:
			break
		x = on
	return Vector2(x, row)


## False: there is no room for her, or no floor.
func _put(at: Vector2) -> bool:
	var h: Hero = game.hero
	if not h._free(at.x, at.y - h.tall - 0.02) or (not lift.over(at.x) and absf(ground().floor_below(at.x, at.y - 0.5) - at.y) > 0.01):
		count -= 1
		return false
	h.pos = at
	h.last = at
	h.vel = Vector2.ZERO
	h.bump = Vector2.ZERO
	h.grounded = true
	h.fall_from = at.y
	h.drop_y = Body.NOWHERE
	h.hp = h.hp_max
	h._go(Hero.S.MOVE)
	game.here = game.level.room_at(at.x)
	return true


func _run(ticks: int, enough: Callable, dead := false) -> void:
	var h: Hero = game.hero
	for t in ticks:
		if enough.call(t):
			return
		if not dead:
			h.hp = h.hp_max
		game._physics_process(1.0 / 60.0)
		last.append([t, h.pos.x - room.at.x, h.pos.y, h.vel.x, h.vel.y, Hero.S.keys()[h.state], h.st, " stands" if h.grounded else "", lift.y, lift.vel, " with her" if lift.on else "", int(keys.x), int(keys.y)])
		if last.size() > 14:
			last.pop_front()
		deepest = deepest + 1 if _in_ground(h) else 0
		if deepest == 3:
			_want(false, "in the ground")
		if h.pos.y > lift.foot + 0.02 and lift.over(h.pos.x) and ground().solid(floori(h.pos.x), floori(lift.foot + 0.5)) and h.pos.y < lift.foot + 1.0:
			_want(false, "pushed into the floor")


func _in_ground(h: Hero) -> bool:
	if h.state == Hero.S.MANTLE:
		return false
	if game.level.inside(h.pos + Vector2(0, -0.3)) or game.level.inside(h.pos + Vector2(0, -1.0)):
		return true
	for cy in range(floori(h.pos.y - h.tall + 0.12), floori(h.pos.y - 0.36) + 1):
		for cx in range(floori(h.pos.x - h.half + 0.08), floori(h.pos.x + h.half - 0.08) + 1):
			if game.level.solid(cx, cy):
				return true
	return false


func _want(good: bool, what: String) -> void:
	if good:
		return
	var key := "%s in %s, lift at %d" % [what, room.name, lift.x0 - room.at.x]
	finds[key] = finds.get(key, 0) + 1
	if finds[key] == 1:
		print("\nShe %s" % key)
		for q: Array in last:
			print("    %d at %.2f, %.3f  going %.3f, %.3f  move %s/%d%s  lift %.3f going %.3f%s  keys %d,%d" % q)
