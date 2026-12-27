class_name Porter
extends PressWalker
## Drowned Porter: he carries his crate on hands and feet, and the river runs out of him. He tears his hands off the boards and stands up, as high as no door
## is, and then all of him comes down: a short wave runs off to each side, so that nobody is safe behind him. Jump it. After that his hands are stuck
## in the floor and his head hangs before her. Nothing makes him flinch; only while his body is up there can it be broken.
## On his hands he is all crate and shell: shots do little to him then, and he comes faster.

const RISES := 48               ## ticks from the first dip to the blow,
const UP := 12                  ## from here on his hands are off the boards: what hits him now shakes his balance,
const FALLS := 4                ## and so many at the end he falls
const HELD := 60                ## his hands are in the boards,
const FREED := 24               ## and so long he needs until he stands on them again
const NAPS := 12                ## and then he catches his breath, no longer: whoever has stood beside him till now has to look up again
const WAKES := 6.5              ## she has to come so near,
const SPIES := 9.5              ## for the first one of a run not even that, if nobody else is still up near him
const BLOW := Rect2(-1.7, -2.2, 3.4, 2.2)
const HAND := 1.2               ## so far beside his middle his hands go into the floor,
const FROM := 1.4               ## the two halves of the wave begin,
const RUNS := 4.5               ## and so far each of them goes
const LIKES := 5.0              ## he goes on until she is so near, if he can: then a small step back is not enough
const AWAY := 4.4               ## so far he goes away from somebody who stands where he cannot get at her,
const HIGH := 2.1               ## and that begins so high over his floor, right beside him
const TALL := [2.4, 3.1]        ## on his hands, and up
const BREAKS := 75.0            ## three good blows
const KEEPS := 80.0             ## so much life the first one of a run keeps, whatever hits him, until he has come down once,
const TIRES := 900              ## or until this many ticks have gone by
const SHELL := 0.3              ## what small shots do to him while he goes on his hands,
const DUCKED := 0.1             ## and while he has pulled his head in
const HURRY := 2.4              ## he comes so much faster while he is shot at
const WATER := Color("bfd8d6")
const WOOD := [Color("b89f9b"), Color("765f63"), Color("2b232a")]      ## a wet board: its edge in the light, its side, and the hole it leaves
const EDGES := [["dripA", "dripB", 1.0], ["dripB", "dripC", 1.0], ["elbowN", "wristN", 0.55], ["elbowF", "wristF", 0.55], ["belly", "chin", 0.7]]      ## the edges the water leaves him at, and how much of it

var drops: Array[Array] = []    ## water in the air: [where, how fast, how thick, how long for its speed]
var boards: Array[Array] = []   ## boards that jump out of the floor: [where, how steep it lies there, ticks, which way, how high]
var flow := 0.0                 ## how much of the water leaves him now
var step := -1                  ## the drawing of the walk that was heard last
var awake_for := 0              ## ticks since he woke up
var shot_at := 0                ## ticks he still minds that somebody shoots at him
var lost := 0                   ## ticks she has been where he cannot get at her
var sore := 0                   ## ticks a blow still shows in his face, without holding him up,
var sore_next := 0              ## and until the next one does
var company := 0                ## those who stand between her and him


func _init() -> void:
	super()
	kind = "porter"
	half = 1.05
	tall = TALL[0]
	hp = 300.0
	hp_max = 300.0
	heavy = 3.2
	walk = 0.018
	chase = 0.018
	turn_time = 40
	stride = 0.018
	rest_time = NAPS
	breach_at = BREAKS
	quick = RISES
	warn = 22
	keep = 4.6
	shadow = 1.35
	cut_size = 1.15
	chips = WOOD[0]


func _ready() -> void:
	super()
	for s in cloth:                                         # the red cloth is the Press Walker's
		s.queue_free()
	cloth.clear()
	cloth_at.clear()


# ------------------------------------------------------------------ what the others ask him
func winding_up() -> bool:
	return state == "windup"


## The sign sits on his shell, up there as well as on his knees.
func cut_here() -> Vector2:
	return pos + sprite.anchor("chest", Vector2(0, -1.3))


func danger() -> Array:
	match state:
		"windup": return [RISES - st, strike_at]
		"slam": return [maxi(FALLS - st, 0), strike_at]
	return [999, Rect2()]


