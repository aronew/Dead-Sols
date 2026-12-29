extends Drink
## Drinks on Me. She comes down with her sword, and everybody near who stands on the same floor slides to her feet: the light ones all the way, heavy
## ones a part of it. It costs them nothing, that is still only for whoever is under the blow itself. They lose their feet, so whoever has only begun
## to wind up has to begin again. Whoever is already in the middle of his blow, and cannot be put off, stays where he is: it falls where he has shown.
## Nobody goes over an edge, through a wall, out of a room he guards, on to a lift or off one.

const FAR := 6.0                 ## cells to each side
const LASTS := 12                ## ticks of the slide,
const AGAIN := 90                ## and so many until the same one can be fetched again
const FEET := 0.35               ## so much air stays between her and the first of them,
const NEXT := 0.62               ## and so far behind him comes the next one on that side, for each cell he is wide
const SHARES := [[1.4, 1.0], [2.4, 0.5], [4.0, 0.25]]      ## how heavy he is less than, and how much of the way he comes. Anybody heavier does not move
const LEANS := 0.23              ## his feet go first
const LEAST := 0.25              ## less than that is no way at all
const BREATH := 24               ## ticks until he has found his balance: her first cuts come before his next blow. It is over long before he can be fetched again
const DAZED := 60                ## ticks before one who keeps his distance hops away again
const FAST := ["stuck", "leap", "drop", "asleep"]      ## in these he is fast to the floor, or on a way of his own


class Slide:
	var m: Mob
	var way := 1.0
	var from := Vector2.ZERO
	var far := 0.0
	var gone := 0.0
	var t := 0


var slides: Array[Slide] = []
var fetched := {}                ## who, and the beat from which on he can be fetched again
var reels := {}                  ## who has come, and since how many ticks he looks for his balance
var calls := false
var skids := Skids.new()


func drunk() -> void:
	skids.tone = colour
	game.fx.trail.add_child(skids)


func over() -> void:
	skids.queue_free()


func dropped() -> void:
	calls = false
	slides.clear()
	fetched.clear()
	reels.clear()
	skids.all.clear()
	skids.queue_redraw()


func slammed(_area: Rect2, _power: float, _crit: bool, _met: int) -> void:
	calls = true


func world() -> void:
	if calls:
		calls = false
		_calls()
	for s in slides:
		_goes(s)
	slides = slides.filter(func(s: Slide) -> bool: return s.t < LASTS)
	for m: Variant in reels.keys():
		if not is_instance_valid(m) or not _reels(m):
			reels.erase(m)
	skids.tick()


# ------------------------------------------------------------------ who comes
func _calls() -> void:
	var them: Array[Mob] = []
	for m: Mob in game.mobs:
		if _hears(m):
			them.append(m)
	them.sort_custom(func(a: Mob, b: Mob) -> bool: return absf(a.pos.x - hero.pos.x) < absf(b.pos.x - hero.pos.x))
	var row := {-1.0: hero.half + FEET, 1.0: hero.half + FEET}
	var n := 0
	for m in them:
		var side := signf(m.pos.x - hero.pos.x) if m.pos.x != hero.pos.x else -hero.dir
		var at: float = row[side] + m.half
		row[side] = at + m.half * NEXT
		var gap := absf(m.pos.x - hero.pos.x) - at
		if gap * _share(m) < LEAST:
			continue
		if not m.grounded:                                  # the blow itself has thrown him up: he comes down here
			m.bump.x = -side * gap * 0.095
			continue
		var s := Slide.new()
		s.m = m
		s.way = -side
		s.from = m.pos
		s.far = gap * _share(m)
		if (m as Walker).clear_run(s.way, s.far) < LEAST:
			continue
		if not m.armoured():
			m.flinch()
		if "hop_wait" in m:
			m.set("hop_wait", maxi(m.get("hop_wait"), DAZED))
		m.threat = maxf(m.threat, 2.0)
		slides.append(s)
		fetched[m] = game.beat + AGAIN
		skids.begins(s)
		game.fx.wind(m.pos + Vector2(s.way * 0.8, 0), s.way, 3, m.tall * 0.8, 1.5)
		game.fx.kick_up(m.pos, -s.way, 0.7)
		n += 1
	if n == 0:
		return
	Sfx.play("hauled", -5.0)
	game.drinks.did(id)


func _share(m: Mob) -> float:
	for q: Array in SHARES:
		if m.heavy < q[0]:
			return q[1]
	return 0.0


