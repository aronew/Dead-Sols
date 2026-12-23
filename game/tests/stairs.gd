extends "res://tests/feel.gd"
## Stairs and slopes: she runs up and down them as if they were flat, and so does everything else that touches the ground.
##   godot --headless --path game --fixed-fps 60 res://tests/stairs.tscn
## The room is tests/rooms/stairs_01.json: a flight up (x 8 to 16), one down (24 to 32), gentle slopes (38 to 46), stairs of boards
## up (52 to 60) and down (68 to 76).

var level: Level


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["../tests/rooms/stairs_01"]
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	level = main.level

	print("\n-- running")
	for way: Array in [["up a flight of stairs", 4.0, 17.0, 20.0, 13.0], ["down a flight of stairs", 20.0, 13.0, 36.0, 17.0],
			["up it from the other side", 36.0, 17.0, 20.0, 13.0], ["and down again", 20.0, 13.0, 4.0, 17.0],
			["up a gentle slope", 34.0, 17.0, 50.0, 15.0], ["down a gentle slope", 50.0, 15.0, 34.0, 17.0],
			["down stairs of boards", 64.0, 11.0, 80.0, 15.0], ["down them the other way", 64.0, 11.0, 48.0, 15.0]]:
		var r := _run(way[1], way[2], way[3])
		truth("%-27s %5.2f cells a second, off the ground %d ticks, ends at height %.2f" % [way[0], r.speed, r.air, r.y], absf(r.speed - 9.86) < 0.3 and r.air == 0 and absf(r.y - way[4]) < 0.01)
	var b := _run(50.0, 15.0, 64.0)                                     # stairs of boards are only walked up from where they begin
	truth("up stairs of boards: ends at height %.2f, off the ground %d ticks" % [b.y, b.air], absf(b.y - 11.0) < 0.01 and b.air == 0)

	print("\n-- standing and turning")
	fresh(12.0, 15.0)
	var at := h.pos
	step(90)
	truth("stands still on stairs, on the line of the steps", h.grounded and h.pos.distance_to(at) < 0.001 and absf(h.pos.y - 15.0) < 0.001)
	pad.x = 1.0
	step(10)
	pad.x = -1.0
	step(20)
	truth("turns round on them without leaving the ground", h.grounded and _on(h))
	pad.clear()

	print("\n-- jumping")
	for spot: Vector2 in [Vector2(12, 15), Vector2(28, 15), Vector2(42, 16), Vector2(56, 13)]:
		fresh(spot.x, spot.y)
		pad.jump = true
		pad.jump_held = true
		var top := 0.0
		for i in 80:
			step()
			top = maxf(top, spot.y - h.pos.y)
			if h.grounded:
				break
		check("held jump from the stairs at x %d" % spot.x, top, 2.33, 0.08, "cells")
		truth("   and lands where it began", h.grounded and absf(h.pos.y - spot.y) < 0.01)
	for way: Array in [[4.0, 17.0, 1.0], [36.0, 17.0, -1.0], [20.0, 13.0, 1.0], [20.0, 13.0, -1.0], [34.0, 17.0, 1.0], [50.0, 15.0, 1.0], [64.0, 11.0, 1.0]]:
		var bad := 0
		for wait in range(6, 60, 3):                                      # a jump at every place along the way, landing wherever it lands
			fresh(way[0], way[1])
			pad.x = way[2]
			step(wait)
			pad.jump = true
			pad.jump_held = true
			step(1)
			for i in 90:
				step()
				if not h.grounded and level.inside(h.pos + Vector2(0, -0.05)):
					bad += 1
				if h.grounded:
					break
			bad += 0 if h.grounded and _on(h) else 1
		truth("jumps along the way from x %d, %s: always lands on the steps, never in them" % [way[0], "to the right" if way[2] > 0 else "to the left"], bad == 0)

	print("\n-- rolling")
	for way: Array in [[9.0, 16.5, 1.0], [23.0, 13.0, 1.0], [31.0, 16.5, -1.0], [17.0, 13.0, -1.0], [39.0, 16.75, 1.0]]:
		var level_ := _roll(3.0, 17.0, 1.0)
		var there := _roll(way[0], way[1], way[2])
		truth("a roll at x %d goes %.2f cells (%.2f on the flat), always on the ground" % [way[0], there.x, level_.x], absf(there.x - level_.x) < 0.05 and there.y == 0.0)

	print("\n-- stairs of boards")
	fresh(56.0, 13.0)
	step(2)
	pad.y = 1.0
	pad.jump = true
	step(1)
	for i in 60:
		step()
		if h.grounded:
			break
	truth("down and jump drops through them to the floor below", h.grounded and absf(h.pos.y - 15.0) < 0.01)
	pad.clear()
	fresh(58.0, 15.0)
	step(5)
	pad.x = 1.0
	step(20)
	truth("walks under them where they are overhead", absf(h.pos.y - 15.0) < 0.01 and h.pos.x > 59.0)
	fresh(57.0, 15.0)
	pad.jump = true
	pad.jump_held = true
	step(1)
	for i in 90:
		if i == 14:
			pad.jump = true
		step()
		if h.grounded:
			break
	truth("a jump comes up through them and lands on top, at height %.2f" % h.pos.y, h.grounded and absf(h.pos.y - 12.5) < 0.01)
	pad.clear()

	print("\n-- fighting")
	var flat := -1
	for spot: Array in [[3.0, 1.0, "beside her on the flat"], [12.0, 1.0, "up the stairs"], [14.0, -1.0, "down the stairs"], [26.0, 1.0, "down the stairs"], [30.0, -1.0, "up the stairs"]]:
		fresh(spot[0], _floor(spot[0]))
		h.dir = spot[1]
		var m := dummy(spot[0] + 2.0 * spot[1], _floor(spot[0] + 2.0 * spot[1]))
		step(4)
		var hits := 0
		for i in 60:
			var life := m.hp
			pad.attack = i % 10 == 0
			pad.attack_held = true
			step()
			hits += 1 if m.hp < life else 0
		flat = hits if flat < 0 else flat
		truth("%d blows in a second land on somebody two cells %s" % [hits, spot[2]], hits == flat and hits > 2 and _on(h))
		pad.clear()
	for spot: Array in [[10.0, 1.0, "up"], [15.0, -1.0, "down"], [25.0, 1.0, "down"], [31.0, -1.0, "up"]]:
		fresh(spot[0], _floor(spot[0]))
		h.dir = spot[1]
		dummy(spot[0] + 3.4 * spot[1], _floor(spot[0] + 3.4 * spot[1]))
		step(4)
		h.edge = 40
		h.rival = main.mobs[0]
		pad.x = spot[1]
		var c := _cut()
		truth("a cut straight through somebody %s the stairs: %.0f, and she stands on the steps" % [spot[2], c.power], c.cut and c.power > 0.0 and _on(h))
		pad.clear()
	var deep := 0
	var made := 0
	for spot: Array in [[7.0, 1.0], [9.0, 1.0], [33.0, -1.0], [31.0, -1.0], [37.0, 1.0], [12.7, 1.0], [14.0, 1.0], [15.3, 1.0], [27.3, -1.0], [25.9, -1.0], [24.7, -1.0], [43.0, 1.0], [45.0, 1.0]]:
		for up: float in [0.01, 0.1, 0.2, 0.6, 1.1]:                       # out of the air, at the foot of a slope and at its top end
			fresh(spot[0], _floor(spot[0]) - up)
			h.grounded = false
			h.dir = spot[1]
			dummy(spot[0] + 3.4 * spot[1], _floor(spot[0] + 3.4 * spot[1]))
			h.edge = 40
			h.rival = main.mobs[0]
			pad.x = spot[1]
			pad.attack = true
			for i in 60:
				step()
				made += 1 if h.state == Hero.S.CUT and i < 3 else 0
				deep += 1 if level.inside(h.pos + Vector2(0, -0.06)) else 0
			pad.clear()
	truth("the same out of the air at both ends of a slope (%d cuts): never into the ground" % (made / 3), deep == 0 and made > 40)
	fresh(12.0, 16.6)                                                      # and if anything ever put her there
	step(1)
	truth("somebody in the ground under stairs is on top of them at once", _on(h) and absf(h.pos.y - 15.0) < 0.01)
	fresh(10.0, 12.0)
	h.grounded = false
	pad.y = 1.0
	pad.attack = true
	var low := dummy(11.2, _floor(11.2))
	var high_life := low.hp
	for i in 60:
		step()
	truth("a dive lands on the steps and hits who stands there", low.hp < high_life and _on(h))
	pad.clear()

	print("\n-- enemies")
	for kind: String in ["riot", "tech", "press", "wire", "archer"]:
		var out := []
		for way: Array in [[4.0, 17.0, 21.0, 13.0], [22.0, 13.0, 35.0, 17.0], [36.0, 17.0, 49.0, 15.0], [66.0, 11.0, 80.0, 15.0]]:
			fresh(way[0], way[1])
			h.hp = 100000.0
			h.safe = 100000
			var m := foe(kind, way[2], way[3])
			m.threat = 5.0
			m.dir = signf(way[0] - way[2])
			var sunk := 0
			for i in 900:
				step()
				h.safe = 100000
				if m.dead:
					break
				if m.grounded and not _on(m):
					sunk += 1
				if absf(m.pos.x - h.pos.x) < 3.0:
					break
			out.append([absf(m.pos.x - h.pos.x), sunk])
		var near: bool = out.all(func(q: Array) -> bool: return q[0] < {"riot": 3.2, "tech": 3.2, "press": 4.5, "wire": 6.0, "archer": 20.0}[kind])
		var fine: bool = out.all(func(q: Array) -> bool: return q[1] == 0)
		truth("%-7s comes over stairs and slopes to her, and always stands on them %s" % [kind, out.map(func(q: Array) -> String: return "%.1f" % q[0])], near and fine)

	print("\n-- things that fly")
	var s := _shoot(Vector2(4.0, 15.6), Vector2(0.4, 0.0))
	truth("an arrow stays in the steps it meets, at %.2f, %.2f" % [s.x, s.y], absf(s.y - _floor(s.x)) < 0.5 and s.x > 9.0 and s.x < 13.0)
	var worst := 0.0
	for way: Array in [[4.5, 1.0], [35.5, -1.0], [22.0, 1.0]]:
		worst = maxf(worst, _wave(way[0], way[1]))
	check("the wave of the press runs along the stairs: farthest from the floor", worst, 0.0, 0.02, "cells")

	print("\n-- blood and pieces")
	for kind: String in ["riot", "press"]:
		for x: float in [12.0, 28.0, 42.0, 56.0]:
			fresh(x - 3.0, _floor(x - 3.0))
			step(2)
			var m := foe(kind, x, _floor(x))
			step(2)
			m.hp = 1.0
			m.dir = 1.0                                                   # from behind: no shield is in the way
			m.take(500.0, h.pos.x, 0.2, 10.0, false, false)
			var lost := 0
			for i in 420:
				step()
				if i % 30 == 0:
					for d in main.gore.drops:
						lost += 1 if d.pos.y > 24.0 else 0
			var lie := 0
			var wrong := ""
			for p: Gore.Piece in main.gore.pieces:
				var f := level.floor_below(p.pos.x, p.pos.y - 0.6)
				var under := p.pos.y + p.low.y                         # it may also have fallen through boards, to the floor below them
				var below := absf(under - roundf(under)) < 0.1 and level.solid(int(floorf(p.pos.x)), roundi(under)) and not level.inside(Vector2(p.pos.x, under - 0.15))
				if (absf(f - under) < 0.35 or below) and p.still:
					lie += 1
				else:
					wrong += " %s at %.2f %.2f, low %.2f, floor %.2f, still %s;" % [p.chunk.name, p.pos.x, p.pos.y, p.pos.y + p.low.y, f, p.still]
			truth("%-6s at x %d: %d of %d pieces lie on the steps%s" % [kind, x, lie, main.gore.pieces.size(), wrong], lie == main.gore.pieces.size() and lie > 4 and lost == 0)

	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## The height of the floor at x, seen from above.