## On hands and feet, behind everything he carries.
func _hunched() -> bool:
	return state in ["asleep", "ducks", "settles", "wake", "patrol", "notice", "chase", "rest", "lift"] or (state == "windup" and st < UP)


## Does what hits him now shake his balance?
func _wobbles() -> bool:
	return state == "windup" and st >= UP and (not debut() or awake_for >= TIRES)


func _naps() -> bool:
	return state in ["asleep", "settles"]


# ------------------------------------------------------------------ hunting
func think() -> void:
	awake_for += int(not _naps())
	lost = lost + 1 if not _naps() and hero.state != Hero.S.DEAD and absf(hero.pos.x - pos.x) < 14.0 and _cut_off() else 0
	shot_at = maxi(shot_at - 1, 0)
	sore = maxi(sore - 1, 0)
	sore_next = maxi(sore_next - 1, 0)
	breach_at = BREAKS if _wobbles() else 9999.0
	if state == "windup" and st < UP:
		breach = 0.0
	match state:
		"":
			if news and not meek:                               # those whom a place has put there sleep
				go("asleep", "asleep")
		"asleep":
			threat = 0.0
			awake_for = 0
			if _hears():
				_wakes()
		"patrol":                                               # she is gone: back to his place, and down on his hands
			if news and turn == 0:
				if absf(home.x - pos.x) < 0.3:
					go("settles", "wake")
					sprite.seek(sprite.clip.total - 1)
				elif signf(home.x - pos.x) != dir:
					turn_round()
	if strikes() or state == "stuck":                       # nothing pushes him from where he strikes: the marks on the floor stay what they are
		bump.x = 0.0
	super()
	tall = TALL[1] if state == "slam" or (state == "windup" and st >= UP) else TALL[0]
	for b: Array in boards:
		b[2] += 1
	boards = boards.filter(func(b: Array) -> bool: return b[2] <= SPRINGS)


## She comes near, or somebody who stood between them has just gone down.
func _hears() -> bool:
	if meek or game.calm or hero.state == Hero.S.DEAD:
		return false
	var d := hero.pos - pos
	var n: int = game.mobs.filter(func(m: Mob) -> bool: return m != self and m.alive() and not m.flies and absf(m.pos.x - pos.x) < 12.0 and absf(m.pos.y - pos.y) < 2.0).size()
	var fell := n < company
	company = n
	return (absf(d.x) < (SPIES if debut() and n == 0 else WAKES) and absf(d.y) < 3.0) or (fell and absf(d.x) < 14.0 and absf(d.y) < 5.0)


func _wakes() -> void:
	go("wake", "wake")
	threat = 6.0
	Sfx.play("wet", -8.0, 0.7)
	Sfx.play("strap", -13.0, 0.8)


func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if turn > 0:
		return
	if ready_to_strike() and begin():
		return
	if signf(d) != dir and gap > 0.5:
		turn_round()
	elif sore > 0:
		pass
	elif lost > 16 and gap < AWAY and not edge_ahead(-1.0) and wall != -int(dir):      # nothing of his gets to her there, but her blade gets to him: he goes away
		want = -chase * HURRY
	elif lost > 16 and shot_at > 0 and (gap < AWAY + 1.2 or edge_ahead() or absf(along(hero.pos.x) - _under_her()) > HIGH):
		go("ducks", "wake")
		sprite.seek(sprite.clip.total - 1)
	elif lost > 16 and gap < AWAY + 1.2:                      # and waits there until she comes down
		pass
	elif game.company(self) and not game.steps_up(self):
		prowl(gap)
	elif gap > 1.6:
		want = chase * (HURRY if shot_at > 0 and gap > 4.5 else (1.5 if gap > 7.0 else 1.0))


## Is she somewhere neither his hands nor his wave could get to, on a hood, on another floor, behind an edge or a step?
func _cut_off() -> bool:
	var d := hero.pos.x - pos.x
	if absf(d) < BLOW.end.x + hero.half - 0.2:
		return absf(_under_her() - along(hero.pos.x)) >= HIGH
	if absf(d) > FROM + RUNS - 0.3 and edge_ahead(signf(d) * dir):
		return true
	var c := _course(signf(d), absf(d))
	return absf(c.x - hero.pos.x) > 0.6 or absf(c.y - _under_her()) > 0.7


func _under_her() -> float:
	return hero.pos.y if hero.grounded else level.floor_below(hero.pos.x, hero.pos.y - 0.3)


