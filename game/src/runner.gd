class_name Runner
extends Walker
## Sweep Runner: two rings with a lamp between them. It keeps its distance, digs its rings in, lays a flat red strip on the floor, and then it
## runs along the whole of it, low, right through where she stood. Jump, and let it go through under her: while it runs, a blow from above
## counts double, and it goes over in full run.
## One can also guard a room (Mob.stands_guard): then it waits at its far end and lets her come. As long as she stands at the door it backs away
## from her, digs in, and whatever she shoots from there glances off its rings. In any case it gets to show its run once before it can fall.

const WARN := 48                ## ticks from digging in to setting off
const FIXED := 14               ## from here on the strip does not move any more, and nothing makes it flinch
const TILT := 26                ## the lamp flares: the glint, the sound, and the second half of the drawings
const FAST := 0.34              ## cells a tick: twice as fast as she runs
const FAR := 12.0               ## and so far at most,
const LEAST := 3.0              ## and never less than this: then it rolls back first
const SHORT := 0.6              ## so far from an edge it lets go
const SKID := 27                ## ticks it slides on afterwards,
const SLIDE := 2.6              ## so far, if there is room
const BLOW := Rect2(-0.6, -0.95, 1.9, 0.95)
const NEAR := 4.6               ## it likes to stand between here
const AWAY := 6.3               ## and here. From further away it does not start: a jump at the glint would be over before it is there
const BREAKS := 45.0
const FALL := 30.0
const FIRST := 130.0            ## so much stops the very first run she sees before it sets off. Later 45 do, or one heavy blow
const FAR_FIRST := 6.5          ## and that one may begin from here: a jump at the glint must still do
const APART := 2.5              ## so far from anybody else its run ends. Two machines in one another are none
const TANGLED := 1.9            ## and nearer than this to somebody it does not begin: it rolls clear first
const LAMP := 0.95              ## the strip begins in front of the lamp
const LIFE := 210.0             ## of one who guards a room: that is her first
const INSIDE := 8.5             ## in its room it runs no further than this towards its door. Away from it it runs until the wall stops it
const DOOR := 1.7               ## less than so far inside the door she has not come in yet
const SAFE := 4.0               ## and from there nothing reaches it that comes from further away than this
const SEEN := 11.4              ## so far from her it digs in then: further away it would stand outside the picture
const PATIENT := 240            ## ticks it lets her stand further off in its room before it comes to her, if she leaves it alone
const SPARED := 0.45            ## so much of its life is left in any case until it has shown its run

var long := 0.0                 ## how far it will run this time
var ran_on := 0.0               ## how far it has slid
var stuck_for := 0              ## ticks it has stood in somebody else
var close_for := 0              ## ticks she has stood too near
var far_for := 0                ## and too far away
var guard := false              ## it guards a room, and the way out of it
var asks := false               ## and has not run at her yet
var returns := false            ## it has run as far as its door and wants back at once, and no small blow holds it up
var water := Node2D.new()       ## what its rings tear up from a wet floor, in front of it
var torn_up := 0.0              ## and how much of it: less than 0 while it slides, then it goes ahead of it


func _init() -> void:
	kind = "runner"
	half = 0.85
	tall = 1.5
	hp = 140.0
	hp_max = 140.0
	heavy = 1.8
	walk = 0.045
	chase = 0.07
	turn_time = 22
	stride = 0.0483                                         # half a turn of the rings: 2.32 cells in 48 ticks
	breach_at = BREAKS
	quick = WARN
	keep = 5.8
	shadow = 1.0


func _ready() -> void:
	super()
	add_child(water)
	water.material = Pen.FLAT
	water.add_to_group("shines")
	water.draw.connect(_draw_water)


# ------------------------------------------------------------------ what the others ask it
func winding_up() -> bool:
	return state == "windup"


func armoured() -> bool:
	return asks or (state == "windup" and st > FIXED) or state in ["charge", "ward"] or ((debut() or returns or at_the_door()) and state in ["notice", "chase", "windup"])


func stands_guard(on: Vector2) -> void:
	super(on)
	hp = LIFE
	hp_max = LIFE
	hp_shown = LIFE
	power = 1.0
	guard = true
	asks = true
	roams = 1.2
	dir = -1.0 if bounds.y == INF else 1.0                  # it looks at the door


