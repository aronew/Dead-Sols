class_name Marshal
extends Walker
## Signal Marshal: old, broad and calm, and nothing makes him flinch. The great blade comes down and stays in the floor; while he leans on it all
## light draws in towards the lamp in his chest, and then it goes out of him again, as far as the fan of light shows. The blade gives a big
## opening, the pulse takes it back. Whoever hits him hard while the blade goes up brings him to his knees, and then there is no pulse.
## All times are ticks from the moment in which the blade lands.

const WIND := 42                ## the blade goes up; LEAD later it lands
const LEAD := 4
const STUCK := 20               ## he leans on it and pulls,
const DRAWS := 32               ## everything draws in towards the lamp, and the fan of light stands: from now on it does not move,
const HUSH := 72                ## the hum breaks off,
const PULSE := 80               ## the pulse,
const FREE := 104               ## and he takes the blade out of the floor
const DONE := 126
const GLINT_2 := 29             ## below half of his life there is a second blow: its warning, while the first still sticks,
const SWING_2 := 44             ## and the blade is on its way down
const SLAM := Rect2(0.2, -3.2, 3.6, 3.3)
const CLEAVES := 22.0
const REACH := 3.6              ## so far from his chest the pulse reaches
const PULSES := 16.0
const HEART := Vector2(-0.25, -1.9)
const NEAR := 3.7               ## from here on he begins
const FALLS := 110.0            ## so much in his warning breaks him
const LAMP := 1.25              ## a blow against the open lamp counts for so much more
const PLATES := 0.6             ## and so much of a small shot gets through porcelain
const ENOUGH := 130.0           ## on his knees he takes about this much, then he pulls himself up again: nobody finishes him in one go
const GRIT := 0.3               ## the first one of a run, below half of his life: so much of a blow gets through until his second blow has come down once,
const KNEES := 30.0             ## and after so much he is up again
const LIFT := 18                ## ticks until the blade lies on his shoulder, or stands before him again
const WAITS := 26               ## so long he stands with it on his shoulder before he sets it down
const FAR := 5.5                ## further away than this he takes longer steps
const CORAL := Color("fa7856")
const CORE := Color("fff3e0")
const COVERED := {"strike": [1, 99], "stuck": [0, 99], "free": [0, 3], "again": [0, 3], "turn": [2, 5]}    ## drawings where an arm lies over the lamp: nothing glows there
const RADIUS := 0.115           ## of the lamp in the drawings, in cells
const PLEATS := 14              ## of the fan of light, over his head

var aloft := false              ## the blade lies on his shoulder: only so he walks, turns and strikes
var hoist := 0                  ## ticks left of taking it up, below 0 of setting it down
var still := 0
var twice := false              ## this blow is followed by another
var owes := false               ## she has not seen the second one yet
var glow := 0.0                 ## 1: closed to a white point, below 0 it is spent
var jar := 0                    ## ticks the lamp still flickers after a blow against it
var fan := PackedVector2Array() ## the edge of the pulse, from the floor on the left over his head to the floor on the right, in cells from his feet
var mid := Vector2.ZERO         ## the middle of it
var stepped := -1
var kneels := 0.0               ## what he has taken on his knees
var back := Node2D.new()        ## the fan of light, and his lamp on the wet floor: behind him


func _init() -> void:
	kind = "marshal"
	half = 0.52
	tall = 2.55
	hp = 520.0
	hp_max = 520.0
	heavy = 2.6
	walk = 0.026
	chase = 0.040
	turn_time = 30
	stride = 0.034375
	breach_at = FALLS
	quick = WIND + LEAD
	shadow = 1.05
	keep = 4.6
	chips = Color("d9b48c")


func _ready() -> void:
	super()
	over.add_to_group("shines")
	add_child(back)
	move_child(back, 0)
	back.material = Pen.FLAT
	back.add_to_group("shines")
	back.draw.connect(_draw_back)


func _exit_tree() -> void:
	Sfx.cut("gather")


