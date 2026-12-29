extends Node
## Presses everything at random, all over the place, and looks whether she ever gets into the ground, gets stuck or falls out of the world.
##   godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --rooms=station,decks,roofs,decks~ --seed=3 --scenes=60
##   godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --map=7 --seed=3 --scenes=60            a whole district (docs/district.md)
##   godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --plans=0,5,9 --seed=3 --scenes=60      the market in plain blocks
## A scene is twelve seconds from one place. For every find it prints the place, the move she was in, and the last ticks with their keys.
## With --foes everybody is there too and throws her about; she does not die of it.
## With --down she has down pressed again and again, mostly while she runs: she slides on her knees all over the place.
## With --earn=slide she has not learned that yet: then nothing takes her to the other side of a low hole.

const LONG := 720                        ## ticks of a scene
const STILL := 240                       ## so many of them in one place, whatever she presses: stuck
const PER_FRAME := 24
var game: Node
var keys: Keys
var plans: Array[int] = []
var in_rooms := false                    ## the rooms of the game, not the market in plain blocks
var n := 0
var scenes := 40
var scene := -1
var t := 0
var rng := RandomNumberGenerator.new()
var seed_ := 1
var area := Rect2()
var deep := 0                            ## ticks in a row she has been in the ground
var was := Vector2.ZERO                  ## where she stood one tick before
var last: Array[String] = []
var finds := {}
var count := 0
var trips := 0                           ## so often she has gone through a teleporter
var maps := 0                            ## and so often she has looked at the map to go
var looks := false
var slides := 0                          ## and so often she has gone down on her knees
var slid_in := 0                         ## ticks in a row she has been in the middle of somebody since then, standing still


class Keys extends Bot:
	var left := 0
	var x := 0.0
	var y := 0.0
	var held := false
	var often := false                   ## down again and again
	var down := 0
	var stands := 0                      ## for so many ticks she hardly leaves the spot and is keen on the key that takes

	func fill(pad: Pad) -> void:
		pad.clear()
		if left <= 0:
			left = rng.randi_range(4, 45)
			x = [1.0, 1.0, -1.0, -1.0, 0.0][rng.randi() % 5] if stands <= 0 or rng.randf() < 0.15 else 0.0
			y = [1.0, -1.0][int(rng.randf() < 0.2)] if rng.randf() < 0.3 else 0.0
			held = rng.randf() < 0.6
			pad.jump = rng.randf() < (0.55 if stands <= 0 else 0.08)
		left -= 1
		pad.x = x
		pad.y = y
		if often:
			if down <= -6 and rng.randf() < 0.09:
				down = rng.randi_range(1, 30)
			down -= 1
			pad.y = 1.0 if down > 0 else 0.0
		pad.jump_held = held
		var p := rng.randf()
		pad.jump = pad.jump or (p < 0.02 and stands <= 0)
		pad.attack = p > 0.02 and p < 0.05
		pad.dodge = p > 0.05 and p < 0.075
		pad.shoot = p > 0.075 and p < 0.08
		pad.take = p > 0.08 and p < (0.11 if stands <= 0 else 0.20)
		stands -= 1
		pad.take_held = pad.take


func _ready() -> void:
	plans = [0]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--plans="):
			plans.clear()
			for q in a.get_slice("=", 1).split(","):
				var from := int(q.get_slice("-", 0))
				for k in range(from, (int(q.get_slice("-", 1)) if "-" in q else from) + 1):
					plans.append(k)
		if a.begins_with("--scenes="):
			scenes = int(a.get_slice("=", 1))
		if a.begins_with("--seed="):
			seed_ = int(a.get_slice("=", 1))
		if a.begins_with("--rooms=") or a.begins_with("--plan=") or a.begins_with("--map="):
			in_rooms = true
	game = (load("res://main.tscn" if in_rooms else "res://district.tscn") as PackedScene).instantiate()
	if not in_rooms:
		game.market.wants = plans[0]
	if not "--foes" in OS.get_cmdline_user_args():
		game.only = PackedStringArray(["none"])
	add_child(game)
	game.set_physics_process(false)
	keys = Keys.new()
	keys.often = "--down" in OS.get_cmdline_user_args()
	keys.game = game
	game.bot = keys
	rng.seed = seed_
	_begin()


