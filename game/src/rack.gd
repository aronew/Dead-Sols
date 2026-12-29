class_name Rackmother
extends Walker
## Rackmother: a mechanic like a mountain, with two porcelain hands on a rack over her shoulders. She swings her prybar and grabs with the hands on
## her back, in turn. The hands open first, and where they will come down lies on the floor as a hard shadow: step out of it, and they stick in the
## ground up to the wrists. That is the time to strike, and then the hands can be broken too. Whoever they catch is held and gets the butt of the
## bar, unless she rolls out or strikes the fingers open. She is slow, and nothing but a very heavy blow moves her.

const RAISE := 38               ## ticks until the bar comes round,
const LIVE := 4                 ## so long it cuts,
const DOWN := 26                ## and then she has to catch it
const GLINT := 19
const SWING := Rect2(-1.2, -2.7, 4.6, 2.7)
const OPEN := 46                ## ticks until the hands on her back come down
const PALM := 27
const CLOSE := 3                ## ticks they need for it, and she goes with them:
const STEP := 1.4
const FREE := 106               ## from the first tick of it until she stands again
const LOOSE := 38               ## tick of it in which the fingers come out of the ground, counted from when they were stuck
const GRAB := Rect2(0.8, -2.9, 2.9, 2.9)
const ROOM := 3.8               ## so much floor and air the hands need ahead of her
const BUTT := Rect2(-0.1, -2.1, 2.5, 1.7)
const BUTT_AT := 28             ## the butt of the bar, for whoever stands on her toes:
const BUTT_GLINT := 8
const DRAWN := 19               ## the tick of its drawings in which it hits
const TOO_NEAR := 1.45
const HOLD := 34                ## so long she holds somebody before the butt comes
const GRIP := Vector2(1.95, -0.42)      ## where she holds her
const OUT := 8                  ## from here on she can get out of it: by a roll, or by so many blows into the fingers:
const TAPS := 2
const WAIT := 42
const PALMS := 0.25             ## so much of a small shot gets past both of them,
const ONE_PALM := 0.68          ## and past one alone.
const RUSH := 1.6               ## And behind them she comes so much faster
const HAND := 80.0              ## what one of the hands can take
const REEL := 20

var near: BackHand              ## the one towards the viewer
var far: BackHand
var left := {}                  ## how much each of them can still take
var grabs := false              ## which of the two is next
var from := Vector2.ZERO        ## where she stood when it began: the place is fixed then
var holds := false              ## they have got her
var taps := 0
var butted := false             ## her last blow was the butt: never twice in a row
var shields := 0                ## ticks they still stand between her and somebody who shoots
var moved := 0                  ## ticks until another heavy blow can move her
var way_was := 0.0
var idle_time := 0


func _init() -> void:
	kind = "rack"
	machine = false
	half = 0.75
	tall = 2.7
	hp = 520.0
	hp_max = 520.0
	heavy = 2.6
	breach_at = 90.0
	walk = 0.020
	chase = 0.0367
	turn_time = 34
	stride = 0.0287
	quick = RAISE
	shadow = 1.15


func _ready() -> void:
	super()
	near = BackHand.new()
	far = BackHand.new()
	add_child(near)
	move_child(near, sprite.get_index() + 1)
	add_child(far)
	move_child(far, 0)
	near.setup(self, "postN", Vector2(-1.0, -3.0), 155.0, -1)
	far.setup(self, "postF", Vector2(0.8, -3.0), 25.0, 1)
	left = {near: HAND, far: HAND}
	way_was = dir


# ------------------------------------------------------------------ what the others ask her
func winding_up() -> bool:
	return state in ["raise", "open"] or (state == "butt" and st < BUTT_AT)


## The hands, the hold and the butt after it are one blow.
func strikes() -> bool:
	return super() or holds


## Nothing makes her flinch. What it does to her while her hands are in the ground is in take().
func armoured() -> bool:
	return state != "stagger"


func danger() -> Array:
	if state == "raise":
		return [RAISE - st, strike_at]
	if state == "open":
		return [OPEN - st, strike_at]
	if state == "butt" and st <= BUTT_AT:
		return [BUTT_AT - st, strike_at]
	if state == "hold" and st <= HOLD:
		return [HOLD - st, ahead(BUTT)]
	if (state == "swing" and st <= LIVE) or (state == "grab" and st <= CLOSE):
		return [0, strike_at]
	return super()