func begin() -> bool:
	if not _headroom(pos.x) or not _gets_her():
		return false
	wind("windup", "windup", BLOW)
	sprite.squash = Vector2.ONE                             # the drawings do it
	sore = 0
	return true


## Would he or one half of his wave touch her where she stands now?
func _gets_her() -> bool:
	var d := hero.pos.x - pos.x
	if absf(d) < BLOW.end.x + hero.half - 0.2:
		return absf(_under_her() - along(hero.pos.x)) < HIGH
	if absf(d) > (FROM + RUNS - 0.3 if edge_ahead(signf(d) * dir) else LIKES):
		return false
	var c := _course(signf(d), absf(d))
	return absf(c.x - hero.pos.x) < 0.6 and absf(c.y - _under_her()) < 0.7


## The way one half of the wave takes, as far as so many cells beside him: where it ends, and how high the floor lies there. It knows the
## same ends as the wave itself (Shot._wave).
func _course(way: float, to := FROM + RUNS) -> Vector2:
	var at := Vector2(pos.x, pos.y)
	while absf(at.x - pos.x) < to - 0.001:
		var x := at.x + way * minf(0.25, to - absf(at.x - pos.x))
		var y := level.path(at, x, 0.31)
		if y == INF or level.blocks(floori(x), floori(y - 0.4), int(way)):
			break
		at = Vector2(x, y)
	return at


## Can he stand up here? Not under a roof, and not under the boards of a hood either.
func _headroom(x: float) -> bool:
	for k in 4:
		for side: float in [-0.9, 0.0, 0.9]:
			var c := Vector2i(floori(x + side), floori(pos.y - 0.5 - k))
			if level.solid(c.x, c.y) or (k > 0 and level.one_way(c.x, c.y)):
				return false
	return true


## He stops before lift shafts, before the next room, and where he could not stand up any more.
func edge_ahead(way := 1.0) -> bool:
	var x := pos.x + dir * way * (half + 0.3)
	return super(way) or (grounded and (_shaft(x) or _door(x) or (_headroom(pos.x) and not _headroom(pos.x + dir * way * 0.3))))


func _door(x: float) -> bool:
	return level.rooms.size() > 1 and level.room_at(pos) == room and level.room_at(Vector2(x, pos.y)) != room


# ------------------------------------------------------------------ the blow
func act() -> void:
	match state:
		"windup": _rises()
		"slam":
			_strips(FALLS - st, 1.0)
			if st >= FALLS:
				_falls()
		"stuck": _held()
		"lift":
			if st in [6, 10]:
				_tears(-1.0 if st == 6 else 1.0, 0.0)
			if st in [13, 17]:
				_puts(-1.0 if st == 13 else 1.0, 0.05)
			if st >= FREED:
				rest(NAPS)
				global_cd = NAPS
		"wake":
			if sprite.finished():
				go("chase", "walk")
		"settles":
			pace = -1.0
			if sprite.index == 0:
				go("asleep", "asleep")
		"ducks": _ducks()


func _rises() -> void:
	if st == 1:
		Sfx.play("strap", -3.0)
	if st in [11, 14]:                                      # the hands leave the boards
		_tears(-1.0 if st == 11 else 1.0, -5.0)
	if st == UP:
		Sfx.play("downpour", -5.0)
	if st == RISES - warn:
		signal_blow("glint", 1.5)
	if st >= UP:
		_strips(RISES - st, smoothstep(UP, UP + 11, st))
	if st == RISES - FALLS:
		go("slam", "slam")
		sprite.left += 1
		for hand: String in ["handN", "handF"]:                # the air tears behind both hands
			game.fx.sweep(self, sprite, dir, -1.0, 4.0, 0.9, 0.42, 3.0, true, false, false, hand)
		Sfx.play("axe", -2.0, 0.55)


## Where the two halves of the wave will run.
func _strips(wait: int, grown: float) -> void:
	for way: float in [-1.0, 1.0]:
		var long := absf(_course(way).x - pos.x) - FROM + 0.35
		if long > 0.4:
			game.marks.runs(self, pos + Vector2(way * FROM, 0), way * long * grown, grown == 1.0, maxi(wait, 0))


