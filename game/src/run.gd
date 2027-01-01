class_name Run
extends RefCounted
## The plan of a run. Every room is built by hand; only which of them come, in which order, which way round and who waits in them is new
## every time. The same seed plans the same run.

const FIRST := "station_01"
const ROOMS := ["yard", "steps", "canal", "roofs", "bridge", "market", "decks"]
const EARNED := "tramwash"            ## where she gets the slide, if she begins without it
const TRAIN := "train"                ## the small moving train she walks through between two districts (Ride)
const PART := 4                       ## after so many rooms everybody is one step stronger, and she is healed
const RANGED := ["archer", "wire"]    ## those who strike from afar: only a few at once
const ROUTE := ["station", "oldtown", "village", "harbour", "towers"]      ## the areas a run leads through, a train after each. Behind the last of them it goes round again, laid out anew and harder
const CALLED := {"station": "THE CITY", "harbour": "HARBOUR OF LIGHT", "towers": "WHITE TOWERS", "oldtown": "OLD TOWN", "village": "RIVER VILLAGE"}
const WEIGHS := {"station": 8}        ## everybody is so many rooms further on once a district of this area lies behind her,
const LIGHT := 2                      ## and so many for one of the others, which have two places each
const AIR := ["drone", "orb", "cantor"]         ## those who fly

var rng := RandomNumberGenerator.new()
var bag: PackedStringArray = []       ## the rooms that still come before any of them comes again
var turned := {}                      ## which way round each of them was the last time
var before := ["", ""]                ## the two that came last
var made := 0                         ## how many rooms this run has so far
var fixed: PackedStringArray = []     ## for captures and test pages: only these rooms, in this order. With "..." at the end the run goes on as always after them, with "again" they start over
var maps := {}                        ## all the maps of a district there are, made and proven beforehand: game/district/maps.json, docs/district.md
var which := ""                       ## the map asked for: its number, several of them ("4,13,24": always another one of these), or "new" for another one every time
var first := 0                         ## the number of the map on which the very first run begins (--first). 0: any
var by_hand: Array = []               ## maps laid by hand (--plan): every run begins with the first of them, each of the others comes behind the train of the one before, and those of --map after the last. If none are asked for, these come again
var layout := {}                      ## the map of this run, if it is a district: its rooms and where they lie, and which doors lead to which
var drawn: Array = []                 ## the maps that came last
var legs := 0                         ## how many trains she has taken since the run began
var ahead := 0                        ## for captures and tests: every run begins as if she had taken so many already (--legs)
var asked := ""                       ## for captures: the colours of this area, whatever the rooms say
var stops: Array[PackedStringArray] = []      ## for test pages: several districts one after the other, each with the rooms of it that are shown. It may end at the train: "platform"
var stop := 0                         ## which of them she is in
var riding := false                   ## she is in the train now, not in any of them,
var route: PackedStringArray = []     ## the real run: the areas it leads through, one train after the other (ROUTE, or --route). A district of the city is one of the maps, the others are laid by hand in game/district/areas.json
var areas: Array = []                 ## the maps in there: each has its "area", and there are eight of every one: each of its two places first, and each of them both ways round (tools/plan/areas.js)
var wash := false                     ## this district was laid out while she still lacked the slide: one of its rooms is the tram wash
var made_of := 0                      ## a number that says what there is in this district (Keep.signs)
var again := {}                       ## as long as the district she has left is laid out once more (Keep): its map, and whether it had the wash
var instead := {}                     ## the trains that take her to another district of the city, because the area whose turn it is has not arrived on the page (Later): trains taken -> true
var with_ride := true                 ## and that is where every train at the end of a district takes her first (--ride=0: straight on)


## The run as it is meant: through all these areas. Only what has not been asked for otherwise is set.
func sets_out(through: Array) -> void:
	for a: String in through:
		if not CALLED.has(a):
			push_error("there is no area called %s: the run leads past it" % a)
	route = PackedStringArray(through.filter(func(a: String) -> bool: return CALLED.has(a)))
	if which == "":
		which = "new"


