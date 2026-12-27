class_name Duelist
extends Walker
## Glass Duelist: she is about where. She keeps her distance on tiny steps, kneels, and a thin golden line on the floor says how far the point of
## her rapier will come: five cells of lunge, along one straight line, and not a hair further. Over the line, through it, or out at its far end.
## Then the blade sticks in the floor, and she has to tug at it. Now she is made of glass: from behind and from above every blow counts half as much
## again.

const WIND := 40                ## ticks from the first drawing of the kneel to the lunge
const GLINT := 15               ## until here any blow stops her, from here on none does
const LIVE := 8                 ## ticks of the lunge,
const RUN := 4.96               ## and so far it carries her, if there is room
const LEAST := 1.6              ## with less room than this she does not begin
const STUCK := 48               ## the blade is in the floor,
const DEEP := 80                ## or at the foot of a wall: there it sits deeper
const UP := 12
const WAIT := 63                ## and from there to the next one
const DAMAGE := 15.0
const REACH := 1.85             ## how far the point is ahead of her feet
const NEEDLE := Rect2(0.2, -1.25, REACH - 0.2, 0.5)        ## goes with her
const TUGS := [25, 34]          ## in these ticks she pulls
const FRAIL := 1.5              ## what a blow counts from behind or above while she is stuck
const BREAKS := 50.0            ## so much in one warning brings her down,
const FIRST := 86.0             ## and the first one of a run takes nearly all she has
const FROM := 0.62              ## where the golden line begins: at the tip of her front shoe
const NEAR := 3.0               ## closer than this she gives way,
const FAR := 6.0                ## further than this she comes after
const LIKES := 4.9              ## and in between she is here most of the time
const SHUFFLE := 0.0312         ## cells one tick of her fencing steps carries her
const BACKWARDS := 0.05
const KEEPS := 15.0             ## so much life the first one of a run keeps, whatever hits her, until she has shown her lunge
const SHOWS := 150              ## after so many ticks she lunges once even if she cannot reach her: across a gap, at somebody with a gun
const TIRES := 480              ## and after so many nothing keeps her any more
const GREETS := 20              ## ticks of the salute

var long := RUN                 ## how far she will go this time,
var from := Vector2.ZERO        ## and from where
var into_wall := false
var eager := 0                  ## ticks the first one has been after her and not lunged yet
var greeted := false            ## she does it once, and never with the blade already drawn back


func _init() -> void:
	kind = "duelist"
	machine = false
	half = 0.36
	tall = 2.0
	hp = 90.0
	hp_max = 90.0
	breach_at = BREAKS
	walk = 0.030
	chase = 0.080
	turn_time = 17
	stride = 0.0378
	quick = WIND
	keep = 5.4


func _ready() -> void:
	super()
	over.add_to_group("shines")                          # the light on the needle


# ------------------------------------------------------------------ what the others ask her
func winding_up() -> bool:
	return state == "aim"


func armoured() -> bool:
	return (state == "aim" and (st >= GLINT or debut())) or state in ["lunge", "stuck"] or _spared(1.0) <= 0.0


## What a blow may still take from her. Nobody is to kill the first one before he has seen what she does.
func _spared(force: float) -> float:
	return clampf(hp - KEEPS, 0.0, force) if debut() and eager < TIRES and state != "stagger" else force


## The whole lane, and the ticks until the point is where the hero stands.
func danger() -> Array:
	if state == "aim":
		return [WIND - st + _travels(), strike_at]
	return [_travels(), strike_at] if state == "lunge" else super()


func _travels() -> int:
	return int(clampf(((hero.pos.x - pos.x) * dir - REACH - hero.half) / long, 0.0, 1.0) * LIVE)


func _lane() -> Rect2:
	return Rect2(NEEDLE.position, Vector2(NEEDLE.size.x + long, NEEDLE.size.y))


# ------------------------------------------------------------------ hunting
func think() -> void:
	eager += int(greeted and debut())
	if state == "notice" and not greeted:
		_greet()
	super()
	z_index = 1 if state == "lunge" or (state == "stuck" and st < 10) else 0
	_heels()


## Upright, the blade before her face, and down in a bow of the arm. That is all the time she gives.
func _greet() -> void:
	greeted = true
	go("salute", "salute")
	pace = 0.75
	Sfx.play("salute", -9.0 - game.muffled(pos))


