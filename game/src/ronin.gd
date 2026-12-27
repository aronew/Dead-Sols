class_name Ronin
extends Walker
## Backstreet Ronin: a sword for hire who is about WHEN. His hand goes to the hilt, he sinks, and then nothing about him moves any more but the
## yellow band on the scabbard. That takes a shorter or a longer time, and only he knows which. A glint at the mouth of the scabbard, always as
## long before the cut, and he stands behind her with the blade out. Then he puts it away, slowly, and that is her time.

const SINK := 14                ## ticks until he stands in his stance. A blow in them costs him it
const STILL := [30, 46]         ## ticks he stands still there: one or the other
const GLINT := 25               ## so long before the cut the thumb pushes the guard: a hand of steel shows, always
const CUT := 8                  ## ticks the cut takes, and one more in which he comes to a halt
const STEP := 0.65              ## cells he goes on in each of them, at most:
const PAST := 2.6               ## no further than so far behind her, or she would never get to him while he puts it away
const AWAY := 62                ## ticks until the blade is home
const WAIT := 63                ## and from there to the next
const BLOW := Rect2(-0.2, -1.35, 1.5, 0.9)
const EDGE := 0.3               ## so far from an edge he comes to a halt
const PIVOT := 6                ## ticks in which he turns with her in his stance, once, as long as it has not glinted
const LEAST := 3.0              ## less floor than this ahead of him, and he does not draw
const STANDS := 4.6             ## so far from her he waits,
const CROWDED := 2.8            ## and nearer than this he takes a few steps back while he may not draw
const STEADY := 60.0            ## so much while he stands still, and he goes down;
const FIRST := 95.0             ## the first one she meets takes more, so that she sees it
const ARM := 0.45               ## so much of a small shot from the front gets past his steel arm,
const ARM_FIRST := 0.30         ## and so much past the first one's
const UP := 0.25                ## a step one row high, a flat cart on the rails, does not stop him: so hard he pushes himself up on it,
const OFF := 0.16               ## and so hard off it again,
const STRIDE := 0.09            ## and so far he goes on in each tick of that
const STEEL := 0.45             ## and in his stance so much of a blade. For his balance all of it counts: striking him then breaks him, it does not kill him
const BAND := [Color("d9a955"), Color("96703a")]

var still := 46                 ## how long it takes this time,
var same := 0                   ## and how often it has been as long in a row
var step := STEP                ## cells a tick this time,
var room_ahead := 0.0           ## and so many in all
var pivot := 0                  ## ticks left of that turn,
var pivoted := false            ## and he has made it
var stepped := -1               ## the tick of the walk in which his boot was last heard
var strides := false            ## he tries his lane, or he runs along it: now such steps are floor to him,
var trying := false             ## and he only tries it
var rise := 0.0                 ## so much higher (less than 0) or lower than here his lane ends


func _init() -> void:
	kind = "ronin"
	machine = false
	half = 0.42
	tall = 1.95
	hp = 110.0
	hp_max = 110.0
	heavy = 1.0
	breach_at = STEADY
	walk = 0.030
	chase = 0.0567
	turn_time = 14
	stride = 0.03125             # clips_ronin.STRIDE
	quick = SINK + STILL[0]
	keep = STANDS
	shadow = 0.60


func _ready() -> void:
	super()
	tie("band", [[0.040, 0.075, Vector2.ZERO], [0.030, 0.070, Vector2(0.02, 0.0)]], BAND[0], BAND[1])


# ------------------------------------------------------------------ what the others ask him
func winding_up() -> bool:
	return state in ["sink", "still"]


## Once he stands still nothing makes him flinch. While he puts the blade away it does not show in his legs either: his hands are busy.
func armoured() -> bool:
	return state in ["still", "cut", "sheathe"] or (state == "sink" and debut())


## Small shots from the front he takes on the steel of his arm and the scabbard, as long as he has both hands for it. While he puts the blade
## away, from behind and on his knees they all go in.
func soaks(side: float) -> float:
	var ready_for_it := side * dir < 0.0 and state in ["patrol", "notice", "chase", "rest", "sink", "still"]
	return thinned() * ((ARM_FIRST if debut() else ARM) if ready_for_it else 1.0)