## Does it lead her a way of its own, whatever is asked for? The market in plain blocks does (district/market_run.gd). It is not named here, because the web page has nothing of it.
func its_own() -> bool:
	return false


## The area she is in after so many trains, on a run that leads through several.
func area_after(trains: int) -> String:
	return asked if asked else (_leads(trains) if route else area())


func _leads(trains: int) -> String:
	return "station" if instead.has(trains) else route[trains % route.size()]


## The area this run is in: its colours, its sky, its far city (Place.area). All rooms of a district belong to the same one.
func area() -> String:
	if asked:
		return asked
	if route:
		return area_after(legs)
	if by_hand or which:
		return "station"
	return Room.new(full(fixed[0] if fixed.size() > 0 and fixed[0] != "..." else FIRST)).data.get("area", "station")


## Only the rooms of this district now. The first of them comes once more behind the last, for the short moment she is seen walking on, unless a
## train takes her from there.
func visit(n: int) -> void:
	stop = posmod(n, stops.size())
	fixed = stops[stop].duplicate()
	if not Room.new(full(fixed[-1])).data.has("train"):
		fixed.append(fixed[0])


## All rooms a run without a map can have.
func _names() -> Array:
	var names := Array(fixed)
	if names.is_empty() or names[0] == "...":                     # it begins there all the same (next)
		names.push_front(FIRST)
	names.erase("again")
	if fixed.is_empty() or fixed[-1] == "...":
		names.erase("...")
		for n: String in ROOMS:
			names.append_array([n, n + "~"])
	return names


## The scenery a run can need.
func places() -> PackedStringArray:
	var out: PackedStringArray = []
	for n: String in _names():
		var place: String = Room.new(full(n)).data.place
		if not out.has(place):
			out.append(place)
	return out


## And what stands in those rooms and between them, [name, what the scenery calls it]: a train, the sign that shows the way to it, and those over low holes.
func pieces() -> Array:
	var out: Array = []
	for n: String in _names():
		var r := Room.new(full(n))
		for q: Array in r.pieces + Lesson.scenes(r) + ([["gate_on"]] if r.data.has("train") else []) + ([["case"], ["case_open"]] if r.data.has("secret") or r.data.has("den") else []):
			if not out.any(func(o: Array) -> bool: return o[0] == q[0]):
				out.append([q[0], "%s 0" % q[0]])
	return out


## The scenery of the train, so that it can be opened beforehand: [name, what the game calls it].
func in_train() -> Array:
	var r := Room.new(full(TRAIN))
	return [[r.data.place, r.data.place]] + (r.pieces.map(func(q: Array) -> String: return q[0]) + r.data.rides.strips + [r.data.rides.halt[0]]).map(func(n: String) -> Array: return [n, "%s 0" % n])


## Is she in the train now? on: she comes from another district, or out of the train. aboard: she has just taken it. With --rooms=train a run begins in it,
## and if there is no other place to go to it goes on in it.
func boards(on: bool, aboard: bool) -> bool:
	riding = aboard or (fixed == PackedStringArray([TRAIN]) and not (on and (which or by_hand)))
	return riding


func begin(seed_: int) -> void:
	rng.seed = seed_
	if which or by_hand:
		layout = again.map if again else map_for(seed_, legs)
		drawn.append(layout)
	wash = _lacks("slide")
	bag.clear()
	turned.clear()
	before = ["", ""]
	made = 0


