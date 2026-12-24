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
var lifts: Array[Lift] = []         ## the platforms that go by themselves, once it lies in a level: "lifts" in its file, [from column, to column, upper row, lower row]


func _init(room_name := "") -> void:
	if room_name == "":                 # whoever makes it fills it (district/tall_room.gd)
		return
	name = room_name
	data = Art.read_json("res://rooms/%s.json" % name.trim_suffix("~")).duplicate(true)      # its own copy: it may be turned round
	if name.ends_with("~"):
		_turn_round()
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
	cells.resize(w * h)
	for y in h:
		var row: String = data.grid[y]
		for x in w:
			cells[y * w + x] = 1 if row[x] == "#" else (2 if row[x] == "=" else 0)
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
func begin() -> Vector2:
	var s: Array = data.get("spawn", [4, left])
	return out(s[0], s[1])


## Builds its half of the wall between two rooms, with the way through.
func wall(on_right: bool) -> void:
	var foot := right if on_right else left
	for k in Level.WALL:
		var x := w - 1 - k if on_right else k
		for y in h:
			cells[y * w + x] = 0 if y >= foot - Level.DOOR and y < foot else 1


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


func _turn_round() -> void:
	var wide := (data.grid[0] as String).length()
	var other := {">": "<", "<": ">", ")": "(", "(": ")"}
	data.grid = data.grid.map(func(row: String) -> String:
		var back := ""
		for x in range(wide - 1, -1, -1):
			back += other.get(row[x], row[x])
		return back)
	data.place += "_flip"
	var l: Variant = data.get("left", -1)
	data.left = data.get("right", -1)
	data.right = l
	data.dry = data.get("dry", []).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0]] + q.slice(2))
	data.lifts = data.get("lifts", []).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0]] + q.slice(2))
	for what: String in ["birds", "leaves"]:
		data[what] = data.get(what, []).map(func(q: Array) -> Array: return [wide - q[0]] + q.slice(1))
	for e: Dictionary in data.get("spots", []):
		e.x = wide - 1 - float(e.x)
		if e.has("dir"):
			e.dir = -float(e.dir)
