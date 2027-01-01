class_name Walker
extends Mob
## Everybody on two legs: paces a platform, notices the hero, follows, and stops at every edge.
## Each kind adds its own attacks in act().

const QUEUE := 1.7              ## so far one waits behind the other

var walk := 0.0335              ## cells a tick on patrol: 2 a second
var chase := 0.062              ## 3.7 a second once it has seen you
var turn_time := 17             ## ticks it needs to turn round. That is the time to hit it from behind
var stride := 0.0277            ## how far one tick of the walk drawings carries it
var rest_time := 18
var stun_time := 84
var warn := 19                  ## the red glint comes 0.32 s before every blow
var keep := 3.9                 ## so far from her he waits while it is somebody else's turn
var steps := 0                  ## ticks he still goes on as he does while he waits,
var steps_to := 0.0             ## and which way: 1 to her, -1 away from her, 0 he stops for a moment
var roams := INF                ## and while nobody is there he goes no further than this from where the room has put him
var turn := 0
var speed := 0.0
var want := 0.0                 ## how fast it wants to go, ahead
var pace := 1.0                 ## how fast the drawings of an attack go by
var ran := -1                   ## the beat of the last tick in which a blow travelled with him
var met := false                ## this blow has touched her: it does so once
var lands_in := Rect2()         ## while a blow lands: where. Without a place it is one that travels with the body, and so it is where she is
var stopped := ""               ## what ended its way when it last asked (clear_run): "", "wall" or "edge"


func go(s: String, clip := "", restart := true) -> void:
	pace = 1.0
	met = false
	super(s, clip, restart)


func think() -> void:
	look()
	want = 0.0
	match state:
		"": go("patrol", "walk")
		"patrol":
			if turn == 0:
				want = walk if not meek else 0.0
			if walk == 0.0 and turn == 0 and st % 190 == 189 and not meek:      # those who only stand look the other way now and then
				turn_round()
			if aware():
				go("notice", "idle")
				threat = maxf(threat, 4.0)
				Sfx.play("notice", -9.0)
		"notice":
			if st >= (7 if debut() else 14):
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
	if want != 0.0 and edge_ahead(signf(want)):              # before the step, not after it: or he creeps over the edge a hair at a time
		want = 0.0
		speed = 0.0
	var behind: bool = want != 0.0 and state in ["patrol", "chase"] and crowded(signf(want) * dir)
	if behind:
		want = 0.0
	speed = lerpf(speed, want, 0.18)
	vel.x += speed * dir * (1.0 - FRICTION)
	physics()
	var shy: bool = game.calm and not meek and absf(hero.pos.x - pos.x) < 8.0 and signf(hero.pos.x - pos.x) == dir      # it leaves a player alone who is still reading
	if state == "patrol" and turn == 0 and (wall != 0 or edge_ahead() or shy or (pos.x - home.x) * dir > roams or (behind and not crowded(-dir))):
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
	elif turn == 0 and game.company(self) and not game.steps_up(self):
		prowl(absf(d))
	elif turn == 0 and absf(d) > half + 0.8:
		want = chase


## Is somebody in his way there? He stops behind him, so that there is always some air between the two. Only when it is his turn he goes past one who fights her too and
## stands at ease, and that one past him. When he goes back from her those behind him make room. And he does not walk on in front of one who strikes or is just going past.
func crowded(way: float) -> bool:
	var back := way * (hero.pos.x - pos.x) < 0.0
	for m: Mob in game.mobs:
		var gap := (m.pos.x - pos.x) * way
		if absf(gap) > 3.0 or m == self or m.flies or m.dead or not m.grounded or absf(m.pos.y - pos.y) > 1.2 or m.carries():
			continue
		var far: float = game.apart(self, m)
		if gap >= far:
			continue
		if gap <= 0.0:
			if not back and aware() and -gap < far * game.INSIDE and (m.strikes() or (m.at_ease() and m.aware() and game.steps_up(m))):
				return true
			continue
		if not (m.at_ease() and m.aware() and aware() and (back or game.steps_up(self) or game.steps_up(m))) and not (back and gap < far * game.INSIDE and m.strikes()):
			return true
	return false


func may_go(way: float) -> bool:
	var x := pos.x + way * (half + 0.25)
	var on := pos if grounded else Vector2(pos.x, level.floor_below(pos.x, pos.y))      # in the air: is there floor for him to come down on?
	return not strays(x) and level.goes_on(on, x) and not _shaft(x) and not (state == "patrol" and (pos.x - home.x) * way > roams)


## Waits until it is his turn: out of reach, one behind the other, always on his feet. A few steps to her, a few back, a short stop.
func prowl(gap: float, at: float = keep + QUEUE * game.ahead_of(self)) -> void:
	var off := gap - at                                     # how much too far away he is
	if off > 1.0:
		want = chase
		return
	steps -= 1
	if steps <= 0 or (steps_to != 0.0 and (off * steps_to < -0.5 or wall != 0 or edge_ahead(steps_to))):
		steps_to = 0.0 if steps_to != 0.0 and game.rng.randf() < 0.35 else signf(off + game.rng.randf_range(-0.6, 0.6))
		steps = game.rng.randi_range(8, 16) if steps_to == 0.0 else game.rng.randi_range(22, 44)
	want = maxf(walk, chase * 0.5) * steps_to * (1.5 if off < -0.9 else 1.0)


