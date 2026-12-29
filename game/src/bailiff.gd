class_name Bailiff
extends Walker
## Gate Bailiff: two shields and one eye between them. One shield stands before him, the other lies over him like a roof, and so he comes on, slowly, and does not
## stop. Nothing gets through from the front, however hard. But when he strikes he strikes with a shield: it goes into the floor and does not come out, and
## he hangs over it with his back open. Only the blow after a dodge in the last moment gets through his guard.

const WIND := 44                ## ticks from the first dip to the fall of the shield
const FALL := 4                 ## and so many until it is down
const STUCK := 58               ## it stands in the floor
const LIFT := 14
const BLOW := Rect2(1.2, -3.2, 2.5, 3.3)     ## where the shield comes down: whoever is beside his feet or behind him is not under it
const PUSH := Rect2(0.3, -2.0, 2.3, 2.0)
const PUSH_AT := 24
const CLOSE := 2.15             ## she stands at his shield,
const OFF := 3.5                ## so far from where the floor ends he stops: whoever comes over a gap has a place to land,
const NO_PUSH := 4.0            ## and nobody is pushed off who has less floor than this behind her
const HER_SIDE := 0.6           ## her blows carry her this near to him from behind while he strikes, and no nearer
const PATIENCE := 40            ## and so long he bears it
const BREAK := 130.0            ## so much into his back while he is stuck, and he goes down
const FACE := 1.36              ## the front shield, seen from his feet,
const ROOF := 3.3               ## and the one over him
const INTO := 2.75              ## where the struck one goes into the floor
const STONE := Color("d3c9c8")  ## the floor of his district, when it flies,
const DUST := Color("e6ddd8")   ## and when it is dust
const DUST_SHADE := Color("b8adb4")
const SWAP := 20                ## when he turns, the shields change places in this tick: from now on he looks the other way

var close_for := 0              ## ticks she has stood at his shield
var rung := 0                   ## ticks a blow still rings in his arm
var pushed := false             ## the last thing he did was a push: next comes the shield from above
var going := false              ## he is on his way
var foot := -1                  ## the drawing of the walk that was heard last
var sore := 0                   ## ticks until a blow into his back startles him again
const DIZZY := 95               ## two turns within so many ticks, and the third time he strikes at the way he looks
const THIN := [3.0, 7.0]        ## what goes past every guard loses its force on the way to his shield: from here on, to here,
const LEFT := [0.4, 0.15]       ## and so much of it is left
const BACKS := 1.5              ## shot at from where he cannot get at her he goes back, so much quicker than he comes
const OUT_OF_REACH := 4.2
const STANDS := 11.0            ## as far as this

var spun := 0                   ## turns, one soon after the other
var turned_at := -999
var shot_at := 0                ## ticks he still gives way to somebody who shoots at him,
var stubborn := 0               ## and ticks he comes on all the same, because there was no more room behind him
var nailed := false             ## he went down over a shield that stood in the floor already


func _init() -> void:
	kind = "bailiff"
	half = 0.75
	tall = 2.65
	hp = 300.0
	hp_max = 300.0
	heavy = 6.0
	walk = 0.018
	chase = 0.026
	turn_time = 44
	stride = 0.022
	rest_time = 10
	quick = PUSH_AT
	keep = 2.8
	shadow = 1.15
	cut_size = 1.3


# ------------------------------------------------------------------ what the others ask it
func winding_up() -> bool:
	return state == "windup" or (state == "shove" and st < PUSH_AT)


func armoured() -> bool:
	return true


func danger() -> Array:
	match state:
		"windup": return [WIND + FALL - st, strike_at]
		"slam": return [maxi(FALL - st, 0), strike_at]
		"shove":
			if st < PUSH_AT + 3:
				return [maxi(PUSH_AT - st, 0), strike_at]
	return super()


## The side the front shield stands on.
func front() -> float:
	return dir if turn == 0 or turn_time - turn < SWAP else -dir


## Is the front shield up? Down on his knees he hangs on it, and nothing stops anything.
func up() -> bool:
	return state != "stagger" and not (state == "rise" and st < 18)