# ------------------------------------------------------------------ districts
## Which map a run that begins with this number has, after so many trains: of a handful the one that has the least in common with the last two.
func map_for(seed_: int, trains: int) -> Dictionary:
	if _laid(trains):
		return _laid(trains)
	_book()
	var where := _leads(trains) if route else "station"
	var had := drawn.filter(func(m: Dictionary) -> bool: return m.get("area", "station") == where)      # what she has seen of this area
	var all: Array = maps.maps
	if where != "station":
		all = _own(where)
	if which != "new":                                            # only those that were asked for. In an area that none of them belongs to it may be any
		var these := which.split(",")
		var asked_for := all.filter(func(m: Dictionary) -> bool: return these.has(str(int(m.id))))
		if not asked_for.is_empty():
			all = asked_for
		elif where == "station" and not (route and _all_areas().any(func(m: Dictionary) -> bool: return these.has(str(int(m.id))))):
			push_error("there is no map %s in district/maps.json: it may be any of them now" % which)
			which = "new"
	if first and where == "station" and had.is_empty():
		var one := all.filter(func(m: Dictionary) -> bool: return m.id == first)
		if one.is_empty():
			push_error("--first=%d is none of the maps of --map=%s: it begins with any of these now" % [first, which])
		else:
			all = one
	var dice := RandomNumberGenerator.new()
	dice.seed = seed_
	var out := {}
	var best := INF
	var few := all.size() <= 8                                    # so few are all looked at, or it could be the last one again
	var from := dice.randi_range(0, all.size() - 1) if few else 0
	for k in all.size() if few else 6:
		var m: Dictionary = all[(from + k) % all.size() if few else dice.randi_range(0, all.size() - 1)]
		var same := 0.0
		for j in mini(2, had.size()):
			same += (100.0 if had[-1 - j].id == m.id else _in_common(had[-1 - j], m)) / (j + 1.0)
		if same < best:
			best = same
			out = m
	return out


## The map laid by hand that comes after so many trains. {}: none does.
func _laid(trains: int) -> Dictionary:
	return by_hand[trains % by_hand.size()] if trains < by_hand.size() or (by_hand and which == "") else {}


## All the maps, read when the first of them is needed. A map laid by hand uses their crossings.
func _book() -> void:
	if maps.is_empty():
		maps = Art.read_json("res://district/maps.json")


## The maps of an area that is not the city.
func _own(where: String) -> Array:
	return _all_areas().filter(func(m: Dictionary) -> bool: return m.area == where)


func _all_areas() -> Array:
	if areas.is_empty():
		areas = Art.read_json("res://district/areas.json").maps
	return areas


func _crossing(map: Dictionary, what: String) -> Dictionary:
	if map.has("crossings"):
		return map.crossings[what]
	_book()
	return maps.crossings[what]


## Most of the scenery the run that begins with this number needs, so that it can be opened beforehand: [name, what the game calls it].
func needs(seed_: int, trains: int) -> Array:
	var out := []
	var map := map_for(seed_, trains) if which or by_hand else {}
	var towers := int(map.get("id", 0))
	for e: Dictionary in _rooms(map):
		if e.has("name"):
			var r := Room.new(full(e.name))
			out.append([r.data.place, r.data.place])
			for q: Array in Lesson.scenes(r):
				out.append([q[0], "%s 0" % q[0]])
			continue
		for q: Array in _crossing(map, e.cross).pieces:
			var piece := _wears(q[0], towers)
			var one := [piece, "%s 0" % piece]
			if not out.has(one):
				out.append(one)
		towers += int((e.cross as String).begins_with("park"))
	return out


## The rooms of a map. As long as the slide is not hers, the first small one without a big find is the tram wash: there she gets it.
func _rooms(map: Dictionary) -> Array:
	var all: Array = map.get("rooms", [])
	var small := all.filter(func(e: Dictionary) -> bool: return e.get("role", "") == "find" and not e.get("big", false))
	if not _lacks("slide") or small.is_empty():
		return all
	var one: Dictionary = small.reduce(func(a: Dictionary, b: Dictionary) -> Dictionary: return b if float(b.get("step", 0)) < float(a.get("step", 0)) else a)
	return all.map(func(e: Dictionary) -> Dictionary: return e.merged({"name": EARNED + ("~" if (e.name as String).ends_with("~") else "")}, true) if e == one else e)


