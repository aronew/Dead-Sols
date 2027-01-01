class_name Room
extends RefCounted
## One hand-built room, as game/rooms/<name>.json describes it, and where it lies in the level.
## In its grid # is solid, = are boards you can jump up through, and . is air. The top row goes on upwards, the bottom row downwards.
## > is a slanted floor that goes up to the right, < one that goes up to the left: as many of them as stand side by side take one row.
## So >> is a stair, >>>> a gentle slope. ) and ( are the same for boards.
## A name that ends in ~ is the same room the other way round: what was a climb becomes a way down.

var name := ""
var data := {}
var w := 0
var h := 0
var cells := PackedByteArray()      ## 0 air, 1 solid, 2 boards
var soft := PackedByteArray()       ## solid, but a slanted floor leads up over it: whoever comes from the left (1) or the right (2) walks on
var slants: Array = []              ## the slanted floors: from x, y to x, y, and whether they are boards
var at := Vector2i.ZERO             ## where its top left cell lies in the level
var ground := 17                    ## the row that is height 0 of its scenery
var left := -1                      ## the row of the floor in its door on the left, and on the right. -1: there is no door
var right := -1
var folded := false                 ## floors lie over each other in it, and slopes lead from one to the next: "folded" in its file
var doors: Array = []               ## every way out: [0 left or 1 right, the row of its floor, the room behind it or -1: shut]
var crossing := false               ## a shaft between places, put together from pieces: tools/plan/crossing.js
var role := ""                      ## in a district: road, side, find, train, cross
var onward := -1                    ## in a district: the side on which the road to the train leaves it, 0 left, 1 right. -1: it does not come through here
var step := 0.0                     ## in a district: how many places of the road lie before it
var pieces: Array = []              ## scenery that is put into it: [name, the row of its floor, the column where it begins, the lift it goes with or -1]. Such a room is never turned round
var shift := 0.0                    ## so far its pieces have gone to the right: the train leaves
var walled := 0                     ## which of its ends has a wall: 1 left, 2 right
var index := 0
var low: Array = []                 ## its low holes: [from column, to column, the row of their floor]. The cells over that are open one high, and only she gets through, on her knees
var turned := false                 ## it stands the other way round
var lifts: Array[Lift] = []         ## the platforms that go by themselves, once it lies in a level: "lifts" in its file, [from column, to column, upper row, lower row]


## given: what it is like, for a room that has no file of its own.
func _init(room_name := "", given := {}) -> void:
	if room_name == "":                 # whoever makes it fills it (district/tall_room.gd)
		return
	name = room_name
	data = (given if given else Art.read_json("res://rooms/%s.json" % name.trim_suffix("~"))).duplicate(true)      # its own copy: it may be turned round
	data.get_or_add("place", "")
	var flip := name.ends_with("~")
	turned = flip
	if flip:
		_turn_round()
	data.spots = data.get("spots", []).filter(func(e: Dictionary) -> bool: return e.get("turned", flip) == flip)      # some are only taken one way round
	_fill()
	folded = folded or not data.get("lifts", []).is_empty()      # where a lift goes there are two floors


## Reads its data.
func _fill() -> void:
	w = (data.grid[0] as String).length()
	h = data.grid.size()
	ground = int(data.get("ground", 17))
	left = int(data.get("left", -1))
	right = int(data.get("right", -1))
	folded = data.get("folded", false)
	crossing = data.get("crossing", false)
	doors = data.get("doors", []).map(func(d: Array) -> Array: return [int(d[0]), int(d[1]), -1])
	if doors.is_empty():
		doors = [[0, left, -1], [1, right, -1]]
	pieces = data.get("pieces", []).map(func(q: Array) -> Array: return [q[0], float(q[1]), float(q[2]) if q.size() > 2 else 0.0, int(q[3]) if q.size() > 3 else -1])
	cells.resize(w * h)
	for y in h:
		var row: String = data.grid[y]
		for x in w:
			cells[y * w + x] = 1 if row[x] == "#" else (2 if row[x] == "=" else 0)
	low = data.get("low", []).map(func(q: Array) -> Array: return [int(q[0]), int(q[1]), int(q[2])])
	_slant()


