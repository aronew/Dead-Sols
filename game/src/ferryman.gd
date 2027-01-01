class_name Ferryman
extends Walker
## Pole Ferryman: he is about distance. Everything he does lands far away from him, and his chest is safe. Where his hands are on the pole says what
## comes: both at the rear end, a long thrust, and she wants to be inside of it; slid to the middle, a low sweep all round his feet, and she has to jump. The second
## always follows the first, unless three blows or one after a perfect dodge bring him down before.

const WIND := 34                ## ticks of the warning before the thrust,
const GLINT := 15               ## and in this one it glints, at his hands: they say what comes. From here on no blow stops him
const BLOW := 4                 ## so long each of the two blows is there
const STEP := 0.9               ## so far he goes with the thrust,
const RUN := 3                  ## in so many ticks
const SPENT := 52               ## then he hangs behind his pole,
const SHIFT := 30               ## his hands slide to its middle,
const GLINT_LOW := 8            ## it glints again,
const LOW := 44                 ## and it sweeps, and lies on the boards until so many ticks after that
const WAIT := 63                ## and from there to the next thrust
const THRUST := Rect2(0.75, -1.75, 2.75, 0.7)           ## seen from where he stands after his step. Whoever's middle is nearer than 1.3 when it begins is inside
const SWEEP := Rect2(-1.2, -0.6, 4.6, 0.6)
const TIP := 3.46               ## how far the end of the pole is ahead of his feet when it is out
const GIVES := 0.9              ## with less room than that to a wall he goes back so far while he takes aim,
const BENDS := 0.12             ## and so much of the pole may be in the wall: it bends
const EDGE := 0.05              ## so near his front foot goes to an edge
const LONG := 14.0              ## what the thrust costs her,
const DEEP := 11.0              ## and the sweep
const BREAKS := 75.0            ## three good blows behind his pole
const KEEPS := 30.0             ## so much life the first one of a run keeps, whatever hits him, until he has shown both his blows,
const TIRES := 700              ## or until this many ticks have gone by
const INSIDE := 1.35            ## nearer than this his thrust would go past her: he gives way,
const NEAR := 2.3               ## and nearer than this while he cannot strike yet,
const CLOSE := 2.1              ## he does not begin it with less room than this for the pole either: only the first one does
const BACK := 0.05              ## so fast,
const CROWDED := 22             ## and if that does not help for so many ticks, he slides his hands to the middle at once
const LIKES := 4.1              ## here he stands most of the time,
const OTHERS := 6.5             ## and here while somebody else is nearer to her
const LETS := 10                ## so long after his thrust somebody else may still begin: what falls then falls between his two blows
const LATEST := 70              ## and he waits no longer than this with the sweep for it
const ABOVE := 1.3              ## if she stands so much higher the pole does not get there: he does not wait under her blade
const HURRY := 1.55             ## he comes so much faster while somebody shoots at him
const FRONT := 0.36             ## and so much of a small shot gets past the pole he carries before him
const LOWER := 3.1              ## if she stands a step below him he has to be nearer than this,
const HIDES := 80               ## and from an edge where she shoots at him, and he cannot get to her, he goes back for so long
const COMES := 200              ## so long he keeps to his own floor while she stands a step below it and does nothing
const FAR := 9.0                ## the first one gives way to her from this near on, for she is to come up to him,
const WAITS := 260              ## and waits so long for it
const UP := 0.25                ## a step one row high does not stop him: so hard he pushes himself up on it,
const OFF := 0.16               ## and so hard off it again,
const STRIDE := 0.075           ## and so far he goes on in each tick of that
const BAMBOO := [Color("bfae76"), Color("8d7f52"), Color("3a3524")]      ## the pole: where the light is on it, its side, and the inside of it

var step := STEP                ## how far he will go this time,
var back := 0.0                 ## or so far back, before a wall,
var into_wall := false          ## and it is a wall that stops the pole
var slope := 0.0                ## how the floor runs ahead of him: so the pole lies too
var from := Vector2.ZERO        ## where he stood when he began
var due := 0                    ## the beat from which on his sweep may fall: somebody else has struck in between
var alone := false              ## this sweep comes without a thrust before it
var close := 0                  ## ticks she has stood inside of his reach, and he could not do anything about it
var shot_at := 0                ## ticks he still minds that somebody shoots at him
var hides := 0                  ## ticks he still keeps out of her sight
var held_off := 0               ## ticks he has stood at the end of his floor and she a step below it
var made_room := 0              ## ticks he has done so
var eager := 0                  ## ticks the first one has seen her and not shown it all yet
var stepped := -1               ## the tick of the walk in which his foot was last heard
var heave := 0.0                ## how far he has straightened up behind the pole that he holds out: 0 to 1
var smear := 0.0                ## where the end of the pole was before the thrust, seen from his feet