# ------------------------------------------------------------------ what the others ask him
func winding_up() -> bool:
	return state == "windup" or (state == "strike" and st < LEAD) or state == "again"


func armoured() -> bool:
	return state != "stagger"


## From the raised blade until it is out of the floor again: he stands in his own light, and nobody strikes beside him.
func strikes() -> bool:
	return winding_up() or state == "strike" or (state == "down" and st < FREE)


func danger() -> Array:
	match state:
		"windup": return [WIND + LEAD - st, strike_at]
		"strike":
			if st <= LEAD:
				return [LEAD - st, strike_at]
		"down":
			if twice and st >= GLINT_2:
				return [SWING_2 + LEAD - st, strike_at]
			if not twice and st >= DRAWS and st <= PULSE:
				var c := heart()
				return [PULSE - st, Rect2(c.x - REACH, c.y - REACH, REACH * 2.0, REACH - HEART.y)]
		"again": return [SWING_2 - GLINT_2 - st + LEAD, strike_at]
	return super()


func heart() -> Vector2:
	return pos + Vector2(HEART.x * dir, HEART.y)


func cut_here() -> Vector2:
	return pos + sprite.anchor("lamp", Vector2(0, -1.7)) if _bare() else middle()


## Do his arms leave the lamp free, and is he busy with something else?
func _bare() -> bool:
	return (state == "down" and st >= DRAWS) or state in ["rest", "stagger"]


func soaks(side: float) -> float:
	return thinned() * (1.0 if _bare() and side == -dir else PLATES)


## A walker goes round a shaft or into it. He is too heavy for lifts. And he guards one place: he does not follow her through its door.
func edge_ahead(way := 1.0) -> bool:
	return super(way) or (grounded and (_shaft(pos.x + dir * way * (half + 0.3)) or _door(pos.x + dir * way * (half + 0.3))))


func _door(x: float) -> bool:
	return level.rooms.size() > 1 and level.room_at(pos) == room and level.room_at(Vector2(x, pos.y)) != room


# ------------------------------------------------------------------ on his feet
func go(s: String, clip := "", restart := true) -> void:
	super(s, "", restart)
	if clip == "idle" and aloft or clip == "walk":            # legs() finds the drawing
		return
	if clip != "":
		sprite.play(clip, restart)


func turn_round() -> void:
	if aloft and hoist == 0:
		super()
	elif hoist == 0:
		_takes_it()


func _takes_it() -> void:
	hoist = LIFT
	Sfx.play("wrench", -17.0 - _far(), 1.5)


func follow() -> void:
	if hoist != 0:
		return
	if not aloft:
		if absf(hero.pos.x - pos.x) > half + 0.8 or ready_to_strike() or signf(hero.pos.x - pos.x) != dir:
			_takes_it()
		return
	super()
	if want == chase and absf(hero.pos.x - pos.x) > FAR:
		want = chase * 1.35


func begin() -> bool:
	var up := along(hero.pos.x) - hero.pos.y
	if absf(hero.pos.x - pos.x) > NEAR or up < -0.6 or up > 2.6:
		return false
	twice = hp < hp_max * 0.5
	owes = owes or debut()                                    # the first one she meets gets to show what he does: both of it
	breach_at = 9999.0 if debut() or (owes and twice) else FALLS
	wind("windup", "windup", SLAM)
	Sfx.play("heave", -9.0 - _far(), 1.12)
	return true


func think() -> void:
	var on := aloft and hoist == 0
	walk = 0.026 if on else 0.0
	jar = maxi(jar - 1, 0)
	if state == "patrol" and not aloft and hoist == 0 and st > 40 and not meek:
		hoist = LIFT
	if _spared():                                             # up, and on with it
		cooldown = mini(cooldown, 6)
		global_cd = mini(global_cd, 6)
	super()
	var to := 0.0
	if state == "down" and not twice and st >= DRAWS and st < PULSE:
		to = 1.0
	elif state == "stagger":
		to = 0.2 if st % 19 < 2 else -0.5                       # it tries to come back
	elif state == "down" and not twice and st >= PULSE:
		to = -0.5
	glow = move_toward(lerpf(glow, to, 0.12 if to > 0.0 else 0.2), to, 0.004)
	back.queue_redraw()
	_lives()


