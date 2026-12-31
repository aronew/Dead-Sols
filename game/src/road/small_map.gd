class_name SmallMap
extends RefCounted
## What she knows of the district, in the corner of the picture, drawn like the plan of a railway: every place is a line from door to door,
## every crossing a line up and down. It grows while she walks. The train is on it from the start, so she always knows where the road leads.
## A short pale end is a way she has not taken. A small upright mark is a teleporter that is awake, and a gold square stands in its place as long as
## there is something left to take. When she uses one, the same map comes to the middle of the picture, large, and she chooses on it: a red tag says
## where she is, and the one she would go to has a gold ring. There the side ways have the round pictures that hang over their doors, and the gold
## squares hang on these. A low way she has seen has its own round sign, dark or lit as it hangs there, until she has taken what lies behind it.

const BOX := Vector2(336, 132)        ## at most so large, in pixels
const MOST := 0.86                    ## and at most so many pixels for a cell,
const LEAST := 212.0                  ## but a short district is still so wide there, as wide as most of the others: any less, and its line would hide under the train
const EDGE := Vector2(52, 40)         ## from the corner of the picture to it
const LARGE := Vector2(1440, 500)     ## and at most so large in the middle,
const LARGE_MOST := 4.4
const FAT := 1.9                      ## there everything is drawn so much thicker
const LARGE_AT := 0.45                ## its middle is so far down the picture
const THUMBS := Vector2(60, 690)      ## on a phone at least so much of the picture belongs to the thumbs, on the left and on the right,
const BUTTONS := 262.0                ## for the buttons are so wide, in pixels of the page (web/index.html): on a small phone that is more of it
const REST := 140.0                   ## and so far from the left edge of the page the stick reaches, beside the words under the map
const WORDS := 345.0                  ## half as long as the longest line of these, in pixels of the picture
const ROUND := 30.0                   ## half as large as a round picture (a little smaller where the map itself is small),
const MARK := Vector2(6.5, 11.5)      ## as a teleporter in the corner, in the middle it is larger (_large),
const RING := Vector2(9.7, 14.7)      ## and as the ring round the one that is chosen
const YOU := Vector2(38.0, 19.0)      ## and as the tag that says where she is
const BY := 62.0                      ## so far a round picture stands from the end of its way at least,
const WAYS := [0, 40, -40, 65, -65, 90, -90, 115, -115]      ## best where that way would go on, or else so many degrees beside it,
const FURTHER := [1.0, 1.22, 1.45, 1.7]      ## and so much further away
const TRY := 12                       ## of the best spots for each so many are tried together with those for the others
const DASH := 9.0                     ## on the large one the beginning of a way she has not taken is three dashes, each so long,
const GAP := 7.0                      ## and so far apart
const LINE := 7.0
const INK := 14.0
const GOLD := Color("f0b357")
const PALE := Color("93a29a")
const HER := Color("d0503c")          ## her red
const TEAL := Color("7fc9bb")

## The round picture of a way that leads aside.
class Aside:
	var at := Vector2.ZERO            ## the end of that way, in cells
	var way := 1.0                    ## and where it would go on: 1 to the right, -1 to the left. 0: this is the middle of a way, and the picture lies on it
	var name := ""                    ## of the place behind that door
	var port: Ports.Port              ## the teleporter that belongs to it
	var left := 0                     ## so many weapons are known to be there still
	var flip := false                 ## the picture is drawn the other way round
	var by := Vector2.ZERO            ## so far from that end it is drawn, in pixels

	## Where the gold squares for these hang, from the middle of the picture: under it, or on top of it where it stands over its teleporter.
	func squares(half: float) -> Array:
		var y := -half - 1.0 if by.y < -half else half + 1.0
		return range(left).map(func(i: int) -> Vector2: return Vector2((i - (left - 1) * 0.5) * 29.0 * half / ROUND, y))

