extends Arm
## The laser cannon. She goes down on one knee and holds the trigger, and one lamp after the other comes on: the more of them, the thicker
## the beam. It runs across the whole picture and through everybody, shields too, and it throws her back. Then the lamps are dark, the
## rails smoke, and she blows at her hair until there is something to do.
## In the air it points down ahead of her: it holds her there while it fills up, and the shot lifts her.

const REST := 2.0                ## lamps that are lit while she only carries it
const FILLS := 3.0 / 62.0        ## how much of a lamp comes with every tick she holds the trigger,
const RECOVERS := 2.0 / 42.0     ## and by itself, up to REST
const FADES := 1.0 / 45.0        ## what she has filled up and does not fire runs out again
const FLOATS := 46               ## ticks it can hold her in the air
const FAR := 34.0
## By the number of lamps:
const POWER := [0.0, 22.0, 45.0, 85.0, 140.0, 230.0]
const THICK := [0.0, 0.08, 0.14, 0.24, 0.36, 0.50]
const LASTS := [0, 8, 10, 13, 16, 20]                   ## ticks the beam can be seen
const BACK := [0.0, 0.10, 0.22, 0.42, 0.62, 0.90]       ## how far it pushes her over the floor, in cells,
const LIFT := [0.0, 0.10, 0.16, 0.20, 0.24, 0.29]       ## and up
const STOP := [0, 1, 2, 4, 6, 10]
const RED_CORD := 1.02
const TOPS := 3.0                ## a load from outside lights one lamp more, up to so many,
const KEEPS := 60                ## and it stays lit for so many ticks before it fades

var fill := REST
var lit := 0                     ## how many were lit when she fired
var floated := 0
var hot := 0                     ## ticks the rails still smoke
var kept := 0                    ## ticks until what is filled up begins to fade
var hits := {}
var beam := Beam.new()
var light := Node2D.new()        ## between the rails, while it fills up
var cable := Cord.new()          ## from the box at her hip


func _init() -> void:
	name = "laser"
	title = "LASER CANNON"
	tells = "hold to charge it, let go to fire"
	art = "hero_laser"
	is_gun = true
	flick = false
	rise = -1
	sure = true
	chain = []
	air = ["air_charge", "air_fire"]
	var plain := {hit = 9999, next = 0, free = 9999, jump = 0, power = 0.0, reach = Rect2(), lunge = 0.0, stop = 0, kick = 0.0, cut = 0.0}
	swings = {
		"charge": plain.merged({shoot = 9999, does = [[2, "sound", "step", -9.0, 0.8], [6, "dust", 0.0, 0.0, 0.4]]}),
		"fire": plain.merged({next = 10, free = 15, jump = 9, shoot = 14}, true),
		"air_charge": plain.merged({shoot = 9999, weight = 0.0}),
		"air_fire": plain.merged({next = 9, free = 14, jump = 7, shoot = 11, weight = 1.0}, true),
		"cool": plain.merged({free = 1}, true),
	}


func given_to(h: Hero) -> void:
	super(h)
	light.material = Pen.FLAT
	light.draw.connect(_draw_light)
	light.add_to_group("shines")
	for n: Node2D in [cable, light, beam]:
		h.before.add_child(n)
	cable.thick = 0.068
	beam.hide()
	stowed()


func gauge() -> Array[float]:
	var all: Array[float] = []
	for i in 5:
		all.append(clampf(fill - i, 0.0, 1.0))
	return all


func let_go() -> void:
	if hero:
		hero.sprite.jolt = Vector2.ZERO
	for n: Node2D in [cable, light, beam]:
		n.queue_free()


func rested() -> void:
	fill = REST
	hot = 0
	kept = 0


func topped() -> bool:
	if fill >= TOPS:
		return false
	fill = minf(fill + 1.0, TOPS)
	kept = KEEPS
	return true


func blows(_s: Dictionary) -> Array:
	return []


func goes_on() -> bool:
	return false


# ------------------------------------------------------------------ the trigger
func shoot() -> bool:
	if hero.pad.x != 0.0:
		hero.dir = signf(hero.pad.x)
	floated = 0 if hero.grounded else floated
	hero._swing("charge" if hero.grounded else "air_charge")
	return true


func swinging(s: Dictionary) -> void:
	super(s)
	match hero.swing:
		"charge", "air_charge": _load()
		"fire", "air_fire": _fire()
		"cool": _cool()


