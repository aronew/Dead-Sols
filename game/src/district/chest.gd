class_name Chest
extends RefCounted
## Treasure: a blow or a shot opens it.

var at := Vector2.ZERO                ## the middle of its foot
var room := 0
var worth := 10                       ## pieces of gold in it
var open := false
var t := 0                            ## ticks since then
var wobble := 0.0


func _init(p: Vector2, i: int, gold: int) -> void:
	at = p
	room = i
	worth = gold


func box() -> Rect2:
	return Rect2(at.x - 0.95, at.y - 1.15, 1.9, 1.15)
