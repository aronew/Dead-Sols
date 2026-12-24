class_name Lift
extends RefCounted
## A platform that goes by itself between two floors. It comes when she is near one of them, waits until she stands on it, and leaves.
## Does she get on while it is still coming, it turns round with her at once.
## For the ground it is a floor of boards: she can jump through it, and drop through it. tools/district/check.js knows how long it takes.

const SPEED := 0.2                    ## cells a tick when it takes her along: 12 a second
const EMPTY := 0.34                   ## and when it only comes to fetch her
const PULL := 0.0084                  ## how softly it starts and stops
const WAIT := 26                      ## ticks from her step onto it until it leaves
const HEARS := 9.0                    ## so far away it notices her

var x0 := 0                           ## its first and its last column
var x1 := 0
var top := 0.0                        ## the rows of its two floors
var foot := 0.0
var slab: Array = []                  ## itself, as the level knows it: from x, y to x, y, boards
var y := 0.0
var last := 0.0
var shown := 0.0                      ## where it is drawn, between the two
var vel := 0.0
var goal := 0.0
var wait := 0
var on := false                       ## she stands on it
var hop := false                      ## she has jumped up from it and is in the air over it: she still rides
var falls := false                    ## she has let herself drop through it and is not below it yet
var been := false                     ## it has taken her along: it leaves again once she has stepped off and on
var throw := 0.0                      ## the speed she keeps when she jumps off while it rises


func _init(first: int, last_: int, high: float, low: float) -> void:
	x0 = first
	x1 = last_
	top = high
	foot = low
	y = low
	last = low
	shown = low
	goal = low
	slab = [float(x0), y, float(x1 + 1), y, true]


## It stands in this row, with her on it if she is there, and stays: for pictures and tests.
func put(row: float) -> void:
	y = row
	last = row
	shown = row
	goal = row
	vel = 0.0
	wait = 0
	been = true
	on = false
	hop = false
	falls = false
	throw = 0.0
	slab[1] = row
	slab[3] = row


func over(x: float) -> bool:
	return x >= x0 and x < x1 + 1


func tick(her: Hero) -> void:
	last = y
	if her.state == Hero.S.CUT and her.st < 8 and (on or over(her.pos.x)):
		return                                         # everything stands still while she cuts straight through: the way she has seen stays as it is
	var stood := on
	on = her.grounded and over(her.pos.x) and absf(her.pos.y - y) < (0.05 if stood else 0.004)
	var above := not her.grounded and over(her.pos.x)
	if stood and above and her.drop_y > y:
		falls = true
		her.vel.y = maxf(her.vel.y, vel)
	falls = falls and above and her.pos.y < y + 0.5 and her.drop_y > Body.NOWHERE
	hop = (stood or hop) and above and not falls and her.pos.y < y + 0.5
	if y == goal:
		_stand(her)
	elif on and not been and absf(goal - y) > 0.25 and her.state != Hero.S.DEAD:
		_leave(foot if goal == top else top)
	if y != goal:
		_go()
	var d := y - last
	slab[1] = y
	slab[3] = y
	if on:
		her.pos.y = y
		throw = minf(d, 0.0)                           # what she keeps of it if she jumps off now
		if y != goal:
			_tuck(her)
	elif her.grounded:
		throw = 0.0
	elif falls:                                        # it may not catch her again on its own way down
		throw = 0.0
		her.drop_y = maxf(her.drop_y, y + 1.0)
		if her.pos.y < y:
			her.step_y(y - her.pos.y)
	elif d < 0.0 and over(her.pos.x) and her.vel.y + her.bump.y > d and her.pos.y > y - 0.001 and her.pos.y < last + 0.05 and y > her.drop_y:
		her.pos.y = y - 0.001                          # it comes up under her feet
		throw = 0.0
	elif throw < -0.01:
		if stood and her.vel.y > -0.05:                # she has walked off it
			throw = 0.0
		else:
			her.step_y(throw)
			throw *= 0.93


func _stand(her: Hero) -> void:
	if her.state == Hero.S.DEAD:
		return
	var other := foot if y == top else top
	if on:
		wait += 1
		if wait > WAIT and not been:
			_leave(other)
		return
	wait = 0
	if hop:
		return
	been = false
	if absf(her.pos.x - (x0 + x1 + 1) * 0.5) < (x1 + 1 - x0) * 0.5 + HEARS and absf(her.pos.y - other) < 3.0:
		goal = other


func _leave(to: float) -> void:
	goal = to
	been = true
	Sfx.play("unlock", -12.0, 0.7)


func _go() -> void:
	var d := goal - y
	var most := minf(SPEED if on or been else EMPTY, sqrt(2.0 * PULL * absf(d)) + 0.004)
	var pull := PULL * (1.0 if absf(vel) < most else 2.2)
	if vel * d < 0.0:                                  # it turns round
		pull = PULL * 4.0
	vel = move_toward(vel, signf(d) * most, pull)
	if absf(d) <= absf(vel) + 0.004:
		y = goal
		vel = 0.0
		wait = 0
		Sfx.play("clank", -20.0, 0.8)
	else:
		y = clampf(y + vel, top, foot)


## She stands with a shoulder over the edge of it: before a wall or a floor comes past there she moves in. Unless she is on her way out:
## then only what is beside her already can stop her.
func _tuck(her: Hero) -> void:
	var ahead := clampf(y + vel * 8.0, top, foot)
	for side: float in [-1.0, 1.0]:
		var cx := floori(her.pos.x + her.half * side)
		if cx >= x0 and cx <= x1:
			continue
		var to := y if her.pad.x * side > 0.0 else ahead
		for cy in range(floori(minf(y, to) - her.tall + 0.02), floori(maxf(y, to) - 0.02) + 1):
			if her.level.solid(cx, cy):
				her.pos.x = move_toward(her.pos.x, x1 + 1 - her.half - 0.0005 if side > 0.0 else x0 + her.half + 0.0005, 0.1)
				break