var road: Road
var k := 1.0                          ## pixels for a cell, in the corner
var origin := Vector2.ZERO            ## the corner of the district, in cells
var cells := Vector2.ONE              ## and how large it is
var grown := 0.0                      ## 0 in the corner, 1 in the middle of the picture
var half := ROUND                     ## half as large as a round picture on this map
var fat := 1.0                        ## how much thicker everything is drawn there
var signs := {}                       ## the pictures of the round signs, by the place behind them
var asides: Array[Aside] = []         ## those that are on the large one now
var tag := Vector2.UP                 ## on which side of her the tag is
var thumbs := THUMBS                  ## what belongs to them on this screen
var made_for := []                    ## the window and the hands for which all of this was arranged


## A new district.
func measure() -> void:
	var all := Rect2()
	for r: Room in road.game.level.rooms:
		for p in _ends(r):
			all = Rect2(p, Vector2.ZERO) if all == Rect2() else all.expand(p)
	origin = all.position
	cells = Vector2(maxf(all.size.x, 1.0), maxf(all.size.y, 1.0))
	k = minf(maxf(MOST, LEAST / cells.x), minf(BOX.x / cells.x, BOX.y / cells.y))
	grown = 0.0


## Every frame. It takes a quarter of a second to the middle, and back. When she has chosen it is gone in Ports.LEAVES ticks.
func grow(delta: float) -> void:
	grown = move_toward(grown, 1.0 if road.ports.choosing else 0.0, delta * (4.4 if road.ports.choosing else (60.0 / Ports.LEAVES if road.ports.busy() else 6.0)))


## Where it is in the picture now, in pixels of the HUD.
func box(hud: Hud) -> Rect2:
	return _box(hud, smoothstep(0.0, 1.0, grown))


## u: 0 in the corner, 1 in the middle.
func _box(hud: Hud, u: float) -> Rect2:
	var small := Rect2(Vector2(hud.size.x - EDGE.x - cells.x * k, EDGE.y), cells * k)
	var most := LARGE
	if Pad.holding == "touch":                                       # the round pictures at its ends want some room as well
		most = Vector2(minf(LARGE.x, hud.size.x - thumbs.x - thumbs.y - 200.0), 400.0)
	var big := cells * minf(LARGE_MOST, minf(most.x / cells.x, most.y / cells.y))
	var large := Rect2(Vector2(middle(hud), hud.size.y * (LARGE_AT if Pad.holding != "touch" else 0.39)) - big * 0.5, big)
	return Rect2(small.position.lerp(large.position, u), small.size.lerp(large.size, u))


## The middle of the large one: the middle of the picture, on a phone that of what the thumbs leave free.
func middle(hud: Hud) -> float:
	return hud.size.x * 0.5 if Pad.holding != "touch" else (thumbs.x + hud.size.x - thumbs.y) * 0.5


## The middle of the words under it: on a small phone they stand a little further to the right, or else they would lie on the stick.
func under(hud: Hud) -> float:
	return middle(hud) if Pad.holding != "touch" else maxf(middle(hud), _page(hud, REST) + WORDS)


## Pixels of the page as pixels of the picture: the smaller the phone, the more of it they are.
static func _page(hud: Hud, px: float) -> float:
	return px * 1080.0 * DisplayServer.screen_get_scale() / maxf(hud.get_window().size.y, 1.0)


## So much of the picture belongs to the buttons on a phone, from its right side.
static func buttons(hud: Hud) -> float:
	return clampf(_page(hud, BUTTONS), THUMBS.y, hud.size.x * 0.38)


## What the words over it and under it, and the thumbs, leave free for it.
func field(hud: Hud) -> Rect2:
	return Rect2(0, 160, hud.size.x if Pad.holding != "touch" else hud.size.x - thumbs.y + 60.0, 640)


## Where a point of the district is on it.
func spot(hud: Hud, p: Vector2) -> Vector2:
	return _spot(box(hud), p)


func _spot(b: Rect2, p: Vector2) -> Vector2:
	return b.position + (p - origin) * b.size.x / cells.x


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
	if r.data.has("port") and r.data.has("find"):
		x = r.at.x + float(r.data.port[0])
	elif r.data.has("train"):                                      # that is where it leads, whatever else stands there
		x = r.at.x + (float(r.data.train[0]) + float(r.data.train[1])) * 0.5
	elif r.data.has("find"):
		x = r.at.x + float(r.data.find[0])
	elif r.role != "road" or r.data.get("spawn") == null:
		x = r.at.x + r.w * 0.5
	out.append(Vector2(x, r.begin().y - 1.0 if r.data.has("spawn") else y))
	if out.size() == 2 and out[0].x > out[1].x:
		out.reverse()
	return out


