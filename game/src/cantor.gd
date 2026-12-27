class_name Cantor
extends Mob
## Relay Cantor: it hangs up behind somebody and sings, and what it sings can be seen: two pictures of him, made of light. They walk like him and
## raise their blades like him, a moment before he does. They hurt nobody. But whoever rolls out of the way of the light cannot roll again when
## the real one strikes. One touch, and a picture is gone; a blow against the Cantor, and both are; and without it he stands there and does not
## know where to look.

const SPREAD := 30                   ## ticks its panels need to open: the lamp is white from the 15th on
const LIGHTS := 16                   ## and then the light sets off
const SINGS := 300
const RESTS := 120                   ## with its panels shut
const DUMB := 60                     ## after a blow it does not sing for so long
const DAZE := 40                     ## so long he does not know what to do when it is gone
const REACH := 10.0                  ## whom it can throw: so far from it
const LEAD := 26                     ## ticks from the blow of the light to the real one. She is safe for 24 when she rolls, and rolls again after 46
const EARLIER := 14                  ## at least, if he has not waited for it
const LESSON := 170                  ## the first song she meets: so long at most he strikes only after his pictures, and does not flinch until then
const FAR_FIRST := 20.0              ## it begins from here: he walks towards her, and she towards him
const WAKES := 14.0                  ## and so near it wakes him whom it hangs behind
const STEPS := 6.0                   ## its light sets off when the two are so near one another
const TIP := 3.3                     ## so high over the floor its lowest tip hangs: one jump and a blow in the air
const HIGH := 4.8                    ## and when she stands right under it: a second jump
const LOW := 2.0                     ## and when nobody is left who fights for it. So nobody has to hunt the last one
const BEHIND := 2.5                  ## behind him, seen from her
const DRIFT := 0.05                  ## as fast as it gets
const TOP := Vector2(0, -2.30)       ## it swings about this point
const C := Art.CELL
const CORAL := Color("fa7856")
const CORE := Color("fff3e0")
const PALE := Color("ffd9c4")

## What the pictures of a kind do when they strike: [clip, ticks, cells a tick]. blow: when his would land. real: when the real one's does, from his own
## first tick on. near: from here on he strikes. Kinds that are not in here, and nobody at all, are sung as the Hollow Tech.
const ACTS := {
	"tech": {clips = [["windup", 32, 0.0], ["strike", 42, 0.0]], blow = 36, near = 3.0},
	"riot": {clips = [["windup", 27, 0.0], ["strike", 34, 0.0]], blow = 31, near = 2.9},
	"press": {clips = [["windup", 44, 0.0], ["slam", 46, 0.0]], blow = 48, near = 5.0},
	"wire": {clips = [["windup", 32, 0.0], ["throw", 12, 0.0], ["reel", 34, 0.0]], blow = 38, near = 7.6},
	"archer": {clips = [["draw", 44, 0.0], ["shoot", 24, 0.0]], blow = 48, near = 11.0},
	"runner": {clips = [["brace", 26, 0.0], ["tilt", 22, 0.0], ["launch", 6, 0.34], ["charge", 15, 0.34], ["brake", 50, 0.13]], blow = 50, near = 6.3},
	"after": {clips = [["high", 48, 0.0]], blow = 18, real = 45, near = 3.6},
	"marshal": {clips = [["windup", 42, 0.0], ["strike", 24, 0.0], ["free", 22, 0.0]], blow = 46, near = 3.7},      # the blade only: no cracks, and no light round him
}
const ATTACKS := ["windup", "strike", "sweep", "bash", "slam", "throw", "reel", "kick", "draw", "shoot", "rod", "charge", "brake", "thrust", "recover"]

var whom: Mob                        ## of whom the pictures are. None: Hollow Techs that nobody ever was
var sung := false                    ## there was somebody when it began. He may be gone by now
var lures: Array[Lure] = [null, null]        ## the one on the left, and the one on the right
var side := 1.0                      ## on which side of her it hangs, if there is nobody it could hide behind
var perch := Vector2.ZERO            ## where to, its tip
var fly := Vector2.ZERO
var bob := 0.0
var under := 0                       ## ticks she has stood below it
var rot_v := 0.0
var dumb := 0                        ## ticks it cannot sing
var call := 0                        ## ticks it holds the others back: its pictures strike first
var call_wait := 0
var was_wound := false
var lesson := 0                      ## ticks the first song she meets has still to show what it is for: until his blow has followed that of the light
var hard := false                    ## the last blow was a big one
var much := 0.0                      ## how strong its light is: 0 to 1
var flare := 0.0                     ## it flares when it sends them


