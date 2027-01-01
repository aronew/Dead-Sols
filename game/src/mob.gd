class_name Mob
extends Body
## What every enemy shares: life, threat, breach, knockback, the thin life bar under its feet, and the way it ends:
## nobody lies down, they burst into pieces (gore.gd).

## The parts of a body a cut can be on, and how much further away each one counts than it is.
const TRIP := 10.0             ## what it costs to be in the way of her knees
const BONES := [["waist", "chest", 0.0], ["chest", "neck", 0.12], ["hipN", "kneeN", 0.16], ["shoulderN", "elbowN", 0.22], ["kneeN", "ankleN", 0.40]]
const WOUNDS := 3
const AT_EASE := ["patrol", "notice", "chase", "rest", "hover", "hunt", "cool"]      ## what it does when it does nothing of its own
const BLEED := 1.4              ## what an open small cut costs, every twelve ticks
const PRICKS := 42.0            ## so much from small shots together, and it flinches as it does at one blow

var game: Node
var hero: Hero
var sprite := InkSprite.new()
var kind := ""
var room := 0                   ## the room of the level it belongs to
var dir := -1.0
var hp := 100.0
var hp_max := 100.0
var hp_shown := 100.0
var state := ""
var st := 0
var threat := 0.0
var cooldown := 0
var global_cd := 0              ## one second between any two attacks
var breach := 0.0
var breach_at := 100.0          ## this much damage during a wind-up breaks it
var quick := 30                 ## so many ticks lie at least between the beginning of its warning and its blow
var since := 0                  ## ticks since it last struck
var jerk := 0                   ## ticks it is still shaken by a small shot
var micro := 0                  ## ticks of hit stun
var steady := 0                 ## until this beat nothing makes it flinch: somebody else is busy showing what the two of them do (cantor.gd)
var flash := 0                  ## ticks left of the flat flash after a blow
var gold := 0                   ## so much he has on him (Gold.WORTH)
var sols := 0                   ## so many sols he loses (Sols.WORTH),
var plan := ""                  ## and the plan he has in his belt (Sols.borne_by)
var bar := 0                    ## ticks the life bar stays up
var stood_on := INF             ## the row of the floor it stood on last
var shoved := 0.0               ## so far it has just stepped aside for somebody else
var dead := false               ## gone; the room may forget it
var flies := false
var machine := true
var shadow := 0.62              ## half as wide as the ellipse under it, in cells
var power := 1.0                ## multiplies the damage of every attack; grows from room to room
var heavy := 1.0                ## divides knockback
var chips := Color("e6dcc6")    ## what flies off it
var home := Vector2.ZERO
var bounds := Vector2.ZERO        ## of one who guards a room or keeps to a piece of floor: from which column to which he may go. ZERO: wherever he likes. INF: on that side a wall ends his way
var held := 0                   ## cut, and does not know it yet: it stands as it stood
var sawed := 0                  ## something eats its way through it: it shakes from head to foot for that many ticks
var meek := false               ## for captures and tests: it only stands there and never strikes
var news := false               ## it waits in a room, and she may be meeting its kind for the first time (debut)
var sure := false               ## the next blow goes past every guard, and brings it to its knees
var past := false               ## it is hit by something no guard can stop
var met_at := Vector2.INF       ## where a shot meets it. INF: it is a blade
var torn := false               ## it is hit by a load of shot: many small holes instead of one cut
var spent := false              ## one cut straight through for every time it loses its balance
var cut_size := 1.0             ## how large the sign on it is that says so
var shake := 0.0                ## trembles while the world stands still
var sway := 0.0                 ## how far the whole figure leans: a spring from the feet up
var sway_v := 0.0
var sway_to := 0.0
var no := -1                    ## which of those the map has placed in this district (Main._build). -1: none of them
var low_blow := false           ## the last blow came down on it: it folds. One from below snaps its head back
var strike_at := Rect2()        ## where the blow it is winding up for will land
var over := Node2D.new()        ## drawn on top of it: a bowstring, a line of aim,
var shining := Node2D.new()     ## and the thin lines of light a very sharp blade leaves
var pricks := 0.0               ## what small shots have done since it last flinched
var holes := 0
var bleed := 0                  ## small cuts that have not closed: how many,
var bleed_left := 0             ## and for how many ticks still,
var bleed_hard := 1.0           ## and how much worse than usual they are: the blades were
var marks: Array[float] = []    ## cuts it does not know about yet: the way each of them runs,
var marks_left := 0             ## and how long they wait before they open by themselves
var marks_age := 0
var wounds: Array = []          ## open cuts: [joint, joint, how far along, how far beside, angle to that line, half length, half width, own number, run down, place]
var cloth: Array[Sash] = []     ## loose ends of cloth; the drawings only show the knots
var cloth_at: Array[String] = []


