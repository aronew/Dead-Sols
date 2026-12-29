extends Drink
## No Spill. She rolls in the middle of a swing, and the swing goes on after the roll.
##
## The roll takes the place of the wind-up. Its first ticks are as long and as safe as they always are, then she comes up with the sword behind her, and the blow
## lands three ticks later, when nothing protects her any more. It is the same swing: whoever has had the first blow of it already does not get that one again, and
## the round goes on after it. If there is nobody left to go for ahead of her, she turns to whom she has rolled past. A swing whose blows have all landed is over.
## What has no blow of its own, or is only half a move without its beginning (the leap, the wheel, the hook, the saw, the click), begins again.

const READY := 15                ## the tick of the roll in which she takes it up again: no blow comes out of a roll sooner,
const BEFORE := 3                ## and so many ticks before it lands
const TUCKS := 1.6               ## Her roll is drawn so much faster, so that she is up again by then
const TURNS := 4.0               ## Nobody further away than that makes her turn round for a move that reaches nobody by itself,
const STEPS := 0.6               ## and for all others nobody who is so much out of reach
const LATE := 6                  ## What belonged to so many last ticks of the wind-up is still heard, all of it at once

var sword: Arm = null            ## what she was swinging when she rolled. null: nothing goes on after this roll
var swing := ""                  ## which swing it was ("slam": she was coming down with it),
var at := 0                      ## how far it was,
var hits: Array = []             ## who has had which blow of it,
var combo := 0                   ## and what else belongs to it
var rises := false
var full := false
var high := 0.0
var going := ""                  ## the swing that goes on right now


func keeps(yes: bool) -> bool:
	return yes or sword != null


func swings(_n: String) -> void:
	going = ""


func dropped() -> void:
	sword = null
	going = ""


func roll_over() -> void:
	sword = null


## Is there anything left of what she is doing?
func will_roll() -> void:
	sword = null
	var a := hero.arm
	if a.is_gun:
		return
	match hero.state:
		Hero.S.ATTACK:
			if _left(a.swings[hero.swing], hero.st, a).is_empty():
				return
			swing = hero.swing
		Hero.S.SLAM:
			swing = "slam"
		_:
			return
	sword = a
	at = hero.st
	hits = hero.swing_hits.duplicate()
	combo = hero.combo
	rises = hero.lifts
	full = hero.slam_full
	high = hero.slam_from


## Which blows of a swing have not landed at this tick. A move without one has one all the same, for as long as it does something.
func _left(s: Dictionary, t: int, a: Arm) -> Array:
	var all := a.blows(s)
	var out: Array = []
	for i in all.size():
		if all[i].hit >= t:
			out.append(i)
	if out.is_empty() and t <= s.get("last", 0):
		out.append(0)
	elif s.hit > 900 and t > s.get("last", 900):
		out.clear()
	return out


func rolling() -> bool:
	if sword == null:
		return false
	if hero.arm != sword:                                       # she has begun to shoot
		sword = null
	elif hero.st < READY:
		hero.sprite.seek(int(hero.st * TUCKS))
	elif _wants_else():
		sword = null
	else:
		return _goes_on()
	return false


## What was pressed in the roll wins: a shot, a drink, the way straight down or the cut straight through. A plain strike does not have to: here it is.
func _wants_else() -> bool:
	if (hero.shoot_buf > 0 and hero.gun) or (hero.heal_buf > Hero.HEAL_BUFFER - READY and hero.flasks > 0):
		return true
	return hero.attack_buf > 0 and (hero.prey() != null or (not hero.grounded and hero.pad.y > 0.5 and hero.floor_gap() > 1.2))