func _init() -> void:
	kind = "cantor"
	half = 0.55
	tall = 2.2
	hp = 50.0
	hp_max = 50.0
	heavy = 0.8
	flies = true
	shadow = 0.50
	quick = 46                       # what it sends does not hurt: it may begin as soon as nobody else is at it
	chips = Color("d8cbbb")


func _ready() -> void:
	super()
	bob = game.rng.randf() * TAU
	over.add_to_group("shines")
	perch = pos
	game.pictures.beams.draw.connect(_draw_beams)


func _exit_tree() -> void:
	_let_go(true)


func sings() -> bool:
	return state == "spread" or state == "sing"


## While its pictures wind up nobody else begins.
func strikes() -> bool:
	return call > 0


## Nothing of its own ever lands. But he whom it holds back steps up to her meanwhile (main.steps_up): so many ticks, and it is his turn.
func danger() -> Array:
	return [call, Rect2()] if call > 0 else super()


func think() -> void:
	bob += 0.032
	look(16.0, 16.0, 7.0, 10.0)
	dumb = maxi(dumb - 1, 0)
	call = maxi(call - 1, 0)
	call_wait = maxi(call_wait - 1, 0)
	flare = lerpf(flare, 0.0, 0.10)
	if sung and not is_instance_valid(whom):             # he whom it sang is no more
		whom = null
		sung = false
		if sings():
			_shuts()
	under = under + 1 if absf(hero.pos.x - pos.x) < 1.3 and hero.pos.y > pos.y + 1.0 else maxi(under - 3, 0)
	match state:
		"": go("hover", "idle")
		"hover":
			_fly(home + Vector2(sin(bob * 0.5) * 0.9, sin(bob) * 0.18))
			_panels()
			if debut() and _nearest():                   # he whom it hangs behind has seen her: that will do
				threat = maxf(threat, 2.0)
			if aware():
				side = signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else side
				_faces()
				if not _begins():
					go("notice", "notice")
				game.fx.glint(pos + sprite.anchor("lamp"), 0.5, Fx.HOT)
				Sfx.play("notice", -10.0, 1.3)
		"notice":
			fly *= 0.90
			if st >= 20:
				go("hunt", "idle")
		"hunt":
			if not aware():
				go("hover", "idle")
			_hangs()
			_faces()
			_panels()
			if cooldown == 0 and dumb == 0 and (st > 12 or debut()) and sprite.clip.name != "turn":
				_begins()
		"spread":
			_hangs()
			if st == LIGHTS and lesson > 0 and absf(whom.pos.x - hero.pos.x) > STEPS:      # not behind her back while she is still on her way
				st -= 1
			if st == LIGHTS:
				_throws()
				flare = 1.0
			if st >= SPREAD:
				go("sing", "held")
		"sing":
			_hangs()
			_conducts()
			if st >= SINGS or (st > 20 and lures.all(func(l) -> bool: return not is_instance_valid(l) or l.torn > 0)) or (whom and not _there(whom)):
				_shuts()
		"shut":
			_hangs()
			if st == 7:                                # the lamp turns from white to coral: now they tear
				_let_go(true)
			if sprite.finished():
				go("hunt", "idle")
		"flinch":
			fly *= 0.90
			if st >= 38:
				go("hunt", "idle")
		"stagger":
			var floor_ := level.floor_below(pos.x, pos.y - 1.0)
			fly = Vector2(fly.x * 0.93, lerpf(fly.y, clampf((floor_ - LOW + 0.5 - pos.y) * 0.08, -0.03, 0.10), 0.10))
			if st % 11 == 3 and st < 60:
				game.fx.sparks(pos + sprite.anchor("lamp"), game.rng.randf_range(-1.0, 1.0), 2, 0.2, Fx.HOT)
			if st >= 82:
				spent = false
				go("hunt", "idle")
	if lesson > 0:
		lesson = lesson - 1 if sings() and _there(whom) and (debut() or not whom.winding_up() or whom.st < 9) else 0
		if lesson > 0:
			whom.steady = game.beat + 2
			whom.since = 0 if debut() else whom.since            # he does not press to be first,
			if debut() and (call > 0 or game.may_strike(self)):      # and nobody else is before the light
				game.takes_turn(self)
				call = maxi(call, 2)
	much = move_toward(much, 1.0 if (state == "spread" and st >= LIGHTS) or state == "sing" else 0.0, 0.10)
	if much > 0.0:
		game.pictures.lit = 3
		var far := pos.distance_to(hero.pos)
		Sfx.hold("choir", -15.0 + 3.0 * _swell() + 4.0 * flare - 0.7 * maxf(far - 6.0, 0.0) - game.muffled(pos), 1.0 + 0.06 * flare)
	drop_y = -NOWHERE                                    # boards never stop it
	step_x(fly.x + bump.x)
	step_y(fly.y + bump.y)
	if wall != 0:
		fly.x *= -0.3
	if ceiling or grounded:
		fly.y = 0.0
	bump *= 0.90
	_swings()