## How many places two maps share. Those of an area all have the same ones: there it counts how many come at the same point of the way again, and how many stand the same way round.
func _in_common(a: Dictionary, b: Dictionary) -> float:
	if b.has("area"):
		var names := [a, b].map(func(m: Dictionary) -> Array: return m.rooms.filter(func(e: Dictionary) -> bool: return e.role == "road").map(func(e: Dictionary) -> String: return e.name))
		return range(names[0].size()).filter(func(i: int) -> bool: return names[0][i].trim_suffix("~") == names[1][i].trim_suffix("~")).size() + names[1].filter(func(n: String) -> bool: return n in names[0]).size()
	var had := {}
	for e: Dictionary in a.rooms:
		had[str(e.get("name", "")).trim_suffix("~")] = true
	return b.rooms.filter(func(e: Dictionary) -> bool: return e.has("name") and had.has((e.name as String).trim_suffix("~"))).size()


## The rooms in the order in which they come on the way: so they are filled.
func in_order(level: Level) -> Array:
	var out := level.rooms.duplicate()
	out.sort_custom(func(a: Room, b: Room) -> bool: return a.step < b.step)
	return out


## Puts all rooms of the map into the level, joins them and builds their walls. On the road every wall has a sign with a train and an arrow.
func lay(level: Level) -> Array[Lift]:
	var lifts: Array[Lift] = []
	if riding:
		level.add(Room.new(full(TRAIN)))
		return lifts
	var towers := 0
	for e: Dictionary in _rooms(layout):
		var r: Room
		if e.has("cross"):
			r = Room.new(e.cross, _crossing(layout, e.cross))
			for q: Array in r.pieces:
				q[0] = _wears(q[0], towers + int(layout.get("id", 0)))
			towers += int(r.name.begins_with("park"))
			if (r.pieces[0][0] as String).begins_with("fest"):          # the store for floats has a small roof over the winch at its top (art/blender/fest_top.py), so no rain falls down its shaft
				var top: float = r.data.roofs[0][2]
				r.data.roofs = [[0.0, float(r.w), top, -8.0, 12.0], [6.75, 15.25, top - 6.0, -8.0, 12.0]]
		else:
			r = Room.new(full(e.name))
		r.at = Vector2i(int(e.x), int(e.y))
		r.role = e.get("role", "road")
		r.step = float(e.get("step", 0))
		r.data.merge({"big": e.get("big", false)})
		if e.has("find"):                                        # the map says where in this room a case stands
			r.data.find = e.find
		if e.has("birds"):                                       # and where its birds sit, so that none of them sits before one
			r.data.birds = e.birds
		if e.has("begin"):                                       # a map laid by hand can say how far into its first room she begins (--plan),
			r.data.spawn = [e.begin, r.left]
		level.put(r)
	var ports := level.rooms.filter(func(r: Room) -> bool: return r.data.has("port"))
	if ports.size() == 1:                                         # where there is no other one a teleporter leads nowhere
		ports[0].data.erase("port")
	var own := Scenery.has_gate(layout.get("area", "station"))     # an area with a wall of its own between its places: the road always goes to the right there
	for l: Array in layout.links:
		var art := "gate_side"
		if l.size() < 5 or l[4] == "road":
			art = "gate" if own else ("gate_on" if l.size() < 6 or int(l[5]) > 0 else "gate_on_flip")
			var from := level.rooms[int(l[0])]
			from.onward = from.doors[int(l[1])][0]
		level.rooms[int(l[0])].join(int(l[1]), int(l[2]), art)
		level.rooms[int(l[2])].join(int(l[3]), int(l[0]), art)
	for r in level.rooms:
		for side in 2:
			if side == 0 and layout.rooms[r.index].has("open"):   # a map laid by hand can say that a place begins there as it was painted, without the wall of the city
				for y in r.h:                                 # she does not come nearer to the edge of the picture than this
					r.cells[y * r.w] = 1
				level.past = Vector2i(r.at.x + 1, r.at.y + r.left)
				continue
			if r.crossing or r.doors.any(func(d: Array) -> bool: return d[0] == side and d[1] >= 0):
				r.wall(side == 1)
		lifts.append_array(r.set_lifts())
	level.bake()
	return lifts