func _slant() -> void:
	soft.resize(w * h)
	for y in h:
		var row: String = data.grid[y]
		var from := 0
		for x in range(1, w + 1):
			if x < w and row[x] == row[from]:
				continue
			var sign_ := row[from]
			if sign_ in "><)(":
				var up := sign_ in ">)"                     # to the right
				slants.append([from, y + 1 if up else y, x, y if up else y + 1, sign_ in ")("])
				var way := 1 if up else 2
				for cx in range(from, x):
					if y + 1 < h:
						soft[(y + 1) * w + cx] |= way
				var top := x if up else from - 1            # the floor it leads to
				if top >= 0 and top < w:
					soft[y * w + top] |= way
			from = x


## What is in one cell of the level.
func cell(cx: int, cy: int) -> int:
	cx -= at.x
	cy -= at.y
	if cy >= h:
		return 1
	if cy < 0:
		return 1 if cells[cx] == 1 else 0
	return cells[cy * w + cx]


## A point of the room as a point of the level.
func out(x: float, y: float) -> Vector2:
	return Vector2(x + at.x, y + at.y)


## Where the hero stands when a run begins in it.
## The place it is, whichever way round it stands: "keys" of "keys_01~".
func bare() -> String:
	return name.trim_suffix("~").trim_suffix("_01")


func middle() -> float:
	return at.x + w * 0.5


func begin() -> Vector2:
	var s: Array = data.get("spawn", [4, left] if left >= 0 or right < 0 else [w - 4, right])      # a room with only one door may have it on the right
	return out(s[0], s[1])


## The number of its first door on this side.
func door(side: int) -> int:
	for i in doors.size():
		if doors[i][0] == side:
			return i
	return -1


## art: the wall with this door in it (art/gate..), where the rooms do not simply stand in a row.
func join(d: int, to: int, art := "") -> void:
	doors[d][2] = to
	if art:
		doors[d].append(art)


## It lies in the level now, and so do its lifts.
func set_lifts() -> Array[Lift]:
	lifts.clear()
	for q: Array in data.get("lifts", []):
		var l := Lift.new(at.x + int(q[0]), at.x + int(q[1]) - 1, at.y + float(q[2]), at.y + float(q[3]), q.slice(4).map(func(row: float) -> float: return row + at.y))
		l.road = -1.0 if data.get("up", true) else 1.0
		l.works = not data.get("lifts_off", []).any(func(k: float) -> bool: return int(k) == lifts.size())
		lifts.append(l)
	return lifts


## Builds its half of the wall at one end, with a way through at every door that leads on.
func wall(on_right: bool) -> void:
	walled |= 2 if on_right else 1
	for k in Level.WALL:
		var x := w - 1 - k if on_right else k
		for y in h:
			cells[y * w + x] = 1
		for d: Array in doors:
			if d[0] == int(on_right) and d[2] >= 0:
				for y in range(d[1] - Level.DOOR, d[1]):
					cells[y * w + x] = 0


## How many enemies it takes to fill it, from the number of its floors and how wide they are.
func worth() -> float:
	var floors := 0
	var long := 0
	for y in range(2, h):
		var run := 0
		for x in w + 1:
			if x < w and cells[y * w + x] != 0 and cells[(y - 1) * w + x] != 1 and cells[(y - 2) * w + x] != 1:
				run += 1
				continue
			if run >= 3:
				floors += 1
				long += run
			run = 0
	for s: Array in slants:
		long += s[2] - s[0]
	return 2.0 + 0.55 * floors + long / 30.0