func roofed() -> bool:
	return up() and turn == 0 and not state in ["windup", "slam", "stuck", "rise"] and not (state == "lift" and st < 10)


func guards(from: float, _big: bool) -> bool:
	if not up():
		return false
	if roofed() and hero.pos.y < pos.y - 2.7 and absf(hero.pos.x - pos.x) < 1.5:
		return true
	if from == 0.0:
		return (hero.pos.x - pos.x) * front() > 0.2
	return signf(from) == -front()


## The shield before him belongs to him.
func box() -> Rect2:
	return super().grow_side(SIDE_RIGHT if front() > 0.0 else SIDE_LEFT, FACE - half) if up() else super()


# ------------------------------------------------------------------ hunting
func think() -> void:
	breach_at = BREAK if state == "stuck" else INF
	rung = maxi(rung - 1, 0)
	sore = maxi(sore - 1, 0)
	shot_at = maxi(shot_at - 1, 0)
	stubborn = maxi(stubborn - 1, 0)
	if state in ["stuck", "slam", "windup", "shove", "stagger"]:
		bump.x = 0.0
	super()
	_steps()
	if state == "stagger":
		_kneels()
	elif state == "rise" and st == 18:
		_tears_out()
	_stands_in_the_way()
	_holds_her_back()
	_is_a_roof()


## He never prowls. He comes on, until she stands at his shield, and there he waits for his turn.
func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if turn > 0:
		return
	if signf(d) != dir and gap > 0.3:
		if clean():
			going = false
			if spun >= 2 and game.beat - turned_at < DIZZY and ready_to_strike() and _room_for_it():
				spun = 0
				_heaves()
			else:
				turn_round()
		else:
			want = walk
		return
	if gap < (CLOSE if rung == 0 else PUSH.end.x + 0.3) and hero.grounded and hero.pos.y > pos.y - 1.2:
		close_for += 1
	else:
		close_for = maxi(close_for - 1, 0)
	if clean():
		if close_for >= PATIENCE and not pushed and global_cd < 34 and grounded and hero.state != Hero.S.DEAD and game.may_strike(self) and _may_shove():
			_shoves()
			return
		if ready_to_strike() and begin():
			return
	if shot_at > 0 and gap > OUT_OF_REACH and _gives_way(gap):
		return
	var at := 2.0 if not game.company(self) or game.steps_up(self) else keep
	going = gap > at + (0.0 if going else 0.5) or (going and not clean() and gap > 1.92)
	going = going and not edge_ahead() and not _drops(OFF)  # he stops before he gets there, not a hair's breadth at a time over it
	if going and rung == 0:
		want = chase


## Do his feet stand as they do when he stands still? Only from there he strikes, turns or stops: nobody sees him jump.
func clean() -> bool:
	return sprite.clip.name != "walk" or sprite.index >= 21 or sprite.index <= 2


func begin() -> bool:
	if not reaches(BLOW):
		return false
	if not _room_for_it():
		if _may_shove():
			_shoves()
			return true
		return false
	spun = 0
	_heaves()
	return true


func _heaves() -> void:
	wind("windup", "windup", BLOW)
	sprite.squash = Vector2.ONE
	close_for = 0
	pushed = false
	Sfx.play("heave", -4.0 - _far())


## She shoots at him from where he cannot get to her: he goes back behind his shield, step by step, until she has to come. Where it goes no
## further he has had enough of it and comes on. Returns whether he goes back now.
func _gives_way(gap: float) -> bool:
	var no_more := edge_ahead(-1.0) or _drops(OFF, -1.0) or wall != 0
	if gap < STANDS and not no_more:
		want = -chase * BACKS
		going = false
		return true
	if not clean():                                         # to the end of the step
		want = -chase if not no_more else 0.0
		return not no_more
	if no_more:
		shot_at = 0
		stubborn = 300
		return false
	return true