## What is a line on it: [from, to, pale], in cells. far: so many cells long is the beginning of a way she has not taken.
func _lines(far: float) -> Array:
	var lines: Array = []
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
				lines.append([p, p + Vector2(-far if d[0] == 0 else far, 0), true])
	return lines


## So many cells long is the beginning of a way she has not taken, in a map of this size. u: 0 in the corner, 1 in the middle.
func _stub(b: Rect2, u: float) -> float:
	return lerpf(13.0, DASH * 3.0 + GAP * 3.0, u) * cells.x / b.size.x


## How much larger a teleporter is on the large one than in the corner. On a phone a finger has to find it.
func _large(chosen := false) -> float:
	return FAT * (1.5 if Pad.holding == "touch" else (1.42 if chosen else 1.25))


## Where she is on it, in cells.
func _hers() -> Vector2:
	var her: Vector2 = road.game.hero.pos
	var here: Room = road.game.level.rooms[road.game.here]
	return Vector2(her.x, her.y - 1.0) if here.crossing else _along(_ends(here), her.x)


## Is it her dot that is meant here, or the tag beside it? near: so far away is the nearest teleporter.
func is_her(hud: Hud, at: Vector2, near: float) -> bool:
	var her := spot(hud, _hers())
	return at.distance_to(her) < near or tag_box(her).has_point(at)


## The tag beside her, in pixels.
func tag_box(at: Vector2) -> Rect2:
	return Rect2(at + tag * (Vector2(36.0, 36.0) + YOU) - YOU, YOU * 2.0)


## So many weapons are left in the dead end of this teleporter, as far as she knows.
func _left(p: Ports.Port) -> int:
	return road.finds.filter(func(f: Road.Find) -> bool: return f.room == p.room and not f.taken).size() if p.home and road.been.has(p.room.index) else 0


## The signs over low ways she has seen, with something still behind them (den.gd): [the sign, where it is on the line of its room].
func _low() -> Array:
	var out := []
	for s in road.game.lesson.signs:
		if s.seen and road.game.dens.any(func(d: Den) -> bool: return d.room == s.room) and road.finds.any(func(f: Road.Find) -> bool: return f.room == s.room and not f.taken):
			out.append([s, _along(_ends(s.room), s.at.x)])
	return out


## The teleporter from which she has the shortest way to this point.
func _nearest(at: Vector2) -> Ports.Port:
	var best: Ports.Port = null
	for p in road.ports.all:
		if p.awake() and (best == null or p.at.distance_to(at) < best.at.distance_to(at)):
			best = p
	return best


static func _now(hud: Hud) -> Array:
	return [hud.size, hud.get_window().size, Pad.holding]


## Is it still the same window, and are they the same hands?
func suits(hud: Hud) -> bool:
	return made_for == _now(hud)