# ------------------------------------------------------------------ hanging
## Like something heavy on a long cord: it starts late and swings a little past.
func _fly(to: Vector2, most := DRIFT) -> void:
	var off := to - pos
	fly = (fly + off * 0.006 - fly * 0.13).limit_length(most * (1.0 + clampf(off.length() - 6.0, 0.0, 6.0) * 0.35))


func _hangs() -> void:
	if st % 10 == 1:
		_look_for_a_perch()
	_fly(perch + Vector2(sin(bob * 0.7) * 0.20, sin(bob) * 0.10 - (HIGH - TIP) * smoothstep(20.0, 60.0, under) * (1.0 if perch.y < hero.pos.y - 2.9 else 0.0)))


## Two or three behind whoever fights for it, over his head. Alone it comes down to where she can reach it from the floor.
func _look_for_a_perch() -> void:
	var a := whom if sings() and _there(whom) else _nearest()
	var spots: Array = []
	if a:
		side = signf(a.pos.x - hero.pos.x) if absf(a.pos.x - hero.pos.x) > 0.8 else side
		for x: float in [BEHIND, BEHIND - 0.8, BEHIND + 0.8, 0.9, 0.0, -1.0]:
			spots.append(Vector2(a.pos.x + side * x, a.pos.y - TIP))
	else:
		var floor_: float = level.floor_below(hero.pos.x, hero.pos.y - 0.2)      # hers, also while she jumps: it does not climb away from her
		if absf(pos.x - hero.pos.x) > 1.0:
			side = signf(pos.x - hero.pos.x)
		for x: float in [4.4, 3.6, 5.2, 2.6]:
			for s: float in [side, -side]:
				spots.append(Vector2(hero.pos.x + s * x, floor_ - LOW))
	for p: Vector2 in spots:
		p.y = minf(p.y, level.floor_below(p.x, p.y - 0.5) - (TIP if a else LOW))
		if _airy(p) and _fits(p):
			perch = p
			return
	perch = Vector2(pos.x, minf(pos.y, level.floor_below(pos.x, pos.y - 1.0) - (TIP if a else LOW)))


## Air for its panels, its own room, and no lift that comes up there.
func _airy(p: Vector2) -> bool:
	if p.x < 1.5 or p.x > level.w - 1.5 or level.room_at(p) != room:
		return false
	for x: float in [-1.0, 0.0, 1.0]:
		for y: float in [-0.05, -1.1, -2.35]:
			if level.inside(p + Vector2(x, y)):
				return false
	return not _over_a_lift(p.x, p.y)


func _over_a_lift(x: float, y: float) -> bool:
	return game.lifts.any(func(l: Lift) -> bool: return x > l.x0 - 1.0 and x < l.x1 + 2.0 and y < l.foot + 0.1 and y > l.top - 3.0)


## Nothing hard on the way there.
func _fits(p: Vector2) -> bool:
	return level.sees(pos + Vector2(0, -0.1), p + Vector2(0, -0.1)) and level.sees(pos + TOP, p + TOP)


