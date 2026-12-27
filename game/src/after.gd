class_name Afterimage
extends Walker
## Afterimage: a picture of light steps out of him, crosses to her other side and strikes there, where nobody is hurt. He himself sinks down
## meanwhile, and comes in low under it. The lamp is in the chest of the one who is really there, and so are the shadow and the red glint.

const BLOW := 45                ## ticks from the picture leaving him to his own thrust
const SET := 20                 ## only now he settles where he will strike: glint and warning
const HOLDS := 14               ## from here on nothing makes him flinch
const STEADY := 60.0            ## so much in his warning breaks him,
const FIRST := 100.0            ## and the first one of his kind takes this much
const TOUGH := 0.35             ## and only so much of a small shot gets through to him
const LEAD := 4                 ## the leap begins this many ticks before the blade is there
const SLIDE := 1.8
const ARM := 1.9                ## and ends this far in front of her: he does not slide into anybody
const LOW := Rect2(0.3, -1.35, 4.1, 0.95)
const ROLLS := 0.23              ## so far she comes in a tick while she rolls
const NEAR := 3.6               ## from here on he begins
const NEAR_FIRST := 4.8         ## the first one of his kind already here: before she can cut into it
const STAYS := 30               ## so long he stays in the thrust,
const UP := 12                  ## and so long he needs to stand again
const ROOM := 2.5               ## nearer than this he lets himself slide back while the picture goes ahead: nobody has to look for his blade behind her
const BEHIND := 3.2             ## the picture stands so far behind her back,
const BESIDE := 1.4             ## or, where it cannot, so far in front of him
const CROSSED := 12             ## by then it stands there
const AT_ONCE := 3              ## pictures in a room
const CORAL := Color("fa7856")
const CORE := Color("fff3e0")
const RADIUS := 0.056           ## of the lamp in the drawings, in cells

var glow := 0.0                 ## how far the lamp has swollen: 0 as it is drawn, 1 wide open, below 0 it is spent
var to_go := 0.0
var ghost: Ghost
var had := 0.0                  ## what life he had a tick ago
var water := Node2D.new()       ## his lamp in the wet floor. No picture has one


func _init() -> void:
	kind = "after"
	half = 0.38
	tall = 1.95
	hp = 105.0
	hp_max = 105.0
	heavy = 0.9
	breach_at = STEADY
	walk = 0.034
	chase = 0.064
	turn_time = 17
	stride = 0.0568
	warn = BLOW - SET
	quick = BLOW - 1                 # one more for the tick in which the turn is taken
	chips = Color("d9b48c")


func _ready() -> void:
	super()
	had = hp
	over.add_to_group("shines")
	add_child(water)
	water.material = Pen.FLAT
	water.add_to_group("shines")
	water.draw.connect(_draw_water)


func _exit_tree() -> void:
	_lose(0.0)


# ------------------------------------------------------------------ what the others ask him
func winding_up() -> bool:
	return state == "windup" or (state == "thrust" and st < LEAD)


func armoured() -> bool:
	return (state == "windup" and st > HOLDS) or (state == "thrust" and st <= LEAD) or (debut() and state in ["notice", "chase", "windup"])


## Small shots from the door do not end the first one before he has shown what he does: the lamp in his chest is what she has to look for.
func soaks(side: float) -> float:
	return thinned() * TOUGH if debut() else super(side)


## Nor do they push him out of his own reach.
func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	return super(force, side, at, way, 0.0 if debut() and armoured() else push, crit)


## Before he has settled he only says when. After that also where.
func danger() -> Array:
	if state == "windup":
		return [BLOW - st, strike_at if st >= SET else ahead(LOW)]
	if state == "thrust" and st <= LEAD:
		return [LEAD - st, strike_at]
	return super()


# ------------------------------------------------------------------ the attack
func begin() -> bool:
	var gap := absf(hero.pos.x - pos.x)
	if gap > (NEAR_FIRST if debut() else NEAR) or absf(hero.pos.y - pos.y) > 1.2 or _rides(pos) or _rides(hero.pos):
		return false
	breach_at = FIRST if debut() else STEADY                     # the first one she meets gets to show what he does
	wind("windup", "windup", LOW)
	_throws()
	return true


## Nobody strikes on a lift that is moving: the blow would land beside where it was shown.
func _rides(at: Vector2) -> bool:
	return game.lifts.any(func(l: Lift) -> bool: return absf(l.y - l.last) > 0.001 and at.x > l.x0 - 0.2 and at.x < l.x1 + 1.2 and absf(at.y - l.y) < 0.5)


