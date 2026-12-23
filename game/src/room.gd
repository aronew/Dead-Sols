class_name Room
extends RefCounted
## What the hero can stand on, bump into and see through: a grid of cells. The scenery is modelled around the same grid.

var grid: PackedStringArray
var w := 0
var h := 0
var data := {}
var place: Place


func open(room_name: String, scenery: Place) -> void:
	data = Art.read_json("res://rooms/%s.json" % room_name)
	grid = PackedStringArray(data.grid)
	w = grid[0].length()
	h = grid.size()
	place = scenery


func solid(cx: int, cy: int) -> bool:
	if cx < 0 or cx >= w:
		return true
	if cy < 0:
		return grid[0][cx] == "#"
	if cy >= h:
		return true
	return grid[cy][cx] == "#"


func one_way(cx: int, cy: int) -> bool:
	return cx >= 0 and cx < w and cy >= 0 and cy < h and grid[cy][cx] == "="


## First floor at or below y (solid or one-way), or h.
func floor_below(x: float, y: float) -> float:
	var cx := int(floorf(x))
	for cy in range(int(ceilf(y - 0.02)), h + 1):
		if solid(cx, cy) or one_way(cx, cy):
			return cy
	return h


## Clear line of sight through solid cells.
func sees(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) * 2.0) + 1
	for i in range(1, n):
		var p := a.lerp(b, float(i) / n)
		if solid(int(floorf(p.x)), int(floorf(p.y))):
			return false
	return true


## Is there water on the floor at this spot?
func wet(at: Vector2) -> bool:
	for r: Array in data.get("wet", []):
		if at.x >= float(r[0]) and at.x < float(r[1]):
			return true
	return false
