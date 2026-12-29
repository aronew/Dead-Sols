extends Drink
## Upside Down. The same glass, other end: her jump does what her roll did, with the same numbers, and her roll does not protect her any more. A blow that would
## have met her in the first ticks of a jump slows time and opens him for the cut straight through, also when it goes by under her feet.
##
## One press protects her once, from the floor or in the air, and then it takes as long as after a roll until the next one does. So a second jump never makes it longer.

const Veil := preload("res://src/drinks/veil.gd")

var t := -1                      ## ticks since the jump that protects her. -1: none does
var wait := 0                    ## so many until a jump protects again
var from := 0.0                  ## how high her feet were when she jumped
var veil: Veil


func drunk() -> void:
	veil = Veil.new()
	veil.hero = hero
	veil.colour = colour
	game.fx.trail.add_child(veil)


func over() -> void:
	if veil:
		veil.queue_free()
		veil = null


func before() -> void:
	wait = maxi(wait - 1, 0)
	if t >= 0:
		t += 1
		if t >= Hero.DODGE_TICKS:
			_ends()


func jumped(_second: bool) -> void:
	if t >= 0 or wait > 0:
		return
	t = 0
	from = hero.pos.y
	hero.attack_buf = 0                                           # what was pressed before the jump would come out in the next tick, and that ends it
	hero.shoot_buf = 0
	Sfx.play("featherlight", -10.0)


func _ends() -> void:
	if t >= 0:
		t = -1
		wait = Hero.DODGE_WAIT


func swings(_n: String) -> void:
	_ends()


func shoots(_gun: Arm) -> void:
	_ends()


func hurt(_power: float, _from: float) -> void:
	_ends()


func dropped() -> void:
	t = -1
	wait = 0
	if veil:
		veil.forgets()


func tick() -> void:
	if t >= 0 and hero.state == Hero.S.ATTACK:                     # the laser cannon fills up long before it shoots
		_ends()
	veil.tick(t >= 0)


# ------------------------------------------------------------------ what it turns round
func slips(_t: int) -> int:
	return t


func passes(yes: bool) -> bool:
	return yes or t >= 0


func breaks_off(_yes: bool) -> bool:
	return true


## A jump at the last moment takes her out of his reach at once. So for as long as it is the last moment a blow still finds her where she has jumped from.
func hit_box(r: Rect2) -> Rect2:
	if t < 0 or t > Hero.PERFECT or from <= r.end.y:
		return r
	return r.expand(Vector2(r.position.x, from))


func dives(_yes: bool) -> bool:
	return true


func slipped(_by: Mob, _area: Rect2, _what: Shot, _first: bool) -> void:
	game.drinks.did(id)


func spared() -> void:
	if t >= 0:
		game.drinks.did(id)