func legs() -> void:
	if not state in ["patrol", "chase", "notice", "rest"]:
		still = 0
		super()
		return
	sprite.rate = 0.0
	sprite.breathing = false
	var moving := absf(pos.x - last.x)
	if hoist > 0:
		_lifts(LIFT - hoist)
		hoist -= 1
		aloft = hoist == 0
	elif hoist < 0:
		_lifts(-hoist - 1)
		aloft = false
		hoist += 1
		if hoist == 0:                                      # the point meets the floor
			Sfx.play("clank", -13.0 - _far(), 0.62)
			game.fx.kick_up(pos + Vector2(dir * 0.9, 0), 0.0, 0.4)
			game.shudder(pos, 0.03)
	elif turn > 0:
		sprite.play("turn")
		sprite.rate = float(sprite.clip.total) / turn_time
	elif not aloft:
		if not (sprite.clip.name == "hurt" and not sprite.finished()):
			sprite.play("idle")
			sprite.breathing = true
		sprite.rate = 1.0
	elif moving >= 0.006:
		still = 0
		sprite.play("walk")
		sprite.rate = clampf(moving / stride, 0.4, 2.0) * (-1.0 if (pos.x - last.x) * dir < 0.0 and speed < 0.0 else 1.0)
	else:
		still += 1
		_lifts(LIFT - 1)
		if still > WAITS:
			still = 0
			hoist = -LIFT


func _lifts(tick: int) -> void:
	if sprite.clip.name != "lift":
		sprite.play("lift")
	if sprite.time != tick:
		sprite.seek(tick)


func _far() -> float:
	return maxf(pos.distance_to(hero.pos) - 6.0, 0.0) * 1.5 + game.muffled(pos)


## His steps are heard before he is seen, and his fan lets off steam.
func _lives() -> void:
	if sprite.clip.name == "walk" and sprite.index in [1, 9] and sprite.index != stepped and state in ["patrol", "chase"]:
		Sfx.play("stomp", -15.0 - _far(), 1.12)
		game.shudder(pos, 0.028)
		game.fx.kick_up(pos + Vector2(dir * 0.55, 0), 0.0, 0.42)
	stepped = sprite.index if sprite.clip.name == "walk" else -1
	if state in ["patrol", "chase", "rest"] and game.beat % 130 == get_index() % 5 * 20:
		_steams(0.05, 24)
	if state == "stagger":
		if st == 11:                                            # his knee meets the floor
			Sfx.play("clank", -6.0 - _far(), 0.6)
			Sfx.play("thud", -7.0 - _far(), 0.7)
			game.fx.land(pos, 2.6)
			game.shudder(pos, 0.12)
		elif st % 13 == 5:
			_steams(0.075, 26)
			if st % 26 == 5:
				game.fx.sparks(pos + sprite.anchor("lamp", Vector2(0, -1.5)).limit_length(3.0), dir, 3, 0.26, CORAL)


func _steams(size: float, life: int) -> void:
	var at := sprite.anchor("fan", Vector2(-dir * 0.4, -2.0)).limit_length(3.5)
	game.fx.puff(pos + at + Vector2(-dir * 0.15, randf_range(-0.2, 0.2)), size, Vector2(-dir * randf_range(0.010, 0.03), randf_range(-0.040, -0.022)), life)


