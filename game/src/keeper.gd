class_name Keeper
extends Walker
## Lantern Keeper, elite of the river village: a jointed doll who glides, keeps her distance, and strikes a place, not a person. A pale ring creeps over
## the floor to whoever comes; then her lantern goes up, the ring stands still and is red, two dry knocks, silence, and a shaft of light falls into it.
## In the same tick her lantern goes out. Until she has found the flame again she is helpless: leave the ring, then run at her.
## Below half of her life a second ring follows the first, never a third. The light of the place never changes, only hers does.

const SEEK := 40                ## the ring looks for its place,
const CRAWLS := 0.09            ## so many cells a tick,
const HURRIES := 0.13           ## and so many once she is far away from it
const BEGINS := 3.2             ## it begins no further away from her than this
const LIFT := 42                ## from the moment the ring stands still to the light
const RAISE := [0, 3, 6, 9, 12, 14, 20, 22]       ## the drawings of that: the second knock is on the seventh of them
const KNOCKS := [12, 20]
const GLINT := 22
const SECOND := 26              ## the second ring stands still so long after the first
const AGAIN := [31, 36, 38]     ## and she knocks for that one, too
const FALLS := 8                ## the light stands there and burns
const DARK := 50                ## her lantern is out
const LIGHTS := 20              ## and burns again,
const CATCHES := 8              ## from this tick on
const WIDE := 1.05              ## half as wide as the ring
const CLOSE := 1.2              ## a roll that ends so near beside the light was one at the last moment
const HIGH := 5.0               ## nobody jumps over that
const BURNS := 18.0
const NEAR := 5.0               ## between these two she likes to stand
const FAR := 7.0
const STOREY := 4.6             ## whoever is so much higher or lower, behind a floor, is soon forgotten
const REACHES := 13.0           ## and so far away she still strikes, if both of them are in the picture
const AWAY := 0.06              ## so many cells a tick she glides back
const BACK_STRIDE := 0.06       ## what one tick of the drawings of that carries her
const BREAKS := 78.0            ## three good blows while the lantern is up, from the first knock on
const PATIENCE := 60.0          ## after so much she minds nothing any more, and the ring is there at once
const SHELL := 0.5              ## what small shots do to her while her lantern burns,
const BEYOND := 0.1             ## and while she cannot see who fires them
const KEEPS := 90.0             ## so much life the first one of a run keeps until her light has fallen once,
const OWES := 30.0              ## and so much until the two rings have been there once, too:
const TIRES := 900              ## or until so many ticks have gone by
const RESTS := 46
const KNEES := 72.0             ## so much she takes on her knees, then she gets up again,
const KNEELS := 26              ## but not before this
const TRAILS := 6
const WOOD := [Color("ddcbb6"), Color("a08a76")]
const ROBE := [Color("7b3f49"), Color("4d2630")]


class Ring:
	var at := Vector2.ZERO
	var left := -1              ## ticks until the light falls. -1: it still looks for its place
	var fell := -1              ## and ticks since
	var there := 0.0
	var met := false


var lamp := Lamp.new()
var rings: Array[Ring] = []
var twice := false              ## this time there is a second one
var owes := false               ## the first one of a run has shown one ring, and not yet two
var dark := 0                   ## ticks her lantern stays out
var sore := 0.0                 ## what she has taken since her light last fell
var kneels := 0.0               ## what she has taken on her knees
var awake_for := 0
var late := 0                   ## ticks she has been ready and could not begin
var glides := 0.0               ## the speed of the last tick
var shafts: Array[Shaft] = []
var trail := TRAILS             ## ticks since the lantern came down,
var trail_from := Vector2.ZERO  ## and from where, seen from her feet


func _init() -> void:
	kind = "keeper"
	half = 0.42
	tall = 2.6
	hp = 300.0
	hp_max = 300.0
	heavy = 1.6
	breach_at = BREAKS
	walk = 0.024
	chase = 0.045
	turn_time = 17
	stride = 0.045
	warn = LIFT - GLINT
	quick = LIFT
	keep = 6.5
	cut_size = 0.9
	chips = WOOD[0]


func _ready() -> void:
	super()
	over.add_to_group("shines")
	add_child(lamp)
	move_child(lamp, 0)                                      # the hook is in her far hand: it hangs behind her
	lamp.setup(self)


# ------------------------------------------------------------------ what the others ask her
func winding_up() -> bool:
	return state == "lift"


func strikes() -> bool:
	return state == "seek" or super()


