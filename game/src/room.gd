class_name Room
extends RefCounted
## One hand-built room, as game/rooms/<name>.json describes it, and where it lies in the level.
## In its grid # is solid, = are boards you can jump up through, and . is air. The top row goes on upwards, the bottom row downwards.
## A name that ends in ~ is the same room the other way round: what was a climb becomes a way down.

var name := ""
var data := {}
var w := 0
var h := 0
var cells := PackedByteArray()      ## 0 air, 1 solid, 2 boards
var at := Vector2i.ZERO             ## where its top left cell lies in the level
var ground := 17                    ## the row that is height 0 of its scenery
var left := -1                      ## the row of the floor in its door on the left, and on the right. -1: there is no door
var right := -1


func _init(room_name: String) -> void:
	name = room_name
	data = Art.read_json("res://rooms/%s.json" % name.trim_suffix("~")).duplicate(true)      # its own copy: it may be turned round
	if name.ends_with("~"):
		_turn_round()
	w = (data.grid[0] as String).length()
	h = data.grid.size()
	ground = int(data.get("ground", 17))
	left = int(data.get("left", -1))
	right = int(data.get("right", -1))
	cells.resize(w * h)
	for y in h:
		var row: String = data.grid[y]
		for x in w:
			cells[y * w + x] = 1 if row[x] == "#" else (2 if row[x] == "=" else 0)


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
	return 2.0 + 0.55 * floors + long / 30.0


func _turn_round() -> void:
	var wide := (data.grid[0] as String).length()
	data.grid = data.grid.map(func(row: String) -> String: return row.reverse())
	data.place += "_flip"
	var l: Variant = data.get("left", -1)
	data.left = data.get("right", -1)
	data.right = l
	data.wet = data.get("wet", []).map(func(q: Array) -> Array: return [wide - q[1], wide - q[0]] + q.slice(2))
	data.birds = data.get("birds", []).map(func(q: Array) -> Array: return [wide - q[0]] + q.slice(1))
	for e: Dictionary in data.get("spots", []):
		e.x = wide - 1 - float(e.x)
		if e.has("dir"):
			e.dir = -float(e.dir)
