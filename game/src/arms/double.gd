extends Arm
## The double-barrel. Two shots, very near and very loud: whoever stands right in front of it is thrown back, shield or not, and so is she.
## The first one comes at arm's length, the second from the hip. In the air it points at the ground: the first shot lifts her like one more
## jump, the second only slows her fall. Then it breaks open, the shells fly over her shoulder and two new ones go in, whatever she does
## meanwhile. Once that is done and she stands still, she goes on with her sword.

const POWER := 100.0             ## for whoever is right in front of it,
const WEAK := 0.32               ## and this much of it at the end of its reach
const CLOSE := 0.9               ## cells from the muzzle: as far as that it hits with all it has,
const REACH := 2.7               ## and no further than this
const HARD := 0.6                ## from this much on it takes people off their feet, and shields out of their hands
const PUSH := 0.50
const BACK := [0.50, 0.34]       ## how far a shot throws her back on the ground, the first one and the second, in cells
const LIFT := 0.345              ## and up into the air: as high as her second jump
const HOLDS := 0.09              ## the second one in the air
const OUT := 4                   ## ticks of the reload: it breaks open and the old shells fly out,
const IN := 23                   ## the new ones are in,
const SHUT := 25                 ## it snaps shut
const RELOAD := 39               ## and all of it, when she stands still for it
const TAKES := 4                 ## and of putting it away: she has the sword in her hand,
const PUTS := 19                 ## and the gun on her back
const TUCKED := 60               ## on her back it is loaded again after so many ticks
const TIDY := 170                ## one shell gone and nobody near: she puts a new one in anyway
const IN_A_ROW := 70             ## a second shot sooner than this comes from the hip
const PELLETS := 7
const SPREAD := 0.115            ## between two of them, in radians
const SHOWS := 5                 ## ticks of the flame

var loaded := 2
var loading := -1                ## ticks into the reload; -1: it is shut
var asked := 0                   ## the trigger was pulled while it was open: it goes off as soon as it is shut
var handing := -1                ## ticks into putting it away; 0: she will, as soon as she stands still
var tucked := 0
var idle := 0
var since := 99                  ## ticks since the last shot
var fired := 0
var hot := 0                     ## ticks the muzzle still smokes
var lifted := false              ## it has lifted her already, since she left the ground
var way := Vector2.RIGHT         ## of the last shot,
var spot := Vector2.ZERO         ## and where it came out
var ends: Array[float] = []      ## how far each of its pellets flies before it meets a wall
var flare := Node2D.new()


func _init() -> void:
	name = "double"
	title = "DOUBLE-BARREL"
	tells = "two shots up close, and one that lifts her into the air"
	art = "hero_double"
	is_gun = true
	sweeps_by = false                 # too short for that
	stands_for = {"open": "idle"}
	for n: String in SWORDS:
		stands_for["on_" + n] = "idle"
	flick = false
	rise = -1
	chain = []
	air = ["lift"]
	var plain := {hit = 9999, power = 0.0, reach = Rect2(), lunge = 0.0, stop = 0, kick = 0.0, cut = 0.0}
	swings = {
		"blast": plain.merged({fires = 5, next = 13, free = 19, jump = 11, shoot = 13}),
		"blast2": plain.merged({fires = 3, next = 11, free = 16, jump = 9, shoot = 9999}),
		"lift": plain.merged({fires = 2, next = 8, free = 14, jump = 9, shoot = 9, weight = 1.0}),
	}


func given_to(h: Hero) -> void:
	super(h)
	flare.material = Pen.FLAT
	flare.draw.connect(_draw_flare)
	flare.add_to_group("shines")
	flare.hide()
	h.before.add_child(flare)


func gauge() -> Array[float]:
	return [1.0 if loaded > 0 else 0.0, 1.0 if loaded > 1 else 0.0]


## While she puts it away it is in one hand and the sword in the other: these drawings show both.
func on_her_back() -> Arm:
	return null if hero.sprite.clip.name.begins_with("on_") else hero.sword


func let_go() -> void:
	flare.queue_free()


func rested() -> void:
	loaded = 2
	loading = -1
	asked = 0
	handing = -1
	tucked = 0
	idle = 0
	hot = 0
	since = 99


func goes_out() -> void:
	since = maxi(since, SHOWS)
	flare.hide()


func topped() -> bool:
	if loaded == 2:
		return false
	loaded = 2                                                   # both: one alone would come later than the two she loads by hand in the same roll
	loading = -1
	asked = 0
	tucked = 0
	return true


func blows(_s: Dictionary) -> Array:
	return []


func goes_on() -> bool:
	return false