# ------------------------------------------------------------------ the round
func act() -> void:
	match state:
		"windup":
			if st == 12:
				sprite.squash = Vector2(1.02, 0.97)
			if st == WIND + LEAD - warn:
				signal_blow("head", 1.5)        # in his eyes: the blade may be behind a roof
			if st == WIND - 5:                                  # it hangs up there, and he sinks a little under it
				sprite.squash = Vector2(1.05, 0.94)
				game.fx.kick_up(pos + Vector2(-dir * 0.7, 0), -dir, 0.5)
			if st == WIND:
				_swings()
		"strike":
			if st == LEAD:
				_lands_blade()
		"down":
			_down()
		"again":
			if st == 5:                                         # out of the floor: stone and water come with it
				var at := pos + Vector2(dir * 2.3, 0)
				Sfx.play("wrench", -5.0 - _far(), 0.95)
				game.fx.shards(at + Vector2(0, -0.15), -dir, 6, game.fx.dust_light, 0.11)
				game.fx.kick_up(at, -dir, 1.0)
				game.shudder(pos, 0.08)
			if st == SWING_2 - GLINT_2:
				twice = false
				owes = false
				_swings()


func _swings() -> void:
	go("strike", "strike")
	sprite.squash = Vector2(0.94, 1.07)
	game.fx.sweep(self, sprite, dir, -3.0, 5.0, 1.0, 0.7, 6.0, true)
	game.fx.wind(pos + Vector2(dir * 1.2, -0.6), dir, 5, 2.6, 2.8)
	Sfx.play("axe", -1.0, 0.62)


func _lands_blade() -> void:
	var met_her := hit(CLEAVES)
	aloft = false
	var at := pos + Vector2(dir * 2.3, 0)
	game.fx.quake(at, 1.7, true)
	game.fx.cloud(at + Vector2(dir * 0.5, 0), dir, 1.7, 0.30, 22)
	game.fx.cloud(at - Vector2(dir * 0.5, 0), -dir, 1.0, 0.22, 20)
	game.fx.sparks(at + Vector2(0, -0.15), dir, 8, 0.42, Fx.HOT)
	game.shudder(pos, 0.28)
	game.punch(0.022, at)
	Sfx.play("cleave", -1.0 - _far())
	game.freeze(9 if met_her else 4)
	state = "down"                                          # the drawings of the blow go on
	st = 0


func _down() -> void:
	if twice:
		if st == GLINT_2:
			signal_blow("head", 1.5)        # in his eyes: the blade may be behind a roof
			strike_at = ahead(SLAM)
			go("again", "again")
		return
	match st:
		STUCK:
			sprite.play("stuck", true)
			Sfx.play("wrench", -11.0 - _far(), 0.7)
		STUCK + 5:                                          # it does not come
			sprite.squash = Vector2(0.97, 1.03)
			game.fx.shards(pos + Vector2(dir * 2.3, -0.1), 0.0, 3, game.fx.dust_light, 0.09)
		DRAWS: _draws_in()
		PULSE: _pulse()
		PULSE + 6: _steams(0.13, 34)
		FREE:
			sprite.play("free", true)
			Sfx.play("wrench", -9.0 - _far(), 0.85)
			game.fx.shards(pos + Vector2(dir * 2.2, -0.1), -dir, 4, game.fx.dust_light, 0.10)
		DONE: rest(20)
	if st > DRAWS and st < HUSH:
		var u := (st - DRAWS) / float(HUSH - DRAWS)
		Sfx.hold("gather", lerpf(-17.0, -6.0, u) - _far(), lerpf(0.75, 1.9, u * u))
		if st % 3 == 0:                                     # whatever lies about on the floor comes along
			var side := signf(randf() - 0.5)
			game.fx.puff(mid + pos + Vector2(side * randf_range(1.4, 2.8), randf_range(1.2, 1.75)), 0.030, Vector2(-side * 0.07, -0.02), 14)
	elif st == HUSH:
		Sfx.cut("gather")
		Sfx.hush(16, -14.0)
	elif st > PULSE + 6 and st < FREE and st % 5 == 0:
		_steams(0.07, 28)


