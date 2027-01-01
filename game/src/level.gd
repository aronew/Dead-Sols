class_name Level
extends RefCounted
## The ground of a run: hand-built rooms side by side, joined at their doors. Everybody who walks, flies or shoots asks here.
## A thick wall stands on every joint, with a way through at the height of the two doors. Every room keeps the same space free
## for it, so any room fits next to any other.

const WALL := 2                     ## half as wide as such a wall, in cells
const DOOR := 4                     ## how high the way through it is
const BLEND := 9.0                  ## so far from a joint the limits of the camera pass from one room to the other
const SIGN := 2.2                     ## so far beyond a joint the sign over its door reaches
const SILL := 0.86                  ## how deep the sill of a door reaches under its floor (art/blender/pier.py)
const REACH := 42.0                 ## so far over its floor the wall of a door goes up as one piece
const FACES := {"park": "", "tank": "_b", "fest": "_c"}      ## what the walls of a crossing are made of: the concrete of the city, a house of brick (b), one of plaster (c)
const STOREY := 16                  ## in the grid: here floors lie over each other, and reach further to the front than elsewhere (see drawn_at)
const EDGE := Scenery.FAR / (Scenery.FAR - 1.62)      ## how much further from the middle of the picture the front edge of a floor lies than its middle

var rooms: Array[Room] = []
var columns := {}                   ## column -> the rooms over each other in it, from the top down
var owner := PackedInt32Array()     ## which room each column belongs to, as long as they stand in a row (district/tall_level.gd asks)
var slants := {}                    ## column -> the slanted floors over it: from x, y to x, y, boards or not
var w := 0
var rows := 0
var grid := PackedByteArray()       ## the ground of a whole district as one piece, w wide and that many rows high: see bake
var gates: Array[Gate] = []         ## the walls between the rooms
var stands := {}                    ## the cells in which a wall of light stands right now (wall.gd): solid for everybody, as long as it stands
var shut := {}                      ## the cells of a hidden room (secret.gd): solid for all who ask this level. She, what she throws and what flies off anybody ask others (Main.hers, bare)
var holes: Array[Dictionary] = []   ## the low holes: from column x0 to x1 (not included) over the floor row they are open one cell high. Only she gets through, on her knees
var past := Vector2i.ZERO           ## a map may leave its left end open (Run.lay): as far as this column nobody stands there. But over this row blood, splinters and her shots fly on, out of the picture
var hers := false                   ## this is the ground as she knows it, and as her shots do (follow)
var tall := false                   ## several floors lie over each other everywhere, not only in the rooms that say so


## A piece of the thick wall on a joint: which one (art/gate..), its column, the row of the floor that goes through it, and from which row to which it is seen.
class Gate:
	var art := "gate"
	var x := 0
	var row := 0
	var from := -INF
	var to := INF
	func _init(art_: String, x_: int, row_: int, from_ := -INF, to_ := INF) -> void:
		art = art_
		x = x_
		row = row_
		from = from_
		to = to_


func clear() -> void:
	owner.clear()
	rooms.clear()
	columns.clear()
	slants.clear()
	gates.clear()
	stands.clear()
	shut.clear()
	holes.clear()
	grid = PackedByteArray()
	w = 0
	rows = 0
	past = Vector2i.ZERO
	tall = false


## Puts a room at the end, its door on the left against the last door on the right.
func add(r: Room) -> void:
	r.at = Vector2i.ZERO
	if not rooms.is_empty():
		var b: Room = rooms[-1]
		r.at = Vector2i(w, b.at.y + b.right - r.left)
		b.join(b.door(1), rooms.size())
		r.join(r.door(0), rooms.size() - 1)
		b.wall(true)
		r.wall(false)
		if not (built(b, 1) or built(r, 0)):
			gates.append(Gate.new("gate_on" if r.data.has("train") and not Scenery.has_gate(Place.area) else "gate", w, r.at.y + r.left))      # over the way to a train there is one on the sign
	put(r)
	for cx in r.w:
		owner.append(rooms.size() - 1)