## The round pictures: one at the end of every way that leads aside, as far as she knows it, and one on every large place she has gone into there.
## The place behind that door gives it, as over the door itself. And the tag that says where she is.
func arrange(hud: Hud) -> void:
	made_for = _now(hud)
	thumbs.y = buttons(hud)
	var b := _box(hud, 1.0)
	half = ROUND * clampf(b.size.x / cells.x / 4.0, 0.8, 1.0)
	var far := _stub(b, 1.0)
	var inside := field(hud).grow(-half - 6.0)
	var train := _train_spot(b, 1.0)
	var her := _spot(b, _hers())
	var mark := MARK * _large()
	var ring := RING * _large(true)
	var marks: Array[Vector2] = []
	var rounds: Array[Vector2] = []
	var lines := _lines(far).map(func(l: Array) -> Array: return [_spot(b, l[0]), _spot(b, l[1])])
	asides.clear()
	for p in road.ports.all:
		if p.awake() and p != road.ports.here:
			marks.append(_spot(b, p.at - Vector2(0, 1)))
		if p.home and road.been.has(p.room.index):
			_beside(p.at - Vector2(0, 1), signf(p.at.x - p.room.middle()), p.room.bare(), p).left = _left(p)
	for q: Array in _low():                                           # on the line, like that of a large place
		var a := _beside(q[1], 0.0, "%s_%s" % [q[0].move, "on" if Moves.has(q[0].move) else "off"], _nearest(q[0].at))
		a.flip = q[0].flip != ""
		rounds.append(_spot(b, a.at))
	for r: Room in road.game.level.rooms:
		if not road.been.has(r.index):
			continue
		if r.role == "side":
			var been: Vector2 = road.been[r.index]
			var port: Ports.Port = road.ports.begins(r)
			if (been.y - been.x) * b.size.x / cells.x > (half + ring.x + 8.0) * 2.0:      # in the middle of what she has seen of it,
				rounds.append(_spot(b, _beside(_along(_ends(r), (been.x + been.y) * 0.5), 0.0, r.bare(), port).at))
			else:                                                     # or where it goes on, as long as that is not much
				var way := signf(r.middle() - port.at.x) if port else 1.0
				_beside(_along(_ends(r), been.y if way > 0.0 else been.x), way, r.bare(), port)
		for d: Array in r.doors:
			if d[1] < 0 or d[2] < 0 or road.been.has(d[2]):
				continue
			var leads: Room = road.game.level.rooms[d[2]]
			if leads.role in ["find", "side"] and (r.crossing or _reached(r, d)):
				var way := -1.0 if d[0] == 0 else 1.0
				_beside(r.out(0.0 if way < 0.0 else float(r.w), float(d[1]) - 1.0) + Vector2(way * far, 0), way, leads.bare(), road.ports.begins(r))
	var loose := asides.filter(func(a: Aside) -> bool: return a.way != 0.0)
	var least := INF
	var stands := []
	for side: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:      # the tag: over her, under her or beside her, wherever all of it fits best
		tag = side
		var you := tag_box(her)
		var cost := (0.0 if side.x == 0.0 else 4.0) + 3.0 * maxf(166.0 - you.position.y, 0.0)      # over it the words begin
		for q in marks:
			cost += maxf(ring.x + 6.0 - _off(you, q - Vector2(0, ring.y - ring.x), q + Vector2(0, ring.y - ring.x)), 0.0)
			cost += 3.0 * maxf(mark.x + 5.0 - _off(you, q - Vector2(0, mark.y - mark.x), q + Vector2(0, mark.y - mark.x)), 0.0)
		for q: Vector2 in rounds + [train]:
			cost += maxf(half + 10.0 - _off(you, q, q), 0.0)
		for l: Array in lines:
			cost += 0.5 * maxf(12.0 - _off(you, l[0], l[1]), 0.0)
		if cost >= least:
			continue
		var spots: Array = loose.map(func(a: Aside) -> Array:       # the best ones for each picture by itself: [what is wrong with it, where]
			var end := _spot(b, a.at)
			var list := []
			for far_away: float in FURTHER:
				for turn: int in WAYS:
					var by := Vector2.from_angle(deg_to_rad(turn)) * Vector2(a.way, 1.0) * maxf(BY * half / ROUND, half + ring.x + 5.0) * far_away
					var at := end + by
					a.by = by
					var hang := a.squares(half).map(func(q: Vector2) -> Vector2: return at + q)      # and what hangs on it
					var wrong := absf(turn) * 0.03 + (far_away - 1.0) * 14.0 + 3.0 * (maxf(half + 28.0 - at.distance_to(train), 0.0) + maxf(half + 10.0 - _off(you, at, at), 0.0) + maxf(half + 24.0 - at.distance_to(her), 0.0) \
							+ at.distance_to(at.clamp(inside.position, inside.end)))
					for q in marks:
						wrong += 3.0 * maxf(half + mark.x + 6.0 - from_mark(at, q, mark), 0.0) + maxf(half + ring.x + 4.0 - from_mark(at, q, ring), 0.0)
						for one: Vector2 in hang:
							wrong += 3.0 * maxf(18.0 + mark.x - from_mark(one, q, mark), 0.0)
					for one: Vector2 in hang:
						wrong += 3.0 * maxf(20.0 - _off(you, one, one), 0.0)
					for q in rounds:
						wrong += 3.0 * maxf(half * 2.0 + 10.0 - at.distance_to(q), 0.0)
					for l: Array in lines:
						wrong += 3.0 * maxf(half + 9.0 - at.distance_to(Geometry2D.get_closest_point_to_segment(at, l[0], l[1])), 0.0)
					list.append([wrong, at, by, hang])
			list.sort_custom(func(q: Array, r: Array) -> bool: return q[0] < r[0])
			return list.slice(0, TRY))
		var best := _together(spots, [], cost, [least, []])
		if best[0] < least:
			least = best[0]
			stands = [side, best[1]]
		if least < 6.0:                                             # nothing is wrong with it
			break
	tag = stands[0]
	for i in loose.size():
		loose[i].by = stands[1][i][2]