## With her hands in the ground they can be reached where they are.
func box() -> Rect2:
	var b := super()
	if _dug_in() and _hands() > 0:
		b.position.y = pos.y - 1.95
		b.size.y = 1.95
		return b.grow_side(SIDE_RIGHT if dir > 0.0 else SIDE_LEFT, maxf((_fingers().x - pos.x) * dir - half, 0.0))
	return b


func _dug_in() -> bool:
	return (state == "stuck" and st < LOOSE) or (state == "grab" and st > CLOSE + 1)


func _hands() -> int:
	return int(not near.gone) + int(not far.gone)


## The hand that takes the next blow: the one in front, as long as there is one.
func _first_hand() -> BackHand:
	return far if near.gone else near


func _fingers() -> Vector2:
	return _first_hand().point()


# ------------------------------------------------------------------ hunting
## Whoever shoots at her and walks backwards has her at his throat soon.
func follow() -> void:
	super()
	if state == "chase" and shields > 0 and want > 0.0:
		want *= RUSH


func begin() -> bool:
	if turn > 0:
		return false
	var gap := absf(hero.pos.x - pos.x)
	var fits := grabs and _hands() > 0 and _room()
	var near_ := 0.7 if debut() else 1.1                    # the first time she wants to show the hands: hardly anybody stands too near for them
	if grabs and gap < TOO_NEAR and not butted and not (debut() and fits and gap >= near_) and reaches(BUTT):
		wind("butt", "butt", BUTT)
		butted = true
		return true
	if fits and gap >= near_:
		if not reaches(GRAB):
			return false
		wind("open", "open", GRAB)
		grabs = false
		Sfx.play("palms", -4.0 - game.muffled(pos))
	else:
		if not reaches(SWING):
			return false
		wind("raise", "raise", SWING)
		grabs = not grabs or (_hands() > 0 and not fits)
		Sfx.play("crowbar", -6.0 - game.muffled(pos))
	butted = false
	from = pos
	return true


## Is there floor and air enough ahead of her for the hands to come down?
func _room() -> bool:
	for high: float in [0.5, 1.4]:
		var eye := pos + Vector2(0, -high)
		if eye.distance_to(level.first_solid(eye, Vector2(dir, 0.0), 6.0)) < ROOM:
			return false
	for far_: float in [1.6, 2.4, 3.2, ROOM]:
		if _shaft(pos.x + dir * far_):
			return false
	return level.goes_on(pos, pos.x + dir * ROOM) and clear_run(dir, STEP) > STEP - 0.05


# ------------------------------------------------------------------ her blows
func act() -> void:
	match state:
		"raise": _raises()
		"swing": _swings()
		"open": _opens()
		"grab": _grabs()
		"hold": _holds()
		"stuck": _stuck()
		"butt": _butts()
		"recoil":
			if st >= REEL:
				_rests()


func _rests() -> void:
	rest(WAIT)
	global_cd = WAIT


func _raises() -> void:
	if st == 8:                                             # the bar leaves the ground
		game.fx.kick_up(pos + Vector2(-dir * 1.4, 0), -dir, 0.6)
	if st == GLINT:
		signal_blow("claw", 1.3)
		sprite.squash = Vector2(1.04, 0.96)
	if st == RAISE - 5:                                     # and she holds her breath
		sprite.squash = Vector2(1.06, 0.93)
	if st >= RAISE:                                         # she has only shown what she can when the hands have come down (shows)
		go("swing", "swing")
		cooldown = LIVE + DOWN + WAIT
		sprite.squash = Vector2(1.10, 0.92)
		game.fx.sweep(self, sprite, dir, 0.0, 6.0, 1.05, 0.85, 6.0, true, false, false, "claw")
		game.fx.wind(pos + Vector2(dir * 1.8, 0.0), dir, 8, 2.2, 3.4)
		game.fx.kick_up(pos + Vector2(-dir * 0.6, 0), dir, 0.9)
		Sfx.play("heave", -5.0 - game.muffled(pos), 0.75)
		Sfx.play("axe", -2.0 - game.muffled(pos), 0.62)


