extends "res://tests/feel.gd"
## The knee slide: where it begins, how far it goes, every way out of it, and that nobody is ever stuck in anybody.
##   godot --headless --path game --fixed-fps 60 res://tests/slide.tscn
## The room is tests/rooms/slide_01.json: flat to x 126 (dry from 60 to 90), a slope up (126 to 150), a roof at row 5, a slope down
## (170 to 194), boards at row 14 (214 to 234), a wall (251), a low block (263 to 273), a high one (280 to 296).

const ALL := ["katana", "giant", "twin", "long", "whip", "motor"]
const GUNS := ["smg", "laser", "double"]
var level: Level


## At full speed at x, on the floor of row y.
func runs(x: float, y := 17.0, way := 1.0) -> void:
	fresh(x - way * 5.0, y)
	pad.x = way
	for i in 200:
		if (h.pos.x - x) * way >= 0.0:
			break
		step()
	step(1)


## Down, for as many ticks as hold says.
func down(hold := 6) -> void:
	pad.y = 1.0
	step(hold)
	pad.y = 0.0


func slides() -> bool:
	return h.state == Hero.S.SLIDE


## From the press to the end of it: how far, how long, how fast at most, and how fast after it.
func whole(pushes := true) -> Dictionary:
	var from := h.pos.x
	var n := 0
	var top := 0.0
	pad.y = 1.0
	while n < 600:
		var x := h.pos.x
		step()
		if not slides():
			break
		top = maxf(top, absf(h.pos.x - x))
		n += 1
		if n == 3:
			pad.y = 0.0
		if not pushes:
			pad.x = 0.0
	pad.y = 0.0
	return {far = absf(h.pos.x - from), long = n, top = top, y = h.pos.y}


## How far a held jump goes from here, until she stands again at the same height or lower.
func flight() -> float:
	var from := h.pos.x
	pad.jump = true
	pad.jump_held = true
	step()
	for i in 200:
		if h.grounded:
			break
		step()
	pad.jump_held = false
	return absf(h.pos.x - from)


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["../tests/rooms/slide_01"]
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	level = main.level
	_measures()
	_starts()
	_spam()
	_ways_out()
	_boards()
	_fights()
	_all_arms()
	_on_her_back()
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


func _measures() -> void:
	print("\n-- how far, how long")
	runs(20.0)
	var x := h.pos.x
	pad.y = 1.0
	step(1)
	check("it begins on the very tick, and the first step is", h.pos.x - x, 0.22, 0.004, "cells")
	truth("   and she is down", slides() and h.box().size.y < 1.0)
	runs(20.0)
	var r := whole()
	check("on the flat it goes", r.far, 5.5, 0.35, "cells")
	check("   and takes", r.long, 31.0, 4.0, "ticks")
	var slow := 1.0
	for i in 30:                                            # and over into the run
		x = h.pos.x
		step()
		slow = minf(slow, h.pos.x - x)
	truth("   it goes over into the run: never slower than %.3f, then %.3f, and she runs (%s)" % [slow, h.pos.x - x, h.sprite.clip.name], slow > 0.125 and h.pos.x - x > 0.155 and h.sprite.clip.name == "run")
	runs(20.0)
	r = whole(false)
	truth("let go of the stick: %.2f cells, %d ticks, then she stands (%s)" % [r.far, r.long, h.sprite.clip.name], r.far > 5.0 and r.far < 6.3)
	step(20)
	truth("   and stands still", absf(h.vel.x) < 0.001 and h.sprite.clip.name == "idle")
	runs(70.0)
	r = whole()
	check("the same on dry ground", r.far, 5.5, 0.35, "cells")
	runs(170.5, 5.0)
	r = whole()
	truth("down a slope of 24 cells: %.1f cells in %d ticks, %.3f a tick at most, ends at height %.1f" % [r.far, r.long, r.top, r.y], r.far > 27.0 and r.top > 0.245 and r.top <= 0.2601 and r.y == 17.0)
	runs(149.0, 5.0 + 0.5, -1.0)
	r = whole()
	truth("the other way down: %.1f cells in %d ticks, %.3f a tick at most" % [r.far, r.long, r.top], r.far > 25.0 and r.top <= 0.2601)
	runs(130.0, 15.0)
	r = whole()
	truth("up a slope: %.2f cells in %d ticks" % [r.far, r.long], r.far < 4.4 and r.far > 2.0)
	var off := 0                                            # nobody loses the ground on the way
	for from: Array in [[122.0, 17.0, 1.0], [147.0, 5.5, 1.0], [168.0, 5.0, 1.0], [192.0, 16.5, 1.0], [172.0, 6.0, -1.0], [152.0, 5.0, -1.0], [128.0, 16.0, -1.0], [196.0, 17.0, -1.0]]:
		runs(from[0], from[1], from[2])
		pad.y = 1.0
		for i in 60:
			step()
			pad.y = 0.0
			off += 0 if h.grounded and h.wall == 0 else 1
	truth("over every bend of the ground she stays on it (%d ticks off)" % off, off == 0)


