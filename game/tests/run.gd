extends Node
## Checks the plan of the runs: many seeds, no picture, a few seconds.
##   godot --headless --path game res://tests/run.tscn
## Whether every room can be crossed is checked by tools/ways.js, with the hero's own physics.

const SEEDS := 300
const LONG := 24                 ## rooms per run
const RANGED := ["archer", "wire"]

var fails := 0


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func plan(seed_: int) -> Array:
	var run := Run.new()
	run.begin(seed_)
	var out := []
	for i in LONG:
		var r := run.next()
		out.append([r, run.foes(r, i)])
	return out


func _ready() -> void:
	var twice := 0
	var close := 0
	var unknown := 0
	var in_air := {}
	var at_door := 0
	var empty := 0
	var shots := 0
	var gaps := 0
	var orders := {}
	var seen := {}
	var many := []
	many.resize(LONG)
	many.fill(0)
	for s in SEEDS:
		var p := plan(s + 1)
		var level := Level.new()
		var names: PackedStringArray = []
		for i in LONG:
			var r: Room = p[i][0]
			level.add(r)
			names.append(r.name)
			seen[r.name] = seen.get(r.name, 0) + 1
			if i > 0 and r.data.name == p[i - 1][0].data.name:
				twice += 1
			for k in range(1, 4):                                        # the same scenery cannot stand in two places at once
				if i >= k and r.data.place == p[i - k][0].data.place:
					close += 1
			var foes: Array = p[i][1]
			many[i] += foes.size()
			empty += 1 if foes.size() < 4 else 0
			var far := 0
			for e: Dictionary in foes:
				far += 1 if e.kind in RANGED else 0
				unknown += 0 if e.kind in Art.WHO + Art.FOES else 1
				var at := Vector2(r.at) + Vector2(float(e.x) + 0.5, e.y)             # on level ground, on boards, or on stairs
				if not e.kind in Run.AIR and (absf(level.floor_below(at.x, at.y - 0.3) - at.y) > 0.05 or level.inside(at - Vector2(0, 0.6)) or level.inside(at - Vector2(0, 1.9))):
					in_air["%s at %s, %s" % [r.name, e.x, e.y]] = true
				if i > 0 and e.x < 8 and absf(float(e.y) - r.left) < 4.0:
					at_door += 1
			shots += 1 if far > 4 or (i < 5 and far > 2) else 0
		for i in range(1, LONG):                                         # through every door on one level, four cells high
			var r: Room = p[i][0]
			var floor_ := r.at.y + r.left
			for x in range(r.at.x - 3, r.at.x + 3):
				if not level.solid(x, floor_) or level.solid(x, floor_ - 1) or level.solid(x, floor_ - Level.DOOR):
					gaps += 1
		orders[" ".join(names)] = true
	truth("%d runs, no two alike" % SEEDS, orders.size() == SEEDS)
	truth("never the same room twice in a row (%d)" % twice, twice == 0)
	truth("the same scenery is never needed twice at once (%d)" % close, close == 0)
	truth("every room comes both ways round: %s" % str(seen), seen.size() == 1 + 2 * Run.ROOMS.size())
	truth("every door leads on, on one level (%d)" % gaps, gaps == 0)
	truth("everybody stands on a floor and has room %s" % str(in_air.keys()), in_air.is_empty())
	truth("every kind of enemy exists (%d)" % unknown, unknown == 0)
	truth("nobody waits right behind the door (%d)" % at_door, at_door == 0)
	truth("no room is empty (%d)" % empty, empty == 0)
	truth("only a few strike from afar (%d)" % shots, shots == 0)
	print("      enemies per room along the way: %s" % str(many.map(func(n: int) -> float: return snappedf(float(n) / SEEDS, 0.1))))
	var a := str(plan(77).map(func(q: Array) -> Array: return [q[0].name, q[1]]))
	truth("the same seed gives the same run", a == str(plan(77).map(func(q: Array) -> Array: return [q[0].name, q[1]])))
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)
