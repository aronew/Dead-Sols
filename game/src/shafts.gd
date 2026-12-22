class_name Shafts
extends Node2D
## Light leaking out of the broken sun: flat, hard-edged rays like a woodcut, never a blur.

const C := Art.CELL
const RAYS := [[-0.10, 0.10, 0.9], [0.22, 0.05, 1.2], [0.46, 0.15, 0.7], [0.80, 0.07, 1.0], [1.12, 0.12, 0.8], [1.52, 0.05, 1.3], [1.86, 0.13, 0.9], [2.34, 0.06, 1.1], [2.66, 0.11, 0.8], [3.12, 0.06, 1.0]]
var at := Vector2.ZERO
var clock := 0.0
var col := Color(1.0, 0.96, 0.82)


func advance(delta: float) -> void:
	clock += delta
	queue_redraw()


func _draw() -> void:
	var c := at * C
	for r: Array in RAYS:
		var a: float = r[0] + sin(clock * 0.11 * r[2] + r[0] * 3.0) * 0.05
		var w: float = r[1] * (1.0 + 0.25 * sin(clock * 0.23 * r[2] + r[0] * 7.0))
		var k := 0.17 * (0.65 + 0.35 * sin(clock * 0.37 * r[2] + r[0] * 5.0))
		var d0 := Vector2(cos(a - w * 0.5), sin(a - w * 0.5))
		var d1 := Vector2(cos(a + w * 0.5), sin(a + w * 0.5))
		var near := Color(col, k)
		var far := Color(col, 0.0)
		draw_polygon(PackedVector2Array([c + d0 * 1.0 * C, c + d0 * 17.0 * C, c + d1 * 17.0 * C, c + d1 * 1.0 * C]), PackedColorArray([near, far, far, near]))