func _ready() -> void:
	add_child(sprite)
	add_child(over)
	add_child(shining)
	over.draw.connect(_draw_over)
	shining.draw.connect(_draw_marks)
	material = Pen.FLAT
	over.material = Pen.FLAT
	shining.material = Pen.FLAT
	shining.add_to_group("shines")
	if not Art.sets.has(kind):
		Art.sets[kind] = Art.stand_in(half, tall)
	sprite.setup(kind)
	if machine:
		(sprite.material as ShaderMaterial).set_shader_parameter("wound_wet", Gore.OIL)
		(sprite.material as ShaderMaterial).set_shader_parameter("wound_deep", Gore.OIL_DARK)
	hp_shown = hp


## Ties two loose ends of cloth to a named point of the drawings.
func tie(at: String, ends: Array, light: Color, dark: Color, behind := false) -> void:
	var s := Sash.new()
	s.cut(ends, light, dark)
	s.waits = true
	cloth.append(s)
	cloth_at.append(at)
	add_child(s)
	if behind:
		move_child(s, 0)
	s.reset(pos + sprite.anchor(at))


func _draw_over() -> void:
	pass


func go(s: String, clip := "", restart := true) -> void:
	state = s
	st = 0
	if clip != "":
		sprite.play(clip, restart)


func middle() -> Vector2:
	return pos + Vector2(0, -tall * 0.5)


## Where that sign is.
func cut_here() -> Vector2:
	return middle()


func alive() -> bool:
	return not dead


func winding_up() -> bool:
	return false


## From now on it guards this piece of floor and the way out of it, from the first column to the second.
func stands_guard(on: Vector2) -> void:
	keeps_to(on)


## Nothing brings it out of these columns, not its own run and no blow.
func keeps_to(on: Vector2) -> void:
	var walled := func(x: float) -> bool: return level.solid(floori(x), floori(pos.y - 1.2))
	bounds = Vector2(-INF if walled.call(on.x - 0.5) else on.x, INF if walled.call(on.y + 0.5) else on.y)


## Would it have left what it guards here?
func strays(x: float) -> bool:
	return bounds != Vector2.ZERO and (x < bounds.x or x > bounds.y)


func step_x(d: float) -> void:
	var was := pos
	super(d)
	if bounds != Vector2.ZERO:
		pos.x = clampf(pos.x, bounds.x + half, bounds.y - half)
	if grounded and not flies and pos.x != was.x and _into_a_shaft(was):
		pos = was
		wall = signi(int(signf(d)))


## Has this step brought its foot over the edge of a lift's shaft? Nobody but her has any business in there.
func _into_a_shaft(was: Vector2) -> bool:
	var foot := pos.x + signf(pos.x - was.x) * half
	return game.lifts.any(func(l: Lift) -> bool:
		return was.y > l.top - 0.1 and was.y < l.foot - 0.5 and l.in_shaft(foot, level) and not level.goes_on(was, foot))


## Does it stand at ease, on its own feet or in the air?
func at_ease() -> bool:
	return held == 0 and (grounded or flies) and state in AT_EASE and not strikes()