func _starts() -> void:
	print("\n-- when it begins, and when not")
	fresh(20.0)
	down()
	truth("standing, down does nothing", not slides() and absf(h.pos.x - 20.0) < 0.001)
	fresh(20.0)
	pad.y = 1.0
	step(1)
	pad.x = 1.0
	var any := false
	for i in 40:
		step()
		any = any or slides()
	truth("down and then the way: she runs", not any and h.pos.x > 24.0)
	fresh(20.0)
	pad.x = 1.0
	pad.y = 1.0
	for i in 40:
		step()
		any = any or slides()
	truth("both at once out of standing: she runs", not any)
	fresh(20.0)
	pad.x = 1.0
	step(4)
	pad.y = 1.0
	var n := 0
	while not slides() and n < 20:
		step()
		n += 1
	truth("pressed when she has just set off: as soon as she is fast enough (after %d ticks)" % n, slides() and n < 9)
	any = false
	for steep: float in [0.5, 0.7, 0.9]:                    # a thumb that runs and slants: it comes down slowly
		for ticks: int in [18, 24, 40, 80]:
			runs(20.0)
			for i in ticks:
				pad.y = steep * i / ticks
				step()
				any = any or slides()
			pad.y = steep
			for i in 40:
				pad.y = steep + 0.1 * sin(i * 0.9)
				step()
				any = any or slides()
	truth("a stick that slants more and more never starts it", not any)
	runs(20.0)
	for i in 60:                                            # and one that wobbles about a third of the way down
		pad.y = 0.30 + 0.28 * sin(i * 0.7)
		step()
		any = any or slides()
	truth("nor one that wobbles", not any)
	runs(20.0)
	for i in 30:                                            # to the other side, and it comes out on a slant
		pad.x = -1.0
		pad.y = minf(i * 0.25, 0.72)
		step()
		any = any or slides()
	truth("nor one that is thrown over to the other side and slants there", not any and h.pos.x < 20.0)
	runs(20.0)
	for y: float in [0.1, 0.4, 0.75]:
		pad.y = y
		step()
	truth("one that is pulled down in three ticks does", slides())
	runs(20.0)                                              # the stick of the page: G is held with S while the thumb only slants
	pad.slant = true
	pad.y = 1.0
	any = false
	for i in 30:
		step()
		any = any or slides()
	truth("the thumb of a phone that drifts down there does not", not any)
	pad.slant = false
	step(2)
	truth("   but its pull does, right out of the slant", slides())
	step(60)
	pad.slant = true
	step(20)
	pad.slant = false
	pad.y = 0.0
	runs(20.0)
	pad.y = 1.0
	step(80)
	truth("down held goes for one slide", not slides() and h.pos.x > 30.0)
	step(40)
	truth("   and for no second one", not slides())
	runs(20.0)
	pad.x = 0.0
	pad.y = 1.0
	step(1)
	truth("the thumb goes from the side straight down: that counts", slides())
	runs(20.0)
	pad.x = -1.0
	pad.y = 1.0
	step(2)
	truth("turning round: not backwards", not slides() or h.dir < 0.0 and h.went < -0.05)
	var turns := []
	for late: int in [1, 3, 6, 9]:                          # down on the way over to the other side: she turns, and is nowhere near a slide after it
		runs(20.0)
		pad.y = 1.0
		step(late)
		pad.y = 0.0
		pad.x = -1.0
		step(2)
		turns.append(h.state == Hero.S.MOVE and h.dir < 0.0)
		step(12)
		turns.append(h.went < -0.08)
	truth("down on the way over to the other side: she turns at once", not turns.has(false))
	var late_ones := []
	for own: String in ALL:                                 # down right after a swing has let her go, when she stands still for a moment
		h.take_up(own, true)
		for after in range(-3, 7):
			runs(20.0)
			pad.attack = true
			step(1)
			pad.attack = false
			var free: int = h.arm.swings[h.swing].free
			for i in 200:
				if h.state == Hero.S.ATTACK and h.st >= free - 1 + mini(after, 0) or h.state != Hero.S.ATTACK:
					break
				step()
			step(maxi(after, 0))
			pad.y = 1.0
			var t := 0
			while not slides() and t < 14:
				step()
				t += 1
			if not slides():
				late_ones.append("%s %+d" % [own, after])
			pad.y = 0.0
	h.take_up("katana", true)
	truth("down up to 3 ticks before and 6 after the end of a strike counts, with every sword %s" % [late_ones], late_ones.is_empty())
	var best := [99, 0]
	for early in range(1, 16):                              # before the landing
		runs(20.0)
		pad.jump = true
		step(1)
		for i in 200:
			if h.vel.y > 0.0 and _until_down() <= early:
				break
			step()
		pad.y = 1.0
		var t := 0
		while not slides() and t < 25:
			step()
			t += 1
		if slides():
			best = [mini(best[0], early), maxi(best[1], early)]
		pad.y = 0.0
	truth("pressed %d to %d ticks before she lands it still counts" % best, best[0] <= 1 and best[1] >= 8 and best[1] <= 10)
	runs(20.0)
	pad.jump = true
	pad.jump_held = true
	step(1)
	while not (h.vel.y > 0.0 and _until_down() <= 4):
		step()
	pad.jump_held = false
	pad.y = 1.0
	while not h.grounded:
		step()
	truth("   she is down on the very tick she lands (%s, %s)" % [Hero.S.keys()[h.state], h.sprite.clip.name], slides())
	var x := h.pos.x
	step(1)
	check("   and the next step is", h.pos.x - x, 0.22, 0.02, "cells")
	fresh(160.0, 5.0)                                       # a long fall
	h.pos = Vector2(200.0, 8.0)
	h.last = h.pos
	h.grounded = false
	h.fall_from = 8.0
	pad.x = 1.0
	while not (h.vel.y > 0.0 and _until_down() <= 4):
		step()
	pad.y = 1.0
	while not h.grounded:
		step()
	truth("   also out of a long fall, instead of the roll", slides() and h.tumble == 0)
	fresh(20.0)
	pad.attack = true
	step(1)
	pad.x = 1.0
	var free_at: int = h.arm.swings[h.swing].free
	while h.st < free_at - 5:
		step()
	pad.y = 1.0
	while h.state == Hero.S.ATTACK:
		step()
	truth("at the end of a swing: as soon as it lets her go (tick %d)" % free_at, slides())
	pad.clear()
	fresh(20.0)
	pad.x = 1.0
	step(30)
	pad.jump = true
	pad.jump_held = true
	step(12)
	pad.y = 1.0
	pad.attack = true
	step(2)
	truth("in the air, down and strike stay the blow from above", h.state == Hero.S.SLAM)
	for i in 60:
		step()
	truth("   and no slide comes after it", h.slid > 60)