func _falls() -> void:
	go("stuck", "stuck")
	sprite.left += 1
	shows()
	hit(22.0)
	sprite.squash = Vector2.ONE
	sway_v = 0.0
	for way: float in [-1.0, 1.0]:
		var at := Vector2(pos.x + way * HAND, along(pos.x + way * HAND))
		var n: int = game.fx.bits.size()
		game.fx.quake(at, 1.5, true)
		_of_wood(n)
		game.fx.splash(at + Vector2(way * 0.3, 0), 1.5, way * 0.5)
		game.fx.splash(at - Vector2(way * 0.5, 0), 1.1, -way * 0.2)
		loosens(at + Vector2(way * 0.15, 0), way, 0.55)
		if absf(_course(way).x - pos.x) < FROM + 0.3:         # an edge or a wall right beside his hand
			continue
		var w := Half.new()
		w.far = RUNS
		w.fire(game, self, "wave", Vector2(pos.x + way * FROM, along(pos.x + way * FROM)), Vector2(way * 0.25, 0), 14.0 * power)
	game.shudder(pos, 0.34)
	game.punch(0.035, pos + Vector2(0, -0.6))
	game.freeze(4)
	game.birds.scare(pos, 10.0)
	Sfx.play("boards", 0.0)
	Sfx.play("slam", -5.0, 0.75)


func _held() -> void:
	if st in [26, 47]:                                      # he pulls, and they do not come
		Sfx.play("strap", -9.0, 1.2)
		for way: float in [-1.0, 1.0]:
			_splinters(Vector2(pos.x + way * HAND, along(pos.x + way * HAND) - 0.05), -way * 0.4, 2, 0.08)
	if st >= HELD:
		go("lift", "lift")
		sprite.left += 1


## His head under his crate, for as long as she shoots from where he cannot get at her.
func _ducks() -> void:
	if sprite.clip.name == "wake":
		pace = -1.6
		if sprite.index == 0:
			sprite.play("asleep")
			pace = 1.0
	elif shot_at == 0 or not _cut_off():
		lost = 0
		go("wake", "wake")
		pace = 1.5


## One hand leaves the boards.
func _tears(way: float, loud: float) -> void:
	var x := pos.x + sprite.anchor("handN" if way < 0.0 else "handF").x
	var at := Vector2(x, along(x))
	_splinters(at + Vector2(0, -0.1), way * dir, 3, 0.10)
	game.fx.splash(at, 0.7, way * dir * 0.3)
	Sfx.play("prise", -2.0 + loud, 1.0 if way < 0.0 else 1.12)


## One hand comes down on them.
func _puts(way: float, hard: float) -> void:
	var x := pos.x + sprite.anchor("handN" if way < 0.0 else "handF").x
	var at := Vector2(x, along(x))
	game.fx.splash(at, 0.8)
	game.shudder(pos, hard)
	Sfx.play("stomp", -11.0 - game.muffled(pos), 0.8)


func _splinters(at: Vector2, way: float, n: int, size: float) -> void:
	var from: int = game.fx.bits.size()
	game.fx.shards(at, way, n, WOOD[0], size)
	_of_wood(from)


## What has flown up since then is no stone but wood: long splinters, dark on one side.
func _of_wood(from: int) -> void:
	for i in range(from, game.fx.bits.size()):
		var b: Fx.Bit = game.fx.bits[i]
		if b.kind in ["ring", "cracks"] and absf(along(b.pos.x + 0.5) - along(b.pos.x - 0.5)) > 0.1:      # both lie flat, and this floor does not
			b.t = b.life
		elif b.kind in ["sheet", "cloud"]:                    # what runs along the floor here is the wave and nothing beside it, and there is no dust on boards as wet as these
			b.t = b.life
		elif b.kind == "shard":
			b.col = WOOD[0] if i % 3 else WOOD[1]
			b.tone = WOOD[1] if i % 3 else WOOD[2]
			for k in b.pts.size():
				b.pts[k] *= Vector2(1.5, 0.55)


# ------------------------------------------------------------------ how he is hurt
## What a blow may still take from him. Nobody is to kill the first one before he has come down once.
func _spared(force: float) -> float:
	return clampf(hp - KEEPS, 0.0, force) if debut() and awake_for < TIRES and state != "stagger" else force


func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	var was := hp
	if met_at != Vector2.INF:                                # not a blade
		shot_at = 90
		if absf(pos.x - hero.pos.x) > 4.5 and not past:
			force *= 0.35 if state == "ducks" else (0.6 if _hunched() else 1.0)
	var through := super(_spared(force), from, kick, angle, crit, big)
	_feels(was, from, 9 if big or crit else 5)
	return through