func _swings() -> void:
	if st == 1:
		sway_v += dir * 0.09
		game.shudder(pos, 0.12)
	if st in [1, 3]:
		game.fx.ghost(sprite, pos, Fx.RED, 5)
	if st <= LIVE and not met:
		strike_at = ahead(SWING)
		met = _touches(18.0, 0.40)
	if st == 6:                                             # its weight goes on over her head, and she has to go after it
		sprite.squash = Vector2(0.95, 1.05)
	if st == 17:
		Sfx.play("stomp", -11.0 - game.muffled(pos), 0.9)
		game.fx.kick_up(pos, 0.0, 0.7)
		game.shudder(pos, 0.05)
	if st >= LIVE + DOWN:
		_rests()


## The blow touches her, or she rolls through it. Whoever it hits goes the way it goes, but never over an edge.
func _touches(damage: float, far_: float) -> bool:
	if not strike_at.intersects(hero.hit_box()) or hero.state == Hero.S.DEAD:
		return false
	var hurt := _lands_on(strike_at, damage)
	if hurt and hero.state in [Hero.S.HURT, Hero.S.DEAD]:
		var way := signf(hero.pos.x - pos.x) if (hero.pos.x - pos.x) * dir < 0.0 else dir
		_throws(way, far_)
	return hurt


func _throws(way: float, far_: float) -> void:
	hero.dir = -way
	hero.bump = Vector2(way * minf(far_, maxf(_floor(hero.pos, way, 5.0) - 0.4, 0.0) * 0.094), -0.13)
	hero.vel = Vector2(0, -0.10)
	var at := hero.pos + Vector2(-way * 0.1, -1.2)
	game.fx.star(at, 1.4, true)
	game.fx.ring(at, 0.44, Fx.FOAM, 2.2, 9)
	game.fx.wind(hero.pos + Vector2(way * 1.2, 0), way, 6, 1.9, 2.8)
	game.impact(2)
	game.freeze(11)
	game.shudder(pos, 0.24)
	Sfx.play("slam", -3.0, 1.1)


## So much floor there is that way.
func _floor(at: Vector2, way: float, most: float) -> float:
	var d := 0.0
	var foot := Vector2(at.x, minf(level.floor_below(at.x, at.y - 0.3), at.y + 1.0))
	while d < most and level.goes_on(foot, foot.x + way * (d + 0.25)) and not _shaft(foot.x + way * (d + 0.25)):
		d += 0.25
	return d


# ------------------------------------------------------------------ the hands
func _opens() -> void:
	game.marks.falls(self, Vector2(strike_at.get_center().x, pos.y), 1.45, (st - 4.0) / 24.0, OPEN - st)
	if st in [13, 16]:                                      # one after the other the fingers spread
		var h := far if st == 16 else near
		if not h.gone:
			Sfx.play("rattle", -13.0 - game.muffled(pos), 1.25 if st == 16 else 1.1)
			h.spin += 6.0
	if st == PALM:
		for h: BackHand in [near, far]:
			if not h.gone:
				game.fx.glint(h.point(), 1.3 if h == far or far.gone else 0.8)
		Sfx.play("warn", -7.0)
	if st == OPEN - 5:
		sprite.squash = Vector2(1.06, 0.93)
	if st >= OPEN:
		shows()
		breach = 0.0
		go("grab", "grab")
		cooldown = FREE - OPEN + WAIT
		sprite.squash = Vector2(1.12, 0.92)
		game.fx.wind(pos + Vector2(dir * 2.0, -0.8), dir, 7, 2.0, 2.8)
		game.fx.kick_up(pos + Vector2(-dir * 0.7, 0), -dir, 1.0)
		Sfx.play("lunge", -5.0 - game.muffled(pos), 0.7)


func _grabs() -> void:
	if st <= CLOSE:
		game.marks.falls(self, Vector2(strike_at.get_center().x, pos.y), 1.45, 1.0, 0)
		step_x(dir * clear_run(dir, STEP / CLOSE))
		if not met and strike_at.intersects(hero.hit_box()) and hero.state != Hero.S.DEAD:
			met = _lands_on(strike_at, 8.0 if _hands() == 2 else 14.0)
			holds = met and hero.state == Hero.S.HURT and _hands() == 2
			if met:
				game.fx.star(hero.pos + Vector2(0, -1.2), 1.1, true)
				if not holds:
					_throws(dir, 0.26)
	if st == CLOSE and holds:
		_got_her()
		return
	if st == CLOSE + 2:
		_into_the_ground()
	if st >= sprite.clip.total:
		go("stuck", "stuck")


