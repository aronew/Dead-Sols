class_name Orb
extends Mob
## Prism Orb: it never comes to her. It hangs up beside her and measures: a thin line follows her, and a hum climbs. Then the hum breaks off,
## its fins snap open, and the line stands still and is thick. That is the moment to get off it. The beam runs down that very line, and
## the Orb sinks after it, burnt out, to where her blade can reach.

const AIM := 22                      ## ticks the thin line follows her,
const LOCK := 40                     ## and the thick one stands still
const BEAM := 12                     ## so long the light can be seen,
const BURNS := 6                     ## and so many of them it hurts
const COOL := 66                     ## hanging low, its lens dead: long enough to come back to it out of a roll, with the heaviest sword too
const DRAWN := 54.0                  ## for so many ticks that is drawn
const SINKS := 30                    ## so many of them it takes to get down there
const LAME := 62                     ## off balance
const GLINT := 19                    ## the red glint before every blow, as with everybody
const FOLLOWS := 0.14
const STEEP := PI * 35.0 / 180.0     ## the line is never flatter than this
const THICK := 0.36
const WIDE := 3.2                    ## where it likes to hang: so far beside her,
const HIGH := 4.2                    ## so far above her feet,
const OVER := 6.8                    ## or up there, if somebody else is at her: then the line comes down over their heads
const LOW := 2.0                     ## so high above the floor it hangs when it is burnt out: as high as her head
const FAST := 0.125
const STEADY := 29.0                 ## so much from small shots puts it off its line. A blade does it at once,
const FIRST := 60.0                  ## only not the very first time: then it takes so much of anything
const BALL := Vector2(0, -0.5)       ## the middle of the ball, seen from its feet

var fly := Vector2.ZERO
var aim := Vector2.DOWN
var mouth := Vector2.ZERO            ## where the line begins,
var foot := Vector2.ZERO             ## and where it ends
var side := 1.0                      ## on which side of her it hangs
var perch := Vector2.ZERO            ## where to,
var by_way := Vector2.INF            ## and past which spot, if something is in between
var under := Vector2.ZERO            ## her place, as it sees it: a jump does not make it nod
var high := HIGH
var bob := 0.0
var from := Vector2.ZERO             ## the glide down the line: from here,
var down := Vector2.ZERO             ## so far
var left_cool := 0                   ## a blow does not cool it: it goes on being burnt out for so long
var met := false
var rot_v := 0.0
var jar := Vector2.ZERO              ## the kick of the beam, only in the drawing. The line stands still
var jar_v := Vector2.ZERO
var beam := Beam.new()


func _init() -> void:
	kind = "orb"
	half = 0.45
	tall = 1.0
	hp = 80.0
	hp_max = 80.0
	heavy = 0.7
	flies = true
	shadow = 0.42
	breach_at = STEADY                               # one cut, or six shots of the red SMG
	quick = AIM + LOCK
	chips = Color("e3d6c4")


func _ready() -> void:
	super()
	sprite.position = BALL * Art.CELL
	bob = game.rng.randf() * TAU
	over.add_to_group("shines")                      # it is light: the night does not darken it, and nobody stands in front of it
	over.z_index = 2
	beam.z_index = 2
	beam.rim = Fx.RED
	beam.heart = Fx.FOAM
	beam.spark = 0.55                                # its drawing shows what the kick does to it
	beam.hide()
	add_child(beam)
	under = hero.pos
	perch = middle()


func go(s: String, clip := "", restart := true) -> void:
	super(s, clip, restart)
	sprite.rate = DRAWN / COOL if s == "cool" else 1.0
	if s == "aim":
		breach = 0.0
		breach_at = FIRST if debut() else STEADY
	if s != "fire" and beam.on():
		beam.life = 0
		beam.hide()


func winding_up() -> bool:
	return state == "aim" or state == "lock"


