extends Drink
## Corkscrew: her shots bend towards the last one she has cut. A small steady light sits on him; it goes over to the next one with the next cut, and out when he dies.
## How such a way is found stands in bend.gd, how it is drawn in volley.gd and beam.gd.

const FAR := 12.0                ## he is no further away than this, and she can see him
const ROUNDS := [2.6, 1.9, 1.3]  ## how wide a half circle is, if there is room for it
const BEAMS := [2.4, 1.7]        ## and that of a beam
const STREAK := 50.0             ## what the streak of the double-barrel does,
const REACH := 8.0               ## and how far away he can be for it
const SHINES := 5                ## ticks the light takes to come on

var who: Mob
var cut: Array[Mob] = []         ## in this tick
var since := 0                   ## ticks he has had it
var streak: Volley               ## of the double-barrel
var blast: Arm                   ## which has just gone off
var bent := -99                  ## when the last shot was bent
var lane := {}                   ## of the beam that is on: how far straight, which way round, where to
var light := Node2D.new()
var dice := RandomNumberGenerator.new()


func drunk() -> void:
	light.material = Pen.FLAT
	light.draw.connect(_draw)
	light.hide()
	game.fx.add_child(light)
	streak = Volley.new()
	streak.game = game
	streak.power = STREAK
	streak.push = 0.05
	streak.big = 2.1
	game.fx.add_child(streak)


func over() -> void:
	light.queue_free()
	streak.queue_free()


func dropped() -> void:
	who = null
	cut.clear()
	blast = null
	lane = {}
	streak.rounds.clear()
	streak.queue_redraw()
	light.hide()


func hit(m: Mob, _power: float, by: Arm) -> void:
	if by and not by.is_gun:
		cut.append(m)


func opened(m: Mob, power: float, by: Arm) -> void:
	hit(m, power, by)


func killed(m: Mob) -> void:
	if m == who:
		who = null
		light.hide()


func shoots(gun: Arm) -> void:
	lane = {}
	if gun.name == "double":
		blast = gun


func tick() -> void:
	if blast:
		_streak()
	streak.tick(hero.edge > 0)


func world() -> void:
	since += 1
	if who and not (is_instance_valid(who) and who.alive()):
		who = null
	var best := INF
	for m in cut:                                                # of all she has cut at once, the nearest
		if is_instance_valid(m) and m.alive() and absf(m.pos.x - hero.pos.x) < best:
			best = absf(m.pos.x - hero.pos.x)
			if m != who:
				since = 0
			who = m
	cut.clear()
	light.visible = who != null
	if who:
		light.position = who.middle() * Art.CELL
		light.queue_redraw()


## Can a shot of hers go to him from here?
func _open(from: Vector2, far: float) -> bool:
	if who == null or not is_instance_valid(who) or not who.alive():
		return false
	var m := who.middle()
	var eyes := hero.pos + Vector2(0, -1.4)
	return from.distance_to(m) < far and hero.level.sees(eyes, m) and not game.shut_off(eyes, m) and Rect2(game.cam, game.view).grow(0.5).has_point(m)


func bends(by: Arm, from: Vector2, way: Vector2, far: float) -> Bend:
	if by.name == "laser":
		return _beam(from, way, far, by)
	if not _open(from, FAR):
		return null
	var free := who.tall * 0.22                                   # not all of them at the same spot
	var goal := who.middle() + Vector2(dice.randf_range(-0.12, 0.12), dice.randf_range(-free, free))
	if absf(way.angle_to(goal - from)) < 0.02:
		return null
	var out := Bend.find(game, from, way, goal, ROUNDS)
	if out:
		out.follows(who)
		_did()
	return out


func _did() -> void:
	if game.ticks - bent > 40:
		game.drinks.did(id)
	if game.ticks - bent > 16:
		Sfx.play("curl", -15.0, dice.randf_range(0.95, 1.12))
		bent = game.ticks


# ------------------------------------------------------------------ the double-barrel: one of its shots leaves the others
func _streak() -> void:
	var gun := blast
	blast = null
	var from: Vector2 = gun.get("spot")
	var way: Vector2 = gun.get("way")
	if not _open(from, REACH) or gun.call("_gap", who, way.y > 0.5) < INF:        # he has had the blast itself
		return
	var bend := Bend.find(game, from, way, who.middle(), ROUNDS)
	if bend:
		bend.follows(who)
		streak.by = gun
		var past := {self: true}                                      # only he gets it: the others have had the blast
		for m: Mob in game.mobs:
			if m != who:
				past[m] = true
		streak.fire(from, way, 0.0, 0.0, hero.edge > 0, bend, past)
		_did()


# ------------------------------------------------------------------ the laser cannon: one corner, for as long as the beam is on
## The way of the beam in this tick. It goes straight until it has met somebody, or if nobody is there until it is round enough, and then to him.
func _beam(from: Vector2, way: Vector2, far: float, by: Arm) -> Bend:
	if lane.is_empty():
		lane = _lane(from, way, far, by)
		if not lane.none:
			_did()
	if lane.none:
		return null
	if who:
		lane.goal = who.middle()
	var out := Bend.new(from, way, lane.goal, 0.2)
	out.round = lane.round
	out.side = lane.side
	out.straight = lane.straight
	return out


func _lane(from: Vector2, way: Vector2, far: float, by: Arm) -> Dictionary:
	var none := {none = true}
	if not _open(from, FAR + 6.0) or hero.pos.distance_to(who.pos) > FAR:
		return none
	var to := from + way * far
	var them: Array[Mob] = game.in_line(from - way * 0.9, to, 0.3)
	if who in them:
		return none
	var ahead := (who.middle() - from).dot(way)
	var tries := [clampf(ahead * 0.35, 1.2, 5.0), 1.2, 0.5]
	if not them.is_empty():
		tries = [(them[0].middle() - from).dot(way) + them[0].half + 0.3]
	for straight: float in tries:
		if straight < far:
			var way_ := Bend.find(game, from, way, who.middle(), BEAMS, 0.2, maxf(straight, 0.0))
			if way_:
				return {none = false, round = way_.round, side = way_.side, straight = way_.straight, goal = who.middle()}
	return none


# ------------------------------------------------------------------ the light on him
## A pearl with a tail that has turned once round it: as big as a hand, and always the same.
func _draw() -> void:
	if who == null:
		return
	var c := Art.CELL
	var k := smoothstep(0.0, 1.0, minf(float(since + 1) / SHINES, 1.0))
	var line := PackedVector2Array()
	for i in 23:
		var u := i / 22.0
		line.append(Vector2.from_angle(-2.4 + u * TAU * 1.12) * lerpf(0.29, 0.13, u) * c * k)
	Pen.stroke(light, line, 0.115 * c * k, Fx.INK, 0.75)
	Pen.stroke(light, line, 0.068 * c * k, colour, 0.75)
	light.draw_circle(Vector2.ZERO, 0.088 * c * k, Fx.INK, true, -1.0, true)
	light.draw_circle(Vector2.ZERO, 0.062 * c * k, Fx.FOAM, true, -1.0, true)
