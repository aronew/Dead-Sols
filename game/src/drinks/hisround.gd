extends Drink
## His Round. She rolls away from a blow at the last moment, and it goes into his friends, and some of it into himself. It falls where it would have hurt
## her: in the place his blow was meant for, or around her if it is one that comes running along. An arrow only flies on, and hits four times as hard.
## Nobody is hit by a blow that was not there: a picture of light hurts nobody (cantor.gd, after.gd), and so it hurts nobody here.

const FRIENDS := 45.0            ## for each of the others,
const HIMSELF := 25.0            ## and for him. Both grow with his strength, as his blow does
const WIDER := 1.0               ## so many cells further to each side than his blow
const ROUND_HER := Rect2(-2.0, -2.3, 4.0, 2.5)      ## seen from her feet
const HARDER := 4.0              ## an arrow: as one that her blade sends back
const PUSH := 0.13
const FAR := 2.6                 ## if he stands further away than this, a line shows that it goes back to him
const ON := 0.8                  ## so far behind the last of his friends the stroke ends that shows where it has gone

var falls: Array = []            ## in this tick: [whose, how strong he is, where, what it was]
var went := {}                   ## whose has gone round already in this roll, each once: a blow that lasts comes in several ticks, and what runs out of it along the floor is still the same


func dropped() -> void:
	falls.clear()
	went.clear()


func over() -> void:
	dropped()


func rolled() -> void:
	went.clear()


func slipped(by: Mob, area: Rect2, what: Shot, _first: bool) -> void:
	var one: Variant = by if by and not (what and what.kind == "arrow") else what
	if went.has(one):
		return
	went[one] = true
	if what and what.kind == "arrow":
		_flies_on(what)
	else:
		falls.append([by, by.power if by else 1.0, area if area.has_area() else Rect2(ROUND_HER.position + hero.pos, ROUND_HER.size), area.has_area()])


## It is his no more.
func _flies_on(arrow: Shot) -> void:
	arrow.foe = false
	arrow.t = 0
	arrow.damage *= HARDER
	arrow.tone = colour
	if is_instance_valid(arrow.by):
		arrow.struck[arrow.by] = true
	game.fx.ring(arrow.pos, 0.42, Fx.FOAM, 1.6, 9)
	Sfx.play("cheers", -8.0, 1.12)
	game.drinks.did(id)


## His step is over, and so is everybody else's.
func world() -> void:
	for f: Array in falls:
		_falls(f[0] if is_instance_valid(f[0]) else null, f[1], f[2], f[3])
	falls.clear()


func _falls(by: Mob, strong: float, area: Rect2, placed: bool) -> void:
	var wide := area.grow_individual(WIDER, 0.0, WIDER, 0.0) if placed else area
	var spare := {}                                         # whom it leaves alone: him, and walls of light, which are his friends' work and not his friends
	for w: Barrier in game.walls:
		spare[w] = true
	var alone := spare.duplicate()
	for m: Mob in game.mobs:
		if m != by:
			alone[m] = true
		if m == by or not _in_it(by, m, wide):
			spare[m] = true
	var way := 0.0
	if by and absf(area.get_center().x - by.pos.x) > 0.5:      # one that comes down all round him throws everybody away from there
		way = by.dir
	game.fx.lit = {fill = Fx.FOAM, tone = colour}
	var none := spare.size()
	var n: int = game.drinks.strike(wide.expand(by.pos) if by is Orb else wide, FRIENDS * strong, way, PUSH, spare)
	var friends := spare.keys().slice(none)
	if by and by.alive():
		if by.middle().distance_to(area.get_center()) > FAR + area.size.x * 0.5:
			if by is Orb:
				game.fx.flash_step((by as Orb).foot, (by as Orb).mouth, false, colour, true)
			else:
				game.fx.flash_step(area.get_center(), by.middle(), false, colour, true)
		n += game.drinks.strike(by.box(), HIMSELF * strong, by.dir, PUSH * 0.4, alone)
	if n > 0:
		_shows(by, area.get_center().x, friends if not by is Orb else [], way)
		game.drinks.did(id)
	game.fx.lit = {}


## A beam is where one sees it, and nowhere else.
func _in_it(by: Mob, m: Mob, wide: Rect2) -> bool:
	if by is Orb:
		return game._crosses(m.box().grow(Orb.THICK * 0.5 + 0.3), (by as Orb).mouth, (by as Orb).foot)
	return wide.intersects(m.box())


## Red is what is meant for her. What he has drawn into the air is not any more: it takes the colours of the drink, and one stroke runs on from there through
## every friend whom it hits. x: where the blow has come down.
func _shows(by: Mob, x: float, friends: Array, way: float) -> void:
	if by:
		_turns(by)
	if friends:
		var a := x
		var b := x
		for m: Mob in friends:
			a = minf(a, m.pos.x - ON)
			b = maxf(b, m.pos.x + ON)
		var y := hero.pos.y - 0.95
		if x - a > b - x or (x - a == b - x and way < 0.0):
			game.fx.flash_step(Vector2(b, y), Vector2(a, y), false, colour, true)
		else:
			game.fx.flash_step(Vector2(a, y), Vector2(b, y), false, colour, true)
	game.kick(Vector2(way * 0.06, 0.03))
	Sfx.play("cheers", -6.0)


func _turns(by: Mob) -> void:
	for s in game.fx.sweeps:
		if s.owner == by:
			s.fill = Fx.FOAM
			s.tone = colour
	for b in game.fx.bits:
		if b.kind == "ghost" and b.col == Fx.RED and by.sprite.clips.values().any(func(c: Art.Clip) -> bool: return b.frame in c.frames):
			b.col = colour
		elif b.kind == "flash" and b.tone == Fx.RED and minf(b.pts[0].distance_to(by.middle()), b.pts[1].distance_to(by.middle())) < 3.0:
			b.col = Fx.FOAM
			b.tone = colour