## Has a blow just driven it to where it is, on the floor or through the air? Then it is on its way anyhow, and a little more of it does not show. Heavy ones are not.
func driven() -> bool:
	return held == 0 and not flies and heavy < 3.0 and (state == "flinch" or (state == "stagger" and st < 24))


## Does it make room for somebody who stands in it (main._spread)?
func makes_room() -> bool:
	return at_ease() or driven()


## Can it go that way at all, and is that still its own piece of floor?
func may_go(way: float) -> bool:
	return flies or not strays(pos.x + way * (half + 0.25))


## A small step aside. by: how far. It shows in the legs (Walker.legs).
func shoved_by(by: float) -> void:
	var was := pos.x
	step_x(by)
	shoved = pos.x - was


## Nobody of its kind has let go of a blow yet in this run. The first one gets to it: it notices her sooner, begins at once, and it takes more
## to stop it. Those who know how use it (orb.gd, spare.gd, runner.gd) and say so when it is done (shows).
func debut() -> bool:
	return news and not game.met.has(kind)


func shows() -> void:
	game.met[kind] = true


## How much of a small shot gets through what it hits: 1 is all of it, and less than that glances off with sparks. side: the way the shot flies.
func soaks(_side: float) -> float:
	return 1.0


## What a blow of this force takes from its life.
func costs(force: float) -> float:
	return force


## Small shots lose their force on a long way.
func thinned() -> float:
	return remap(clampf(pos.distance_to(hero.pos), 9.0, 15.0), 9.0, 15.0, 1.0, 0.45)


## Is it its turn? True from the first tick of its warning to the last one in which its body can hurt her. As long as it is, nobody else begins
## (main.may_strike). What it has sent off or put down by then is booked (main.book).
func strikes() -> bool:
	return winding_up() or danger()[0] < 999


## Could it strike in a moment, if it were its turn?
func nearly_ready() -> bool:
	return maxi(cooldown, global_cd) < 16 and (grounded or flies) and state in ["chase", "hunt"]


## Off balance: it can be cut straight through.
func open() -> bool:
	return state == "stagger" and not spent


## Is its body on its way with a blow (Walker.carried)? Then she does not hold it up.
func carries() -> bool:
	return false


## She comes along the floor on her knees. Does she get no further here? Heavy ones do not move, and neither does a shield held against her.
func stops_her(way: float) -> bool:
	return grounded and not flies and (heavy >= 1.4 or guards(way, false))


## Her knees take its feet away. It costs little, and it staggers as it always does, but this is no opening for the cut straight through:
## that one belongs to the roll. Nobody winds up for a blow without his feet; only one that is already on its way goes on, and the first one
## she meets of a kind, who has to show what he does.
func trip(way: float) -> void:
	var loose: bool = (not armoured() or (winding_up() and not debut())) and game.beat >= steady and state != "stagger"
	met_at = Vector2(pos.x, pos.y - 0.35)
	sure = loose
	var had := hp
	var through := take(TRIP, way, 0.03, 0.12, false, false)
	sure = false
	met_at = Vector2.INF
	if not through:
		return
	hero.won(false, TRIP, took(had))
	game.fx.kick_up(pos, way, 0.8)
	Sfx.play("thud", -8.0, 1.25)
	if alive() and loose and state == "stagger":
		spent = true
		if grounded:                                        # head over heels over her, and down again behind her
			vel.y = -clampf(0.23 / heavy, 0.15, 0.23)
			bump.x = -way * 0.075
			grounded = false


## So much life it has really lost, seen from what it had before: a blow is often stronger than what was left.
func took(had: float) -> float:
	return maxf(had - maxf(hp, 0.0), 0.0)


## A blow from below lifts it, if it is light, and then it can be kept up there.
func lifted() -> void:
	if alive() and grounded and not flies and heavy < 1.4 and held == 0 and not armoured() and game.beat >= steady:
		vel.y = -clampf(0.31 / heavy, 0.20, 0.29)
		grounded = false


## Does not flinch.
func armoured() -> bool:
	return false


