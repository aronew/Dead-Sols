extends "res://tests/feel.gd"
## The low holes: every way in and out, what happens under the edge, who is in the way, and that it is the only place where she is so low.
##   godot --headless --path game --fixed-fps 60 res://tests/low.tscn                                        all of it but "wild"
##   godot --headless --path game --fixed-fps 60 res://tests/low.tscn -- --part=ins,outs                     only these: ins, late, ends, outs, looks, foes, arms, dies, keys
##   godot --headless --path game --fixed-fps 60 res://tests/low.tscn -- --part=wild --rooms=roofs,tramwash  random keys beside the holes of real rooms, or in rooms without any
##   godot --headless --path game --fixed-fps 60 res://tests/low.tscn -- --part=real --rooms=roofs,tramwash  through the holes of real rooms and back: the picture, the doors, a death behind one
##   ... --kinds=riot,press                                                                                  for foes: only these
##   ... --seed=3 --scenes=200                                                                               for keys and wild
## The room is tests/rooms/low_01.json: a hole open on both sides (30 to 33), one with a small room behind it (60 to 63, its wall at 68), and
## one with a bigger room (100 to 103, its wall at 111). With every tick it is looked at whether she is as she has to be (_minds).

const HOLES := [[30.0, 33.0], [60.0, 63.0], [100.0, 103.0]]
const SWORDS := ["katana", "giant", "twin", "long", "whip", "motor"]
const GUNS := ["smg", "laser", "double"]
const EDGE := 0.341                      ## so far from it she stands when she touches it
var part: PackedStringArray = ["ins", "late", "ends", "outs", "looks", "foes", "arms", "dies", "keys"]
var wrong := {}                          ## what was not as it has to be, and how often
var was := {}
var seed_ := 1
var scenes := 40
var real := false
var said := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		match a.get_slice("=", 0):
			"--part": part = a.get_slice("=", 1).split(",")
			"--seed": seed_ = int(a.get_slice("=", 1))
			"--scenes": scenes = int(a.get_slice("=", 1))
			"--rooms", "--map": real = true
	main = (load("res://main.tscn") as PackedScene).instantiate()
	if not real:
		main.run.fixed = ["../tests/rooms/low_01"]
	main.only = PackedStringArray(["none"])
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	for p in part:
		var from := Time.get_ticks_msec()
		wrong.clear()
		was.clear()
		await call("_" + p)
		for w: String in wrong:
			truth("%s (%d times)" % [w, wrong[w]], false)
		truth("every tick of \"%s\" she was as she has to be (%.1f s)" % [p, (Time.get_ticks_msec() - from) / 1000.0], wrong.is_empty())
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


func step(n := 1) -> void:
	for i in n:
		super(1)
		_minds()


## In no wall, low only in a hole, and in there on her way, whatever happens.
func _minds() -> void:
	var hers: Level = main.hers
	if h.under() and hers.hole_at(h.pos, h.half + 0.01).is_empty():
		_wrong("she is low where no hole is")
	if not h.under() and not hers.hole_at(h.pos, h.half - 0.01).is_empty():
		_wrong("she is in a hole and not low")
	if h.state != Hero.S.MANTLE and not main.train.rides():
		for cy in range(floori(h.pos.y - h.tall + 0.12), floori(h.pos.y - 0.36) + 1):
			for cx in range(floori(h.pos.x - h.half + 0.08), floori(h.pos.x + h.half - 0.08) + 1):
				if hers.solid(cx, cy):
					_wrong("she is in a wall")
	if h.under() and was.get("under", false):
		if h.state != Hero.S.SLIDE:
			_wrong("she does not slide under the edge but is in %s" % Hero.S.keys()[h.state])
		if h.dir != was.dir:
			_wrong("she turns under the edge")
		if main.frozen == 0 and was.frozen == 0 and (h.pos.x - was.x) * h.dir < 0.04:
			_wrong("she stops under the edge")
		if h.hp < was.hp:
			_wrong("somebody hits her under the edge")
	if h.sprite.bent.y > 0.4 or h.sprite.bent.z > 0.4:
		_wrong("she is drawn beside herself")
	was = {under = h.under(), dir = h.dir, x = h.pos.x, hp = h.hp, frozen = main.frozen}


