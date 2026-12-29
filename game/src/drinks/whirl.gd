extends Node2D
## The trail of a blade that goes all the way round her. Drawn like that of a swing (Fx._sweep): its ink, its light, and a second tone along the inner side.
## It does not ask where the drawing holds the blade, so it is the same with a gun in her hands.

const C := Art.CELL
const N := 60                    ## so many pieces make a whole ring
const STAYS := 0.7               ## most of it travels with her, the rest stays where it was cut

var hero: Hero
var centre := Vector2.ZERO       ## seen from her feet, in cells
var far := Vector2.ONE           ## how far out its edge is, to the side and up
var thick := 0.5
var lag := 6.0                   ## so many ticks of the way stay visible
var blades := 1                  ## two of them are half a turn apart
var teeth := 0.0                 ## a saw: how long the fins on its outer edge are, in cells
var dir := 1.0
var fill := Fx.FOAM
var tone := Fx.PALE
var rim := Color.TRANSPARENT
var ways := PackedFloat32Array()         ## for every tick since it began: where the blade points, wound on without jumps
var spots := PackedVector2Array()        ## and where she stood
var over := 0                    ## ticks since it stopped turning


func _init() -> void:
	material = Pen.FLAT


## One tick more. way: where the blade points now. It is INF when nothing turns any more: then what is left runs out.
func goes(way: float) -> void:
	if way == INF:
		over += 1
	else:
		ways.append(way)
		spots.append(hero.pos)
	if _head() - _tail() < 0.15 and (ways.size() > 2 or over > 0):
		queue_free()


func _process(_d: float) -> void:
	queue_redraw()


func _head() -> float:
	return ways.size() - 1.0


func _tail() -> float:
	return maxf(_head() + over * 2.0 - lag, 0.0)


func _way(t: float) -> float:
	var i := clampi(int(t), 0, ways.size() - 1)
	return lerpf(ways[i], ways[mini(i + 1, ways.size() - 1)], t - i)


func _spot(t: float) -> Vector2:
	var i := clampi(int(t), 0, spots.size() - 1)
	var at := spots[i].lerp(spots[mini(i + 1, spots.size() - 1)], t - i)
	return hero.position / C + (at - hero.pos) * (1.0 - STAYS)


func _draw() -> void:
	if ways.size() < 2 or not is_instance_valid(hero):
		return
	var head := _head()
	var tail := _tail()
	var most := TAU / blades * 0.985
	while _way(head) - _way(tail) > most:                          # it never lies over itself
		tail += 0.02
	if head - tail < 0.15:
		return
	var age := clampf((head + over * 2.0 - lag) / (lag * 1.7), 0.0, 1.0)
	var w := thick * (1.0 - 0.72 * age) * clampf((_way(head) - _way(tail)) / 1.4, 0.0, 1.0)
	for k in blades:
		_ring(tail, head, w, age, k * TAU / blades)


func _ring(tail: float, head: float, w: float, age: float, turned: float) -> void:
	var outer := PackedVector2Array()
	var inner := PackedVector2Array()
	var mid := PackedVector2Array()
	var out := PackedVector2Array()
	var in_ := PackedVector2Array()
	var n := N / blades
	for i in n + 1:
		var u := float(i) / n
		var t := lerpf(tail, head, u)
		var th := w * pow(sin(PI * pow(u, 1.75) * 0.93 + 0.02), 0.72)
		outer.append(_at(t, turned, 0.0))
		inner.append(_at(t, turned, th))
		mid.append(_at(t, turned, th * 0.62))
		var across := outer[i] - inner[i]
		var ink := across.normalized() * Fx.LINE * 1.15 * clampf(across.length() / 9.0, 0.0, 1.0)
		out.append(outer[i] + ink)
		in_.append(inner[i] - ink)
	var fins := _fins(tail, head, w, turned) if teeth > 0.0 else ([] as Array[PackedVector2Array])
	for f in fins:
		draw_polyline(f, Fx.INK, Fx.LINE * 2.3, true)
	Pen.band(self, out, in_, Fx.INK)
	Pen.band(self, outer, inner, fill)
	Pen.band(self, mid, inner, tone)
	for f in fins:
		RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), PackedInt32Array([0, 1, 2]), f, PackedColorArray([fill]))
	if rim.a > 0.0:
		var under := PackedVector2Array()
		for i in outer.size():
			var across := inner[i] - outer[i]
			under.append(outer[i] + across.normalized() * minf(across.length() * 0.45, Fx.LINE * 1.5))
		Pen.band(self, outer, under, rim)
	for k in 3:                                                    # a few dry strokes beside it
		var off: float = [-0.13, -0.25, w + 0.16][k]
		var from: float = lerpf(tail, head, [0.42, 0.66, 0.50][k])
		var to: float = lerpf(tail, head, [0.86, 0.97, 0.90][k])
		var line := PackedVector2Array()
		for i in 25:
			line.append(_at(lerpf(from, to, i / 24.0), turned, off))
		Pen.stroke(self, line, (4.4 if k < 2 else 3.0) * (1.0 - 0.6 * age), fill if k < 2 else Fx.INK, 0.75)


## A point of the ring, in pixels of the stage. deep: how far inside its edge.
func _at(t: float, turned: float, deep: float) -> Vector2:
	var a := _way(t) + turned
	return (_spot(t) + centre + Vector2(cos(a) * (far.x - deep) * dir, sin(a) * (far.y - deep))) * C


## The teeth of a saw: fins that lean back to where it came from.
func _fins(tail: float, head: float, w: float, turned: float) -> Array[PackedVector2Array]:
	var out: Array[PackedVector2Array] = []
	var gap := teeth * 1.75 / far.x
	var next := ceilf(_way(tail) / gap) * gap
	var t := tail
	while t < head - 0.05:
		if _way(t) >= next:
			next += gap
			var u := (t - tail) / (head - tail)
			var long := teeth * clampf(w * pow(sin(PI * pow(u, 1.75) * 0.93 + 0.02), 0.72) / (thick * 0.5), 0.0, 1.0)
			if long > 0.035:
				var foot := _at(t, turned, 0.03)
				var up := (foot - _at(t, turned, 0.30)).normalized()
				var way := (_at(minf(t + 0.1, head), turned, 0.0) - _at(t, turned, 0.0)).normalized()
				out.append(PackedVector2Array([foot, foot + (up * long - way * long * 0.55) * C, foot + way * gap * far.x * 0.92 * long / teeth * C]))
		t += 0.02
	return out
