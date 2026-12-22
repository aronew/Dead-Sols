class_name Wisp
extends Mob
## Floating armillary eye. Hangs just out of reach, stares, then crosses the room in a straight line.

const CHARGE := 30
const DASH_TICKS := 16
const DASH_SPEED := 0.44

var fly := Vector2.ZERO
var aim := Vector2.RIGHT
var side := 1.0
var hit_done := false
var bob := 0.0


func _init() -> void:
	kind = "wisp"
	half = 0.42
	tall = 0.9
	hp = 60.0
	hp_max = 60.0
	hp_shown = 60.0
	heavy = 0.7
	shard_col = Color("d9a96c")


func _ready() -> void:
	super()
	sprite.position = Vector2(0, -0.45) * Art.CELL
	bob = game.rng.randf() * TAU


func winding_up() -> bool:
	return state == "charge"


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
				go("hunt", "idle", false)
		"hunt":
			if not aware():
				go("hover", "idle", false)
			var perch := hero.pos + Vector2(side * 3.6, -2.7 + sin(bob) * 0.25)
			perch.x = clampf(perch.x, 1.0, room.w - 1.0)
			want = (perch - pos) * 0.055
			dir = signf(hero.pos.x - pos.x)
			if pos.distance_to(perch) < 1.5 and cooldown == 0 and global_cd == 0 and micro == 0 and st > 20:
				aim = (hero.pos + Vector2(0, -0.95) - middle()).normalized()
				go("charge", "charge")
				Sfx.play("wisp", -8.0)
				game.stagger_pack(self, 40)
		"charge":
			want = -aim * 0.022
			if st == CHARGE - 19:
				game.fx.glint(middle(), 0.75)
				Sfx.play("warn", -9.0, 1.25)
			if st < CHARGE - 12:
				aim = aim.slerp((hero.pos + Vector2(0, -0.95) - middle()).normalized(), 0.12)
			if st >= CHARGE:
				hit_done = false
				go("dash", "dash")
				Sfx.play("dash", -6.0)
		"dash":
			fly = aim * DASH_SPEED
			want = fly
			if st % 2 == 0:
				game.fx.ghost(sprite, pos + Vector2(0, -0.45), Color("ff3b4e"), 9)
			if not hit_done and box().grow(-0.05).intersects(hero.box()):
				if hero.invulnerable():
					hero.slipped()
				else:
					hero.hurt(12.0 * power, signf(aim.x), hero.pos + Vector2(0, -1.0))
				hit_done = true
			if st >= DASH_TICKS or wall != 0 or grounded or ceiling:
				if wall != 0 or grounded:
					game.fx.land_dust(pos, 3.0)
				cooldown = 45
				global_cd = 60
				side = signf(pos.x - hero.pos.x)
				go("cool", "idle")
		"cool":
			if st >= 18:
				go("hunt", "idle", false)
		"flinch":
			if st >= 14:
				go("hunt", "idle", false)
	fly = fly.lerp(want.limit_length(DASH_SPEED if state == "dash" else 0.115), 1.0 if state == "dash" else 0.10)
	drop_y = 1000.0
	step_x(fly.x + bump.x)
	step_y(fly.y + bump.y)
	bump *= 0.90
	if state in ["charge", "dash"]:
		dir = signf(aim.x) if aim.x != 0.0 else dir


func flinch() -> void:
	micro = 6
	cooldown = maxi(cooldown, 30)
	bump.y -= 0.05
	go("flinch", "hurt")


func broken() -> void:
	flinch()


func _draw() -> void:
	super()
	if state == "charge" and st > 6:       # a thin line shows where it is about to go
		var u := clampf((st - 6.0) / 18.0, 0.0, 1.0)
		var c := Vector2(0, -0.45) * Art.CELL
		draw_line(c + aim * 0.6 * Art.CELL, c + aim * (0.6 + 6.0 * u) * Art.CELL, Color(Art.DANGER, 0.55), 3.0, true)