func _wrong(what: String) -> void:
	wrong[what] = wrong.get(what, 0) + 1
	if wrong[what] == 1 and said < 12:
		said += 1
		print("      %s at %.2f, %.2f  %s/%d tall %.2f dir %d  keys %d,%d" % [what, h.pos.x, h.pos.y, Hero.S.keys()[h.state], h.st, h.tall, int(h.dir), int(pad.x), int(pad.y)])


## She stands so far before the edge of this hole, on the side she would go this way from, and looks at it.
func before(k: int, way: float, gap: float, row := 17.0) -> void:
	fresh((HOLES[k][0] - EDGE - gap) if way > 0.0 else (HOLES[k][1] + EDGE + gap), row)
	h.dir = way


## The same, at full speed.
func running(k: int, way: float, gap: float) -> void:
	before(k, way, gap + 4.0)
	pad.x = way
	for i in 60:
		if gone(k, way) >= -gap:
			break
		step()


## How far she is past the first edge: below 0 she has not reached it yet.
func gone(k: int, way: float) -> float:
	return h.pos.x + EDGE - HOLES[k][0] if way > 0.0 else HOLES[k][1] - (h.pos.x - EDGE)


## Has she come out on the other side?
func over(k: int, way: float) -> bool:
	return (h.pos.x > HOLES[k][1] if way > 0.0 else h.pos.x < HOLES[k][0]) and not h.under()


## Goes on until she is out and on her feet. Returns {over, into: ticks until she was under it, long: until she was up again, past: how far behind it she stands}.
func goes(k: int, way: float, most := 150) -> Dictionary:
	var into := -1
	for i in most:
		if h.under() and into < 0:
			into = i
		if into >= 0 and over(k, way) and h.state != Hero.S.SLIDE:
			return {over = true, into = into, long = i, past = (h.pos.x - HOLES[k][1] if way > 0.0 else HOLES[k][0] - h.pos.x)}
		step()
		pad.y = 0.0 if i >= 2 else pad.y
	return {over = false, into = into, long = most, past = 0.0}


## All holes, both ways round: what [a hole, a way] gives, and how far one can run up to it.
func ends() -> Array:
	return [[0, 1.0, 12.0], [0, -1.0, 12.0], [1, 1.0, 12.0], [1, -1.0, 4.2], [2, 1.0, 12.0], [2, -1.0, 7.2]]


# ------------------------------------------------------------------ in
func _ins() -> void:
	print("\n-- in")
	for e: Array in ends():
		await get_tree().process_frame
		var k: int = e[0]
		var way: float = e[1]
		var misses := []
		var slow := 0
		var past := [99.0, 0.0]
		for i in (101 if k == 0 else 21):
			var gap := minf(i * (0.02 if k == 0 else 0.1), 1.99)
			if gap > e[2]:
				break
			if i % 10 == 9:                                 # what was let go of really goes, or it is slow at the end
				await get_tree().process_frame
			for push: float in [0.0, way]:
				before(k, way, gap)
				pad.x = push
				pad.y = 1.0
				var r := goes(k, way)
				if not r.over:
					misses.append("%.2f%s" % [gap, " pushing" if push != 0.0 else ""])
				slow = maxi(slow, r.into)
				if push == 0.0 and r.over:
					past = [minf(past[0], r.past), maxf(past[1], r.past)]
		truth("hole %d %s: standing 0 to 2 cells before it, one press of down (under it after %d ticks at most, up again %.1f to %.1f cells behind it) %s" % [k, "->" if way > 0.0 else "<-", slow, past[0], past[1], misses.slice(0, 6)], misses.is_empty())
		misses = []
		before(k, way, 0.8)
		h.dir = -way
		pad.x = way
		pad.y = 1.0
		truth("   looking the other way, the stick towards it", goes(k, way).over)
		before(k, way, 0.8)
		h.dir = -way
		pad.y = 1.0
		step(30)
		truth("   looking the other way and no stick: she stays where she is", h.state == Hero.S.MOVE and absf(gone(k, way) + 0.8) < 0.01)
		pad.y = 0.0
		if e[2] < 6.0:
			continue
		var hits := []
		var far := 0.0
		var fine := 0.02 if k == 0 else 0.11                # a run goes 0.158 with every tick: so finely every place is met where the step before the edge can end
		for i in 400:                                       # at a run, from everywhere
			var gap := i * fine
			if gap > e[2] - 4.0:
				break
			if i % 10 == 9:
				await get_tree().process_frame
			running(k, way, gap)
			var at := -gone(k, way)
			if at > 7.0:
				break
			pad.y = 1.0
			var r := goes(k, way, 110)
			if r.over:
				far = maxf(far, at)
			else:
				hits.append("%.2f" % at)
		truth("   at a run, from everywhere up to 7 cells before it: right through (the furthest %.1f) %s" % [far, hits.slice(0, 8)], hits.is_empty())
	for late in range(0, 30, 3):                            # she already runs against it
		running(0, 1.0, 0.0)
		step(late)
		pad.y = 1.0
		if not goes(0, 1.0).over:
			truth("pressed %d ticks after she ran against the edge" % late, false)
	truth("pressed when she already pushes against the edge", true)
	for rest: Array in [[0.0, 2.2], [0.0, 2.6]]:            # too far away to stand
		before(0, 1.0, rest[1])
		pad.y = 1.0
		step(40)
		truth("standing %.1f cells before it, down does nothing" % rest[1], h.state == Hero.S.MOVE and absf(gone(0, 1.0) + rest[1]) < 0.01)
		pad.y = 0.0