## Five cells away, and always the face to the hero.
func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if signf(d) != dir and gap > 0.3:
		if turn == 0:
			turn_round()
	elif turn > 0 or (ready_to_strike() and begin()):
		pass
	elif gap < NEAR or (debut() and eager > SHOWS):         # the first one takes the run-up she needs
		want = -BACKWARDS
	elif gap > FAR:
		want = chase if gap > FAR + 1.0 else walk * 1.4
	elif game.company(self) and not game.steps_up(self):
		prowl(gap)
	else:
		_measures(gap)


## A step to her, a step back, a stop: she tries out the distance.
func _measures(gap: float) -> void:
	steps -= 1
	if steps <= 0:
		if steps_to != 0.0 and game.rng.randf() < 0.75:
			steps_to = 0.0
			steps = game.rng.randi_range(10, 26)
		else:
			steps_to = signf(gap - LIKES + game.rng.randf_range(-0.9, 0.9))
			steps = 16
	want = SHUFFLE * 1.25 * steps_to


## Near the hero she goes the way fencers go; far away she walks. While she aims nothing of her moves.
func legs() -> void:
	super()
	if winding_up():
		sway_to = 0.0
	if state != "chase" or turn > 0:
		return
	var moving := absf(pos.x - last.x)
	if absf(hero.pos.x - pos.x) > FAR + 1.0:
		return
	if moving < 0.006:
		if sprite.clip.name != "step" or sprite.index == 4:      # a step she has begun she ends
			sprite.play("guard")
		else:
			sprite.rate = 1.0
	else:
		sprite.play("step")
		sprite.rate = clampf(moving / SHUFFLE, 0.6, 2.4) * (-1.0 if (pos.x - last.x) * dir < 0.0 else 1.0)


## So far the point can go before a wall or the end of the floor stops it. It always has floor under it, or it could not stick there.
func _room() -> float:
	var eye := pos + Vector2(0, -1.0)
	var wall_ := eye.distance_to(level.first_solid(eye, Vector2(dir, 0.0), 9.0)) - REACH - 0.05
	var floor_ := clear_run(dir, RUN + REACH) - (REACH - half)
	into_wall = wall_ < minf(floor_, RUN)
	return clampf(minf(wall_, floor_), 0.0, RUN)


func begin() -> bool:
	if turn > 0 or hero.state == Hero.S.DEAD:
		return false
	long = _room()
	if long < LEAST:
		return false
	var lane := ahead(_lane())
	lane.size.x -= 0.7                                    # not for somebody who only just stands in it
	if dir < 0.0:
		lane.position.x += 0.7
	if not lane.grow_individual(0.0, 0.5, 0.0, 0.5).intersects(hero.box()) and not (debut() and eager > SHOWS):
		return false
	breach_at = FIRST if debut() else BREAKS
	speed = 0.0                                           # she stands: the line does not move any more
	vel.x = 0.0
	from = pos
	wind("aim", "windup", _lane())
	sprite.squash = Vector2.ONE
	Sfx.play("taut", -9.0 - game.muffled(pos))
	return true


# ------------------------------------------------------------------ the lunge
func act() -> void:
	match state:
		"salute": _salutes()
		"aim": _aims()
		"lunge": _flies()
		"stuck": _tugs()
		"up": _comes_free()


func _salutes() -> void:
	if st == 6:
		var tip := pos + sprite.anchor("tip", Vector2(dir * 0.35, -2.8))
		game.fx.glint(tip, 0.75, Fx.FOAM)
	if st >= GREETS:
		go("chase", "guard")
		if debut() and ready_to_strike():                    # straight down on her knee, if the way is long enough already
			begin()


func _aims() -> void:
	var u := clampf(st / 10.0, 0.0, 1.0)
	var end := REACH + long - FROM
	game.marks.aims(self, from + Vector2(dir * FROM, 0), dir * end, 1.0 - pow(1.0 - u, 3.0), st >= GLINT, (st - GLINT) / 9.0 if st >= GLINT else -1.0, WIND - st)
	if st == 7:                                           # her knee is down
		game.fx.kick_up(pos + Vector2(-dir * 0.25, 0), -dir, 0.35)
		Sfx.play("clack", -17.0 - game.muffled(pos), 0.8)
	if st == GLINT:
		signal_blow("tip")
	if st > GLINT and st < WIND - 2:                       # all of her is behind the point
		sprite.squash = Vector2(1.0 + 0.0016 * (st - GLINT), 1.0 - 0.0012 * (st - GLINT))
	if st >= WIND:
		_lets_go()