## Does its guard stop a blow that travels this way? from: the way the hero is facing.
func guards(_from: float, _big: bool) -> bool:
	return false


## How far the place falls back into the dark while it is about to strike: 1 is as far as for her own great cut (main._hush).
func quiets() -> float:
	return 0.0


## For a player who watches: ticks until its next blow lands (999: none is coming), and where.
func danger() -> Array:
	return [999, Rect2()]


func tick() -> void:
	if grounded:
		stood_on = pos.y
	st += 1
	bar = maxi(bar - 1, 0)
	flash = maxi(flash - 1, 0)
	sprite.set_flash(Art.CREAM, 1.0 if flash > 0 else 0.0)      # held through the freeze, then gone. It never fades
	hp_shown = lerpf(hp_shown, hp, 0.10)
	shake = 0.0
	sawed = maxi(sawed - 1, 0)
	jerk = maxi(jerk - 1, 0)
	if held > 0:
		held -= 1
		st -= 1
		vel = Vector2.ZERO
		_blow()
		queue_redraw()
		return
	since = 0 if strikes() else since + 1
	cooldown = maxi(cooldown - 1, 0) if not meek else 30
	global_cd = maxi(global_cd - 1, 0) if not meek else 30
	if meek:
		threat = 0.0
	if not winding_up():
		breach = maxf(breach - 20.0 / 60.0, 0.0)
	micro = maxi(micro - 1, 0)
	if bleed > 0 and not _bleed():
		return
	if not marks.is_empty():
		marks_left -= 1
		if marks_left <= 0 and hero.sword.has_method("open_up"):
			hero.sword.call("open_up", self, 1.0)
			if not alive():
				return
	sway_to = 0.0
	think()
	_sway()
	sprite.flip = dir < 0.0
	sprite.tick()
	_blow()
	queue_redraw()


func _blow() -> void:
	over.queue_redraw()
	shining.queue_redraw()
	if not wounds.is_empty():
		_wear()
	for i in cloth.size():
		cloth[i].tick(pos, pos + sprite.anchor(cloth_at[i]).rotated(sprite.rotation), dir, pos - last)


func think() -> void:
	pass


## A point of the level in the drawing's own cells: from the feet, as if it faced right.
func _drawn(p: Vector2) -> Vector2:
	var q := (p - pos - sprite.position / Art.CELL).rotated(-sprite.rotation)
	return Vector2(-q.x if sprite.flip else q.x, q.y)


## A cut stays on the part of the body it was made on, whatever that does next. The fourth takes the place of the oldest.
func _cut_open(at: Vector2, way: float, deep: float) -> void:
	var p := _drawn(at)
	var turn := way - sprite.rotation
	if sprite.flip:
		turn = PI - turn
	var js := sprite.frame().joints
	var names: Dictionary = Art.joints.get(kind, {})
	var w := [-1, -1, 0.0, 0.0, turn, 0.30 * deep * randf_range(0.85, 1.2), 0.050 * deep * randf_range(0.85, 1.2), randf() * 40.0, 0.0, p]
	if js.is_empty():
		var box := sprite.frame().dst
		var mid := box.get_center() / Art.CELL
		w[9] = mid + (p - mid).limit_length(minf(box.size.x, box.size.y) / Art.CELL * 0.22)
	else:
		var best := 99.0
		for b: Array in BONES:
			var i: int = names[b[0]]
			var k: int = names[b[1]]
			var d := js[k] - js[i]
			var u := clampf((p - js[i]).dot(d) / maxf(d.length_squared(), 0.001), 0.12, 0.88)
			var gap: float = absf(p.y - js[i].lerp(js[k], u).y) + b[2]
			if gap < best:
				best = gap
				w[0] = i
				w[1] = k
				w[2] = u
				w[3] = clampf((p - js[i]).dot(d.normalized().orthogonal()), -0.12, 0.12)
				w[4] = turn - d.angle()
	wounds.append(w)
	if wounds.size() > WOUNDS:
		wounds.pop_front()
	_wear()


