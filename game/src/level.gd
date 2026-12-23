class_name Level
extends RefCounted
## The ground of a run: hand-built rooms side by side, joined at their doors. Everybody who walks, flies or shoots asks here.
## A thick wall stands on every joint, with a way through at the height of the two doors. Every room keeps the same space free
## for it, so any room fits next to any other.

const WALL := 2                     ## half as wide as such a wall, in cells
const DOOR := 4                     ## how high the way through it is
const BLEND := 9.0                  ## so far from a joint the limits of the camera pass from one room to the other

var rooms: Array[Room] = []
var owner := PackedInt32Array()     ## which room each column belongs to
var w := 0


func clear() -> void:
	rooms.clear()
	owner.clear()
	w = 0


## Puts a room at the end, its door on the left against the last door on the right.
func add(r: Room) -> void:
	r.at = Vector2i.ZERO
	if not rooms.is_empty():
		var b: Room = rooms[-1]
		r.at = Vector2i(w, b.at.y + b.right - r.left)
		b.wall(true)
		r.wall(false)
	for x in r.w:
		owner.append(rooms.size())
	rooms.append(r)
	w = owner.size()


func room_at(x: float) -> int:
	return owner[clampi(int(floorf(x)), 0, w - 1)]


func solid(cx: int, cy: int) -> bool:
	return cx < 0 or cx >= w or rooms[owner[cx]].cell(cx, cy) == 1


func one_way(cx: int, cy: int) -> bool:
	return cx >= 0 and cx < w and rooms[owner[cx]].cell(cx, cy) == 2


## First floor at or below y, solid or boards.
func floor_below(x: float, y: float) -> float:
	var cx := clampi(int(floorf(x)), 0, w - 1)
	var r := rooms[owner[cx]]
	var cy := int(ceilf(y - 0.02))
	while cy < r.at.y + r.h and r.cell(cx, cy) == 0:
		cy += 1
	return cy


## Clear line of sight through solid cells.
func sees(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) * 2.0) + 1
	for i in range(1, n):
		var p := a.lerp(b, float(i) / n)
		if solid(int(floorf(p.x)), int(floorf(p.y))):
			return false
	return true


## Is there water on the floor at this spot? It is wet everywhere but in the doors, and where a room says "dry": from x, to x, and if it
## matters, from row, to row.
func wet(spot: Vector2) -> bool:
	var i := room_at(spot.x)
	var r := rooms[i]
	var p := spot - Vector2(r.at)
	if (i > 0 and p.x < WALL + 0.25) or (i < rooms.size() - 1 and p.x > r.w - WALL - 0.25):
		return false
	for q: Array in r.data.get("dry", []):
		if p.x >= q[0] and p.x < q[1] and (q.size() < 4 or (p.y >= q[2] - 0.1 and p.y <= q[3] + 0.1)):
			return false
	return true


## The first and the last row the picture may show near x. Between two rooms they pass from the one to the other.
func limits(x: float) -> Vector2:
	var i := room_at(x)
	var r := rooms[i]
	var here := _limits(r)
	if i > 0 and x - r.at.x < BLEND:
		return _limits(rooms[i - 1]).lerp(here, 0.5 + 0.5 * smoothstep(0.0, BLEND, x - r.at.x))
	if i < rooms.size() - 1 and r.at.x + r.w - x < BLEND:
		return _limits(rooms[i + 1]).lerp(here, 0.5 + 0.5 * smoothstep(0.0, BLEND, r.at.x + r.w - x))
	return here


func _limits(r: Room) -> Vector2:
	return Vector2(r.at.y + float(r.data.get("cam_top", -3.0)), r.at.y + float(r.data.get("cam_bottom", r.h)))