func _goes_on() -> bool:
	var a := sword
	var n := swing
	var from := at
	var kept := hits
	var beat := combo
	var up := rises
	if n == "slam" or (n == "atk3" and a.name == "giant" and from >= 5):       # she was in the air with it
		if not hero.grounded and (full or n != "slam"):
			hero.dodge_wait = Hero.DODGE_WAIT
			lights()
			hero.fall_with_it()
		elif not hero.grounded and hero.floor_gap() > 1.2:
			hero.dodge_wait = Hero.DODGE_WAIT
			hero.vel = Vector2(hero.vel.x * 0.3, -0.10)
			hero._begin_slam(false)
			hero.slam_from = minf(high, hero.slam_from)
		elif n == "slam" and not full:                             # she is down, and has nothing to come down with
			sword = null
			return false
		else:
			n = "atk3"
		if hero.state != Hero.S.DODGE:
			_begins("slam")
			return true
		from = 0
		kept = []
	hero.dodge_wait = Hero.DODGE_WAIT
	if (n in a.air) == hero.grounded:                           # from the floor into the air, or down again: there it is another swing
		kept = []
		from = 0
		beat = 0
		n = a.chain[0] if hero.grounded else a.air[hero.air_swings % a.air.size()]
		if not hero.grounded:
			if hero.air_swings < 3:
				hero.vel.y *= 0.25
			hero.air_swings += 1
	var s: Dictionary = a.swings[n]
	var again: int = s.get("again", 0 if s.hit > 900 else -1)
	if s.hit > 900:
		beat = maxi(a.chain.find(n), 0)
		hero.combo = beat
		n = a.choose(n == "rush")                               # the click asks once more whether anybody is marked
	var next := _whom(a.blows(s), [0] if again >= 0 else _left(s, from, a))
	hero.dir = next[0]
	lights()
	hero._swing(n)
	hero.combo = beat
	hero.lifts = up
	for i in kept.size():
		hero.swing_hits[i] = kept[i]
	if again < 0:
		again = maxi(int(a.blows(s)[next[1]].hit) - BEFORE, 0)
	if again > 0:
		_far_on(a, s, again)
	_begins(n)
	return true


## Which way she looks now, and with which blow it goes on: with the first of those that are left. If that one goes where nobody is and a later one does not, with that one.
func _whom(all: Array, left: Array) -> Array:
	var way := hero.dir
	var far := 0.0
	for i: int in left:
		far = maxf(far, (all[i].get("reach", all[0].reach) as Rect2).end.x)
	far = far + STEPS if far > 0.0 else TURNS
	var ahead: float = game.gap_ahead(hero.pos, way)
	if hero.pad.x == way and ahead < far:                       # she is asked to look there, and there is somebody
		pass
	elif hero.pad.x == -way or game.gap_ahead(hero.pos, -way) < minf(ahead, far):
		way = -way
	for w: float in [way, -way]:
		if w != way and hero.pad.x == way:                      # she is asked to look there
			continue
		for i: int in left:
			var r: Rect2 = all[i].get("reach", all[0].reach)
			if w < 0.0:
				r.position.x = -r.position.x - r.size.x
			r.position += hero.pos
			r = r.grow_individual(STEPS if w < 0.0 else 0.0, 0.0, STEPS if w > 0.0 else 0.0, 0.0)
			if game.mobs.any(func(m: Mob) -> bool: return m.alive() and r.intersects(m.box())):
				return [w, i]
	return [way, left[0]]


## The swing stands at this tick as if she had come here with it.
func _far_on(a: Arm, s: Dictionary, t: int) -> void:
	hero.st = t
	hero.sprite.seek(t)
	for q: Fx.Sweep in game.fx.sweeps:
		if q.owner == hero and q.t == 0 and q.sprite.clip == q.clip:
			q.from = maxf(q.from, t)
			while q.spots.size() <= t:
				q.spots.append(hero.pos)
	for e: Array in s.get("does", []):
		if e[0] < t and e[0] > t - LATE:
			a._do(e)
	a.swinging(s)


func _begins(n: String) -> void:
	going = n
	sword = null
	Sfx.play("nospill", -9.0)
	game.drinks.did(id)


func before() -> void:
	var now := hero.swing if hero.state == Hero.S.ATTACK else ("slam" if hero.state in [Hero.S.SLAM, Hero.S.SLAM_LAND] else "")
	if going != "" and now != going:
		going = ""
	if going != "":
		lights()
