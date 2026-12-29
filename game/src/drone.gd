class_name Drone
extends Mob
## Lens Drone: hangs just out of reach and watches. Then a thin red line, and it comes down that line. If it meets a wall instead of you, it is stunned.

const CHARGE := 32
const LOCK := 12                ## the line stops following you this many ticks before it flies
const FLIGHT := 17
const FAST := 0.44
const LIFT := Vector2(0, -0.55)

var fly := Vector2.ZERO
var aim := Vector2.RIGHT
var side := 1.0
var hit_done := false
var bob := 0.0
var daze := 62


func _init() -> void:
	kind = "drone"
	half = 0.44
	tall = 1.05
	hp = 60.0
	hp_max = 60.0
	heavy = 0.7
	flies = true
	shadow = 0.42
	quick = CHARGE


func _ready() -> void:
	super()
	sprite.position = LIFT * Art.CELL
	bob = game.rng.randf() * TAU


func winding_up() -> bool:
	return state == "charge"


func danger() -> Array:
	if state == "charge" or state == "dash":
		return [maxi(CHARGE - st, 0) if state == "charge" else 0, Rect2(middle(), Vector2.ZERO).expand(middle() + aim * FAST * FLIGHT).grow(0.35)]
	return super()


func think() -> void:
	bob += 0.045
	look(16.0, 16.0, 9.0, 9.0)
	var want := Vector2.ZERO
	match state:
		"": go("hover", "idle")
		"hover":
			want = (home + Vector2(sin(bob * 0.5) * 1.6, sin(bob) * 0.35) - pos) * 0.05
			if aware():
				side = signf(pos.x - hero.pos.x)
				Sfx.play("wisp", -14.0, 1.3)
				go("hunt")
		"hunt":
			if not aware():
				go("hover")
			var perch := hero.pos + Vector2(side * 3.7, -2.8 + sin(bob) * 0.25)
			perch.x = clampf(perch.x, 1.0, level.w - 1.0)
			want = (perch - pos) * 0.055
			dir = signf(hero.pos.x - pos.x) if absf(hero.pos.x - pos.x) > 0.3 else dir
			if pos.distance_to(perch) < 1.6 and cooldown == 0 and global_cd == 0 and micro == 0 and st > 20 and game.may_strike(self) and level.sees(middle(), _heart()):
				aim = (_heart() - middle()).normalized()
				go("charge", "charge")
				Sfx.play("wisp", -8.0)
				game.takes_turn(self)
		"charge":
			want = -aim * 0.022
			if st == CHARGE - 19:
				game.fx.glint(pos + LIFT + aim * 0.6, 0.8)
				Sfx.play("warn", -9.0, 1.25)
			if st < CHARGE - LOCK:
				aim = aim.slerp((_heart() - middle()).normalized(), 0.14)
			if st >= CHARGE:
				hit_done = false
				go("dash", "dash")
				sprite.squash = Vector2(1.16, 0.88)
				Sfx.play("dash", -6.0)
				game.fx.wind(middle() + Vector2(0, 0.6), signf(aim.x), 4, 1.0, 1.8)
		"dash":
			fly = aim * FAST
			want = fly
			if st % 5 == 1:
				game.fx.ghost(sprite, pos + LIFT, Fx.RED, 9, sprite.rotation)
			if not hit_done and box().grow(-0.05).intersects(hero.hit_box()):
				if hero.invulnerable():
					hero.slipped(self)
				else:
					hero.hurt(12.0 * power, signf(aim.x), hero.pos + Vector2(0, -1.0))
				hit_done = true
			if wall != 0 or grounded or ceiling:
				daze = 34 if wall == 0 else 66
				_crash()
			elif st >= FLIGHT:
				_calm(45)
				go("cool", "idle")
		"cool":
			if st >= 18:
				go("hunt")
		"flinch":
			if st >= 14:
				go("hunt")
		"stagger":
			want = Vector2(0, 0.02 if level.floor_below(pos.x, pos.y) - pos.y > 0.5 else -0.004)
			if st % 9 == 0:
				game.fx.sparks(middle(), game.rng.randf_range(-1.0, 1.0), 2, 0.2, Fx.HOT)
			if st >= daze:
				go("hunt")
	fly = fly.lerp(want.limit_length(FAST if state == "dash" else 0.115), 1.0 if state == "dash" else 0.10)
	drop_y = -NOWHERE                                # boards never stop it
	step_x(fly.x + bump.x)
	step_y(fly.y + bump.y)
	bump *= 0.90
	if state in ["charge", "dash"] and absf(aim.x) > 0.05:
		dir = signf(aim.x)
	_look_alive()


func _heart() -> Vector2:
	return hero.pos + Vector2(0, -0.95)


func _calm(wait: int) -> void:
	cooldown = wait
	global_cd = 60
	side = signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else side


## It flew into something hard: a long moment to walk over and finish it.
func _crash() -> void:
	game.fx.star(middle() + aim * 0.5, 0.8)
	game.fx.shards(middle(), -signf(aim.x), 4, chips, 0.10)
	game.shudder(pos, 0.10)
	Sfx.play("block", -4.0, 0.8)
	bump = -aim * 0.10
	fly = Vector2.ZERO
	_calm(30)
	spent = false
	go("stagger", "stagger")


## Which drawing, and how far it tips: it leans into where it flies, and points its lens along the line.
func _look_alive() -> void:
	var tip := 0.0
	match state:
		"charge", "dash":
			tip = wrapf(aim.angle() - (0.0 if dir > 0.0 else PI), -PI, PI)
			if state == "charge":
				tip *= clampf(st / 14.0, 0.0, 1.0)
				tip += sin(st * 1.9) * 0.02 * clampf((st - 12.0) / 10.0, 0.0, 1.0)
		"stagger":
			tip = sin(st * 0.32) * 0.25 * dir
		"hover", "hunt", "cool":
			var ahead := fly.x * dir
			sprite.play("move" if ahead > 0.035 else ("back" if ahead < -0.035 else "idle"))
			tip = clampf(fly.x * 1.6, -0.18, 0.18)
	sprite.rotation = lerp_angle(sprite.rotation, tip, 0.35)


func flinch() -> void:
	micro = 6
	cooldown = maxi(cooldown, 30)
	bump.y -= 0.05
	sprite.rotation += dir * -0.4
	go("flinch", "hurt")


func broken() -> void:
	game.fx.rays(middle(), 1.3, Fx.HOT)
	Sfx.play("breach", -5.0)
	daze = 70
	spent = false
	go("stagger", "stagger")


func _draw_over() -> void:
	if state == "charge" and st > 5:                 # a thin line shows where it is about to go
		var c := LIFT * Art.CELL
		game.fx.aim_line(over, c + aim * 0.75 * Art.CELL, aim, 7.4 * clampf((st - 5.0) / 12.0, 0.0, 1.0), st >= CHARGE - LOCK)