## Puts a room where it says it lies.
func put(r: Room) -> void:
	var i := rooms.size()
	r.index = i
	rooms.append(r)
	w = maxi(w, r.at.x + r.w)
	for cx in range(r.at.x, r.at.x + r.w):
		var l: Array = columns.get_or_add(cx, [])
		l.append(r)
		if l.size() > 1:
			l.sort_custom(func(a: Room, b: Room) -> bool: return a.at.y < b.at.y)
	for s: Array in r.slants:
		for cx in range(s[0], s[2]):
			slants.get_or_add(cx + r.at.x, []).append([float(s[0] + r.at.x), float(s[1] + r.at.y), float(s[2] + r.at.x), float(s[3] + r.at.y), s[4]])
	for q: Array in r.low:
		holes.append({x0 = float(q[0] + r.at.x), x1 = float(q[1] + r.at.x), row = float(q[2] + r.at.y), room = i})
		for cx in range(q[0], q[1]):                          # to everybody else it is a wall
			shut[Vector2i(cx + r.at.x, q[2] - 1 + r.at.y)] = true


## A district is complete: its rooms are joined and have their walls. From now on nobody has to ask a room what lies in one of its cells.
func bake() -> void:
	tall = true
	rows = 0
	for r in rooms:
		rows = maxi(rows, r.at.y + r.h)
	grid.resize(w * rows)
	grid.fill(1)
	for r in rooms:
		var storey := STOREY if r.folded or r.crossing else 0
		for x in r.w:
			for y in r.h:
				grid[(y + r.at.y) * w + x + r.at.x] = r.cells[y * r.w + x] | r.soft[y * r.w + x] << 2 | storey
			if r.cells[x] != 1:                                # over its top row there is air, as far as the room above it
				var y := r.at.y - 1
				while y >= 0 and of(x + r.at.x, y) == r:
					grid[y * w + x + r.at.x] = storey
					y -= 1
	_gates()
	_signs()


## Has this room a gate of its own at this end (0 left, 1 right), as part of its place? "own_gate" in its file: 1 left, 2 right. Then the wall of the
## city does not stand there, and the place goes on as far as that wall would have. Only in a plain row of rooms, not at a crossing.
func built(r: Room, side: int) -> bool:
	return not tall and int(r.data.get("own_gate", 0)) & (2 if side == 1 else 1) != 0


## The walls on the joints of a district. Where doors lie over each other the wall of the lower one goes up to the sill of the upper one.
func _gates() -> void:
	for r in rooms:
		var face: String = FACES.get((r.pieces[0][0] as String).get_slice("_", 0), "") if r.crossing else ""
		for side in 2:
			var x := r.at.x + (r.w if side == 1 else 0)
			var l: Array = []
			var ends := _limits(r)
			for d: Array in r.doors:
				if d[0] != side or d[2] < 0:
					continue
				var to := rooms[d[2]]
				if not r.crossing and (to.crossing or side == 0):      # the crossing has the walls, or of two places the left one
					continue
				var other := _limits(to)
				ends = Vector2(minf(ends.x, other.x), maxf(ends.y, other.y))
				var art: String = d[3] if d.size() > 3 else "gate_side"
				var turned := "_flip" if art.ends_with("_flip") else ""
				var leads := to if r.crossing or to.role == "find" else r      # what one finds behind it
				l.append([r.at.y + int(d[1]), art.trim_suffix("_flip") + face + turned, "hint_" + (leads.data.place as String).trim_suffix("_flip") if art == "gate_side" else ""])
			if l.is_empty() and not r.crossing and not r.doors.any(func(d: Array) -> bool: return d[0] == side and d[1] >= 0 and d[2] < 0):
				continue                                       # an end without a door: the place closes itself off
			if l.is_empty() and not r.walled & (side + 1):
				continue                                       # nor where the map leaves it open (Run.lay)
			ends += Vector2(-0.5, 0.5)                     # no further than its own places see: more would stick out in the picture of another one
			l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
			if l.is_empty():
				gates.append(Gate.new("gate_wall" + face, x, r.at.y + r.ground, ends.x, ends.y))
			for k in l.size():
				var up: float = ends.x if k == 0 else l[k - 1][0] + SILL
				if l[k][0] - up > REACH:                         # so high up that piece does not go: the rest is plain wall
					gates.append(Gate.new("gate_wall" + face, x, l[k][0] - int(REACH) - 60, up, l[k][0] - REACH))
					up = l[k][0] - REACH
				var down: float = ends.y if k == l.size() - 1 else l[k][0] + SILL
				gates.append(Gate.new(l[k][1], x, l[k][0], up, down))
				if l[k][2]:                                      # over a gate that leads aside hangs a round sign with a picture of what is there
					gates.append(Gate.new(l[k][2], x, l[k][0], up, down))