func _faces() -> void:
	var d := hero.pos.x - pos.x
	if absf(d) > 0.8 and signf(d) != dir and sprite.clip.name in ["idle", "move", "back"]:
		dir = signf(d)
		sprite.flip = dir < 0.0
		sprite.play("turn", true)


## Which drawings: it drifts ahead, or away from her.
func _panels() -> void:
	if sprite.clip.name == "turn" and not sprite.finished():
		return
	var ahead := fly.x * dir
	match sprite.clip.name:
		"move": sprite.play("move" if ahead > 0.012 else "idle")
		"back": sprite.play("back" if ahead < -0.012 else "idle")
		_: sprite.play("move" if ahead > 0.026 else ("back" if ahead < -0.026 else "idle"))


## It hangs from its top: whatever moves it, the rest comes after.
func _swings() -> void:
	var to := clampf(-(fly.x + bump.x * 0.8) * 1.9, -0.20, 0.20)
	rot_v += (to - sprite.rotation) * 0.018 - rot_v * 0.075
	sprite.rotation += rot_v
	sprite.position = (TOP - TOP.rotated(sprite.rotation)) * Art.CELL


func _point(n: String) -> Vector2:
	return sprite.position / Art.CELL + sprite.anchor(n, Vector2(0, -1.0)).rotated(sprite.rotation)


# ------------------------------------------------------------------ whom it sings
## Can he still be sung: is he alive, and near? He may have been taken out of the game since, so nothing is said here about what m is.
func _there(m) -> bool:
	return is_instance_valid(m) and m.alive() and m in game.mobs and m.pos.distance_to(pos) < REACH + 3.0


func _nearest() -> Mob:
	var best: Mob = null
	for m: Mob in game.mobs:
		if m != self and m.alive() and not m.flies and not m.meek and m.aware() and m.room == room and pos.distance_to(m.middle()) < REACH and level.sees(pos + TOP * 0.5, m.middle()) \
				and (best == null or pos.distance_to(m.middle()) < pos.distance_to(best.middle())):
			best = m
	return best


func _known(m: Mob) -> bool:
	return m != null and ACTS.has(m.kind) and Art.sets.has(m.kind) and Art.sets[m.kind].has((ACTS[m.kind].clips as Array)[0][0])


## Only one of them sings in a room.
func _may_sing() -> bool:
	if hero.state == Hero.S.DEAD or pos.distance_to(hero.pos) > (FAR_FIRST if debut() else 13.0) or game.mobs.any(func(m: Mob) -> bool: return m != self and m is Cantor and m.alive() and m.room == room and (m as Cantor).sings()):
		return false
	var a := _nearest()
	if debut() and a == null:                            # is there somebody to hide, who has only not seen her yet?
		for m: Mob in game.mobs:
			if m is Walker and m.alive() and not m.meek and m.room == room and pos.distance_to(m.pos) < REACH:
				if pos.distance_to(hero.pos) < WAKES and not game.company(self):
					m.threat = maxf(m.threat, 2.0)       # then it tells him, as soon as she is done with everybody else
				return false
	whom = a if _known(a) else null
	sung = whom != null
	return _spot(-1.0) != Vector2.INF or _spot(1.0) != Vector2.INF


## Its panels open, if there is something to sing. The first one it does it with is not to die before it has shown what it is for.
func _begins() -> bool:
	if not _may_sing():
		return false
	lesson = LESSON if debut() and whom else 0
	go("spread", "open")
	Sfx.play("unfold", -5.0 - game.muffled(pos))
	return true


func _shuts() -> void:
	call = 0
	cooldown = RESTS + 1
	go("shut", "shut")


func _let_go(tears: bool) -> void:
	call = 0
	for l in lures:
		if is_instance_valid(l):
			if tears:
				l.tear(signf(l.pos.x - pos.x))
			else:
				l.fold()
	lures = [null, null]


# ------------------------------------------------------------------ its pictures
func _throws() -> void:
	call_wait = 40 if not debut() else 0
	for k in 2:
		_cast(k)


func _cast(k: int) -> void:
	var at := _spot(-1.0 if k == 0 else 1.0)
	lures[k] = null
	if at == Vector2.INF:
		return
	var l := Lure.new()
	l.by = self
	l.k = k
	l.like(whom if _there(whom) else null)
	l.shows(l.pack, "idle", at, signf(hero.pos.x - at.x) if hero.pos.x != at.x else 1.0)
	lures[k] = l
	game.pictures.add(l)


