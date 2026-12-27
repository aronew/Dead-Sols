class_name Archer
extends Walker
## Reed Archer: always the same slow draw, one held breath, and the arrow. Close in, and the archer hops away. Your blade sends an arrow straight back.

const DRAW := 44
const LOCK := 9                 ## the line stands still this long before the arrow flies
const ROD := Rect2(-0.2, -2.2, 2.6, 2.2)
const ROD_AT := 21

var aim := Vector2.RIGHT
var low := false                ## aiming down at somebody below
var hop_wait := 0
var loosed := 99                ## ticks since the string was let go


func _init() -> void:
	kind = "archer"
	machine = false
	half = 0.34
	tall = 2.0
	hp = 70.0
	hp_max = 70.0
	heavy = 0.85
	walk = 0.030
	chase = 0.066
	turn_time = 12
	stride = 0.0345
	rest_time = 14
	quick = ROD_AT


func _ready() -> void:
	super()
	tie("knot", [[0.082, 0.150, Vector2(-0.03, 0)], [0.066, 0.135, Vector2(-0.03, 0.02)]], Color("b9433a"), Color("7c302b"), true)
	tie("sash", [[0.078, 0.125, Vector2.ZERO], [0.064, 0.115, Vector2(0.03, 0)]], Color("b9433a"), Color("7c302b"))


func winding_up() -> bool:
	return state == "draw" or (state == "rod" and st < ROD_AT)


func danger() -> Array:
	if state == "rod" and st <= ROD_AT:
		return [ROD_AT - st, strike_at]
	return super()


func think() -> void:
	hop_wait = maxi(hop_wait - 1, 0)
	loosed += 1
	super()
	var tip := 0.0
	if state in ["draw", "shoot"]:                       # the drawings aim level or steeply down; the rest is a small turn of the whole figure
		tip = clampf((atan2(aim.y, absf(aim.x)) - (deg_to_rad(30.0) if low else 0.0)) * 0.6, -0.13, 0.13) * dir
	sprite.rotation = lerpf(sprite.rotation, tip, 0.25)


func look(_ahead := 15.0, _behind := 7.0, _up := 4.5, _down := 2.5) -> bool:
	return super(17.0, 8.0, 5.0, 8.5)


func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if signf(d) != dir and gap > 0.3:
		if turn == 0:
			turn_round()
		return
	var even := absf(hero.pos.y - pos.y) < 1.6
	if gap < 3.2 and even and hop_wait == 0 and _room_behind(3):
		hop_wait = 130
		go("hop", "hop")
		bump = Vector2(-dir * 0.32, 0.0)
		vel.y = -0.22
		grounded = false
		game.fx.kick_up(pos, dir, 0.6)
		Sfx.play("jump", -13.0, 1.1)
		return
	if not ready_to_strike():
		if turn == 0 and game.company(self):
			prowl(gap, clampf(gap, 5.0, 11.0))
		return
	if reaches(ROD):
		wind("rod", "strike", ROD)
	elif gap < 16.0 and (gap > 2.4 or not even) and level.sees(_bow(), _heart()):
		aim = _aim()
		low = aim.y > 0.30
		wind("draw", "drawlow" if low else "draw", Rect2())
		Sfx.play("draw", -9.0)


func act() -> void:
	match state:
		"draw":
			if st < DRAW - LOCK:
				aim = aim.slerp(_aim(), 0.16)
				if signf(aim.x) != dir:
					aim.x = 0.05 * dir
			if st == DRAW - warn:
				signal_blow("hand", 0.8)
			if st >= DRAW:
				go("shoot", "shootlow" if low else "shoot")
				loosed = 0
				var a := Shot.new()
				a.fire(game, self, "arrow", _bow() + aim * 0.5, aim * 0.42, 13.0 * power)
				Sfx.play("bow", -4.0)
				game.fx.wind(_bow() + Vector2(0, 0.25), dir, 2, 0.4, 1.3)
		"shoot":
			if sprite.finished():
				rest(58)
		"hop":
			if st > 6 and grounded:
				game.fx.kick_up(pos, 0.0, 0.5)
				cooldown = mini(cooldown, 6)
				go("chase", "idle")
		"rod":
			pace = 9.0 / (ROD_AT - 3.0) if st < ROD_AT - 3 else 1.0      # raised slowly, brought down fast
			if st == ROD_AT - warn:
				signal_blow("hand", 0.8)
			if st == ROD_AT:
				Sfx.play("swing3", -6.0, 1.1)
				game.fx.wind(pos + Vector2(dir * 1.2, -0.5), dir, 4, 1.2, 1.5)
				if hit(9.0):
					hero.bump.x = dir * 0.30
			if sprite.finished():
				rest(50)


func _room_behind(n: int) -> bool:
	for k in range(1, n + 1):
		var x := pos.x - dir * (half + k)
		if level.blocks(int(floorf(x)), int(floorf(pos.y - 0.5)), -int(dir)) or not level.goes_on(pos, x):
			return false
	return true


func _heart() -> Vector2:
	return hero.pos + Vector2(0, -1.0)


func _bow() -> Vector2:
	return pos + _turned("hand", Vector2(dir * 0.7, -1.4))


func _turned(n: String, fallback := Vector2(0, -1.2)) -> Vector2:
	return sprite.anchor(n, fallback).rotated(sprite.rotation)


func _aim() -> Vector2:
	var v := _heart() - (pos + Vector2(dir * 0.7, -1.4))
	var a := clampf(atan2(v.y, maxf(absf(v.x), 0.2)), -0.45, 0.95)
	return Vector2(cos(a) * dir, sin(a))


## The string, the arrow on it, and the line it will fly.
func _draw_over() -> void:
	var C := Art.CELL
	var top := _turned("top") * C
	var foot := _turned("low") * C
	var nock := (top + foot) * 0.5
	var drawn := state == "draw" and sprite.time >= 8
	if drawn:
		nock = _turned("draw") * C
		var at := _turned("hand") * C
		var way := (at - nock).normalized() if at.distance_to(nock) > 6.0 else aim
		way = way.slerp(aim, clampf((st - 12.0) / 10.0, 0.0, 1.0)) if st > 12 else way
		game.fx.aim_line(over, at + aim * 0.7 * C, aim, 15.0 * clampf((st - 10.0) / 14.0, 0.0, 1.0), st >= DRAW - LOCK)
		Shot.draw_arrow(over, nock, way)
	elif loosed < 16:                                    # it hums
		var n := (foot - top).normalized().orthogonal()
		nock += n * sin(loosed * 2.4) * 0.09 * C * (1.0 - loosed / 16.0)
	over.draw_polyline(PackedVector2Array([top, nock, foot]), Fx.INK, 1.7, true)