## Where the road turns inside a place, a board with a train and an arrow stands on its floor. The place says where: "signs" in its file, [column, row,
## which way it points, the side on which the road has to leave]. So a place says nothing in a run without a district, or beside the road.
func _signs() -> void:
	for r in rooms:
		for q: Array in r.data.get("signs", []):
			if not q[0] is String and r.onward == int(q[3]):
				gates.append(Gate.new("sign_%s" % q[2], r.at.x + int(q[0]), r.at.y + int(q[1])))


## The room a cell belongs to. Above a room its top row goes on, up to the ground of the one that lies over it.
func of(cx: int, cy: int) -> Room:
	var l: Array = columns.get(cx, [])
	for r: Room in l:
		if cy < r.at.y + r.h:
			return r
	return l[-1] if l.size() > 0 else null


## This is the ground of another level as the hero knows it: the same rooms, and in them their lifts, as floors of boards that
## move. Everybody else asks the other one and only knows the empty shaft: at its edge nobody can be pushed any further (Mob.step_x).
## bare: neither lifts nor walls of light. So ask blood, splinters and birds: nothing of them stays hanging in the air when such a wall is gone.
func follow(l: Level, bare := false) -> void:
	if not bare:
		stands = l.stands
	rooms = l.rooms
	columns = l.columns
	w = l.w
	rows = l.rows
	grid = l.grid
	past = l.past
	hers = not bare
	if bare and past.y > 0:                                   # they would burst in the open air, and so close to the edge of the picture that is seen
		grid = grid.duplicate()
	for y in past.y if bare else 0:
		for x in past.x:
			grid[y * w + x] = grid[y * w + past.x - 1] & STOREY
	tall = l.tall
	holes = l.holes
	slants = l.slants if bare else l.slants.duplicate()
	for r in rooms if not bare else []:
		for q in r.lifts:
			for cx in range(q.x0, q.x1 + 1):
				slants[cx] = slants.get(cx, []) + [q.slab]


## Do several floors lie over each other here? Then a slope only matters to those near it.
func folds(x: float) -> bool:
	return tall or (columns.has(int(floorf(x))) and columns[int(floorf(x))][0].folded)


## Where floors lie over each other one looks up at those over the middle of the picture: their front edge hides whatever is behind it.
## So all who are up there are drawn at that edge. x, y: where they are, eye: the row in the middle of the picture.
func drawn_at(x: float, y: float, eye: float) -> float:
	if y >= eye or _tiled(x, y):
		return y
	var storeys := folds(x) if grid.is_empty() else grid[clampi(int(floorf(y - 0.1)), 0, rows - 1) * w + clampi(int(floorf(x)), 0, w - 1)] & STOREY > 0
	return minf(y, eye + (y - eye) * EDGE) if storeys else y


## A roof of tiles ("ridge" in the room's file) falls away to the front: whoever stands on it stands on its middle, also seen from below.
func _tiled(x: float, y: float) -> bool:
	for r in rooms:
		for q: Array in r.data.get("ridge", []):
			if x > r.at.x + q[0] and x < r.at.x + q[1] and y > r.at.y + q[2] and y < r.at.y + q[3]:
				return true
	return false


## The low hole that somebody with the feet at p is under, wide to either side of them. {}: none.
func hole_at(p: Vector2, wide := 0.0) -> Dictionary:
	for q in holes:
		if absf(p.y - q.row) < 0.05 and p.x + wide > q.x0 and p.x - wide < q.x1:
			return q
	return {}


## The low hole whose edge lies ahead on this floor, no further than that from here, with nothing in between. {}: none. p: a point of the floor.
func hole_ahead(p: Vector2, way: float, far: float) -> Dictionary:
	for q in holes:
		var off: float = (q.x0 - p.x if way > 0.0 else p.x - q.x1)
		if absf(p.y - q.row) > 0.05 or off < -0.01 or off > far:
			continue
		var clear_ := true
		for cx in range(floori(p.x if way > 0.0 else q.x1), floori(q.x0 if way > 0.0 else p.x) + int(way < 0.0)):
			clear_ = clear_ and not solid(cx, int(q.row) - 1) and not solid(cx, int(q.row) - 2) and (solid(cx, int(q.row)) or one_way(cx, int(q.row)))
		if clear_:
			return q
	return {}