# ------------------------------------------------------------------ which drawings
func clip(n: String, _starts: bool) -> String:
	if n != "idle":
		return n
	if loading >= 0 or loaded == 0:
		return "open"
	return "on_" + hero.sword.name if handing >= 0 and hero.sword != hero.lent else n      # not while the smith has her sword


func goes_on_from(n: String, t: int) -> int:
	if n == "open":
		return maxi(loading, 0)
	return maxi(handing, 0) if n.begins_with("on_") else (0 if n == "idle" else t)


# ------------------------------------------------------------------ the trigger
func shoot() -> bool:
	if loaded == 0 or (loading >= OUT and loading < SHUT):
		asked = 16
		Sfx.play("dry", -16.0, 1.05)
		return false
	loading = -1
	handing = -1
	if hero.pad.x != 0.0:
		hero.dir = signf(hero.pad.x)
	for s: String in ["blast", "lift"]:
		swings[s].shoot = 9999 if loaded == 1 else swings[s].jump + 1
	if not hero.grounded:
		hero._swing("lift")
		hero.vel.y *= 0.3                                        # she hangs there for the two ticks before it goes off
		hero.bump.y = 0.0
	else:
		hero._swing("blast2" if loaded == 1 and since < IN_A_ROW else "blast")
	return true


func swinging(s: Dictionary) -> void:
	super(s)
	var t: int = hero.st - s.fires
	var down := hero.swing == "lift"
	if t == 0:
		_fire(down)
	elif down:
		if hero.grounded and t > 0:
			hero._go(Hero.S.MOVE)
			hero.sprite.play("land", true)
	elif t > 0:
		_slide(t, BACK[0 if hero.swing == "blast" else 1])
	if not down and loaded > 0 and hero.pad.shoot_held and hero.st >= s.shoot:       # held down, it goes on with the second
		hero.shoot_buf = 2


## On her heels, backwards, and never over an edge.
func _slide(t: int, far: float) -> void:
	var d := hero.dir
	var v := far * 3.0 / 15.0 * pow(maxf(1.0 - (t - 1) / 15.0, 0.0), 2.0)
	if hero.level.goes_on(hero.pos, hero.pos.x - d * (hero.half + 0.35)):
		hero.vel.x = -d * v
	if v > 0.02 and t % 3 == 1:
		game.fx.kick_up(hero.pos + Vector2(-d * 0.50, 0), -d, 1.0 - 0.05 * t)
		game.fx.kick_up(hero.pos + Vector2(d * 0.45, 0), -d, 0.7 - 0.04 * t)


func _fire(down: bool) -> void:
	var d := hero.dir
	loaded -= 1
	fired += 1
	since = -1
	hot = 74
	way = Vector2(0, 1) if down else Vector2(d, 0)
	spot = _at("muzzle")
	var heart := Vector2(spot.x if down else hero.pos.x, hero.pos.y - 1.0 if down else spot.y)
	var out := absf((spot - heart).dot(way))
	spot = heart + way * minf(hero.level.reaches(heart, way, out), out)          # not on the other side of a wall
	ends.clear()
	for i in PELLETS:
		ends.append(minf(hero.level.reaches(spot, _pellet(i), REACH + 0.9), REACH + 0.9))
	var crit := hero.edge > 0
	game.drinks.shoots(self)
	var hard := _hits(down, crit)
	hard += game.blast(heart, way, out + REACH, POWER * (2.0 if crit else 1.0), out + CLOSE, WEAK, self)
	var n := game.ticks as int
	Sfx.play("boom", -1.5, (1.0 if loaded == 1 else 0.92) + 0.03 * sin(n))
	game.kick(Vector2(-way.x * 0.20, 0.06 - way.y * 0.18))
	game.rattle(0.060, 14)
	game.punch(0.05 if hard > 0 else 0.035, spot)
	game.rumble(1.0, 1.0, 0.2)
	game.freeze(9 if hard > 0 else 3)
	if hard > 0:
		game.impact(3 if crit else 2)
	game.birds.scare(hero.pos, 18.0)
	game.swat(Rect2(spot, Vector2.ZERO).expand(spot + way * REACH).grow(0.6), d)
	hero.sprite.squash = Vector2(0.92, 1.09) if down else Vector2(1.07, 0.94)
	if crit and hard > 0:
		hero.edge = 0
	for i in PELLETS:                                            # what it does to walls and floors
		if ends[i] < REACH + 0.9 and i % 2 == 0 and game.swallowed(spot, _pellet(i), ends[i]) == INF:
			var at := spot + _pellet(i) * ends[i]
			game.fx.prick(at, _pellet(i).angle(), 0.34)
			game.fx.shards(at, -way.x, 2, game.fx.dust_light, 0.09)
	if down:
		_up(d)
	else:
		game.fx.wind(hero.pos, d, 5, 1.5, 2.6)