func debut() -> bool:
	return asks or super()


## Has she not come into its room yet?
func at_the_door() -> bool:
	return guard and (hero.pos.x < bounds.x + DOOR or hero.pos.x > bounds.y - DOOR)


## Its rings race, and all that comes from the door glances off them.
func wards_off() -> bool:
	return state in ["patrol", "notice", "chase", "ward"] and at_the_door() and absf(hero.pos.x - pos.x) > SAFE


## Where on its rings that is, at this height. It knows now that she is there.
func _rim(y: float) -> Vector2:
	bar = 150
	threat = maxf(threat, 4.0)
	return Vector2(pos.x + signf(hero.pos.x - pos.x) * (half + 0.15), clampf(y, pos.y - tall * 0.95, pos.y - 0.12))


func costs(force: float) -> float:
	return minf(force, maxf(hp - hp_max * SPARED, 0.0)) if asks else force


## The strip, from its tail to where it will let go, and the ticks until its nose is where she stands now.
func danger() -> Array:
	if state != "windup" and state != "charge":
		return super()
	var left := long if state == "windup" else maxf(long - FAST * st, 0.0)
	var gap := maxf((hero.pos.x - pos.x) * dir - BLOW.end.x - hero.half, 0.0)
	return [(WARN - st if state == "windup" else 0) + int(gap / FAST), ahead(Rect2(BLOW.position.x, BLOW.position.y, long_box(left), BLOW.size.y)).grow_side(SIDE_BOTTOM, 0.02)]


func long_box(left: float) -> float:
	return left + BLOW.size.x


# ------------------------------------------------------------------ hunting
func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if signf(d) != dir and gap > 0.3:
		if turn == 0:
			turn_round()
		return
	far_for = far_for + 1 if gap > AWAY else 0
	if at_the_door():                                       # there it cannot run through her: back, and once more from the beginning
		returns = false
		if turn == 0:
			var off := gap - SEEN if st > 45 else -1.0      # until then she may only be passing through it
			want = chase * 1.5 * signf(off) if absf(off) > 0.2 else 0.0
			if st > 45 and (want == 0.0 or (want < 0.0 and (wall != 0 or edge_ahead(-1.0)))):
				go("ward", "brace")
		return
	close_for = close_for + 1 if gap < NEAR - 1.0 else 0
	var by := _beside(pos.x)
	stuck_for = stuck_for + 1 if by and absf(by.pos.x - pos.x) < TANGLED else 0
	if (stuck_for == 0 or stuck_for > 100) and ready_to_strike() and begin():
		return
	if turn > 0:
		return
	if by and _gives_way(by):                               # out of the other one, whichever way is free
		var way := signf(pos.x - by.pos.x) if absf(pos.x - by.pos.x) > 0.05 else -dir
		want = chase * 1.25 * way * dir * (-1.0 if edge_ahead(way * dir) or stuck_for > 60 else 1.0)
	elif gap < NEAR - 1.0:                                  # too near: back, looking at her
		want = -chase
	elif game.company(self) and not game.steps_up(self):
		prowl(gap, keep + APART * game.ahead_of(self))
	elif gap > AWAY:
		want = chase if not asks or hp < hp_max or far_for > PATIENT else 0.0      # one who guards a room lets her come, the first time
	else:
		prowl(gap, clampf(gap, NEAR + 0.4, AWAY - 0.6))


## Is there a run that gets to her, on her own floor?
func begin() -> bool:
	var gap := absf(hero.pos.x - pos.x)
	var first := debut()
	if gap > (FAR_FIRST if first else AWAY) or (not first and gap < NEAR - 1.5 and close_for < 40 and wall == 0 and not edge_ahead(-1.0)):
		return false
	var far := clear_run(dir, minf(maxf(gap * 1.9 + 0.6, 8.0), INSIDE if guard else FAR), SHORT)      # so far that nobody runs out of it who only starts at the glint
	if far < LEAST or gap > far + BLOW.end.x:
		return false
	var all := clear_run(dir, 99.0, SHORT) if guard else 0.0
	if guard and stopped == "wall":                         # away from its door it does not stop before it is through its room
		far = all + 0.4
	else:
		far = _free_end(far, maxf(LEAST, gap + 1.0), 3.0)
	if absf(level.floor_below(hero.pos.x, hero.pos.y - 0.1) - along(hero.pos.x)) > 0.7:
		return false
	close_for = 0
	long = far
	breach_at = INF if asks else (FIRST if first or returns else BREAKS)
	game.birds.scare(pos, 3.0)
	wind("windup", "brace", BLOW)
	return true