func room_at(p: Vector2) -> int:
	var r := of(clampi(int(floorf(p.x)), 0, w - 1), int(floorf(p.y - 0.1)))
	return r.index if r else 0


func solid(cx: int, cy: int) -> bool:
	if (not stands.is_empty() and stands.has(Vector2i(cx, cy))) or (not shut.is_empty() and shut.has(Vector2i(cx, cy))):
		return true
	if not grid.is_empty():
		return cx < 0 or cx >= w or cy >= rows or grid[maxi(cy, 0) * w + cx] & 3 == 1
	var r := of(cx, cy)
	return r == null or r.cell(cx, cy) == 1


func one_way(cx: int, cy: int) -> bool:
	if not grid.is_empty():
		return cx >= 0 and cx < w and cy >= 0 and cy < rows and grid[cy * w + cx] & 3 == 2
	var r := of(cx, cy)
	return r != null and r.cell(cx, cy) == 2


## Does this cell stop somebody who comes this way, 1 to the right and -1 to the left? Under a slanted floor it does not, but where floors
## lie over each other only for who is up there on that floor, with the feet at p: nobody slips into the end of a floor from below, or
## while dropping through the stairs that lead to it. low: how far under that floor the stairs may still be there; the wider somebody is, the more.
func blocks(cx: int, cy: int, way: int, p := Vector2(0, -INF), drop := -INF, low := 0.3) -> bool:
	if not solid(cx, cy):
		return false
	if (not stands.is_empty() and stands.has(Vector2i(cx, cy))) or (not shut.is_empty() and shut.has(Vector2i(cx, cy))):
		return true
	if not grid.is_empty():
		return cx < 0 or cx >= w or cy < 0 or cy >= rows or (grid[cy * w + cx] >> 2) & (1 if way > 0 else 2) == 0 or (p.y > cy + 0.02 and not _carries(p, cy, drop, low))
	var r := of(cx, cy)
	if r == null or (p.y > cy + 0.02 and folds(cx) and not _carries(p, cy, drop, low)):
		return true
	cy -= r.at.y
	return cy < 0 or cy >= r.h or (r.soft[cy * r.w + cx - r.at.x] & (1 if way > 0 else 2)) == 0


## Is there a slanted floor under these feet that goes over into the floor of row cy?
func _carries(p: Vector2, cy: int, drop: float, low: float) -> bool:
	for s: Array in slants.get(int(floorf(p.x)), []):
		var y := _high(s, p.x)
		if y < cy + low and p.y < y + 0.05 and (not s[4] or y > drop):
			return true
	return false


## First floor at or below y, solid or boards.
func floor_below(x: float, y: float) -> float:
	var cx := clampi(int(floorf(x)), 0, w - 1)
	var cy := int(ceilf(y - 0.02))
	for k in 7 if not stands.is_empty() else 0:               # the top of a wall of light, if she comes down on it
		if stands.has(Vector2i(cx, cy + k)):
			return float(cy + k)
		if solid(cx, cy + k) or one_way(cx, cy + k):
			break
	if not grid.is_empty():
		cy = maxi(cy, 0)
		while cy < rows and grid[cy * w + cx] & 3 == 0:
			cy += 1
		return minf(cy, slant(x, y - 0.02, cy)) if slants.has(cx) else float(cy)
	if not is_finite(y):                                    # something that was thrown out of the world: it would look for its floor for ever
		return INF
	var r := of(cx, cy)
	if r == null:
		return float(cy)
	while cy < r.at.y + r.h and r.cell(cx, cy) == 0:
		cy += 1
	return minf(cy, slant(x, y - 0.02, cy)) if slants.has(cx) else float(cy)


# ------------------------------------------------------------------ stairs and slopes: straight lines, whatever steps are drawn on them
## Is there a slanted floor in this column?
func sloped(p: Vector2) -> bool:
	var cx := int(floorf(p.x))
	if not slants.has(cx) or not folds(p.x):
		return slants.has(cx)
	for s: Array in slants[cx]:
		if p.y > minf(s[1], s[3]) - 1.2 and p.y < maxf(s[1], s[3]) + 1.2:
			return true
	return false


static func _high(s: Array, x: float) -> float:
	return s[1] + (s[3] - s[1]) * (x - s[0]) / (s[2] - s[0])