func _init() -> void:
	kind = "ferryman"
	machine = true
	half = 0.42
	tall = 2.2
	hp = 110.0
	hp_max = 110.0
	heavy = 1.1
	breach_at = BREAKS
	walk = 0.024
	chase = 0.052
	turn_time = 16
	stride = 0.02786             # clips_ferryman.STRIDE
	quick = WIND
	keep = 4.2
	chips = BAMBOO[0]


# ------------------------------------------------------------------ what the others ask him
## Behind his pole he is winding up already: what hits him there shakes his balance.
func winding_up() -> bool:
	return state in ["wind", "spent", "shift"]


## He has the turn until the sweep is over. Only right after the thrust somebody slow may begin whose blow falls between his two.
func strikes() -> bool:
	return super() and not (state == "spent" and st < LETS)


func armoured() -> bool:
	return (state == "wind" and (st >= GLINT or debut())) or state in ["thrust", "spent", "shift"] or (state == "sweep" and st < BLOW) or _spared(1.0) <= 0.0


func danger() -> Array:
	match state:
		"wind": return [WIND - st, _where()]
		"thrust": return [0, _where()]
		"shift": return [SHIFT - st, _where()]
		"sweep":
			if st < BLOW:
				return [0, _where()]
	return super()


## The box of his blow where she is. On a slope the pole lies along the floor.
func _where() -> Rect2:
	var r := strike_at
	r.position.y += slope * (hero.pos.x - from.x)
	return r


## Nobody is to kill the first one before he has shown both his blows.
func _spared(force: float) -> float:
	return clampf(hp - KEEPS, 0.0, force) if debut() and eager < TIRES and state != "stagger" else force


func _busy() -> bool:
	return state in ["wind", "thrust", "spent", "shift"] or (state == "sweep" and st < BLOW)


# ------------------------------------------------------------------ hunting
func think() -> void:
	eager += int(debut() and aware())
	shot_at = maxi(shot_at - 1, 0)
	breach_at = 9999.0 if state == "wind" and debut() else BREAKS
	if _busy():                                             # nothing pushes him while he aims: it lands where it was meant to
		bump.x = 0.0
	if state == "patrol" and turn == 0 and _homewards():
		return
	super()
	z_index = 1 if state == "thrust" or (state == "spent" and st < 8) or (state == "sweep" and st < 8) else 0      # the pole goes in front of whom it meets
	_lives()


## Nobody is there any more: a step up or down that lies between him and his place does not hold him.
func _homewards() -> bool:
	var off := home.x - pos.x
	if absf(off) < minf(roams, 3.0) + 0.3 or signf(off) != dir or _step_at(dir, half + 0.3) == 0.0:
		return false
	_hops(_step_at(dir, half + 0.3))
	return true


func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if turn > 0:
		return
	if signf(d) != dir and gap > 0.3:
		turn_round()
		return
	if _lets_her_up(gap):
		return
	hides = maxi(hides - 1, 0)
	if hides > 0:
		hides = maxi(hides, shot_at)                        # and as long as she still gets him
		want = -chase if not edge_ahead(-1.0) else 0.0
		return
	var high := pos.y - hero.pos.y
	var far := LIKES + 0.3 if high > -0.6 else LOWER          # the thrust goes over her head down there, only the sweep gets her
	var inside := gap < (INSIDE if debut() else CLOSE + 0.05) and absf(high) < 1.8
	close = close + 1 if inside and maxi(cooldown, global_cd) == 0 else 0
	if ready_to_strike() and begin():
		return
	if high > ABOVE and hero.grounded and gap < LIKES + 0.8:                 # her blade gets down to him there, and his pole not up to her
		want = -chase if gap < LIKES and not edge_ahead(-1.0) else 0.0
	elif inside or (gap < NEAR and cooldown > 20) or (gap < TIP and _room() < TIP - 0.3):
		want = -BACK
	elif gap > far and _off_his_floor(gap):
		pass
	elif game.company(self) and not game.steps_up(self):
		prowl(gap, keep + 0.6 if game.ahead_of(self) == 0 else OTHERS + QUEUE * (game.ahead_of(self) - 1))
	elif gap > far:
		want = chase * (HURRY if shot_at > 0 and gap > keep + 0.6 else 1.0)
	else:
		_measures(gap)


