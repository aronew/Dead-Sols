class_name Walker
extends Mob
## Everybody on two legs: paces a platform, notices the hero, follows, and stops at every edge.
## Each kind adds its own attacks in act().

var walk := 0.0335              ## cells a tick on patrol: 2 a second
var chase := 0.062              ## 3.7 a second once it has seen you
var turn_time := 17             ## ticks it needs to turn round. That is the time to hit it from behind
var stride := 0.0277            ## how far one tick of the walk drawings carries it
var rest_time := 18
var stun_time := 84
var warn := 19                  ## the red glint comes 0.32 s before every blow
var turn := 0
var speed := 0.0
var want := 0.0                 ## how fast it wants to go, ahead
var pace := 1.0                 ## how fast the drawings of an attack go by


func go(s: String, clip := "", restart := true) -> void:
	pace = 1.0
	super(s, clip, restart)


func think() -> void:
	look()
	want = 0.0
	match state:
		"": go("patrol", "walk")
		"patrol":
			if turn == 0:
				want = walk
			if walk == 0.0 and turn == 0 and st % 190 == 189:      # those who only stand look the other way now and then
				turn_round()
			if aware():
				go("notice", "idle")
				threat = maxf(threat, 4.0)
				Sfx.play("notice", -9.0)
		"notice":
			if st >= 14:
				go("chase", "walk")
		"chase":
			if not aware():
				go("patrol", "walk")
			else:
				follow()
		"rest":
			if st >= rest_time:
				go("chase", "walk")
		"flinch":
			if st >= 12 and grounded:
				go("chase", "walk")
		"stagger":
			if sprite.clip.name == "stagger" and sprite.finished():
				sprite.play("stunned")
			if st >= stun_time:                                  # up again, by way of the drawings of a low blow
				go("rise", "rise" if sprite.clips.has("rise") else "hurt2")
		"rise":
			if sprite.finished():
				rest()
		_: act()
	if turn > 0:
		turn -= 1
		if turn == 0:
			dir = -dir
	speed = lerpf(speed, want, 0.18)
	vel.x += speed * dir * (1.0 - FRICTION)
	physics()
	var shy: bool = game.calm and absf(hero.pos.x - pos.x) < 8.0 and signf(hero.pos.x - pos.x) == dir      # it leaves a player alone who is still reading
	if state == "patrol" and turn == 0 and (wall != 0 or edge_ahead() or shy):
		turn_round()
	elif want != 0.0 and edge_ahead(signf(want)):
		speed = 0.0
		vel.x = 0.0
	legs()


func turn_round() -> void:
	turn = turn_time
	sprite.play("turn", true)


## Once it has seen the hero. Kinds that keep their distance do this differently.
func follow() -> void:
	var d := hero.pos.x - pos.x
	if signf(d) != dir and absf(d) > 0.3:
		if turn == 0:
			turn_round()
	elif ready_to_strike() and begin():
		pass
	elif turn == 0 and absf(d) > half + 0.8:
		want = chase


func ready_to_strike() -> bool:
	return cooldown == 0 and global_cd == 0 and micro == 0 and grounded and hero.state != Hero.S.DEAD


## Starts an attack if one fits. Returns whether it did.
func begin() -> bool:
	return false


## One tick of an attack.
func act() -> void:
	pass


func legs() -> void:
	sprite.breathing = sprite.clip.name == "idle"
	if winding_up():                                        # the longer it holds, the further it coils, and it trembles just before the blow
		var u := clampf(st / 30.0, 0.0, 1.0)
		sway_to = -dir * 0.055 * u + sin(st * 2.3) * 0.006 * u
	elif state in ["patrol", "chase"]:
		sway_to = speed * dir * 0.45
	if state in ["patrol", "chase"]:
		var moving := absf(pos.x - last.x)
		if turn > 0:
			sprite.play("turn")
			sprite.rate = float(sprite.clip.total) / turn_time
		elif moving < 0.006:
			sprite.play("idle")
		else:
			sprite.play("walk")
			sprite.rate = clampf(moving / stride, 0.6, 2.4)
	else:
		sprite.rate = pace


func edge_ahead(way := 1.0) -> bool:
	var x := int(floorf(pos.x + dir * way * (half + 0.25)))
	var y := int(floorf(pos.y + 0.5))
	return grounded and not level.solid(x, y) and not level.one_way(x, y)


## A box in front of it, turned the way it faces.
func ahead(r: Rect2) -> Rect2:
	if dir < 0.0:
		r.position.x = -r.position.x - r.size.x
	r.position += pos
	return r


func reaches(r: Rect2) -> bool:
	return ahead(r).grow(-0.35).intersects(hero.box()) and hero.state != Hero.S.DEAD


## Starts winding up. The place where it will hit is fixed now; stepping out of it always works.
func wind(s: String, clip: String, r: Rect2, pack_wait := 60) -> void:
	strike_at = ahead(r)
	go(s, clip)
	sprite.squash = Vector2(1.05, 0.95)                     # it gathers itself first
	Sfx.play("raise", -10.0)
	game.stagger_pack(self, pack_wait)


func signal_blow(at := "tip", size := 1.0) -> void:
	game.fx.glint(pos + sprite.anchor(at, Vector2(0, -tall)), size)
	Sfx.play("warn", -7.0)


## The blow lands. Returns whether it touched the hero.
func hit(damage: float, area := strike_at) -> bool:
	sway_v += dir * 0.07
	sprite.squash = Vector2(1.07, 0.94)
	if not area.intersects(hero.box()):
		return false
	if hero.invulnerable():
		hero.slipped(self)
		return false
	return hero.hurt(damage * power, signf(hero.pos.x - pos.x) if hero.pos.x != pos.x else dir, hero.pos + Vector2(0, -1.0))


func rest(wait := 63) -> void:
	cooldown = wait
	global_cd = 60
	go("rest", "idle")


func flinch() -> void:
	if state == "stagger":
		return
	micro = 6
	if winding_up():
		cooldown = 63
	go("flinch", "hurt2" if low_blow and sprite.clips.has("hurt2") else "hurt")


func broken() -> void:
	cooldown = 63
	spent = false
	go("stagger", "stagger")
	if sure:                    # the cut has said it all
		return
	game.slow(18, 0.30)
	game.punch(0.035, middle())
	game.fx.rays(middle(), 1.7, Fx.HOT)
	Sfx.play("breach", -3.0)