## Its shell turns small shots aside until it is burnt out or off balance.
func soaks(_side: float) -> float:
	return thinned() * (1.0 if state in ["cool", "stagger"] or left_cool > 0 else 0.6)


## The part of the line that crosses her height.
func danger() -> Array:
	if not (winding_up() or (state == "fire" and st < BURNS)):
		return super()
	var left := AIM + LOCK - st if state == "aim" else (LOCK - st if state == "lock" else 0)
	var a := mouth
	var b := foot
	var d := b - a
	if d.y > 0.01:
		var u := clampf((hero.pos.y - hero.tall - THICK - a.y) / d.y, 0.0, 1.0)
		var v := clampf((hero.pos.y + THICK - a.y) / d.y, 0.0, 1.0)
		b = a + d * v
		a = a + d * u
	return [maxi(left, 0), Rect2(a, Vector2.ZERO).expand(b).grow(THICK * 0.5)]


func tick() -> void:
	super()
	if alive() and held == 0:
		_pose()


func think() -> void:
	bob += 0.045
	look(16.0, 16.0, 9.0, 9.0)
	under.x = lerpf(under.x, hero.pos.x, 0.16)
	if hero.grounded or hero.pos.y > under.y + 1.0 or hero.pos.y < under.y - 5.0:
		under.y = lerpf(under.y, hero.pos.y, 0.10)
	match state:
		"": go("hover", "idle")
		"hover":
			_fly(home + Vector2(sin(bob * 0.45) * 1.5, sin(bob) * 0.22) + BALL, 0.055)
			_wings()
			if aware():
				side = signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else side
				under = hero.pos
				_faces()
				go("notice", "notice")
				game.fx.glint(middle(), 0.5, Fx.HOT)
				Sfx.play("notice", -10.0, 1.5)
		"notice":
			if debut():                                      # up out of her reach at once, and down comes its line
				_look_for_a_perch()
				_fly(perch, 0.16)
			else:
				_brake(0.80)
			if st >= 18:
				go("hunt")
		"hunt":
			if not aware():
				go("hover")
			_hunt()
		"aim":
			_measure()
		"lock":
			fly = Vector2.ZERO
			bump = Vector2.ZERO
			if st == LOCK - 9:                                # its fins draw back a little, as somebody draws breath
				jar_v -= aim * 0.030
				sprite.squash = Vector2(0.90, 0.90)
			if st == LOCK - GLINT:
				game.fx.glint(mouth, 0.8)
				Sfx.play("warn", -13.0, 1.25)
			if st >= LOCK:
				_fires()
		"fire":
			_burn()
			if st >= BEAM:
				_burnt_out()
		"cool":
			_cool()
		"flinch":
			_brake(0.86)
			if st >= 14:
				if left_cool > 0:                           # still burnt out, and it stays down there
					var t := COOL - left_cool
					go("cool", "cool")
					st = t
					sprite.seek(int(t * DRAWN / COOL))
				else:
					go("hunt")
		"stagger":
			var floor_ := level.floor_below(pos.x, pos.y)
			fly.y = lerpf(fly.y, clampf((floor_ - LOW - middle().y) * 0.10, -0.03, 0.16), 0.13)
			fly.x *= 0.90
			if st % 9 == 0:
				game.fx.sparks(middle(), game.rng.randf_range(-1.0, 1.0), 2, 0.2, Fx.HOT)
			if st >= LAME:
				_wakes()
	drop_y = -NOWHERE                                # boards never stop it
	step_x(fly.x + bump.x)
	step_y(fly.y + bump.y)
	if wall != 0:
		fly.x *= -0.3
	if ceiling or grounded:
		fly.y = 0.0
	bump *= 0.90


func _heart() -> Vector2:
	return hero.pos + Vector2(0, -0.95)


# ------------------------------------------------------------------ flying
## Like a weight on a spring: it swings a little past the place it goes to.
func _fly(to: Vector2, most := FAST) -> void:
	fly = (fly + (to - middle()) * 0.0095 - fly * 0.155).limit_length(most)


