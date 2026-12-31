extends Drink
## Rebound. A roll that ends at a wall does not end there: she plants both feet against it and shoots back over their heads. Once for each time in the air, so
## nobody gets up a shaft with it, and she is safe for no longer than the roll would have been. A cut on the way is her lunge out of a roll, wherever she is.

const PUSH := Vector2(0.20, -0.20)       ## how fast she leaves it, back and up
const PLANTED := 3               ## ticks the world holds its breath while her feet are on it
const LETS_GO := 20              ## for so long a stick that is still pushed at the wall from the roll does not count: nobody lets go that fast
const CUTS := 40                 ## and for so long a cut is the lunge
const FEET := 0.80               ## how high up the wall her feet are, in cells
const MANTLED := 6               ## the tick of the mantle in which she crouches on both feet: turned over it is a crouch on the wall
const LIES := 1.16               ## how far she is turned while they are on it,
const STANDS := 11               ## and how many ticks later she is upright again
const DIVES := 0.16              ## the lunge was drawn for the floor. In the air she points down a little with it

var t := -1                      ## ticks since she left the wall. -1: she has not
var used := false                ## in this time in the air
var way := 0.0                   ## the way she flies
var stick := 0.0                 ## where it pointed when she met the wall. 0: it has been let go since
var cuts := 0                    ## so many ticks are left for the lunge
var lunge := false               ## and this swing is it


func meets_wall() -> bool:
	if used or not _is_wall():
		return false
	var left := Hero.DODGE_TICKS - hero.st
	used = true
	t = 0
	way = -hero.wall
	stick = hero.pad.x
	cuts = CUTS
	hero.dir = way
	hero.vel = Vector2(PUSH.x * way, PUSH.y)
	hero.bump = Vector2.ZERO
	hero.leap = Hero.LEAP
	hero.ramp = 1.0
	hero.hold = 0
	hero.dodge_wait = Hero.DODGE_WAIT
	hero.grounded = false
	hero.coyote = 0
	var safe: bool = hero.slips() >= 0                           # Upside Down: then the roll would not have been
	hero._go(Hero.S.MOVE)
	if left > 0 and safe:
		game.drinks.guards(left)
	_shows()
	game.drinks.did(id)
	return true


## There has to be something for both her feet: nobody kicks off a kerb, nor off the air where a map leaves its end open.
func _is_wall() -> bool:
	var cx := floori(hero.pos.x + (hero.half + 0.1) * hero.wall)
	if hero.level.past.y > 0 and cx < hero.level.past.x:
		return false
	return hero.level.solid(cx, floori(hero.pos.y - 0.6)) and hero.level.solid(cx, floori(hero.pos.y - 1.2))


func _shows() -> void:
	var at := hero.pos + Vector2(-way * hero.half, -FEET)
	game.fx.ring(at, 0.30, Fx.FOAM, 3.0, 15)
	game.fx.ring(at, 0.17, colour, 3.0, 11)
	game.fx.cloud(at + Vector2(0, 0.3), way, 0.8, 0.15, 20)
	game.kick(Vector2(-way * 0.10, 0.0))
	game.freeze(PLANTED)
	Sfx.play("springs", -6.0)


func before() -> void:
	if t < 0:
		return
	if stick != 0.0 and hero.pad.x != stick:
		stick = 0.0
	if hero.grounded:
		return
	if _lunges():
		hero.pad.x = hero.dir                                      # as on the floor: once it has begun, it goes where it goes
		_flies()
	elif t < LETS_GO and (stick != 0.0 or hero.pad.x == 0.0):
		hero.pad.x = way


func _lunges() -> bool:
	return lunge and hero.state == Hero.S.ATTACK and hero.swing == "rush"


## What takes her along in the lunge on the floor does it up here too.
func _flies() -> void:
	var a: Dictionary = hero.arm.swings.rush
	var n: int = hero.st + 1
	if a.has("glide") and n >= a.glide[0] and n < a.glide[1]:
		hero.vel.x = hero.dir * lerpf(a.glide[2], a.glide[3], (n - a.glide[0]) / float(a.glide[1] - a.glide[0]))


func opens(n: String, _out_of_dodge: bool) -> String:
	lunge = cuts > 0 and hero.sword.swings.has("rush")
	cuts = 0
	return "rush" if lunge else n


func passes(yes: bool) -> bool:
	return yes or (t >= 0 and game.drinks.guard > 0)


func tick() -> void:
	cuts = maxi(cuts - 1, 0)
	if t < 0:
		return
	var free_ := hero.state == Hero.S.MOVE and not hero.grounded
	if t == 0:                                                     # both feet on the wall, her knees at her chest
		var was := hero._knot()
		hero.sprite.play("mantle", true)
		hero.sprite.seek(MANTLED)
		_takes_along(hero._knot() - was)
		_turned(LIES, 1.0)
		hero.aloft_last = hero.aloft                               # at once
	elif free_ and t <= STANDS:                                    # and off it: long, with one leg still behind her
		var u := float(t) / STANDS
		_turned(LIES * pow(1.0 - u, 1.6), pow(1.0 - u, 2.0) if t > 1 else 1.0)
		if t in [1, 5]:
			game.fx.ghost(hero.sprite, hero.pos + hero.aloft, colour, 13, hero.sprite.tilt)
		if t == 1:
			game.fx.wind(hero.pos + Vector2(-way * 0.2, 0.2), way, 6, 1.5, 2.8)
	elif _lunges():
		var u := clampf(1.0 - (hero.st - 6) / 10.0, 0.0, 1.0)
		_turned(DIVES * minf(hero.st / 3.0, 1.0) * u * float(not hero.grounded), 0.0)
	else:
		_turned(0.0, 0.0)
		lunge = false
		if t > CUTS or hero.grounded:
			t = -1
			return
	t += 1


## She is turned about her feet, with her head to where she flies. much: how near to the wall she is drawn, 1 is on it.
func _turned(by: float, much: float) -> void:
	var was := hero._knot()
	hero.sprite.tilt = by * hero.dir
	hero.aloft_last = hero.aloft
	hero.aloft = Vector2(-way * hero.half * 0.9, -FEET) * much
	if by != 0.0:
		_takes_along(hero._knot() - was)


## Her sash has been hung on her before she was turned.
func _takes_along(by: Vector2) -> void:
	for s in hero.sash.tails:
		for i in s.p.size():
			s.p[i] += by
			s.q[i] += by


func lands() -> void:
	used = false


func dropped() -> void:
	if t >= 0:
		_turned(0.0, 0.0)
		hero.aloft_last = Vector2.ZERO
	t = -1
	used = false
	cuts = 0
	lunge = false