## The whole lane, and the ticks until the blade is where she stands now.
func danger() -> Array:
	if not state in ["sink", "still", "cut"]:
		return super()
	var left := room_ahead
	var wait := 0
	match state:
		"sink": wait = SINK - st + still
		"still": wait = still - st
		"cut": left *= 1.0 - float(st) / CUT
	var gap := maxf((hero.pos.x - pos.x) * dir - BLOW.end.x - hero.half, 0.0)
	return [wait + int(gap / step), ahead(_lane(left))]


func quiets() -> float:
	return clampf(st / 14.0, 0.0, 1.0) * 0.55 if state == "still" else (0.55 if state == "cut" and not met else 0.0)


# ------------------------------------------------------------------ hunting
func think() -> void:
	super()
	# the band hangs before him wherever the scabbard does
	move_child(cloth[0], 0 if sprite.clip.name in ["walk", "hurt2", "turn", "stunned"] else sprite.get_index() + 1)
	_steps()


## Nobody is as quiet as he is: he does not lean back before the blow, and he does not tremble.
func legs() -> void:
	super()
	if winding_up():
		sway_to = 0.0
	sprite.breathing = sprite.clip.name in ["idle", "stunned"]


## He comes as near as his cut is long, and there he stands. With a wall or an edge behind her he makes himself room for it.
func follow() -> void:
	super()
	if state != "chase" or turn > 0:
		return
	var gap := absf(hero.pos.x - pos.x)
	if gap < STANDS and want > 0.0 and not game.company(self):
		want = 0.0
	if want > 0.0 and gap >= STANDS and _step_at(dir, half + 0.3) != 0.0:
		_hops(_step_at(dir, half + 0.3))
		return
	if gap < CROWDED and maxi(cooldown, global_cd) > 0 and not edge_ahead(-1.0) and not edge_ahead(-2.0):
		want = -walk * 1.3
	if gap < STANDS and cooldown < 30 and clear_run(dir, LEAST, EDGE) < LEAST - 0.1 and not edge_ahead(-1.0):
		want = -chase * 0.8


func begin() -> bool:
	if turn > 0:
		return false
	room_ahead = clear_run(dir, STEP * CUT, EDGE)
	if room_ahead < LEAST or not reaches(_lane(room_ahead)):
		return false
	draws(STILL[1] if debut() else picks())
	return true


## How long this time: short or long, and never three times the same.
func picks() -> int:
	var wait: int = STILL[game.rng.randi() % 2]
	return wait if wait != still or same < 1 else STILL[0] + STILL[1] - still


## Sinks into his stance and cuts so many ticks after that.
func draws(wait: int) -> void:
	same = same + 1 if wait == still else 0
	still = wait
	pivot = 0
	pivoted = false
	breach = 0.0
	breach_at = FIRST if debut() else STEADY
	_measures(STEP * CUT)
	go("sink", "sink")
	Sfx.play("soles", -9.0 - game.muffled(pos))
	game.takes_turn(self)


## The lane of his cut, if he goes so far.
func _measures(far: float) -> void:
	step = far / CUT
	room_ahead = clear_run(dir, far, EDGE)
	strike_at = ahead(_lane(room_ahead))


## The box of his cut, so many cells long: higher or deeper by the step he takes on the way.
func _lane(long: float) -> Rect2:
	var r := BLOW.grow_side(SIDE_RIGHT, long)
	return r.grow_side(SIDE_TOP if rise < 0.0 else SIDE_BOTTOM, absf(rise))


# ------------------------------------------------------------------ steps one row high
## So far beside him, does the floor go on one row higher (-1) or one row lower (1), with air enough for him? 0: neither.
func _step_at(way: float, off: float) -> float:
	var x := pos.x + way * off
	if not grounded or level.steep(pos) != 0.0:
		return 0.0
	var s := -1.0 if level.solid(floori(x), floori(pos.y - 0.5)) else (1.0 if not level.goes_on(pos, x) else 0.0)
	var foot := Vector2(x, pos.y + s)
	return s if s != 0.0 and level.goes_on(foot, x) and _free(x, foot.y - tall) and (s > 0.0 or _free(pos.x, foot.y - tall)) else 0.0