## Is there a floor for the shield to go into, and no wall before it?
func _room_for_it() -> bool:
	var x := pos.x + dir * (INTO + 0.35)
	for far: float in [1.4, 1.9, 2.4, INTO, INTO + 0.35]:   # a shaft or a gap on the way: no
		var y := level.path(pos, pos.x + dir * far, 0.3)
		if y == INF or absf(y - pos.y) > 0.3:
			return false
	return level.goes_on(pos, x) and not level.solid(floori(x), floori(pos.y - 0.6)) and not level.solid(floori(pos.x + dir * 2.0), floori(pos.y - 0.6))


## Does the floor end within so many cells from him? A wall is no such end.
func _drops(far: float, way := 1.0) -> bool:
	var at := pos
	while absf(at.x - pos.x) < far:
		var x := at.x + dir * way * 0.5
		var y := level.path(at, x, 0.52)
		if y == INF:
			return not level.solid(floori(x), floori(at.y - 0.6))
		at = Vector2(x, y)
	return false


## Is she within reach, and does she land on a floor?
func _may_shove() -> bool:
	return reaches(PUSH) and not _drops(absf(hero.pos.x - pos.x) + NO_PUSH)


## Where something hangs so low that nobody gets over him, he does not go. Nor into the shaft of a lift.
func edge_ahead(way := 1.0) -> bool:
	if super(way):
		return true
	if state == "patrol" and _drops(OFF, way) and not _drops(OFF, -way):
		return true
	var x := pos.x + dir * way * (half + 0.25)
	return grounded and (_shaft(x) or (_low(x + dir * way * 0.5) and not _low(pos.x)))


func _low(x: float) -> bool:
	for k in range(1, 6):
		if level.solid(floori(x), floori(pos.y - 0.5 - k)):
			return true
	return false


func turn_round() -> void:
	super()
	spun = spun + 1 if game.beat - turned_at < DIZZY else 1
	turned_at = game.beat
	foot = -1


## How much quieter he is from where she stands. In decibels.
func _far() -> float:
	return game.muffled(pos) + 0.7 * maxf(pos.distance_to(hero.pos) - 4.0, 0.0)


# ------------------------------------------------------------------ the shield falls
func act() -> void:
	match state:
		"windup": _winds()
		"slam":
			if st >= FALL:
				_strikes()
		"stuck": _is_stuck()
		"lift":
			if st == 3:
				_tears_out()
			elif st == 12:
				_thud(1.2, 0.05)
			if st >= LIFT:
				rest(60)
		"shove": _pushes()


## go() in the middle of a tick: the first drawing is seen for as long as it is meant to be.
func _cue(s: String, clip: String) -> void:
	go(s, clip)
	sprite.left += 1


func _winds() -> void:
	if st in [11, 15, 19]:                                  # the pumps let go of their steam
		game.fx.puff(pos + sprite.anchor("pack", Vector2(-dir * 0.3, -1.9)), 0.075, Vector2(-dir * 0.006, -0.050), 26)
	if st == WIND + FALL - warn - 4:                        # high over him, on the edge that will come down
		signal_blow("tip", 1.35)
	if st == 41:                                            # one step, and all of him behind it
		game.fx.kick_up(pos + Vector2(sprite.anchor("footF").x, 0), dir, 0.8)
		game.shudder(pos, 0.06)
		Sfx.play("stomp", -7.0 - _far(), 0.72)
	if st >= WIND:
		_cue("slam", "slam")
		game.fx.sweep(self, sprite, dir, -3.0, 5.0, 1.0, 0.7, 6.0, true)
		Sfx.play("axe", -3.0, 0.62)


func _strikes() -> void:
	shows()
	_cue("stuck", "stuck")
	breach = 0.0
	var met_her := hit(22.0)
	sprite.squash = Vector2.ONE
	sway_v = 0.0
	if met_her and hero.state in [Hero.S.HURT, Hero.S.DEAD]:
		hero.bump = Vector2(signf(hero.pos.x - pos.x) * (0.06 if _drops(absf(hero.pos.x - pos.x) + NO_PUSH) else 0.25), -0.15)
	var at := pos + Vector2(dir * INTO, 0)
	game.fx.quake(at, 2.2, true)
	_dust(at, 2.6, 0.36, 50)
	for way: float in [-1.0, 1.0]:                          # the floor flies: slabs of it, and what is small
		game.fx.shards(at + Vector2(way * 0.3, -0.05), way * 1.3, 4, STONE, 0.30)
	game.fx.shards(at + Vector2(0, -0.1), dir, 8, STONE, 0.13)
	game.rattle(0.07, 16)
	game.gore.stir(Rect2(at.x - 3.0, at.y - 1.5, 6.0, 2.0), 0.0, 1.3)
	game.birds.scare(pos, 10.0)
	game.shudder(pos, 0.34)
	game.punch(0.035, at + Vector2(0, -0.6))
	game.freeze(4)
	game.rumble(0.4, 0.9, 0.25)
	Sfx.play("gate", -1.0 - _far())