## The first one, and she stands a step below him: he makes room for her, so far that the whole pole lies between them when she has come up. She has to see the long
## one first. Not for ever, and not while she shoots at him.
func _lets_her_up(gap: float) -> bool:
	if not debut() or hero.pos.y < pos.y + 0.6 or hero.pos.y > pos.y + 1.6 or (made_room == 0 and gap > FAR) or shot_at > 0 or made_room > WAITS:
		return false
	made_room += 1
	var end := 0.0
	while end < LIKES + 1.0 and level.goes_on(pos, pos.x + dir * (end + 0.25)):
		end += 0.25
	if end < LIKES - 0.1 and not edge_ahead(-1.0):
		want = -BACK
	else:
		_measures(end)
	return true


## A step to her, a step back, a stop: he tries out the distance.
func _measures(gap: float) -> void:
	steps -= 1
	if steps <= 0:
		if steps_to != 0.0 and game.rng.randf() < 0.7:
			steps_to = 0.0
			steps = game.rng.randi_range(12, 30)
		else:
			steps_to = signf(gap - LIKES + game.rng.randf_range(-0.6, 0.6))
			steps = game.rng.randi_range(14, 22)
	want = walk * 1.5 * steps_to


## Does the floor end here in a step up or down? Up he goes at once. Down only if she shoots at him from there, or if she will not come. Where there is no way
## down to her he does not stand there to be shot at.
func _off_his_floor(gap: float) -> bool:
	var s := _step_at(dir, half + 0.3)
	if s == 0.0:
		held_off = 0
		if shot_at > 0 and edge_ahead():
			hides = HIDES
			return true
		return false
	held_off += 1
	if s < 0.0 or shot_at > 0 or held_off > COMES or made_room > WAITS or gap > keep + 5.0:
		held_off = 0
		_hops(s)
	return true


## So far it is from him to a wall ahead, at the height of the pole.
func _room() -> float:
	var eye := pos + Vector2(0, -1.4)
	return eye.distance_to(level.first_solid(eye, Vector2(dir, 0.0), 8.0))


## He stops before lift shafts and before the next room.
func edge_ahead(way := 1.0) -> bool:
	var x := pos.x + dir * way * (half + 0.3)
	return super(way) or (grounded and (_shaft(x) or _door(x)))


func _door(x: float) -> bool:
	return level.rooms.size() > 1 and level.room_at(pos) == room and level.room_at(Vector2(x, pos.y)) != room


## The floor runs up or down ahead of him: so much for every cell.
func _runs() -> float:
	return clampf((along(pos.x + dir * 3.0) - pos.y) / (dir * 3.0), -0.5, 0.5)


## Never two poles at once: between them nobody is inside of both. And not while a lift carries her past him.
func _holds_back() -> bool:
	for m in game.mobs:
		if m != self and m is Ferryman and m.alive() and (m as Ferryman)._busy():
			return true
	return game.lifts.any(func(l: Lift) -> bool: return l.on and absf(l.vel) > 0.001)


func begin() -> bool:
	if turn > 0 or hero.state == Hero.S.DEAD or _holds_back():
		return false
	from = pos
	slope = _runs()
	var room_ := _room()
	var on := clear_run(dir, STEP, EDGE)
	step = clampf(room_ - TIP, 0.0, on)
	back = clampf(TIP - BENDS - room_, 0.0, clear_run(-dir, GIVES, EDGE))
	into_wall = room_ < step + TIP
	var cornered := room_ + back < TIP - BENDS - 0.2
	var r := THRUST
	r.position.x += step - back
	r.size.x = minf(r.size.x, room_ + 0.1 - r.position.x)
	if not cornered and (debut() or absf(hero.pos.x - pos.x) > CLOSE) and _gets_her(r, 0.35):
		draws(r)
		return true
	r = SWEEP
	if (close > CROWDED or (close > 0 and edge_ahead(-1.0)) or cornered or hero.pos.y > pos.y + 0.6) and _gets_her(r, 0.2) and _clear():
		alone = true
		_shifts()
		return true
	return false