func _lets_go() -> void:
	shows()
	go("lunge", "lunge")
	sprite.squash = Vector2(1.20, 0.90)
	sway_v = 0.0
	var foot := pos + Vector2(-dir * 0.7, 0)
	game.fx.kick_up(foot, -dir, 1.25)
	game.fx.cloud(foot, -dir, 1.3, 0.24, 18)
	game.fx.wind(pos + Vector2(dir * 1.2, -0.15), dir, 8, 1.7, 3.6)
	game.shudder(pos, 0.07)
	Sfx.play("needle", -1.0 - game.muffled(pos))


func _flies() -> void:
	game.marks.aims(self, pos + Vector2(dir * FROM, 0), (from.x + dir * (long + REACH)) - (pos.x + dir * FROM), 1.0, true, -1.0, 0)
	if st in [1, 3, 5, 7]:
		game.fx.ghost(sprite, pos, Fx.GOLD if st % 4 == 1 else Fx.FOAM, 7)
	var end := carried(NEEDLE, long / LIVE, LIVE, DAMAGE)
	if st % 3 == 0:
		game.fx.wind(pos + Vector2(dir * 0.8, -0.3), dir, 3, 1.3, 2.8)
	if end:
		into_wall = into_wall or end == "wall"               # one of the Clerk's may have shut in her way meanwhile
		_sticks()


func _sticks() -> void:
	go("stuck", "stuck")
	cooldown = STUCK + UP + WAIT
	sprite.squash = Vector2(1.10, 0.92)
	sway_v += dir * 0.05
	var at := _hole()
	game.fx.star(at + Vector2(0, -0.05), 0.8)
	game.fx.sparks(at, -dir, 9, 0.38, Fx.GOLD)
	game.fx.sparks(at, dir, 4, 0.26, Fx.FOAM)
	game.fx.shards(at, -dir, 4, Color("cfd3cc"), 0.085)
	game.fx.ring(at, 0.55, Fx.FOAM, 0.28, 10)
	game.fx.kick_up(pos + Vector2(dir * 0.7, 0), dir, 0.7)
	game.shudder(pos, 0.14 if into_wall else 0.10)
	Sfx.play("stick", 0.0 - game.muffled(pos), 0.9 if into_wall else 1.0)


## Where the blade is in the floor.
func _hole() -> Vector2:
	return Vector2(pos.x + dir * 1.45, pos.y)


## It meets her: one small hole, and she is thrown along the line.
func _lands(damage: float) -> bool:
	var hurt := super(damage)
	if hurt and hero.state in [Hero.S.HURT, Hero.S.DEAD]:
		hero.dir = -dir
		hero.bump = Vector2(dir * (0.05 if _drop_behind() else 0.30), -0.10)
		hero.vel.y = -0.08
		var at := hero.pos + Vector2(0, -1.09)
		game.fx.star(at, 1.0, true)
		game.fx.slash(at - Vector2(dir * 1.6, 0), at + Vector2(dir * 2.3, 0), 0.0, 0.09, 9)
		game.gore.prick(at + Vector2(dir * 0.2, 0), 0.0 if dir > 0.0 else PI, false)
		game.impact(1)
		game.freeze(9)
	return hurt


## Nobody is thrown off an edge.
func _drop_behind() -> bool:
	var at := hero.pos
	for i in 8:
		var x := at.x + dir * 0.5
		var y := level.path(at, x, 0.52)
		if y == INF:
			return not level.solid(floori(x), floori(at.y - 0.6))
		at = Vector2(x, y)
	return false


## A second in which she is anything but elegant.
func _tugs() -> void:
	var over_ := DEEP if into_wall else STUCK
	if into_wall and st in [STUCK, STUCK + 16]:            # it does not come out: once more, from the first pull
		sprite.play("stuck", true)
		sprite.seek(TUGS[0])
	if st in TUGS or (into_wall and st in [STUCK, STUCK + 9, STUCK + 16, STUCK + 25]):
		game.fx.sparks(_hole(), -dir, 3, 0.20, Fx.GOLD)
		game.fx.puff(_hole(), 0.05, Vector2(-dir * 0.02, -0.02), 16)
		sprite.squash = Vector2(0.96, 1.04)
		Sfx.play("tug", -9.0 - game.muffled(pos), 0.94 + 0.012 * (st - TUGS[0]) / 2.0)
	if st >= over_:
		go("up", "up")