func _into_the_ground() -> void:
	for h: BackHand in [near, far]:
		if h.gone:
			continue
		var at := Vector2(from.x + dir * (3.15 if h == near else 3.6), pos.y)
		game.fx.quake(at, 0.9 if h == near else 0.7)
		game.fx.shards(at + Vector2(0, -0.2), -dir, 4, chips, 0.08)
	Sfx.play("clamp", -2.0 - game.muffled(pos))
	Sfx.play("slam", -6.0 - game.muffled(pos), 0.9)
	game.shudder(pos, 0.24)
	game.freeze(3)


func _stuck() -> void:
	if st in [20, 31]:                                      # she pulls, and it does not give
		Sfx.play("notch", -8.0 - game.muffled(pos), 0.62)
		Sfx.play("rattle", -15.0 - game.muffled(pos), 0.8)
		game.fx.kick_up(Vector2(_fingers().x, pos.y), -dir, 0.4)
		for h: BackHand in [near, far]:
			h.vel.x -= dir * 0.05
	if st == LOOSE and _hands() > 0:                        # and then it does
		var at := Vector2(_fingers().x, pos.y)
		game.fx.kick_up(at, -dir, 1.0)
		game.fx.kick_up(at, dir, 0.6)
		game.fx.shards(at + Vector2(0, -0.2), -dir, 6, game.fx.dust_light, 0.09)
		game.shudder(pos, 0.08)
		Sfx.play("wrench", -9.0 - game.muffled(pos), 1.1)
	if st >= sprite.clip.total:
		_rests()


## They close around her, and lift her off her feet.
func _got_her() -> void:
	go("hold", "butt")
	taps = 0
	hero.bump = Vector2.ZERO
	hero.vel = Vector2.ZERO
	game.impact(2)
	game.shudder(pos, 0.12)
	Sfx.play("clamp", -4.0 - game.muffled(pos), 1.3)


func _holds() -> void:
	pace = float(DRAWN) / HOLD if st < HOLD else 1.0
	if holds and hero.state != Hero.S.HURT:                 # she has rolled out of it
		holds = false
		if hero.state in [Hero.S.DODGE, Hero.S.MOVE]:       # or jumped out of it, with the drink for that (drinks/upside.gd)
			hero.safe = maxi(hero.safe, 10)
			game.note("out of the hands")
			_spring_open(0.5)
	if holds and st < HOLD:
		hero.st = mini(hero.st, 9 if st >= OUT else 5)       # in the hands of somebody else; a roll goes from the eighth tick on
		hero.safe = maxi(hero.safe, 2)
		hero.bump = Vector2.ZERO
		hero.vel = Vector2.ZERO
		hero.grounded = false
		hero.coyote = 2                                      # there is something to push off from
		var hard := 0.05 + 0.05 * float(st) / HOLD
		var to := pos + Vector2(dir * GRIP.x, GRIP.y) + Vector2(sin(st * 1.35) * hard, cos(st * 2.1) * hard * 0.5)
		hero.pos = hero.pos.lerp(to, 0.45)
		hero.fall_from = hero.pos.y
		if st % 7 == 3:
			Sfx.play("rattle", -12.0, 0.9 + st * 0.01)
			game.shudder(pos, 0.04)
		if st == 12:
			signal_blow("butt", 1.1)
		if st >= OUT and hero.attack_buf > 0:
			hero.attack_buf = 0
			_tapped()
			if state != "hold":
				return
	if st == HOLD - 1:
		game.fx.wind(pos + Vector2(dir * 1.2, -0.8), dir, 4, 1.0, 2.0)
		Sfx.play("swing3", -5.0 - game.muffled(pos), 0.75)
	if st == HOLD:
		strike_at = ahead(BUTT)
		if holds:
			holds = false
			hero.safe = 0
			hero.dir = -dir
			strike_at = strike_at.merge(hero.box())
			_spring_open(1.0)
		if _touches(14.0, 0.44):
			hero.vel.y = -0.04
			sprite.squash = Vector2(1.10, 0.92)
	if st > HOLD and sprite.finished():
		_rests()