## Would she be hit where she stands now, and not only just?
func _gets_her(r: Rect2, less: float) -> bool:
	strike_at = ahead(r)
	return _where().grow_individual(-less, -0.08, -less, -0.08).intersects(hero.box())


## Both hands go to the rear end.
func draws(r := THRUST) -> void:
	strike_at = ahead(r)
	alone = false
	close = 0
	speed = 0.0
	vel.x = 0.0
	breach = 0.0
	go("wind", "wind")
	game.takes_turn(self)
	Sfx.play("bamboo", -4.0 - game.muffled(pos))
	Sfx.play("slides", -9.0 - game.muffled(pos), 0.9)


# ------------------------------------------------------------------ steps one row high (as ronin.gd)
## So far beside him, does the floor go on one row higher (-1) or one row lower (1), with air enough for him? 0: neither.
func _step_at(way: float, off: float) -> float:
	var x := pos.x + way * off
	if not grounded or level.steep(pos) != 0.0 or _shaft(x) or _door(x):
		return 0.0
	var s := -1.0 if level.solid(floori(x), floori(pos.y - 0.5)) else (1.0 if not level.goes_on(pos, x) else 0.0)
	var foot := Vector2(x, pos.y + s)
	var there := x + (way * half if s > 0.0 else 0.0)      # down there he has to be past the edge with all of him
	return s if s != 0.0 and level.goes_on(foot, there) and _free(there, foot.y - tall) and (s > 0.0 or _free(pos.x, foot.y - tall)) else 0.0


func _hops(s: float) -> void:
	go("hop", "walk")
	sprite.seek(24)
	pace = 0.0
	grounded = false
	vel.y = -UP if s < 0.0 else -OFF
	sprite.squash = Vector2(0.94, 1.06)
	game.fx.kick_up(pos, -dir, 0.4)
	Sfx.play("bamboo", -14.0 - game.muffled(pos), 1.5)


func _in_the_air() -> void:
	if st > 2 and grounded or st > 60:
		sprite.squash = Vector2(1.08, 0.92)
		game.fx.land(pos, 0.5)
		Sfx.play("step", -11.0 - game.muffled(pos), 0.85)
		go("chase" if aware() else "patrol", "walk")
	else:
		vel.x = dir * STRIDE


# ------------------------------------------------------------------ the two blows
func act() -> void:
	match state:
		"hop": _in_the_air()
		"wind": _draws_back()
		"thrust": _thrusts()
		"spent": _hangs()
		"shift": _slides()
		"sweep": _sweeps()


## A point of the drawing, where it is in the level.
func _at(what: String, or_ := Vector2(0, -1.3)) -> Vector2:
	return pos + sprite.anchor(what, or_).rotated(sprite.rotation)


func _signals(size: float) -> void:
	game.fx.glint(_at("gripF"), size)
	Sfx.play("warn", -7.0)


func _draws_back() -> void:
	if back > 0.0 and st <= 12:
		step_x(-dir * back / 12.0)
		if st % 4 == 0:
			game.fx.kick_up(pos + Vector2(dir * 0.3, 0), dir, 0.25)
		if st == 12:
			from = pos
	if st == 10:                                            # his rear foot takes hold of the boards
		game.fx.kick_up(pos + Vector2(-dir * 0.65, 0), -dir, 0.35)
	if st == GLINT:
		_signals(1.3)
	if st > GLINT and st < WIND - 1:                        # all of him is behind the pole, and it bends
		var u := float(st - GLINT) / (WIND - GLINT)
		sprite.squash = Vector2(1.0 + 0.035 * u, 1.0 - 0.03 * u)
		sprite.jolt.x = (1.4 if st % 2 else -1.4) * u * u
	if st == WIND - 9:
		Sfx.play("bamboo", -11.0 - game.muffled(pos), 1.35)
	if st >= WIND:
		_lets_go()


