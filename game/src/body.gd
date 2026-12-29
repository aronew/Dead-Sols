class_name Body
extends Node2D
## A box that moves through the room grid. pos is the middle of the feet, in cells. Speeds are cells per 60 Hz tick.
## On stairs and slopes only the middle of the feet counts: they follow the line of the floor, and nobody loses any speed on them.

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
var downward := false           ## where two floors part, on along the lower one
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
		var slanted := level.sloped(Vector2(nx, pos.y)) or level.sloped(pos)
		var ny := pos.y
		if slanted and grounded:
			ny = minf(level.path(pos, nx, absf(s) + 0.06, downward), 1e9)
			if ny >= 1e9:
				ny = pos.y
		elif slanted and level.folds(nx):
			ny = minf(ny, _lifted(Vector2(nx, ny)))
		var hit := false
		for cy in range(int(floorf(ny - tall + 0.02)), int(floorf(ny - 0.02)) + 1):
			if level.blocks(cx, cy, side, Vector2(nx, ny), drop_y, maxf(0.3, half * 0.5 + 0.06)):
				hit = true
				break
		if hit:
			var close := (float(cx) - half - 0.0005) if side > 0 else (float(cx + 1) + half + 0.0005)
			if not slanted:
				pos.x = close
			elif level.folds(nx) and (close - pos.x) * side > 0.0:       # on a slope too she stands right at the wall, or she could not pull herself up there
				var foot := level.path(pos, close, absf(close - pos.x) + 0.06, downward) if grounded else INF
				pos = Vector2(close, foot if foot < INF else pos.y)
			wall = side
			return
		if ny < pos.y and _bumps(nx, ny - tall):
			wall = side
			return
		if slanted and not grounded:
			ny = minf(ny, _lifted(Vector2(nx, ny)))
		pos = Vector2(nx, ny)


## Would the head be in the ceiling here?
func _bumps(x: float, top: float) -> bool:
	for cx in range(int(floorf(x - half + 0.01)), int(floorf(x + half - 0.01)) + 1):
		if level.solid(cx, int(floorf(top + 0.02))):
			return true
	return false


## In the air a slope that comes nearer lifts the feet.
func _lifted(to: Vector2) -> float:
	var y := INF
	for s: Array in level.slants.get(int(floorf(to.x)), []):
		var now := Level._high(s, to.x)
		if to.y > now and (to.y < now + 1.0 if not s[4] else (pos.y <= Level._high(s, pos.x) + 0.02 and now > drop_y)):
			y = minf(y, now)
	var row := floorf(to.y)
	var cx := int(floorf(to.x))
	if y == INF and to.y - row < 0.26 and not level.solid(cx, int(row) - 1) and (level.solid(cx, int(row)) or _ends_at(cx, int(row))):
		y = row                                                # where a slope ends at the top, its last bit goes over into the floor there
	return y


## Where floors lie over each other: do the stairs somebody is over end at the top in the boards of this cell?
func _ends_at(cx: int, row: int) -> bool:
	if not level.one_way(cx, row) or row <= drop_y or not level.folds(cx):
		return false
	for s: Array in level.slants.get(int(floorf(pos.x)), []):
		if minf(s[1], s[3]) == float(row) and pos.y <= Level._high(s, pos.x) + 0.02:
			return true
	return false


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
		var at := INF
		for cy in range(int(ceilf(from - 0.02)), int(floorf(to)) + 1):      # as deep as step_x lets somebody in over an edge: or who hangs in the air there drifts into the ground
			for cx in range(x0, x1 + 1):
				if level.solid(cx, cy) or (level.one_way(cx, cy) and float(cy) > drop_y and cy >= from - 0.001):
					at = float(cy)
					break
			if at < INF:
				break
		if level.slants.has(int(floorf(pos.x))):
			var under := level.slant(pos.x, from - 0.03, maxf(to, at + half), drop_y)
			if under < at or (under < INF and not level.solid(int(floorf(pos.x)), int(at))):      # a corner alone does not stand on the floor above a slope
				at = under if under <= to else INF
		if at < INF:
			pos.y = at
			grounded = true
			vel.y = 0.0
			bump.y = 0.0
			if not was:
				landed = maxf(0.001, pos.y - fall_from)
				if drop_y < -NOWHERE:
					drop_y = NOWHERE                       # down again: from now on the boards overhead carry too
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


## Along the floor to x, through everybody who stands there: where the feet are then. In the air it goes straight on, and up any slope
## in the way.
func along(x: float, y := pos.y) -> float:
	var at := Vector2(pos.x, y)
	while absf(x - at.x) > 0.001:
		var next := at.x + clampf(x - at.x, -0.2, 0.2)
		var h := level.path(at, next, 0.26, downward) if grounded else _lifted(Vector2(next, at.y))
		at = Vector2(next, h if h < INF else at.y)
	return at.y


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
	pos.y = minf(pos.y, level.out_of(pos))                  # whatever happens, nobody stays in the ground under a slope
	vel.y *= DRAG
	bump.y *= BUMP_Y
	if absf(bump.y) < 0.0005:
		bump.y = 0.0


## Drawing position between two ticks.
func place(alpha: float) -> void:
	position = last.lerp(pos, alpha) * Art.CELL
