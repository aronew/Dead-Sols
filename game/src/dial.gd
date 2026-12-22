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
var gilt := Node2D.new()            ## the same hand in gold. The hour repaints the stone one underneath, but never this


func turn() -> void:
	goal -= TAU + PI / 6.0


func _ready() -> void:
	add_child(gilt)
	gilt.draw.connect(func() -> void:
		if glow > 0.0:
			_hand(gilt, Art.GOLD, Art.GOLD, Art.CREAM))


func _process(delta: float) -> void:
	angle = lerpf(angle, goal, 1.0 - exp(-delta * 3.2))
	glow = move_toward(glow, 1.0 if lit else 0.0, delta * 1.5)
	gilt.modulate.a = glow
	queue_redraw()
	gilt.queue_redraw()


func _draw() -> void:
	_hand(self, Color("48627c"), Color("d9a96c"), Color("86b5ab"))


func _hand(on: Node2D, blade: Color, hub: Color, bead: Color) -> void:
	var tick := 0.012 * sin(Time.get_ticks_msec() * 0.004) if lit else 0.0
	on.draw_set_transform((at + HUB) * C, angle + tick, Vector2.ONE)
	var p := PackedVector2Array([Vector2(-0.72, -0.10), Vector2(-0.72, 0.10), Vector2(1.55, 0.075), Vector2(1.60, 0.20), Vector2(2.22, 0.0), Vector2(1.60, -0.20), Vector2(1.55, -0.075)])
	for i in p.size():
		p[i] *= C
	on.draw_colored_polygon(p, blade)
	var q := p.duplicate()
	q.append(p[0])
	on.draw_polyline(q, Art.INK, 4.0, true)
	on.draw_circle(Vector2(1.05, 0) * C, 0.24 * C, Art.INK, true, -1.0, true)
	on.draw_circle(Vector2(1.05, 0) * C, 0.18 * C, bead, true, -1.0, true)
	on.draw_circle(Vector2.ZERO, 0.26 * C, Art.INK, true, -1.0, true)
	on.draw_circle(Vector2.ZERO, 0.21 * C, hub, true, -1.0, true)
	on.draw_set_transform(Vector2.ZERO)