## How far it is from this box to the line between two points. 0: it lies on it.
static func _off(box: Rect2, from: Vector2, to: Vector2) -> float:
	if box.has_point(from) or box.has_point(to):
		return 0.0
	var c := [box.position, Vector2(box.end.x, box.position.y), box.end, Vector2(box.position.x, box.end.y)]
	var least := INF
	for i in 4:
		var near := Geometry2D.get_closest_points_between_segments(from, to, c[i], c[(i + 1) % 4])
		least = minf(least, near[0].distance_to(near[1]))
	return least


## The spots for all of them that are best together: [what is wrong with them, the spots].
func _together(spots: Array, so_far: Array, cost: float, best: Array) -> Array:
	if so_far.size() == spots.size():
		return [cost, so_far] if cost < best[0] else best
	for q: Array in spots[so_far.size()]:
		var more: float = cost + q[0]
		for r: Array in so_far:
			more += 3.0 * maxf(half * 2.0 + 10.0 - q[1].distance_to(r[1]), 0.0)
			for one: Vector2 in r[3]:
				more += 3.0 * maxf(half + 18.0 - q[1].distance_to(one), 0.0)
			for one: Vector2 in q[3]:
				more += 3.0 * maxf(half + 18.0 - r[1].distance_to(one), 0.0)
		if more < best[0]:
			best = _together(spots, so_far + [q], more, best)
	return best


## How far it is from there to the middle line of a teleporter that is drawn here, or of the frame round it.
static func from_mark(at: Vector2, mark: Vector2, size: Vector2) -> float:
	var up := Vector2(0, size.y - size.x)
	return at.distance_to(Geometry2D.get_closest_point_to_segment(at, mark - up, mark + up))


func _beside(at: Vector2, way: float, name: String, port: Ports.Port) -> Aside:
	var a := Aside.new()
	a.at = at
	a.way = way
	a.name = name
	a.port = port
	asides.append(a)
	return a


## The round picture that is drawn here on the open map, or what hangs on it.
func aside_at(hud: Hud, at: Vector2) -> Aside:
	for a in asides:
		var p := at - spot(hud, a.at) - a.by
		if p.length() < half + 4.0 or a.squares(half).any(func(q: Vector2) -> bool: return p.distance_to(q) < 20.0):
			return a
	return null


func train_spot(hud: Hud) -> Vector2:
	return _train_spot(box(hud), smoothstep(0.0, 1.0, grown))


## Where the train is drawn. On the large one there is always room between it and the teleporter before it, also for the ring round that.
func _train_spot(b: Rect2, u: float) -> Vector2:
	var at := _spot(b, _train_at())
	for p in road.ports.all:
		if p.room.role == "train":
			at.x = maxf(at.x, _spot(b, p.at).x + (RING.x * _large(true) + 14.0 * FAT + 7.0) * u)
	return at


func _train_at() -> Vector2:
	for r: Room in road.game.level.rooms:
		if r.data.has("train"):
			return r.out((float(r.data.train[0]) + float(r.data.train[1])) * 0.5, float(maxi(r.left, r.right)) - 1.0)
	return Vector2.INF


