class_name SmallMap
extends RefCounted
## What she knows of the district, in the corner of the picture, drawn like the plan of a railway: every place is a line from door to door,
## every crossing a line up and down. It grows while she walks. The train is on it from the start, so she always knows where the road leads.
## A short pale end is a way she has not taken. A gold square is a case she has not taken anything from.

const BOX := Vector2(336, 132)        ## at most so large, in pixels
const MOST := 0.86                    ## and at most so many pixels for a cell
const EDGE := Vector2(52, 40)         ## from the corner of the picture to it
const LINE := 7.0
const INK := 14.0
const GOLD := Color("f0b357")
const PALE := Color("93a29a")

var road: Road
var k := 1.0                          ## pixels for a cell
var origin := Vector2.ZERO            ## the corner of the district, in cells
var wide := 0.0                       ## of the whole map, in pixels
var high := 0.0


## A new district.
func measure() -> void:
	var box := Rect2()
	for r: Room in road.game.level.rooms:
		for p in _ends(r):
			box = Rect2(p, Vector2.ZERO) if box == Rect2() else box.expand(p)
	k = minf(MOST, minf(BOX.x / maxf(box.size.x, 1.0), BOX.y / maxf(box.size.y, 1.0)))
	origin = box.position
	wide = box.size.x * k
	high = box.size.y * k


## Where the line of a place begins and where it ends, in cells of the level.
func _ends(r: Room) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for d: Array in r.doors:
		if d[1] >= 0 and d[2] >= 0:
			out.append(r.out(0.0 if d[0] == 0 else float(r.w), float(d[1]) - 1.0))
	if r.crossing or out.size() == 2:
		return out
	var y := out[0].y if out else r.begin().y - 1.0                # a place with one door: the first one, the last one, the small ones
	var x: float = r.begin().x
	if r.data.has("find"):
		x = r.at.x + float(r.data.find[0])
	elif r.data.has("train"):
		x = r.at.x + (float(r.data.train[0]) + float(r.data.train[1])) * 0.5
	elif r.role != "road" or r.data.get("spawn") == null:
		x = r.at.x + r.w * 0.5
	out.append(Vector2(x, r.begin().y - 1.0 if r.data.has("spawn") else y))
	if out.size() == 2 and out[0].x > out[1].x:
		out.reverse()
	return out


func _px(hud: Hud, p: Vector2) -> Vector2:
	return Vector2(hud.size.x - EDGE.x - wide, EDGE.y) + (p - origin) * k


## Returns how far down it reaches.
func draw(hud: Hud) -> float:
	var lines: Array = []                                            # [from, to, pale]
	var marks: Array = []
	for r: Room in road.game.level.rooms:
		if not road.been.has(r.index):
			continue
		var ends := _ends(r)
		if r.crossing:
			var x := r.at.x + r.w * 0.5
			var top := INF
			var foot := -INF
			for p in ends:
				lines.append([p, Vector2(x, p.y), false])
				top = minf(top, p.y)
				foot = maxf(foot, p.y)
			lines.append([Vector2(x, top), Vector2(x, foot), false])
		else:
			var been: Vector2 = road.been[r.index]                    # from column to column
			lines.append([_along(ends, been.x), _along(ends, been.y), false])
		for d: Array in r.doors:                                      # a way she has not taken
			if d[1] >= 0 and d[2] >= 0 and not road.been.has(d[2]) and (r.crossing or _reached(r, d)):
				var p := r.out(0.0 if d[0] == 0 else float(r.w), float(d[1]) - 1.0)
				lines.append([p, p + Vector2((-1.0 if d[0] == 0 else 1.0) * 13.0 / k, 0), true])
	for f in road.finds:
		if road.been.has(f.room.index) and not f.taken:
			marks.append(Vector2(f.at.x, f.at.y - 1.0))
	hud.plate(Rect2(hud.size.x - EDGE.x - wide, EDGE.y, wide, high).grow(20.0), 0.66)       # or its lines get lost between pipes and signs
	for pass_ in 2:
		for l: Array in lines:
			var a := _px(hud, l[0])
			var b := _px(hud, l[1])
			var col := Art.INK if pass_ == 0 else (PALE if l[2] else Art.CREAM)
			var w := (INK if pass_ == 0 else LINE) * (0.78 if l[2] else 1.0)
			if a.distance_to(b) > 0.5:
				hud.draw_line(a, b, col, w, true)
			for p: Vector2 in [a, b]:
				hud.draw_circle(p, w * 0.5, col, true, -1.0, true)
	for m: Vector2 in marks:
		_square(hud, _px(hud, m))
	for r: Room in road.game.level.rooms:
		if r.data.has("train"):
			_train(hud, _px(hud, r.out((float(r.data.train[0]) + float(r.data.train[1])) * 0.5, float(maxi(r.left, r.right)) - 1.0)))
	var her: Vector2 = road.game.hero.pos
	var here: Room = road.game.level.rooms[road.game.here]
	var at := _px(hud, Vector2(her.x, her.y - 1.0) if here.crossing else _along(_ends(here), her.x))
	hud.draw_circle(at, 9.0, Art.INK, true, -1.0, true)
	hud.draw_circle(at, 6.0, Hud.RED.lightened(0.12), true, -1.0, true)
	return EDGE.y + high


## The point of a line at this column.
func _along(ends: Array[Vector2], x: float) -> Vector2:
	if ends.size() < 2:
		return ends[0]
	return ends[0].lerp(ends[1], clampf((x - ends[0].x) / maxf(ends[1].x - ends[0].x, 0.01), 0.0, 1.0))


## Has she come close to this door?
func _reached(r: Room, d: Array) -> bool:
	var been: Vector2 = road.been[r.index]
	return been.x < r.at.x + 7.0 if d[0] == 0 else been.y > r.at.x + r.w - 7.0


func _square(hud: Hud, p: Vector2) -> void:
	for q: Array in [[9.5, Art.INK], [6.0, GOLD]]:
		var s: float = q[0]
		hud.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(s, 0), p + Vector2(0, s), p + Vector2(-s, 0)]), q[1])


## The train as it is drawn on every sign: this is where the road leads.
func _train(hud: Hud, p: Vector2) -> void:
	for side: float in [-1.0, 1.0]:                                  # the rails under it
		for q: Array in [[9.0, Art.INK], [4.0, GOLD]]:
			hud.draw_line(p + Vector2(5.0 * side, 11.0), p + Vector2(11.0 * side, 19.0), q[1], q[0], true)
	var body := StyleBoxFlat.new()
	body.bg_color = GOLD
	body.border_color = Art.INK
	body.set_border_width_all(3)
	body.set_corner_radius_all(8)
	body.corner_radius_top_left = 12
	body.corner_radius_top_right = 12
	hud.draw_style_box(body, Rect2(p + Vector2(-14, -18), Vector2(28, 32)))
	var pane := StyleBoxFlat.new()
	pane.bg_color = Art.INK
	pane.set_corner_radius_all(3)
	hud.draw_style_box(pane, Rect2(p + Vector2(-8, -11), Vector2(16, 10)))
	for x: float in [-6.0, 6.0]:
		hud.draw_circle(p + Vector2(x, 6.0), 2.6, Art.INK, true, -1.0, true)