## The nearest of the others on this floor to that spot, or nobody.
func _beside(x: float) -> Walker:
	var best: Walker = null
	for m: Mob in game.mobs:
		if m != self and m is Walker and m.alive() and absf(m.pos.y - pos.y) < 1.4 and absf(m.pos.x - x) < APART and (best == null or absf(m.pos.x - x) < absf(best.pos.x - x)):
			best = m
	return best


## Two stand in one another: which of them goes? Never the one who strikes or lies there, and of two who could, the one further from her.
func _gives_way(m: Walker) -> bool:
	if absf(m.pos.x - pos.x) > TANGLED + 0.3:
		return false
	if not m is Runner or m.state != "chase":
		return true
	var mine := absf(pos.x - hero.pos.x)
	var other := absf(m.pos.x - hero.pos.x)
	return mine > other or (mine == other and get_index() < m.get_index())


## The run and the slide after it end where nobody stands: a little further, or else a little shorter. least: but never shorter than this.
func _free_end(far: float, least: float, more: float) -> float:
	if _beside(pos.x + dir * (far + SLIDE)) == null:
		return far
	var most := clear_run(dir, far + more, SHORT)
	for off: float in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, -0.5, -1.0, -1.5, -2.0, -2.5, -3.0]:
		if far + off <= most and far + off >= least and _beside(pos.x + dir * (far + off + SLIDE)) == null:
			return far + off
	return far


## And how far it slides, now that it is there.
func _slide() -> float:
	var most := clear_run(dir, SLIDE + 2.4)
	var best := minf(SLIDE, most)
	if _beside(pos.x + dir * best) == null:
		return best
	for off: float in [0.4, 0.8, 1.2, 1.6, 2.0, 2.4, -0.4, -0.8, -1.2, -1.6, -2.0]:
		if best + off <= most and best + off > 0.3 and _beside(pos.x + dir * (best + off)) == null:
			return best + off
	return best


# ------------------------------------------------------------------ the attack
func think() -> void:
	torn_up = 0.0
	if absf(pos.x - last.x) > 0.05:
		game.birds.scare(pos, 2.0)
	super()
	if not level.wet(pos) or not grounded:
		torn_up = 0.0
	water.queue_redraw()
	if state == "stagger":
		_slides()


func act() -> void:
	match state:
		"windup": _warns()
		"charge": _charges()
		"brake": _brakes()
		"ward": _wards()


## She stands at the door, and it is far enough from her. It lets its rings race, so that she sees it, and waits.
func _wards() -> void:
	if not at_the_door() or hero.state == Hero.S.DEAD:
		cooldown = maxi(cooldown, 8)
		go("chase", "idle")
		return
	if not aware():
		go("patrol", "walk")
		return
	Sfx.hold("racing", -25.0 - game.muffled(pos), 0.75)
	if st > 14:
		torn_up = 0.22
		if st % 6 == 0:
			game.fx.thrown(pos + Vector2(-dir * 0.75, 0), -dir, 0.25)


func _warns() -> void:
	game.marks.runs(self, pos + Vector2(dir * LAMP, 0), dir * (long + BLOW.end.x - LAMP) * smoothstep(0.0, 1.0, st / float(FIXED - 1)), st >= FIXED, WARN - st)
	if st == 6:                                             # down on the floor with all of its weight
		for x: float in [-0.8, 0.8]:
			game.fx.kick_up(pos + Vector2(x, 0), signf(x), 0.8)
		game.shudder(pos, 0.06)
		Sfx.play("bite", -5.0 - game.muffled(pos))
	if st == TILT:
		sprite.play("tilt")
		signal_blow("tip", 1.2)
	if st > 10:                                             # the rings race, and throw out behind what lies under them
		var u := clampf((st - 10.0) / (WARN - 10.0), 0.0, 1.0)
		Sfx.hold("racing", -26.0 + 14.0 * u - game.muffled(pos), 0.55 + 0.85 * u * u)
		if st % (5 if st < TILT else 2) == 0:
			game.fx.thrown(pos + Vector2(-dir * 0.75, 0), -dir, 0.1 + 0.9 * u * u)
		if st > TILT:
			torn_up = 0.25 + 0.55 * u * u
	if st >= WARN:
		_sets_off()