## Returns how far down it reaches.
func draw(hud: Hud) -> float:
	var u := smoothstep(0.0, 1.0, grown)
	fat = lerpf(1.0, FAT, u)
	var ports: Ports = road.ports
	var b := box(hud)
	var lines := _lines(_stub(b, u))
	if grown < 1.0:                                                   # or its lines get lost between pipes and signs. The large one has the dark behind it
		hud.plate(b.grow(20.0).merge(Rect2(train_spot(hud) - Vector2(20.0, 20.0), Vector2(40.0, 47.0))), 0.66 * (1.0 - grown))      # in a flat district the train is the lowest thing on it
	for pass_ in 2:
		for l: Array in lines:
			var from := spot(hud, l[0])
			var to := spot(hud, l[1])
			var col := Art.INK if pass_ == 0 else (PALE.lerp(Art.CREAM, u) if l[2] else Art.CREAM)
			var w := (LINE * fat + (INK - LINE) * sqrt(fat) if pass_ == 0 else LINE * fat) * (0.78 if l[2] else 1.0)
			if l[2] and grown > 0.5:                                  # the beginning of a way she has not taken: it is still open where it goes
				var on := (to - from).normalized()
				for i in 3:
					var at := from + on * (GAP + LINE + (DASH + GAP) * i)
					hud.draw_line(at, at + on * DASH, col, w * 0.8, true)
				continue
			if from.distance_to(to) > 0.5:
				hud.draw_line(from, to, col, w, true)
			for p: Vector2 in [from, to]:
				hud.draw_circle(p, w * 0.5, col, true, -1.0, true)
	if grown > 0.5:
		for a in asides:
			_aside(hud, spot(hud, a.at) + a.by * (grown * 2.0 - 1.0), a)
	for p in ports.all:
		if grown < 0.5 and _left(p) > 0:
			_squares(hud, [spot(hud, p.at - Vector2(0, 1.0))], fat)
		elif p.awake() and p != ports.chosen and not (grown > 0.5 and p == (ports.here if ports.here else ports.at_hand)):
			_port(hud, spot(hud, p.at - Vector2(0, 1.0)), false)
	if grown < 0.5:
		for q: Array in _low():
			if Moves.has(q[0].move):                                  # as long as it is dark she cannot get what lies there
				_squares(hud, [spot(hud, q[1])], fat)
	_train(hud, train_spot(hud))
	if ports.chosen and ports.chosen.awake():                        # over everything else
		_port(hud, spot(hud, ports.chosen.at - Vector2(0, 1.0)), ports.choosing)
	var at := spot(hud, _hers())
	var beat := fat * (1.0 + grown * (0.22 + 0.10 * sin(Time.get_ticks_msec() * 0.006)))
	if grown > 0.5:
		_tag(hud, at, grown * 2.0 - 1.0)
	hud.draw_circle(at, 9.0 * beat, Art.INK, true, -1.0, true)
	hud.draw_circle(at, 6.0 * beat, HER, true, -1.0, true)
	return EDGE.y + cells.y * k


## The point of a line at this column.
func _along(ends: Array[Vector2], x: float) -> Vector2:
	if ends.size() < 2:
		return ends[0]
	return ends[0].lerp(ends[1], clampf((x - ends[0].x) / maxf(ends[1].x - ends[0].x, 0.01), 0.0, 1.0))


## Has she come close to this door?
func _reached(r: Room, d: Array) -> bool:
	var been: Vector2 = road.been[r.index]
	return been.x < r.at.x + 7.0 if d[0] == 0 else been.y > r.at.x + r.w - 7.0


## Something to take is still there. Several share one dark edge, so that none cuts into another.
func _squares(hud: Hud, at: Array, big: float) -> void:
	for q: Array in [[9.5, Art.INK], [6.0, GOLD]]:
		var s: float = q[0] * big
		for p: Vector2 in at:
			_shape(hud, [p + Vector2(0, -s), p + Vector2(s, 0), p + Vector2(0, s), p + Vector2(-s, 0)], q[1])


## A shape with smooth edges.
static func _shape(hud: Hud, points: Array, col: Color) -> void:
	var p := PackedVector2Array(points)
	hud.draw_colored_polygon(p, col)
	p.append(p[0])
	hud.draw_polyline(p, col, 1.6, true)