## She strikes at the fingers: the first blow cracks them, the next one opens them.
func _tapped() -> void:
	taps += 1
	var h := near if taps == 1 else far
	var at := hero.pos + Vector2(-dir * 0.15, -1.15)
	game.fx.cut(at, deg_to_rad(-30.0 if taps == 1 else 35.0), taps == TAPS)
	game.fx.sparks(at, -dir, 8, 0.36, Fx.HOT)
	game.fx.shards(at, -dir, 3, chips, 0.09)
	Sfx.play("clank", -5.0, 1.25)
	Sfx.play("hit%d" % (1 + taps), -5.0, 1.15)
	game.freeze(3 if taps == 1 else 6)
	game.kick(Vector2(-dir * 0.05, 0))
	hero.sprite.squash = Vector2(1.08, 0.94)
	h.vel += Vector2(-dir * 0.12, -0.10)
	if taps < TAPS:
		_wears(h, 10.0)
		return
	holds = false
	hero.safe = 14
	hero._go(Hero.S.MOVE)
	hero.vel.y = -0.08
	hero.dir = -dir
	hero.attack_buf = Hero.ATTACK_BUFFER                    # and that blow is hers, at once
	hero.dodge_wait = 0
	game.note("struck free")
	cooldown = REEL + WAIT
	go("recoil", "hurt")
	sway_v -= dir * 0.10
	bump.x = -dir * 0.05
	_spring_open(1.3)
	_wears(h, 10.0)


func _spring_open(k: float) -> void:
	near.vel += Vector2(-dir * 0.16, -0.20) * k
	far.vel += Vector2(dir * 0.10, -0.24) * k
	near.spin += 9.0 * k
	far.spin -= 9.0 * k
	Sfx.play("rattle", -9.0 - game.muffled(pos), 1.2)


# ------------------------------------------------------------------ the butt of the bar
func _butts() -> void:
	pace = float(DRAWN) / BUTT_AT if st < BUTT_AT else 1.0
	if st == BUTT_GLINT:
		signal_blow("butt", 1.1)
	if st == BUTT_AT - 1:
		game.fx.wind(pos + Vector2(dir * 1.2, -0.8), dir, 4, 1.0, 2.0)
		Sfx.play("swing3", -5.0 - game.muffled(pos), 0.75)
	if st == BUTT_AT:
		sway_v += dir * 0.07
		sprite.squash = Vector2(1.10, 0.92)
		strike_at = ahead(BUTT)
		_touches(14.0, 0.34)
		game.fx.ghost(sprite, pos, Fx.RED, 5)
	if st > BUTT_AT and sprite.finished():
		rest(WAIT - 12)
		global_cd = WAIT - 12


# ------------------------------------------------------------------ being hit
## Does a blow that travels this way meet the hands in the ground first?
func _on_hands(side: float) -> bool:
	return _dug_in() and side == -dir and _hands() > 0 and not sure