## Kneeling, or curled up in the air, for as long as the trigger is down.
func _load() -> void:
	var low := hero.swing == "charge"
	var ready := 6 if low else 4
	if hero.grounded != low:                                     # she has landed with it, or the floor is gone
		var t := mini(hero.st, ready)
		hero._swing("charge" if hero.grounded else "air_charge")
		hero.st = t
		hero.sprite.seek(t)
		return
	if hero.sprite.finished():
		hero.sprite.seek(ready + 1)                              # the last drawings go round
	if hero.pad.x != 0.0 and signf(hero.pad.x) != hero.dir:
		hero.dir = signf(hero.pad.x)
		game.fx.kick_up(hero.pos, hero.dir, 0.3)
	if low:
		hero.vel.x = 0.0
	elif floated < game.drinks.floats(FLOATS):
		floated += 1
		hero.vel.y = lerpf(hero.vel.y, 0.0 if game.drinks.has("hang") else 0.012, 0.22)
	else:
		hero.vel.y += Body.GRAVITY
	var was := int(fill)
	fill = minf(fill + FILLS, 5.0)
	var now := int(fill)
	if now > was:
		Sfx.play("lamp", -11.0 + now, 0.78 + 0.13 * now)
		if now == 5:
			game.fx.glint(_at("lens"), 0.62, Fx.FOAM)
			game.kick(Vector2(0, 0.02))
	Sfx.hold("charge", -24.0 + 2.6 * fill, 0.55 + 0.17 * fill)
	var k := pow(fill / 5.0, 3.0)
	hero.sprite.jolt = Vector2(randf_range(-1.0, 1.0), randf_range(-0.7, 0.7)) * k * 1.5
	if now >= 1 and hero.st >= ready and not hero.pad.shoot_held:
		lit = now
		fill = 0.0
		hits = {}
		hero._swing("fire" if low else "air_fire")


func _fire() -> void:
	var t := hero.st
	var d := hero.dir
	if t == 1:
		_goes_off()
	if beam.on():
		_burn()
	if hero.grounded:
		var n := 22.0
		var v: float = BACK[lit] * 3.0 / n * pow(maxf(1.0 - (t - 1) / n, 0.0), 2.0)
		if hero.level.goes_on(hero.pos, hero.pos.x - d * (hero.half + 0.35)):
			hero.vel.x = -d * v
		if v > 0.02 and t % 4 == 1:
			game.fx.kick_up(hero.pos + Vector2(-d * 0.42, 0), -d, 0.5 + 0.12 * lit)
			game.fx.kick_up(hero.pos + Vector2(d * 0.66, 0), -d, 0.3 + 0.10 * lit)
	if hero.sprite.finished():
		hero._swing("cool") if hero.grounded else hero._go(Hero.S.MOVE)


func _goes_off() -> void:
	var d := hero.dir
	game.drinks.shoots(self)
	hot = 90
	beam.rim = Edge.rim(self, Fx.PALE)
	beam.open(THICK[lit], LASTS[lit])
	Sfx.play("laser", -9.0 + 1.6 * lit, 1.62 - 0.15 * lit)
	if lit >= 4:
		Sfx.play("slam", -13.0 + 2.0 * lit, 1.15)
	game.kick(Vector2(-d * 0.045 * lit, 0.012 * lit))
	game.rattle(0.012 * lit, 6 + 3 * lit)
	game.punch(0.008 * lit, hero.pos + Vector2(d * 2.0, -1.3))
	game.birds.scare(hero.pos, 5.0 + 3.0 * lit)
	game.rumble(0.2 * lit, 0.2 * lit, 0.05 * lit)
	if not hero.grounded:
		hero.vel = Vector2(-d * 0.05 * lit, -LIFT[lit])
		hero.bump.y = 0.0
		hero.fall_from = minf(hero.fall_from, hero.pos.y)
	if lit == 5:
		game.impact(3)


## Everybody it goes through is hit once, whenever he comes into it.
func _burn() -> void:
	var from := _at("muzzle")
	var way := (from - _at("lens")).normalized()
	if hero.grounded and absf(way.y) < 0.09:                     # her breath may move it, the shot goes level
		way = Vector2(hero.dir, 0.0)
	var edge: float = game.cam.x + game.view.x + 1.0 if way.x > 0.0 else game.cam.x - 1.0
	var far := minf(FAR, maxf((edge - from.x) / way.x, 3.0))
	far = minf(far, game.swallowed(from, way, far))
	var ends: float = hero.level.reaches(from, way, far)
	var to := from + way * minf(ends, far)
	var bend: Bend = game.drinks.bends(self, from, way, minf(ends, far))
	var line := PackedVector2Array([from - way * 0.9, to])
	beam.path = PackedVector2Array()
	if bend:
		bend.through(game)
		beam.path = bend.pts
		line = bend.line(0.9)
		to = line[line.size() - 1]
		way = bend.way
		ends = bend.ends
	beam.tick(hero.pos, from, to, ends < INF)
	if beam.t < beam.life - 4:
		var n := 0
		for i in line.size() - 1:
			n += game.pierce(line[i], line[i + 1], THICK[lit] + 0.30, POWER[lit] * (2.0 if hero.edge > 0 else 1.0), 0.05 + 0.05 * lit, hits, hero.edge > 0, lit >= 4, self)
		if n > 0:
			game.freeze(STOP[lit])
			hero.edge = 0
	if ends < INF and beam.t % 3 == 1 and beam.t < beam.life - 3:
		var out := Vector2(-way.x, -absf(way.y) - 0.35)
		game.fx.shower(to, out.angle(), 0.5, 2 + lit, 0.30 + 0.05 * lit)
		if beam.t < 4:
			game.fx.shards(to, -way.x, 1 + lit * 2, game.fx.dust_light, 0.07 + 0.015 * lit)
			if way.y > 0.3:
				game.fx.land(Vector2(to.x, hero.level.floor_below(to.x, to.y - 0.5)), 1.0 + lit)