func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	var was := hp
	var through := super(_spared(force), from, at, mess)
	_feels(was, from, 1)
	return through


func soaks(_side: float) -> float:
	return (DUCKED if state == "ducks" else SHELL if _hunched() else 1.0) * thinned()


func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	var was := hp
	shot_at = 90
	var through := super(_spared(force), side, at, way, 0.0 if _hunched() else push, crit)      # and none of them pushes him back on his way to her
	_feels(was, side, 1)
	return through


## A blow shows, but it holds nothing up: his face twists, and water flies out of the crate. In his sleep it is the last thing she gets for nothing.
func _feels(was: float, side: float, wet: int) -> void:
	if not alive():
		return
	if hp < was:
		var top := pos + sprite.anchor("top", Vector2(0, -tall))
		for i in wet:
			drops.append([top + Vector2(game.rng.randf_range(-0.6, 0.6), game.rng.randf_range(0.0, 0.7)),
				Vector2(side * game.rng.randf_range(0.02, 0.12) + game.rng.randf_range(-0.03, 0.03), -game.rng.randf_range(0.02, 0.13)), game.rng.randf_range(0.6, 1.1), game.rng.randf_range(1.2, 2.2)])
		if sore_next == 0 and wet > 1 and turn == 0 and state in ["chase", "rest", "notice"]:
			sore = 14
			sore_next = 44
			sprite.play("hurt", true)
	if _naps() or (state == "wake" and st < 40):
		threat = maxf(threat, 9.0)
		dir = signf(hero.pos.x - pos.x) if hero.pos.x != pos.x else dir
		if grounded and hero.state != Hero.S.DEAD and game.may_strike(self) and begin():
			return
		if _naps():
			_wakes()


## His knees give, his hands find the floor, and all the water in the crate comes over his shoulders. Cut through while he hangs in the boards he is down there already.
func broken() -> void:
	var low := state != "windup"
	super()
	if low:
		sprite.seek(19)
	Sfx.play("crate", -8.0, 0.8)
	Sfx.play("downpour", -4.0, 1.15)
	_spills(18, 0.10)
	game.fx.splash(pos, 1.6)


## Water over all the edges of the crate at once.
func _spills(n: int, force: float) -> void:
	for i in n:
		var a := sprite.anchor("dripA", Vector2(-0.7, -tall)).lerp(sprite.anchor("dripC", Vector2(0.7, -tall)), game.rng.randf())
		drops.append([pos + a, Vector2(a.x * game.rng.randf_range(0.2, 1.0) * force, -game.rng.randf_range(0.0, 0.7) * force), game.rng.randf_range(0.7, 1.25), game.rng.randf_range(1.4, 2.6)])


func die(side: float, at: Vector2, way: float) -> void:
	super(side, at, way)
	var foot := level.floor_below(pos.x, pos.y - 0.3)
	for k: Array in [[-1.1, 1.5], [0.0, 2.6], [1.1, 1.5]]:
		game.fx.splash(Vector2(pos.x + float(k[0]), foot), k[1], side * 0.4 + float(k[0]) * 0.3)
	_splinters(pos + Vector2(0, -1.7), side, 9, 0.17)
	Sfx.play("crate", 0.0)
	Sfx.play("downpour", -6.0, 0.85)


# ------------------------------------------------------------------ how he moves
func legs() -> void:
	super()
	sprite.breathing = false                                # his drawings do that themselves
	if state in ["windup", "slam", "stuck", "lift", "asleep", "ducks", "settles", "wake"]:      # and the leaning too
		sway_to = 0.0
	if state in ["asleep", "wake", "ducks", "settles"]:
		sprite.rate = pace
	if sore > 0 and turn == 0 and state in ["chase", "rest", "notice"]:
		sprite.play("hurt")
		sprite.rate = 1.0
	if sprite.clip.name == "walk" and sprite.index != step:
		if sprite.index in [9, 21]:
			_puts(-1.0 if sprite.index == 21 else 1.0, 0.035)
		step = sprite.index
	if sprite.clip.name == "turn" and sprite.index != step:
		if sprite.index in [11, 12]:
			_puts(-1.0 if sprite.index == 11 else 1.0, 0.03)
		step = sprite.index
	_pours()


