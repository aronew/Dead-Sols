extends Arm
## The red SMG. Every shot is weak and there are many of them, and it is the only gun that fires while she does whatever else she does:
## she runs and jumps with the trigger down. A dodge with the trigger down is a slide on both knees, the second jump a somersault that fires
## on the way round, and whoever follows her while she runs is shot at over her shoulder.
## After thirty shots the magazine drops out by itself and a new one goes in, whatever she does meanwhile.

const RATE := 5                  ## ticks between two shots
const BURST := 3                 ## a short pull gives that many
const POWER := 6.5
const MAGAZINE := 30
const RELOAD := 51               ## ticks of the reload:
const OUT := 3                   ## the old magazine drops out,
const IN := 31                   ## the new one is in,
const BOLT := 35                 ## and from here on it can fire again
const DROPS := 9                 ## ticks after the last shot before that begins
const TIDY := 170                ## standing about for so long with nobody near, she puts a new one in anyway
const TUCKED := 60               ## and on her back it is full again after so many
const FAR := 17.0
const HELP := 0.24               ## how far a shot bends towards somebody who stands near its way, in radians
const FOLLOWS := 9.0             ## how near somebody behind her must be
const LOOKS := 18                ## ticks the gun goes on pointing back after that
const HOLDS := 16                ## and up, after the last shot
const FLAME := Color("fff2bd")

var rounds := MAGAZINE
var loading := -1                ## ticks into the reload; -1: it is ready
var wait := 0                    ## ticks until it can fire again
var pull := 0                    ## shots that are still to come after a short pull
var firing := 0
var back := 0                    ## the gun points behind her for so long
var since := 99                  ## ticks since the last shot
var fired := 0
var idle := 0
var tucked := 0
var way := Vector2.RIGHT         ## of the last shot
var shots := Volley.new()
var flare := Node2D.new()


func _init() -> void:
	name = "smg"
	title = "RED SMG"
	tells = "hold to fire, whatever else she does"
	art = "hero_smg"
	is_gun = true
	on_the_move = true
	stands_for = {"shoot": "idle", "reload": "idle", "run_back": "run", "slide": "roll", "flip_fire": "flip"}
	flick = false
	rise = -1
	chain = []
	air = []
	swings = {}


func given_to(h: Hero) -> void:
	super(h)
	shots.game = game
	shots.by = self
	shots.power = POWER
	game.fx.add_child(shots)
	flare.material = Pen.FLAT
	flare.draw.connect(_draw_flare)
	flare.add_to_group("shines")
	h.before.add_child(flare)


func gauge() -> Array[float]:
	return [clampf(float(loading) / IN, 0.0, 1.0) if loading >= 0 and rounds < MAGAZINE else float(rounds) / MAGAZINE]


func let_go() -> void:
	if hero:
		hero.sprite.jolt = Vector2.ZERO
	shots.queue_free()
	flare.queue_free()


func rested() -> void:
	rounds = MAGAZINE
	loading = -1
	wait = 0
	pull = 0
	firing = 0
	back = 0
	tucked = 0


func blows(_s: Dictionary) -> Array:
	return []


func goes_on() -> bool:
	return false


# ------------------------------------------------------------------ which drawings
func clip(n: String, starts: bool) -> String:
	match n:
		"idle":
			return "reload" if loading >= 0 else ("shoot" if firing > 0 else "idle")
		"run":
			return "run_back" if back > 0 else "run"
		"roll", "flip":                                          # what it began as it stays, unless the trigger comes early
			var own := "slide" if n == "roll" else "flip_fire"
			var now := hero.sprite.clip.name
			if not starts and (now == own or hero.sprite.time >= 12):
				return now
			return own if _pulled() and _ready() else n
	return n


func goes_on_from(n: String, t: int) -> int:
	return loading if n == "reload" else (0 if n in ["shoot", "idle"] else t)


# ------------------------------------------------------------------ the trigger
func shoot() -> bool:
	if _ready():
		pull = BURST
	else:
		Sfx.play("dry", -16.0, 1.2)
	return false


func _pulled() -> bool:
	return hero.pad.shoot_held or pull > 0


func _ready() -> bool:
	return rounds > 0 and (loading < 0 or loading >= BOLT)


func carried() -> void:
	var s := hero.sprite
	since += 1
	tucked = 0
	wait = maxi(wait - 1, 0)
	firing = maxi(firing - 1, 0)
	back = maxi(back - 1, 0)
	shots.tick(hero.edge > 0)
	var can := hero.state == Hero.S.MOVE or hero.state == Hero.S.DODGE
	if not can:
		pull = 0
	if can and _pulled() and _ready():
		loading = -1
		firing = HOLDS
		_look_back()
		if wait == 0 and _points():
			_shot()
	elif loading >= 0:
		_load()
	elif rounds == 0 and since > DROPS:
		loading = 0
	idle = idle + 1 if s.clip.name == "idle" and firing == 0 else 0
	if idle > TIDY and rounds < MAGAZINE and loading < 0 and not game.close_by(hero.pos, 12.0):
		loading = 0
	if s.clip.name == "shoot":                                  # the knock belongs to the shot, not to the drawing's own time
		s.seek((fired % 2) * RATE + mini(since, RATE - 1))
	s.turn = 1 if loading >= OUT and loading < IN else 0
	s.jolt = Vector2(-signf(way.x) * [2.4, 1.6, 0.8][since], 0.0) if since < 3 else Vector2.ZERO
	flare.visible = since < 3
	flare.queue_redraw()
	if s.clip.name == "slide" and hero.grounded and s.time in [3, 6, 9, 12, 15]:
		game.fx.kick_up(hero.pos + Vector2(-hero.dir * 0.55, 0), -hero.dir, 0.95 - 0.03 * s.time)


