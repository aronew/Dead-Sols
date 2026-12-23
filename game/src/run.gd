class_name Run
extends RefCounted
## The plan of a run: which of the hand-built rooms come after one another, and who waits in them. The same seed plans the same run.

const FIRST := "station_01"
const ROOMS := ["station_01"]

var rng := RandomNumberGenerator.new()
var bag: Array = []                   ## the rooms that are still to come before any of them comes again
var made := 0                         ## how many rooms this run has so far
var fixed: PackedStringArray = []     ## for captures: only these rooms


## The scenery a run can need.
func places() -> PackedStringArray:
	var out: PackedStringArray = []
	for n: String in (Array(fixed) if fixed.size() > 0 else ROOMS):
		out.append(Room.new(full(n)).data.place)
	return out


func begin(seed_: int) -> void:
	rng.seed = seed_
	bag.clear()
	made = 0


## The next room, or null when there are no more.
func next() -> Room:
	var name := FIRST
	if fixed.size() > 0:
		if made >= fixed.size():
			return null
		name = fixed[made]
	elif made > 0:
		return null
	made += 1
	return Room.new(full(name))


## "yard" is short for "yard_01", and "yard~" for the same room the other way round.
static func full(n: String) -> String:
	if n.contains("_"):
		return n
	return n.trim_suffix("~") + "_01" + ("~" if n.ends_with("~") else "")


## Who waits in a room. i: its place in the run. tier: how much stronger than at the start they are.
func foes(r: Room, i: int, hour: int) -> Array:
	var out := []
	for e: Dictionary in r.data.get("enemies", []):
		if hour >= int(e.get("from", 1)):
			var one := e.duplicate()
			one.tier = hour - 1
			out.append(one)
	return out