func _brake(k: float) -> void:
	fly *= k


## Beside her, up in the air, and as soon as it is its turn, its line comes down on her.
func _hunt() -> void:
	if st % 12 == 1:
		_look_for_a_perch()
	_fly((by_way if by_way != Vector2.INF else perch) + Vector2(sin(bob * 0.6) * 0.22, sin(bob) * 0.16))
	_faces()
	_wings()
	if debut() and by_way == Vector2.INF and hero.pos.y - middle().y > 5.0 and sprite.clip.name != "turn" and _can_aim() and game.may_strike(self):
		_begins()
	elif st > 20 and cooldown == 0 and global_cd == 0 and micro == 0 and sprite.clip.name != "turn" and by_way == Vector2.INF \
			and middle().distance_to(perch) < 1.1 and _can_aim() and game.may_strike(self):
		_begins()


func _begins() -> void:
	aim = Vector2.from_angle(_looks_at())
	_draw_line()
	go("aim", "open")
	game.takes_turn(self)


## She sees it, it sees her, and the line would not be too flat.
func _can_aim() -> bool:
	var d := _heart() - middle()
	return hero.state != Hero.S.DEAD and Rect2(game.cam, game.view).grow(-0.8).has_point(middle()) \
		and d.angle() > STEEP and d.angle() < PI - STEEP and level.sees(middle(), _heart())


## Up beside her where there is air on all sides, never over a lift. If somebody else is at her, high above their heads.
func _look_for_a_perch() -> void:
	var d := middle().x - hero.pos.x
	if absf(d) > 1.0:
		side = signf(d)
	high = OVER if debut() or game.mobs.any(func(m: Mob) -> bool: return m != self and m.alive() and not m.flies and not m.meek and m.aware() and m.pos.distance_to(hero.pos) < 8.0) else HIGH
	var best := 99.0
	var found := false
	var top := level.limits(hero.pos).x + 0.9            # what is above that nobody sees
	for h: float in [high, high - 0.8, high - 1.6, high + 1.0]:
		for w: float in [WIDE, WIDE - 0.7, WIDE - 1.4, WIDE + 0.6]:
			for s: float in [side, -side]:
				var p := under + Vector2(s * w, -h)
				var cost := absf(h - high) + absf(w - WIDE) + (1.3 if s != side else 0.0)
				if cost < best and (h - 0.95) / w > 0.78 and p.y > top and _airy(p) and level.sees(p, under + Vector2(0, -0.95)):
					best = cost
					perch = p
					found = true
	if not found:
		perch = under + Vector2(side * 1.6, -3.0)
	by_way = Vector2.INF
	if not _fits(middle(), perch):
		by_way = _way_round()
		if by_way == Vector2.INF:                        # no way through: it waits where it is, and not with its fins in the wall
			perch = middle()
			for s: float in [-1.0, 1.0]:
				if level.inside(perch + Vector2(s * 1.3, 0)):
					perch.x -= s * 0.8


func _airy(p: Vector2) -> bool:
	if p.x < 1.5 or p.x > level.w - 1.5:
		return false
	for x: float in [-1.45, 0.0, 1.45]:
		for y: float in [-1.45, 0.0, 1.45]:
			if level.inside(p + Vector2(x, y)):
				return false
	for l: Lift in game.lifts:
		if p.x > l.x0 - 1.0 and p.x < l.x1 + 2.0 and p.y < l.foot and p.y > l.top - 3.0:
			return false
	return not game.mobs.any(func(m: Mob) -> bool: return m != self and m is Orb and m.alive() and (m as Orb).perch.distance_to(p) < 2.2 and m.get_index() < get_index())