## A district has two towers with a lift, and they are never the same building: every other one is a store for festival floats.
func _wears(piece: String, n: int) -> String:
	return piece.replace("park_", "fest_") if n % 2 == 1 else piece


## The scenery this map needs: [name, what the game calls it].
func scenes(level: Level) -> Array:
	var out := []
	var count := {}
	for r in level.rooms:
		if r.data.place:
			out.append([r.data.place, r.data.place])
		if r.data.has("rides"):
			for n: String in r.data.rides.strips + [r.data.rides.halt[0]]:
				count[n] = 1
		var here := {}
		for q: Array in r.pieces + Lesson.scenes(r):
			here[q[0]] = here.get(q[0], 0) + 1
			count[q[0]] = mini(2, maxi(count.get(q[0], 0), here[q[0]]))      # a piece that comes again further up may be in the picture together with the first one
	for g in level.gates:
		count[g.art] = maxi(count.get(g.art, 0), 0 if g.art == "gate" else (1 if g.art.get_slice("_", 0) in ["hint", "sign"] else 2))
	if level.rooms.any(func(r: Room) -> bool: return r.data.has("port")):      # a teleporter wakes in a moment: all it is made of has to be there (road/ports.gd)
		for n: String in ["capsule", "capsule_on", "capsule_left", "capsule_right"]:
			count[n] = 2
		for n: String in ["capsule_left_front", "capsule_right_front"]:
			count[n] = 1
	for n: String in count:
		for k: int in count[n]:
			out.append([n, "%s %d" % [n, k]])
	return out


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


## How many districts lie behind her. A map that is nothing but the platform of a train is none: the first one comes after it.
func behind() -> int:
	return Array(range(legs)).map(_laid).filter(func(m: Dictionary) -> bool: return m.is_empty() or m.rooms.any(func(q: Dictionary) -> bool: return q.role != "train")).size()


## How far on in the run a room of a district is, in rooms.
func far(r: Room) -> int:
	if route:
		return range(legs).reduce(func(n: int, i: int) -> int: return n + int(WEIGHS.get(_leads(i), LIGHT)), roundi(r.step))
	return roundi(r.step) + behind() * 5