func _late() -> void:
	print("\n-- in, out of something else")
	await _rolls_in()
	await _lands_in()
	_swings_in()


func _rolls_in() -> void:
	var misses := []
	var n := 0
	for gap: float in [0.3, 1.0, 2.0, 3.0, 4.0]:
		await get_tree().process_frame
		for late in range(1, 24, 2):                        # down so many ticks after the roll begins
			running(0, 1.0, gap)
			pad.dodge = true
			step(late)
			if gone(0, 1.0) < -HOLE_AWAY:
				continue
			pad.y = 1.0
			n += 1
			if not goes(0, 1.0).over:
				misses.append("%.1f/%d" % [gap, late])
	truth("out of a roll near it, down at any time in it (%d) %s" % [n, misses.slice(0, 8)], misses.is_empty())


const HOLE_AWAY := 2.2


func _lands_in() -> void:
	var misses := []
	var n := 0
	for high: float in [0.5, 1.5, 4.0, 9.0]:
		for gap: float in [0.1, 0.6, 1.2, 1.8]:
			await get_tree().process_frame
			for push: float in [0.0, 1.0]:
				for early in range(-6, 9, 2):               # so many ticks before she lands
					before(0, 1.0, gap + (0.6 if push != 0.0 else 0.0))
					h.pos.y = 17.0 - high
					h.last = h.pos
					h.grounded = false
					h.fall_from = h.pos.y
					h.dir = 1.0
					var t := 0
					pad.x = push
					while _lands_after() > early and t < 90 and not h.grounded:
						step()
						t += 1
						pad.x = push if gone(0, 1.0) < -0.4 else 0.0
					if early < 0:
						step(-early)
					pad.y = 1.0
					n += 1
					if not goes(0, 1.0).over:
						misses.append("%.1f high %.1f before it, %d%s" % [high, gap, early, " pushing" if push != 0.0 else ""])
	truth("out of a landing before it, down 8 ticks before to 6 after (%d) %s" % [n, misses.slice(0, 8)], misses.is_empty())


func _lands_after() -> int:
	if h.grounded:
		return 0
	var y := h.pos.y
	var v := h.vel.y
	var n := 0
	while n < 200 and y < 17.0:
		v += Body.GRAVITY
		y += v
		v *= Body.DRAG
		n += 1
	return n


func _swings_in() -> void:
	var misses := []
	var n := 0
	for own: String in SWORDS:
		h.take_up(own, true)
		for gap: float in [0.2, 1.4]:
			for after: int in [-8, -3, 0, 4]:               # down so many ticks after the swing lets her go
				before(0, 1.0, gap)
				pad.attack = true
				step(1)
				var free_at: int = h.arm.swings[h.swing].free
				for i in 200:
					if h.state != Hero.S.ATTACK or h.st >= free_at + mini(after, 0):
						break
					step()
				step(maxi(after, 0))
				if gone(0, 1.0) < -2.0:
					continue
				pad.y = 1.0
				n += 1
				if not goes(0, 1.0).over:
					misses.append("%s %.1f/%d" % [own, gap, after])
	h.take_up("katana", true)
	truth("out of a swing before it, with every sword (%d) %s" % [n, misses.slice(0, 8)], misses.is_empty())