## It does not come out. He pulls, and he pulls again.
func _is_stuck() -> void:
	var at := pos + Vector2(dir * INTO, 0)
	if st == 5:
		_thud(1.0, 0.05)
	if st in [26, 45]:
		Sfx.play("clank", -13.0 - _far(), 0.62)
	if st in [27, 30, 45, 49]:
		game.fx.shards(at + Vector2(0, -0.08), -dir, 2, STONE, 0.08)
		game.fx.puff(at + Vector2(-dir * 0.1, -0.08), 0.05, Vector2(-dir * 0.02, -0.012), 20)
	if st >= STUCK:
		_cue("lift", "lift")


## And out it is.
func _tears_out() -> void:
	var at := pos + Vector2(dir * INTO, 0)
	game.fx.shards(at + Vector2(0, -0.1), -dir * 0.4, 8, STONE, 0.14)
	_dust(at, 1.2, 0.20, 32)
	game.shudder(pos, 0.09)
	Sfx.play("wrench", -5.0 - _far())


## A wall of dust that rolls away to both sides. It comes out of the broken floor, so it is dust in the rain too; the water flies by itself (quake).
func _dust(at: Vector2, long: float, high: float, life: int) -> void:
	for way: float in [-1.0, 1.0]:
		for k in 3:                                         # many small billows that run into one, the outer ones lower and gone sooner
			game.fx.cloud(at + Vector2(way * (0.1 + 0.30 * long * k), 0), way, long * 0.42, high * (1.0 - 0.24 * k), life - 5 * k, DUST, DUST_SHADE)
		game.fx.cloud(at + Vector2(way * 0.2 * long, -0.55 * high), way, long * 0.36, high * 0.75, int(life * 0.7), DUST, DUST_SHADE)


## The front shield comes down.
func _thud(ahead_: float, hard: float) -> void:
	game.fx.kick_up(pos + Vector2(front() * ahead_, 0), 0.0, 0.35)
	game.shudder(pos, hard)
	Sfx.play("thud", -7.0 - _far(), 0.7)


# ------------------------------------------------------------------ she stands too long at his shield
func _shoves() -> void:
	wind("shove", "shove", PUSH)
	sprite.squash = Vector2.ONE
	close_for = 0
	pushed = true


func _pushes() -> void:
	if st == PUSH_AT - warn:
		signal_blow("wall", 1.1)
	if st >= PUSH_AT and st < PUSH_AT + 3 and not met:
		if strike_at.intersects(hero.hit_box()):
			met = true
			if _lands_on(strike_at, 8.0) and hero.state in [Hero.S.HURT, Hero.S.DEAD]:
				hero.bump = Vector2(dir * 0.31, -0.08)          # three cells
				game.freeze(9)
	if st == PUSH_AT:
		game.fx.wind(pos + Vector2(dir * 0.8, 0), dir, 6, 2.0, 1.8)
		game.fx.kick_up(pos + Vector2(dir * 1.0, 0), dir, 1.0)
		game.shudder(pos, 0.12)
		Sfx.play("stomp", -3.0 - _far(), 0.8)
		Sfx.play("axe", -9.0, 0.8)
	if st in [41, 43]:
		_thud(1.2 if st == 43 else 0.5, 0.04)
	if sprite.finished():
		rest(46)