func _sets_off() -> void:
	shows()
	returns = false
	breach = minf(breach, BREAKS * 0.5)
	breach_at = BREAKS
	go("charge", "launch")
	sprite.squash = Vector2(1.14, 0.88)
	game.fx.wind(pos + Vector2(0, -0.1), dir, 7, 1.4, 3.0)
	for x: float in [-1.0, -0.6, 0.5]:
		game.fx.thrown(pos + Vector2(dir * x, 0), -dir, 1.0)
	game.shudder(pos, 0.12)
	game.birds.scare(pos, 5.0)
	Sfx.play("let_go", -3.0 - game.muffled(pos))


func _charges() -> void:
	if sprite.clip.name == "launch" and sprite.finished():
		sprite.play("charge")
	var ticks := ceili(long / FAST)
	if asks:                                                # nothing pushes it off its way, the first time
		bump.x = 0.0
	var end := carried(BLOW, long / ticks, ticks, 14.0, SHORT)     # it lets go exactly where the strip ends
	game.marks.runs(self, pos + Vector2(dir * LAMP, 0), dir * (maxf(long - FAST * st, 0.0) + BLOW.end.x - LAMP), true, 0)
	Sfx.hold("rings", -7.0 - game.muffled(pos), 1.45)
	Sfx.hold("racing", -15.0 - game.muffled(pos), 1.5)
	torn_up = 1.0 + 0.5 * maxf(1.0 - st / 7.0, 0.0)
	if st % 2 == 0:
		game.fx.thrown(pos + Vector2(-dir * 0.8, 0), -dir, 1.0)
	if st % 4 == 1:
		game.birds.scare(pos + Vector2(dir * 2.0, 0), 3.5)
		game.fx.wind(pos + Vector2(-dir * 0.6, -0.1), dir, 2, 1.4, 2.6)
	if asks and (met or end or (pos.x - hero.pos.x) * dir > half):       # it has shown what it does
		asks = false
	if end == "wall":
		_crash()
	elif end:
		returns = strays(pos.x + dir * 99.0)
		cooldown = 0 if returns else 63
		global_cd = 0 if returns else 60
		ran_on = _slide()
		go("brake", "brake")
		Sfx.play("skid", -5.0 - game.muffled(pos))


## Two wings of water, one from each ring.
func _draw_water() -> void:
	if absf(torn_up) < 0.08:
		return
	var way := -dir * signf(torn_up)
	var big := absf(torn_up)
	for foot: String in ["footF", "footN"]:
		var at := sprite.anchor(foot, Vector2.ZERO)
		at.y = level.path(pos, pos.x + at.x, 1.0) - pos.y if level.path(pos, pos.x + at.x, 1.0) < INF else 0.0
		var k := 1.0 if foot == "footN" else 0.78
		game.fx.wing(water, (at + Vector2(0, 0.07 if foot == "footN" else -0.02)) * Art.CELL, way, 1.75 * big * k, (0.80 if torn_up > 0.0 else 0.55) * pow(big, 0.7) * k, st * 0.21 + (40.0 if foot == "footN" else 0.4))


## It meets her: her legs go from under her. But whoever comes down on its back with all of her weight is not swept away in the last moment.
func _lands(damage: float) -> bool:
	if hero.state == Hero.S.SLAM or (hero.state == Hero.S.SLAM_LAND and hero.st <= hero.arm.slam.get("hit", 0) + 1):
		met = false
		return false
	var hurt := super(damage)
	if hurt and hero.state in [Hero.S.HURT, Hero.S.DEAD]:     # off her feet, up and on over it
		hero.bump = Vector2(dir * 0.27, -0.12)
		hero.vel.y = -0.15
		for way: float in [-1.0, 1.0]:
			game.fx.thrown(Vector2(hero.pos.x, pos.y), way, 1.0)
		game.shudder(pos, 0.20)
	return hurt