# ------------------------------------------------------------------ where the slide ends
func _ends() -> void:
	print("\n-- in between, and out")
	var stood := []
	var rolled := 0
	for i in 60:                                            # from further away than she slides: it ends before the last cells, or it goes through. Never against the edge
		running(0, 1.0, 5.6 + i * 0.06)
		var at := -gone(0, 1.0)
		pad.y = 1.0
		var hit := false
		for t in 90:
			step()
			pad.y = 0.0 if t > 2 else 1.0
			hit = hit or (h.state == Hero.S.SLIDE and h.wall != 0 and not h.through)
			if h.state != Hero.S.SLIDE:
				break
		if hit or (h.state != Hero.S.SLIDE and not h.through and gone(0, 1.0) > -2.0):
			stood.append("%.2f" % at)
		rolled += int(h.through)
	truth("slides from 5.6 to 9.2 cells before it: %d go through, the others end long before it %s" % [rolled, stood], stood.is_empty())
	for e: Array in ends():
		for push: float in [0.0, 1.0, -1.0]:                # the stick let go, held on, thrown back as soon as she is under it
			before(e[0], e[1], 1.0)
			pad.y = 1.0
			while not h.under():
				step()
			pad.y = 0.0
			pad.x = push * e[1]
			var r := goes(e[0], e[1])
			var clear: float = r.past - h.half
			truth("hole %d %s, stick %+d: up %.2f cells behind the edge, in %s" % [e[0], "->" if e[1] > 0.0 else "<-", int(push), clear, Hero.S.keys()[h.state]], r.over and clear > 0.0 and h.tall == Hero.TALL)
	before(0, 1.0, 1.0)
	pad.y = 1.0
	while not h.under():
		step()
	pad.x = 1.0
	goes(0, 1.0)
	step(12)
	check("pushing on out of it she is at a run again, a tick", h.pos.x - h.last.x, 0.158, 0.012, "cells")


# ------------------------------------------------------------------ keys pressed under the edge
func _outs() -> void:
	print("\n-- keys pressed under the edge")
	for q: Array in [["jump", Hero.S.MOVE], ["dodge", Hero.S.DODGE], ["attack", Hero.S.ATTACK], ["shoot", -1]]:
		var worst := 0
		var lost := []
		for way: float in [1.0, -1.0]:
			for push: float in [0.0, way, -way]:
				for late in range(0, 17):
					before(0, way, 1.0)
					pad.y = 1.0
					while not h.under():
						step()
					pad.y = 0.0
					pad.x = push
					step(late)
					var pressed_under := h.under()
					pad.set(q[0], true)
					if q[0] == "jump":
						pad.jump_held = true
					var t := 0
					var shots: int = main.shots_in_air.size()
					while t < 60 and not _does(q[0], shots):
						step()
						t += int(not h.under())
					pad.jump_held = false
					if t >= 60:
						lost.append("%d%+d/%d" % [int(way), int(push), late])
					elif pressed_under:
						worst = maxi(worst, t)
		truth("%s: as soon as she is out, %d ticks at most %s" % [q[0], worst, lost.slice(0, 6)], lost.is_empty() and worst <= 3)
	before(0, 1.0, 1.0)                                     # strike held back until she is out, and what she has pressed last counts
	pad.y = 1.0
	while not h.under():
		step()
	pad.y = 0.0
	pad.attack = true
	step(4)
	pad.jump = true
	step(1)
	while h.under():
		step()
	step(3)
	truth("strike and then jump under the edge: she jumps (%s)" % Hero.S.keys()[h.state], not h.grounded and h.state != Hero.S.ATTACK)


func _does(what: String, shots: int) -> bool:
	match what:
		"jump": return not h.grounded and h.vel.y < 0.0
		"dodge": return h.state == Hero.S.DODGE
		"attack": return h.state in [Hero.S.ATTACK, Hero.S.CUT]
	return main.shots_in_air.size() > shots or h.state == Hero.S.ATTACK or h.gun.heat > 0.0 or h.shoot_buf > 0