## Who waits in a room. i: its place in the run.
## The room says where somebody may stand and who suits the spot. How many of the spots are taken grows a little on the way;
## what really grows is how strong they are. A spot with "must" is always taken, beyond the numbers of those who strike from afar and of those who
## fly. One with "alone" keeps everybody else so many columns away: there she meets a kind for the first time ("rows": so many
## rows above and below count as there, 7 if it does not say). "guest": somebody who belongs to one who is met
## alone, and stands near him all the same. One with "turned" is only there when
## the room stands the other way round (true), or only as it was drawn (false). "post": the column of somebody whom that one protects.
## "stay": so many cells he paces to either side of the spot, or he may be anywhere on his floor when she comes.
## "keeps": from which to which column he may go at all, in the columns of the room as it was drawn.
func foes(r: Room, i: int) -> Array:
	var spots: Array = r.data.get("spots", []).filter(func(e: Dictionary) -> bool: return i == 0 or not _at_the_door(r, e))
	var many := clampi(roundi(r.worth() * lerpf(0.60, 0.95, minf(i / 12.0, 1.0))), mini(4, spots.size()), spots.size())
	var ranged := 2 + mini(i / 5, 2)
	var air := 1 + mini((i + 1) / 3, 2)
	var out := []
	var had := {}
	var order: Array = spots.filter(func(e: Dictionary) -> bool: return e.has("must"))
	order.append_array(_shuffled(spots.filter(func(e: Dictionary) -> bool: return not e.has("must"))))
	var alone := order.filter(func(e: Dictionary) -> bool: return e.has("alone"))
	for e: Dictionary in order:
		if out.size() >= many:
			break
		if not e.has("guest") and alone.any(func(a: Dictionary) -> bool: return a != e and absf(float(a.x) - float(e.x)) < a.alone and absf(float(a.y) - float(e.y)) < float(a.get("rows", 7.0))):
			continue
		var sure: bool = e.has("must")
		var who: Array = (e.who as Array).filter(func(k: String) -> bool: return sure or (not (k in RANGED and ranged <= 0) and not (k in AIR and air <= 0)))
		if who.is_empty():
			continue
		who = _shuffled(who)                           # whoever is not there yet comes first, so a room is never full of one kind
		who.sort_custom(func(a: String, b: String) -> bool: return had.get(a, 0) < had.get(b, 0))
		var kind: String = who[0]
		had[kind] = had.get(kind, 0) + 1
		ranged -= 1 if kind in RANGED and not sure else 0
		air -= 1 if kind in AIR and not sure else 0
		out.append({"kind": kind, "x": e.x, "y": e.y, "dir": e.get("dir", -1), "tier": float(i) / PART})
		if e.has("post"):                              # the column of somebody he stands guard over
			out[-1].post = e.post
		if e.has("stay"):                              # he paces so many cells to either side, no further
			out[-1].stay = e.stay
		if e.has("keeps"):                             # he never leaves these columns: a lift or a long drop begins there
			out[-1].keeps = e.keeps
	if r.data.has("guard") and _lacks(r.data.get("earns", "")):      # he has what she still lacks, and is there until she has it
		var g: Dictionary = r.data.guard
		out.append({"kind": g.who, "x": float(g.x) - 0.5, "y": g.row, "tier": 0.0, "guards": g.home})
	return out


## Is there still a room where she gets this move, and somebody who guards it?
func _lacks(move: String) -> bool:
	return again.wash if again else not Moves.has(move)


## Nobody waits right behind the door she comes through.
func _at_the_door(r: Room, e: Dictionary) -> bool:
	return r.doors.any(func(d: Array) -> bool: return (d[2] >= 0 if layout else d[0] == 0) and (float(e.x) if d[0] == 0 else r.w - 1 - float(e.x)) < 8.0 and absf(float(e.y) - d[1]) < 4.0)


# ------------------------------------------------------------------ what is kept of it (Keep)
## The map with this number, of the city or of another area. {}: there is none.
func map_of(id: int) -> Dictionary:
	_book()
	if areas.is_empty():
		areas = Art.read_json("res://district/areas.json").maps
	for m: Dictionary in maps.maps + areas:
		if int(m.id) == id:
			return m
	return {}


func keeps() -> Dictionary:
	return {"legs": legs, "dice": rng.seed, "map": int(layout.get("id", 0)), "drawn": drawn.slice(-2 * ROUTE.size()).map(func(m: Dictionary) -> int: return int(m.get("id", 0))), "instead": instead.keys(),
		"wash": wash, "riding": riding, "sign": made_of}


## She is about to go on in that district, or in the train behind it. The next one that is laid out is that one.
func takes(d: Dictionary) -> void:
	legs = int(d.legs)
	riding = d.riding
	wash = d.wash
	instead.clear()
	for k: float in d.instead:
		instead[int(k)] = true
	drawn = d.drawn.map(func(n: float) -> Dictionary: return map_of(int(n)))
	layout = map_of(int(d.map))
	again = {"map": layout, "wash": wash}
	rng.seed = int(d.dice)
	if not riding:
		drawn.pop_back()                                       # it is laid out again, and comes last again