## The height of the highest slanted floor at x that lies between these two. INF: there is none. Boards only count below drop.
func slant(x: float, from: float, to: float, drop := -INF) -> float:
	var best := INF
	for s: Array in slants.get(int(floorf(x)), []):
		var y := _high(s, x)
		if y >= from and y <= to and y < best and (not s[4] or y > drop):
			best = y
	return best


## Where the floor goes on at x for somebody who stands at p, up or down by no more than reach. INF: nowhere.
## Where two floors part it is the upper one. With low set it is the lower one, and stairs of boards that lead up from a level floor stay unused.
func path(p: Vector2, x: float, reach: float, low := false) -> float:
	var cx := int(floorf(x))
	var cy := roundi(p.y)
	var flat := absf(cy - p.y) <= reach and (solid(cx, cy) or one_way(cx, cy))
	var best := INF
	for s: Array in slants.get(cx, []):
		var y := _high(s, x)
		if absf(y - p.y) > reach or (best < INF and (y < best if low else y > best)):
			continue
		if s[4] and p.x > s[0] and p.x < s[2] and _high(s, p.x) < p.y - 0.02:      # stairs that lead up overhead
			continue
		if low and flat and s[4] and y < p.y:
			continue
		best = y
	if best < INF:
		return best
	return float(cy) if flat else INF


## Is there a floor to walk on at x, for somebody who stands at p?
## Half a cell at a time along the ground: a wide body looks past the foot of the stairs it stands on, where the floor lies in another row.
func goes_on(p: Vector2, x: float) -> bool:
	var from := p.x
	var steps := maxi(ceili(absf(x - from) / 0.5), 1)
	for k in range(1, steps + 1):
		var at := lerpf(from, x, float(k) / steps)
		p.y = path(p, at, 0.52)
		if p.y == INF:
			return false
		p.x = at
	return true


## Does somebody stand on stairs of boards here, with nothing solid under them? A lift is such a floor too, but not while it stands on the ground.
func on_boards(p: Vector2) -> bool:
	for s: Array in slants.get(int(floorf(p.x)), []):
		if s[4] and absf(_high(s, p.x) - p.y) < 0.05 and not (s[1] == s[3] and solid(floori(p.x), roundi(p.y))):
			return true
	return false


## How steep the floor is under somebody's feet: 0.5 goes down to the right, one cell on two.
func steep(p: Vector2) -> float:
	for s: Array in slants.get(int(floorf(p.x)), []):
		if absf(_high(s, p.x) - p.y) < 0.05:
			return (s[3] - s[1]) / (s[2] - s[0])
	return 0.0


## The slanted floor that something meets on its way from a to b: its height there. INF: none.
func meets(a: Vector2, b: Vector2) -> float:
	var best := INF
	for s: Array in slants.get(int(floorf(b.x)), []):
		var y := _high(s, b.x)
		if b.y >= y and y < best and (a.y <= _high(s, a.x) + 0.02 or (not s[4] and b.y < y + 1.0)):
			best = y
	return best


## Is this point in the ground?
func inside(p: Vector2) -> bool:
	if solid(int(floorf(p.x)), int(floorf(p.y))):
		return true
	for s: Array in slants.get(int(floorf(p.x)), []):
		var y := _high(s, p.x)
		if not s[4] and p.y > y and p.y < y + 1.0:
			return true
	return false


## For a point deep in the ground under a slope: the height of the slope. INF: it is not in there.
func out_of(p: Vector2) -> float:
	var cx := int(floorf(p.x))
	for s: Array in slants.get(cx, []):
		var y := _high(s, p.x)
		if s[4] or p.y < y + 0.05:
			continue
		var free := false
		for cy in range(int(minf(s[1], s[3])) + 1, int(floorf(p.y - 0.05)) + 1):
			free = free or not solid(cx, cy)
		if not free:
			return y
	return INF


## Clear line of sight through solid cells.
func sees(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) * 2.0) + 1
	for i in range(1, n):
		var p := a.lerp(b, float(i) / n)
		if solid(int(floorf(p.x)), int(floorf(p.y))):
			return false
	return true


## Does it stop something straight at this point? What she shoots flies on where nobody goes (past).
func stops(p: Vector2) -> bool:
	return inside(p) and not (hers and p.x < past.x and p.y < past.y)