# ------------------------------------------------------------------ the look
func _looks() -> void:
	print("\n-- the look")
	for has: bool in [false, true]:
		Moves.hers.slide = has
		print("  %s the slide" % ("with" if has else "without"))
		for how: String in ["run", "roll", "down", "down far"]:
			h.looks_at.clear()
			if how in ["run", "roll"]:
				running(0, 1.0, 2.0)
			else:
				before(0, 1.0, 0.4 if how == "down" else 1.6)
			if how == "roll":
				pad.dodge = true
			if how.begins_with("down"):
				pad.y = 1.0
			var looked := 0
			var times := 0
			var inside := false
			var before_ := 0
			for i in 400:
				step()
				looked += int(h.look > 0)
				times += int(h.look > 0 and before_ == 0)
				before_ = h.look
				inside = inside or h.under()
			var good := times == 1 and looked > 50 and not inside and absf(h.pos.x - h.last.x) < 0.001
			if has and how.begins_with("down"):
				good = inside and times == 0
			truth("  %s: %d look%s of %d ticks, %s" % [how, times, "" if times == 1 else "s", looked, "in" if inside else "outside"], good)
		for q: String in ["jump", "attack", "dodge", "shoot", "back", "heal", "blow"]:
			h.looks_at.clear()
			running(0, 1.0, 0.0)
			while h.look < 20 and h.st < 200:
				step()
			h.hp = 40.0
			if q == "back":
				pad.x = -1.0
			elif q == "blow":
				h.safe = 0
				h.hurt(8.0, -1.0, h.pos + Vector2(0, -1))
			else:
				pad.set(q, true)
				pad.jump_held = q == "jump"
			step(2)
			var did: bool = {jump = not h.grounded, attack = h.state == Hero.S.ATTACK, dodge = h.state == Hero.S.DODGE, shoot = h.look == 0, back = h.vel.x < 0.0, heal = h.state == Hero.S.HEAL, blow = h.state == Hero.S.HURT}[q]
			truth("  %s ends it at once (%s)" % [q, Hero.S.keys()[h.state]], h.look == 0 and did)
	Moves.hers.slide = false
	h.looks_at.clear()
	running(0, 1.0, 1.0)
	foe("tech", 35.0, 17.0)
	foe("press", 24.0, 17.0)
	step(90)
	truth("nobody looks with enemies about", h.look == 0)
	var inside_ := false
	for e: Array in ends():                                 # without the move nothing gets her in
		for i in 12:
			before(e[0], e[1], minf(i * 0.3, e[2] - 0.5))
			pad.x = e[1]
			for t in 90:
				pad.y = float(t % 9 < 3)
				pad.dodge = t % 23 == i
				pad.jump = t % 31 == i
				pad.attack = t % 41 == i
				step()
				inside_ = inside_ or h.under() or not main.hers.hole_at(h.pos, h.half - 0.01).is_empty()
	truth("without the slide nothing gets her in", not inside_)
	Moves.hers.slide = true