## The next light that falls.
func danger() -> Array:
	var out := [999, Rect2()]
	for r in rings:
		var wait := 0 if r.fell >= 0 and r.fell < FALLS else (r.left if r.left >= 0 else 999)
		if r.left < 0 and r.fell < 0:
			wait = SEEK - st + LIFT if state == "seek" else SECOND - st + LIFT
		if wait < out[0]:
			out = [wait, _burns(r)]
	return out


func _burns(r: Ring) -> Rect2:
	return Rect2(r.at.x - WIDE, r.at.y - HIGH, WIDE * 2.0, HIGH)


## The sign lies on her sash, on her knees too.
func cut_here() -> Vector2:
	return pos + (sprite.anchor("neck", Vector2(0, -2.0)) + sprite.anchor("hips", Vector2(0, -1.2))) * 0.5


## With the lantern up she minds nothing, and while the flame catches. When she has had enough she does not either, and the first one gets to it.
func armoured() -> bool:
	return state in ["lift", "strike", "rise", "relight"] or (state != "dark" and (sore >= PATIENCE or (state == "seek" and _is_new())))


func _is_new() -> bool:
	return debut() and awake_for < TIRES


func _in_debt() -> bool:
	return owes and awake_for < TIRES


# ------------------------------------------------------------------ hunting
func think() -> void:
	awake_for += int(aware())
	if threat > 0.0 and state in ["chase", "rest", "patrol"] and _under_a_roof():
		threat = maxf(minf(threat, 6.0) - 0.08, 0.0)
	breach_at = 9999.0 if _is_new() else BREAKS
	if state == "lift" and st < KNOCKS[0]:
		breach = 0.0
	if bump.x != 0.0 and edge_ahead(signf(bump.x) * dir):
		bump.x = 0.0
	if state in ["patrol", "notice", "chase", "rest"]:
		if not lamp.lit:
			go("relight", "relight")
		elif (sore >= PATIENCE or (_in_debt() and hp < hp_max * 0.5)) and grounded and _may_strike() and hero.state != Hero.S.DEAD and game.may_strike(self):
			_lifts(_place(hero.pos.x))
	if state == "stagger" and (kneels >= KNEES or (_in_debt() and hp <= OWES)) and st >= KNEELS:
		st = maxi(st, stun_time)
	super()
	_tends()


func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	if turn > 0:
		return
	var ready := ready_to_strike() and _may_strike()
	late = late + 1 if ready else 0
	if signf(d) != dir and gap > 0.3 and late < 24:
		turn_round()
	elif ready:
		_seeks()
	elif gap < NEAR and not edge_ahead(-1.0):
		want = -AWAY
	elif gap > FAR and not edge_ahead():
		want = chase
	else:
		_drifts(gap)


## She is never quite still: a little to this side, a little to that, and always back to where she stood.
func _drifts(gap: float) -> void:
	steps -= 1
	var off := (home.x - pos.x) * dir if roams < INF else gap - (NEAR + FAR) * 0.5
	if steps <= 0 or (steps_to != 0.0 and edge_ahead(steps_to)):
		steps_to = 0.0 if steps_to != 0.0 else signf(off + game.rng.randf_range(-0.7, 0.7))
		steps = game.rng.randi_range(30, 60) if steps_to == 0.0 else game.rng.randi_range(26, 50)
	want = walk * steps_to


## In the same room, and nobody is burnt by somebody who is not in the picture.
func _may_strike() -> bool:
	if _under_a_roof() or absf(hero.pos.x - pos.x) > REACHES or not _in_the_picture() or level.room_at(hero.pos) != level.room_at(pos):
		return false
	var at := _place(hero.pos.x)
	return at != Vector2.INF and _way_out(at)


## A whole storey lies between them, and a floor she cannot see through.
func _under_a_roof() -> bool:
	return absf(hero.pos.y - pos.y) > STOREY and not level.sees(middle(), hero.pos + Vector2(0, -1.0))


func _in_the_picture() -> bool:
	return Rect2(game.cam, game.view).grow(-0.3).has_point(pos + Vector2(0, -1.6))


## The floor at x on which the light would lie for somebody who stands where she does. INF: there is none, or it is all wall.
func _place(x: float) -> Vector2:
	var row := hero.pos.y if hero.grounded else level.floor_below(hero.pos.x, hero.pos.y - 0.3)
	var y := level.floor_below(x, row - 1.2)
	return Vector2.INF if y > row + 2.6 or level.inside(Vector2(x, y - 0.3)) else Vector2(x, y)