## Somewhere on a floor, with room for her.
func _begin() -> void:
	scene += 1
	if scene >= scenes:
		scene = 0
		n += 1
		if n >= plans.size():
			print("%d slides on her knees" % slides)
			print("%d scenes in %d %s%s: %s" % [count, game.level.rooms.size() if in_rooms else plans.size(), "rooms" if in_rooms else "markets", ", %d times through a teleporter, %d looks at the map" % [trips, maps] if game.road else "", "all good" if finds.is_empty() else "%d places to look at" % finds.size()])
			get_tree().quit(0 if finds.is_empty() else 1)
			return
		game.market.wants = plans[n]
		game.start()
	count += 1
	keys.rng.seed = hash([seed_, plans[n], scene])
	keys.left = 0
	keys.stands = 0
	var h: Hero = game.hero
	if game.road:
		game.road.ports.forget()
	h.tall = Hero.TALL                                     # the scene before may have left her under a low edge
	for q in 400:
		var r: Room = game.level.rooms[rng.randi() % game.level.rooms.size()]
		var x := r.at.x + rng.randf_range(2.5, r.w - 2.5)
		var at := Vector2(x, game.level.floor_below(x, r.at.y + rng.randf_range(2.0, r.h - 1.0)))
		h.pos = at
		if at.y < r.at.y + r.h and h._free(x, at.y - h.tall - 0.02) and not game.hers.inside(at + Vector2(0, -0.3)):
			break
	if game.road and scene % 4 == 1:                       # in every fourth scene she stands in a teleporter, and all of them are awake
		for p: Ports.Port in game.road.ports.all:
			p.t = maxi(p.t, 100)
		h.pos = game.road.ports.all[rng.randi() % game.road.ports.all.size()].at
		keys.stands = 200
	h.stand_at(h.pos)
	h.hp = h.hp_max
	game.frozen = 0                                        # a hit in the scene before must not hold this one still
	t = 0
	deep = 0
	area = Rect2(h.pos, Vector2.ZERO)
	last.clear()
	was = h.pos


func _physics_process(_d: float) -> void:
	for k in PER_FRAME:
		if n >= plans.size():
			return
		game.hero.hp = game.hero.hp_max
		game._physics_process(1.0 / 60.0)
		_look()


func _look() -> void:
	t += 1
	var h: Hero = game.hero
	if game.road:
		var ports: Ports = game.road.ports
		trips += int(ports.out_t == 1 and ports.busy())
		maps += int(ports.choosing and not looks)
		looks = ports.choosing
		if not ports.busy() and not h.visible:
			_found("nobody sees her")
	area = area.expand(h.pos)
	last.append("%d at %.2f, %.2f  going %.3f, %.3f  move %s/%d%s%s  keys %d,%d%s%s%s" % [t, h.pos.x, h.pos.y, h.vel.x, h.vel.y, Hero.S.keys()[h.state], h.st, " stands" if h.grounded else "",
			"" if h.drop_y <= Body.NOWHERE else " drops %.2f" % h.drop_y, int(game.pad.x), int(game.pad.y), " jump" if game.pad.jump else "", " strike" if game.pad.attack else "", " roll" if game.pad.dodge else ""])
	if last.size() > 14:
		last.pop_front()
	var goes: bool = game.train.rides() if in_rooms else game.goes      # the train is on its way
	if t % STILL == 0 and not goes:
		if maxf(area.size.x, area.size.y) < 1.2:
			_found("stuck")
		area = Rect2(h.pos, Vector2.ZERO)
	slides += int(h.state == Hero.S.SLIDE and h.st == 0)
	if h.state == Hero.S.SLIDE and h.st > 900:
		_found("slides for ever")
	slid_in = slid_in + 1 if h.state == Hero.S.MOVE and h.grounded and h.slid < 200 and absf(h.pos.x - h.last.x) < 0.01 and game.mobs.any(func(m: Mob) -> bool: return m.alive() and m.grounded and absf(m.pos.y - h.pos.y) < 0.5 and absf(m.pos.x - h.pos.x) < 0.25) else 0
	if slid_in == 30:
		_found("in the middle of somebody")
	for q: Dictionary in game.level.holes if not Moves.has("slide") else []:
		var mid: float = (q.x0 + q.x1) * 0.5
		if absf(h.pos.y - q.row) < 1.0 and absf(was.y - q.row) < 1.0 and (was.x < mid) != (h.pos.x < mid):
			_found("through a low hole")
	was = h.pos
	deep = deep + 1 if _in_ground(h) else 0
	if deep == 3:
		_found("in the ground")
	elif h.pos.y > game.level.rooms[game.here].at.y + game.level.rooms[game.here].h + 0.2 or h.pos.x < 0.0 or h.pos.x > game.level.w:
		_found("out of the world")
		_begin()
	elif t >= LONG or goes:
		if goes:
			game.start()
		_begin()


## Any part of her that is more than a hand deep in solid ground. While she pulls herself up she may graze the edge.
func _in_ground(h: Hero) -> bool:
	if h.state == Hero.S.MANTLE:
		return false
	if game.hers.inside(h.pos + Vector2(0, -0.3)) or game.hers.inside(h.pos + Vector2(0, -1.0)):
		return true
	for cy in range(floori(h.pos.y - h.tall + 0.12), floori(h.pos.y - 0.36) + 1):
		for cx in range(floori(h.pos.x - h.half + 0.08), floori(h.pos.x + h.half - 0.08) + 1):
			if game.hers.solid(cx, cy):
				return true
	return false


func _found(what: String) -> void:
	var h: Hero = game.hero
	var i: int = game.level.room_at(h.pos)
	var r: Room = game.level.rooms[i]
	var key := "%s in %s at %d,%d" % [what, r.name, floori(h.pos.x) - r.at.x, floori(h.pos.y)]
	if finds.has(key):
		finds[key] += 1
		return
	finds[key] = 1
	print("\n%s   (plan %d, scene %d)\n    %s" % [key, plans[n], scene, "\n    ".join(last)])
