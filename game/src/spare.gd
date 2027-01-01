class_name Sparehand
extends Walker
## Sparehand: a machine out of three hands. It scuttles near on its fingers, spreads those of the raised one, and leaps at the spot where she
## stood in that moment. Until it is down again any good blow throws it on its back, also out of the air. Whoever stands still is leapt at sooner.

const SPREAD := 36              ## ticks from the spreading of the fingers to the leap,
const LEAP := 28                ## in the air,
const KNUCKLES := 34            ## on its knuckles after it: it cannot turn,
const ON_BACK := 60             ## and on its back, from the moment it lies there
const BREAKS := [20.0, 7.0]     ## so much damage throws it on its back: while it stands and spreads them, and in the air, where nothing holds it
const LIVE := 4                 ## from this tick of the leap on it hurts to touch it
const FAR := 6.5                ## it leaps so far at most,
const HIGH := 4.5               ## and to floors so much higher or lower
const ARCS := [2.2, 3.2, 1.4, 0.8]      ## how far it rises over the straight line on the way. The others are for where that one is blocked
const BODY := Rect2(-0.55, -0.8, 1.1, 0.8)
const WIDE := 0.92              ## half of its shadow on the floor: whoever stands with her feet beside it is safe
const TALL := {"spread": 1.55, "leap": 1.20, "land": 0.80, "stagger": 0.95, "rise": 1.0}
const HEART := Vector2(0, -0.62)
const WAIT := 63                ## from getting up to the next leap, half of it for whoever has not moved a cell for so long:
const STILL := 45
const FIRST := 70.0             ## the very first leap she sees takes so much to stop it before it is off the floor,
const FAR_FIRST := 7.6          ## and may go further
const RUNS := 38                ## and from the moment it notices her

var from := Vector2.ZERO
var goal := Vector2.ZERO        ## where it lands. It is fixed before the first finger moves
var arc := 2.2
var thrown := false             ## struck, and not down yet
var to_turn := 0.0              ## and out of the air it goes over once more on the way: so far still
var stood := Vector2.INF        ## where she was when she last moved,
var still := 0                  ## and how many ticks ago that was


func _init() -> void:
	kind = "spare"
	half = 0.55
	tall = 1.25
	hp = 80.0
	hp_max = 80.0
	heavy = 0.7
	walk = 0.04
	chase = 0.108
	stride = 0.0542
	turn_time = 10
	stun_time = ON_BACK
	breach_at = BREAKS[0]
	shadow = 0.60
	keep = 4.3
	cut_size = 0.58
	quick = SPREAD + LIVE


func winding_up() -> bool:
	return state in ["spread", "leap"]


## A small prick does not stop it: it takes one good blow, or a few small ones together.
func armoured() -> bool:
	return winding_up()


## Before the leap: when it will come down, and where. In the air: when it meets her if she stays where she is.
func danger() -> Array:
	if not winding_up():
		return super()
	var wait := SPREAD if state == "spread" else 0
	for k in range(maxi(st - wait, LIVE), LEAP):
		var r := _body(_way(float(k) / LEAP))
		if r.intersects(hero.box()):
			return [maxi(wait + k - st, 0), r]
	return [maxi(wait + LEAP - st, 0), _body(goal)]


## What can be struck is what one sees: the raised hand too, and the fingers that hang down in the leap. What strikes her is smaller (BODY).
func box() -> Rect2:
	return Rect2(pos.x - half, pos.y - tall, half * 2.0, tall + (0.20 if state == "leap" else 0.0))


func go(s: String, clip := "", restart := true) -> void:
	super(s, clip, restart)
	tall = TALL.get(s, 1.25)
	if s == "notice" and not debut():                       # first it is seen to run
		cooldown = maxi(cooldown, RUNS)


## The sign for the cut straight through lies on its lamp, and leaves the fingers to be seen.
func cut_here() -> Vector2:
	return pos + sprite.position / Art.CELL + sprite.anchor("lamp").rotated(sprite.rotation)


## Bone and brass: small shots glance off it while it stands on its fingers. In the air most of each goes in, on its back all of it.
func soaks(_side: float) -> float:
	return thinned() * (1.0 if state in ["stagger", "rise"] else (0.75 if state == "leap" else 0.27))


func _body(p: Vector2) -> Rect2:
	return Rect2(BODY.position + p, BODY.size)


func _way(u: float) -> Vector2:
	return from.lerp(goal, u) - Vector2(0, arc * 4.0 * u * (1.0 - u))