func _brakes() -> void:
	if st <= SKID:
		var on := func(t: int) -> float: return 1.0 - pow(1.0 - float(t) / SKID, 2.3)
		step_x(dir * ran_on * (on.call(st) - on.call(st - 1)))
		if st % 3 == 1:                                     # the locked rings push the water out before them
			game.fx.thrown(pos + Vector2(dir * 0.9, 0), dir, lerpf(1.0, 0.0, float(st) / SKID))
		torn_up = -pow(1.0 - float(st) / SKID, 0.8) * minf(ran_on / 1.5, 1.0)
	if sprite.finished() and returns:
		go("chase", "idle")
	elif sprite.finished():
		rest(40)


## Into something hard.
func _crash() -> void:
	var at := pos + Vector2(dir * 0.9, -1.25 if guard else -0.5)      # the room it guards ends in a low hole: its rings hit the edge over it
	game.fx.star(at, 1.0)
	game.fx.sparks(at, -dir, 10, 0.42, Fx.HOT)
	game.fx.shards(at, -dir, 5, chips, 0.11)
	game.shudder(pos, 0.16)
	Sfx.play("block", -3.0, 0.75)
	bump.x = -dir * 0.12
	cooldown = 63
	spent = false
	stun_time = 66
	go("stagger", "stagger")


# ------------------------------------------------------------------ being hit
## While it runs every blow counts towards breaking it, and one from above counts double.
func _counts(force: float, from_above: bool) -> void:
	if state == "charge" and alive() and not asks:
		breach += force * (2.0 if from_above else 1.0)


## While it runs a blade that passes close over its rings has met them. She is only above it for a moment.
func box() -> Rect2:
	return super().grow_side(SIDE_TOP, 0.4) if state == "charge" else super()


func _over() -> bool:
	return not hero.grounded and hero.pos.y < pos.y - 0.6


func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	if alive() and not sure and wards_off():
		blocked(force, signf(pos.x - hero.pos.x), _rim(met_at.y if met_at != Vector2.INF else pos.y - 0.8))
		game.drinks.stopped(self)
		return false
	_counts(force, _over() or (from == 0.0 and angle > 1.3))
	if winding_up() and big and not debut():                                # a heavy one is enough
		breach = breach_at
	return super(force, from, kick, angle, crit, big)


func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	_counts(force, _over())
	return super(force, from, at, mess)


func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	if alive() and wards_off():
		dinged(force, side, _rim(at.y))
		game.drinks.stopped(self)
		return false
	_counts(force * (1.0 if past else soaks(side)), _over())
	return super(force, side, at, way, push, crit)


## Small shots glance off its rings from the front, and from both sides while they race.
func soaks(side: float) -> float:
	return thinned() * (1.0 if state in ["stagger", "rise"] or (side * dir > 0.0 and state != "charge") else 0.45)


## Over it goes. Out of a run it slides on, lying on its side.
func broken() -> void:
	var running := state == "charge"
	stun_time = 84
	super()
	if running:                                             # its own speed does it harm: whoever fells it like that can end it with the one cut
		hp = maxf(hp - FALL, 1.0)
		Sfx.play("skid", -9.0 - game.muffled(pos), 1.25)
		bump.x = dir * clampf(clear_run(dir, 3.0), 0.0, 3.0) * (1.0 - BUMP_X)


func _slides() -> void:
	if st < 44:                                             # the rings run down in the air
		Sfx.hold("racing", -13.0 - st * 0.45 - game.muffled(pos), 1.35 - st * 0.02)
	elif st % 17 == 0 and st < stun_time:
		game.fx.sparks(pos + sprite.anchor("hubN" if st % 2 else "hubF", Vector2(0, -0.6)), 1.0 if st % 2 else -1.0, 4, 0.20, Fx.HOT)
	if absf(bump.x) > 0.03 and grounded and st % 3 == 0:
		game.fx.kick_up(pos + Vector2(signf(bump.x) * 0.6, 0), signf(bump.x), 0.3 + absf(bump.x) * 2.0)
	if grounded and edge_ahead(signf(bump.x) * dir):
		bump.x = 0.0


func legs() -> void:
	super()
	if state == "windup":                                   # the drawings coil by themselves
		sway_to = sin(st * 2.3) * 0.004 * clampf((st - TILT) / 14.0, 0.0, 1.0)
	elif state in ["patrol", "chase"] and absf(speed) > 0.012:
		Sfx.hold("rings", -23.0 + 60.0 * absf(speed) - 1.1 * pos.distance_to(hero.pos) - game.muffled(pos), 0.6 + 6.0 * absf(speed))
