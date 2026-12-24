class_name Shutter
extends RefCounted
## A steel shutter in a wall between two rooms: a way back that has to be opened from one side. Then it stays open.

const HEARS := 4.5                    ## so near she has to come
const TIME := 20                      ## ticks it takes to roll up

var x0 := 0                           ## its first and its last column
var x1 := 0
var foot := 0                         ## the row of the floor under it
var from := 1                         ## the side it opens from: 1 on the right, -1 on the left
var up := 0.0                         ## 0 shut, 1 open
var up_last := 0.0
var moving := false
var gone := false                     ## she can go through


func _init(first: int, last: int, row: int, side: int) -> void:
	x0 = first
	x1 = last
	foot = row
	from = side


## How far she is from it, on the side it opens from. Less than 0: she is on the other one.
func gap(p: Vector2) -> float:
	return p.x - (x1 + 1) if from > 0 else x0 - p.x


## One tick. Returns whether it has just begun to open, or just let the way free: 1, 2.
func tick(p: Vector2) -> int:
	up_last = up
	if moving:
		up = minf(up + 1.0 / TIME, 1.0)
		moving = up < 1.0
		if up >= 0.6 and not gone:
			gone = true
			return 2
	elif not gone and absf(p.y - foot) < 2.4 and gap(p) > 0.0 and gap(p) < HEARS:
		moving = true
		return 1
	return 0


## Does she stand before it on the side where it stays shut?
func denies(p: Vector2) -> bool:
	return not gone and absf(p.y - foot) < 1.5 and gap(p) < -(x1 + 1 - x0) and gap(p) > -(x1 + 1 - x0) - 3.0
