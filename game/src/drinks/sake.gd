extends Drink
## Hot Sake. After a hit she runs and cuts faster, until the pale part of her life is gone.
##
## The pale part is what she can still win back by striking (Hero.rally). As long as there is any of it, her legs are as fast as after two kills, and she waits
## only half as long after a blow. The blows themselves stay as they are, and so do their drawings: what gets shorter is what comes after them. While she keeps
## hitting, the pale part does not fade.

const SOON := 3                  ## The next blow never comes sooner than so many ticks after the last one of a swing,
const LEAPS := 2                 ## but the twin blades, which hardly wait at all, are so many ticks further in each of them when it begins
const BREATH := 26               ## ticks between two wisps of breath
const HEAD := Vector2(0.17, -0.02)      ## where her mouth is, from the middle of her head

var was := false


func hot() -> bool:
	return hero.hp < hero.rally and hero.state != Hero.S.DEAD


func pace(much: float) -> float:
	return 1.0 if hot() else much


## Her blade glows too, so that one sees it when she stands and strikes.
func before() -> void:
	if hot() and not hero.arm.is_gun:
		lights()


func opens(n: String, _out_of_dodge: bool) -> String:
	before()
	return n


## Half of the wait, rounded up. A swing says by itself what must not be cut off (last).
func waits(t: int, s: Dictionary) -> int:
	if not hot():
		return t
	var last: int = s.get("last", 0)
	var from: int = s.get("hit", 0)
	if from > 900:
		from = last if last > 0 else from
	else:
		last = maxi(last, from)
	for b: Dictionary in s.get("also", []):
		last = maxi(last, b.hit)
	return t if t <= from else mini(maxi(from + ceili((t - from) * 0.5), last + SOON), t)


## A shot, or a bite of the saw.
func every(n: int) -> int:
	return maxi(n - 1, 1) if hot() else n


func swings(n: String) -> void:
	if not hot() or hero.sword.name != "twin" or hero.state != Hero.S.ATTACK:
		return
	for t in LEAPS:
		hero.st = t + 1
		hero.arm.swinging(hero.arm.swings[n])
	hero.sprite.seek(LEAPS)


func hit(_m: Mob, _power: float, _by: Arm) -> void:
	_holds()


func opened(_m: Mob, _power: float, _by: Arm) -> void:
	_holds()


func _holds() -> void:
	if hot():
		hero.rally_wait = Hero.RALLY_WAIT


func tick() -> void:
	var now := hot()
	if now and not was:
		game.drinks.did(id)
		Sfx.play("sake", -8.0)
	was = now
	if not now or hero.rally_wait == 0:                          # what the lamps show ends in the same tick as what it does
		hero.hp_shown = maxf(hero.rally, hero.hp)
	if not now:
		return
	if game.ticks % 6 == 3 and absf(hero.pos.x - hero.last.x) > 0.06:
		game.fx.ghost(hero.sprite, hero.last, Color(colour, 0.9), 9)
	if game.ticks % BREATH == 0 and hero.state != Hero.S.HURT:
		var mouth := hero.pos + hero.sprite.anchor("head", Vector2(0.1, -1.5)) + HEAD * Vector2(hero.dir, 1.0)
		game.fx.puff(mouth, 0.055, Vector2(hero.dir * 0.012, -0.016), 30)