func take(force: float, from_: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	var side := from_ if from_ != 0.0 else signf(pos.x - hero.pos.x)
	var hands := _on_hands(side) and force < hp
	var h := _first_hand()
	if hands:                                               # it is porcelain and oil that flies
		if met_at == Vector2.INF:
			met_at = h.point().lerp(Vector2(hero.pos.x, pos.y - 0.9), 0.3)
		machine = true
		half = 3.4
	var done := super(force, from_, kick * (0.1 if winding_up() or strikes() or _dug_in() else 0.35), angle, crit, big)
	if hands:
		met_at = Vector2.INF
		machine = false
		half = 0.75
	if not done or dead:
		return done
	near.vel += Vector2(side * 0.05, -0.03)
	far.vel += Vector2(side * 0.06, -0.04)
	if hands:
		h.vel += Vector2(side * 0.10, -0.06)
		h.spin += 5.0
		Sfx.play("clank", -9.0, 1.3)
		sway_v += side * 0.05
		_wears(h, force)
	elif big and moved == 0 and not winding_up() and not strikes() and state in ["patrol", "notice", "chase", "rest"]:
		moved = 100
		micro = 6
		go("flinch", "hurt2" if low_blow else "hurt")
	return done


## Small shots she does not like: while she has nothing else to do with them, the hands come forward and catch most of it.
func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	var hands := _on_hands(side) and force < hp
	var up := _shields(side) and force < hp
	if up:
		shields = 26
	if hands:
		machine = true
		half = 3.4
	elif up:                                                # they meet it a good way in front of her
		at = Vector2(pos.x + dir * 1.35, at.y + randf_range(-0.2, 0.2))
		half = 3.4
	var done := super(force, side, at, way, push * 0.2, crit)
	half = 0.75
	machine = false
	if not done or dead:
		return done
	var h := _first_hand()
	if hands:
		h.vel += Vector2(side * 0.02, -0.015)
		_wears(h, force)
	elif up:
		h = near if at.y < pos.y - 1.5 and not near.gone else (far if not far.gone else near)
		h.vel += Vector2(side * 0.035, randf_range(-0.01, 0.01))
		if holes % 3 == 0:
			game.fx.shards(at, -side, 1, chips, 0.07)
	return done


func _shields(side: float) -> bool:
	return side == -dir and turn == 0 and not past and _hands() > 0 and state in ["patrol", "notice", "chase", "rest"]


func soaks(side: float) -> float:
	return thinned() * ((PALMS if _hands() == 2 else ONE_PALM) if _shields(side) else 1.0)


func sawn(force: float, from_: float, at: Vector2, mess: float) -> bool:
	var hands := _on_hands(from_) and force < hp
	var done := super(force, from_, at, mess)
	if hands and done and not dead:
		_wears(_first_hand(), force)
	return done


func _wears(h: BackHand, force: float) -> void:
	if h.gone:
		return
	left[h] -= force
	h.cracked = clampf(1.0 - float(left[h]) / HAND, 0.0, 1.0)
	if left[h] <= 0.0:
		_shatters(h)


## One of the hands breaks off its rod. She has never been without it, and goes down on her knees.
func _shatters(h: BackHand) -> void:
	var at := h.point()
	var name_ := "hand_near" if h == near else "hand_far"
	for c: Art.Chunk in Art.chunks.get(kind, []):
		if c.name == name_:
			var p := Gore.Piece.new()
			p.chunk = c
			p.mirror = dir
			p.pos = at + Vector2(0, -0.35)
			p.last = p.pos
			p.vel = Vector2(-dir * 0.10, -0.26)
			p.spin = -dir * 0.16
			p.deep_v = (0.5 if h == near else -0.3) / 32.0
			p.twitch = 7
			p.bleed = 60
			game.gore._foot(p)
			game.gore.pieces.append(p)
	h.gone = true
	game.fx.shards(at, dir, 9, chips, 0.13)
	game.fx.shards(at, -dir, 9, chips, 0.13)
	game.fx.sparks(at, -dir, 12, 0.44, Fx.HOT)
	game.fx.star(at, 1.5, true)
	for i in 4:
		game.gore.ribbon(at, -PI * 0.5 + (i - 1.5) * 0.5, 0.34 + 0.08 * i, 8, 0.09, true)
	Sfx.play("porcelain", -1.0)
	game.freeze(9)
	game.impact(2)
	game.shudder(pos, 0.2)
	broken()


func flinch() -> void:
	pass


func broken() -> void:
	holds = false
	super()
	Sfx.play("steam", -7.0 - game.muffled(pos), 0.8)
	game.fx.kick_up(pos, 1.0, 1.2)
	game.fx.kick_up(pos, -1.0, 1.2)


## The hands go last: they are where they were, and they still close on something when everything else lies still.
func die(side: float, at: Vector2, way: float) -> void:
	holds = false
	super(side, at, way)
	var there := {"hand_near": near, "hand_far": far}
	game.gore.pieces = game.gore.pieces.filter(func(p: Gore.Piece) -> bool:
		return p.t > 0 or not there.has(p.chunk.name) or not there[p.chunk.name].gone)
	for p: Gore.Piece in game.gore.pieces:
		if p.t == 0 and there.has(p.chunk.name):
			var h: BackHand = there[p.chunk.name]
			p.pos = h.point()
			p.last = p.pos
			p.vel += h.vel * 0.5
			p.twitch = 9


func think() -> void:
	moved = maxi(moved - 1, 0)
	shields = maxi(shields - 1, 0)
	breach_at = 9999.0 if debut() or state == "open" else 90.0      # hands that open always come down: they break when they are stuck. And until they have, nothing breaks the first one of a run
	stun_time = 24 if spent else 70                          # she is up again soon after she has been cut straight through: there is a lot of her
	quick = BUTT_AT if grabs and not butted else RAISE
	var was := state
	super()
	if was == "rise" and state == "rest":                   # up again she does not wait long
		cooldown = WAIT - 12
		global_cd = WAIT - 12
	if dir != way_was:
		way_was = dir
		near.turned()
		far.turned()
	near.z_index = 1 if state in ["grab", "hold"] else 0     # she is between the two of them
	_tell()
	near.tick()
	far.tick()
	for h: BackHand in [near, far]:                         # what is left of one drips
		if h.gone and not dead and game.beat % 46 == h.bends + 5:
			game.gore.drip(pos + Vector2(h.foot.x, h.foot.y) + Vector2(dir * 0.3, 0.1), true)


## Each of her steps is heard.
func legs() -> void:
	var was := sprite.index
	super()
	if sprite.clip.name == "walk" and sprite.index != was and sprite.index in [1, 9]:
		game.shudder(pos, 0.028)
		game.fx.kick_up(pos + Vector2(dir * 0.45, 0), 0.0, 0.45)
		Sfx.play("stomp", -15.0 - game.muffled(pos) - maxf(pos.distance_to(hero.pos) - 5.0, 0.0), 0.88)
		for h: BackHand in [near, far]:
			h.vel.y += 0.02


## What the two on her back do. They have a will of their own, but they always do it a little after her.
func _tell() -> void:
	idle_time += 1
	var a := near.joint()
	var b := far.joint()
	var t := idle_time / 60.0
	near.fixed = Vector2.INF
	far.fixed = Vector2.INF
	near.bends = -1
	far.bends = 1
	near.behind(state in ["butt", "recoil", "hold"] or (shields > 0 and state in ["patrol", "chase", "rest"]) or (state == "stuck" and st >= 38 and st < 46))
	var breath := sin(t * 1.9)
	match state:
		"raise":                                            # they duck out of the way of the bar
			near.aim(a + Vector2(-0.50, 0.02), 188.0, "clutch", 0.10, 0.46)
			far.aim(b + Vector2(0.44, -0.30), 24.0, "half", 0.10, 0.46)
		"swing":
			near.aim(a + Vector2(-0.52, -0.16), 168.0, "half", 0.10, 0.34)
			far.aim(b + Vector2(0.46, -0.34), 38.0, "clutch" if st < 12 else "half", 0.10, 0.34)
		"open":
			if st < 7:
				near.aim(a + Vector2(-0.42, -0.10), 190.0, "clutch", 0.20, 0.50)
				far.aim(b + Vector2(0.42, -0.10), -14.0, "clutch", 0.20, 0.50)
			elif st < 28:
				near.aim(a + Vector2(-0.46, -0.62), 118.0, "half" if st < 13 else "open", 0.15, 0.48)
				far.aim(b + Vector2(0.50, -0.66), 62.0, "half" if st < 13 else "open", 0.15, 0.48)
			else:                                           # further back still, and they tremble
				var u := (st - 28.0) / (OPEN - 28.0)
				var shiver := sin(st * 2.4) * 0.010 * u
				near.aim(a + Vector2(-0.62 - 0.16 * u, -0.66 + shiver), 126.0 + 14.0 * u, "open", 0.15, 0.50)
				far.aim(b + Vector2(0.30 - 0.22 * u, -0.80 - shiver), 74.0 + 16.0 * u, "open", 0.15, 0.50)
		"grab":                                             # one from above, one from below, on the place that was fixed
			far.bends = -1
			near.bends = 1
			var go_on := dir * (from.x - pos.x)
			if st <= 6:
				var shut := smoothstep(2.0, 5.0, float(st))     # wide open as they come, then they snap together
				near.aim(Vector2(go_on + 2.85 + 0.42 * shut, -2.05 + 0.50 * shut), -34.0, "open" if st < 4 else "clutch", 0.62, 0.80)
				far.aim(Vector2(go_on + 2.80 + 0.42 * shut, -0.40 - 0.38 * shut), 18.0, "open" if st < 4 else "clutch", 0.62, 0.80)
			else:                                           # nothing there: they go on into the ground
				_dug(go_on, 0.40)
		"stuck":
			near.bends = 1
			if st < 38:
				_dug(dir * (from.x - pos.x), 0.30)
			else:
				near.aim(a + Vector2(-0.50, -0.44), 140.0, "half", 0.09, 0.30)
				far.aim(b + Vector2(0.52, -0.50), 44.0, "half", 0.09, 0.30)
				near.bends = 1 if st < 44 else -1
		"hold":
			far.bends = -1
			near.bends = 1
			if holds:                                       # one over her shoulder, one round her waist
				var g := Vector2((hero.pos.x - pos.x) * dir, hero.pos.y - pos.y)
				near.aim(g + Vector2(-0.52, -1.72), -38.0, "clutch", 0.55, 0.80)
				far.aim(g + Vector2(-0.48, -0.62), 22.0, "clutch", 0.55, 0.80)
			else:
				near.aim(a + Vector2(-0.20, -0.62), 120.0, "open", 0.10, 0.30)
				far.aim(b + Vector2(0.62, -0.66), 48.0, "open", 0.10, 0.30)
		"butt":                                             # they keep out of it, and look over her shoulder
			near.aim(a + Vector2(-0.46, -0.30), 160.0, "half", 0.12, 0.40)
			far.aim(b + Vector2(0.40, -0.52), 40.0, "half", 0.12, 0.40)
		"recoil":
			near.aim(a + Vector2(-0.60, -0.48), 150.0, "open", 0.10, 0.24)
			far.aim(b + Vector2(0.20, -0.80), 70.0, "open", 0.10, 0.24)
		"notice":
			near.aim(a + Vector2(-0.46, -0.62), 130.0, "open", 0.14, 0.34)
			far.aim(b + Vector2(0.46, -0.66), 50.0, "open", 0.14, 0.34)
		"stagger":                                          # nobody at home
			near.aim(a + Vector2(-0.34, 0.12), 236.0, "rest", 0.05, 0.16)
			far.aim(b + Vector2(0.40, 0.14), -58.0, "rest", 0.05, 0.16)
		"flinch":
			near.aim(a + Vector2(-0.48, -0.40), 150.0, "open", 0.10, 0.24)
			far.aim(b + Vector2(0.48, -0.44), 36.0, "open", 0.10, 0.24)
		_:                                                  # they hang over her shoulders like two birds, and one of them is always about to do something
			var busy := fposmod(t, 6.4)
			near.aim(a + Vector2(-0.44, -0.33 - 0.022 * breath), 158.0 + 5.0 * breath, "half" if busy > 4.6 and busy < 5.1 else "rest", 0.085, 0.30)
			far.aim(b + Vector2(0.42, -0.35 - 0.022 * sin(t * 1.9 - 0.8)), 24.0 + 5.0 * sin(t * 1.9 - 0.8), "half" if busy > 1.7 and busy < 2.3 else "rest", 0.085, 0.30)
			if shields > 0 and state in ["patrol", "chase", "rest"]:      # one above the other before her face and chest
				far.bends = -1
				near.aim(Vector2(1.06, -2.00), 78.0, "half", 0.24, 0.52)
				far.aim(Vector2(1.14, -0.95), -72.0 if near.gone else 66.0, "half", 0.24, 0.52)
			if turn > 0:                                    # they go over her head the short way
				var u := 1.0 - float(turn) / turn_time
				near.aim(a + Vector2(-0.44 + 0.60 * u, -0.42 - 0.20 * sin(PI * u)), 158.0 - 70.0 * u, "half", 0.12, 0.40)
				far.aim(b + Vector2(0.42 - 0.60 * u, -0.44 - 0.20 * sin(PI * u)), 24.0 + 70.0 * u, "half", 0.12, 0.40)


func _dug(go_on: float, k: float) -> void:
	near.bends = 1
	far.bends = 1
	near.aim(Vector2(go_on + 3.10, -0.76), -62.0, "dig", k, 0.70)
	far.aim(Vector2(go_on + 3.66, -0.68), -56.0, "dig", k, 0.70)


## The lamps on the posts flare while the hands are open.
func _draw_over() -> void:
	if not state in ["open", "grab", "hold"] or (state == "open" and st < 6):
		return
	var u := (smoothstep(6.0, 20.0, st) if state == "open" else 1.0) * (0.85 + 0.15 * sin(st * 0.9))
	for n: String in ["lampN", "lampF"]:
		if (near if n == "lampN" else far).gone:
			continue
		if sprite.frame().at.has(n):
			var p := sprite.anchor(n) * Art.CELL
			over.draw_circle(p, 9.0 * u, Color(Fx.HOT, 0.55))
			over.draw_circle(p, 5.0 * u, Color("ffdf8c"))
			over.draw_circle(p, 2.4 * u, Color("fff6dc"))