# ------------------------------------------------------------------ a wall that walks
## His feet and his shield are heard and felt, each in its own drawing.
func _steps() -> void:
	if sprite.clip.name == "walk" and sprite.index != foot:
		foot = sprite.index
		if foot in [10, 22]:
			game.fx.kick_up(pos + Vector2(sprite.anchor("footN" if foot == 10 else "footF").x, 0), 0.0, 0.4)
			game.shudder(pos, 0.035)
			Sfx.play("stomp", -13.0 - _far(), 0.66)
		elif foot in [4, 16]:
			game.shudder(pos, 0.015)
			Sfx.play("thud", -16.0 - _far(), 0.7)
	if turn > 0:
		var t := turn_time - turn
		if t == 1:
			Sfx.play("heave", -13.0 - _far(), 1.25)
		elif t in [15, 32]:
			game.fx.kick_up(pos, 0.0, 0.4)
			game.shudder(pos, 0.03)
			Sfx.play("stomp", -12.0 - _far(), 0.7)
		elif t == 22:
			_thud(1.17, 0.07)


## She does not walk through a shield, and does not jump through it either: over the roof, or rolling through.
func _stands_in_the_way() -> void:
	if not up() or hero.state in [Hero.S.DODGE, Hero.S.MANTLE, Hero.S.SLAM, Hero.S.DEAD] or hero.passing():
		return
	var side := front()
	var d := (hero.pos.x - pos.x) * side
	var high := ROOF if roofed() else 2.3
	var room := FACE + hero.half + 0.18
	if d < 0.0 or d > room or hero.pos.y < pos.y - high or hero.pos.y > pos.y + 0.6:
		return
	hero.step_x(side * minf(room - d, 0.13))


## While he strikes her own blows do not carry her through him from behind, out to where the shield falls. Not even the rush out of a dodge.
func _holds_her_back() -> void:
	if hero.state != Hero.S.ATTACK or not state in ["windup", "slam", "stuck"] or absf(hero.pos.y - pos.y) > 2.0:
		return
	var was := (hero.last.x - pos.x) * dir
	var d := (hero.pos.x - pos.x) * dir
	if was < 0.0 and d > maxf(was, -HER_SIDE):
		hero.step_x(dir * (maxf(was, -HER_SIDE) - d))


## Whoever comes down on the roof with all of her weight is thrown off it, over his back.
func _is_a_roof() -> void:
	var top := pos.y - ROOF
	if hero.state != Hero.S.SLAM or hero.st <= 5 or not roofed() or absf(hero.pos.x - pos.x) > 1.3 or hero.last.y > top + 0.5 or hero.pos.y < top:
		return
	hero.pos.y = top
	hero.sprite.squash = Vector2(1.12, 0.86)
	hero._go(Hero.S.MOVE)
	hero.vel = Vector2.ZERO
	hero.bump = Vector2(-dir * 0.17, -0.13)
	hero.air_jumps = 1
	bar = 150
	_rings(Vector2(hero.pos.x, top + 0.25), 0.0)


func legs() -> void:
	if rung > 0 and turn == 0 and state in ["patrol", "notice", "chase", "rest"]:      # it knocks the shield against him, and he pushes it back
		sprite.play("block")
		sprite.rate = 1.0
		return
	super()
	sprite.breathing = false                                # his drawings breathe
	if winding_up():
		sway_to = 0.0


# ------------------------------------------------------------------ being hit
func _rings(at: Vector2, side: float) -> void:
	game.fx.star(at, 0.75)
	game.fx.sparks(at, -side if side != 0.0 else dir, 9, 0.38)
	game.freeze(4)
	Sfx.play("toll", -4.0)
	if turn == 0 and state in ["patrol", "notice", "chase", "rest"]:
		rung = 15
		sprite.play("block", true)


## Where on the shields a blow from her ends.
func _on_shield(y: float) -> Vector2:
	var x := clampf(absf(hero.pos.x - pos.x) - 1.1, FACE, INTO if state == "stuck" else FACE + 0.3)
	return Vector2(pos.x + front() * x, clampf(y, pos.y - 1.9, pos.y - 0.4))