## Where she is, in a word: over the dot, under it or beside it.
func _tag(hud: Hud, at: Vector2, e: float) -> void:
	var box := tag_box(at)
	var tip := at + tag * 25.0
	var foot := box.get_center() - tag * (YOU - Vector2(4.0, 4.0))
	var wide := tag.orthogonal() * 13.0
	for q: Array in [[5.0, Art.INK], [0.0, HER]]:
		var more: float = q[0]
		var face := StyleBoxFlat.new()
		face.bg_color = Color(q[1], e)
		face.set_corner_radius_all(9 + int(more))
		hud.draw_style_box(face, box.grow(more))
		_shape(hud, [tip - tag * more * 1.3, foot + wide * (1.0 + more * 0.09), foot - wide * (1.0 + more * 0.09)], Color(q[1], e))
	hud._text(Art.ui_bold, box.get_center() + Vector2(0, 10), "YOU", 29, Color(Art.CREAM, e), true, 0)


## A teleporter as it stands there: an upright shell of two halves with light between them. The one that is chosen has a gold ring that breathes.
func _port(hud: Hud, p: Vector2, chosen: bool) -> void:
	var big := lerpf(1.0, _large(chosen), smoothstep(0.0, 1.0, grown))
	if chosen:
		big *= 1.03 + 0.03 * sin(Time.get_ticks_msec() * 0.008)
	hud.draw_set_transform(p, 0.0, Vector2.ONE * big)
	var layers: Array = [[MARK * 2.0, Art.INK], [Vector2(8.0, 18.0), TEAL]]
	if chosen:
		layers = [[RING * 2.0, Art.INK], [RING * 2.0 - Vector2(2.4, 2.4), GOLD]] + layers
	for q: Array in layers:
		var face := StyleBoxFlat.new()
		face.bg_color = q[1]
		face.set_corner_radius_all(6 if q[0].x < 14.0 else 9)
		hud.draw_style_box(face, Rect2(-q[0] * 0.5, q[0]))
	hud.draw_line(Vector2(0, -6.5), Vector2(0, 6.5), Art.CREAM, 3.2 if chosen else 2.2, true)
	hud.draw_set_transform(Vector2.ZERO)


## The round sign over a door that leads aside, with its picture.
func _aside(hud: Hud, p: Vector2, a: Aside) -> void:
	var name := a.name
	if not signs.has(name):
		var file := "res://art/signs/%s.png" % name
		signs[name] = Art.picture(file) if ResourceLoader.exists(file) or FileAccess.file_exists(file) or FileAccess.file_exists(file.get_basename() + ".webp") else null
	var r := half * smoothstep(0.5, 1.0, grown)
	if r < 1.0:
		return
	hud.draw_circle(p, r + 4.0, Art.INK, true, -1.0, true)
	if signs[name]:
		hud.draw_texture_rect(signs[name], Rect2(p - Vector2(r, r), Vector2(-r if a.flip else r, r) * 2.0), false)
	else:
		hud.draw_circle(p, r, PALE, true, -1.0, true)
	if a.left > 0:                                                    # what is still to be taken there hangs on it
		_squares(hud, a.squares(r).map(func(q: Vector2) -> Vector2: return p + q), 2.0 * r / ROUND)


## The train as it is drawn on every sign: this is where the road leads.
func _train(hud: Hud, at: Vector2) -> void:
	hud.draw_set_transform(at, 0.0, Vector2.ONE * fat)
	for side: float in [-1.0, 1.0]:                                  # the rails under it
		for q: Array in [[9.0, Art.INK], [4.0, GOLD]]:
			hud.draw_line(Vector2(5.0 * side, 11.0), Vector2(11.0 * side, 19.0), q[1], q[0], true)
	var body := StyleBoxFlat.new()
	body.bg_color = GOLD
	body.border_color = Art.INK
	body.set_border_width_all(3)
	body.set_corner_radius_all(8)
	body.corner_radius_top_left = 12
	body.corner_radius_top_right = 12
	hud.draw_style_box(body, Rect2(Vector2(-14, -18), Vector2(28, 32)))
	var pane := StyleBoxFlat.new()
	pane.bg_color = Art.INK
	pane.set_corner_radius_all(3)
	hud.draw_style_box(pane, Rect2(Vector2(-8, -11), Vector2(16, 10)))
	for x: float in [-6.0, 6.0]:
		hud.draw_circle(Vector2(x, 6.0), 2.6, Art.INK, true, -1.0, true)
	hud.draw_set_transform(Vector2.ZERO)
