class_name Zealot
extends Mob
## Tall walker with a crescent axe. One big readable swing, sometimes with a second one hidden behind it.

const WALK := 0.0335            # 2 cells a second on patrol
const CHASE := 0.062            # 3.7 when it has seen you
const WIND := 36                # 0.6 s from raising the axe to the hit
const WARN := 19                # the red glint comes 0.32 s before every hit
const SWING_LEAD := 4           # the strike drawing starts this many ticks before it lands
const COOL := 63
const AREA := Rect2(-0.6, -3.0, 3.8, 3.2)

var turn := 0
var area := Rect2()
var second := false
var speed := 0.0
var stun := 0


func _init() -> void:
	kind = "zealot"
	half = 0.42
	tall = 2.5
	hp = 130.0
	hp_max = 130.0
	hp_shown = 130.0
	heavy = 1.35


func winding_up() -> bool:
	return state == "windup" or (state == "sweep" and st < 20)


func armoured() -> bool:
	return (state == "windup" and st > WIND - 31) or state == "strike" or state == "sweep"


func think() -> void:
	look()
	var want := 0.0
	match state:
		"": go("patrol", "walk")
		"patrol":
			if turn == 0:
				want = WALK
			if aware():
				go("notice", "idle")
				threat = maxf(threat, 4.0)
				Sfx.play("notice", -9.0)
		"notice":
			if st >= 14:
				go("chase", "walk")
		"chase":
			var d := hero.pos.x - pos.x
			if not aware():
				go("patrol", "walk")
			elif signf(d) != dir and absf(d) > 0.3:
				if turn == 0:
					turn = 17
			elif _in_reach():
				if cooldown == 0 and global_cd == 0 and micro == 0:
					_wind()
			elif turn == 0:
				want = CHASE
		"windup":
			if st == WIND - WARN:
				_warn()
			if st == WIND - SWING_LEAD:
				go("strike", "strike")
		"strike":
			if st == SWING_LEAD:
				_hit(18.0)
				game.fx.slash(self, dir, Vector2(0.10, -1.55), Vector2(3.0, 2.5), -140, 30, 0.44, 0.0, true, 11)
				game.fx.dust(pos + Vector2(dir * 2.7, 0), dir, 4, 0.17)
				Sfx.play("axe", -3.0)
				room.stir(pos + Vector2(dir * 1.8, 0), dir * 2.4, 2.2)
				if absf(hero.pos.x - pos.x) < 9.0:
					game.kick(Vector2(0, 0.07))
			if st == 20 and second and _in_reach():
				go("sweep", "sweep_up")
				area = _area()
			elif sprite.finished():
				_rest()
		"sweep":
			if st == 2:
				_warn()
			if st == 20:
				_hit(15.0)
				game.fx.slash(self, dir, Vector2(0.10, -1.60), Vector2(2.7, 2.6), 130, -110, 0.42, 0.0, true, 11)
				Sfx.play("axe", -4.0, 1.12)
			if sprite.finished():
				_rest()
		"rest":
			if st >= 18:
				go("chase", "walk")
		"flinch":
			if st >= 12:
				go("chase", "walk")
		"stagger":
			if st >= stun:
				_rest()
	if turn > 0:
		turn -= 1
		if turn == 0:
			dir = -dir
	speed = lerpf(speed, want, 0.18)
	vel.x += speed * dir * (1.0 - FRICTION)
	physics()
	if state == "patrol" and turn == 0 and (wall != 0 or _edge_ahead()):
		turn = 17
	elif state == "chase" and want > 0.0 and _edge_ahead():
		speed = 0.0
		vel.x = 0.0
	if state in ["patrol", "chase"]:
		var moving := absf(pos.x - last.x)
		if moving < 0.006:
			sprite.play("idle")
		else:
			sprite.play("walk")
			sprite.rate = clampf(moving / 0.0277, 0.6, 2.2)
	else:
		sprite.rate = 1.0


func _edge_ahead() -> bool:
	var x := int(floorf(pos.x + dir * (half + 0.25)))
	var y := int(floorf(pos.y + 0.5))
	return grounded and not room.solid(x, y) and not room.one_way(x, y)


func _area() -> Rect2:
	var r := AREA
	if dir < 0.0:
		r.position.x = -r.position.x - r.size.x
	r.position += pos
	return r


func _in_reach() -> bool:
	return _area().grow(-0.35).intersects(hero.box()) and hero.state != Hero.S.DEAD


func _wind() -> void:
	area = _area()              # the hit area is fixed now; stepping out of it always works
	second = game.rng.randf() < 0.45
	go("windup", "windup")
	Sfx.play("raise", -10.0)
	game.stagger_pack(self, int((WIND + COOL) * 0.6))


func _warn() -> void:
	game.fx.glint(pos + sprite.anchor("tip", Vector2(0, -3)), 1.0)
	Sfx.play("warn", -7.0)


func _hit(damage: float) -> void:
	if area.intersects(hero.box()):
		if hero.invulnerable():
			hero.slipped()
		else:
			hero.hurt(damage * power, signf(hero.pos.x - pos.x), hero.pos + Vector2(0, -1.0))


func _rest() -> void:
	cooldown = COOL
	global_cd = 60
	go("rest", "idle")


func flinch() -> void:
	if state in ["stagger"]:
		return
	micro = 6
	if state == "windup":
		cooldown = COOL
	go("flinch", "hurt")


func broken() -> void:
	stun = 84
	cooldown = COOL
	go("stagger", "stagger")
	game.slow(18, 0.30)
	game.fx.rays(pos + Vector2(0, -2.0), 1.9, Art.CREAM)
	Sfx.play("breach", -3.0)