## Can she get out of a ring that lies there, at least to one side?
func _way_out(at: Vector2) -> bool:
	for way: float in [-1.0, 1.0]:
		var p := at
		var far := 0.0
		while far < WIDE + 0.45:
			far += 0.25
			var y := level.path(p, at.x + way * far, 0.27)
			if level.inside(Vector2(at.x + way * far, (p.y if y == INF else y) - 1.3)):
				break
			if y == INF or level.inside(Vector2(at.x + way * far, y - 0.3)):
				far = 9.0                                   # over an edge, or up a step
			p = Vector2(at.x + way * far, y)
		if far >= WIDE + 0.45:
			return true
	return false


## She stays where the place has put her, off lift shafts, and in her room.
func edge_ahead(way := 1.0) -> bool:
	var x := pos.x + dir * way * (half + 0.3)
	return super(way) or (grounded and (_shaft(x) or _door(x))) or (news and (pos.x - home.x) * dir * way > roams)


func _door(x: float) -> bool:
	return level.rooms.size() > 1 and level.room_at(pos) == room and level.room_at(Vector2(x, pos.y)) != room


# ------------------------------------------------------------------ the light
func _seeks() -> void:
	var r := Ring.new()
	r.at = _place(hero.pos.x)
	var way := signf(pos.x - hero.pos.x)
	for i in int(minf(absf(pos.x - hero.pos.x), BEGINS) / 0.2):      # it comes from her side, as far as the floor lets it
		var q := _place(r.at.x + way * 0.2)
		if q == Vector2.INF or absf(q.y - r.at.y) > 1.1:
			break
		r.at = q
	rings = [r]
	go("seek", "seek")
	Sfx.play("wisp", -15.0, 0.8)
	game.takes_turn(self)


## The ring stands still. From here on nothing but a broken balance holds it up.
func _lifts(at: Vector2) -> void:
	if at == Vector2.INF or not _way_out(at):
		rings.clear()
		sore = 0.0
		rest(30)
		return
	if rings.is_empty():
		rings.append(Ring.new())
	rings[0].at = at
	_sets(rings[0])
	twice = hp < hp_max * 0.5 and not debut()
	if twice:
		var r := Ring.new()
		r.at = at
		rings.append(r)
	go("lift", "lift")
	Sfx.play("raise", -10.0)
	game.takes_turn(self)


func _sets(r: Ring) -> void:
	r.left = LIFT + 1                                         # _tends() takes one off in this same tick
	r.there = 1.0
	Sfx.play("lamp", -13.0, 0.7)


## A ring creeps after her.
func _creeps(r: Ring, fast: float) -> void:
	r.there = minf(r.there + 0.125, 1.0)
	var off := hero.pos.x - r.at.x
	var x := r.at.x + clampf(off, -fast, fast)
	var q := _place(x)
	if q == Vector2.INF and absf(off) > 0.01:                # a wall stands between: it is on the other side of it
		q = _place(hero.pos.x)
	if q != Vector2.INF:
		r.at = q


func act() -> void:
	match state:
		"seek":
			var off := absf(hero.pos.x - rings[0].at.x)
			_creeps(rings[0], CRAWLS if off < 2.0 else HURRIES)
			if st >= SEEK:
				_lifts(rings[0].at)
		"lift": _holds()
		"strike":
			if st >= FALLS:
				go("dark", "dark")
				dark = DARK
		"dark":
			dark -= 1
			if sprite.clip.name != "dark" and sprite.finished():
				sprite.play("dark")
				sprite.seek(DARK - dark)
			if dark <= 0:
				go("relight", "relight")
		"relight":
			if absf(hero.pos.x - pos.x) < NEAR:
				want = -AWAY
			if st == CATCHES:
				lamp.lit = true
				lamp.bright = 1.5
				Sfx.play("kindle", -8.0)
			if st >= LIGHTS:
				rest(RESTS)
				global_cd = 0


## The lantern is up.
func _holds() -> void:
	pace = 0.0
	lamp.wants = 1.22
	var i := RAISE.find(st)
	if i >= 0:
		sprite.seek([0, 4, 7, 11, 15, 17, 22, 24][i])
	if st in KNOCKS:
		_knocks()
	if st == GLINT or (twice and st == SECOND + GLINT):
		var at := lamp.middle()
		game.fx.glint(at, 1.1)
		Sfx.play("warn", -7.0)
	if twice:
		var r: Ring = rings[-1]
		if st < SECOND:
			_creeps(r, 0.24)
		elif st == SECOND:
			var to := _place(hero.pos.x)
			if to != Vector2.INF and _way_out(to):
				r.at = to
			_sets(r)
		if st == AGAIN[0]:
			sprite.seek(17)
		elif st == AGAIN[1]:
			sprite.seek(22)
			_knocks()
		elif st == AGAIN[2]:
			sprite.seek(24)