## Something is in between: past the nearest spot from which it can see both.
func _way_round() -> Vector2:
	var best := INF
	var at := Vector2.INF
	for r: float in [2.0, 4.0, 6.5, 9.0]:
		for k in 16:
			var p := middle() + Vector2.from_angle(TAU * k / 16.0) * r
			var far := r + p.distance_to(perch)
			if far < best and not level.inside(p) and _fits(middle(), p) and _fits(p, perch):
				best = far
				at = p
	return at


## Not only its lens gets through there, but all of the ball.
func _fits(a: Vector2, b: Vector2) -> bool:
	var n := (b - a).normalized().orthogonal() * 0.42
	return level.sees(a + n, b + n) and level.sees(a - n, b - n)


# ------------------------------------------------------------------ the line
## The hum climbs, the line swings on to her and stays on her heart.
func _measure() -> void:
	_brake(0.86)
	fly -= aim * 0.0016
	var way := (_heart() + (hero.pos - hero.last) * 6.0 - middle()).angle()          # 6 ticks: so far would the line lag behind her
	aim = aim.slerp(Vector2.from_angle(clampf(way if way > -PI * 0.5 else PI, STEEP, PI - STEEP)), FOLLOWS)
	_draw_line()
	var u := float(st) / AIM
	Sfx.hold("gaze", lerpf(-22.0, -9.0, u), 0.70 + 1.05 * pow(u, 1.5))
	if st >= AIM:
		aim = Vector2.from_angle(clampf(aim.angle() if aim.angle() > -PI * 0.5 else PI, STEEP, PI - STEEP))
		_draw_line()
		go("lock", "locked")
		Sfx.cut("gaze")
		Sfx.hush(LOCK - 8)
		Sfx.play("fins", -4.0)
		sprite.squash = Vector2(1.12, 1.12)
		game.kick(aim * 0.02)


func _draw_line() -> void:
	mouth = middle() + aim * 0.05
	foot = level.first_solid(mouth, aim)


func _fires() -> void:
	met = false
	shows()
	go("fire", "fire")
	beam.open(THICK, BEAM)
	jar_v = -aim * 0.17
	Sfx.play("ray", -2.0)
	game.kick(aim * 0.10)
	game.punch(0.02, foot)
	game.birds.scare(foot, 6.0)
	game.shudder(foot, 0.06)
	if foot.distance_to(mouth) < 39.0:
		game.fx.kick_up(foot, 1.0, 0.8)
		game.fx.kick_up(foot, -1.0, 0.8)
		game.fx.shower(foot + Vector2(0, -0.05), -PI * 0.5, 0.9, 7, 0.36)
	_burn()


## It hurts her once, whenever she comes into it, as long as it is at its full width.
func _burn() -> void:
	beam.tick(pos, mouth + jar, foot, true)              # it stays in the lens while the kick throws that back
	if st >= BURNS or met or not game._crosses(hero.hit_box().grow(THICK * 0.5), mouth, foot):
		return
	met = true
	if hero.invulnerable():
		hero.slipped(self)
	else:
		hero.hurt(12.0 * power, signf(aim.x) if absf(aim.x) > 0.1 else -hero.dir, _heart())


## All of it went into that one beam. It sinks along its own line, down to where she can cut it.
func _burnt_out() -> void:
	go("cool", "cool")
	cooldown = COOL + 26
	global_cd = 60
	from = middle()
	var to := from
	var most := from.distance_to(foot) - 0.8
	var hers := under.y                                  # not past her into a hole beside her
	while from.distance_to(to) < most and to.y < minf(level.floor_below(to.x, to.y), maxf(hers, to.y)) - LOW:
		to += aim * 0.05
	down = to - from
	Sfx.play("steam", -13.0, 1.25)