## Ticks until her feet are down, if nothing changes.
func _until_down() -> int:
	var row := level.floor_below(h.pos.x, h.pos.y - 0.05)
	var y := h.pos.y
	var v := h.vel.y
	var n := 0
	while n < 200:
		v += Body.GRAVITY
		y += v
		v *= Body.DRAG
		n += 1
		if y >= row:
			break
	return n


func _spam() -> void:
	print("\n-- running stays the way to get on")
	runs(8.0)
	var x := h.pos.x
	step(600)
	var ran := h.pos.x - x
	var most := 0.0
	var which := 0
	for every: int in [2, 5, 9, 16, 20, 31, 33, 35, 40, 46, 60, 76, 78, 80, 84, 90, 110]:
		runs(8.0)
		x = h.pos.x
		for i in 600:
			pad.y = 1.0 if i % every < maxi(every / 2, 1) else 0.0
			step()
		var far := h.pos.x - x
		if far > most:
			most = far
			which = every
	truth("10 seconds: %.2f cells at a run, %.2f at best with slides (down every %d ticks)" % [ran, most, which], most <= ran)
	runs(20.0)
	whole()
	step(10)
	x = h.pos.x
	pad.y = 1.0
	step(1)
	truth("a second one right after it has no push: %.3f a tick" % (h.pos.x - x), slides() and h.pos.x - x < 0.166)