func _lets_go() -> void:
	smear = absf(sprite.anchor("tip", Vector2(2.2, 0)).x)
	go("thrust", "thrust")
	due = game.beat + BLOW + SPENT + SHIFT
	cooldown = SPENT + SHIFT + LOW + WAIT
	sprite.squash = Vector2(1.17, 0.90) if not into_wall else Vector2(0.97, 1.03)      # it cannot stretch into a wall
	sway_v = 0.0
	var foot := pos + Vector2(-dir * 0.65, 0)
	game.fx.kick_up(foot, -dir, 1.1)
	game.fx.cloud(foot, -dir, 1.3, 0.22, 18)
	game.fx.wind(pos + Vector2(dir * 1.6, -1.0), dir, 5, 0.8, 3.4)
	game.shudder(pos, 0.08)
	Sfx.play("pole", -1.0 - game.muffled(pos))
	_meets(LONG)
	met = met or (hero.pos.x - pos.x) * dir < THRUST.position.x + step      # it has gone past her who is inside: his step does not push her into it


## The blow is there. It meets her once.
func _meets(damage: float) -> void:
	if not met and hero.state != Hero.S.DEAD and _where().intersects(hero.hit_box()):
		met = true
		_lands_on(_where(), damage)


func _thrusts() -> void:
	if st <= RUN:
		game.fx.ghost(sprite, pos, Fx.RED, 7 - st, sprite.rotation)
		step_x(dir * step * [0.5556, 0.3333, 0.1111][clampi(st, 1, RUN) - 1])      # clips_ferryman._way
	if st < BLOW:
		_meets(LONG)
		return
	heave = 0.0
	go("spent")                                             # the drawings go on by themselves: the pole whips
	var tip := _at("tip", Vector2(dir * TIP, -1.4))
	if into_wall:
		game.fx.star(tip, 0.9)
		game.fx.sparks(tip, -dir, 5, 0.34)
		_splinters(tip, -dir, 5, 0.11)
		game.shudder(pos, 0.13)
		Sfx.play("stick", -7.0 - game.muffled(pos), 0.8)
	else:
		game.fx.wind(tip + Vector2(-dir * 0.3, 0.35), dir, 3, 0.7, 1.3)


## He hangs behind his pole, and she can have him, if she is inside. Then his hands begin to slide.
func _hangs() -> void:
	if sprite.clip.name == "thrust" and sprite.finished():
		sprite.play("spent")
	if st == 10:
		Sfx.play("bamboo", -13.0 - game.muffled(pos), 1.2)
	if st > 12:                                             # he heaves at the weight out there, and the pole swings after it
		heave = 0.5 - 0.5 * cos(TAU * (st - 12) / 28.0)
		sprite.squash += Vector2(-0.018, 0.055) * heave * 0.22      # on top of what a blow does to him
		if (st - 38) % 28 == 0 and sprite.clip.name == "spent":
			sprite.seek(11)
	if game.lands_by != self:
		due = maxi(due, game.lands + game.APART)
	if st >= SPENT and (game.beat + SHIFT >= due or st > SPENT + LATEST):
		_shifts()


## May his sweep fall in so many ticks, seen from what the others do?
func _clear() -> bool:
	return game.lands_by == self or game.beat + SHIFT >= game.lands + game.APART


func _shifts() -> void:
	if not alone and slope == 0.0:
		from = pos
	strike_at = ahead(SWEEP)
	close = 0
	go("shift", "shift")
	if alone:                                               # he stands already
		sprite.seek(4)
		breach = 0.0
	game.takes_turn(self)
	Sfx.play("slides", -3.0 - game.muffled(pos))
	Sfx.play("bamboo", -9.0 - game.muffled(pos), 0.8)


func _slides() -> void:
	if st == 3 and (hero.pos.x - pos.x) * dir < -0.5 and hero.state != Hero.S.DEAD:      # she has got behind him: up goes the pole, and round,
		sprite.play("turn", true)
		sprite.seek(5)
	elif st == 7 and sprite.clip.name == "turn":             # and before it glints she is in front of him again
		dir = -dir
		slope = _runs()
		from = pos
		strike_at = ahead(SWEEP)
		sprite.play("shift")
		sprite.seek(8)
		sprite.squash = Vector2(1.08, 0.93)
		game.fx.kick_up(pos, -dir, 0.45)
		Sfx.play("clack", -12.0 - game.muffled(pos), 0.7)
	if st in [1, 3, 5]:                                     # dust and fibres where his palms run
		_splinters(_at("gripN"), -dir, 1, 0.05)
	if st == GLINT_LOW:
		_signals(1.3)
		game.fx.kick_up(pos + Vector2(dir * 0.6, 0), dir, 0.3)
	if st > GLINT_LOW and st < SHIFT - 1:
		var u := float(st - GLINT_LOW) / (SHIFT - GLINT_LOW)
		sprite.squash = Vector2(1.0 + 0.03 * u, 1.0 - 0.035 * u)
		sprite.jolt.x = (1.4 if st % 2 else -1.4) * u * u
	if st >= SHIFT:
		_reaps()