func _cool() -> void:
	var u := smoothstep(0.0, 1.0, clampf((st - 3.0) / SINKS, 0.0, 1.0))
	var was := smoothstep(0.0, 1.0, clampf((st - 4.0) / SINKS, 0.0, 1.0))
	fly = down * (u - was) + Vector2(0, cos(st * 0.16) * 0.006 * u)
	for m: Mob in game.mobs:                             # it does not hang in front of somebody's face: two shapes, not one
		if m is Walker and m.alive() and absf(m.pos.x - pos.x) < 1.35 and absf(m.middle().y - middle().y) < 1.8:
			var off := signf(pos.x - m.pos.x) if absf(pos.x - m.pos.x) > 0.3 else signf(from.x - m.pos.x)
			bump.x = lerpf(bump.x, 0.05 * off, 0.12)
	if st < 34 and st % 3 == 0:                          # the heat goes out of it
		var way := Vector2.from_angle(game.rng.randf_range(-PI, 0.0))
		game.fx.puff(middle() + way * 0.36, 0.17 - 0.0025 * st, way * 0.030 + Vector2(0, -0.020), 24)
	if st == 48:
		Sfx.play("lamp", -20.0, 0.8)
	left_cool = COOL - st
	if st >= COOL:
		_wakes()


func _wakes() -> void:
	left_cool = 0
	spent = false
	cooldown = maxi(cooldown, 26)
	Sfx.play("lamp", -17.0, 1.2)
	go("hunt")


# ------------------------------------------------------------------ how it looks
## The way the lens looks right now, wherever the drawing is turned to.
func _looks_at() -> float:
	var a: float = _drawn_look()
	return wrapf((a if dir > 0.0 else PI - a) + sprite.rotation, -PI, PI)


func _drawn_look() -> float:
	var at := sprite.frame().at
	return ((at.get("ahead", Vector2(0.8, 0.6)) as Vector2) - (at.get("lens", Vector2.ZERO) as Vector2)).angle()


func _busy() -> bool:
	return sprite.clip.name in ["turn", "notice", "move_out", "back_out", "cool", "hurt", "stagger"] and not sprite.finished()


## It keeps its lens on her: past her, and it swings round.
func _faces() -> void:
	var d := hero.pos.x - pos.x
	if absf(d) > 0.5 and signf(d) != dir and aware() and not _busy():
		dir = signf(d)
		sprite.play("turn", true)


## The fins go with the way it flies: they are pressed back, flutter, and swing past when it stops.
func _wings() -> void:
	var n := sprite.clip.name
	var ahead := fly.x * dir
	var goes := 1 if ahead > (0.028 if n.begins_with("move") else 0.045) else (-1 if ahead < (-0.028 if n.begins_with("back") else -0.045) else 0)
	if _busy():
		return
	match n:
		"move_in", "back_in":
			if sprite.finished():
				sprite.play(n.get_slice("_", 0))
		"move":
			if goes <= 0:
				sprite.play("move_out")
		"back":
			if goes >= 0:
				sprite.play("back_out")
		_: sprite.play("move_in" if goes > 0 else ("back_in" if goes < 0 else "idle"))


## Which way it is turned, and what the kick does to it. All of it on springs.
func _pose() -> void:
	var a := _drawn_look()
	var tip := 0.0
	var hard := 0.055
	match state:
		"aim", "lock", "fire":
			tip = wrapf(aim.angle() - (a if dir > 0.0 else PI - a), -PI, PI)
			sprite.rotation = lerp_angle(sprite.rotation, tip, 0.34 if state == "aim" else 1.0)
			rot_v = 0.0
		"stagger", "flinch":
			hard = 0.03
		"cool":
			tip = sin(st * 0.13) * 0.16 * dir * clampf(st / 20.0, 0.0, 1.0)
			hard = 0.018
		_:
			var way := (_heart() - middle()).angle()
			if aware() and state != "hover":
				tip = clampf(wrapf(way - (a if dir > 0.0 else PI - a), -PI, PI), -0.5, 0.5) * 0.7
			tip += clampf(fly.x * 2.6, -0.32, 0.32)
	if state not in ["aim", "lock", "fire"]:
		rot_v += wrapf(tip - sprite.rotation, -PI, PI) * hard - rot_v * 0.26
		sprite.rotation = wrapf(sprite.rotation + rot_v, -PI, PI)
	jar_v += -jar * 0.16 - jar_v * 0.26
	jar += jar_v
	sprite.position = (BALL + jar) * Art.CELL