func _ways_out() -> void:
	print("\n-- out of it")
	runs(20.0)
	var plain := flight()
	fresh(15.0)
	pad.x = 1.0
	step(30)
	pad.dodge = true
	step(11)
	var rolled := flight()
	var most := 0.0
	var least := 99.0
	var soon := 0.0
	for wait in range(1, 30, 2):
		runs(20.0)
		pad.y = 1.0
		step(2)
		pad.y = 0.0
		if wait > 2:
			step(wait - 2)
		if not slides():
			continue
		var f := flight()
		most = maxf(most, f)
		if wait >= 11:
			least = minf(least, f)
		elif wait <= 3:
			soon = maxf(soon, f)
	truth("a held jump goes %.2f cells, out of a roll %.2f, out of a slide right at its start %.2f, later %.2f to %.2f" % [plain, rolled, soon, least, most], most <= rolled + 0.05 and least > rolled - 0.45 and soon < plain + 1.2 and soon >= plain)
	var on_slope := [0.0, 0.0]
	for wait: int in [4, 10, 20, 40, 60, 80]:               # from the same spots on a long slope, out of a roll and out of a slide at its fastest
		runs(171.0, 5.0)
		pad.y = 1.0
		step(wait)
		pad.y = 0.0
		var at := h.pos
		var f := flight()
		fresh(at.x, at.y)
		pad.x = 1.0
		h.pos.x = at.x - 2.6
		h.pos.y = level.floor_below(h.pos.x, 0.0)
		h.last = h.pos
		pad.dodge = true
		step(11)
		h.pos = Vector2(at.x, level.floor_below(at.x, 0.0))
		h.last = h.pos
		var g := flight()
		if f - g > on_slope[0] - on_slope[1] or on_slope[0] == 0.0:
			on_slope = [f, g]
	truth("off a long slope: %.2f cells, out of a roll from the same spot %.2f" % on_slope, on_slope[0] <= on_slope[1] + 0.06)
	runs(20.0)
	down(5)
	pad.dodge = true
	step(1)
	truth("a roll at any moment", h.state == Hero.S.DODGE)
	runs(20.0)
	down(5)
	pad.attack = true
	step(2)
	truth("a strike: %s" % h.swing, h.state == Hero.S.ATTACK and h.swing == "rush" and h.lifts)
	step(60)
	truth("   and only that one lifts", not h.lifts)
	runs(293.5, 12.0)                                       # over an edge
	pad.y = 1.0
	while h.grounded:
		step()
	pad.y = 0.0
	var x := h.pos.x
	var v := h.pos.x - h.last.x
	step(5)
	truth("over an edge she flies on as fast as she was: %.3f, then %.3f a tick" % [v, (h.pos.x - x) / 5.0], h.state == Hero.S.MOVE and not h.grounded and absf((h.pos.x - x) / 5.0 - v) < 0.012)
	for wait in 60:
		if h.grounded:
			break
		step()
	var free_fall := h.pos.x
	fresh(289.0, 12.0)
	pad.x = 1.0
	pad.dodge = true
	while h.grounded:
		step()
	while not h.grounded:
		step()
	truth("   and lands at %.1f (rolling over it: %.1f)" % [free_fall, h.pos.x], free_fall < h.pos.x + 1.5)
	runs(247.0)                                             # at a wall
	down(5)
	for i in 40:
		step()
	truth("at a wall she stops and rises: %s at %.2f" % [Hero.S.keys()[h.state], h.pos.x], h.state == Hero.S.MOVE and absf(h.pos.x - (251.0 - h.half)) < 0.01 and h.box().size.y > 1.5)
	runs(260.0)                                             # at a low block
	down(5)
	var pulled := false
	for i in 40:
		step()
		pulled = pulled or h.state == Hero.S.MANTLE
	truth("a low block pulls her up", pulled and h.pos.y == 16.0)
	runs(20.0)
	down(5)
	pad.x = -1.0
	var n := 0
	while h.went > 0.0 and n < 60:
		step()
		n += 1
	truth("pulled the other way she turns round after %d ticks" % n, n < 16)
	runs(20.0)
	down(5)
	h.hurt(5.0, -1.0, h.pos)
	step(1)
	truth("a blow throws her out of it", h.state == Hero.S.HURT)