func think() -> void:
	super()
	if hp < had and is_instance_valid(ghost):                    # whatever hurts him, his picture goes at once
		_lose(signf(ghost.pos.x - pos.x))
	had = hp
	var to := 0.0
	if state == "windup":
		to = clampf((st - 6.0) / 12.0, 0.0, 1.0) * (1.0 + 0.12 * sin(st * 0.9))
	elif state == "thrust":
		to = 1.2 if st <= LEAD + 3 else -0.45
	elif state == "stagger":
		to = 0.25 if st % 17 < 2 else -0.45                      # it tries to come back
	elif state == "recover":
		to = -0.45
	glow = lerpf(glow, to, 0.34)
	if state in ["patrol", "chase"] and sprite.clip.name == "walk" and sprite.time % 24 == 3 and grounded and absf(pos.x - last.x) > 0.01 and level.wet(pos):
		Sfx.play("wet", -25.0 - game.muffled(pos), 1.5)
	water.queue_redraw()


func act() -> void:
	match state:
		"windup":
			var gap := (hero.pos.x - pos.x) * dir
			if st > 1 and st < SET - 4 and gap > -0.3 and gap < ROOM and hero.state != Hero.S.DODGE:
				step_x(-dir * clear_run(-dir, minf(0.16 * sin(PI * st / float(SET - 3)), ROOM - gap)))
				if st == 5:
					game.fx.kick_up(pos + Vector2(dir * 0.5, 0), dir, 0.4)
			if st == SET:
				_settles()
			if st > SET and st % 7 == 0 and level.wet(pos):          # his weight goes on to the front foot
				game.fx.kick_up(pos + Vector2(dir * 0.55, 0), -dir, 0.16)
			if st >= BLOW - LEAD:
				_leaps()
		"thrust":
			if to_go > 0.0:                                      # fast off the floor, and at the end just the wet stone under his soles
				var s := minf(maxf(to_go * 0.42, 0.10), to_go)
				to_go -= s
				var gap := (hero.pos.x - pos.x) * dir
				if gap > 0.0 and gap - s < ARM and absf(hero.pos.y - pos.y) < 1.0 and not hero.invulnerable():
					s = maxf(gap - ARM, 0.0)
					to_go = 0.0
				step_x(dir * clear_run(dir, s))
			if st == LEAD:
				_strikes()
			if st == LEAD + 4:
				game.fx.kick_up(pos + Vector2(dir * 0.8, 0), dir, 0.35)
			if st == LEAD + 8:
				Sfx.play("gutter", -17.0 - game.muffled(pos))
			if st >= LEAD + STAYS:
				go("recover", "recover")
		"recover":
			if st >= UP:
				rest()


## Now it is certain where: he looks to where she is, or will be when her roll is over, and nothing about it changes any more.
func _settles() -> void:
	var x := hero.pos.x
	if hero.state == Hero.S.DODGE:                               # whoever rolls from the light comes out on his other side: there he waits for her
		x += hero.dir * ROLLS * maxi(Hero.DODGE_TICKS - hero.st, 0)
	if signf(x - pos.x) == -dir and absf(x - pos.x) > 0.3:
		dir = -dir
		sprite.flip = dir < 0.0                                  # the glint has to be on his blade already
		sprite.squash = Vector2(0.72, 1.06)
		game.fx.kick_up(pos, -dir, 0.6)
	to_go = clear_run(dir, SLIDE)                                # less of a slide, less of a reach
	strike_at = ahead(Rect2(LOW.position, LOW.size - Vector2(SLIDE - to_go, 0.0)))
	signal_blow("tip", 0.9)
	Sfx.play("raise", -12.0, 1.3)


func _leaps() -> void:
	go("thrust", "thrust")
	cooldown = 63
	global_cd = 60
	sprite.squash = Vector2(1.10, 0.92)
	game.fx.kick_up(pos - Vector2(dir * 0.9, 0), -dir, 0.9)
	game.fx.wind(pos + Vector2(-dir * 0.4, -0.75), dir, 4, 0.5, 2.6)
	Sfx.play("lunge", -4.0 - game.muffled(pos))


func _strikes() -> void:
	shows()
	hit(14.0)
	game.fx.wind(pos + Vector2(dir * 1.2, -0.9), dir, 5, 0.5, 2.8)
	game.fx.kick_up(pos + Vector2(dir * 1.3, 0), dir, 0.8)
	game.shudder(pos, 0.05)
	if is_instance_valid(ghost):                                 # it has done what it was there for
		ghost.tear(-dir, -19.0)
		ghost = null


