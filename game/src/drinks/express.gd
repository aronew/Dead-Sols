extends Drink
## Express. While a kill makes her fast she runs straight through people, and each of them is cut as she goes by.
##
## Only on her feet and only while she really runs: not in a roll, not in the air, not in a swing. It is one clean cut for each of them and it does not hold her
## up, neither the blow nor somebody who falls by it. Whoever has had it is left alone for a while, so running to and fro in front of one of them wins little. A
## guard stops the cut, but not her.

const POWER := 32.0              ## enough for whoever is wounded, not for somebody fresh
const FAST := 0.12               ## as long as the last kill makes her fast at all (Hero.flow), so as long as one sees the pale pictures behind her: 2.1 seconds after one, 5 after two
const AGAIN := 40                ## ticks until the same one can be cut again
const RUNS := 0.10               ## and so many cells in a tick she has to come along
const NEAR := 0.45               ## He is cut when she is so near his middle. A guard is met in front of him
const WAY := -4.0                ## the way her blade goes, in degrees

var passed := {}                 ## who had it: their number -> ticks until it can be again


func dropped() -> void:
	passed.clear()


func on() -> bool:
	return hero.flow > FAST and hero.state == Hero.S.MOVE and hero.grounded and hero.tumble == 0 and hero.look == 0


func passes(yes: bool) -> bool:
	return yes or (on() and absf(hero.vel.x) > 0.06)


func tick() -> void:
	for n: int in passed.keys():
		passed[n] -= 1
		if passed[n] <= 0:
			passed.erase(n)
	var went := hero.pos.x - hero.last.x
	if not on() or absf(went) < RUNS or signf(went) != hero.dir:
		return
	lights()
	if game.ticks % 6 == 3:                                     # between the pale pictures of her that are always there at this speed
		game.fx.ghost(hero.sprite, hero.last, Color(colour, 0.9), 9)
	for m: Mob in game.mobs.duplicate():
		if m.alive() and not passed.has(m.get_instance_id()) and _meets(m):
			passed[m.get_instance_id()] = AGAIN
			_cuts(m)


func _meets(m: Mob) -> bool:
	if not hero.box().merge(Rect2(hero.last - Vector2(hero.half, hero.tall), hero.box().size)).intersects(m.box()) or game.shut_off(game._heart(), m.middle()):
		return false
	var ahead := (m.pos.x - hero.pos.x) * hero.dir
	return ahead > -NEAR and (ahead < NEAR or (not hero.sword.sure and m.guards(hero.dir, false)))      # and nobody she only runs away from


func _cuts(m: Mob) -> void:
	var others := {}
	for o: Mob in game.mobs:
		if o != m:
			others[o] = true
	var still: int = game.frozen
	var had := m.marks.size()
	var at := m.middle()
	var n: int = game.drinks.strike(hero.box().merge(m.box()), POWER, hero.dir, 0.03, others, WAY, false, hero.sword)
	if m.alive() or game.left_in(game.here) > 0:
		game.frozen = still                                     # nothing holds her up. Only the last one of a room has his moment
	if n == 0:
		return
	if m.alive() and m.marks.size() > had:                       # the long katana: a line as level as she ran
		m.marks[-1] = 0.0
	var y := clampf(hero.pos.y - 1.05, m.pos.y - m.tall * 0.85, m.pos.y - 0.4)
	game.fx.slash(Vector2(at.x - hero.dir * 1.9, y + 0.05), Vector2(at.x + hero.dir * 1.5, y - 0.06), 0.02 * hero.dir, 0.15, 13, 1)
	game.gore.spray(Vector2(at.x + hero.dir * 0.2, y), (Vector2(hero.dir, -0.22)).angle(), 0.20, 9, 0.42, 0.055, m.machine)
	Sfx.play("express", -6.0)
	game.drinks.did(id)