func ready_to_strike() -> bool:
	return cooldown == 0 and global_cd == 0 and micro == 0 and grounded and hero.state != Hero.S.DEAD and game.may_strike(self)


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
		var on := pos.x - last.x + shoved
		var moving := absf(on)
		shoved = 0.0
		if turn > 0:
			sprite.play("turn")
			sprite.rate = float(sprite.clip.total) / turn_time
		elif moving < 0.006:
			sprite.play("idle")
		else:
			sprite.play("walk")
			sprite.rate = clampf(moving / stride, 0.6, 2.4) * (-1.0 if on * dir < 0.0 and speed <= 0.0 else 1.0)      # backwards: the same steps the other way round
	else:
		sprite.rate = pace


func edge_ahead(way := 1.0) -> bool:
	var x := pos.x + dir * way * (half + 0.25)
	return grounded and (strays(x) or not level.goes_on(pos, x))


## A box in front of it, turned the way it faces.
func ahead(r: Rect2) -> Rect2:
	if dir < 0.0:
		r.position.x = -r.position.x - r.size.x
	r.position += pos
	return r


func reaches(r: Rect2) -> bool:
	return ahead(r).grow(-0.35).intersects(hero.box()) and hero.state != Hero.S.DEAD


## Starts winding up. The place where it will hit is fixed now; stepping out of it always works.
func wind(s: String, clip: String, r: Rect2) -> void:
	strike_at = ahead(r)
	go(s, clip)
	sprite.squash = Vector2(1.05, 0.95)                     # it gathers itself first
	Sfx.play("raise", -10.0)
	game.takes_turn(self)


func signal_blow(at := "tip", size := 1.0) -> void:
	game.fx.glint(pos + sprite.anchor(at, Vector2(0, -tall)), size)
	Sfx.play("warn", -7.0)


## The blow lands. Returns whether it touched the hero.
func hit(damage: float, area := strike_at) -> bool:
	sway_v += dir * 0.07
	sprite.squash = Vector2(1.07, 0.94)
	if not area.intersects(hero.hit_box()):
		return false
	lands_in = area
	var hurts := _lands(damage)
	lands_in = Rect2()
	return hurts


## The same for a blow with a way of its own to find out that it meets her: this is where it lands.
func _lands_on(area: Rect2, damage: float) -> bool:
	lands_in = area
	var hurts := _lands(damage)
	lands_in = Rect2()
	return hurts


## It meets her. Returns whether it hurts.
func _lands(damage: float) -> bool:
	if game.shut_off(middle(), hero.pos + Vector2(0, -1.0)):              # a wall of light stands in between
		return false
	if hero.invulnerable():
		hero.slipped(self, lands_in)
		return false
	return hero.hurt(damage * power, signf(hero.pos.x - pos.x) if hero.pos.x != pos.x else dir, hero.pos + Vector2(0, -1.0))


## One tick of a blow that travels with the body, to be called from act() for as long as its state lasts: it runs on by so many cells, up and
## down slopes, and the box goes along in front of it. Whoever it touches is hit once. Returns "" while it is on its way, "over" after so many
## ticks of this state, "wall" when it stands against something, "edge" where the floor ends or a lift shaft begins. Then it stands
## still: what comes of it is up to the kind. short: how far from an edge it stops.
func carried(r: Rect2, fast: float, ticks: int, damage: float, short := 0.25) -> String:
	want = 0.0
	speed = 0.0
	vel.x = 0.0
	ran = game.beat
	var from := ahead(r)
	var on := clear_run(dir, fast, short)
	var y := pos.y
	step_x(dir * on)
	if absf(pos.y - y) > 0.5:                               # up or down a whole step (ronin.gd): it does not hit what is over the corner
		from.position.y += pos.y - y
	var area := from.merge(ahead(r))                        # nobody slips through between two ticks
	if not met and hero.state != Hero.S.DEAD and area.intersects(hero.hit_box()):
		met = true
		_lands(damage)
	if stopped:
		return stopped
	return "over" if st >= ticks else ""


func carries() -> bool:
	return ran == game.beat


## So far it can run along the floor before a wall, an edge or a lift shaft stops it (stopped says which). way: 1 or -1. short: how far from
## an edge its front foot stays. It tries the way with its own body, so a mark on the floor and the blow that follows end at the same spot.
func clear_run(way: float, far: float, short := 0.25) -> float:
	var was := [pos, grounded, wall]
	var d := 0.0
	stopped = ""
	grounded = true
	while d < far - 0.0001:
		var s := minf(0.2, far - d)
		var x := pos.x
		if _ends(way, s, short):                              # right up to it, by halves
			stopped = "edge"
			for k in 5:
				s *= 0.5
				if not _ends(way, s, short):
					step_x(way * s)
			s = 0.0
		step_x(way * s)
		d += absf(pos.x - x)
		if s > 0.0 and wall != 0:                           # it can only be met by going there
			stopped = "wall"
		if stopped:
			break
	pos = was[0]
	grounded = was[1]
	wall = was[2]
	return d


## Is there no more floor under its front foot after s more cells, or a lift shaft, or is that no longer what it guards?
func _ends(way: float, s: float, short: float) -> bool:
	return strays(pos.x + way * (s + half + short)) or not level.goes_on(pos, pos.x + way * (s + half + short)) or _shaft(pos.x + way * (s + half))


## Is there a lift going up and down at x, and it does not stand in its shaft itself?
func _shaft(x: float) -> bool:
	return game.lifts.any(func(l: Lift) -> bool:
		return x > l.x0 and x < l.x1 + 1.0 and not (pos.x > l.x0 and pos.x < l.x1 + 1.0) and pos.y > l.top - 0.1 and pos.y < l.foot + 0.1)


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