## A moment of her own, if nobody wants anything from her.
func _cool() -> void:
	if hero.st == 1:
		Sfx.play("steam", -17.0, 1.25)
	if hero.st in [11, 15]:
		var mouth := hero.pos + hero.sprite.anchor("head") + Vector2(hero.dir * 0.34, 0.02)
		var up := 0.06 if hero.st == 11 else -0.03
		game.fx.slash(mouth + Vector2(0, up), mouth + Vector2(hero.dir * 0.36, up - 0.20), -hero.dir * 0.12, 0.026, 13)
		if hero.st == 11:
			Sfx.play("dodge", -19.0, 1.7)


# ------------------------------------------------------------------ all the time
func carried() -> void:
	var filling := hero.state == Hero.S.ATTACK and hero.swing in ["charge", "air_charge"]
	if not filling:
		hero.sprite.jolt = Vector2.ZERO
		_settle()
	if hero.grounded:
		floated = 0
	var mine := hero.sprite.who == art
	light.visible = filling and mine
	light.queue_redraw()
	cable.visible = mine
	cable.tick(hero.pos, _at("box"), _at("plug"), Vector2.INF, RED_CORD)
	hero.sprite.turn = int(fill + 0.001)
	if beam.t < beam.life and not (hero.state == Hero.S.ATTACK and hero.swing in ["fire", "air_fire"]):
		beam.go_on(hero.pos)
	if hot > 0 and mine:
		hot -= 1
		if hot % 9 == 0 and hot < 72:
			game.fx.puff(_at("lens").lerp(_at("muzzle"), randf_range(0.1, 0.9)) + Vector2(0, -0.05), 0.06 + 0.0009 * hot, Vector2(hero.dir * 0.006, -0.022), 32)


func stowed() -> void:
	light.hide()
	cable.hide()
	if beam.on():
		beam.go_on(hero.pos)
	else:
		beam.hide()
	_settle()


## The lamps come back by themselves, but only to where they always are.
func _settle() -> void:
	if beam.on():
		return
	var was := int(fill)
	if fill < REST:
		fill = minf(fill + RECOVERS, REST)
	elif kept > 0:
		kept -= 1
	elif fill > REST:
		fill = maxf(fill - FADES, REST)
	if int(fill) > was and hero.arm == self:
		Sfx.play("lamp", -21.0, 0.7 + 0.1 * int(fill))


func _at(point: String) -> Vector2:
	return hero.pos + hero.sprite.anchor(point, Vector2(hero.dir * 0.8, -1.1))


## A thin line of light grows between the rails, and small sparks fall into it from all sides.
func _draw_light() -> void:
	var c := Art.CELL
	var a := hero.sprite.anchor("lens") * c + hero.sprite.jolt
	var b := hero.sprite.anchor("muzzle") * c + hero.sprite.jolt
	var way := (b - a).normalized()
	var k := clampf(fill / 5.0, 0.0, 1.0)
	var beat: int = game.ticks / 3
	var end := a.lerp(b, 0.35 + 0.95 * k) + way * (6.0 if beat % 2 == 0 else 0.0)
	var w := (0.035 + 0.075 * k) * c * (1.0 if beat % 2 == 0 else 0.82)
	var line := PackedVector2Array([a, a.lerp(end, 0.25), a.lerp(end, 0.6), end])
	Pen.stroke(light, line, w + 4.6, Fx.INK, 0.2)
	Pen.stroke(light, line, w + 0.6, Edge.rim(self, Fx.PALE), 0.2)
	Pen.stroke(light, line, w * 0.62, Fx.FOAM, 0.2)
	for i in 3 + int(fill * 1.6):
		var t := fposmod(game.ticks / 26.0 + i * 0.381, 1.0)
		var n := int(game.ticks / 26.0 + i * 0.381)
		var from := Vector2.from_angle(TAU * fposmod(i * 0.618 + n * 0.37, 1.0)) * (0.42 + 0.30 * fposmod(i * 0.73 + n * 0.21, 1.0)) * c
		var mid := a.lerp(b, 0.15 + 0.7 * fposmod(i * 0.29 + n * 0.53, 1.0))
		var p := mid + from * pow(1.0 - t, 0.8)
		var r := (0.016 + 0.026 * fposmod(i * 0.47, 1.0)) * c * minf(t * 5.0, 1.0)
		light.draw_circle(p, r + 1.6, Fx.INK, true, -1.0, true)
		light.draw_circle(p, r, Fx.FOAM, true, -1.0, true)
