extends Drink
## Extra Hops. Whoever she hits in the air is a step: at once she has one more jump, on top of her second one if she still has that. Never more than one of
## them to spare. The same one gives the next only after a while, and never from higher up than the first time: everybody is a step, and nobody is a ladder. Only
## the jump comes back. What else holds her up in the air (the slow first cuts, the kick of the guns) waits for the floor as always.

const Foam := preload("res://src/drinks/foam.gd")
const AGAIN := 45                ## ticks until the same one gives another jump
const HIGH := 1.0                ## and she must not be higher than this over the spot where he gave her the first one, in cells
const HIGHER := 1.0595           ## every hop in a row sounds half a tone higher than the last one,
const MOST := 7                  ## up to here

var ticks := 0
var from := {}                   ## who has given her one since she left the floor: [when it was, how high she was the first time]
var row := 0                     ## how many in a row
var spare := false               ## she has one of these to spare
var foam: Node2D


func drunk() -> void:
	foam = Foam.new()
	foam.hero = hero
	foam.colour = colour
	game.fx.trail.add_child(foam)


func over() -> void:
	foam.queue_free()


func hit(m: Mob, _power: float, _by: Arm) -> void:
	if hero.grounded or (spare and hero.air_jumps > 0):
		return
	var was: Array = from.get(m, [-AGAIN, hero.pos.y])
	if ticks - int(was[0]) < AGAIN or hero.pos.y < float(was[1]) - HIGH:
		return
	from[m] = [ticks, was[1]]
	hero.air_jumps += 1
	spare = true
	row = mini(row + 1, MOST)
	foam.comes()
	var feet := hero.pos + Vector2(0, -0.25)
	game.fx.ring(feet, 0.62, colour, 0.34, 11)
	Sfx.play("hop", -6.0, pow(HIGHER, row - 1))
	game.drinks.did(id)


func jumped(second: bool) -> void:
	if not second or not spare or hero.air_jumps > 0:             # her own one goes first
		return
	game.fx.ring(hero.pos + Vector2(0, -0.1), 1.25, colour, 0.22, 15)
	_used()


func _used() -> void:
	spare = false
	foam.goes()


func tick() -> void:
	ticks += 1
	if spare and hero.air_jumps <= 0:
		_used()
	foam.tick()


func lands() -> void:
	from.clear()
	row = 0
	_used()


func dropped() -> void:
	lands()