func _wear() -> void:
	var js := sprite.frame().joints
	var at := PackedVector4Array()
	var how := PackedVector4Array()
	for w: Array in wounds:
		w[8] = minf(w[8] + 0.016, 1.0)
		var turn: float = w[4]
		if w[0] >= 0:
			var a := js[w[0]]
			var d := js[w[1]] - a
			w[9] = a + d * w[2] + d.normalized().orthogonal() * w[3]
			turn += d.angle()
		at.append(Vector4(w[9].x * Art.CELL, w[9].y * Art.CELL, cos(turn), sin(turn)))
		how.append(Vector4(w[5] * Art.CELL, w[6] * Art.CELL, w[7], w[8]))
		if held == 0 and alive() and randf() < (0.045 if absf(pos.x - last.x) > 0.01 else 0.02):         # it leaves a trail
			var q := Vector2(-w[9].x if sprite.flip else w[9].x, w[9].y).rotated(sprite.rotation)
			game.gore.drip(pos + sprite.position / Art.CELL + q, machine)
	while at.size() < WOUNDS:
		at.append(Vector4(0, 0, 1, 0))
		how.append(Vector4(1, 1, 0, 0))
	var m := sprite.material as ShaderMaterial
	m.set_shader_parameter("wound_at", at)
	m.set_shader_parameter("wound_is", how)
	m.set_shader_parameter("wounds", wounds.size())


## It leans away before a blow, whips forward with it, and rocks when it is hit. The feet stay where they are.
func _sway() -> void:
	sway_v += (sway_to - sway) * 0.20 - sway_v * 0.30
	sway = clampf(sway + sway_v, -0.26, 0.26)
	sprite.lean = sway


## Threat rises 3 a second while the hero is in view; at 1.0 the enemy commits. So about a third of a second of notice.
func look(ahead := 15.0, behind := 7.0, up := 4.5, down := 2.5) -> bool:
	if debut():                                                 # nobody gets past the first one unseen
		ahead = maxf(ahead, 17.0)
		behind = maxf(behind, 12.0)
		up = maxf(up, 6.0)
		down = maxf(down, 5.0)
	var d := hero.pos - pos
	var f := d.x * dir
	var seen: bool = not game.calm and hero.state != Hero.S.DEAD and f < ahead and f > -behind and d.y > -up and d.y < down \
		and level.sees(middle(), hero.pos + Vector2(0, -1.0)) and not (debut() and game.meets_another(self))
	threat = minf(threat + (0.2 if debut() else 3.0 / 60.0), 25.0) if seen else maxf(threat - 16.0 / 60.0 * 0.12, 0.0)
	if hero.state == Hero.S.DEAD:
		threat = 0.0
	return seen


func aware() -> bool:
	return threat >= 1.0