## Where a picture belongs. s: the left one or the right one. The one on her other side stands as far from her as he does: a mirror with her in the
## middle. The one on his own side stands behind him. With nobody to hide, they take her between them.
func goal(s: float) -> float:
	if not _there(whom):
		return hero.pos.x + s * 2.75
	var d := whom.pos.x - hero.pos.x
	if absf(d) > 0.6 and signf(d) != s:
		return hero.pos.x + s * clampf(absf(d) + 0.25, 2.6, 5.6 if not debut() else 3.4)
	return whom.pos.x + s * 3.0


## A piece of floor near there on which nothing coral shines behind it. INF: there is none.
func _spot(s: float) -> Vector2:
	var y := whom.pos.y if _there(whom) else hero.pos.y
	var x := goal(s)
	for off: float in [0.0, 0.6, -0.6, 1.2, -1.2, 2.0]:
		var p := Vector2(x + s * off, 0.0)
		p.y = level.floor_below(p.x, y - 1.2)
		if absf(p.x - hero.pos.x) > 1.6 and stands(p) and absf(p.y - y) < 2.4 and (level.sees(p + Vector2(0, -1.0), Vector2(hero.pos.x if whom == null else whom.pos.x, y - 1.0)) or level.sees(p + Vector2(0, -1.0), hero.pos + Vector2(0, -1.0))):
			return p
	return Vector2.INF


func stands(p: Vector2) -> bool:
	return game.pictures.fits(p)


## It gives them their beat: they strike, and he after them.
func _conducts() -> void:
	for k in 2:                                          # one that has got lost is drawn again where it belongs
		var l := lures[k]
		if is_instance_valid(l) and l.lost > 24 and l.torn == 0:
			l.fold()
			_cast(k)
	var ready_: Array = lures.filter(func(l) -> bool: return is_instance_valid(l) and l.whole() and l.act_.is_empty())
	if not _there(whom):
		if call_wait == 0 and whom == null:
			var near := ready_.filter(func(l: Lure) -> bool: return absf(l.pos.x - hero.pos.x) < 3.2)
			if not near.is_empty():
				(near[game.rng.randi() % near.size()] as Lure).strike()
				shows()
				call_wait = 46
				flare = 1.0
				Sfx.play("sung", -11.0)
		return
	var how: Dictionary = ACTS[whom.kind]
	var wound := whom.winding_up()
	if wound and not was_wound and call_wait < 60:       # he has begun by himself: they are quicker than he is
		for l: Lure in ready_:
			l.strike(float(how.blow) / maxf(how.get("real", how.blow) - EARLIER, 8.0))
			shows()
		call_wait = 60
	was_wound = wound
	if call_wait == 0 and not wound and not ready_.is_empty() and (whom.nearly_ready() or (debut() and whom.state != "stagger")) and absf(whom.pos.x - hero.pos.x) < how.near + (2.3 if debut() else 0.9) and absf(whom.pos.y - hero.pos.y) < 2.0 \
			and game.may_strike(self):
		game.takes_turn(self)
		call = maxi(how.blow + LEAD - int(how.get("real", how.blow)) - maxi(game.APART - whom.quick, 0), 2)
		call_wait = 130
		flare = 1.0
		Sfx.play("sung", -8.0)
		shows()
		for l: Lure in ready_:
			l.strike()


# ------------------------------------------------------------------ being hit
func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	hard = big or crit
	return super(force, from, kick, angle, crit, big)


## Any blow, and both are gone.
func flinch() -> void:
	if state == "stagger":
		return
	_let_go(true)
	dumb = DUMB
	cooldown = maxi(cooldown, DUMB)
	micro = 6
	if hard:
		hard = false
		broken()
		return
	bump.y -= 0.03
	fly *= 0.3
	rot_v += 0.035 * (signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else 1.0)
	go("flinch", "hurt")


## A heavy one throws it over: it comes down to where a blade can reach it, and can be cut straight through.
func broken() -> void:
	_let_go(true)
	dumb = DUMB
	cooldown = maxi(cooldown, DUMB)
	game.fx.rays(middle(), 1.4, Fx.HOT)
	Sfx.play("breach", -6.0, 1.15)
	bump.x += 0.05 * (signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else 1.0)
	spent = false
	go("stagger", "stagger")


