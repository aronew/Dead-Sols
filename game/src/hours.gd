class_name Hours
extends Node2D
## The time of day. When it changes, a circle of new light runs across the picture; behind its edge every colour is new.

const TICKS := 64
const REACH := 34.0                 ## cells; past every corner of the picture

var scenery: Scenery
var index := 0
var before := 0
var t := TICKS
var centre := Vector2.ZERO          ## in cells of the room, so the circle stays put while the camera moves
var eye := Vector2.ZERO             ## the top left corner of the picture
var scale_ := 83.0                  ## pixels per cell on screen
var dial := false                   ## it comes out of a clock: its rim is drawn as the edge of a dial


func jump_to(i: int) -> void:
	index = i % scenery.hours.size()
	before = index
	t = TICKS
	scenery.show_hours(before, index)


func turn_to(i: int, from: Vector2, clock := false) -> void:
	dial = clock
	before = index
	index = i % scenery.hours.size()
	centre = from
	t = 0
	scenery.show_hours(before, index)


func tick() -> void:
	if t < TICKS:
		t += 1


func radius() -> float:
	var u := float(t) / TICKS
	return REACH * (u * u * (1.6 - 0.6 * u)) if t < TICKS else 1e6


## 0 while the old hour is everywhere, 1 once the new one is.
func blend() -> float:
	return clampf(float(t) / TICKS * 1.4 - 0.2, 0.0, 1.0)


func title() -> String:
	return scenery.hours[index].name


## What the station clock says.
func time() -> float:
	return float(scenery.hours[index].get("time", 5.17))


## The light the characters stand in.
func tint() -> Color:
	return Color(scenery.hours[before].get("tint", "#ffffff") as String).lerp(Color(scenery.hours[index].get("tint", "#ffffff") as String), blend())


func advance(corner: Vector2, px: float) -> void:
	eye = corner
	scale_ = px
	if t < TICKS and dial:
		centre = scenery.clock_middle()       # it keeps growing out of the clock while the camera moves
	scenery.spread(centre - eye, radius())
	visible = t < TICKS
	if visible:
		queue_redraw()


## The rim of the circle.
func _draw() -> void:
	var c := (centre - eye) * scale_
	var r := radius() * scale_
	var u := float(t) / TICKS
	var thin := 1.0 - 0.5 * u
	draw_arc(c, r, 0, TAU, 160, Art.INK, 13.0 * thin, true)
	draw_arc(c, r, 0, TAU, 160, Art.CREAM, 8.0 * thin, true)
	draw_arc(c, r + 22.0, 0, TAU, 160, Color(Art.CREAM, 0.8), 2.5 * thin, true)
	if not dial:
		return
	var spin := t * 0.010
	var small := clampf(r / 190.0, 0.0, 1.0)              # while it is still tiny its marks would run into each other
	if small < 0.3:
		return
	for i in 60:
		var d := Vector2.from_angle(TAU * i / 60.0 + spin)
		var big := i % 5 == 0
		draw_line(c + d * (r - (46.0 if big else 24.0) * small), c + d * (r - 9.0 * small), Art.INK, (12.0 if big else 6.0) * thin * small, true)
		draw_line(c + d * (r - (42.0 if big else 21.0) * small), c + d * (r - 9.0 * small), Art.RED if big else Art.CREAM, (7.0 if big else 2.5) * thin * small, true)