func broken() -> void:
	_lose(signf(pos.x - hero.pos.x))
	super()
	game.fx.sparks(pos + sprite.anchor("lamp", Vector2(0, -1.4)).limit_length(3.0), dir, 8, 0.34, CORAL)
	Sfx.play("gutter", -8.0 - game.muffled(pos))


func die(side: float, at: Vector2, way: float) -> void:
	_lose(side)
	super(side, at, way)


# ------------------------------------------------------------------ his picture
func _throws() -> void:
	_lose(0.0)
	var there: Array = game.pictures.all.filter(func(d: Decoy) -> bool: return d.torn == 0 and d.fading == 0)
	if there.size() >= AT_ONCE or there.any(func(d: Decoy) -> bool: return d.get("whom") == self):      # there are enough of him already
		return
	var at := _place()
	ghost = Ghost.new()
	ghost.by = self
	ghost.goal = at
	ghost.start = pos
	ghost.half = half
	ghost.tall = 2.1
	ghost.shows("after", "high", pos, dir)
	game.pictures.add(ghost)
	game.pictures.lit = 60
	Sfx.play("parted", -9.0 - game.muffled(pos))


## Behind her back. If it cannot stand there it stays on his side of her, in front of him.
func _place() -> Vector2:
	var way := signf(hero.pos.x - pos.x) if hero.pos.x != pos.x else dir
	var x := hero.pos.x + way * BEHIND
	var p := Vector2(x, level.floor_below(x, pos.y - 1.2))
	if absf(p.y - pos.y) < 1.2 and game.pictures.fits(p) and level.sees(pos + Vector2(0, -1.0), p + Vector2(0, -1.0)):
		return p
	return pos + Vector2(way * BESIDE, 0.0)


func _lose(to: float) -> void:
	if is_instance_valid(ghost) and ghost.torn == 0:
		ghost.tear(to)
	ghost = null


# ------------------------------------------------------------------ his light
## The drawings hold the lamp as it is at rest. What it does besides is light, and is drawn here.
func _draw_over() -> void:
	if state == "" or not sprite.clips.has(sprite.clip.name):
		return
	if state == "thrust" and st >= LEAD - 1 and st < LEAD + 9:
		_draw_way(clampf((st - LEAD + 1) / 9.0, 0.0, 1.0))
	var at := sprite.anchor("lamp", Vector2(0, -1.4))
	if at.length() > 9.0:                                   # the drawing without a lamp
		return
	at = at.rotated(sprite.rotation) * Art.CELL
	if glow < 0.0:
		over.draw_circle(at, RADIUS * Art.CELL, Color("7a4238", minf(-glow * 2.0, 0.85)), true, -1.0, true)
		return
	var r := (RADIUS + 0.045 * glow) * Art.CELL
	over.draw_circle(at, r * 2.3, Color(CORAL, 0.12 + 0.12 * glow), true, -1.0, true)
	if glow > 0.05:
		over.draw_circle(at, r * 1.45, Color(CORAL, 0.55 * glow), true, -1.0, true)
	over.draw_circle(at, r * 0.60 + r * 0.25 * glow, CORE, true, -1.0, true)


## The way his blade has come: a long thin wedge that ends exactly where the blade does, and closes up to it.
func _draw_way(u: float) -> void:
	var tip := sprite.anchor("tip", Vector2(2.4 * dir, -0.9)).rotated(sprite.rotation) * Art.CELL
	var from := tip.x - dir * lerpf(3.6, 0.7, u * u) * Art.CELL
	for k: Array in [[0.085, Color(CORAL, 0.75)], [0.034, CORE]]:
		var w: float = k[0] * Art.CELL * (1.0 - u * 0.8)
		over.draw_colored_polygon(PackedVector2Array([Vector2(from, tip.y), Vector2(tip.x - dir * 34.0, tip.y - w), tip, Vector2(tip.x - dir * 34.0, tip.y + w)]), k[1])