## Straight down: up she goes.
func _up(d: float) -> void:
	var low := hero.level.floor_below(spot.x, spot.y - 0.2)
	if low - spot.y < 3.2:
		game.fx.land(Vector2(spot.x, low), 8.0 - 1.6 * (low - spot.y))
		game.fx.ring(Vector2(spot.x, low), 1.5, Fx.FOAM, 0.2, 14)
	hero.bump.y = 0.0
	hero.hold = 0
	hero.vel.y = minf(hero.vel.y, -game.drinks.lifts(HOLDS)) if lifted else -LIFT
	hero.vel.x -= d * 0.03
	hero.fall_from = minf(hero.fall_from, hero.pos.y)
	if not lifted:
		game.fx.fall_lines(hero.pos + Vector2(0, 0.6), 4)
	lifted = true


## Everybody in front of it, each by how near he is. Returns how many of them had it at close quarters.
func _hits(down: bool, crit: bool) -> int:
	var d := hero.dir
	var n := 0
	var blow := {}
	for m: Mob in game.mobs.duplicate():
		var gap := _gap(m, down)
		if not m.alive() or gap > REACH:
			continue
		var k := lerpf(1.0, WEAK, clampf((gap - CLOSE) / (REACH - CLOSE), 0.0, 1.0))
		var side := 0.0 if down else d
		var shield := m.guards(side, true)
		var them: Array[Mob] = [m]
		var b := m.box()
		m.met_at = Vector2(clampf(spot.x, b.position.x, b.end.x), b.position.y + 0.3) if down else Vector2(m.pos.x - d * m.half * 0.5, clampf(spot.y, b.position.y + 0.25, b.end.y - 0.25))
		m.torn = true
		var at := m.met_at
		var hit: int = game._hit(them, Rect2(spot, Vector2.ZERO).expand(spot + way * REACH).grow(0.5), POWER * k * (2.0 if crit else 1.0), side, PUSH * k, blow, 84.0 if down else 4.0, crit, k > HARD, self)
		m.met_at = Vector2.INF
		m.torn = false
		if hit == 0:
			continue
		game.fx.star(at, 0.7 + 0.6 * k, true)
		game.gore.spray(at, way.angle(), 0.55, int(46 * k), 1.05, 0.055, m.machine)
		if k > HARD:
			n += 1
			if shield and m.alive():                             # the shield is gone, and he goes after it
				m.bump.x += d * PUSH * k / m.heavy
	return n


## How far he is from the muzzle, or INF if he is not in its way. It opens like a funnel.
func _gap(m: Mob, down: bool) -> float:
	var b := m.box()
	var d := hero.dir
	var gap := 0.0
	if down:
		gap = maxf(b.position.y - spot.y, 0.0)
		var wide := 0.45 + 0.34 * gap
		if b.end.y < hero.pos.y - 0.2 or b.end.x < spot.x - wide or b.position.x > spot.x + wide:
			return INF
	else:
		var near := b.position.x if d > 0.0 else b.end.x
		var last := b.end.x if d > 0.0 else b.position.x
		if (last - hero.pos.x) * d < 0.0:                        # behind her
			return INF
		gap = maxf((near - spot.x) * d, 0.0)
		var high := 0.34 + 0.32 * gap
		if b.end.y < spot.y - high or b.position.y > spot.y + high:
			return INF
	return gap if hero.level.sees(hero.pos + Vector2(0, -1.2), m.middle()) else INF


func _pellet(i: int) -> Vector2:
	return way.rotated((i - (PELLETS - 1) * 0.5) * SPREAD)


# ------------------------------------------------------------------ all the time
func carried() -> void:
	var s := hero.sprite
	since += 1
	asked = maxi(asked - 1, 0)
	if hero.grounded:
		lifted = false
	if tucked > 0:                                               # it was being loaded behind her back, and that goes on
		if loaded == 0:
			loading = maxi(loading, tucked * SHUT / TUCKED)
		tucked = 0
	if loading >= 0:
		_load()
	elif loaded == 0 and hero.state != Hero.S.ATTACK:
		loading = 0
	idle = idle + 1 if s.clip.name == "idle" else 0
	if idle > TIDY and loaded < 2 and loading < 0 and not game.close_by(hero.pos, 12.0):
		loading = 0
	if s.clip.name.begins_with("on_"):
		_puts_away()
	s.turn = 1 if loading >= OUT - 1 and loading < SHUT else 0
	flare.visible = since < SHOWS
	flare.queue_redraw()
	if hot > 0:
		hot -= 1
		if hot > 66 and hot % 2 == 0:
			game.fx.puff(spot + way * randf_range(0.25, 1.1) + Vector2(randf_range(-0.1, 0.1), randf_range(-0.2, 0.2)), randf_range(0.14, 0.24), way * 0.05 + Vector2(0, -0.012), 34)
		elif hot < 60 and hot % 8 == 0 and loading < 0:
			game.fx.puff(_at("muzzle"), 0.05 + 0.0008 * hot, Vector2(0.004, -0.022), 30)


