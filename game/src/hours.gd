class_name Hours
extends Node2D
## The time of day. Turning the great dial sends a circle of new light across the room and repaints it behind the edge.

const TICKS := 64
const REACH := 2500.0           ## pixels; past every corner of the screen

var list: Array = []
var ramps: Array[ImageTexture] = []
var tones: Array[Image] = []        ## the same colours, for scripts: asking the graphics card for them would stall it
var paint := ShaderMaterial.new()   ## shared by every scenery sprite
var index := 0
var before := 0
var t := TICKS
var centre := Vector2.ZERO          ## pixels, in room space, so the circle stays put while the camera moves
var origin := Vector2.ZERO          ## where room space sits on screen this frame


func _init() -> void:
	list = (Art.read_json("res://art/hours.json") as Dictionary).hours
	for h: Dictionary in list:
		var img := Image.create(256, 1, false, Image.FORMAT_RGB8)
		var k := 0
		for x in 256:
			var u := x / 255.0
			while k < h.ramp.size() - 2 and u > h.ramp[k + 1][0]:
				k += 1
			var a: Array = h.ramp[k]
			var b: Array = h.ramp[k + 1]
			img.set_pixel(x, 0, Color(a[1]).lerp(Color(b[1]), clampf((u - a[0]) / (b[0] - a[0]), 0.0, 1.0)))
		ramps.append(ImageTexture.create_from_image(img))
		tones.append(img)
	paint.shader = preload("res://src/hour.gdshader")
	paint.set_shader_parameter("noon", ramps[0])
	jump_to(0)


func jump_to(i: int) -> void:
	index = i % list.size()
	before = index
	t = TICKS
	_apply()


func turn_to(i: int, from: Vector2) -> void:
	before = index
	index = i % list.size()
	centre = from
	t = 0
	_apply()


func tick() -> void:
	if t < TICKS:
		t += 1


func radius() -> float:
	var u := float(t) / TICKS
	return REACH * (u * u * (1.6 - 0.6 * u)) if t < TICKS else 1e6


## 0 while the old hour is everywhere, 1 once the new one is.
func blend() -> float:
	return clampf(float(t) / TICKS * 1.4 - 0.2, 0.0, 1.0)


func mixed(key: String) -> Variant:
	var a: Variant = list[before][key]
	var b: Variant = list[index][key]
	if a is String:
		return Color(a as String).lerp(Color(b as String), blend())
	return lerpf(a, b, blend())


## The colour the current hour gives to a brightness. Used for mist, dust and other things drawn by code.
func shade(l: float) -> Color:
	var x := int(clampf(l, 0.0, 1.0) * 255.0)
	return tones[before].get_pixel(x, 0).lerp(tones[index].get_pixel(x, 0), blend())


func _apply() -> void:
	paint.set_shader_parameter("was", ramps[before])
	paint.set_shader_parameter("now", ramps[index])
	paint.set_shader_parameter("cool_was", list[before].cool)
	paint.set_shader_parameter("cool_now", list[index].cool)
	paint.set_shader_parameter("accent_was", _matrix(list[before].accent))
	paint.set_shader_parameter("accent_now", _matrix(list[index].accent))


## Rows in the file, columns in the engine.
static func _matrix(r: Array) -> Basis:
	return Basis(Vector3(r[0][0], r[1][0], r[2][0]), Vector3(r[0][1], r[1][1], r[2][1]), Vector3(r[0][2], r[1][2], r[2][2]))


func advance(room_at: Vector2) -> void:
	origin = room_at
	paint.set_shader_parameter("centre", centre + origin)
	paint.set_shader_parameter("radius", radius())
	visible = t < TICKS
	if visible:
		queue_redraw()


## The rim of the circle, drawn as the edge of a dial.
func _draw() -> void:
	var c := centre + origin
	var r := radius()
	var thin := 1.0 - 0.5 * float(t) / TICKS
	draw_arc(c, r, 0, TAU, 160, Art.INK, 17.0 * thin, true)
	draw_arc(c, r, 0, TAU, 160, Art.GOLD, 9.0 * thin, true)
	draw_arc(c, r + 26.0, 0, TAU, 160, Art.CREAM, 3.0 * thin, true)
	var spin := t * 0.010
	for i in 60:
		var d := Vector2.from_angle(TAU * i / 60.0 + spin)
		var big := i % 5 == 0
		draw_line(c + d * (r - (44.0 if big else 26.0)), c + d * (r - 8.0), Art.INK, (12.0 if big else 7.0) * thin, true)
		draw_line(c + d * (r - (40.0 if big else 23.0)), c + d * (r - 8.0), Art.CREAM if big else Art.GOLD, (6.0 if big else 2.5) * thin, true)