## A broken column of short strokes in the wet floor, right under the lamp.
func _draw_water() -> void:
	if state == "" or not grounded or glow < -0.1 or not level.wet(pos):
		return
	var at := sprite.anchor("lamp", Vector2(0, -1.4))
	if at.length() > 9.0:
		return
	var much := clampf(0.40 + 0.60 * glow, 0.0, 1.0)
	var roll := RandomNumberGenerator.new()
	roll.seed = int(game.beat / 7.0) * 13 + get_index()
	var y := 0.05
	var jag := 0.0
	while y < 0.375:
		jag = lerpf(jag, roll.randf_range(-0.07, 0.07), 0.7)
		var w := (0.085 + 0.055 * maxf(glow, 0.0)) * roll.randf_range(0.65, 1.15) * (1.75 if roll.randf() < 0.16 else 1.0)
		if roll.randf() > 0.12:
			water.draw_rect(Rect2((at.x + jag - w) * Art.CELL, y * Art.CELL, w * 2.0 * Art.CELL, 2.1), Color(Color("f08263"), 0.85 * much))
			if roll.randf() > 0.3:
				water.draw_rect(Rect2((at.x + jag * 1.2 - w * 0.42) * Art.CELL, y * Art.CELL, w * 0.84 * Art.CELL, 2.1), Color(Color("ffdcc0"), much))
		y += 2.6 / Art.CELL


# ------------------------------------------------------------------ the light that strikes nobody
class Ghost extends Decoy:
	const CROSS := 10                               ## ticks until it is on her other side
	var by: Afterimage
	var start := Vector2.ZERO
	var goal := Vector2.ZERO
	var been: Array[float] = []                     ## where it was in the last ticks

	func _init() -> void:
		drawn = 0
		frail = false

	func act() -> void:
		if t <= CROSS:                              # out of him and straight through her: nothing of it is there to be met
			been.append(pos.x)
			var u := t / float(CROSS)
			pos.x = lerpf(start.x, goal.x, u * u * (3.0 - 2.0 * u))
			pos.y = lerpf(start.y, goal.y, u)
			jumps = 3
			if t == CROSS:
				pos = goal
				dir = signf(game.hero.pos.x - pos.x) if game.hero.pos.x != pos.x else -dir
			return
		frail = true
		if not been.is_empty():
			been.pop_front()
		var near := game.mobs.any(func(m: Mob) -> bool: return m != by and m.alive() and m.winding_up() and absf(m.pos.x - pos.x) < 1.2 + m.half and absf(m.pos.y - pos.y) < 2.5) as bool
		dim = lerpf(dim, 0.33 if near else 1.0, 0.2)         # nothing that hurts ever hides behind it
		if sprite.finished():
			fold()

	func _draw() -> void:
		if torn == 0:
			var f := sprite.frame()
			for i in range(maxi(been.size() - 5, 0), been.size(), 1):
				var off := (been[i] - pos.x) * C
				if absf(off) < 12.0:
					continue
				draw_set_transform(Vector2(off, 0), 0.0, Vector2(-1.0 if sprite.flip else 1.0, 1.0))
				var y := f.dst.position.y + 4.0 * (i % 3)
				while y < f.dst.end.y - 6.0:              # only every other strip of what it was there
					_strip(f, y, 6.0, 0.0, 0.10 + 0.07 * (i - been.size() + 5))
					y += 15.0
		super()
		if torn == 0 and t >= 15 and t < 25:                       # its blow, for nothing: a sickle of the same light
			_sickle(smoothstep(15.0, 18.0, t), smoothstep(17.0, 25.0, t))

	func _sickle(head: float, tail: float) -> void:
		var m := -1.0 if sprite.flip else 1.0
		var outer := PackedVector2Array()
		var inner := PackedVector2Array()
		for i in 15:
			var u := lerpf(tail, head, i / 14.0)
			var a := deg_to_rad(lerpf(-118.0, 38.0, u))
			var w := sin(PI * pow(i / 14.0, 1.6)) * 0.34 * (1.0 - tail * 0.5)
			var p := Vector2(cos(a) * m, sin(a) * 1.06)
			outer.append((Vector2(0.25 * m, -1.15) + p * 1.72) * C)
			inner.append((Vector2(0.25 * m, -1.15) + p * (1.72 - w)) * C)
		inner.reverse()
		draw_set_transform(Vector2.ZERO)
		for i in 14:
			var quad := PackedVector2Array([outer[i], outer[i + 1], inner[13 - i], inner[14 - i]])
			if absf((quad[1] - quad[0]).cross(quad[3] - quad[0])) > 1.0 and absf((quad[2] - quad[1]).cross(quad[3] - quad[2])) > 1.0:
				draw_colored_polygon(quad, Color(1, 1, 1, 0.55 + 0.45 * i / 14.0))