## It also sees her from an awning, and up on one.
func look(ahead_ := 15.0, behind := 8.0, up := 5.5, down := 5.5) -> bool:
	return super(ahead_, behind, up, down)


func think() -> void:
	_waits_less()
	if state == "leap":
		look()
		_flies()
		sprite.rate = 1.0
		sprite.breathing = false
		return
	if absf(pos.x - last.x) > 0.05:
		game.birds.scare(pos, 2.0)
	if thrown:                                              # the time on its back begins when it lies there
		var left := _falls_for()
		st = 0
		pace = 0.0 if sprite.time >= 6 and left > 3 else 1.0
		var by := to_turn * minf(1.6 / maxf(left, 1.0), 1.0)
		to_turn -= by
		sprite.rotation -= dir * by
		sprite.position = (HEART - HEART.rotated(sprite.rotation)) * Art.CELL
	super()
	if thrown and grounded:
		_flops()
	if not thrown:                                          # it rocks on its back
		sprite.rotation = 0.075 * sin(st * 0.42) * minf((ON_BACK - st) / 20.0, 1.0) if state == "stagger" and st < ON_BACK else 0.0
	_fingers()


## Whoever stands still gets half of the wait.
func _waits_less() -> void:
	if hero.pos.distance_to(stood) > 1.0:
		stood = hero.pos
		still = 0
	still += 1
	if still > STILL and state in ["rest", "chase"]:
		cooldown = maxi(cooldown - 1, 0)
		global_cd = maxi(global_cd - 1, 0)


## Never far from her, never quite on her: to her in a rush, back a little, a stop, and on.
func follow() -> void:
	var d := hero.pos.x - pos.x
	if signf(d) != dir and absf(d) > 0.3:
		if turn == 0:
			turn_round()
	elif turn == 0 and not (ready_to_strike() and begin()):
		prowl(absf(d), keep + (QUEUE * game.ahead_of(self) if game.company(self) else 0.0))


func begin() -> bool:
	if not _aims():
		global_cd = 8                                       # it need not look every tick
		return false
	dir = signf(goal.x - pos.x) if absf(goal.x - pos.x) > 0.1 else dir
	strike_at = _body(goal)
	breach = 0.0
	breach_at = FIRST if debut() else BREAKS[0]
	game.birds.scare(pos, 3.0)
	go("spread", "spread")
	sprite.squash = Vector2(1.07, 0.92)
	game.takes_turn(self)
	return true


## Is there a floor for it where she is, and a way through the air? Never on to a lift.
func _aims() -> bool:
	from = pos
	var at := Vector2(hero.pos.x, level.floor_below(hero.pos.x, hero.pos.y - 0.3))
	if absf(at.x - pos.x) > (FAR_FIRST if debut() else FAR) or absf(at.y - pos.y) > HIGH:
		return false
	for off: float in [0.0, 0.12, -0.12, 0.25, -0.25]:              # she fits nearer to a wall than it does
		goal = Vector2(at.x + off, level.floor_below(at.x + off, at.y - 0.3))
		if absf(goal.y - at.y) > 0.3 or not _fits(goal) or _on_lift(goal.x, goal.y):
			continue
		for a: float in ARCS:
			arc = a
			if range(1, LEAP).all(func(k: int) -> bool: return _fits(_way(float(k) / LEAP))):
				return true
	return false


func _fits(p: Vector2) -> bool:
	for q: Vector2 in [Vector2(-half, -1.2), Vector2(half, -1.2), Vector2(-half, -0.45), Vector2(half, -0.45), Vector2(0, -1.2), Vector2(0, -0.15)]:
		if level.inside(p + q):
			return false
	if level.slants.has(floori(p.x)):
		return true
	return not [-half, half].any(func(x: float) -> bool: return level.solid(floori(p.x + x), floori(p.y - 0.1)))       # an edge would catch its fingers


func _on_lift(x: float, y: float) -> bool:
	return game.lifts.any(func(l: Lift) -> bool: return x + half > l.x0 and x - half < l.x1 + 1.0 and y > l.top - 0.1 and y < l.foot + 0.1)


func act() -> void:
	match state:
		"spread":
			game.marks.falls(self, goal, WIDE, 0.45, SPREAD + LEAP - st)
			if st == 4:                                     # the fingers spring open, and then nothing is to be heard
				Sfx.play("fan", -5.0)
				Sfx.hush(24, -11.0)
				sprite.squash = Vector2(0.92, 1.10)
			if st == 17:
				game.fx.glint(pos + sprite.anchor("palm"), 0.95)
				Sfx.play("warn", -8.0, 1.25)
			if st >= SPREAD:
				_leaps()
		"land":
			if st >= KNUCKLES:
				rest(WAIT)


