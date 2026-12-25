class_name TallLevel
extends Level
## A district: tall rooms side by side. What a flat level does not have: lifts that carry her, shutters that open from one side, and
## a map of what lies behind every cell. Its lifts are floors for the hero only. The enemies, and all blood, ask for the ground without them.

const TOP := -6.0                     ## the first and the last row the picture may show
const BOTTOM := 54.0

var still := Level.new()              ## the same ground without its lifts
var folk := Folk.new()                ## and as the enemies know it
var lifts: Array[Lift] = []
var shutters: Array[Shutter] = []
var chests: Array[Chest] = []
var trains: Array[Rect2i] = []        ## the inside of the carriages: dry, with a roof and an end
var h := 54
## For drawing, a byte for every cell of the level:
var ground := PackedByteArray()       ## 0 air, 1 solid, 2 boards. A shutter counts as air: it is drawn by itself
var zones := PackedByteArray()        ## what lies behind it
var lean := PackedByteArray()         ## a slanted floor: 1 up to the right, 2 up to the left, and 3, 4 the same of boards
var doors := PackedByteArray()        ## 1: in a way through a wall between two rooms
var showers := PackedByteArray()      ## 1: the rain gets here. It comes from the right, a little, and boards do not stop it


func clear() -> void:
	super()
	tall = true
	still = Level.new()
	still.tall = true
	folk = Folk.new()
	folk.tall = true
	lifts.clear()
	shutters.clear()
	chests.clear()
	trains.clear()


## All rooms are there: finds what belongs to more than one of them.
func finish() -> void:
	for cx: int in slants:
		still.slants[cx] = (slants[cx] as Array).duplicate()
	for l: Level in [still, folk]:
		l.rooms = rooms
		l.owner = owner
		l.columns = columns
		l.w = w
		l.slants = still.slants
	ground.resize(w * h)
	zones.resize(w * h)
	lean.resize(w * h)
	lean.fill(0)
	doors.resize(w * h)
	doors.fill(0)
	for i in rooms.size():
		var r: TallRoom = rooms[i]
		for y in h:
			var row: String = r.data.grid[y]
			for x in r.w:
				var k := y * w + r.at.x + x
				ground[k] = r.cells[y * r.w + x]
				zones[k] = r.zone[y * r.w + x]
				lean[k] = "><)(".find(row[x]) + 1
		for q: Array in r.data.get("lifts", []):
			var l := Lift.new(r.at.x + int(q[0]), r.at.x + int(q[1]), float(q[2]), float(q[3]))
			lifts.append(l)
			for cx in range(l.x0, l.x1 + 1):
				slants.get_or_add(cx, []).append(l.slab)
		if i > 0:
			_joint(r)
	showers.resize(w * h)
	showers.fill(0)
	for from in w + 8:
		for y in h:
			var x := floori(from + 0.5 - (y + 1) * 0.085)
			if x >= 0 and x < w:
				if ground[y * w + x] == 1:
					break
				showers[y * w + x] = 1


## The three doors between a room and the one before it.
func _joint(r: TallRoom) -> void:
	var state: Array = r.gates[0]
	for x in range(r.at.x - WALL, r.at.x + WALL):
		for y in h:
			if TallRoom.in_door(state, y, [TallRoom.OPEN, TallRoom.FROM_RIGHT, TallRoom.FROM_LEFT]) and not (state[2] == TallRoom.OPEN and y < TallRoom.FLOORS[2]):
				doors[y * w + x] = 1
				ground[y * w + x] = 0
	for l in 3:
		if state[l] > TallRoom.OPEN:
			shutters.append(Shutter.new(r.at.x - WALL, r.at.x + WALL - 1, TallRoom.FLOORS[l], 1 if state[l] == TallRoom.FROM_RIGHT else -1))


## A carriage stands here: inside, these cells are free. Over them is its roof, and its end is on the right, or on the left.
func put_train(inside: Rect2i, end_right: bool) -> void:
	trains.append(inside)
	for x in range(inside.position.x, inside.end.x):
		_make(x, inside.position.y - 1, 1)
	for y in range(inside.position.y - 1, inside.end.y):
		_make(inside.end.x if end_right else inside.position.x - 1, y, 1)
	if end_right:
		folk.gate = Rect2i(inside.position, Vector2i(1, inside.size.y))


func _make(x: int, y: int, what: int) -> void:
	if x < 0 or x >= w:
		return
	var r := rooms[owner[x]]
	r.cells[y * r.w + x - r.at.x] = what


## The shutter is up: the way is free for good.
func open(s: Shutter) -> void:
	for x in range(s.x0, s.x1 + 1):
		var r := rooms[owner[x]]
		for y in range(s.foot - DOOR, s.foot):
			r.cells[y * r.w + x - r.at.x] = 0


## Boards she can drop through. A lift that stands on the floor is none.
func on_boards(p: Vector2) -> bool:
	return super(p) and not solid(floori(p.x), roundi(p.y))


func zone_at(cx: int, cy: int) -> int:
	return zones[clampi(cy, 0, h - 1) * w + clampi(cx, 0, w - 1)]


## Is there the open sky over this spot?
func outside(cx: int, cy: int) -> bool:
	for t in trains:
		if t.grow_side(SIDE_TOP, 1).has_point(Vector2i(cx, cy)):
			return false
	return zone_at(cx, cy) <= TallRoom.FRONT and doors[clampi(cy, 0, h - 1) * w + clampi(cx, 0, w - 1)] == 0


## And does the rain get here?
func rained(cx: int, cy: int) -> bool:
	return showers[clampi(cy, 0, h - 1) * w + clampi(cx, 0, w - 1)] == 1 and outside(cx, cy)


## Water stands on the floor wherever it rains, and in the canal.
func wet(spot: Vector2) -> bool:
	var cx := floori(spot.x)
	if outside(cx, floori(spot.y - 0.5)):
		return true
	var r := rooms[owner[clampi(cx, 0, w - 1)]]
	for q: Array in r.data.get("water", []):
		if cx - r.at.x >= q[0] and cx - r.at.x <= q[1] and absf(spot.y - q[2]) < 0.6:
			return true
	return false


func limits(_p: Vector2) -> Vector2:
	return Vector2(TOP, BOTTOM)
