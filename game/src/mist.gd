class_name Mist
extends Node2D
## Pale air that settles behind the walkway, so anything standing on it reads as a clear silhouette.

const C := Art.CELL
var hours: Hours
var line := 10.5                ## cells down the screen where the floor is
var clock := 0.0
var wide := 26.6667             ## cells across the screen


func advance(delta: float, floor_line: float) -> void:
	clock += delta
	line = lerpf(line, floor_line, 1.0 - exp(-delta * 5.0))
	queue_redraw()


func _draw() -> void:
	var col := hours.shade(hours.mixed("mist"))
	for k in 3:                 # three flat sheets with slow, uneven tops
		var top: float = line - [5.2, 3.3, 1.7][k]
		var pts := PackedVector2Array()
		var cols := PackedColorArray()
		var a: float = [0.10, 0.12, 0.16][k]
		var n := ceili(wide * 1.2)
		for i in n + 1:
			var x := i * C / 1.2
			pts.append(Vector2(x, (top + 0.22 * sin(i * 0.55 + clock * (0.16 + 0.07 * k) + k * 2.0) + 0.12 * sin(i * 1.3 - clock * 0.21)) * C))
			cols.append(Color(col, a))
		pts.append(Vector2(n * C / 1.2, 1100))
		pts.append(Vector2(0, 1100))
		cols.append(Color(col, a))
		cols.append(Color(col, a))
		draw_polygon(pts, cols)