## The lamp closes, and the fan of light shows how far it will reach. That stands still until it comes.
func _draws_in() -> void:
	sprite.play("contract", true)
	mid = Vector2(HEART.x * dir, HEART.y)
	_opens_fan()
	game.fx.glint(pos + sprite.anchor("lamp", Vector2(0, -1.7)), 1.3)
	Sfx.play("warn", -8.0, 0.8)
	Sfx.play("unfold", -9.0 - _far(), 0.9)


## Round his chest above it, straight down to the floor below it: where the line meets the floor is where she has to stand.
## A wall is as far as it goes, and so is a ceiling.
func _opens_fan() -> void:
	fan.clear()
	var c := pos + mid
	var ends := [REACH, REACH]
	for k in 2:
		var way := Vector2(-1.0 if k == 0 else 1.0, 0.0)
		ends[k] = minf(c.distance_to(level.first_solid(c, way, REACH + 0.2)), REACH)
	var high := minf(c.distance_to(level.first_solid(c, Vector2.UP, REACH + 0.2)), REACH)
	fan.append(Vector2(mid.x - ends[0], _floor_at(-ends[0])))
	fan.append(Vector2(mid.x - ends[0], (HEART.y + fan[0].y) * 0.5))
	var r := REACH / cos(PI / PLEATS * 0.5)                      # the straight pieces lie outside of it: nothing hurts beyond them
	for i in PLEATS + 1:
		var a := PI + PI * i / PLEATS
		var p := Vector2(cos(a), sin(a)) * r
		fan.append(mid + Vector2(clampf(p.x, -ends[0], ends[1]), maxf(p.y, -high)))
	var low := Vector2(mid.x + ends[1], _floor_at(ends[1]))
	fan.append(Vector2(low.x, (HEART.y + low.y) * 0.5))
	fan.append(low)


## The floor there, if it goes on from under him; otherwise as high as his feet.
func _floor_at(off: float) -> float:
	var l: PackedVector2Array = game.marks.line(pos, mid.x + off)
	var p := l[l.size() - 1]
	return p.y - pos.y if absf(p.x - pos.x - mid.x - off) < 0.2 else 0.0


## Is she in it?
func in_pulse(box: Rect2) -> bool:
	var c := heart()
	var off := Vector2(clampf(c.x, box.position.x, box.end.x) - c.x, minf(box.end.y - c.y, 0.0))
	return off.length() < REACH and box.position.y < pos.y + 0.6 and level.sees(c, box.get_center())


func _pulse() -> void:
	sprite.play("pulse", true)
	sprite.squash = Vector2(1.14, 0.93)
	shows()
	var c := heart()
	game.shudder(pos, 0.30)
	game.punch(0.03, c)
	game.fx.rays(c, 1.5, CORE)
	for s: float in [-1.0, 1.0]:
		var at := pos + Vector2(mid.x + s * 1.3, 0)
		game.fx.cloud(at, s, 2.1, 0.34, 22)
		game.fx.wind(pos + Vector2(mid.x + s * 1.5, 0.0), s, 6, 3.0, 2.4)
		game.fx.kick_up(pos + Vector2(mid.x + s * 2.6, 0), s, 1.2)
	Sfx.play("pulse", -1.0 - _far())
	var near: bool = hero.state != Hero.S.DEAD and in_pulse(hero.hit_box())
	if near and _lands_on(Rect2(c - Vector2(REACH, REACH), Vector2(REACH * 2.0, REACH + 0.6)), PULSES):
		var way := signf(hero.pos.x - c.x) if hero.pos.x != c.x else dir
		hero.bump = Vector2(way * 0.40, -0.12)                  # it throws her out of its own edge
		game.freeze(8)
	else:
		game.freeze(3)


## The blade meets her: she goes down with it, not away.
func _lands(damage: float) -> bool:
	var hurt := super(damage)
	if hurt and state == "strike":
		game.fx.star(hero.pos + Vector2(0, -1.1), 1.4, true)
		game.kick(Vector2(dir * 0.10, 0.12))
	return hurt


# ------------------------------------------------------------------ being hit
func _spared() -> bool:
	return owes and hp < hp_max * 0.5