func stowed() -> void:
	since += 1
	flare.hide()
	shots.tick(hero.edge > 0)
	pull = 0
	firing = 0
	back = 0
	if rounds < MAGAZINE or loading >= 0:
		tucked += 1
		if tucked > TUCKED:
			rested()


## Does it point ahead, or back over her shoulder? In a somersault it may point anywhere.
func _points() -> bool:
	var n := hero.sprite.clip.name
	if n in ["roll", "flip", "mantle", "heal", "hurt"]:
		return false
	var d := (_at("muzzle") - _at("breech")).normalized()
	if n == "flip_fire":
		return hero.sprite.time >= 2
	return d.x * hero.dir < -0.9 if n == "run_back" else d.x * hero.dir > 0.9


func _look_back() -> void:
	if hero._doing() == "run" and _somebody(-hero.dir, FOLLOWS) and not _somebody(hero.dir, FOLLOWS + 2.0):
		back = LOOKS


func _somebody(side: float, far: float) -> bool:
	for m: Mob in game.mobs:
		var d := (m.pos.x - hero.pos.x) * side
		if m.alive() and d > 0.2 and d < far and absf(m.middle().y - hero.pos.y + 1.1) < 2.4 and hero.level.sees(hero.pos + Vector2(0, -1.3), m.middle()):
			return true
	return false


func _shot() -> void:
	var from := _at("muzzle")
	way = _aim(from, (from - _at("breech")).normalized())
	rounds -= 1
	fired += 1
	pull = maxi(pull - 1, 0)
	since = 0
	wait = RATE
	var edge: float = game.cam.x + game.view.x + 1.0 if way.x > 0.0 else game.cam.x - 1.0
	var far := minf(FAR, maxf((edge - from.x) / (way.x if absf(way.x) > 0.05 else 0.05 * signf(way.x)), 2.0))
	shots.fire(from, way, far, maxf((from.x - hero.pos.x) * signf(way.x), 0.0) if hero.sprite.clip.name != "flip_fire" else 0.7, hero.edge > 0)
	Sfx.play("shot", -13.0, randf_range(0.98, 1.10))
	game.fx.drop("casing", _at("breech"), Vector2(-hero.dir * randf_range(0.03, 0.09), -randf_range(0.11, 0.17)), randf() * TAU, 90)
	game.kick(Vector2(-signf(way.x) * 0.010, randf_range(-0.004, 0.004)))
	game.rumble(0.12, 0.0, 0.05)
	if fired % 4 == 1:
		game.birds.scare(hero.pos, 7.0)
	if rounds == 0:
		pull = 0
		Sfx.play("dry", -12.0)


## Where a shot goes: along the barrel, level if that is nearly level, and a little towards whoever stands close to its way.
func _aim(from: Vector2, along: Vector2) -> Vector2:
	var best := HELP
	var to := along
	if absf(along.y) < 0.16:
		to = Vector2(signf(along.x), 0.0)
	for m: Mob in game.mobs:
		var d := m.middle() - from
		if not m.alive() or d.length() > FAR or d.length() < 0.8:
			continue
		var reach := m.tall * 0.38                                # it need not be his middle: the nearest part of him will do
		var level_ := from + to * d.length()
		var goal := Vector2(m.middle().x, clampf(level_.y, m.middle().y - reach, m.middle().y + reach))
		var off := absf(along.angle_to(goal - from))
		if off < best and hero.level.sees(from, goal):
			best = off
			to = (goal - from).normalized()
	return to.rotated(randf_range(-0.012, 0.012))


func _load() -> void:
	loading += 1
	var d := hero.dir
	match loading:
		OUT:
			Sfx.play("mag_out", -11.0)
			game.fx.drop("magazine", _at("well") + Vector2(0, 0.12), Vector2(-d * 0.012, 0.03), 0.2 * d, 240)
		IN:
			rounds = MAGAZINE
			Sfx.play("mag_in", -10.0)
			hero.sprite.squash = Vector2(1.015, 0.985)
		BOLT:
			Sfx.play("dry", -11.0, 0.85)
	if loading >= (RELOAD if hero.sprite.clip.name == "reload" else BOLT + 1):
		loading = -1


func _at(point: String) -> Vector2:
	return hero.pos + hero.sprite.anchor(point, Vector2(hero.dir * 1.0, -1.5))


## The flame at the muzzle: long ahead, short to the sides, and never the same twice.
func _draw_flare() -> void:
	var c := Art.CELL
	var at := hero.sprite.anchor("muzzle") * c + hero.sprite.jolt + way * 2.0
	var roll := RandomNumberGenerator.new()
	roll.seed = fired * 977 + since / 2
	var k: float = [1.0, 1.0, 0.62][mini(since, 2)] * c
	var pts := PackedVector2Array()
	for i in 14:
		var a := TAU * (i + roll.randf_range(-0.24, 0.24)) / 14.0
		var ahead := cos(a)
		var out := (0.17 + 0.09 * roll.randf() + 0.30 * pow(maxf(ahead, 0.0), 2.4)) if i % 2 == 0 else 0.085 + 0.035 * maxf(ahead, 0.0)
		if i == 0:
			out = roll.randf_range(0.50, 0.64)
		pts.append(at + way.rotated(a if i else 0.0) * out * k)
	Pen.shape(flare, pts, at, FLAME)
