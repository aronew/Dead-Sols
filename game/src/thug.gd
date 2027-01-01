class_name Thug
extends Walker
## Socket Thug: a man who rents out his right arm. The elbow goes back, notch by notch, and it means the whole street: three cells ahead, and
## the fist in front of him. Until the elbow glints any blow stops him, from the glint until the punch is over none does. Then the arm has
## pulled him down with it, and he hangs over it.

const WIND := 36                ## ticks from the first notch of the elbow to the punch
const GLINT := 15               ## from here on nothing makes him flinch
const LIVE := 10                ## ticks the fist is out, and he slides with it:
const SLIDE := 2.9              ## so far, if there is room
const OVER := 98                ## from the first notch until he can stand up again
const WAIT := 63                ## and from there to the next punch
const BLOW := Rect2(0.3, -1.95, 2.0, 1.45)
const REACH := 2.3              ## how far the fist is ahead of his feet
const NOTCHES := [1, 4, 8]
const GUARDS := 5.0             ## he never goes further than this from whom he protects,
const TARGET := 3.5             ## unless somebody pulls a gun on him from further away than this: then he comes

const ABOVE := 1.2              ## if she stands so much higher his fist does not get there: he does not wait under her blade,
const BACK := 4.2               ## he goes so far back and has his arm ready for when she comes down
var post := INF                 ## where that one stands. INF: he works for himself
var left_post := INF            ## and where it was, while he has left it
var long := SLIDE               ## how far he will slide this time,
var into_wall := false          ## and it is a wall that stops him
var up_at := 0                  ## the beat in which he can stand up again
var come := 0                   ## ticks left of the drawing in which the fist arrives after a turn
var stepped := -1               ## the tick of the walk in which his boot was last heard


func _init() -> void:
	kind = "thug"
	machine = false
	half = 0.48
	tall = 2.1
	hp = 130.0
	hp_max = 130.0
	heavy = 1.3
	breach_at = 80.0
	walk = 0.030
	chase = 0.060
	turn_time = 17
	stride = 0.030
	quick = WIND
	shadow = 0.72


# ------------------------------------------------------------------ what the others ask him
func winding_up() -> bool:
	return state == "back"


func armoured() -> bool:
	return (state == "back" and (st >= GLINT or debut())) or state == "punch"      # the first one she meets in a run lets go in any case, so that she sees it


## Small shots from far away have lost their force.
func soaks(_side: float) -> float:
	return thinned()


## The whole lane, and the ticks until the fist is where she stands now.
func danger() -> Array:
	if not state in ["back", "punch"]:
		return super()
	var gone := 0 if state == "back" else st
	var left := long * (1.0 - float(gone) / LIVE)
	var gap := maxf((hero.pos.x - pos.x) * dir - REACH - hero.half, 0.0)
	return [(WIND - st if state == "back" else 0) + int(gap / SLIDE * LIVE), ahead(BLOW.grow_side(SIDE_RIGHT, left))]


# ------------------------------------------------------------------ hunting
func think() -> void:
	var was := turn
	super()
	if state == "patrol" and left_post < INF:               # it is over: back to whom he protects
		post = left_post
		left_post = INF
	elif post < INF and aware() and hero.arm.is_gun and (hero.pad.shoot or hero.pad.shoot_held) and absf(hero.pos.x - pos.x) > TARGET:
		left_post = post                                    # he does not stand at the end of his leash and let himself be shot
		post = INF
	if was == 1 and turn == 0 and state in ["patrol", "chase"]:     # round he is, and the fist only just arrives
		come = 6
		sprite.play("turned", true)
	match state:
		"notice":                                           # come here
			if sprite.clip.name == "idle":
				sprite.play("notice")
		"flinch", "chase":
			if game.beat < up_at - 10 and (state == "chase" or (st >= 12 and grounded)):      # struck while he hangs there: he sags back over his arm
				go("spent", "spent")
				st = maxi(OVER - WIND - LIVE - (up_at - game.beat), 24)
				sprite.seek(26)
	z_index = 1 if state == "punch" or (state == "spent" and st < 8) else 0          # the fist goes in front of whom it meets
	_lives()


func turn_round() -> void:
	super()
	come = 0