## Thin while it follows her. Then it stands, and is thick, and towards the end the light comes up in it.
func _draw_over() -> void:
	var a := (mouth - pos) * Art.CELL
	var long := mouth.distance_to(foot)
	if state == "aim" and st > 6:                        # first the fin has to be out of the way
		game.fx.aim_line(over, a + aim * 0.22 * Art.CELL, aim, (long - 0.22) * clampf((st - 5.0) / 8.0, 0.0, 1.0), false)
	elif state == "lock":
		var last := clampf((st - LOCK + 12) / 12.0, 0.0, 1.0)            # it snaps in thick and red, and in the last fifth of a second it swells
		var w := 6.5 + 12.0 * exp(-st / 2.6) + 13.0 * pow(last, 1.5)
		var b := (foot - pos) * Art.CELL
		_bar(a, b, w + 2.8, Fx.INK)
		_bar(a, b, w, Fx.RED)
		if last > 0.0:                                      # and white fills it, from the lens down to the floor
			_bar(a, a.lerp(b, minf(last * 1.25, 1.0)), w * (0.30 + 0.16 * last), Fx.FOAM)
		elif st > 2 and st < 11:                            # as it locks a short tick runs down along it: no light, only a knot in the line
			var u := (st - 2.0) / 8.0
			_bar(a.lerp(b, u), a.lerp(b, minf(u + 0.5 / maxf(long, 0.6), 1.0)), w + 7.0, Fx.INK)
			_bar(a.lerp(b, u), a.lerp(b, minf(u + 0.5 / maxf(long, 0.6), 1.0)), w + 4.2, Fx.RED)


## Cut off flat where it meets the floor.
func _bar(a: Vector2, b: Vector2, w: float, col: Color) -> void:
	var n := aim.orthogonal() * w * 0.5
	var slip := aim * (n.y / aim.y)
	Pen.band(over, PackedVector2Array([a + n, b + n - slip]), PackedVector2Array([a - n, b - n + slip]), col)


# ------------------------------------------------------------------ being hit
func flinch() -> void:
	if winding_up() and debut() and breach < FIRST:      # it rocks, and holds its line
		jar_v += Vector2(0.10 * (signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else 1.0), -0.03)
		return
	if winding_up():                                     # any blow puts it off its line
		breach = 0.0
		broken()
		return
	micro = 6
	cooldown = maxi(cooldown, 30)
	bump.y -= 0.035
	rot_v += -0.10 * signf(hero.pos.x - pos.x) * (1.0 if low_blow else -1.0)
	go("flinch", "hurt")


func broken() -> void:
	Sfx.cut("gaze")
	game.fx.rays(middle(), 1.2, Fx.HOT)
	Sfx.play("breach", -6.0, 1.2)
	left_cool = 0
	cooldown = maxi(cooldown, 60)
	bump.x += 0.06 * (signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else 1.0)
	fly = Vector2(0, -0.05)
	spent = false
	go("stagger", "stagger")


## The rods let go: every piece flies off the way it points from the ball, so that one sees a star come apart and not a lump.
func die(side: float, at: Vector2, way: float) -> void:
	Sfx.cut("gaze")
	var had: Array = game.gore.pieces.duplicate()
	var heart := middle()
	super(side, at, way)
	for p: Gore.Piece in game.gore.pieces:
		if p in had:
			continue
		var off := p.pos - heart
		if off.length() > 0.12:
			p.vel += off.normalized() * game.rng.randf_range(0.09, 0.13)
			p.spin *= 1.5