## A blow from the hero. angle: the way the blade travels, for a hero who faces right. Returns whether it got through.
func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	if not alive():
		return false
	bar = 150
	var side := from if from != 0.0 else (signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else 1.0)
	var stands: Vector2 = game.drinks.stands if game.drinks.stands != Vector2.INF else hero.pos
	var at := Vector2(clampf(stands.x + from * 1.5, pos.x - half * 1.5, pos.x + half * 1.5) if from != 0.0 else pos.x, clampf(stands.y - 1.15, pos.y - tall * 0.9, pos.y - 0.35))
	if met_at != Vector2.INF:
		at = Vector2(clampf(met_at.x, pos.x - half, pos.x + half), clampf(met_at.y, pos.y - tall * 0.95, pos.y - 0.15))
	if sure:
		at.x = pos.x
	elif not past and guards(from, big):
		blocked(force, side, Vector2(pos.x + dir * (half + 0.35), at.y))
		game.drinks.stopped(self)
		return false
	hp -= costs(force)
	threat += force
	flash = 3
	shake = 1.0
	var way := Vector2(cos(angle) * side, sin(angle)).angle()
	if torn:
		game.fx.star(at, 1.05, true)
	else:
		game.fx.cut(at, way, big or crit, crit)
	game.fx.sparks(at, side, 9 if big or crit else 5, 0.42 if big else 0.34, Fx.HOT if crit else Fx.FOAM)
	if machine:
		game.fx.shards(at, side, 4 if big else 2, chips, 0.10)
	var small := clampf(force / 24.0, 0.5, 1.0)                 # a small blade makes small wounds
	if hp > 0.0:
		game.gore.cut(at + Vector2(side * 0.1, 0), way, 1.6 if big or crit else small, machine)
		if torn:
			for i in 3:
				_cut_open(at + Vector2(randf_range(-0.5, 0.5) * half, randf_range(-0.28, 0.28)), randf() * PI, 0.34)
		else:
			_cut_open(at, way, 1.5 if big or crit else 0.4 + 0.6 * small)
	bump.x += side * kick / heavy
	sway_v += side * (0.085 if big or crit else 0.045) / maxf(heavy, 0.8)
	sprite.squash = Vector2(0.93, 1.05) if not (big or crit) else Vector2(0.88, 1.09)
	if winding_up():
		breach += force
	low_blow = angle > 0.0 and not big
	if hp <= 0.0:
		die(side, at, way)
		return true
	Sfx.play("crit" if crit else ("hit3" if big else "hit%d" % randi_range(1, 2)), -2.0 if big or crit else -7.0 + 3.0 * small, randf_range(0.94, 1.06) * (1.0 if big or crit else 1.36 - 0.36 * small))
	if not machine:
		Sfx.play("gash", -5.0 if big or crit else -11.0 + 3.0 * small, randf_range(0.88, 1.12))
	if breach >= breach_at or sure:                             # whoever is cut through and lives goes down on his knees
		breach = 0.0
		broken()
	elif not (armoured() or game.beat < steady):
		if big and grounded and not flies and heavy < 1.4:      # the light ones leave the ground, and can be kept there
			vel.y = -clampf(0.31 / heavy, 0.20, 0.29)
			grounded = false
		elif not grounded and not flies:
			vel.y = minf(vel.y, -0.055)
		flinch()
	return true


## A cut that does not open yet: a hairline of light stays on the body (arms/long.gd).
func marked(way: float, ticks: int) -> void:
	if marks.size() == 3:
		marks.pop_front()
	marks.append(way)
	marks_left = ticks
	marks_age = 0


func _draw_marks() -> void:
	if marks.is_empty() or not alive():
		return
	marks_age += 1
	var mid := (middle() - pos) * Art.CELL + sprite.position
	var long := (0.62 + 0.30 * maxf(tall, half * 2.0)) * Art.CELL
	for i in marks.size():
		var v := Vector2.from_angle(marks[i])
		var new := 1.0 if i < marks.size() - 1 else minf(marks_age / 5.0, 1.0)          # it runs across the body once, then it is only a line
		var pts := PackedVector2Array([mid - v * long, mid + v * long * (2.0 * new - 1.0)])
		if new < 0.1:
			continue
		pts = PackedVector2Array([pts[0], pts[0].lerp(pts[1], 0.25), pts[0].lerp(pts[1], 0.5), pts[0].lerp(pts[1], 0.75), pts[1]])
		Pen.stroke(shining, pts, 6.0, Art.INK, 0.5)
		Pen.stroke(shining, pts, 3.0, Fx.FOAM, 0.5)


## One more small cut that stays open.
func bleeds(ticks: int, most: int, hard := 1.0) -> void:
	bleed = mini(bleed + 1, most)
	bleed_hard = hard
	bleed_left = ticks