func _boards() -> void:
	print("\n-- down and jump on boards")
	for wait in [0, 1, 3, 5, 6, 8, 12, 25]:
		fresh(217.0, 14.0)
		pad.x = 1.0
		step(14)
		pad.y = 1.0
		if wait > 0:
			step(wait)
		pad.jump = true
		pad.jump_held = true
		step(1)
		var fell := h.vel.y > 0.0
		pad.jump_held = false
		pad.y = 0.0
		step(1)
		for i in 60:
			if h.grounded:
				break
			step()
		truth("jump %2d ticks after down: %s" % [wait, "through the boards" if fell else "the jump out of it"], fell == (wait <= 6) and (h.pos.y == 17.0) == (wait <= 6 or h.pos.x > 234.0))
	fresh(217.0, 14.0)
	pad.x = 1.0
	step(14)
	pad.y = 1.0                                              # held all the way, and the jump comes a moment too late
	while not slides():
		step()
	while slides():
		step()
	step(4)
	pad.jump = true
	step(1)
	truth("jump just after the end of it, down still held: a jump", h.vel.y < 0.0)


func _fights() -> void:
	print("\n-- in a fight")
	for kind: String in ["tech", "wire", "archer", "ronin", "duelist", "thug", "after", "riot", "press", "clerk", "runner", "marshal", "rack", "bailiff", "porter", "ferryman", "keeper"]:
		runs(20.0)
		var m := foe(kind, 25.5, 17.0)
		m.dir = -1.0
		m.meek = true
		m.hp = 500.0
		m.hp_max = 500.0
		step(1)
		var light := m.heavy < 1.4
		pad.y = 1.0
		var top := 0.0
		var least := 99.0
		var held_at := 0.0
		var tripped := 0
		var was := m.hp
		for i in 60:
			step()
			pad.y = 0.0
			if m.hp < was:
				tripped += 1
				was = m.hp
			top = maxf(top, h.pos.x)
			if h.state != Hero.S.SLIDE and i > 3:
				least = minf(least, absf(h.pos.x - m.pos.x))
				held_at = h.pos.x
				break
		if light:
			truth("%-8s (weight %.2f) she slides through, he pays %.0f once, and is %s; she comes up %.2f away" % [kind, m.heavy, 500.0 - m.hp, m.state, least], h.pos.x > m.pos.x and tripped == 1 and absf(500.0 - m.hp - 10.0) < 0.5 and m.state == "stagger" and not m.open() and least > 0.3)
		else:
			truth("%-8s (weight %.2f) stops her: she stands at %.2f, he at %.2f and has lost %.0f" % [kind, m.heavy, held_at, m.pos.x, 500.0 - m.hp], held_at < m.pos.x - m.half - h.half + 0.05 and held_at > m.pos.x - m.half - 1.2 and m.hp == 500.0 and h.state == Hero.S.MOVE)
	for kind: String in ["orb", "drone", "spare", "cantor"]:
		runs(20.0)
		var m := foe(kind, 25.5, 17.0 if kind == "spare" else 14.6)
		m.meek = true
		m.hp = 500.0
		pad.y = 1.0
		for i in 45:
			step()
			pad.y = 0.0
		truth("%-8s she gets past (%.1f beyond), it has lost %.0f" % [kind, h.pos.x - m.pos.x, 500.0 - m.hp], h.pos.x > 26.0)
	for low in [true, false]:                               # the Ferryman's thrust goes over her knees, and into her chest
		runs(20.0)
		var m := foe("ferryman", h.pos.x + 7.0, 17.0) as Ferryman
		main.met["ferryman"] = true
		m.dir = -1.0
		m.dir = -1.0
		m.draws(Rect2(2.2, Ferryman.THRUST.position.y, Ferryman.THRUST.size.x, Ferryman.THRUST.size.y))
		m.st = 34 - 12
		for i in 30:
			pad.y = 1.0 if low and i in [2, 3] else 0.0
			step()
			if m.state == "spent":
				break
		truth("the Ferryman's thrust %s (life %.0f, he %s)" % ["passes over her knees" if low else "   hits her when she runs into it", h.hp, m.state], (h.hp == h.hp_max) == low)
	runs(20.0)                                              # a riot shell that looks the other way still weighs what it weighs
	var shot := Shot.new()
	shot.fire(main, null, "arrow", Vector2(h.pos.x + 9.0, 17.0 - 1.35), Vector2(-0.42, 0), 14.0)
	pad.y = 1.0
	step(30)
	truth("an arrow at the height of her chest passes over her (life %.0f)" % h.hp, h.hp == h.hp_max)
	runs(20.0)
	shot = Shot.new()
	shot.fire(main, null, "arrow", Vector2(h.pos.x + 9.0, 17.0 - 1.35), Vector2(-0.42, 0), 14.0)
	step(30)
	truth("   and hits her when she runs (life %.0f)" % h.hp, h.hp < h.hp_max)
	runs(20.0)
	shot = Shot.new()
	shot.fire(main, null, "arrow", Vector2(h.pos.x + 9.0, 17.0 - 0.5), Vector2(-0.42, 0), 14.0)
	pad.y = 1.0
	step(30)
	truth("one at the height of her knees hits her down there (life %.0f)" % h.hp, h.hp < h.hp_max)
	runs(20.0)
	pad.y = 1.0
	step(4)
	truth("a blow high up misses, one near the floor hits", not Rect2(h.pos.x - 1.0, h.pos.y - 2.0, 2.0, 1.0).intersects(h.box()) and Rect2(h.pos.x - 1.0, h.pos.y - 0.4, 2.0, 0.4).intersects(h.box()) and not h.invulnerable())
	var stuck := 0                                          # a whole crowd, and she comes up in all kinds of places
	for n in 40:
		runs(20.0)
		for k in 5:
			var m := foe(["tech", "archer", "wire", "ronin", "thug"][(n + k) % 5], 22.0 + k * (0.7 + 0.03 * n), 17.0)
			m.meek = n % 2 == 0
			m.hp = 500.0
		pad.y = 1.0
		for i in 90:
			step()
			h.hp = h.hp_max
			pad.y = 0.0
			if n % 3 == 0 and i == 20:
				pad.x = 0.0
		pad.x = 0.0
		step(40)
		for m: Mob in main.mobs:
			if m.alive() and m.grounded and absf(m.pos.x - h.pos.x) < 0.3 and h.state == Hero.S.MOVE:
				stuck += 1
	truth("through a crowd forty times: never at rest inside of anybody (%d)" % stuck, stuck == 0)
	var lifted := 0
	for kind: String in ["tech", "archer", "wire", "ronin"]:
		runs(20.0)
		var m := foe(kind, 24.0, 17.0)
		m.meek = true
		m.hp = 500.0
		down(4)
		pad.attack = true
		var high := 0.0
		for i in 40:
			step()
			high = maxf(high, 17.0 - m.pos.y)
		lifted += 1 if high > 0.8 else 0
		print("      %s goes up %.2f cells, loses %.0f" % [kind, high, 500.0 - m.hp])
	truth("the strike out of it takes the light ones off their feet (%d of 4)" % lifted, lifted == 4)
	runs(20.0)
	var r := foe("riot", 24.0, 17.0)
	r.meek = true
	r.dir = -1.0
	down(4)
	pad.attack = true
	step(40)
	truth("   but not through a shield (%s, guard %.0f)" % [r.state, r.guard], r.state != "stagger" and r.guard > 0.0)


