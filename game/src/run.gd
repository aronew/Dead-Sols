class_name Run
extends RefCounted
## The plan of a run. Every room is built by hand; only which of them come, in which order, which way round and who waits in them is new
## every time. The same seed plans the same run.

const FIRST := "station_01"
const ROOMS := ["yard", "steps", "canal", "roofs", "bridge", "market", "decks"]
const PART := 4                       ## after so many rooms everybody is one step stronger, and she is healed
const RANGED := ["archer", "wire"]    ## those who strike from afar: only a few at once
const AIR := ["drone"]

var rng := RandomNumberGenerator.new()
var bag: PackedStringArray = []       ## the rooms that still come before any of them comes again
var turned := {}                      ## which way round each of them was the last time
var before := ["", ""]                ## the two that came last
var made := 0                         ## how many rooms this run has so far
var fixed: PackedStringArray = []     ## for captures and test pages: only these rooms, in this order. With "..." at the end the run goes on as always after them, with "again" they start over
var asked := ""                       ## for captures: the colours of this area, whatever the rooms say


## The area this run is in: its colours, its sky, its far city (Place.area). All rooms of a run belong to the same one.
func area() -> String:
	if asked:
		return asked
	return Room.new(full(fixed[0] if fixed.size() > 0 and fixed[0] != "..." else FIRST)).data.get("area", "station")


## The scenery a run can need.
func places() -> PackedStringArray:
	var out: PackedStringArray = []
	var names := Array(fixed)
	if names.is_empty():
		names = [FIRST]
	names.erase("again")
	if fixed.is_empty() or fixed[-1] == "...":
		names.erase("...")
		for n: String in ROOMS:
			names.append_array([n, n + "~"])
	for n: String in names:
		var place: String = Room.new(full(n)).data.place
		if not out.has(place):
			out.append(place)
	return out


func begin(seed_: int) -> void:
	rng.seed = seed_
	bag.clear()
	turned.clear()
	before = ["", ""]
	made = 0


## The next room, or null when there are no more. There always are, except in captures.
func next() -> Room:
	var name := FIRST
	var turn := made % (fixed.size() - 1) if fixed.size() > 1 and fixed[-1] == "again" else made
	if turn < fixed.size() and fixed[turn] != "...":
		name = fixed[turn]
		var n := name.trim_suffix("~")
		before = [before[1], n]
		turned[n] = name.ends_with("~")
	elif fixed.size() > 0 and fixed[-1] != "...":
		return null
	elif made > 0:
		name = _draw()
	made += 1
	return Room.new(full(name))


## Every room comes once before any comes again, never right after itself, and the next time the other way round.
func _draw() -> String:
	if bag.is_empty():
		var all := ROOMS.duplicate()
		while bag.is_empty() or before.has(bag[0]):
			bag.clear()
			for n: String in _shuffled(all):
				bag.append(n)
	var n := bag[0]
	bag.remove_at(0)
	before = [before[1], n]
	turned[n] = not turned[n] if turned.has(n) else rng.randf() < 0.5
	return n + ("~" if turned[n] else "")


func _shuffled(a: Array) -> Array:
	var out := a.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var k := rng.randi_range(0, i)
		var x: Variant = out[i]
		out[i] = out[k]
		out[k] = x
	return out


## "yard" is short for "yard_01", and "yard~" for the same room the other way round.
static func full(n: String) -> String:
	if n.contains("_"):
		return n
	return n.trim_suffix("~") + "_01" + ("~" if n.ends_with("~") else "")


## Who waits in a room. i: its place in the run. more: how much stronger than that alone they are.
## The room says where somebody may stand and who suits the spot. How many of the spots are taken grows a little on the way;
## what really grows is how strong they are.
func foes(r: Room, i: int) -> Array:
	var spots: Array = r.data.get("spots", []).filter(func(e: Dictionary) -> bool: return i == 0 or not _at_the_door(r, e))
	var many := clampi(roundi(r.worth() * lerpf(0.60, 0.95, minf(i / 12.0, 1.0))), mini(4, spots.size()), spots.size())
	var ranged := 2 + mini(i / 5, 2)
	var air := 1 + mini((i + 1) / 3, 2)
	var out := []
	var had := {}
	var order: Array = spots.filter(func(e: Dictionary) -> bool: return e.has("must"))
	order.append_array(_shuffled(spots.filter(func(e: Dictionary) -> bool: return not e.has("must"))))
	for e: Dictionary in order:
		if out.size() >= many:
			break
		var who: Array = (e.who as Array).filter(func(k: String) -> bool: return not (k in RANGED and ranged <= 0) and not (k in AIR and air <= 0))
		if who.is_empty():
			continue
		who = _shuffled(who)                           # whoever is not there yet comes first, so a room is never full of one kind
		who.sort_custom(func(a: String, b: String) -> bool: return had.get(a, 0) < had.get(b, 0))
		var kind: String = who[0]
		had[kind] = had.get(kind, 0) + 1
		ranged -= 1 if kind in RANGED else 0
		air -= 1 if kind in AIR else 0
		out.append({"kind": kind, "x": e.x, "y": e.y, "dir": e.get("dir", -1), "tier": float(i) / PART})
	return out


## Nobody waits right behind the door she comes through.
func _at_the_door(r: Room, e: Dictionary) -> bool:
	return float(e.x) < 8.0 and absf(float(e.y) - r.left) < 4.0
