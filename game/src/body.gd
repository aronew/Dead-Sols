class_name Body
extends Node2D
## A box that moves through the room grid. pos is the middle of the feet, in cells. Speeds are cells per 60 Hz tick.

const FRICTION := 0.547723      # 0.3 per 30 Hz step
const BUMP_X := 0.905539        # 0.82 per step
const BUMP_Y := 0.969536        # 0.94 per step
const DRAG := 0.948683          # 0.9 per step
const GRAVITY := 0.016678       # settles at 19.5 cells per second
const NOWHERE := -1e9           # rows can be negative: a run climbs far above the room it began in

var level: Level
var pos := Vector2.ZERO
var last := Vector2.ZERO        ## position at the previous tick, for smooth drawing between ticks
var vel := Vector2.ZERO
var bump := Vector2.ZERO        ## knockback, separate from own movement
var half := 0.34
var tall := 1.8
var grounded := false
var wall := 0                   ## side blocked this tick
var ceiling := false
var drop_y := NOWHERE           ## one-way platforms above this row are ignored (dropping through)
var fall_from := 0.0
var landed := 0.0               ## height fallen, set for the one tick of landing


func box() -> Rect2:
	return Rect2(pos.x - half, pos.y - tall, half * 2.0, tall)


func step_x(d: float) -> void:
	wall = 0
	while absf(d) > 0.00001:
		var s := clampf(d, -0.4, 0.4)
		d -= s
		var nx := pos.x + s
		var side := signi(int(signf(s)))
		var edge := nx + half * side
		var cx := int(floorf(edge))
		var hit := false
		for cy in range(int(floorf(pos.y - tall + 0.02)), int(floorf(pos.y - 0.02)) + 1):
			if level.solid(cx, cy):
				hit = true
				break
		if hit:
			pos.x = (float(cx) - half - 0.0005) if side > 0 else (float(cx + 1) + half + 0.0005)
			wall = side
			return
		pos.x = nx


func step_y(d: float) -> void:
	landed = 0.0
	ceiling = false
	var was := grounded
	grounded = false
	var x0 := int(floorf(pos.x - half + 0.01))
	var x1 := int(floorf(pos.x + half - 0.01))
	if d >= 0.0:
		var from := pos.y
		var to := pos.y + d + (0.02 if was else 0.0)
		for cy in range(int(ceilf(from - 0.001)), int(floorf(to)) + 1):
			for cx in range(x0, x1 + 1):
				if level.solid(cx, cy) or (level.one_way(cx, cy) and float(cy) > drop_y):
					pos.y = float(cy)
					grounded = true
					vel.y = 0.0
					bump.y = 0.0
					if not was:
						landed = maxf(0.001, pos.y - fall_from)
					fall_from = pos.y
					return
		pos.y = from + d
		if drop_y > NOWHERE and pos.y > drop_y + 1.0:
			drop_y = NOWHERE
	else:
		var top := pos.y - tall
		var cy := int(floorf(top + d))
		for cx in range(x0, x1 + 1):
			if level.solid(cx, cy):
				# a clipped corner slides you round it instead of stopping the jump
				for off: float in [0.1, 0.2, 0.3, 0.4]:
					for s: float in [1.0, -1.0]:
						if _free(pos.x + off * s, top + d):
							pos.x += off * s
							pos.y += d
							fall_from = minf(fall_from, pos.y)
							return
				pos.y = float(cy + 1) + tall + 0.0005
				vel.y = 0.0
				bump.y = 0.0
				ceiling = true
				return
		pos.y += d
	fall_from = minf(fall_from, pos.y)


func _free(x: float, top: float) -> bool:
	for cx in range(int(floorf(x - half + 0.01)), int(floorf(x + half - 0.01)) + 1):
		for cy in range(int(floorf(top)), int(floorf(top + tall - 0.03)) + 1):
			if level.solid(cx, cy):
				return false
	return true


## One tick of the shared physics, in the order the feel depends on.
func physics(gravity := 1.0) -> void:
	step_x(vel.x + bump.x)
	if wall != 0:
		bump.x = 0.0
	vel.x *= FRICTION
	bump.x *= BUMP_X
	if absf(bump.x) < 0.0005:
		bump.x = 0.0
	if not grounded or vel.y < 0.0 or bump.y < 0.0:
		vel.y += GRAVITY * gravity
	step_y(vel.y + bump.y)
	vel.y *= DRAG
	bump.y *= BUMP_Y
	if absf(bump.y) < 0.0005:
		bump.y = 0.0


## Drawing position between two ticks.
func place(alpha: float) -> void:
	position = last.lerp(pos, alpha) * Art.CELL
