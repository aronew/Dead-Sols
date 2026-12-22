class_name Dial
extends Node2D
## The hand on the great dial. It is dead until the room is clear; then you can turn it back for another hour.

const C := Art.CELL
const HUB := Vector2(0, -4.13)     ## the painted centre, above the floor the dial stands on
var at := Vector2.ZERO
var lit := false
var near := false
var angle := -2.2
var goal := -2.2
var glow := 0.0


func turn() -> void:
	goal -= TAU + PI / 6.0


func _process(delta: float) -> void:
	angle = lerpf(angle, goal, 1.0 - exp(-delta * 3.2))
	glow = move_toward(glow, 1.0 if lit else 0.0, delta * 1.5)
	queue_redraw()


func _draw() -> void:
	var c := (at + HUB) * C
	var tick := 0.012 * sin(Time.get_ticks_msec() * 0.004) if lit else 0.0
	draw_set_transform(c, angle + tick, Vector2.ONE)
	var p := PackedVector2Array([Vector2(-0.72, -0.10), Vector2(-0.72, 0.10), Vector2(1.55, 0.075), Vector2(1.60, 0.20), Vector2(2.22, 0.0), Vector2(1.60, -0.20), Vector2(1.55, -0.075)])
	for i in p.size():
		p[i] *= C
	draw_colored_polygon(p, Color("48627c").lerp(Art.GOLD, glow))
	var q := p.duplicate()
	q.append(p[0])
	draw_polyline(q, Art.INK, 4.0, true)
	draw_circle(Vector2(1.05, 0) * C, 0.24 * C, Art.INK, true, -1.0, true)
	draw_circle(Vector2(1.05, 0) * C, 0.18 * C, Color("86b5ab"), true, -1.0, true)
	draw_circle(Vector2.ZERO, 0.26 * C, Art.INK, true, -1.0, true)
	draw_circle(Vector2.ZERO, 0.21 * C, Color("d9a96c").lerp(Art.GOLD, glow), true, -1.0, true)
	draw_set_transform(Vector2.ZERO)
	if near:
		var f := Art.ui_bold
		var t := "E   turn back the hour"
		var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		var o := (at + Vector2(0, -8.15)) * C - Vector2(w * 0.5, 0)
		draw_string_outline(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, 12, Art.INK)
		draw_string(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Art.CREAM)