func stowed() -> void:
	since += 1
	asked = 0
	handing = -1
	idle = 0
	flare.hide()
	if hero.grounded:
		lifted = false
	if loaded < 2:
		tucked = maxi(tucked + 1, loading * TUCKED / SHUT)
		loading = -1
		if tucked >= TUCKED:
			rested()
			Sfx.play("shut", -19.0, 1.12)                        # the player hears that it is ready again


func _load() -> void:
	loading += 1
	var d := hero.dir
	match loading:
		OUT:
			Sfx.play("unlock", -8.0)
			for i in 2 - loaded:
				game.fx.drop("shell", _at("breech"), Vector2(-d * (0.075 + 0.04 * i), -0.20 - 0.03 * i), randf() * TAU, 260)
			for i in 2:
				game.fx.puff(_at("breech") + Vector2(-d * 0.1 * i, 0), 0.10, Vector2(-d * 0.02, -0.03), 28)
		OUT + 12:
			Sfx.play("brass", -15.0)
		IN:
			loaded = 2
			Sfx.play("mag_in", -12.0, 1.25)
		SHUT:
			Sfx.play("shut", -7.0)
			hero.sprite.squash = Vector2(1.02, 0.98)
			if asked > 0 or hero.pad.shoot_held:
				hero.shoot_buf = 3
	if loading >= (RELOAD if hero.sprite.clip.name == "open" else SHUT + 1):
		loading = -1
		handing = 0


## The sword comes over her shoulder, the gun goes behind her.
func _puts_away() -> void:
	handing += 1
	match handing:
		TAKES: Sfx.play("draw", -10.0)
		9: game.fx.glint(hero.pos + Vector2(-hero.dir * 0.1, -2.1), 0.5, Fx.FOAM)
		PUTS: Sfx.play("sheath", -14.0, 0.9)
	if hero.sprite.finished():
		handing = -1
		hero.draw_arm(hero.sword)


func _at(point: String) -> Vector2:
	return hero.pos + hero.sprite.anchor(point, Vector2(hero.dir * 1.0, -1.4))


# ------------------------------------------------------------------ the flame
## A star that stands ahead of the muzzle, gold outside and white inside, and the pellets that fly out of it like a fan.
func _draw_flare() -> void:
	var c := Art.CELL
	var t := clampi(since, 0, SHOWS - 1)
	var at := (spot - hero.pos) * c
	var roll := RandomNumberGenerator.new()
	roll.seed = fired * 977 + t / 2
	for i in PELLETS:
		var w := _pellet(i)
		var tip := minf(0.95 + 0.62 * t + 0.25 * roll.randf(), ends[i] if i < ends.size() else REACH)
		var tail := maxf(tip - 0.85, 0.25)
		if tip - tail < 0.1 or t > 4:
			continue
		var line := PackedVector2Array([at + w * tail * c, at + w * lerpf(tail, tip, 0.5) * c, at + w * tip * c])
		Pen.stroke(flare, line, 0.085 * c + 4.4, Fx.INK, 0.7)
		Pen.stroke(flare, line, 0.085 * c, Fx.FOAM, 0.7)
	var big: float = [1.0, 1.0, 1.16, 0.95, 0.60][t]
	Pen.shape(flare, _star(at, roll, big * c, 1.0), at + way * 0.2 * c * big, Edge.flash(self, Fx.HOT), 2.4)
	var within := Edge.inside(self)
	if within.a > 0.0:
		Pen.shape(flare, _star(at + way * 0.04 * c, roll, big * c * 0.70, 0.93), at + way * 0.17 * c * big, within, 1.8)
	Pen.shape(flare, _star(at + way * 0.06 * c, roll, big * c * (0.42 if within.a > 0.0 else 0.62), 0.92), at + way * 0.14 * c * big, Fx.FOAM, 1.8)


## The outline of it: long spikes ahead, short ones to the sides, hardly any behind.
func _star(at: Vector2, roll: RandomNumberGenerator, size: float, long: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 22:
		var a := TAU * (i + roll.randf_range(-0.20, 0.20)) / 22.0
		var ahead := maxf(cos(a), 0.0)
		var out := 0.34 + 0.16 * roll.randf() + 1.15 * long * pow(ahead, 3.0)
		if i % 2 == 1:
			out = 0.22 + 0.42 * pow(ahead, 2.0)
		pts.append(at + way.rotated(a) * out * size)
	return pts