func _leaps() -> void:
	shows()
	go("leap", "leap")
	breach_at = BREAKS[1]
	from = pos
	grounded = false
	game.birds.scare(pos, 5.0)
	sprite.squash = Vector2(0.84, 1.16)
	Sfx.play("dash", -8.0, 1.2)
	game.fx.kick_up(pos, -dir, 0.9)
	game.fx.wind(pos + Vector2(0, -0.2), dir, 4, 1.2, 1.7)


## Along the arc, whatever pushes it. Boards on the way do not stop it, only those it leaps to.
func _flies() -> void:
	var to := _way(float(st) / LEAP)
	if st > LEAP:                                           # something held it up: straight down
		to = pos + Vector2(0, 0.30)
	var was := _body(pos)
	drop_y = goal.y - 0.4
	vel = Vector2.ZERO
	bump = Vector2.ZERO
	grounded = false
	step_x(to.x - pos.x)
	step_y(to.y - pos.y)
	game.marks.falls(self, goal, WIDE, clampf(0.45 + st / 9.0, 0.0, 1.0), LEAP - st)
	if st >= LIVE and st % 4 == 0:
		game.fx.ghost(sprite, pos, Fx.RED, 5)
	if st >= LIVE and not met and hero.state != Hero.S.DEAD and was.merge(_body(pos)).intersects(hero.hit_box()):
		met = true
		_lands(10.0)
	if grounded and st > LIVE:
		_down()


func _down() -> void:
	drop_y = NOWHERE
	go("land", "land")
	cooldown = KNUCKLES + WAIT
	global_cd = 60
	sprite.squash = Vector2(1.16, 0.84)
	game.fx.land(pos, 2.2)
	game.birds.scare(pos, 5.0)
	game.shudder(pos, 0.07)
	Sfx.play("knuckles", -4.0 - game.muffled(pos))


## Struck in time. From the floor it only hops over, out of the air it tumbles.
func broken() -> void:
	var high := state == "leap"
	drop_y = NOWHERE
	super()
	pos.y -= 0.02
	grounded = false
	thrown = true
	to_turn = TAU if high else 0.0
	vel = Vector2(0, -0.19 if high else -0.14)
	bump = Vector2(clampf(bump.x, -0.13, 0.13), 0.0)
	if high and not sure:
		game.impact(3)
		game.freeze(9)
		game.gore.ribbon(middle(), Vector2(signf(bump.x), -0.8).angle(), 0.42, 10, 0.10, true, 0.4)


## Its hands go on for a while without it.
func die(side: float, at: Vector2, way: float) -> void:
	var before: Array = game.gore.pieces.duplicate()
	super(side, at, way)
	for p in game.gore.pieces:
		if p not in before and p.chunk.ball == 0.0 and not p.chunk.bleeds.is_empty():
			p.twitch = randi_range(4, 9)


## Ticks until it is down.
func _falls_for() -> int:
	var row := level.floor_below(pos.x, pos.y - 0.05)
	var y := pos.y
	var v := vel.y
	var n := 0
	while y < row and n < 90:
		v = (v + GRAVITY) * DRAG
		y += v
		n += 1
	return n


## Down on its back. Now it lies there and kicks.
func _flops() -> void:
	thrown = false
	st = 0
	pace = 1.0
	sprite.rotation = 0.0
	sprite.position = Vector2.ZERO
	sprite.seek(10)
	sprite.squash = Vector2(1.14, 0.86)
	game.fx.land(pos, 1.6)
	game.fx.shards(pos + Vector2(0, -0.3), 0.0, 3, chips, 0.08)
	game.shudder(pos, 0.08)
	Sfx.play("clank", -6.0, 1.15)
	Sfx.play("thud", -7.0)


## What its fingers do is heard: a patter while it runs, a drumming while it waits, a scratching on its back.
func _fingers() -> void:
	var far := maxf(pos.distance_to(hero.pos) - 5.0, 0.0) * 1.5
	if far > 24.0:
		return
	if sprite.clip.name == "walk" and turn == 0 and st % 4 == 0 and absf(pos.x - last.x) > 0.012:
		Sfx.play("finger", -17.0 - far, randf_range(0.85, 1.25))
	elif sprite.clip.name == "stunned" and st % 7 == 0:
		Sfx.play("finger", -18.0 - far, randf_range(1.2, 1.6))
		if st % 21 == 0:
			game.fx.sparks(pos + sprite.anchor("lamp"), randf_range(-1.0, 1.0), 2, 0.20, Fx.HOT)