## However hard: it rings, and that is all.
func blocked(_force: float, side: float, at: Vector2) -> void:
	if hero.pos.y < pos.y - 2.7:
		at = Vector2(clampf(hero.pos.x, pos.x - 0.9, pos.x + 0.9), pos.y - ROOF + 0.2)
	else:
		at = _on_shield(at.y)
	if state != "shove":                                    # while he gathers for a push she is not driven out of its reach
		hero.bump.x = -side * 0.13
		close_for += 24
	_rings(at, side)


func gnawed(force: float, side: float, at: Vector2) -> void:
	super(force, side, _on_shield(at.y))
	close_for += 1


func dinged(force: float, side: float, at: Vector2) -> void:
	super(force, side, _on_shield(at.y))


func _counts(force: float, from: float) -> void:
	if state == "stuck" and alive() and not guards(from, false):
		breach += force


func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	if not alive():
		return false
	if not sure and guards(from, big):
		if crit:                                            # the blow after a dodge in the last moment, with whatever it is
			return _opened(force * 0.5, from)
		var far := absf(hero.pos.x - pos.x)
		if far > OUT_OF_REACH and stubborn == 0 and state in ["chase", "rest", "notice", "patrol"]:
			shot_at = 240
		var through := force * remap(clampf(far, THIN[0], THIN[1]), THIN[0], THIN[1], LEFT[0], LEFT[1])
		if past and hp > through:                           # nothing slows a giant sword down, but his guard stays where it is
			hp -= through
			bar = 150
			threat += force
			flash = 3
			_rings(_on_shield(pos.y - 1.3), from)
			game.fx.shards(_on_shield(pos.y - 1.3), from, 4, chips, 0.12)
			return true
	_counts(force, from)
	var got := super(force, from, kick, angle, crit, big)
	_heavy()
	if got and alive() and not sure and sore == 0 and turn == 0 and state in ["patrol", "notice", "chase", "rest"]:      # it startles him, once
		sore = 150
		go("flinch", "hurt")
	return got


func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	_counts(force, from)
	var got := super(force, from, at, mess)
	_heavy()
	return got


func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	if crit and alive() and not sure and guards(side, false):
		return _opened(force, side)
	_counts(force, side)
	var got := super(force, side, at, way, push, crit)
	_heavy()
	return got


## A blow does not bend him as it bends others.
func _heavy() -> void:
	sprite.squash = Vector2.ONE.lerp(sprite.squash, 0.3)
	sway_v *= 0.5


## The guard is torn aside.
func _opened(force: float, side: float) -> bool:
	hp = maxf(hp - force, 1.0)
	threat += force
	bar = 150
	flash = 3
	var at := _on_shield(pos.y - 1.4)
	game.fx.star(at, 1.6, true)
	game.fx.shards(at, side, 9, chips, 0.16)
	game.freeze(10)
	Sfx.play("deflect", -3.0, 0.6)
	broken()
	return true


## Down on his knee. If no shield stands in the floor yet he drives one in to hold himself.
func broken() -> void:
	nailed = state in ["stuck", "slam"]
	turn = 0
	rung = 0
	super()
	cooldown = 50


func _kneels() -> void:
	if st == 1 and not nailed:
		var at := pos + Vector2(dir * INTO, 0)
		game.fx.quake(at, 1.3, false)
		_dust(at, 1.4, 0.21, 32)
		game.shudder(pos, 0.12)
		Sfx.play("gate", -8.0, 1.2)
	elif st == 12:
		_dust(pos + Vector2(-dir * 0.3, 0), 1.5, 0.21, 34)
		game.shudder(pos, 0.16)
		Sfx.play("stomp", -2.0, 0.6)
	elif st > 20 and st % 23 == 0:
		game.fx.sparks(pos + sprite.anchor("pack", Vector2(0, -1.4)), -dir, 4, 0.20, Fx.HOT)
		game.fx.puff(pos + sprite.anchor("pack", Vector2(0, -1.4)), 0.07, Vector2(-dir * 0.02, -0.03), 26)


func die(side: float, at: Vector2, way: float) -> void:
	super(side, at, way)
	_dust(pos, 2.4, 0.31, 52)
	game.fx.shards(middle(), side, 10, chips, 0.20)
	game.shudder(pos, 0.30)
	Sfx.play("gate", -4.0, 0.85)