func legs() -> void:
	var was := turn
	super()
	if state in ["patrol", "chase"] and was == 0 and turn == 0 and come > 0:
		if absf(pos.x - last.x) > 0.006 and come < 4:           # his first step swings it back behind him
			come = 0
			sprite.play("walk", true)
			sprite.seek(sprite.clip.total * 11 / 16)
			return
		come -= 1
		sprite.play("turned")
		sprite.rate = 1.0


func follow() -> void:
	super()
	if state != "chase" or turn > 0:
		return
	if _room() < REACH and absf(hero.pos.x - pos.x) < REACH + 0.6:      # his arm does not fit between him and the wall: a step back
		want = -chase * 0.8 if not edge_ahead(-1.0) else 0.0
	elif pos.y - hero.pos.y > ABOVE and hero.grounded and absf(hero.pos.x - pos.x) < BACK + 0.8:
		want = -chase if absf(hero.pos.x - pos.x) < BACK and not edge_ahead(-1.0) else 0.0
	if post < INF:
		var off := (pos.x - post) * dir
		if absf(off) > GUARDS:
			want = -signf(off) * walk
		elif absf(off + signf(want) * 0.25) > GUARDS:
			want = 0.0


func may_go(way: float) -> bool:
	return super(way) and not (post < INF and (pos.x - post) * way > GUARDS)


## So far it is from him to a wall ahead, at the height of his fist.
func _room() -> float:
	var eye := pos + Vector2(0, -1.25)
	return eye.distance_to(level.first_solid(eye, Vector2(dir, 0.0), 8.0))


func begin() -> bool:
	var room_ := _room()
	if turn > 0 or room_ < REACH - 0.15:
		return false
	var far := clear_run(dir, SLIDE)
	into_wall = room_ - REACH < far
	long = clampf(room_ - REACH, 0.0, far)
	if not reaches(BLOW.grow_side(SIDE_RIGHT, long)):
		return false
	wind("back", "back", BLOW.grow_side(SIDE_RIGHT, long))
	return true


# ------------------------------------------------------------------ the punch
func act() -> void:
	match state:
		"back": _pulls()
		"punch": _strikes()
		"spent": _hangs()


func _elbow() -> Vector2:
	return pos + sprite.anchor("vent", Vector2(-dir * 0.6, -1.9))


func _pulls() -> void:
	if st in NOTCHES:
		var k: int = NOTCHES.find(st)
		Sfx.play("notch", -7.0 + 1.5 * k - game.muffled(pos), 0.92 + 0.11 * k)
		sprite.squash = Vector2(1.0 + 0.02 * k, 1.0 - 0.025 * k)
		if k == 2:                                          # it has caught: now all of him hangs on it
			sway_v -= dir * 0.05
			game.fx.kick_up(pos + Vector2(-dir * 0.8, 0), -dir, 0.35)
	if st == 10:
		Sfx.play("pressure", -8.0 - game.muffled(pos))
	if st == GLINT:
		signal_blow("elbow", 1.25)
	if st >= 11 and st < WIND - 3 and st % (4 if st < 24 else 2) == 0:         # it whistles out of the elbow, more and more of it
		var u := (st - 11.0) / (WIND - 11.0)
		game.fx.puff(_elbow(), 0.045 + 0.055 * u, Vector2(-dir * randf_range(0.04, 0.09), randf_range(-0.05, -0.02)) * (0.8 + u), 14 + int(8 * u))
	if st == WIND - 6:                                      # and holds its breath
		sprite.squash = Vector2(1.06, 0.93)
	if st >= WIND:
		_lets_go()


func _lets_go() -> void:
	shows()
	go("punch", "punch")
	up_at = game.beat + OVER - WIND
	cooldown = OVER - WIND + WAIT
	sprite.squash = Vector2(1.16, 0.90)
	sway_v += dir * 0.10
	var from := pos + Vector2(-dir * 0.5, -1.45)
	game.fx.wind(pos + Vector2(dir * 1.6, 0.0), dir, 9, 2.0, 3.4)
	game.fx.cloud(from, -dir, 1.5, 0.26, 18)                # what was in the elbow comes out behind him
	game.fx.sparks(from, -dir, 6, 0.34, Fx.HOT)
	game.fx.kick_up(pos + Vector2(-dir * 0.9, 0), -dir, 1.1)
	game.shudder(pos, 0.10)
	Sfx.play("ram", -3.0 - game.muffled(pos))