# ------------------------------------------------------------------ somebody at the other end
func _foes() -> void:
	print("\n-- somebody at the other end")
	var all: Array = Art.WHO + Art.FOES
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--kinds="):
			all = a.get_slice("=", 1).split(",")
	for kind: String in all:
		if kind == "hero" or not ResourceLoader.exists("res://src/%s.gd" % kind):
			continue
		var stays := []
		var in_him := []
		var hit := 0
		await get_tree().process_frame
		for e: Array in ends():
			if e[0] == 2:
				continue
			for off: float in [0.2, 0.9, 1.9, 3.2]:
				for how: Array in [[0.0, false], [0.0, true], [e[1], true]]:
					var push: float = how[0]
					var lives: bool = how[1]
					before(e[0], e[1], 1.0)
					var x: float = (HOLES[e[0]][1] + off) if e[1] > 0.0 else (HOLES[e[0]][0] - off)
					var m := foe(kind, x, 17.0)
					if m == null:
						continue
					m.dir = -e[1]
					m.meek = not lives
					m.pos.x = x
					step(1)
					h.hp = h.hp_max
					pad.x = push
					pad.y = 1.0
					var r := goes(e[0], e[1], 130)
					var name_ := "%d%s %.1f%s%s" % [e[0], "->" if e[1] > 0.0 else "<-", off, " pushing" if push != 0.0 else "", " awake" if lives else ""]
					if r.into < 0 or not (over(e[0], e[1]) or h.state == Hero.S.HURT):
						stays.append(name_)
						continue
					hit += int(h.hp < h.hp_max)
					pad.x = 0.0
					var n := 0
					for t in 12:
						step()
						n += int(is_instance_valid(m) and m.alive() and not m.flies and m.grounded and absf(m.pos.x - h.pos.x) < 0.25 and h.state == Hero.S.MOVE)
					if n > 8:
						in_him.append(name_)
		truth("%-10s she comes out %s, and stands in nobody %s (hit %d times after it)" % [kind, stays.slice(0, 5), in_him.slice(0, 5), hit], stays.is_empty() and in_him.is_empty())
	for e: Array in ends():                                 # a wall of light right behind it, or one that shuts while she is under the edge
		for off in 3:
			for wait: int in [1, 20, 26, 32]:
				before(e[0], e[1], 0.5)
				var m := foe("clerk", 80.0, 17.0)
				m.meek = true
				var w := Barrier.call_up(main, m, int(HOLES[e[0]][1]) + off if e[1] > 0.0 else int(HOLES[e[0]][0]) - 1 - off, 17.0, 1.0, wait)
				main.walls.append(w) if not main.walls.has(w) else null
				step(2)
				pad.y = 1.0
				var r := goes(e[0], e[1])
				if r.into < 0 or not over(e[0], e[1]):
					truth("a wall of light %d cells behind hole %d %s, after %d ticks: she comes out" % [off, e[0], "->" if e[1] > 0.0 else "<-", wait], false)
	truth("a wall of light behind a hole does not hold her in there", true)


# ------------------------------------------------------------------ all weapons
func _arms() -> void:
	print("\n-- with everything she can carry")
	for own: String in SWORDS + GUNS:
		h.take_up(own, true)
		var low := 0.0
		var high := 0.0
		var bad := []
		for e: Array in ends():
			for from: float in [0.0, 0.7, 1.9]:
				before(e[0], e[1], from)
				pad.y = 1.0
				var r := goes(e[0], e[1])
				if not r.over:
					bad.append("%d %.1f" % [e[0], from])
				low = maxf(low, r.into)
				high = maxf(high, r.long)
		truth("%-7s in and out of every hole: under it after %d ticks at most, up after %d %s" % [own, int(low), int(high), bad], bad.is_empty())
	h.take_up("smg", true)
	before(0, 1.0, 1.0)
	h._draws(true) if h.has_method("_draws") else null
	pad.y = 1.0
	pad.shoot_held = true
	pad.shoot = true
	truth("the red gun held down all the way", goes(0, 1.0).over)
	pad.clear()
	h.take_up("katana", true)


# ------------------------------------------------------------------ dying, a new run, a freeze in there
func _dies() -> void:
	print("\n-- dying and beginning again")
	for when: int in [0, 1, 4, 9, 14, 16, 18, 20]:
		before(0, 1.0, 0.5)
		pad.y = 1.0
		while not h.under():
			step()
		pad.y = 0.0
		step(when)
		h.spawn(Vector2(10.0, 17.0))
		step(1)
		truth("a new start %d ticks in: on her feet (%s, %.2f high)" % [when, Hero.S.keys()[h.state], h.tall], h.state == Hero.S.MOVE and not h.under() and h.tall == Hero.TALL and not h.through or when > 99)
	before(0, 1.0, 0.5)
	pad.y = 1.0
	while not h.under():
		step()
	truth("nothing can hurt her in there", not h.hurt(30.0, 1.0, h.pos) and h.hp == h.hp_max)
	main.freeze(20)
	pad.y = 0.0
	pad.jump = true
	step(1)
	truth("time stands still in there, and jump counts after it", goes(0, 1.0, 100).into >= 0 and h.under() == false)
	before(0, 1.0, 0.5)
	h.hurt(500.0, 1.0, h.pos)
	pad.y = 1.0
	step(30)
	truth("dead before the edge she stays outside", h.state == Hero.S.DEAD and not h.under())
	h.spawn(Vector2(10.0, 17.0))