func _reaps() -> void:
	shows()
	go("sweep", "sweep")
	cooldown = LOW + WAIT
	sprite.squash = Vector2(1.14, 0.90)
	game.fx.wind(pos + Vector2(dir * 0.8, 0.0), dir, 4, 0.5, 3.0)
	game.shudder(pos, 0.08)
	Sfx.play("reaps", -1.0 - game.muffled(pos))
	_meets(DEEP)


func _sweeps() -> void:
	if st < BLOW:
		game.fx.ghost(sprite, pos, Fx.RED, 5, sprite.rotation)
		_meets(DEEP)
	if st in [1, 2, 3, 4]:                                  # it takes along what lies on the boards
		var x: float = pos.x + dir * [0.8, 1.9, 2.8, 3.3][st - 1]
		game.fx.kick_up(Vector2(x, along(x)), dir, 0.35 + 0.12 * st)
	if st == 2:
		var x := pos.x - dir * 0.9
		game.fx.kick_up(Vector2(x, along(x)), -dir, 0.4)
	if st == 12:                                            # and there it lies
		var x := pos.x + dir * 1.9
		game.fx.land(Vector2(x, along(x)), 0.5)
		Sfx.play("clack", -9.0 - game.muffled(pos), 0.6)
		sprite.squash = Vector2(1.04, 0.95)
	if st == 26:
		Sfx.play("slides", -15.0 - game.muffled(pos), 1.2)
	if st >= LOW:
		alone = false
		rest(WAIT)


## It meets her. The long one throws her the way the pole goes, the low one takes her feet away.
func _lands(damage: float) -> bool:
	var hurt := super(damage)
	if not hurt or not hero.state in [Hero.S.HURT, Hero.S.DEAD]:
		return hurt
	var at := hero.pos + Vector2(0, -1.3 if state == "thrust" else -0.35)
	var far := 0.05 if _drop_behind() else 1.0
	if state == "thrust":
		hero.dir = -dir
		hero.bump = Vector2(dir * 0.34 * far, -0.10)
		hero.vel.y = -0.09
		game.fx.slash(at - Vector2(dir * 1.7, 0), at + Vector2(dir * 1.9, 0), 0.0, 0.09, 9)
		game.fx.ring(at, 0.36, Fx.FOAM, 2.2, 9)
	else:
		hero.bump = Vector2(dir * 0.13 * far, -0.07)
		hero.vel.y = -0.09
		game.fx.land(hero.pos, 1.0)
	game.fx.star(at, 1.15, true)
	game.impact(1)
	game.freeze(9)
	game.shudder(pos, 0.16)
	Sfx.play("slam", -5.0, 1.45)
	return hurt


## Nobody is thrown off an edge.
func _drop_behind() -> bool:
	var at := hero.pos
	for i in 7:
		var x := at.x + dir * 0.5
		var y := level.path(at, x, 0.52)
		if y == INF:
			return not level.solid(floori(x), floori(at.y - 0.6))
		at = Vector2(x, y)
	return false


# ------------------------------------------------------------------ the pole is of wood
func _splinters(at: Vector2, way: float, n: int, size: float) -> void:
	var i: int = game.fx.bits.size()
	game.fx.shards(at, way, n, BAMBOO[0], size)
	while i < game.fx.bits.size():
		var b: Fx.Bit = game.fx.bits[i]
		b.pos = at + (b.pos - at) * 0.4
		b.col = BAMBOO[0] if i % 3 else BAMBOO[1]
		b.tone = BAMBOO[1] if i % 3 else BAMBOO[2]
		for k in b.pts.size():
			b.pts[k] *= Vector2(1.7, 0.42)
		i += 1