func _strikes() -> void:
	var end := carried(BLOW, long / LIVE, LIVE, 20.0)
	var fist := pos + sprite.anchor("fist", Vector2(dir * 2.1, -1.45))
	if st in [1, 4, 7]:
		game.fx.ghost(sprite, pos, Fx.RED, 5)
	if st == 2:
		game.fx.ring(fist + Vector2(dir * 0.35, 0), 0.24, Fx.FOAM, 2.4, 7)
	if st % 3 == 1:
		game.fx.wind(pos + Vector2(dir * 0.6, -0.4), dir, 2, 1.4, 2.4)
		game.fx.kick_up(pos + Vector2(-dir * 0.3, 0), -dir, 0.5)
	if end:
		if into_wall or end == "wall":
			_into_the_wall(fist - Vector2(dir * 0.05, 0))
		go("spent", "spent")


func _into_the_wall(at: Vector2) -> void:
	game.fx.star(at, 1.0)
	game.fx.sparks(at, -dir, 10, 0.42, Fx.HOT)
	game.fx.shards(at, -dir, 5, chips, 0.10)
	game.fx.cloud(Vector2(at.x, pos.y), -dir, 1.0, 0.22, 20)
	game.shudder(pos, 0.18)
	bump.x = -dir * 0.05
	Sfx.play("slam", -4.0 - game.muffled(pos), 1.15)


## It meets her: she goes the way the fist goes, and he does not even slow down.
func _lands(damage: float) -> bool:
	var hurt := super(damage)
	if hurt and hero.state in [Hero.S.HURT, Hero.S.DEAD]:
		hero.dir = -dir
		hero.bump = Vector2(dir * 0.40, -0.13)
		hero.vel.y = -0.10
		var at := hero.pos + Vector2(-dir * 0.1, -1.2)
		game.fx.star(at, 1.35, true)
		game.fx.ring(at, 0.42, Fx.FOAM, 2.2, 9)
		game.fx.wind(hero.pos + Vector2(dir * 1.2, 0), dir, 6, 1.9, 2.8)
		game.impact(2)
		game.freeze(11)
		game.shudder(pos, 0.22)
		Sfx.play("slam", -3.0, 1.3)
	return hurt


func _hangs() -> void:
	if st < 12:
		var way := vel.x + dir * 0.055 * (1.0 - st / 12.0)      # the arm still pulls
		if not edge_ahead(signf(way) * dir):
			vel.x = way
	if st == 6:                                             # the fist comes down before he does
		var at := pos + Vector2(sprite.anchor("fist").x, 0)
		game.fx.land(at, 1.8)
		game.shudder(pos, 0.11)
		sprite.squash = Vector2(1.08, 0.90)
		Sfx.play("clank", -5.0 - game.muffled(pos), 0.72)
		Sfx.play("stomp", -9.0 - game.muffled(pos), 1.1)
	if st in [18, 34]:                                      # and what is left in it goes out
		game.fx.puff(_elbow(), 0.10 if st == 18 else 0.07, Vector2(-dir * 0.02, -0.035), 32)
		if st == 18:
			Sfx.play("steam", -16.0 - game.muffled(pos), 1.15)
	if st >= OVER - WIND - LIVE:
		up_at = 0
		rest(cooldown)


# ------------------------------------------------------------------ being hit
func broken() -> void:
	up_at = 0
	super()


## He breathes, and so does the elbow. His boots are heavy.
func _lives() -> void:
	var far: float = maxf(pos.distance_to(hero.pos) - 5.0, 0.0) * 1.5 + game.muffled(pos)
	if state in ["patrol", "chase", "rest"] and game.beat % 110 == get_index() % 7 * 9:
		game.fx.puff(_elbow(), 0.045, Vector2(-dir * 0.012, -0.022), 26)
	if sprite.clip.name == "walk" and sprite.index in [0, 8] and sprite.time != stepped and sprite.left == sprite.clip.frames[sprite.index].ticks and far < 20.0:
		stepped = sprite.time
		Sfx.play("step", -13.0 - far, 0.72)
	elif sprite.clip.name in ["stagger", "stunned"] and st == 14:
		Sfx.play("clank", -8.0 - far, 0.7)
		game.fx.land(pos + Vector2(sprite.anchor("fist").x, 0), 1.4)