# ------------------------------------------------------------------ the water that runs off him
func _pours() -> void:
	var most := 0.0
	match sprite.clip.name:
		"windup": most = 2.3 * smoothstep(8.0, 12.0, sprite.time) * (1.0 - 0.86 * smoothstep(17.0, 38.0, sprite.time))
		"slam": most = 0.5
		"stuck": most = 1.0 if sprite.time < 12 else 0.16
		"lift", "rise": most = 0.45
		"stagger": most = 0.7
		"wake": most = 0.35
		"turn": most = 0.4 if sprite.time < 26 else 0.2
		"walk": most = 0.22
		"asleep": most = 0.05
		_: most = 0.10
	flow = lerpf(flow, most, 0.35)
	for k in EDGES.size():
		var gush := 0.65 + 0.35 * sin(game.beat * (0.13 + 0.03 * k) + k * 2.1)               # it comes in gushes, not evenly
		var n: float = flow * float(EDGES[k][2]) * gush
		for more in ceili(n):
			if game.rng.randf() > n - more:
				break
			var u: float = game.rng.randf()
			var at := pos + sprite.anchor(EDGES[k][0], Vector2(0, -1.0)).lerp(sprite.anchor(EDGES[k][1], Vector2(0, -1.0)), u * u * (3.0 - 2.0 * u))
			drops.append([at, Vector2(vel.x * 0.4 + game.rng.randf_range(-0.006, 0.006), 0.01), game.rng.randf_range(0.6, 1.0) * (0.55 + 0.45 * minf(n, 1.0)), game.rng.randf_range(1.6, 3.4)])
	for q: Array in drops:
		q[1].y += 0.0115
		q[0] += q[1]
	for q: Array in drops:
		if q[0].y >= pos.y and game.rng.randf() < 0.5:
			var b: Fx.Bit = game.fx._bit("bead", Vector2(q[0].x, pos.y - 0.03), game.rng.randi_range(8, 14), 0.014 + 0.010 * q[2], WATER, Vector2(game.rng.randf_range(-0.045, 0.045), -game.rng.randf_range(0.03, 0.08)))
			b.grav = 0.011
			b.drag = 0.97
			b.ground = pos.y
	drops = drops.filter(func(q: Array) -> bool: return q[0].y < pos.y)
	over.queue_redraw()


# ------------------------------------------------------------------ the boards that jump
const SPRINGS := 15             ## ticks a board is in the air


## A board jumps out of the floor and slaps down again. None of them quite like the one beside it.
func loosens(at: Vector2, way: float, high: float) -> void:
	boards.append([at, atan(level.steep(at)), 0, way * game.rng.randf_range(0.4, 1.3), high * game.rng.randf_range(0.65, 1.25), game.rng.randf_range(0.19, 0.25)])


func _draw_over() -> void:
	for b: Array in boards:
		_board(b)
	for q: Array in drops:                                  # a drop is round where it falls to and runs out to a point behind; the faster it is the longer. One even line around it
		var head: Vector2 = (q[0] - pos) * Art.CELL
		var way: Vector2 = q[1] * Art.CELL * float(q[3])
		var r: float = 2.7 * float(q[2])
		_drop(head, way, r + 1.4, Color(Art.INK, 0.8))
		_drop(head, way, r, WATER)


## One board, seen a little from above as all of the floor is: its top in the light, its front edge dark. The end towards him comes up first; for as long as
## it is up there is a hole.
func _board(b: Array) -> void:
	var u: float = float(b[2]) / SPRINGS
	var way: float = b[3]
	var w: float = float(b[5]) * Art.CELL
	var at: Vector2 = (b[0] - pos) * Art.CELL
	var on := Vector2.from_angle(b[1])
	over.draw_colored_polygon(PackedVector2Array([at - on * w + Vector2(3, -8), at + on * w + Vector2(3, -8), at + on * w + Vector2(-3, 7), at - on * w + Vector2(-3, 7)]), WOOD[2])
	var tilt: float = float(b[1]) + way * (0.62 * sin(PI * minf(u * 1.35, 1.0)) - 0.30 * sin(PI * clampf(u * 2.2 - 1.2, 0.0, 1.0)))
	var x := Vector2.from_angle(tilt)
	var up := x.orthogonal()
	var mid := at + Vector2(signf(way) * 6.0 * u, -4.0 * u * (1.0 - u) * float(b[4]) * Art.CELL)
	var back := up * 8.0 + x * 3.0
	var a := mid - x * w
	var c := mid + x * w
	var top := PackedVector2Array([a - back * 0.3, c - back * 0.3, c + back, a + back])
	var edge := PackedVector2Array([a - back * 0.3, c - back * 0.3, c - back * 0.3 - up * 8.0, a - back * 0.3 - up * 8.0])
	over.draw_colored_polygon(edge, WOOD[1])
	over.draw_colored_polygon(top, WOOD[0])
	edge.append(edge[0])
	top.append(top[0])
	over.draw_polyline(edge, Art.INK, 2.2, true)
	over.draw_polyline(top, Art.INK, 2.2, true)