## The air behind the end of the pole, gone again before one has seen it: a long thin wedge after the thrust, and a scythe that lies on the floor all round him
## after the sweep.
func _draw_over() -> void:
	if state == "sweep":
		_draw_scythe()
		return
	var k := -1.0
	if state == "thrust":
		k = 0.0
	elif state == "spent" and st < 4:
		k = (st + 1) / 5.0
	if k < 0.0 or sprite.clip.name != "thrust":
		return
	var tip: Vector2 = sprite.anchor("tip", Vector2(dir * TIP, -1.4)) * Art.CELL
	var way := (tip - sprite.anchor("gripF", Vector2(dir * 0.4, -1.4)) * Art.CELL).normalized()
	var long := lerpf(absf(tip.x - ((from.x - pos.x) + dir * smear * 0.4) * Art.CELL), 0.0, 1.0 - pow(1.0 - k, 2.0))      # back to where the tip was before
	if long < 8.0:
		return
	over.draw_set_transform(Vector2.ZERO, sprite.rotation)
	var head := tip + way * 16.0
	var tail := tip - way * long
	var mid := tail.lerp(head, 0.80)
	var w := 24.0 * (1.0 - k)
	for q: Array in [[w + 5.0, Fx.INK], [w, Fx.RED], [w * 0.40, Fx.FOAM]]:
		var r := way.orthogonal() * float(q[0]) * 0.5
		over.draw_colored_polygon(PackedVector2Array([tail, mid - r, head, mid + r]), q[1])
	over.draw_set_transform(Vector2.ZERO)


## From behind him, past his toes, and out in front of him: as far as the box of the sweep goes.
func _draw_scythe() -> void:
	const N := 30
	var head := lerpf(140.0, -36.0, 1.0 - pow(1.0 - clampf((st + 2.0) / 4.5, 0.0, 1.0), 2.0))      # most of the way in the first tick: if it hits, the picture stands still then
	var tail := lerpf(140.0, -36.0, clampf((st - 1.0) / 7.0, 0.0, 1.0))
	if tail - head < 6.0:
		return
	var old := clampf((st - 3.0) / 6.0, 0.0, 1.0)
	var outer := PackedVector2Array()
	var inner := PackedVector2Array()
	var mid := PackedVector2Array()
	var out := PackedVector2Array()
	var in_ := PackedVector2Array()
	for i in N + 1:
		var u := float(i) / N
		var a := deg_to_rad(lerpf(tail, head, u))
		var th := 0.52 * (1.0 - 0.75 * old) * pow(sin(PI * pow(u, 1.8) * 0.94 + 0.02), 0.75)
		outer.append(_on_floor(a, 1.0))
		inner.append(_on_floor(a, 1.0 - th))
		mid.append(outer[-1].lerp(inner[-1], 0.55))
		var across := outer[-1] - inner[-1]
		var ink := across.normalized() * Fx.LINE * 1.15 * clampf(across.length() / 9.0, 0.0, 1.0)
		out.append(outer[-1] + ink)
		in_.append(inner[-1] - ink)
	over.draw_set_transform(Vector2.ZERO, sprite.rotation)
	Pen.band(over, out, in_, Fx.INK)
	Pen.band(over, outer, inner, Fx.RED)
	Pen.band(over, mid, inner, Fx.ROSE)
	var dry := PackedVector2Array()                       # and one dry stroke that runs ahead of it
	for i in range(10, N - 1):
		dry.append(outer[i] + (outer[i] - Vector2(0.6 * dir, -0.26) * Art.CELL) * 0.09)
	Pen.stroke(over, dry, 4.0 * (1.0 - 0.6 * old), Fx.RED, 0.75)
	over.draw_set_transform(Vector2.ZERO)


func _on_floor(a: float, r: float) -> Vector2:
	var y := -0.26 + 0.46 * r * sin(a)
	return Vector2((0.60 + 2.85 * r * cos(a)) * dir, minf(y, 0.04 + (y - 0.04) * 0.35)) * Art.CELL


