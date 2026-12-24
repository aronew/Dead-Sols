class_name TallRoom
extends Room
## A hand-built room with three heights: below, the street and the roofs. tools/district/ draws and checks them, and puts them into
## game/districts/<name>.json. On both sides it has a door at each height, always in the same rows, so any room fits next to any other.

const FLOORS := [47, 34, 15]          ## the row of the floor in its doors: below, on the street, on the roofs
enum { SKY, FRONT, INSIDE, BELOW }    ## what lies behind a cell: the open sky, a house front, the wall of a room, the wall of a cellar
enum { SHUT, OPEN, FROM_RIGHT, FROM_LEFT }      ## what is in a door: a wall, nothing, or a shutter that opens from one side

var zone := PackedByteArray()         ## of every cell, what lies behind it
var hue := ""                         ## the colour of its walls, so one knows where one has been
var gates: Array = [[SHUT, SHUT, SHUT], [SHUT, SHUT, SHUT]]      ## its three doors on the left, and on the right


func _init(room_name: String, what: Dictionary) -> void:
	super()
	name = room_name
	data = what
	hue = data.get("hue", "a")
	_fill()
	left = FLOORS[1]                                  # all of them lie at the same height
	right = FLOORS[1]
	zone.resize(w * h)
	for y in h:
		var row: String = data.zone[y]
		for x in w:
			zone[y * w + x] = "ofib".find(row[x])


## Builds its half of the wall on a joint, with the ways through that this run has. Over an open roof there is only sky.
func wall(on_right: bool) -> void:
	var state: Array = gates[int(on_right)]
	for k in Level.WALL:
		var x := w - 1 - k if on_right else k
		for y in h:
			cells[y * w + x] = 0 if clear(state, y) else 1


static func clear(state: Array, y: int) -> bool:
	return (y < FLOORS[2] and state[2] == OPEN) or in_door(state, y, [OPEN])


static func in_door(state: Array, y: int, how: Array) -> bool:
	for l in 3:
		if state[l] in how and y >= FLOORS[l] - Level.DOOR and y < FLOORS[l]:
			return true
	return false


func begin() -> Vector2:
	return out(data.spawn[0], data.spawn[1])
