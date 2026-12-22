class_name Glow
extends Node2D
## Light in flat steps: a few hard-edged discs, one inside the other, the way a printmaker shows a lamp.

const C := Art.CELL
var room: Room
var layer := ""
var hours: Hours
var spots: Array = []           ## fixed lights: [Vector2 cells, size, key of colour, key of strength]
var clock := 0.0


func _init() -> void:
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = m


func _process(delta: float) -> void:
	clock += delta
	queue_redraw()


func _draw() -> void:
	var beat := floorf(clock * 7.5)                        # the flicker is drawn on eights
	var k: float = hours.mixed("halo")
	for p: Room.Prop in room.lamps.get(layer, []):
		var s := absf(p.base_scale.y) * p.px / C
		var at := p.node.position + Vector2(0, 2.0 * s * C).rotated(p.node.rotation)
		var f := 1.0 + 0.035 * sin(beat * 1.7 + p.phase * 9.0)
		_disc(at, 1.75 * s * f, Color(1.0, 0.70, 0.30), 0.085 * k)
		_disc(at, 1.05 * s * f, Color(1.0, 0.76, 0.38), 0.105 * k)
		_disc(at, 0.50 * s * f, Color(1.0, 0.86, 0.55), 0.150 * k)
	for q: Array in spots:
		var col: Color = hours.mixed(q[2])
		var kk: float = hours.mixed(q[3])
		for i in 4:
			var f := 1.0 + 0.018 * sin(clock * 0.8 - i * 0.9)
			_disc(q[0] * C, q[1] * [1.0, 1.75, 2.75, 4.1][i] * f, col, [0.16, 0.085, 0.060, 0.045][i] * kk)


func _disc(at: Vector2, r: float, col: Color, a: float) -> void:
	draw_circle(at, r * C, Color(col, clampf(a, 0.0, 1.0)), true, -1.0, true)
