class_name PressWalker
extends Walker
## Press Walker: slow, and nothing makes it flinch. The press comes down and the floor itself hits back: jump the wave.
## Three quick blows while the arm is in the air bring it to its knees.

const WIND := 48
const LEAD := 4
const SLAM := Rect2(0.2, -3.6, 3.1, 3.8)
const BACK := Rect2(-2.3, -2.7, 4.9, 2.7)
const BACK_AT := 26


func _init() -> void:
	kind = "press"
	half = 0.78
	tall = 2.4
	hp = 260.0
	hp_max = 260.0
	heavy = 3.2
	walk = 0.020
	chase = 0.030
	turn_time = 40
	stride = 0.0196
	breach_at = 80.0
	quick = BACK_AT
	shadow = 1.05


func _ready() -> void:
	super()
	tie("knot", [[0.110, 0.210, Vector2.ZERO], [0.088, 0.190, Vector2(0.05, 0.02)]], Color("b9433a"), Color("7c302b"))


func winding_up() -> bool:
	return state == "windup" or (state == "sweep" and st < BACK_AT)


func armoured() -> bool:
	return state != "stagger"


func danger() -> Array:
	if state == "windup":
		return [WIND - st, strike_at]
	if state == "slam" and st <= LEAD:
		return [LEAD - st, strike_at]
	if state == "sweep" and st <= BACK_AT:
		return [BACK_AT - st, strike_at]
	return super()


func follow() -> void:
	# somebody at its back or between its feet: the back of the hand
	if ready_to_strike() and absf(hero.pos.x - pos.x) < 1.6 and absf(hero.pos.y - pos.y) < 1.6 and (signf(hero.pos.x - pos.x) != dir or game.rng.randf() < 0.5):
		strike_at = Rect2(pos.x - 2.5, pos.y - 2.7, 5.0, 2.7)
		go("sweep", "sweep")
		Sfx.play("raise", -9.0, 0.8)
		game.takes_turn(self)
		return
	super()


func begin() -> bool:
	var up := along(hero.pos.x) - hero.pos.y                 # how far above the floor that leads from here to there, on stairs too
	if absf(hero.pos.x - pos.x) > 6.4 or up < -0.6 or up > 2.6:
		return false
	wind("windup", "windup", SLAM)
	Sfx.play("steam", -10.0)
	return true


func act() -> void:
	match state:
		"windup":
			if st == WIND - warn:
				signal_blow("fist", 1.3)
			if st == WIND - LEAD:
				go("slam", "slam")
				game.fx.sweep(self, sprite, dir, -3.0, 5.0, 1.0, 0.7, 6.0, true)
				Sfx.play("axe", -2.0, 0.7)
		"slam":
			if st == LEAD:
				hit(24.0)
				var at := pos + Vector2(dir * 1.9, 0)
				game.fx.quake(at, 2.2, true)
				game.shudder(pos, 0.34)
				Sfx.play("slam", -1.0, 0.85)
				Sfx.play("stomp", -2.0, 0.8)
				game.freeze(3)
				var w := Shot.new()
				w.fire(game, self, "wave", at + Vector2(dir * 0.9, 0), Vector2(dir * 0.25, 0), 14.0 * power)
			if sprite.finished():
				rest(66)
		"sweep":
			if st == BACK_AT - warn:
				signal_blow("fist", 1.1)
			if st == BACK_AT - 2:
				game.fx.sweep(self, sprite, dir, 14.0, 33.0, 1.05, 0.7, 8.0, true)
				Sfx.play("axe", -3.0, 0.8)
			if st == BACK_AT:
				if hit(16.0):
					hero.bump.x = signf(hero.pos.x - pos.x) * 0.36
				game.fx.kick_up(pos, 0.0, 1.0)
				game.shudder(pos, 0.10)
			if sprite.finished():
				rest(60)


func legs() -> void:
	var was := sprite.index
	super()
	if sprite.clip.name == "walk" and sprite.index != was and sprite.index in [2, 10]:
		game.shudder(pos, 0.035)
		game.fx.kick_up(pos + Vector2(dir * 0.5, 0), 0.0, 0.5)
		Sfx.play("stomp", -13.0 - game.muffled(pos))


func flinch() -> void:
	pass


func broken() -> void:
	super()
	Sfx.play("steam", -5.0, 0.8)
	game.fx.kick_up(pos, 1.0, 1.2)
	game.fx.kick_up(pos, -1.0, 1.2)