## Every fifth of a second it costs a little, and it shows. Returns whether it still stands.
func _bleed() -> bool:
	bleed_left -= 1
	if bleed_left <= 0:
		bleed = 0
	elif bleed_left % 12 == 0:
		hp -= costs(BLEED * bleed * bleed_hard)
		bar = maxi(bar, 90)
		var side := signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else 1.0
		var at := middle() + Vector2(randf_range(-0.6, 0.6) * half, randf_range(-0.2, 0.2) * tall)
		if hp <= 0.0:
			die(side, at, Vector2(side, 0.5).angle())
			return false
		game.gore.cut(at, Vector2(randf_range(-0.6, 0.6), 1.0).angle(), 0.16 + 0.05 * bleed, machine)
	return true


## The teeth of a saw: not one blow but a hundred small ones, and it goes deeper with each. at: where it is in the body.
## mess: how much of it flies, 1 for the first bite.
func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	if not alive():
		return false
	bar = 150
	if not past and guards(from, false):
		gnawed(force, from, Vector2(pos.x + dir * (half + 0.35), clampf(at.y, pos.y - tall * 0.9, pos.y - 0.35)))
		return false
	at = Vector2(clampf(at.x, pos.x - half * 0.8, pos.x + half * 0.8), clampf(at.y, pos.y - tall * 0.92, pos.y - 0.18))
	hp -= costs(force)
	threat += force
	shake = 1.0
	sawed = 7
	if winding_up():
		breach += force
	if hp <= 0.0:
		die(from, at, Vector2(from, -0.35).angle())
		return true
	game.gore.sawn(at, from, mess, machine)
	if machine:
		game.fx.shower(at, Vector2(-from * 0.8, -1.0).angle(), 0.45, 3 + int(mess * 2.0), 0.46)
	else:
		game.fx.shower(at, Vector2(-from * 0.8, -1.0).angle(), 0.45, 1, 0.40)
	if randf() < 0.30:
		if machine:
			game.fx.shards(at, -from, 1, chips, 0.09)
		_cut_open(at, randf_range(-0.6, 0.6), 0.7 + 0.5 * mess)
	if breach >= breach_at:
		breach = 0.0
		broken()
	elif not (armoured() or game.beat < steady) and held == 0:
		flinch()
	return true


## One small shot out of many: a hole, not a gash. Only a handful of them together make it flinch. at: where it goes in, way: where to.
func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	if not alive():
		return false
	bar = 150
	at.y = clampf(at.y, pos.y - tall * 0.95, pos.y - 0.12)
	if not past and guards(side, false):
		dinged(force, side, Vector2(pos.x + dir * (half + 0.30), at.y))
		game.drinks.stopped(self)
		return false
	at.x = clampf(at.x, pos.x - half, pos.x + half)
	var through := 1.0 if past else soaks(side)
	force *= through
	hp -= costs(force)
	threat += force
	holes += 1
	sprite.squash = Vector2(0.94, 1.045)                       # no flash: twelve of them a second would only flicker
	jerk = 3
	if through < 0.7 and hp > 0.0:                             # most of it glances off: sparks fly back, no hole, a light ring of metal
		if holes % 2 == 1:
			game.fx.prick(at, PI if side > 0.0 else 0.0, 0.40, false)
			Sfx.play("block", -15.0, randf_range(1.3, 1.55))
		game.fx.sparks(at, -side, 3, 0.36, Fx.HOT)
		bump.x += side * push * through / heavy
		sway_v += side * 0.02 / maxf(heavy, 0.8)
		_punched(force)
		return true
	game.fx.prick(at, way, 1.05 if crit else (0.50 if holes % 3 else 0.72), true)
	game.fx.star(at, 0.46 if crit else 0.27)
	game.fx.shower(at, way + PI, 0.50, 2, 0.30, 0.8)
	if hp <= 0.0:
		die(side, at, way)
		return true
	game.gore.prick(at, way, machine)
	if machine:
		game.fx.shards(at, -side, 1 + holes % 2, chips, 0.085)
	if holes % 3 == 1:
		_cut_open(at, way + randf_range(-0.5, 0.5), 0.42)
	bump.x += side * push / heavy
	sway_v += side * 0.034 / maxf(heavy, 0.8)
	Sfx.play("hit%d" % randi_range(1, 2), -9.0, randf_range(1.18, 1.38))
	if holes % 3 == 1:
		Sfx.play("clank" if machine else "gash", -14.0, randf_range(1.15, 1.35))
	_punched(force)
	return true