func _comes_free() -> void:
	if st == 1:
		game.fx.sparks(_hole(), -dir, 6, 0.30, Fx.GOLD)
		game.fx.shards(_hole(), -dir, 3, Color("cfd3cc"), 0.07)
		sprite.squash = Vector2(0.92, 1.08)
		Sfx.play("free", -6.0 - game.muffled(pos))
	if st <= 6 and not edge_ahead(-1.0):                    # she did not expect it to give
		vel.x = -dir * 0.045 * (1.0 - st / 7.0)
	if st >= UP:
		rest(WAIT)


## The light the point leaves in the air: a needle five cells long, gone again before one has seen it.
func _draw_over() -> void:
	var k := -1.0
	if state == "lunge":
		k = 0.0
	elif state == "stuck" and st < 7:
		k = st / 7.0
	if k < 0.0:
		return
	var y := -1.09 * Art.CELL
	var head := dir * (REACH + 0.1) * Art.CELL
	var tail := lerpf((from.x - pos.x) * Art.CELL, head, 1.0 - pow(1.0 - k, 2.0))
	if absf(head - tail) < 8.0:
		return
	var w := 5.0 * (1.0 - k)
	var mid := lerpf(tail, head, 0.72)
	for q: Array in [[w + 2.2, Fx.INK], [w, Fx.GOLD], [w * 0.45, Fx.FOAM]]:
		var r: float = q[0] * 0.5
		over.draw_colored_polygon(PackedVector2Array([Vector2(tail, y), Vector2(mid, y - r), Vector2(head, y), Vector2(mid, y + r)]), q[1])


# ------------------------------------------------------------------ being hit
## Behind her, or above her, and she cannot let go of her blade.
func frail() -> bool:
	return state == "stuck" and ((pos.x - hero.pos.x) * dir > 0.0 or hero.pos.y < pos.y - 0.9)


func take(force: float, from_: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	var weak := frail()
	var stuck := state == "stuck"
	var through := super(_spared(force * (FRAIL if weak else 1.0)), from_, 0.0 if stuck else kick, angle, crit or weak, big)
	if through and weak:
		_splinters()
	elif through and stuck:
		sway_v += from_ * 0.03
	return through


func sawn(force: float, from_: float, at: Vector2, mess: float) -> bool:
	return super(_spared(force * (FRAIL if frail() else 1.0)), from_, at, mess)


func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	return super(_spared(force * (FRAIL if frail() else 1.0)), side, at, way, 0.0 if state == "stuck" else push, crit)


## A cut that stays open does not end her either.
func _bleed() -> bool:
	if _spared(1.0) <= 0.0:
		bleed = 0
	return super()


## A blow where she is made of glass sounds like it.
func _splinters() -> void:
	var at := middle()
	game.fx.shards(at, signf(pos.x - hero.pos.x), 5, Fx.PALE, 0.10)
	Sfx.play("splinter", -5.0 - game.muffled(pos))


func broken() -> void:
	into_wall = false
	super()


func die(side: float, at: Vector2, way: float) -> void:
	super(side, at, way)
	game.fx.shards(middle(), side, 8, Fx.PALE, 0.12)
	game.fx.sparks(middle(), side, 8, 0.40, Fx.GOLD)
	Sfx.play("splinter", -4.0, 0.86)


## One hears her coming: heels.
func _heels() -> void:
	var f: int = sprite.index
	if not state in ["patrol", "chase"] or sprite.left != sprite.clip.frames[f].ticks:
		return
	var off: float = maxf(pos.distance_to(hero.pos) - 5.0, 0.0) * 1.5 + game.muffled(pos)
	if off < 18.0 and ((sprite.clip.name == "walk" and f in [0, 6]) or (sprite.clip.name == "step" and f in [2, 6] and absf(pos.x - last.x) > 0.006)):
		Sfx.play("heel", (-17.0 if sprite.clip.name == "walk" else -21.0) - off)