## The light goes out, and he whom it hid does not know where to look.
func die(side_: float, at: Vector2, way: float) -> void:
	var his := whom if (sings() or dumb > 0) and _there(whom) else null         # also if the blow before this one had put them out
	_let_go(true)
	Sfx.cut("choir")
	super(side_, at, way)
	if his is Walker and his.alive() and his.state != "stagger":
		var w := his as Walker
		w.breach = 0.0
		w.turn = 0
		w.go("stagger", "stagger")
		w.spent = true                                   # dazed, not broken: he cannot be cut straight through
		w.st = maxi(w.stun_time - DAZE, 0)
		w.cooldown = maxi(w.cooldown, 63)
		game.fx.rays(w.middle(), 0.9, PALE)


# ------------------------------------------------------------------ its light
## Two swells in a round of the drawings.
func _swell() -> float:
	return 0.5 + 0.5 * cos((sprite.time % 100 - 22) / 50.0 * TAU) if state == "sing" else 0.4


## From the edge of each outer panel to its picture, behind everybody.
func _draw_beams() -> void:
	if much <= 0.0 or not alive():
		return
	for k in 2:
		var l := lures[k]
		if not is_instance_valid(l) or l.torn > 3 or l.fading > 8:
			continue
		var s := -1.0 if k == 0 else 1.0
		var p := "right" if s == dir else "left"
		var here := position / Art.CELL
		var o := here + _point(p + "0")                  # the outer corner
		var i := here + _point(p + "1")
		var foot := l.position / Art.CELL
		var way := signf(foot.x - (o.x + i.x) * 0.5)
		if (o - i).dot(Vector2(way, 0.0)) < 0.0:
			var q := o
			o = i
			i = q
		var u := clampf(l.t / float(Decoy.DRAWN), 0.0, 1.0)
		var b := foot + Vector2(way * l.half * 1.5, lerpf(-l.tall - 0.1, -0.9 * l.tall, u))
		var c := foot + Vector2(-way * l.half * 1.3, lerpf(-l.tall + 0.1, -0.35, u))
		Decoy.cone(game.pictures.beams, o, i, b, c, much * l.dim * (0.72 + 0.28 * _swell() + 0.35 * flare), game.beat, CORAL, PALE)


## Lamp and panel edges are light: the night does not darken them.
func _draw_over() -> void:
	if state == "":
		return
	var night := clampf(1.35 - (game.hours.tint as Color).get_luminance() * 1.15, 0.0, 1.0)
	var at := _point("lamp") * C
	var white := clampf(much + flare * 0.3, 0.0, 1.0)
	if state == "stagger" or state == "flinch":
		white = 0.0 if st % 7 < 3 else 0.35
	over.draw_circle(at, (0.30 + 0.16 * white + 0.10 * flare) * C, Color(CORAL, (0.10 + 0.10 * white) * (0.35 + 0.65 * night)), true, -1.0, true)
	over.draw_circle(at, (0.155 + 0.07 * white + 0.07 * flare) * C, Color(CORAL, 0.22 + 0.20 * white), true, -1.0, true)
	over.draw_circle(at, (0.050 + 0.022 * white) * C, CORAL.lerp(CORE, 0.25 + 0.75 * white), true, -1.0, true)
	if much <= 0.02:
		return
	for p: String in ["left", "mid", "right"]:
		var a := _point(p + "0") * C
		var b := _point(p + "1") * C
		var k := much * (0.55 if p == "mid" else 1.0)
		over.draw_line(a, b, Color(CORAL, 0.30 * k), 11.0 + 5.0 * flare, true)
		over.draw_line(a, b, Color(CORAL, 0.75 * k), 5.0, true)
		over.draw_line(a, b, Color(CORE, 0.95 * k), 2.2, true)