func _hears(m: Mob) -> bool:
	if not m.alive() or m.flies or not m is Walker or _share(m) == 0.0 or game.beat < fetched.get(m, 0) or absf(m.pos.x - hero.pos.x) > FAR:
		return false
	if m.armoured() and m.strikes() or game.beat < m.steady or m.held > 0 or m.state in FAST:
		return false
	if not m.grounded and not m.state in ["flinch", "stagger"] or (m is Rackmother and (m as Rackmother)._dug_in()):
		return false
	var heart := hero.pos + Vector2(0, -1.0)
	return _same_floor(m) and hero.level.sees(heart, m.middle()) and not game.shut_off(heart, m.middle())


## Could he walk to her from there, without a step up or down? Somebody in the air: from where he comes down.
func _same_floor(m: Mob) -> bool:
	var level := hero.level
	var p := m.pos if m.grounded else Vector2(m.pos.x, level.floor_below(m.pos.x, m.pos.y - 0.1))
	if absf(p.y - m.pos.y) > 1.6:
		return false
	for l: Lift in game.lifts:
		if l.over(p.x) != l.over(hero.pos.x) and p.y > l.top - 0.1 and p.y < l.foot + 0.1:
			return false
	while absf(hero.pos.x - p.x) > 0.01:
		var x := move_toward(p.x, hero.pos.x, 0.5)
		var y := level.path(p, x, 0.52)
		if y == INF or level.inside(Vector2(x, y - 0.6)):   # an edge, or a step that is too high
			return false
		p = Vector2(x, y)
	return absf(p.y - hero.pos.y) < 0.3


# ------------------------------------------------------------------ and how
## He does not take one step: he is held in the drawing of somebody who has been struck, leans back, and the floor goes by under him.
func _goes(s: Slide) -> void:
	s.t += 1
	var m := s.m
	if not is_instance_valid(m) or not m.alive() or not m.grounded:
		s.t = LASTS
		return
	var u := float(s.t) / LASTS
	var to := s.far * u * (2.0 - u)                         # off at once, and softly to a stop
	var x := m.pos.x
	(m as Walker).step_x(s.way * (m as Walker).clear_run(s.way, to - s.gone))
	s.gone = to
	m.held = 2 if s.t < LASTS else 0
	m.vel = Vector2.ZERO
	m.bump.x = 0.0
	m.fall_from = m.pos.y
	m.sway = lerpf(m.sway, -s.way * LEANS * (1.0 if u < 0.7 else 0.3), 0.4)
	m.sway_v = 0.0
	m.sprite.lean = m.sway
	if s.t == LASTS:
		reels[m] = 0
	if s.t % 3 == 0 and absf(m.pos.x - x) > 0.04:
		game.fx.kick_up(m.pos + Vector2(s.way * m.half * 0.6, 0), s.way, 0.45)


## He has come faster than his feet, and sways for a moment before he can do anything. A blow that throws him ends it. Returns whether he still sways.
func _reels(m: Mob) -> bool:
	reels[m] += 1
	if not m.alive() or m.state != "flinch" or reels[m] > BREATH:
		return false
	m.st = mini(m.st, 6)
	m.sway_v += sin(reels[m] * 0.42) * 0.022 * (1.0 - float(reels[m]) / BREATH)
	return true


## What their soles leave on the floor: two pale lines behind everybody, and they run out after them.
class Skids extends Node2D:
	const STAYS := 15
	var all: Array = []              ## [whose, ticks since they stand]
	var tone := Color.WHITE

	func _init() -> void:
		material = Pen.FLAT
		draw.connect(_draws)

	func begins(s: Slide) -> void:
		all.append([s, 0, PackedVector2Array([s.from])])

	func tick() -> void:
		if all.is_empty():
			return
		for q: Array in all:
			if q[0].t < LASTS and is_instance_valid(q[0].m):
				q[2].append(q[0].m.pos)
			else:
				q[1] += 1
		all = all.filter(func(q: Array) -> bool: return q[1] < STAYS)
		queue_redraw()

	func _draws() -> void:
		for q: Array in all:
			var line: PackedVector2Array = q[2]
			var first := int((line.size() - 1) * pow(float(q[1]) / STAYS, 1.5))
			if line.size() - first < 3:
				continue
			for k in 2:                                      # both feet
				var pts := PackedVector2Array()
				for p in line.slice(first):
					pts.append((p + Vector2(0.24 - 0.48 * k, 0.03 + 0.055 * k)) * Art.CELL)
				if pts[0].distance_to(pts[pts.size() - 1]) < 12.0:
					continue
				Pen.stroke(self, pts, 7.5, Fx.INK, 0.8)
				Pen.stroke(self, pts, 4.6, tone, 0.8)
				Pen.stroke(self, pts, 2.2, Fx.FOAM, 0.8)