# ------------------------------------------------------------------ random keys
func _press(rng: RandomNumberGenerator, t: Dictionary) -> void:
	if t.left <= 0:
		t.left = rng.randi_range(3, 40)
		t.x = [1.0, 1.0, -1.0, -1.0, 0.0][rng.randi() % 5]
		t.held = rng.randf() < 0.6
		pad.jump = rng.randf() < 0.25
	t.left -= 1
	pad.x = t.x
	if t.down <= -5 and rng.randf() < 0.10:
		t.down = rng.randi_range(1, 25)
	t.down -= 1
	pad.y = 1.0 if t.down > 0 else 0.0
	pad.jump_held = t.held
	var p := rng.randf()
	pad.jump = pad.jump or p < 0.015
	pad.attack = p > 0.02 and p < 0.045
	pad.dodge = p > 0.05 and p < 0.08
	pad.shoot = p > 0.09 and p < 0.10
	pad.shoot_held = p > 0.09 and p < 0.10
	pad.heal = p > 0.10 and p < 0.105


func _keys() -> void:
	print("\n-- random keys around the holes")
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_
	var trips := 0
	var longest := 0
	for s in scenes:
		await get_tree().process_frame                      # whoever was let go of really goes
		var e: Array = ends()[rng.randi() % 6]
		h.take_up((SWORDS + GUNS)[rng.randi() % 9], true)
		before(e[0], e[1], rng.randf_range(0.0, minf(e[2] - 0.5, 5.0)))
		for i in rng.randi() % 4:
			var kind: String = ["riot", "tech", "press", "runner", "wire", "reed"][rng.randi() % 6]
			if ResourceLoader.exists("res://src/%s.gd" % kind):
				foe(kind, h.pos.x + rng.randf_range(-6.0, 6.0) if e[0] != 1 else 64.0 + rng.randf() * 3.0, 17.0)
		var t := {left = 0, x = 0.0, held = false, down = 0}
		var slide := 0
		var u := false
		for i in 600:
			_press(rng, t)
			h.hp = maxf(h.hp, 60.0)
			h.flasks = 2
			step()
			trips += int(h.under() and not u)
			u = h.under()
			slide = slide + 1 if h.state == Hero.S.SLIDE else 0
			longest = maxi(longest, slide)
	truth("%d scenes of ten seconds, %d times through a hole, the longest slide %d ticks" % [scenes, trips, longest], trips > scenes / 2 and longest < 200)


class Hands extends Bot:
	var x := 0.0
	var down := 0

	func fill(pad_: Pad) -> void:
		pad_.clear()
		pad_.x = x
		pad_.y = float(down > 0)
		down -= 1