func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	return super(force * (GRIT if _spared() else 1.0), side, at, way, push, crit)


func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	return super(force * (GRIT if _spared() else 1.0), from, at, mess)


## Against the open lamp every blow counts for more, and one sees it.
func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	var lamp := _bare() and from == -dir and not sure and not past
	if lamp:
		force *= LAMP
		jar = 14
	if _spared():
		force *= GRIT
	var was := state
	var life := hp
	var through := super(force, from, kick, angle, crit, big)
	if through and alive():
		if was == "stagger" and state == "stagger":
			kneels += life - hp
			if kneels >= (KNEES if owes else ENOUGH) and st < stun_time - 12:
				st = stun_time - 12
				_steams(0.12, 30)
		if lamp and state == was:
			var at := pos + sprite.anchor("lamp", Vector2(0, -1.6)).limit_length(3.0)
			game.fx.star(at, 0.75, true)
			game.fx.sparks(at, from, 6, 0.40, CORAL)
			Sfx.play("deflect", -10.0, 0.72)
		if big and not aloft and hoist == 0 and state in ["chase", "rest", "notice"]:
			sprite.play("hurt", true)
	return through


func flinch() -> void:
	pass


func broken() -> void:
	if owes and twice:
		return
	kneels = 0.0
	aloft = false
	hoist = 0
	turn = 0
	twice = false
	Sfx.cut("gather")
	super()
	var at := pos + sprite.anchor("lamp", Vector2(0, -1.6)).limit_length(3.0)
	game.fx.sparks(at, dir, 14, 0.44, CORAL)
	game.fx.shards(at, dir, 6, chips, 0.12)
	for k in 4:
		_steams(0.10 + 0.02 * k, 30 + 4 * k)
	Sfx.play("gutter", -5.0 - _far(), 0.7)
	Sfx.play("toll", -7.0 - _far(), 0.7)


func die(side: float, at: Vector2, way: float) -> void:
	Sfx.cut("gather")
	var c := pos + sprite.anchor("lamp", Vector2(0, -1.6)).limit_length(3.0)
	super(side, at, way)
	game.fx.rays(c, 2.1, CORE)                                 # his light goes out all at once
	game.fx.sparks(c, side, 16, 0.5, CORAL)
	for s: float in [-1.0, 1.0]:
		game.fx.cloud(pos, s, 2.0, 0.30, 24)
	game.shudder(pos, 0.30)
	Sfx.play("pulse", -8.0, 0.7)


# ------------------------------------------------------------------ his light
func _draw_over() -> void:
	if state == "" or dead:
		return
	var at := sprite.anchor("lamp", Vector2(0, -1.75))
	if at.length() > 9.0:
		return
	at = at.rotated(sprite.rotation) * Art.CELL
	var c := Art.CELL
	var hid: Array = COVERED.get(sprite.clip.name, [1, 0])
	var free := sprite.index < int(hid[0]) or sprite.index > int(hid[1])
	var bad := jar > 0 and jar % 4 < 2
	if not free:
		pass
	elif glow < 0.0 or bad:
		over.draw_circle(at, RADIUS * c, Color("7a4238", minf(-glow * 1.8, 0.85) if not bad else 0.7), true, -1.0, true)
	else:
		over.draw_circle(at, RADIUS * c * (1.9 + 0.7 * glow), Color(CORAL, 0.12 + 0.20 * glow), true, -1.0, true)
		over.draw_circle(at, RADIUS * c * lerpf(0.36, 0.86, maxf(glow, 0.0)), CORE, true, -1.0, true)
	if state != "down" or twice or st < DRAWS:
		return
	if st < PULSE:
		_draw_gathering(at)
	elif st < PULSE + 10:
		_draw_burst()


## The edge of the fan made smaller towards the lamp, once all of its light has set off: when it gets there, the hum breaks off.
func _shrunk(k: float, to: Vector2) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p in fan:
		out.append(to.lerp(p * Art.CELL, k))
	return out