# ------------------------------------------------------------------ being hit
func take(force: float, from_: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	if met_at != Vector2.INF:                               # not a blade
		shot_at = 90
	var rooted := _busy()
	var left := _spared(force)
	if winding_up():
		breach += (breach_at if crit else 0.0) + force - left
	var got := super(left, from_, 0.0 if rooted else kick, angle, crit, big)
	if got and alive() and state in ["spent", "shift"]:
		_shaken(from_ if from_ != 0.0 else signf(pos.x - hero.pos.x), big or crit)
	return got


func sawn(force: float, from_: float, at: Vector2, mess: float) -> bool:
	var left := _spared(force)
	if winding_up():
		breach += force - left
	return super(left, from_, at, mess)


func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	shot_at = 90
	if _fended(side):                                       # and none of them holds him up on his way
		pricks = 0.0
	var left := _spared(force)
	if winding_up():
		breach += (force - left) * soaks(side)
	return super(left, side, at, way, 0.0 if _busy() else push, crit)


func _bleed() -> bool:
	if _spared(1.0) <= 0.0:
		bleed = 0
	return super()


## On his way to her the pole is before him, and most of a small shot glances off it.
func soaks(side: float) -> float:
	return (FRONT if _fended(side) else 1.0) * thinned()


func _fended(side: float) -> bool:
	return side * dir < 0.0 and state in ["patrol", "notice", "chase", "rest", "hop", "wind", "flinch"]


## It goes through him from head to foot, and the pole whips. But his hands go on with what they do.
func _shaken(side: float, hard: bool) -> void:
	sway_v += side * (0.10 if hard else 0.07)
	sprite.squash = Vector2(0.86, 1.10) if hard else Vector2(0.90, 1.07)
	if state == "spent":
		sprite.play("spent", true)
	_splinters(_at("gripF"), side, 4 if hard else 2, 0.10)
	Sfx.play("bamboo", -9.0 - game.muffled(pos), 1.5)


func broken() -> void:
	shows()                                                 # she has found out what helps
	alone = false
	super()
	sprite.jolt = Vector2.ZERO
	_splinters(_at("gripF"), -dir, 9, 0.13)
	Sfx.play("snapped", -6.0, 1.15)


func die(side: float, at: Vector2, way: float) -> void:
	super(side, at, way)
	_splinters(pos + Vector2(0, -1.3), side, 12, 0.16)
	_splinters(pos + Vector2(0, -1.3), -side, 5, 0.12)
	Sfx.play("snapped", -2.0, 0.92)


# ------------------------------------------------------------------ how he moves
## His weight goes back in the drawings already: he does not lean and tremble as well.
func legs() -> void:
	super()
	if winding_up():
		sway_to = -dir * 0.055 * heave if state == "spent" else 0.0
	if not state in ["wind", "shift"]:
		sprite.jolt = Vector2.ZERO
	sprite.breathing = sprite.clip.name in ["idle", "rest", "stunned"]
	if state == "flinch":                                   # a heavy blow lifts him: thrown back as long as he rises, upright again as he comes down
		sprite.rate = 0.0 if not grounded and vel.y < 0.0 else 1.0
	if state in ["patrol", "chase"] and sprite.clip.name == "walk":
		if speed < 0.0:
			sprite.play("back")
			sprite.rate = clampf(absf(pos.x - last.x) / 0.05, 0.6, 1.4)
		elif shot_at > 0:
			sprite.rate = clampf(absf(pos.x - last.x) / stride, 0.6, 2.9)
	elif state == "patrol" and sprite.clip.name == "idle" and meek:
		sprite.play("rest")
	var lie := atan(slope) if _busy() or state == "sweep" else 0.0      # on a slope he goes into it with all of his body, and the pole lies along the floor
	sprite.rotation = lerp_angle(sprite.rotation, lie, 0.25)


## One hears him: hands on the boards where others have feet, and the pole that is set down when he turns.
func _lives() -> void:
	var far: float = maxf(pos.distance_to(hero.pos) - 5.0, 0.0) * 1.5 + game.muffled(pos)
	if far > 20.0 or sprite.left != sprite.clip.frames[sprite.index].ticks:
		return
	if sprite.clip.name == "walk" and sprite.index in [0, 8] and sprite.time != stepped:
		stepped = sprite.time
		Sfx.play("step", -14.0 - far, 0.86)
	elif sprite.clip.name == "back" and sprite.index in [1, 3] and sprite.time != stepped:
		stepped = sprite.time
		Sfx.play("step", -17.0 - far, 0.95)
	elif sprite.clip.name == "turn" and sprite.index == 1:
		Sfx.play("clack", -15.0 - far, 0.62)
	elif sprite.clip.name == "stunned" and sprite.index == 0 and st < 16:
		Sfx.play("clack", -9.0 - far, 0.55)
		game.fx.land(pos + Vector2(dir * 0.5, 0), 0.7)
