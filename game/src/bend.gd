class_name Bend
extends RefCounted
## The way of something that flies round a corner nobody else sees (the drink Corkscrew): points at even distances, each a little further round towards somebody.
## Ahead of it that is one clean arc. Whoever stands behind it is reached by a half circle first. No point of it lies in the ground.

const OUT := 0.7                 ## cells it goes straight before a half circle begins
const FAR := 24.0                ## cells it may be long, behind the straight piece
const NEAR := 0.45               ## this close to his middle it is there

var pts := PackedVector2Array()
var step := 0.30                 ## cells from one point to the next
var way := Vector2.RIGHT         ## where it is heading now
var goal := Vector2.ZERO
var who: Mob                     ## he may walk on while it is on its way: it goes after him,
var aside := Vector2.ZERO        ## to a spot so far from his middle
var round := 2.6                 ## the half circle, from its middle
var side := 0.0                  ## which way round that goes: 1 with the clock
var straight := 0.0              ## so far it does not turn yet
var there := false               ## it has come to him, and turns no more
var ends := INF                  ## of a beam: how far along it meets the ground


func _init(from: Vector2, way_: Vector2, goal_: Vector2, step_ := 0.30) -> void:
	pts.append(from)
	way = way_
	goal = goal_
	step = step_


func long() -> float:
	return (pts.size() - 1) * step


## The spot so far along it.
func at(far: float) -> Vector2:
	var k := clampf(far / step, 0.0, pts.size() - 1.0)
	var i := mini(int(k), pts.size() - 1)
	return pts[i].lerp(pts[mini(i + 1, pts.size() - 1)], k - i)


## The same with fewer points, for whoever wants to know what it goes through: one for the straight piece, then every third. It begins so far before the muzzle.
func line(before: float) -> PackedVector2Array:
	var out := PackedVector2Array([pts[0] - (pts[1] - pts[0]).normalized() * before])
	var i := maxi(int(straight / step), 1)
	while i < pts.size() - 1:
		out.append(pts[i])
		i += 3
	out.append(pts[pts.size() - 1])
	return out


func follows(m: Mob) -> void:
	who = m
	aside = goal - m.middle()


## The next point.
func grow() -> void:
	var from := pts[pts.size() - 1]
	if is_instance_valid(who) and who.alive():
		goal = who.middle() + aside
	if long() >= straight and not there:
		var to := goal - from
		var off := way.angle_to(to)
		if to.length() < NEAR or (to.length() < 1.6 and absf(off) > PI * 0.5):
			there = true
		else:
			var hard := smoothstep(1.05, 1.9, absf(off)) / round
			if absf(off) < PI * 0.5:                              # the circle that goes through him
				hard = maxf(hard, minf(2.0 * sin(absf(off)) / to.length(), 1.0 / minf(round, 1.2)))
			way = way.rotated((side if side != 0.0 and absf(off) > 1.75 else signf(off)) * minf(hard * step, absf(off)))
	pts.append(from + way * step)


## All of it at once, for a beam: to him, through him, and on until it meets the ground or leaves the picture.
func through(game: Node) -> void:
	var edges := Rect2(game.cam, game.view).grow(1.0)
	while pts.size() < 400:
		grow()
		var p := pts[pts.size() - 1]
		if game.hers.inside(p):
			ends = long()
			return
		if (not edges.has_point(p) and (there or long() > 30.0)) or game.swallowed(pts[pts.size() - 2], way, step) < INF:
			return


## A way to him through free air. game: whose ground it is, and where the hidden rooms are. None: it goes straight, as every other shot.
static func find(game: Node, from: Vector2, way: Vector2, goal: Vector2, rounds: Array, step := 0.30, straight := 0.0) -> Bend:
	var off := way.angle_to(goal - from)
	var over := -signf(way.x) if absf(way.x) > 0.3 else signf(off)          # rather over her head than round her feet
	for r: float in rounds:
		for s: float in [over, -over] if absf(off) > 1.75 else [0.0]:
			var one := Bend.new(from, way, goal, step)
			one.round = r
			one.side = s
			one.straight = maxf(straight, OUT if s != 0.0 else 0.0)
			if one._arrives(game):
				one.pts = PackedVector2Array([from])
				one.way = way
				one.there = false
				return one
	return null


func _arrives(game: Node) -> bool:
	for i in int((FAR + straight) / step):
		grow()
		if there:
			return true
		var a := pts[pts.size() - 2]
		if game.hers.inside(pts[pts.size() - 1]) or game.hers.inside(a.lerp(pts[pts.size() - 1], 0.5)) or game.swallowed(a, way, step) < INF:
			return false
	return false
