class_name Lightline
extends Node2D
## A thread of light on the end of her weapon: it runs along the way the end has taken, and rises from it while she stands. It never lies across her:
## what points ahead of her has a short one that ends before her, what trails behind her a long one.

const C := Art.CELL
const RISES := 0.023                         ## so far the air carries every bit of it up in a tick
const CLEAR := 0.40                          ## so far before her middle, or behind it, it ends
const FADES := 8                             ## and after so many ticks nothing is left of what she has left behind

var pts: Array[Vector2] = []                 ## in cells, the newest last
var long := 0                                ## for so many ticks a bit of it stays
var wide := 0.0                              ## how wide it is, in pixels of the stage
var leans := 0.007                           ## and how far the air carries it away from where she looks, in a tick
var fill := Color.WHITE
var tone := Color.WHITE
var clock := 0
var side := 0.0
var gone: Array[Array] = []                  ## what she has left behind by turning round or by a leap: it hangs in the air and gets shorter,
var cuts: Array[int] = []                    ## at both ends by so many bits a tick


func _init() -> void:
	material = Pen.FLAT


## spins: she turns head over heels, and it goes round her.
func tick(at: Vector2, feet: Vector2, dir: float, spins := false) -> void:
	clock += 1
	if pts and (long == 0 or dir != side or pts[pts.size() - 1].distance_to(at) > 1.2):
		lets_go()
	side = dir
	for i in range(gone.size() - 1, -1, -1):
		_float(gone[i], dir, 24)
		gone[i] = gone[i].slice(cuts[i], -cuts[i])
		if gone[i].size() < 6:
			gone.remove_at(i)
			cuts.remove_at(i)
	if long > 0:
		_float(pts, dir, long)
		pts.append(at)
		while pts.size() > long:
			pts.pop_front()
		if not spins:
			_clears(at.x - feet.x, feet.x)
	set_meta("feet", feet)
	queue_redraw()


## Its end is before her or behind her: the thread stays on that side.
func _clears(far: float, x: float) -> void:
	if absf(far) < CLEAR:
		return
	for i in range(pts.size() - 2, -1, -1):
		if (pts[i].x - x) * signf(far) < CLEAR:
			pts = pts.slice(i + 1)
			return


## The end of it goes on without what is there now.
func lets_go() -> void:
	if pts.size() > 5:
		gone.append(pts)
		cuts.append(ceili(pts.size() * 0.5 / FADES))
	pts = []


## Nothing of it is left: she is somewhere else.
func clear() -> void:
	pts = []
	gone = []
	cuts = []
	queue_redraw()


## A train or a lift takes it along with her.
func goes_along(by: Vector2) -> void:
	for what: Array in [pts] + gone:
		for i in what.size():
			what[i] += by


## The air carries every bit of it.
func _float(what: Array, dir: float, whole: int) -> void:
	var n := what.size()
	for i in n:
		var u := float(n - i) / whole                                   # 0 at the weapon, 1 at the end of the thread
		what[i] += Vector2(-leans * dir + 0.022 * u * sin(clock * 0.10 + u * 5.0), -RISES)


func _draw() -> void:
	for old in gone:
		_line(old, false)
	_line(pts, true)


func _line(what: Array, held: bool) -> void:
	var n := what.size()
	if n < 4:
		return
	var feet: Vector2 = get_meta("feet", Vector2.ZERO)
	var line := PackedVector2Array()
	for p: Vector2 in what:
		line.append((p - feet) * C)
	for _k in 5:                                            # her drawings change every few ticks, the light runs on evenly
		var soft := line.duplicate()
		for i in range(1, n - 1):
			soft[i] = (line[maxi(i - 2, 0)] + line[i - 1] * 2.0 + line[i] * 3.0 + line[i + 1] * 2.0 + line[mini(i + 2, n - 1)]) / 9.0
		line = soft
	var a := PackedVector2Array()
	var b := PackedVector2Array()
	var c := PackedVector2Array()
	for i in n:
		var d := (line[mini(i + 1, n - 1)] - line[maxi(i - 1, 0)]).normalized()
		var s := Vector2(-d.y, d.x)
		var u := float(i) / (n - 1)
		var w := wide * 0.5 * pow(u, 0.8) * (1.0 - 0.9 * smoothstep(0.90 if held else 0.45, 1.0, u))
		a.append(line[i] + s * w)
		b.append(line[i] - s * w)
		c.append(line[i] + s * w * 0.1)
	Pen.band(self, a, b, tone)
	if wide > 3.0:
		Pen.band(self, a, c, fill)