## How far something straight gets from here before it meets the ground. way: its direction, length 1. INF: it does not, that far.
func reaches(from: Vector2, way: Vector2, far: float) -> float:
	var d := 0.0
	while d < far:
		if stops(from + way * d):
			while d > 0.0 and stops(from + way * d):
				d -= 0.04
			return maxf(d, 0.0)
		d += 0.2
	return INF


## The first spot where something straight meets the ground, or the end of its way if nothing stops it. way: its direction, length 1.
func first_solid(from: Vector2, way: Vector2, far := 40.0) -> Vector2:
	return from + way * minf(reaches(from, way, far), far)


## Is there water on the floor at this spot? It is wet everywhere but under a roof. A room whose drawn floors tell it otherwise says "bare":
## where no water lies, whatever is over it.
func wet(spot: Vector2) -> bool:
	return not sheltered(spot, "bare" if rooms[room_at(spot)].data.has("bare") else "dry")


## Is there a roof over this spot? In the doors, and where a room says "dry": from x, to x, and if it matters, from row, to row.
func sheltered(spot: Vector2, by := "dry") -> bool:
	var r := rooms[room_at(spot)]
	var p := spot - Vector2(r.at)
	if (r.walled & 1 and p.x < WALL + 0.25) or (r.walled & 2 and p.x > r.w - WALL - 0.25):
		return true
	for q: Array in r.data.get(by, []):
		if p.x >= q[0] and p.x < q[1] and (q.size() < 4 or (p.y >= q[2] - 0.1 and p.y <= q[3] + 0.1)):
			return true
	return r.crossing


## The first and the last row the picture may show at this spot. Between two rooms they pass from the one to the other.
func limits(p: Vector2) -> Vector2:
	var r := rooms[room_at(p)]
	var here := _limits(r)
	for d: Array in r.doors:                                   # [side, row, the room behind it or -1]
		var off := p.x - r.at.x if d[0] == 0 else r.at.x + r.w - p.x
		if d[2] >= 0 and off < BLEND and absf(p.y - r.at.y - d[1]) < 7.5:
			return _limits(rooms[d[2]]).lerp(here, maxf(0.5 + 0.5 * smoothstep(0.0, BLEND, off), _away(r, d[1], p.y)))
	return here


## Where floors lie over each other one can stand at the end of a room without being at its door. Then the picture ends where the room
## does, and nobody looks into the cellar of the next one. x: where the picture would begin, wide: how many cells it shows.
func kept_in(x: float, wide: float, p: Vector2) -> float:
	var r := rooms[room_at(p)]
	var out := [1.0, 1.0]                                      # how far she is from the height of any open door on this side
	for d: Array in r.doors:
		if d[2] >= 0:
			out[d[0]] = minf(out[d[0]], _away(r, d[1], p.y))
	if r.w < wide + 1.0:                                       # a crossing: between its doors the picture stands still in its middle
		var mid := r.at.x + (r.w - wide) * 0.5
		var ahead := x + wide * 0.5 - p.x                      # and whoever comes in through one sees at once what there is on the other side
		var inside := p.x - r.at.x if ahead > 0.0 else r.at.x + r.w - p.x
		var far := mid + signf(ahead) * clampf((r.w + SIGN * 2.0 - wide) * 0.5, 0.0, 1.8)      # also the sign over a door there
		x = lerpf(x, far, clampf(absf(ahead) / 1.9, 0.0, 1.0) * smoothstep(0.0, 3.5, inside)) if (far - x) * ahead > 0.0 else x
		var to := clampf(x, mid if out[0] > 0.0 else -INF, mid if out[1] > 0.0 else INF)
		return lerpf(x, to, maxf(out[0], out[1])) if out[0] < 1.0 or out[1] < 1.0 else mid
	x = lerpf(x, maxf(x, r.at.x), out[0])
	return lerpf(x, minf(x, r.at.x + r.w - wide), out[1])


## How far from the height of a door is this row? 0: she could walk through it, 1: it is on another floor.
func _away(r: Room, door: int, y: float) -> float:
	return smoothstep(4.0, 7.5, absf(y - r.at.y - door)) if r.folded else 0.0


func _limits(r: Room) -> Vector2:
	return Vector2(r.at.y + float(r.data.get("cam_top", -3.0)), r.at.y + float(r.data.get("cam_bottom", r.h)))