## In his cut he takes such a step without a pause: up as soon as he stands against it, down as soon as he is over the edge.
func step_x(d: float) -> void:
	var from := pos.x
	super(d)
	if not strides or d == 0.0:
		return
	var way := signf(d)
	var s := 0.0
	if wall != 0 and _step_at(way, half + 0.05) < 0.0:
		s = -1.0
	elif wall == 0 and grounded and not level.goes_on(pos, pos.x) and level.goes_on(pos + Vector2.DOWN, pos.x):
		s = 1.0
	if s == 0.0:
		return
	pos.y += s
	rise += s if trying else -s
	if s < 0.0:
		step_x(d - (pos.x - from))


func _ends(way: float, s: float, short: float) -> bool:
	return super(way, s, short) and not (strides and level.goes_on(pos + Vector2.DOWN, pos.x + way * (s + half + short)) and not _shaft(pos.x + way * (s + half)))


func clear_run(way: float, far: float, short := 0.25) -> float:
	var was := [strides, trying, rise]
	strides = true
	trying = true
	rise = 0.0
	var d := super(way, far, short)
	strides = was[0]
	trying = was[1]
	if strides:
		rise = was[2]
	return d


## Up on the cart, or down from it, in one long stride.
func _hops(s: float) -> void:
	go("hop", "walk")
	sprite.seek(24)
	pace = 0.0
	grounded = false
	vel.y = -UP if s < 0.0 else -OFF
	sprite.squash = Vector2(0.94, 1.06)
	game.fx.kick_up(pos, -dir, 0.5)
	Sfx.play("soles", -12.0 - game.muffled(pos), 1.2)


func _in_the_air() -> void:
	if st > 2 and grounded or st > 60:
		sprite.squash = Vector2(1.08, 0.92)
		game.fx.land(pos, 0.5)
		Sfx.play("step", -11.0 - game.muffled(pos), 0.95)
		go("chase", "walk")
	else:
		vel.x = dir * STRIDE


# ------------------------------------------------------------------ the cut
func act() -> void:
	match state:
		"hop": _in_the_air()
		"sink":
			if st == 9:
				game.fx.kick_up(pos + Vector2(-dir * 0.55, 0), -dir, 0.30)
			if st >= SINK:
				go("still", "still")
				Sfx.hush(still, -20.0)                      # the street holds its breath
		"still": _waits()
		"cut":
			if st <= CUT:
				strides = true
				carried(BLOW, step, CUT, 22.0, EDGE)
				strides = false
				if st in [2, 4, 6]:
					game.fx.ghost(sprite, pos, Fx.RED, 7)
				if st % 3 == 1:
					game.fx.kick_up(pos + Vector2(-dir * 0.3, 0), -dir, 0.6)
			else:
				go("sheathe", "sheathe")
				vel.x = dir * 0.10
				game.fx.kick_up(pos + Vector2(dir * 0.6, 0), dir, 0.9)
		"sheathe": _puts_away()


func _waits() -> void:
	if pivot > 0:
		_pivots()
	elif not pivoted and st < still - GLINT and (hero.pos.x - pos.x) * dir < -0.5 and clear_run(-dir, LEAST, EDGE) >= LEAST - 0.1:
		pivot = PIVOT                                       # whoever goes past him too early has not got away from him
		pivoted = true
		still = maxi(still, st + PIVOT + 4 + GLINT)
		Sfx.hush(still - st, -20.0)
		sprite.play("sink", true)
		sprite.seek(10)
		Sfx.play("soles", -8.0 - game.muffled(pos), 1.35)
	if st == still - GLINT:
		_measures(clampf((hero.pos.x - pos.x) * dir + PAST, 3.4, STEP * CUT))          # now it is settled
		sprite.play("ready")
		signal_blow("mouth", 1.15)
		Sfx.play("guard", -3.0 - game.muffled(pos))
	elif st == still - 2:                                   # the last thing one could see, if one could
		sprite.squash = Vector2(1.05, 0.95)
	if st >= still:
		_cuts()


