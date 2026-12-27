class_name Tech
extends Walker
## Hollow Tech: stands like something switched off, then brings all of its weight down at once.
## Nearly half of the time a second blow is already coming round from behind it.

const WIND := 36                ## ticks from raising the cleaver to the hit
const LEAD := 4                 ## the falling blade is drawn this many ticks before it lands
const CHOP := Rect2(-0.5, -3.1, 3.5, 3.3)
const LOW := Rect2(-0.4, -2.1, 3.7, 2.2)

var second := false


func _init() -> void:
	kind = "tech"
	half = 0.40
	tall = 2.45
	hp = 120.0
	hp_max = 120.0
	heavy = 1.25
	quick = WIND


func winding_up() -> bool:
	return state == "windup" or (state == "sweep" and st < 20)


func strikes() -> bool:
	return super() or (state == "strike" and second and st <= 20)


func armoured() -> bool:
	return (state == "windup" and st > WIND - 31) or state in ["strike", "sweep"]


func danger() -> Array:
	if state == "windup":
		return [WIND - st, strike_at]
	if state == "strike" and st <= LEAD:
		return [LEAD - st, strike_at]
	if state == "sweep" and st <= 20:
		return [20 - st, strike_at]
	return super()


func begin() -> bool:
	if not reaches(CHOP):
		return false
	second = game.rng.randf() < 0.45
	wind("windup", "windup", CHOP)
	return true


func act() -> void:
	match state:
		"windup":
			if st == WIND - warn:
				signal_blow()
			if st == WIND - LEAD:
				go("strike", "strike")
				game.fx.sweep(self, sprite, dir, -3.0, 6.0, 1.10, 0.66, 6.0, true)
				Sfx.play("axe", -4.0)
		"strike":
			if st == LEAD:
				hit(18.0)
				var at := pos + Vector2(dir * 2.6, 0)
				game.fx.kick_up(at, dir, 0.9)
				game.fx.sparks(at + Vector2(0, -0.1), -dir, 4, 0.22)
				game.shudder(pos, 0.08)
			if st == 20 and second and reaches(LOW):
				strike_at = ahead(LOW)
				go("sweep", "sweep")
			elif sprite.finished():
				rest()
		"sweep":
			if st == 20 - warn:
				signal_blow("hand", 0.9)
			if st == 17:
				game.fx.sweep(self, sprite, dir, 10.0, 25.0, 1.10, 0.60, 7.0, true)
				Sfx.play("axe", -4.0, 1.14)
			if st == 20:
				hit(15.0)
				game.fx.kick_up(pos + Vector2(dir * 0.8, 0), dir, 0.6)
			if sprite.finished():
				rest()
