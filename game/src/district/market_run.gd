class_name MarketRun
extends Run
## The plan of a district: four of the tall rooms, which doors between them are open, where a shutter leads back, and on which height
## the train waits. tools/district/plan.js has made well over a thousand such plans, and prove.js has walked through all of them. One is drawn every time.

const MOST_FAR := 3                       ## of those who strike from afar, in one room
const MOST_AIR := 2                       ## and of drones
const MIXED := 11.5                       ## the first market keeps her in the cellars for so many seconds of running at a time, not longer

var name := "market"
var book := {}                            ## what the file says: rooms and plans
var plan := {}
var last_names: Array = []                ## the rooms of the run before
var number := -1                          ## which plan it is
var wants := -1                           ## for captures and tests: always this one


func its_own() -> bool:
	return true


func area() -> String:
	return "station"


func places() -> PackedStringArray:
	return PackedStringArray()


func begin(seed_: int) -> void:
	if book.is_empty():
		book = JSON.parse_string(FileAccess.get_file_as_string("res://districts/%s.json" % name))
	super(seed_)
	var plans: Array = book.plans
	number = wants if wants >= 0 else rng.randi() % plans.size()
	if wants < 0 and last_names.is_empty():           # the first one she sees has a lift on the way, and a good mix of streets, houses and cellars
		for k in 500:
			if int(plans[number].get("rides", 1)) > 0 and float(plans[number].get("cellar", 0.0)) <= MIXED:
				break
			number = rng.randi() % plans.size()
	elif wants < 0:                                   # and later, whatever she has not seen in the last run comes first
		for k in 400:
			var fresh := 0
			for n: String in plans[number].rooms.slice(1, -1):
				fresh += 1 if not last_names.has(kind_of(n)) else 0
			if fresh >= mini(_kinds() - last_names.size(), 4):
				break
			number = rng.randi() % plans.size()
	plan = plans[number]
	last_names = (plan.rooms as Array).slice(1, -1).map(kind_of)


## "stalls-0~" is one version of the stalls, the other way round.
static func kind_of(n: String) -> String:
	return n.get_slice("-", 0)


func _kinds() -> int:
	var out := {}
	for n: String in book.rooms:
		if not n.begins_with("start-") and not n.begins_with("end-"):
			out[kind_of(n)] = true
	return out.size()


func next() -> Room:
	if made >= plan.rooms.size():
		return null
	var n: String = plan.rooms[made]
	var r := TallRoom.new(n, book.rooms[n])
	r.gates = [_gates(made - 1), _gates(made)]
	made += 1
	return r


## The three doors on joint i, from below to the roofs.
func _gates(i: int) -> Array:
	if i < 0 or i >= plan.doors.size():
		return [0, 0, 0]
	var out := []
	for c in plan.doors[i] as String:
		out.append(int(c))
	return out


## Who waits in a room: two thirds of the places are taken, on all three heights, by as many kinds as possible.
func foes(r: Room, i: int) -> Array:
	var spots: Array = r.data.get("spots", [])
	var many := roundi(spots.size() * 0.66)
	var far := MOST_FAR
	var air := MOST_AIR
	var out := []
	var had := {}
	for e: Dictionary in _shuffled(spots):
		if out.size() >= many:
			break
		var who: Array = (e.who if e.who is Array else [e.who]).filter(func(k: String) -> bool: return not (k in RANGED and far <= 0) and not (k in AIR and air <= 0))
		if who.is_empty():
			continue
		who = _shuffled(who)
		who.sort_custom(func(a: String, b: String) -> bool: return had.get(a, 0) < had.get(b, 0))
		var kind: String = who[0]
		had[kind] = had.get(kind, 0) + 1
		far -= 1 if kind in RANGED else 0
		air -= 1 if kind in AIR else 0
		out.append({"kind": kind, "x": e.x, "y": e.y, "dir": e.get("dir", -1 if rng.randf() < 0.5 else 1), "tier": maxf(i - 1, 0.0) * 0.3})
	return out