func _all_arms() -> void:
	print("\n-- with everything she can carry")
	for n: String in ALL + GUNS:
		fresh(12.0)
		h.take_up(n, true)
		if n in GUNS:
			h.draw_arm(h.gun)
		h.sprite.play("idle", true)
		var odd := {}
		pad.x = 1.0
		step(40)
		var from := h.pos.x
		pad.y = 1.0
		var ticks := 0
		while ticks < 80:
			step()
			pad.y = 0.0
			if not slides():
				break
			ticks += 1
			odd[h.sprite.clip.name] = true
		var far := h.pos.x - from
		step(3)
		var after := h.sprite.clip.name
		truth("%-7s %.2f cells in %d ticks, drawn as %s, then %s" % [n, far, ticks, ", ".join(odd.keys()), after], absf(far - 5.5 * h.arm.run) < 0.6 and odd.size() == 1 and after in ["run", "run_back"] and h.arm.name == n)
		step(60)
		down(4)
		pad.attack = true
		step(3)
		truth("   strikes out of it: %s" % h.swing, h.state == Hero.S.ATTACK and h.swing == "rush")
		if n in GUNS:
			fresh(12.0)
			h.draw_arm(h.gun)
			h.gun.rested()
			pad.x = 1.0
			step(40)
			pad.shoot = true
			pad.shoot_held = true
			down(1)
			var first := Hero.S.keys()[h.state] as String
			for i in 25:
				step()
			if n == "smg":
				truth("   fires all through it: %d shots, %s" % [Smg_shots(), Hero.S.keys()[h.state]], first == "SLIDE" and slides() and Smg_shots() >= 4)
			else:
				truth("   the trigger ends it: %s" % first, first == "ATTACK" or h.state == Hero.S.ATTACK)
			pad.clear()
	h.take_up("katana", true)