## Round on the balls of his feet, no higher than he stood.
func _pivots() -> void:
	pivot -= 1
	if pivot == PIVOT / 2:
		dir = -dir
		_measures(STEP * CUT)
		sprite.squash = Vector2(1.05, 0.95)
		game.fx.kick_up(pos + Vector2(-dir * 0.5, 0), -dir, 0.45)
	elif pivot == 0:
		sprite.play("still")


func _cuts() -> void:
	shows()
	cooldown = CUT + AWAY + WAIT
	game.fx.ghost(sprite, pos, Fx.RED, 14)                  # he is still there, and already past her
	game.fx.cloud(pos + Vector2(-dir * 0.4, 0), -dir, 1.4, 0.24, 18)
	go("cut", "cut")
	var end := pos.x + dir * room_ahead
	game.fx.flash_step(Vector2(pos.x - dir * 0.3, pos.y - 1.20), Vector2(end + dir * 1.9, pos.y - 1.38 + rise), true)
	game.fx.wind(pos + Vector2(dir * 1.6, 0.0), dir, 7, 1.8, 3.4)
	game.shudder(pos, 0.06)
	Sfx.play("streak", -2.0 - game.muffled(pos))


## It meets her, and he is already on the other side of her when she feels it.
func _lands(damage: float) -> bool:
	var hurt := super(damage)
	if hurt and hero.state in [Hero.S.HURT, Hero.S.DEAD]:
		var at := hero.pos + Vector2(0, -1.1)
		game.fx.cut(at, Vector2(dir, -0.16).angle(), true)
		game.fx.star(at, 1.2)
		game.impact(2)
		game.freeze(10)
		Sfx.play("gash", -4.0)
		Sfx.play("hit3", -6.0, 1.15)
	return hurt


func _puts_away() -> void:
	if st == 14:                                            # the blade is shaken clean
		if game.raining():
			game.fx.spray(pos + sprite.anchor("tip", Vector2(dir * 0.7, -0.3)), dir)
		Sfx.play("swing1", -15.0 - game.muffled(pos), 1.25)
	elif st == 25:                                          # its tip has found the mouth
		Sfx.play("home", -5.0 - game.muffled(pos))
	elif st == 52:
		sprite.squash = Vector2(1.03, 0.97)
	if st >= AWAY:
		rest(cooldown)


# ------------------------------------------------------------------ being hit
## His hands go on with what they do, but every blow shakes him from head to foot.
func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	var side_ := from if from != 0.0 else signf(pos.x - hero.pos.x)
	var got := super(_on_steel(force, side_), from, kick, angle, crit, big)
	if got and alive() and state == "sheathe":
		var side := from if from != 0.0 else signf(pos.x - hero.pos.x)
		sway_v += side * (0.10 if big or crit else 0.07)
		sprite.squash = Vector2(0.86, 1.10) if big or crit else Vector2(0.90, 1.07)
	return got


func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	return super(_on_steel(force, from), from, at, mess)


## What is left of a blow that meets his arm and the scabbard. What they take off it still goes into his balance.
func _on_steel(force: float, side: float) -> float:
	if side * dir > 0.0 or not winding_up() or sure or past:
		return force
	breach += force * (1.0 - STEEL)
	game.fx.sparks(pos + Vector2(dir * 0.55, -1.15), dir, 6, 0.36, Fx.HOT)
	Sfx.play("block", -9.0, randf_range(1.0, 1.15))
	return force * STEEL


## Whoever breaks his stance breaks more than that.
func broken() -> void:
	Sfx.quiet = 0
	super()


func flinch() -> void:
	if state == "sink":
		Sfx.play("guard", -9.0, 0.7)
	super()


func _steps() -> void:
	var far: float = maxf(pos.distance_to(hero.pos) - 5.0, 0.0) * 1.5 + game.muffled(pos)
	if sprite.clip.name == "walk" and sprite.index in [0, 8] and sprite.time != stepped and sprite.left == sprite.clip.frames[sprite.index].ticks and far < 20.0:
		stepped = sprite.time
		Sfx.play("step", -15.0 - far, 1.05)
	elif sprite.clip.name in ["stagger", "stunned"] and st == 12:
		Sfx.play("clank", -9.0 - far, 1.5)
		game.fx.land(pos, 0.7)