func _drop(head: Vector2, way: Vector2, r: float, col: Color) -> void:
	var d := way.normalized()
	var n := Vector2(-d.y, d.x)
	over.draw_colored_polygon(PackedVector2Array([head - way - d * r, head - way * 0.3 - n * r * 0.7, head - n * r, head + (d - n) * r * 0.7, head + d * r, head + (d + n) * r * 0.7, head + n * r, head - way * 0.3 + n * r * 0.7]), col)


# ------------------------------------------------------------------ one half of the wave
## The wave of the Press Walker with an end of its own: it is short, sinks before it stops, and the boards jump behind it.
class Half extends Shot:
	var far := 6.4

	func _wave() -> void:
		var gone := absf(pos.x + vel.x - from.x)
		var mine: Porter = by as Porter if is_instance_valid(by) and by.alive() else null
		if gone > far:
			game.fx.splash(pos, 0.9, signf(vel.x) * 0.5)
			queue_free()
			return
		var n: int = game.fx.bits.size()
		super()
		if not mine:
			return
		mine._of_wood(n)
		if is_queued_for_deletion():
			return
		if t % 2 == 1:
			mine.loosens(pos - Vector2(signf(vel.x) * 0.25, 0), signf(vel.x), lerpf(0.55, 0.25, gone / far))
		var up := lerpf(0.85, 0.5, gone / far)
		mine.drops.append([pos + Vector2(signf(vel.x) * 0.4, -up), Vector2(signf(vel.x) * game.rng.randf_range(0.06, 0.24), -game.rng.randf_range(0.02, 0.10)), game.rng.randf_range(0.7, 1.2), 1.6])
		game.marks.runs(mine, pos, (far - gone + 0.35) * signf(vel.x), true, 0)

	## A breaker, no taller than her knee: a long back, a lip that hangs over with three fingers of foam, and the hollow under it in the colour of danger.
	func _draw() -> void:
		var way := signf(vel.x)
		var gone := absf(pos.x - from.x)
		var k := minf((t + 1) / 3.0, 1.0) * lerpf(1.0, 0.40, smoothstep(far - 1.4, far, gone)) * 0.92
		var a := [0.0, 0.05, -0.04][int(t / 2.0) % 3] as float
		var line := PackedVector2Array([Vector2(-1.35, 0.03)])
		for q: Array in [[-0.70, -0.02, -0.36, -0.40 + a], [-0.14, -0.84, 0.16, -0.98 + a], [0.44, -1.10, 0.64, -0.86], [0.42, -0.94, 0.35, -0.74], [0.50, -0.72, 0.60 + a, -0.60], [0.38, -0.66, 0.29, -0.48], [0.42, -0.44, 0.52 - a, -0.32], [0.34, -0.36, 0.34, -0.20], [0.42, -0.06, 0.60, 0.03]]:
			Fx._curve(line, line[-1], Vector2(q[0], q[1]), Vector2(q[2], q[3]))
		var hollow := PackedVector2Array([Vector2(-0.42, 0.03)])
		Fx._curve(hollow, hollow[0], Vector2(0.06, -0.10), Vector2(0.10, -0.52))
		Fx._curve(hollow, hollow[-1], Vector2(0.14, -0.80), Vector2(0.35, -0.74))
		hollow.append_array(line.slice(25))
		for shape: PackedVector2Array in [line, hollow]:
			for i in shape.size():
				shape[i] = Vector2(shape[i].x * way, shape[i].y * k) * C
		for tone: Array in [[line, Fx.FOAM], [hollow, Fx.ROSE]]:
			var idx := Geometry2D.triangulate_polygon(tone[0])
			if not idx.is_empty():
				RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, tone[0], PackedColorArray([tone[1]]))
		draw_polyline(line, Art.INK, 2.4, true)