# ------------------------------------------------------------------ the light that fights
## One of its pictures. It walks and stands and flinches as he does, faces her, and strikes with nothing behind it.
class Lure extends Decoy:
	var by: Cantor
	var k := 0
	var whom: Mob                                    ## whose picture it is, or nobody's
	var act_: Array = []                             ## what is left of its blow: [clip, ticks, cells a tick]
	var left := 0.0
	var pace := 1.0
	var speed := 0.0
	var fast := 0.062
	var stride := 0.0277
	var turning := 0
	var turn_time := 17
	var walks := false
	var lost := 0                                    ## ticks it has been where it does not belong

	func like(m: Mob) -> void:
		whom = m
		pack = m.kind if m else "tech"
		half = m.half if m else 0.40
		tall = m.tall if m else 2.45
		if m is Walker:
			fast = (m as Walker).chase * 1.35
			stride = (m as Walker).stride
			turn_time = (m as Walker).turn_time

	func strike(quicker := 1.0) -> void:
		act_ = (Cantor.ACTS[pack].clips as Array).duplicate(true)
		pace = quicker
		dir = signf(game.hero.pos.x - pos.x) if game.hero.pos.x != pos.x else dir
		turning = 0
		speed = 0.0
		jumps = 5
		_next(true)

	func _next(first := false) -> void:
		if not first:
			act_.pop_front()
		sprite.rate = pace if not act_.is_empty() else 1.0
		if act_.is_empty():
			sprite.play("idle")
			return
		left = act_[0][1]
		sprite.play(act_[0][0], true)

	func act() -> void:
		if not is_instance_valid(by) or by.lures[k] != self:         # nobody sings it any more
			fold()
			return
		var near := game.mobs.any(func(m: Mob) -> bool: return m.alive() and m.winding_up() and absf(m.pos.x - pos.x) < 1.2 + m.half and absf(m.pos.y - pos.y) < 2.5) as bool
		dim = lerpf(dim, 0.33 if near else 1.0, 0.2)         # nothing that hurts ever hides behind it
		if not act_.is_empty():
			var u: float = 1.0 - left / float(act_[0][1])
			var v: float = act_[0][2]
			if act_[0][0] == "brake":
				v *= pow(maxf(1.0 - u * 1.8, 0.0), 1.3)
			_goes(dir * v * pace)
			left -= pace
			if left <= 0.0:
				_next()
			lost = 0
			return
		if whom and is_instance_valid(whom) and whom.state in ["flinch", "stagger", "rise", "block"]:      # what is done to him is done to them
			if sprite.clip.name != whom.sprite.clip.name and sprite.clips.has(whom.sprite.clip.name):
				sprite.play(whom.sprite.clip.name)
				sprite.seek(whom.sprite.time)
				jumps = 4
			sprite.rate = whom.sprite.rate
			return
		_walks()

	func _walks() -> void:
		var to := by.goal(-1.0 if k == 0 else 1.0) - pos.x
		lost = lost + 1 if absf(to) > 4.5 or absf(pos.y - (whom.pos.y if whom and is_instance_valid(whom) else game.hero.pos.y as float)) > 3.0 else 0
		var d: float = game.hero.pos.x - pos.x
		if turning > 0:
			turning -= 1
			if turning == 0:
				dir = -dir
				sprite.play("idle")
		elif absf(d) > 0.4 and signf(d) != dir:
			turning = turn_time
			sprite.rate = float(sprite.clips["turn"].total) / turn_time if sprite.clips.has("turn") else 1.0
			sprite.play("turn", true)
		walks = absf(to) > (0.15 if walks else 0.75)
		speed = lerpf(speed, clampf(to * 0.12, -fast, fast) if walks and turning == 0 else 0.0, 0.18)
		var x := pos.x
		_goes(speed)
		if turning > 0:
			return
		var moved := pos.x - x
		if absf(moved) < 0.006:
			sprite.play("idle")
			sprite.rate = 1.0
		else:
			sprite.play("walk")
			sprite.rate = clampf(absf(moved) / stride, 0.6, 2.4) * (1.0 if moved * dir > 0.0 else -1.0)

	## Along the floor, and never into the air or into a wall.
	func _goes(v: float) -> void:
		if v == 0.0:
			return
		var x := pos.x + v
		var y: float = game.level.path(pos, x + signf(v) * half, 0.5)
		if y == INF or game.level.inside(Vector2(x + signf(v) * half, y - 1.0)):
			speed = 0.0
			return
		y = game.level.path(pos, x, 0.5)
		if y < INF and by.stands(Vector2(x, y)):
			pos = Vector2(x, y)
		else:
			speed = 0.0