## What a small shot does to its balance.
func _punched(force: float) -> void:
	if winding_up():
		breach += force
	pricks += force
	if breach >= breach_at:
		breach = 0.0
		pricks = 0.0
		broken()
	elif pricks >= PRICKS and not (armoured() or game.beat < steady) and held == 0:
		pricks = 0.0
		if not grounded and not flies:
			vel.y = minf(vel.y, -0.04)
		flinch()


## A small shot that does not get through its guard.
func dinged(_force: float, side: float, at: Vector2) -> void:
	game.fx.prick(at, PI if side > 0.0 else 0.0, 0.34, false)
	game.fx.sparks(at, -side, 2, 0.34)
	Sfx.play("block", -15.0, randf_range(1.25, 1.5))


## A saw that does not get through: it stands in a fountain of sparks.
func gnawed(_force: float, side: float, at: Vector2) -> void:
	sawed = 5
	game.fx.shower(at, Vector2(-side, -0.8).angle(), 0.55, 8, 0.52)
	game.freeze(1)


func blocked(_force: float, side: float, at: Vector2) -> void:
	game.fx.star(at, 0.62)
	game.fx.sparks(at, -side, 7, 0.36)
	Sfx.play("block", -5.0, randf_range(0.95, 1.08))


func flinch() -> void:
	pass


func broken() -> void:
	pass


## It falls apart along the line of the last blow: people into flesh and blood, machines into steel and oil.
func die(side: float, at: Vector2, way: float) -> void:
	hp = 0.0
	bar = 0
	dead = true
	visible = false
	Sfx.play("cutdown" if machine else "die", -3.0)
	Sfx.play("burst", -1.0)
	var through := Vector2(pos.x, clampf(at.y, pos.y - tall * 0.72, pos.y - tall * 0.42)) if not flies else middle()
	game.gore.burst(self, side, through, way, 1.25 if sure else 1.0)
	if machine:
		game.fx.shards(middle(), side, 12, chips, 0.14)
		game.fx.sparks(middle(), side, 14, 0.46, Fx.HOT)
		game.fx.sparks(middle(), -side, 6, 0.30, Fx.FOAM)
	game.fx.ring(middle(), 1.9, Fx.FOAM, 0.9, 13)
	game.mob_died(self)


## Drawing position; while the world stands still the one who was hit trembles.
func place(alpha: float) -> void:
	super(alpha)
	if sawed > 0 and alive():
		position += Vector2(randf_range(-2.6, 2.6), randf_range(-1.2, 1.2))
	elif jerk > 0 and alive():
		position += Vector2((2.6 if jerk % 2 else -2.6), randf_range(-0.8, 0.8))
	elif shake > 0.0 and game.frozen > 0:
		position.x += (3.5 if game.frozen % 2 == 0 else -3.5)


## The life bar is a thin inked rule that only shows while it matters.
func _draw() -> void:
	if bar <= 0 or not alive() or not game.hud.visible:
		return
	var a := clampf(bar / 20.0, 0.0, 1.0)
	var wide := 1.35 * Art.CELL
	var at := Vector2(-wide * 0.5, 0.30 * Art.CELL)
	draw_rect(Rect2(at - Vector2(2.5, 2.5), Vector2(wide + 5, 9)), Color(Art.INK, a))
	draw_rect(Rect2(at, Vector2(wide * clampf(hp_shown / hp_max, 0, 1), 4)), Color(Art.CREAM, a))
	draw_rect(Rect2(at, Vector2(wide * clampf(hp / hp_max, 0, 1), 4)), Color(Fx.RED, a))
	if breach > 0.0:
		draw_rect(Rect2(at + Vector2(0, 8), Vector2(wide * clampf(breach / breach_at, 0, 1), 3)), Color(Fx.HOT, a))