func _floor(x: float) -> float:
	return level.floor_below(x, 0.0)


## Does somebody stand exactly on a floor?
func _on(b: Body) -> bool:
	var f := level.path(b.pos, b.pos.x, 0.02)
	return f < INF or level.floor_below(b.pos.x - b.half + 0.02, b.pos.y - 0.02) - b.pos.y < 0.02 or level.floor_below(b.pos.x + b.half - 0.02, b.pos.y - 0.02) - b.pos.y < 0.02


## Runs from x to x at full speed.
func _run(from: float, y: float, to: float) -> Dictionary:
	fresh(from, y)
	pad.x = signf(to - from)
	step(26)
	var x := h.pos.x
	var n := 0
	var air := 0
	while (to - h.pos.x) * pad.x > 0.0 and n < 400:
		step()
		n += 1
		air += 0 if h.grounded else 1
	var speed := absf(h.pos.x - x) / n * 60.0
	pad.clear()
	step(20)
	return {speed = speed, air = air, y = h.pos.y}


func _roll(x: float, y: float, way: float) -> Vector2:
	fresh(x, y)
	h.dir = way
	pad.x = way
	pad.dodge = true
	step(1)
	pad.x = 0.0
	var air := 0
	for i in 40:
		step()
		air += 0 if h.grounded else 1
	return Vector2(absf(h.pos.x - x), air)


func _shoot(from: Vector2, v: Vector2) -> Vector2:
	fresh(2.0)
	var s := Shot.new()
	s.fire(main, foe("archer", 60.0, 11.0), "arrow", from, v, 0.0)
	for i in 60:
		step()
		if s.stuck > 0:
			break
	return s.pos


## Lets a shock wave run and returns how far it ever is from the floor.
func _wave(from: float, way: float) -> float:
	fresh(60.0, 11.0)
	var s := Shot.new()
	s.fire(main, null, "wave", Vector2(from, _floor(from)), Vector2(0.2 * way, 0.0), 0.0)
	var worst := 0.0
	var gone := 0.0
	for i in 60:
		step()
		if s.is_queued_for_deletion():
			break
		worst = maxf(worst, absf(s.pos.y - _floor(s.pos.x)))
		gone = absf(s.pos.x - from)
	return worst if gone > 5.0 else 9.0