func _draw_gathering(at: Vector2) -> void:
	var u := clampf((st - DRAWS) / float(HUSH - DRAWS), 0.0, 1.0)
	for i in fan.size():                                     # light runs along the pleats, in towards him
		var a := fan[i] * Art.CELL
		var v := fposmod(u * (1.6 + 1.4 * u) + i * 0.381, 1.0)
		if st >= HUSH or v > 0.94:
			continue
		var from := a.lerp(at, v * v)
		var to := a.lerp(at, minf(v * v + 0.10 + 0.14 * u, 0.93))
		Pen.stroke(over, PackedVector2Array([from, from.lerp(to, 0.5), to]), 3.0 + 2.5 * u, Color(CORE, 0.55 + 0.45 * u), 0.8)
	if u < 1.0:
		var w := 1.0 - u * u
		var l := _shrunk(maxf(w, 0.05), at)
		over.draw_polyline(l, Color(Fx.INK, 0.55), 5.0, true)
		over.draw_polyline(l, CORAL.lerp(CORE, u), 2.6, true)
	else:                                                   # nothing moves any more
		var k := (st - HUSH) / float(PULSE - HUSH)
		over.draw_circle(at, lerpf(0.24, 0.13, k) * Art.CELL, CORE, true, -1.0, true)
		for i in 4:
			var d := Vector2.from_angle(PI * 0.25 + PI * 0.5 * i) * lerpf(0.75, 0.35, k) * Art.CELL
			Pen.stroke(over, PackedVector2Array([at, at + d * 0.3, at + d]), 5.0, CORE, 0.2)


## It is there within three ticks, and then runs out at its edge. The light stands behind him, only its edge goes over everything.
func _draw_burst() -> void:
	var u := (st - PULSE) / 10.0
	var out := _shrunk(minf(0.78 + 0.14 * (st - PULSE), 1.0), Vector2(mid.x * Art.CELL, 0.0))       # it stands on the floor from the first moment on
	over.draw_polyline(out, Color(Fx.INK, 1.0 - u), 7.0 * (1.0 - u) + 2.0, true)
	over.draw_polyline(out, Color(CORE, 1.0 - u), 5.0 * (1.0 - u) + 1.0, true)


func _draw_flood() -> void:
	var u := (st - PULSE) / 10.0
	var foot := Vector2(mid.x * Art.CELL, 0.0)
	var k := minf(0.78 + 0.14 * (st - PULSE), 1.0)
	var c := foot.lerp(mid * Art.CELL, k)
	var hole := clampf((st - PULSE - 1) / 7.0, 0.0, 1.0)
	var tone := CORE.lerp(CORAL, clampf(u * 2.0, 0.0, 1.0))
	var n := fan.size()
	for i in n - 1:                                           # pleat by pleat, with its ribs: one flood of light, no stripes
		var a := foot.lerp(fan[i] * Art.CELL, k)
		var b := foot.lerp(fan[i + 1] * Art.CELL, k)
		var w := hole * 0.96
		back.draw_colored_polygon(PackedVector2Array([a, b, c.lerp(b, w + 0.001), c.lerp(a, w + 0.001)]), Color(tone, 0.94 * (1.0 - u * u)))
		if i > 1 and i < n - 2:
			back.draw_line(c.lerp(a, maxf(w, 0.35)), a, Color(CORAL.lerp(CORE, u), 0.6 * (1.0 - u)), 2.0, true)
	for i: int in [0, n - 1]:                                 # and down to the floor under him
		var a := foot.lerp(fan[i] * Art.CELL, k)
		if hole < 0.9:
			back.draw_colored_polygon(PackedVector2Array([c, a, foot]), Color(tone, 0.94 * (1.0 - u * u) * (1.0 - hole)))