func _knocks() -> void:
	Sfx.play("knock", -3.0, 1.0 if st == KNOCKS[0] else 0.94)
	var at := pos + sprite.anchor("clap", Vector2(0.3, -1.9))
	game.fx.prick(at, (Vector2(dir, -1.6)).angle(), 0.30, false)
	sprite.squash = Vector2(1.015, 0.985)


## Everything that lies on the floor, once in every tick. When she is gone, or on her knees, nobody asks for it any more, and there is nothing.
func _tends() -> void:
	if not state in ["seek", "lift", "strike", "dark"]:
		rings.clear()
	if state != "lift":
		lamp.wants = 1.0
	for r: Ring in rings.duplicate():
		if r.left > 0:
			r.left -= 1
		if r.left == 0:
			r.left = -1
			r.fell = 0
			_lets_it_fall(r)
		elif r.fell >= 0:
			r.fell += 1
			if r.fell >= FALLS:
				rings.erase(r)
				continue
		if r.fell >= 0:
			_touches(r)
		else:
			var apart := clampf(absf(r.at.x - rings[0].at.x) / 0.4, 0.0, 1.0) if r != rings[0] and r.left < 0 else 1.0      # it comes out of the first one
			game.marks.rings(self, r.at, WIDE, r.left >= 0, r.left, r.there * apart)


func _lets_it_fall(r: Ring) -> void:
	var last := rings.all(func(q: Ring) -> bool: return q.fell >= 0)
	var s := Shaft.new()
	game.fx.add_child(s)
	s.open(r.at, WIDE, level, game.marks.floors(r.at, WIDE))
	shafts.append(s)
	sore = 0.0
	owes = owes and not (twice and last) or debut()
	shows()
	game.fx.ring(r.at, 2.4, Fx.FOAM, 0.20, 12)
	game.fx.kick_up(r.at + Vector2(-0.5, 0), -1.0, 0.9)
	game.fx.kick_up(r.at + Vector2(0.5, 0), 1.0, 0.9)
	game.fx.shower(r.at + Vector2(0, -0.1), -PI * 0.5, 1.1, 7, 0.40)
	game.shudder(r.at, 0.26)
	game.birds.scare(r.at, 8.0)
	Sfx.play("lightfall", -3.0)
	if last:
		trail_from = lamp.middle() - pos
		trail = 0
		go("strike", "strike")
		sprite.squash = Vector2(1.05, 0.96)
		_goes_out()
	else:
		lamp.bright = 0.45                                    # it gutters
	sway_v += dir * 0.05


## Whoever is in there is burnt once.
func _touches(r: Ring) -> void:
	var near := CLOSE if r.fell == 0 and hero.invulnerable() else 0.0      # rolled out of it just now, and it comes down at her heels
	if r.met or hero.state == Hero.S.DEAD or not _burns(r).grow_individual(near, 0.0, near, 0.0).intersects(hero.hit_box()):
		return
	r.met = true
	if hero.invulnerable():
		hero.slipped(self, _burns(r))
	else:
		hero.hurt(BURNS * power, signf(hero.pos.x - pos.x) if hero.pos.x != pos.x else dir, hero.pos + Vector2(0, -1.0))


## The flame is gone, and with it all the light she gives.
func _goes_out() -> void:
	if lamp.lit:
		Sfx.play("snuff", -8.0)
	lamp.lit = false


## A thread of smoke from the dead wick, and the way the lantern came down, in its last light.
func _draw_over() -> void:
	if trail >= TRAILS:
		return
	var a := trail_from
	var b := lamp.middle() - pos
	var by := Vector2(dir * (maxf(a.x * dir, b.x * dir) + 0.45), lerpf(a.y, b.y, 0.35))
	var from := float(trail) / TRAILS
	var pts := PackedVector2Array()
	for i in 15:
		var u := lerpf(from * from, 1.0, i / 14.0)
		pts.append(a.lerp(by, u).lerp(by.lerp(b, u), u) * Art.CELL)
	var w := 0.36 * Art.CELL * (1.0 - from)
	Pen.stroke(over, pts, w + 4.0, Art.INK, 0.72)
	Pen.stroke(over, pts, w, Shaft.EDGE, 0.72)
	Pen.stroke(over, pts, w * 0.5, Fx.FOAM, 0.72)