## The low holes, and what goes with them. A hole that is only there the way the room was drawn (1 as its fourth number) is wall now, and with it goes
## what lies behind it and the sign that hangs there.
func _turn_holes(wide: int) -> void:
	var all: Array = data.get("low", [])
	if not all.is_empty():
		data.low = all.filter(func(q: Array) -> bool: return q.size() < 4 or int(q[3]) == 0).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0], q[2]])
		for q: Array in all:
			if q.size() > 3 and int(q[3]) == 1:
				var y := int(q[2]) - 1
				var row: String = data.grid[y]
				data.grid[y] = row.left(wide - int(q[1])) + "#".repeat(int(q[1]) - int(q[0])) + row.substr(wide - int(q[0]))
		if data.low.is_empty():
			data.erase("den")
			data.signs = data.get("signs", []).filter(func(q: Array) -> bool: return not q[0] is String)
	data.signs = data.get("signs", []).filter(func(q: Array) -> bool: return not (q[0] is String and q.size() > 3 and not q[3] is String and int(q[3]) == 1))      # that one too only hangs there the way it was drawn
	if data.has("den"):
		var q: Dictionary = data.den
		q.box = [wide - q.box[1], wide - q.box[0], q.box[2], q.box[3]]
		if q.has("find"):
			q.find = [wide - q.find[0]] + q.find.slice(1)
		q.turned = true
	if data.has("guard"):
		var q: Dictionary = data.guard
		q.x = wide - float(q.x)
		if q.has("home"):
			q.home = [wide - q.home[1], wide - q.home[0]]


## The round signs over its low holes: [the move they show, the point of the level under their middle, whether the figure looks the other way].
func move_signs() -> Array:
	return data.get("signs", []).filter(func(q: Array) -> bool: return q[0] is String).map(func(q: Array) -> Array: return [q[0], out(q[1], q[2]), turned != (q.size() > 3 and q[3] is String and q[3] == "flip")])


func _turn_round() -> void:
	var wide := (data.grid[0] as String).length()
	var other := {">": "<", "<": ">", ")": "(", "(": ")"}
	data.grid = data.grid.map(func(row: String) -> String:
		var back := ""
		for x in range(wide - 1, -1, -1):
			back += other.get(row[x], row[x])
		return back)
	data.place += "_flip"
	data.turned = true
	var l: Variant = data.get("left", -1)
	data.left = data.get("right", -1)
	data.right = l
	data.own_gate = [0, 2, 1, 3][int(data.get("own_gate", 0))]
	data.ridge = data.get("ridge", []).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0]] + q.slice(2))
	for what: String in ["dry", "bare"]:
		if data.has(what):
			data[what] = data[what].map(func(q: Array) -> Array: return [wide - q[1], wide - q[0]] + q.slice(2))
	data.lifts = data.get("lifts", []).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0]] + q.slice(2))
	data.no_ghosts = data.get("no_ghosts", []).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0]] + q.slice(2))
	data.erase("lifts_off")                                    # what is out of order there is the way here
	data.peek = data.get("peek", []).filter(func(q: Array) -> bool: return q.size() < 5).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0], q[2], q[3]])
	for what: String in ["find", "port", "train"]:
		if data.has(what):
			var q: Array = data[what]
			data[what] = [wide - q[1], wide - q[0]] if what == "train" else [wide - q[0]] + q.slice(1)
	_turn_holes(wide)
	if data.has("secret"):
		var q: Dictionary = data.secret
		q.box = [wide - q.box[1], wide - q.box[0], q.box[2], q.box[3]]
		for what: String in ["mouth", "perch", "find", "nest", "lookout"]:
			if q.has(what):
				q[what] = [wide - q[what][0]] + q[what].slice(1)
		q.turned = true
	data.signs = data.get("signs", []).map(func(q: Array) -> Array: return [q[0], wide - q[1]] + q.slice(2) if q[0] is String else [wide - q[0], q[1], {"left": "right", "right": "left"}.get(q[2], q[2]), 1 - int(q[3])])
	for what: String in ["birds", "leaves"]:
		data[what] = data.get(what, []).map(func(q: Array) -> Array: return [wide - q[0]] + q.slice(1))
	for e: Dictionary in data.get("spots", []):
		e.x = wide - 1 - float(e.x)
		if e.has("dir"):
			e.dir = -float(e.dir)
		if e.has("post"):
			e.post = wide - 1 - float(e.post)
		if e.has("keeps"):
			e.keeps = [wide - float(e.keeps[1]), wide - float(e.keeps[0])]
