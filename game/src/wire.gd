class_name WireJack
extends Walker
## Wire Jack: keeps his distance and throws a hook on a wire. It drags you to his boot. Strike the hook out of the air, and it is him who is pulled over.

const WIND := 32
const LOCK := 10
const KICK := Rect2(-0.1, -2.1, 2.5, 2.1)
const KICK_AT := 16             ## six ticks more than the drawing needs: he holds the raised knee
const FAR := 8.2

var aim := Vector2.RIGHT
var hook: Shot
var hop_wait := 0
var caught := false


func _init() -> void:
	kind = "wire"
	machine = false
	half = 0.36
	tall = 2.0
	hp = 85.0
	hp_max = 85.0
	heavy = 0.9
	walk = 0.0
	chase = 0.092
	turn_time = 9
	stride = 0.066
	rest_time = 10
	quick = KICK_AT
	keep = 5.4


func winding_up() -> bool:
	return state == "windup" or (state == "kick" and st < KICK_AT)


## The hook, the pull and the boot are one blow.
func strikes() -> bool:
	return super() or state == "throw" or (state == "reel" and caught)


func armoured() -> bool:
	return state == "kick"


func danger() -> Array:
	if state == "kick" and st <= KICK_AT:
		return [KICK_AT - st, strike_at]
	return super()


func think() -> void:
	hop_wait = maxi(hop_wait - 1, 0)
	super()
	sprite.rotation = 0.0


func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if signf(d) != dir and gap > 0.3:
		if turn == 0:
			turn_round()
		return
	if gap < 3.0 and hop_wait == 0 and _room_behind(3):
		_hop()
		return
	if ready_to_strike():
		if reaches(KICK):
			_kick()
			return
		if gap > 2.6 and gap < FAR - 0.4 and absf(_heart().y - _hand().y) < 2.2 and level.sees(middle(), _heart()):
			aim = _aim()
			wind("windup", "windup", Rect2())
			return
	if turn == 0 and game.company(self):
		prowl(gap)
	elif turn == 0 and gap > 6.2:
		want = chase
	elif turn == 0 and gap > 4.6 and cooldown > 20:
		want = chase * 0.5


func act() -> void:
	match state:
		"windup":
			if st % 10 == 2:
				Sfx.play("wire", -16.0, 1.0 + st * 0.012)
			if st < WIND - LOCK:
				aim = aim.slerp(_aim(), 0.2)
			if st == WIND - warn:
				signal_blow("hand", 0.8)
			if st >= WIND:
				go("throw", "throw")
		"throw":
			if st == 3:
				hook = Shot.new()
				hook.fire(game, self, "hook", _hand(), aim * 0.74, 8.0 * power)
				Sfx.play("wire", -5.0)
				game.fx.wind(_hand() + Vector2(0, 0.3), dir, 2, 0.5, 1.6)
			if st > 3 and (not is_instance_valid(hook) or hook.back):
				go("reel", "reel")
		"reel":                                              # the wire comes back empty: he is wide open
			if st % 12 == 1:
				Sfx.play("reel", -14.0)
			if caught and st >= 9:
				caught = false
				_kick()
			elif not caught and st >= 34:
				rest(40)
		"kick":
			pace = 1.0 if st >= KICK_AT - 4 else 0.5
			if st == 1:
				signal_blow("footF", 0.8)
			if st == KICK_AT:
				vel.x += dir * 0.10
				Sfx.play("swing3", -6.0, 1.2)
				game.fx.wind(pos + Vector2(dir * 1.6, -0.6), dir, 3, 0.8, 1.5)
				if hit(11.0):
					hero.bump = Vector2(dir * 0.34, -0.12)
			if sprite.finished():
				rest(50)
		"hop":
			if st == 4:
				bump = Vector2(-dir * 0.30, 0.0)
				vel.y = -0.21
				grounded = false
				game.fx.kick_up(pos, dir, 0.6)
				Sfx.play("jump", -13.0, 1.2)
			if st > 8 and grounded:
				game.fx.kick_up(pos, 0.0, 0.5)
				cooldown = mini(cooldown, 8)
				go("chase", "walk")


func _hop() -> void:
	hop_wait = 110
	go("hop", "hop")


func _kick() -> void:
	wind("kick", "kick", KICK)


func _room_behind(n: int) -> bool:
	for k in range(1, n + 1):
		var x := pos.x - dir * (half + k)
		if level.blocks(int(floorf(x)), int(floorf(pos.y - 0.5)), -int(dir)) or not level.goes_on(pos, x):
			return false
	return true


func _heart() -> Vector2:
	return hero.pos + Vector2(0, -1.05)


func _hand() -> Vector2:
	return pos + sprite.anchor("hand", Vector2(dir * 0.8, -1.4))


func _aim() -> Vector2:
	var v := _heart() - (pos + Vector2(dir * 0.9, -1.32))
	return Vector2(dir, clampf(v.y / maxf(absf(v.x), 0.5), -0.34, 0.34)).normalized()


## The hook has the hero: a hard pull, then the boot. There is time to roll out of it.
func got_him() -> void:
	if state != "throw":
		return
	caught = true
	hero.bump = Vector2(-dir * clampf((absf(hero.pos.x - pos.x) - 1.5) / 9.6, 0.0, 0.62), -0.07)
	hero.safe = 4
	go("reel", "reel")
	Sfx.play("reel", -6.0, 1.3)


## His own hook, struck back along the wire: he is torn off his feet and lands in front of the blade.
func yanked() -> void:
	caught = false
	bump.x = dir * clampf((absf(hero.pos.x - pos.x) - 1.7) / 10.6, 0.10, 0.55)
	vel.y = -0.10
	grounded = false
	game.fx.wind(pos, dir, 6, 1.8, 2.6)
	breach = 0.0
	broken()


func flinch() -> void:
	caught = false
	super()


func _draw_over() -> void:
	if state == "windup" and st > 4:
		game.fx.aim_line(over, (_hand() - pos + aim * 0.7) * Art.CELL, aim, FAR * clampf((st - 4.0) / 12.0, 0.0, 1.0), st >= WIND - LOCK)
		# the wire whirls over his head: a flat loop, seen from the side
		var c := (_hand() - pos) * Art.CELL
		var a := st * 0.62
		var r := (0.55 + 0.35 * minf(st / 16.0, 1.0)) * Art.CELL
		var line := PackedVector2Array()
		for i in 17:
			var b := a - i * 0.33
			var k := 1.0 - i / 17.0 * 0.85
			line.append(c + Vector2(cos(b) * r * k, sin(b) * r * 0.42 * k - 0.10 * Art.CELL * k))
		line.append(c)
		over.draw_polyline(line, Fx.INK, 2.4, true)
		Shot.draw_hook(over, line[0], (line[0] - line[1]).angle())