func Smg_shots() -> int:
	return int(h.gun.get("row"))


## How deep the lower end of what hangs on her back is in the floor. Its corners, as Worn draws them.
func _in_the_floor() -> float:
	var deep := -INF
	var w := h.worn
	for q: Array in Worn.HANGS[w.what]:
		var s: Dictionary = w.spec[q[0]]
		var way := deg_to_rad(lerpf(q[1], minf(Worn.HANGS[w.what][0][1], q[1] + 16.0), w.slips)) + w.turn
		for rim: float in [-s.grip[1], s.size[1] - s.grip[1]]:
			var end := w._strap(q, w._back()) + Vector2((s.size[0] - s.grip[0]) / s.px - w._held(q), rim / s.px * q[5] * (0.3 if w.what in Worn.SLIM else 0.8)).rotated(way)
			var at := h.pos + Vector2(end.x * h.dir, end.y)
			deep = maxf(deep, at.y - level.floor_below(at.x, minf(at.y, h.pos.y) - 1.2))
	return deep


## Every weapon on her back once, and another one in her hands: her back bends the same way with all of them. It lies behind her and over the floor.
func _on_her_back() -> void:
	print("\n-- what hangs on her back")
	for n: String in ALL + GUNS:
		h.take_up(n if n in ALL else "katana", true, false)
		h.take_up(n if n in GUNS else "smg", true, false)
		h.draw_arm(h.sword if n in GUNS else h.gun)
		var worst: Array[float] = []
		var ahead := false
		for where: Array in [[20.0, 17.0, 1.0], [170.5, 5.0, 1.0], [149.0, 5.5, -1.0], [128.0, 16.2, 1.0]]:      # flat, down a slope to the right and to the left, up a slope
			var deep := -INF
			runs(where[0], where[1], where[2])
			pad.y = 1.0
			for i in 170:
				step()
				pad.y = 0.0
				if not slides():
					break
				if h.rising == 0 and i >= 3:
					deep = maxf(deep, _in_the_floor())
					ahead = ahead or cos(deg_to_rad(Worn.HANGS[n][0][1]) + h.worn.turn) > 0.0
			worst.append(deep)
		truth("%-7s flat, down two slopes, up one: %s cells into the floor at most%s" % [n, ", ".join(worst.map(func(d: float) -> String: return "%.2f" % d)), ", AHEAD OF HER" if ahead else ""], worst.max() < 0.10 and not ahead and h.worn.what == n)
	h.take_up("smg", true, false)
	h.take_up("katana", true)
	h.draw_arm(h.sword)