## The whole game goes on around her, picture and all.
func _real() -> void:
	print("\n-- real rooms")
	var hands := Hands.new()
	hands.game = main
	main.bot = hands
	for r: Room in main.level.rooms:
		for b: Array in r.low:
			for way: float in [1.0, -1.0]:
				for run_up: float in [0.6, 3.5]:
					var x: float = r.at.x + (b[0] - run_up if way > 0.0 else b[1] + run_up)
					var y: float = r.at.y + b[2]
					if not h._free(x, y - Hero.TALL - 0.02) or not main.hers.solid(floori(x), int(y)):
						continue
					hands.x = 0.0
					h.stand_at(Vector2(x, y))
					h.dir = way
					main._picture_to_her()
					for i in 30:
						main._physics_process(0.0)
					var most := 0.0
					var off := 0.0
					var jerk := 0.0
					var went := 0.0
					hands.x = way if run_up > 1.0 else 0.0
					var pressed := false
					var end := -1
					for i in 200:
						if not pressed and (run_up < 1.0 or i > 8):
							pressed = true
							hands.down = 3
						if h.under():
							hands.x = 0.0
						main._physics_process(0.0)
						_minds()
						var d: float = main.cam.x - main.cam_last.x
						most = maxf(most, absf(d))
						jerk = maxf(jerk, absf(d - went))
						went = d
						off = maxf(off, absf(h.pos.x - main.cam.x - 1920.0 / Art.CELL / 2.0))
						if end < 0 and h.through and not h.under() and h.state == Hero.S.MOVE:
							end = i
					var past: float = (h.pos.x - r.at.x - b[1]) if way > 0.0 else (r.at.x + b[0] - h.pos.x)
					truth("%s %s, from %.1f cells away: up after %d ticks, %.2f cells behind it. The picture goes %.3f a tick at most, %.3f more from one to the next, she is %.1f from its middle" % [r.name, "->" if way > 0.0 else "<-", run_up, end, past, most, jerk, off], end > 0 and past > h.half and most < 0.30 and jerk < 0.05 and off < 7.0)      # at the end of a level the picture stands and she goes on
			h.stand_at(Vector2(r.at.x + b[0] - 1.5, r.at.y + float(b[2])))
			if h._free(h.pos.x, h.pos.y - Hero.TALL - 0.02):
				h.hurt(1000.0, 1.0, h.pos)
				truth("%s: she dies behind it" % r.name, h.state == Hero.S.DEAD)
				hands.x = 0.0
				for i in 600:
					main._physics_process(0.0)
				truth("   and begins anew: in room %d, %s, on her feet" % [main.here, Hero.S.keys()[h.state]], h.state == Hero.S.MOVE and h.tall == Hero.TALL and h.hp > 0.0)
				return
	main.bot = null


## In real rooms: somewhere on a floor, in every other scene beside a hole if there is one.
func _wild() -> void:
	print("\n-- random keys in %d rooms" % main.level.rooms.size())
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_
	var trips := 0
	var level: Level = main.hers
	for s in scenes:
		await get_tree().process_frame
		var r: Room = level.rooms[s % level.rooms.size()]
		for q in 300:
			var x := r.at.x + rng.randf_range(1.5, r.w - 1.5)
			var y := level.floor_below(x, r.at.y + rng.randf_range(1.0, r.h - 1.0))
			if s % 2 and not r.low.is_empty():
				var b: Array = r.low[rng.randi() % r.low.size()]
				x = r.at.x + [b[0] - rng.randf_range(0.4, 5.0), b[1] + rng.randf_range(0.4, 4.0)][rng.randi() % 2]
				y = r.at.y + float(b[2])
			if y < r.at.y + r.h and x > r.at.x + 1.0 and x < r.at.x + r.w - 1.0 and h._free(x, y - Hero.TALL - 0.02) and not level.inside(Vector2(x, y - 0.3)):
				fresh(x, y)
				break
		var t := {left = 0, x = 0.0, held = false, down = 0}
		var u := false
		for i in 720:
			_press(rng, t)
			h.hp = h.hp_max
			step()
			if h.pos.y > level.rooms[level.room_at(h.pos)].at.y + level.rooms[level.room_at(h.pos)].h + 0.5 or main.train.rides():
				break
			trips += int(h.under() and not u)
			u = h.under()
	truth("%d scenes of twelve seconds, %d times through a hole" % [scenes, trips], true)


## What happens tick by tick from a run, so many cells before the edge: --part=trace --gap=1.09
func _trace() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gap="):
			running(0, 1.0, float(a.get_slice("=", 1)))
		if a.begins_with("--falls="):
			before(0, 1.0, 2.4)
			h.pos.y = 16.5
			h.last = h.pos
			h.grounded = false
			h.fall_from = 16.5
			pad.x = 1.0
			while _lands_after() > 8:
				step()
	for i in 60:
		pad.y = float(i < 3)
		step()
		print("%2d  %.3f, %.2f  %.3f a tick  %s/%d  tall %.2f  %s %d  bent %.0f %.2f %.2f%s" % [i, h.pos.x, h.pos.y, h.pos.x - h.last.x, Hero.S.keys()[h.state], h.st, h.tall, h.sprite.clip.name, h.sprite.index, rad_to_deg(h.sprite.bent.x), h.sprite.bent.y, h.sprite.bent.z, "  comes up" if h.rising else ""], " hole ", h.hole.get("x0", 0), " through ", h.through, " wall ", h.wall, " slide %.4f gap %.5f" % [h.slide, h._edge_off(h.hole)])