func _smokes() -> void:
	if state in ["dark", "stagger"] and not lamp.lit and st % 7 == 3 and st < 60:
		game.fx.puff(lamp.at + Vector2(0, 0.12), game.rng.randf_range(0.07, 0.10) * (1.0 if st < 34 else 0.7), Vector2(game.rng.randf_range(-0.004, 0.006), -0.021), 34)


# ------------------------------------------------------------------ how she is hurt
func _spared(force: float) -> float:
	if _is_new() and state != "stagger":
		return clampf(hp - KEEPS, 0.0, force)
	return clampf(hp - OWES, 0.0, force) if _in_debt() else force


## What of a shot from far away gets through.
func _thins() -> float:
	if past:
		return 1.0
	if state in ["dark", "stagger", "rise"]:
		return thinned()
	return thinned() * (SHELL if _may_strike() else BEYOND)


func _minds(was: float) -> void:
	if state == "stagger" and st > 0:
		kneels += maxf(was - hp, 0.0)
	if alive() and not state in ["dark", "stagger", "rise", "strike"]:
		sore += maxf(was - hp, 0.0)


func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	var was := hp
	if met_at != Vector2.INF and absf(pos.x - hero.pos.x) > 4.5:
		force *= maxf(_thins(), 0.6) if _may_strike() else BEYOND
	var through := super(_spared(force), from, kick, angle, crit, big)
	_minds(was)
	return through


func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	var was := hp
	var through := super(_spared(force), from, at, mess)
	_minds(was)
	return through


func soaks(_side: float) -> float:
	return _thins()


func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	var was := hp
	var through := super(_spared(force), side, at, way, push, crit)
	_minds(was)
	return through


## Without her light a blow bends her, but it does not help her: the time goes on.
func flinch() -> void:
	if state == "dark":
		sprite.play("hurt2" if low_blow else "hurt", true)
		return
	if state == "seek":
		cooldown = 24
	super()


## The lantern falls against her knees and is out.
func broken() -> void:
	rings.clear()
	sore = 0.0
	kneels = 0.0
	owes = owes and not twice                                # she did begin, and that was the answer
	_goes_out()
	super()
	Sfx.play("clatter", -5.0)
	_splinters(middle(), signf(pos.x - hero.pos.x), 5, 0.12)


func die(side: float, at: Vector2, way: float) -> void:
	rings.clear()
	super(side, at, way)
	for i in range(game.gore.pieces.size() - 1, -1, -1):
		var p: Gore.Piece = game.gore.pieces[i]
		if p.chunk.name == "lantern":                          # the last of its flame goes on for a while without her
			var f := Lamp.Fallen.new()
			game.fx.add_child(f)
			f.follow(game, p, lamp.lit)
			break
	_splinters(middle(), side, 10, 0.15)
	var n: int = game.fx.bits.size()
	game.fx.shards(middle(), side, 6, ROBE[0], 0.15)
	for i in range(n, game.fx.bits.size()):
		game.fx.bits[i].tone = ROBE[1]
	Sfx.play("clatter", -1.0)


func _splinters(at: Vector2, way: float, n: int, size: float) -> void:
	var from: int = game.fx.bits.size()
	game.fx.shards(at, way, n, WOOD[0], size)
	for i in range(from, game.fx.bits.size()):              # long splinters, dark on one side
		var b: Fx.Bit = game.fx.bits[i]
		if b.kind == "shard":
			b.tone = WOOD[1]
			for k in b.pts.size():
				b.pts[k] *= Vector2(1.5, 0.5)


func _exit_tree() -> void:
	for s: Shaft in shafts:
		if is_instance_valid(s):
			s.queue_free()


# ------------------------------------------------------------------ how she moves
## She has no steps: forwards and backwards are two different glides, and when she stops the hem swings on.
func legs() -> void:
	super()
	if state in ["patrol", "chase"] and turn == 0:
		var moved := (pos.x - last.x) * dir
		if moved < -0.012:
			sprite.play("back")
			sprite.rate = clampf(-moved / BACK_STRIDE, 0.6, 1.6)
		elif moved < 0.012 and (glides < -0.012 or sprite.clip.name == "halt" and not sprite.finished()):
			sprite.play("halt")
			sprite.rate = 1.0
		glides = moved


func _blow() -> void:
	super()
	lamp.tick()
	trail = mini(trail + 1, TRAILS)
	_smokes()
	for s: Shaft in shafts:
		if is_instance_valid(s):
			s.tick()
	shafts = shafts.filter(func(s: Shaft) -> bool: return is_instance_valid(s) and not s.is_queued_for_deletion())