## Behind him: the fan of light, every other pleat darker, with a hard edge that stands on the floor on both sides of him.
func _draw_back() -> void:
	if state == "" or dead:
		return
	_draw_lamplight()
	if state != "down" or twice or st < DRAWS or fan.is_empty():
		return
	if st >= PULSE:
		if st < PULSE + 10:
			_draw_flood()
		return
	var c := mid * Art.CELL
	var n := fan.size()
	var open := clampf((st - DRAWS) / 8.0, 0.0, 1.0)              # it unfolds from behind him over his head, as the one on his back does
	var u := clampf((st - DRAWS) / float(HUSH - DRAWS), 0.0, 1.0)
	var foot := Vector2(c.x, 0.0)
	for i in n - 1:
		var k := i if dir > 0.0 else n - 2 - i
		if open < 1.0 and k > open * (n - 1):
			continue
		var a := fan[i] * Art.CELL
		var b := fan[i + 1] * Art.CELL
		var tone := (0.24 if i % 2 == 0 else 0.17) + 0.10 * u
		back.draw_colored_polygon(PackedVector2Array([c, a, b]), Color(Fx.RED, tone))
		if i == 0 or i == n - 2:                             # down to the floor
			back.draw_colored_polygon(PackedVector2Array([c, a if i == 0 else b, foot]), Color(Fx.RED, 0.13 + 0.10 * u))
		if i > 0 and i < n - 1:                              # the ribs, as in the fan on his back
			back.draw_line(c.lerp(a, 0.30), a, Color(CORE, 0.16 + 0.14 * u), 1.5, true)
	back.draw_polyline(_shrunk(1.0, c), Color(Fx.INK, 0.85), 5.6, true)
	back.draw_polyline(_shrunk(1.0, c), CORE.lerp(Fx.HOT, 0.25), 3.0 + (1.2 if st >= HUSH else 0.0), true)
	for i: int in [0, n - 1]:                                 # where to stand: a foot of light on either side
		var p := fan[i] * Art.CELL
		var s := 1.0 if i == 0 else -1.0
		Pen.shape(back, PackedVector2Array([p, p + Vector2(0, -0.55) * Art.CELL, p + Vector2(s * 0.42, 0) * Art.CELL]), p + Vector2(s * 0.12, -0.15) * Art.CELL, CORE, 2.2)


## He stands in his own light: a warm pool on the floor under him, and on wet stone the lamp once more, in broken strokes.
func _draw_lamplight() -> void:
	if not grounded:
		return
	var at := sprite.anchor("lamp", Vector2(0, -1.7))
	if at.length() > 9.0:
		return
	var much := clampf(0.55 + 0.7 * glow, 0.05, 1.0)
	back.draw_set_transform(Vector2(at.x * Art.CELL, 0.09 * Art.CELL), 0.0, Vector2(1.0, 0.11))
	back.draw_circle(Vector2.ZERO, 1.75 * Art.CELL, Color(CORAL, 0.11 * much), true, -1.0, true)
	back.draw_circle(Vector2.ZERO, 1.05 * Art.CELL, Color(CORAL, 0.13 * much), true, -1.0, true)
	back.draw_set_transform(Vector2.ZERO)
	if not level.wet(pos):
		return
	var roll := RandomNumberGenerator.new()
	roll.seed = int(game.beat / 7.0) * 13 + get_index()
	var y := 0.05
	var jag := 0.0
	while y < 0.375:
		jag = lerpf(jag, roll.randf_range(-0.08, 0.08), 0.7)
		var w := (0.13 + 0.07 * maxf(glow, 0.0)) * roll.randf_range(0.65, 1.15) * (1.75 if roll.randf() < 0.16 else 1.0)
		if roll.randf() > 0.12:
			back.draw_rect(Rect2((at.x + jag - w) * Art.CELL, y * Art.CELL, w * 2.0 * Art.CELL, 2.1), Color(Color("f08263"), 0.85 * much))
			if roll.randf() > 0.3:
				back.draw_rect(Rect2((at.x + jag * 1.2 - w * 0.42) * Art.CELL, y * Art.CELL, w * 0.84 * Art.CELL, 2.1), Color(Color("ffdcc0"), much))
		y += 2.6 / Art.CELL
