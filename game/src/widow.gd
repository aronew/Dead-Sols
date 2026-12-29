class_name Widow
extends Walker
## Eave Widow: she hangs under a beam, creeps along it until she is over whoever walks there, digs her claws in, and drops. Her place is fixed as soon
## as she scrapes. Whoever steps out of the shadow finds her spread out on the floor, open to everything. One hit while she hangs or falls, and she
## comes down on her back. On the floor she hurts nobody: she runs a few steps and leaps up again.
## Three things say where she is: the scraping, the pale legs under the dark wood, and her shadow. It has a body and six legs, so it is hers alone.

const HANGS := 1.80             ## her lowest claw hangs so far below the beam
const ROUND := 24               ## ticks of one round of the drawings of "creep",
const REACHES := 1.08           ## which carries her so far
const SCRAPE := 30              ## ticks from the first claw that digs in to the drop
const GLINT := 11
const WARNS := 47               ## and at least so many from that claw until she lands: under a low beam she digs longer
const LANDS := 4                ## the blow is there for so long
const LIES := 48
const ON_BACK := 84
const RUNS := 0.085             ## on the floor
const RUN_FOR := 36
const LEAPS := 24               ## and up again: in the air from the eighth of these ticks on
const BLOW := Rect2(-1.0, -1.2, 2.0, 1.2)
const HURTS := 15.0
const PUSH := 0.12              ## how fast she is when she lets go
const SEES := 9.0
const OVER := 0.4               ## so near over her she stops
const LOWEST := 4.0             ## a beam so high over the floor is one for her,
const HIGHEST := 8.6            ## up to this
const ROOMY := 3.0              ## and the floor under it has to be so wide: there is always a way out
const OFF_DOORS := 2.0
const REACH := 1.1              ## whoever is no further than this from a spot she can drop on is hers. For all others she shuts her shells
const KEEPS := 34.0             ## nobody kills the first one before it has let go
const SHY := 100                ## ticks she draws back after a shot that glanced off
const WOOD := Color("7a5e4a")

## The shadow under her: a body and six legs, flat on the floor. In cells, half as wide as her blow. From foes/build/widow/shade2.py
const SHADE := [-1.010, 0.035, -0.995, 0.043, -0.958, 0.028, -0.780, -0.003, -0.525, -0.010, -0.470, -0.005, -0.443, 0.028, -0.412, 0.045, -0.427, 0.058, -0.527, 0.087, -0.642, 0.138, -0.670, 0.160, -0.670, 0.170, -0.657, 0.177, -0.350, 0.122, -0.203, 0.087, -0.070, 0.098, 0.070, 0.098, 0.203, 0.087, 0.388, 0.130, 0.660, 0.177, 0.670, 0.160, 0.640, 0.138, 0.410, 0.048, 0.443, 0.028, 0.465, -0.005, 0.487, -0.010, 0.792, -0.015, 0.950, 0.000, 0.993, 0.013, 1.005, 0.010, 1.010, -0.005, 0.938, -0.035, 0.762, -0.075, 0.603, -0.090, 0.600, -0.095, 0.740, -0.113, 0.750, -0.120, 0.740, -0.138, 0.657, -0.150, 0.560, -0.152, 0.388, -0.138, 0.297, -0.120, 0.203, -0.087, 0.070, -0.098, -0.070, -0.098, -0.203, -0.087, -0.300, -0.120, -0.390, -0.138, -0.580, -0.152, -0.703, -0.145, -0.750, -0.130, -0.740, -0.113, -0.588, -0.095, -0.588, -0.087, -0.767, -0.062, -0.885, -0.030, -1.002, 0.018]

var beam := 0.0                 ## the row of its underside
var low := 0.0                  ## the picture may show a thicker beam than the ground has: she hangs so much lower
var floor_y := 0.0              ## the floor under her
var spots: Array[Vector2] = []  ## where she may come down: x, and the row of the floor there
var from_x := 0.0               ## so far the beam goes to the left
var to_x := 0.0                 ## and to the right
var has_beam := false
var aim_x := 0.0                ## the spot nearest to the hero,
var within := false             ## and whether she would hit her from there
var hold := SCRAPE              ## how long she digs this time,
var falls := 17                 ## and how long she falls
var part := 0                   ## ticks into this round of creeping,
var parts := ROUND              ## out of so many,
var on := 0.0                   ## and so far it goes in each
var lurks := false              ## as near as she can come, and waiting,
var fidget := 1.0               ## a little to this side and a little to that
var shy := 0
var hurried := false            ## struck before she has shown what she does: she wants to do it now
var warm := false               ## she has come down before: from now on she loses no time
var first := false              ## and she is on her way down for the first time
var shade := Node2D.new()
var dark := 0.0                 ## how much of the shadow there is,
var wide := 0.0                 ## how far its legs are out,
var hard := false               ## and its place will not change any more
var dust := Shavings.new()


## Curls of wood that trickle from a beam: pale, slow, each on its own way from side to side. They lie on the floor for a moment.
class Shavings extends Node2D:
	const PALE := [Color("efe2c6"), Color("d8c39c"), Color("b99a72")]
	var all: Array = []           ## [place, speed, turn, how fast it turns, size, tone, the row of the floor, ticks left once it lies]

	func _init() -> void:
		material = Pen.FLAT
		draw.connect(_draws)

	func fall(at: Vector2, row: float, away := 0.0, up := 0.0) -> void:
		if all.size() < 70:
			all.append([at, Vector2(away, up + randf_range(0.0, 0.02)), randf() * TAU, randf_range(-0.16, 0.16), randf_range(0.045, 0.105), PALE[randi() % 3], row, 40])

	func tick() -> void:
		for s: Array in all:
			if s[0].y >= s[6]:
				s[7] -= 1
				continue
			s[2] += s[3]
			s[1].y = minf(s[1].y + 0.0042, 0.072)
			s[1].x *= 0.93
			s[0] += s[1] + Vector2(sin(s[2] * 0.8) * 0.018, 0.0)
			s[0].y = minf(s[0].y, s[6])
		all = all.filter(func(s: Array) -> bool: return s[7] > 0)
		queue_redraw()

	## All of them in one go, cut into triangles by hand: some are so thin that nobody else can do it.
	func _draws() -> void:
		var pts := PackedVector2Array()
		var cols := PackedColorArray()
		var idx := PackedInt32Array()
		for s: Array in all:
			var lies: bool = s[0].y >= s[6]
			var r: float = s[4] * Art.CELL * minf(s[7] / 14.0, 1.0)
			var thin := 0.30 + 0.30 * absf(sin(s[2] * 1.7))          # it turns over as it falls
			var way := Vector2.RIGHT if lies else Vector2.from_angle(s[2])
			var side := way.orthogonal() * (-0.30 if lies else -thin)
			var c: Vector2 = s[0] * Art.CELL
			var n := pts.size()
			# a sickle: thick in its middle, both ends bent the same way
			for p: Vector2 in [Vector2(-1.25, -1.3), Vector2(-0.62, 0.35), Vector2(0, 0.75), Vector2(0.62, 0.35), Vector2(1.25, -1.3), Vector2(0.45, -0.62), Vector2(0, -0.30), Vector2(-0.45, -0.62)]:
				pts.append(c + way * p.x * r + side * p.y * r)
				cols.append(s[5])
			for k: int in [0, 1, 7, 1, 6, 7, 1, 2, 6, 2, 3, 6, 3, 5, 6, 3, 4, 5]:
				idx.append(n + k)
		if not idx.is_empty():
			RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, pts, cols)


func _init() -> void:
	kind = "widow"
	half = 0.80
	tall = 1.2
	hp = 55.0
	hp_max = 55.0
	heavy = 0.8
	walk = 0.0
	chase = RUNS
	stride = RUNS
	turn_time = 12
	stun_time = ON_BACK
	shadow = 0.0
	quick = WARNS
	chips = Color("6e5a4c")
	breach_at = 1.0
	cut_size = 0.55
	shade.material = Pen.FLAT
	shade.draw.connect(_draw_shade)


func _ready() -> void:
	super()
	over.add_to_group("shines")                          # the light of her eye


func _exit_tree() -> void:
	for n: Node2D in [shade, dust]:
		if is_instance_valid(n):
			n.queue_free()


func go(s: String, clip := "", restart := true) -> void:
	super(s, clip, restart)
	sprite.rate = 1.0                                    # she may have crept backwards
	sprite.jolt = Vector2.ZERO
	tall = 1.5 if under_beam() else (1.0 if s in ["lie", "run", "about", "idle"] else 1.2)


# ------------------------------------------------------------------ what the others ask her
func under_beam() -> bool:
	return state in ["hang", "notice", "settle", "creep", "scrape", "catch", "turnup"]


func winding_up() -> bool:
	return state in ["scrape", "drop"]


## Another one of her kind on its way down, or on the floor: then this one only creeps.
func _one_is_down() -> bool:
	return game.mobs.any(func(m: Mob) -> bool: return m != self and m is Widow and m.alive() and not m.meek and absf(m.pos.x - pos.x) < 14.0 and m.state in ["scrape", "drop", "land", "lie"])


func danger() -> Array:
	if state == "scrape":
		return [hold - st + falls, Rect2(BLOW.position + Vector2(pos.x, floor_y), BLOW.size)]
	if state == "drop":
		return [maxi(falls - st, 0), Rect2(BLOW.position + Vector2(pos.x, floor_y), BLOW.size)]
	if state == "land" and st < LANDS:
		return [0, Rect2(BLOW.position + pos, BLOW.size)]
	return [999, Rect2()]


func nearly_ready() -> bool:
	return state == "creep" and within and absf(hero.pos.x - pos.x) < 1.5


## The sign for the cut straight through lies on her eye.
func cut_here() -> Vector2:
	return pos + sprite.anchor("body", Vector2(0, -0.5))


# ------------------------------------------------------------------ her beam
## Is there wood over x, with air under it?
func _wood(x: float) -> bool:
	return level.solid(floori(x), floori(beam - 0.5)) and not level.solid(floori(x), floori(beam + 0.5)) and not level.solid(floori(x), floori(beam + 1.4)) and not level.inside(Vector2(x, beam + 1.2))


## Looks up from the floor at x for a beam, how far it goes, and where under it she may come down. Returns whether there is one.
func _finds(x: float, y: float) -> bool:
	var f := level.floor_below(x, y - 0.3)
	for row in range(floori(f + 0.001 - LOWEST) - 1, floori(f - HIGHEST) - 2, -1):
		if not level.solid(floori(x), row):
			continue
		beam = row + 1.0
		var most := minf(roams, 12.0)
		from_x = x
		to_x = x
		while _wood(from_x - 0.25 - 0.55) and home.x - from_x < most:
			from_x -= 0.25
		while _wood(to_x + 0.25 + 0.55) and to_x - home.x < most:
			to_x += 0.25
		spots.clear()
		var at := from_x
		while at <= to_x:
			var below := level.floor_below(at, beam + 1.0)
			if _comes_down(at, below):
				spots.append(Vector2(at, below))
			at += 0.125
		return not spots.is_empty()
	return false


## May she drop there? Never on to an edge, over a lift, close to a door, or where nobody could step aside.
func _comes_down(x: float, row: float) -> bool:
	if row - beam < LOWEST - 0.1 or row - beam > HIGHEST or level.inside(Vector2(x, row - 0.4)):
		return false
	for off: float in [-half, -0.4, 0.4, half]:
		if absf(level.floor_below(x + off, beam + 1.0) - row) > 0.45:
			return false
	if game.lifts.any(func(l: Lift) -> bool: return x + 1.0 > l.x0 and x - 1.0 < l.x1 + 1.0 and row > l.top - 0.1 and row < l.foot + 0.1):
		return false
	var r: Room = level.rooms[level.room_at(Vector2(x, row - 0.5))]
	if x < r.at.x + OFF_DOORS or x > r.at.x + r.w - OFF_DOORS:
		return false
	var room_ := 0.0
	for way: float in [-1.0, 1.0]:
		var p := Vector2(x, row)
		while room_ < ROOMY and absf(p.x - x) < ROOMY:
			var next := level.path(p, p.x + way * 0.25, 0.27)
			if next == INF or level.inside(Vector2(p.x + way * 0.25, next - 0.5)):
				break
			p = Vector2(p.x + way * 0.25, next)
			room_ += 0.25
	return room_ >= ROOMY


## The spot nearest to x with a floor as high as this one, INF if there is none.
func _nearest(x: float, row: float) -> float:
	var best := INF
	for s in spots:
		if absf(s.y - row) < 1.3 and absf(s.x - x) < absf(best - x):
			best = s.x
	return best


func _may_drop_here() -> bool:
	return spots.any(func(s: Vector2) -> bool: return absf(s.x - pos.x) < 0.13)


## How long she falls from here to the floor.
func _falls_for() -> int:
	var y := pos.y
	var v := PUSH
	var n := 0
	while y < floor_y and n < 90:
		v = (v + GRAVITY)
		y += v
		v *= DRAG
		n += 1
	return n


# ------------------------------------------------------------------ thinking
func look(ahead_ := 0.0, behind := 0.0, up := 0.0, down := 0.0) -> bool:
	return super(maxf(ahead_, SEES + 2.0), maxf(behind, SEES + 2.0), maxf(up, 4.0), maxf(down, 10.0))


func think() -> void:
	if state == "":
		_begins()
	look()
	shy = maxi(shy - 1, 0)
	_watch()
	if under_beam():
		vel = Vector2.ZERO
		bump = Vector2.ZERO
		grounded = false
	var d := hero.pos.x - pos.x
	match state:
		"hang": _hangs(d)
		"notice":
			if st >= int(sprite.clip.total / sprite.rate):
				_creeps()
		"settle":                                             # the same drawings backwards
			if sprite.time <= 0:
				go("hang", "hang")
		"turnup":
			if sprite.finished():
				dir = -dir
				_creeps()
		"creep": _creeping()
		"scrape": _scrapes()
		"drop": _drops()
		"land":
			_strikes_the_floor()
			if sprite.finished():
				go("lie", "lie")
		"lie":
			physics()
			if sprite.clip.name == "hurt2" and sprite.finished():
				sprite.play("lie")
				sprite.seek(st)
			if st >= LIES:
				_off(d)
		"about":
			physics()
			if sprite.finished():
				dir = -dir
				go("run", "walk")
		"run": _runs(d)
		"leap": _leaps()
		"catch":
			if sprite.finished():
				go("hang", "hang")
				st = 14
		"fall":
			_stays_over_the_floor()
			_clears_the_edge()
			physics()
			if grounded:
				_flops()
		"stagger":
			_stays_over_the_floor()
			physics()
			if sprite.clip.name == "stagger" and sprite.finished():
				sprite.play("stunned")
			if st >= stun_time:
				go("rise", "rise")
		"rise":
			physics()
			if sprite.finished():
				_off(d)
		"flinch":
			physics()
			if st >= 14:
				_off(d)
		"low":                                                # no beam anywhere: she only gets out of the way
			physics()
			if has_beam or (absf(d) < 4.0 and st > 30 and not meek):
				_off(d)
	sprite.breathing = false
	_heard()
	_shows_shadow()
	dust.tick()


func _begins() -> void:
	game.marks.add_child(shade)
	game.fx.add_child(dust)
	has_beam = _finds(pos.x, pos.y)
	floor_y = level.floor_below(pos.x, pos.y - 0.3)
	if has_beam:
		pos.y = beam + low + HANGS
		last = pos
		go("hang", "hang")
		sprite.seek(absi(hash(home)) % 120)
	else:
		go("low", "idle")


## Where the hero is for her.
func _watch() -> void:
	if not has_beam:
		return
	if under_beam():
		floor_y = level.floor_below(pos.x, beam + 1.0)
	var row := hero.pos.y if hero.grounded else level.floor_below(hero.pos.x, hero.pos.y - 0.1)
	aim_x = _nearest(hero.pos.x, row)
	within = absf(aim_x - hero.pos.x) < REACH


## Would she meet somebody who runs on as she does, if she dug in after so many ticks?
func _comes_by(wait: int) -> bool:
	var v := hero.pos.x - hero.last.x
	if absf(v) < 0.10 or not hero.grounded or (pos.x - hero.pos.x) * v < 0.0 or not _may_drop_here():
		return false
	var falls_ := _falls_for()
	var ahead_ := (pos.x - hero.pos.x) * signf(v) - absf(v) * (wait + maxi(SCRAPE, WARNS - falls_) + falls_)      # so far in front of her she would land
	return ahead_ > -0.1 and ahead_ < 1.5 and aim_x < INF


func _hangs(d: float) -> void:
	if meek or not aware() or aim_x == INF:
		return
	var rush := debut() or hurried
	if absf(d) < SEES and st > (0 if rush else 14):
		_wakes(2.0 if rush else (1.6 if warm else 1.0))
	elif debut() and _comes_by(12):
		_wakes(2.0)


func _wakes(fast: float) -> void:
	go("notice", "notice")
	sprite.rate = fast
	Sfx.play("notice", -11.0)
	_peg(-9.0)


func _creeps() -> void:
	go("creep", "creep")
	sprite.rate = 1.0
	part = 0
	parts = 0
	on = 0.0


## Round after round. Before each of them, when all claws hold and she hangs as in the first drawing, she looks where to go, and whether this is the
## place. So nothing jumps, and the last round ends exactly over her.
func _creeping() -> void:
	part += 1
	pos.x = clampf(pos.x + on, from_x, to_x)
	if part < parts:
		return
	var goal := aim_x
	if not aware() or aim_x == INF:
		goal = home.x if home.x > from_x and home.x < to_x else (from_x + to_x) * 0.5
	elif shy > 0 and not within:
		goal = to_x if hero.pos.x < pos.x else from_x
	var gap := goal - pos.x
	var calls: bool = aware() and within and not meek and _may_drop_here() and (absf(hero.pos.x - pos.x) <= OVER or _comes_by(0))
	if calls and hero.state != Hero.S.DEAD and not _one_is_down() and _may_strike():
		_digs_in()
		return
	if not aware() and absf(gap) < 0.3:
		go("settle", "notice")
		sprite.seek(23)
		sprite.rate = -1.0
		return
	if gap * dir < 0.0 and absf(gap) > 0.8:
		go("turnup", "turnup")
		if hurried or shy > 0:
			sprite.rate = 1.5
		return
	var fast := 2 if hurried or shy > 0 else 1
	lurks = absf(gap) < 0.12
	if lurks:                                      # already there, and it is somebody else's turn: she cannot keep still
		fidget = -fidget
		gap = 0.16 * fidget
	parts = (18 if warm and fast == 1 else ROUND / fast) if absf(gap) > 0.7 else 16 / fast
	if lurks:
		parts = 34
	on = clampf(gap, -REACHES * 1.15, REACHES * 1.15) / parts
	part = 0
	sprite.play("creep")
	sprite.seek(0)
	sprite.rate = float(ROUND) / parts * (1.0 if on * dir >= 0.0 else -1.0)


## The time she falls depends on how high the beam is.
func _may_strike() -> bool:
	falls = _falls_for()
	hold = maxi(SCRAPE, WARNS - falls)
	quick = hold + falls
	return game.may_strike(self)


func _digs_in() -> void:
	go("scrape", "scrape")
	sprite.rate = 1.0
	breach = 0.0
	breach_at = 9999.0 if debut() else 1.0
	strike_at = Rect2(BLOW.position + Vector2(pos.x, floor_y), BLOW.size)
	game.takes_turn(self)
	game.birds.scare(Vector2(pos.x, floor_y), 4.0)
	Sfx.play("peg", -4.0, 0.8)


func _scrapes() -> void:
	game.book(self, hold + falls - st)
	if st in [1, 4, 7, 10]:                                   # claw by claw
		_peg(-6.0 + st * 0.2)
		sprite.squash = Vector2(1.03, 0.97)
	if st == GLINT:
		signal_blow("tipN", 1.0)
		Sfx.hush(hold + falls - GLINT, -9.0)
	if st > GLINT:
		sprite.jolt = Vector2(1.6 if st % 2 else -1.6, 0.8 if st % 3 else -0.8) * minf((st - GLINT) / 8.0, 1.0)
	if st % 2 == 0:
		_trickles(1 if st < GLINT else 2)
	if st >= hold:
		_lets_go()


func _lets_go() -> void:
	first = debut()
	warm = true
	shows()
	hurried = false
	go("drop", "drop")
	breach_at = 1.0
	vel = Vector2(0, PUSH)
	fall_from = pos.y
	grounded = false
	sprite.squash = Vector2(0.90, 1.12)
	for k in 14:
		dust.fall(Vector2(pos.x + randf_range(-0.9, 0.9), beam + 0.1), floor_y, randf_range(-0.05, 0.05), -0.01)
	game.fx.shards(Vector2(pos.x, beam + 0.2), 0.0, 5, WOOD, 0.10)
	Sfx.play("unhook", -3.0)


func _drops() -> void:
	game.book(self, maxi(falls - st, 0))
	vel.x = 0.0
	bump = Vector2.ZERO
	physics()
	if st % 3 == 0:
		game.fx.ghost(sprite, pos, Color("2a3b44"), 6)
	if st > 5:
		game.fx.fall_lines(pos + Vector2(0, -0.6), 1)
	if not grounded and not met and not hero.grounded and st > 3 and hero.state != Hero.S.DEAD and Rect2(pos.x - 0.55, pos.y - 0.7, 1.1, 0.7).intersects(hero.hit_box()):      # whoever has jumped up to meet her
		met = true
		_lands(HURTS)
	if grounded:
		first = false
		go("land", "land")
		sprite.squash = Vector2(1.16, 0.84)
		game.fx.land(pos, 5.4)
		for side: float in [-1.0, 1.0]:
			game.fx.puff(pos + Vector2(side * 1.0, -0.12), 0.13, Vector2(side * 0.09, -0.012))
		if absf(hero.pos.x - pos.x) < 4.0:
			game.punch(0.022, pos)
		game.fx.shards(pos + Vector2(0, -0.1), 0.0, 6, WOOD, 0.10)
		game.birds.scare(pos, 7.0)
		game.shudder(pos, 0.24)
		Sfx.play("shingles", -2.0 - game.muffled(pos))
		_strikes_the_floor()


func _strikes_the_floor() -> void:
	physics()
	if st < LANDS and not met and hero.state != Hero.S.DEAD and Rect2(BLOW.position + pos, BLOW.size).intersects(hero.hit_box()):
		met = true
		_lands_on(Rect2(BLOW.position + pos, BLOW.size), HURTS)


# ------------------------------------------------------------------ on the floor
## Away from her, round first if she looks the wrong way. Where the beam ends behind her it is past her.
func _off(d: float) -> void:
	if not has_beam or pos.y - beam > HIGHEST + 1.0 or pos.y < beam or pos.x < from_x - 1.5 or pos.x > to_x + 1.5:      # she has come down somewhere else
		var was := [beam, from_x, to_x, spots.duplicate(), has_beam]
		has_beam = _finds(pos.x, pos.y) or has_beam
		if spots.is_empty():
			beam = was[0]
			from_x = was[1]
			to_x = was[2]
			spots.assign(was[3])
	var way := -signf(d) if d != 0.0 else -dir
	if has_beam:
		if pos.x < from_x:
			way = 1.0
		elif pos.x > to_x:
			way = -1.0
		elif (to_x - pos.x if way > 0.0 else pos.x - from_x) < 1.0:
			way = -way
	if way != dir:
		go("about", "turn")
	else:
		go("run", "walk")


func _runs(d: float) -> void:
	var goes := not edge_ahead() and wall == 0
	if goes:
		vel.x += RUNS * dir * (1.0 - FRICTION)
	physics()
	if st % 3 == 0:
		_step_heard()
	var under := has_beam and pos.x > from_x and pos.x < to_x and pos.y - beam < HIGHEST + 1.0
	if under and (st >= RUN_FOR or absf(d) > 3.0 or not goes):
		go("leap", "leap")
	elif not goes or st >= 120:
		go("low", "idle")


func _leaps() -> void:
	vel = Vector2.ZERO
	bump = Vector2.ZERO
	var to := beam + low + HANGS
	if st == 1:
		floor_y = pos.y
	if st == 8:
		Sfx.play("dash", -12.0, 1.35)
		game.fx.kick_up(pos, -dir, 0.6)
		sprite.squash = Vector2(0.88, 1.14)
	grounded = st < 8
	var u := clampf((st - 8.0) / (LEAPS - 8.0), 0.0, 1.0)
	pos.y = lerpf(floor_y, to, 1.0 - (1.0 - u) * (1.0 - u))
	if st >= LEAPS:
		pos.y = to
		go("catch", "catch")
		cooldown = 0
		_peg(-5.0)
		_trickles(5)


# ------------------------------------------------------------------ struck
## Whoever she cannot come to cannot hurt her either: she pulls the shells of her roof together, and creeps out of sight.
func guards(_from: float, _big: bool) -> bool:
	return under_beam() and state != "scrape" and has_beam and not within and absf(hero.pos.x - pos.x) > 3.0


func dinged(force: float, side: float, at: Vector2) -> void:
	super(force, side, at)
	_draws_back()


func blocked(force: float, side: float, at: Vector2) -> void:
	super(force, side, at)
	_draws_back()


func _draws_back() -> void:
	threat = maxf(threat, 2.0)
	shy = SHY
	sprite.squash = Vector2(1.06, 0.92)
	_trickles(1)


## The first one of a run hangs on until she has let go by herself.
func _clings() -> bool:
	return (debut() and (state == "" or under_beam())) or (first and state == "drop")


func _spared(force: float) -> float:
	return clampf(hp - KEEPS, 0.0, force) if _clings() else force


func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	var v := vel
	var hit_ := super(_spared(force), from, kick, angle, crit, big)
	if first and state == "drop":                             # nothing holds up the first one either
		vel = v
	return hit_


func sawn(force: float, from: float, at: Vector2, mess: float) -> bool:
	return super(_spared(force), from, at, mess)


## Any shot at all brings her down.
func pricked(force: float, side: float, at: Vector2, way: float, push: float, crit: bool) -> bool:
	var hit_ := super(_spared(force), side, at, way, push, crit)
	if hit_ and alive() and held == 0 and (under_beam() or state in ["drop", "leap"]):
		flinch()
	return hit_


func armoured() -> bool:
	return false


func flinch() -> void:
	if _clings():
		hurried = true
		sprite.squash = Vector2(0.92, 1.08)
		_trickles(3)
		if state == "hang":
			_wakes(2.0)
	elif under_beam() or state in ["drop", "leap"]:
		broken()
	elif state in ["land", "lie"]:
		sprite.play("hurt2", true)
	elif state in ["run", "about", "rise", "flinch", "low"]:
		go("flinch", "hurt")


## She loses her hold, and it is a long way down on to her back.
func broken() -> void:
	if state in ["fall", "stagger"]:
		return
	if _clings():
		return
	var high := not grounded
	spent = false
	go("fall", "fall")
	hurried = false
	bump = Vector2(clampf(bump.x, -0.10, 0.10), 0.0)
	vel = Vector2(0, -0.09 if high else -0.14)
	grounded = false
	fall_from = pos.y
	for k in 8:
		dust.fall(Vector2(pos.x + randf_range(-0.8, 0.8), beam + 0.1), level.floor_below(pos.x, pos.y - 0.3), randf_range(-0.06, 0.06))
	if sure:
		return
	game.impact(3)
	game.freeze(6)
	game.slow(14, 0.34)
	game.punch(0.035, middle())
	game.fx.rays(middle(), 1.6, Fx.HOT)
	game.gore.ribbon(middle(), Vector2(signf(bump.x), -0.8).angle(), 0.40, 10, 0.09, true, 0.4)
	Sfx.play("breach", -4.0)


## Nobody shoves her over an edge: she would lie where no beam is.
func _stays_over_the_floor() -> void:
	var x := pos.x + signf(bump.x) * (half + 0.15) + bump.x
	if bump.x != 0.0 and absf(level.floor_below(x, pos.y - 0.3) - level.floor_below(pos.x, pos.y - 0.3)) > 1.05:
		bump.x = 0.0


## And she does not come to lie half over an edge, a stall's roof for one: while she falls she drifts to where all of her is over the same floor.
func _clears_the_edge() -> void:
	var here := func(x: float) -> bool:
		var f := level.floor_below(x, pos.y - 0.3)
		return absf(level.floor_below(x - 0.7, pos.y - 0.3) - f) < 0.8 and absf(level.floor_below(x + 0.7, pos.y - 0.3) - f) < 0.8
	if here.call(pos.x):
		return
	for off: float in [0.15, 0.3, 0.45, 0.6, 0.75]:
		for way: float in [signf(bump.x) if bump.x != 0.0 else -dir, -signf(bump.x) if bump.x != 0.0 else dir]:
			if here.call(pos.x + off * way) and not level.inside(pos + Vector2((off + 0.3) * way, -0.3)):
				bump.x = 0.0
				pos.x += 0.055 * way
				return


func _flops() -> void:
	go("stagger", "stagger")
	sprite.squash = Vector2(1.14, 0.86)
	game.fx.land(pos, 2.4)
	game.fx.shards(pos + Vector2(0, -0.3), 0.0, 5, chips, 0.09)
	game.shudder(pos, 0.10)
	Sfx.play("shingles", -6.0, 1.2)
	Sfx.play("thud", -6.0)


# ------------------------------------------------------------------ seen and heard
func _trickles(n: int) -> void:
	for k in n:
		var claw: String = ["clawF2", "clawF3", "clawN2", "clawN3"][randi() % 4]
		dust.fall(Vector2(pos.x + sprite.anchor(claw).x + randf_range(-0.08, 0.08), beam + 0.06), floor_y, randf_range(-0.012, 0.012))


## Softer the further away it is.
func _far() -> float:
	return pos.distance_to(hero.pos) * 0.9


func _peg(db: float) -> void:
	if _far() < 18.0:
		Sfx.play("peg", db - 6.0 - _far(), randf_range(0.85, 1.2))


func _step_heard() -> void:
	if _far() < 14.0:
		Sfx.play("peg", -16.0 - _far(), randf_range(1.3, 1.7))


## She is heard before she is seen.
func _heard() -> void:
	match state:
		"hang":
			if absi(game.beat + absi(hash(home))) % 110 < 22 and _far() < 16.0 and not meek:
				Sfx.hold("rasp", -21.0 - _far(), 0.85)
				if game.beat % 9 == 0:
					_trickles(1)
		"creep", "turnup":
			Sfx.hold("rasp", (-13.0 if not lurks else -19.0) - _far(), 0.95 + 0.1 * absf(sprite.rate))
			if sprite.time % ROUND in [0, 5, 12, 17]:
				_peg(-10.0 if not lurks else -16.0)
				if not lurks:
					_trickles(1)
		"scrape":
			Sfx.hold("gouge", -8.0 + 5.0 * minf(st / 20.0, 1.0) - _far() * 0.7, 0.9 + 0.012 * st)
		"stagger":
			if sprite.clip.name == "stunned" and st % 6 == 0:
				_step_heard()


## Soft and small while she creeps; as soon as she digs in, the legs of the shadow shoot out and it stands still, hard and dark.
func _shows_shadow() -> void:
	hard = state in ["scrape", "drop"]
	shadow = 0.95 if grounded and not under_beam() else 0.0        # on the floor the usual one
	if shadow > 0.0 or not has_beam:
		dark = 0.0
	dark = move_toward(dark, 0.88 if hard else (0.35 if under_beam() else 0.0), 0.09)
	wide = lerpf(wide, 1.0 if hard else 0.62, 0.34) if dark > 0.0 else 0.4
	shade.visible = dark > 0.0
	if shade.visible:
		shade.queue_redraw()


## The outline follows the floor: down stairs and slopes, and it ends where that ends.
func _draw_shade() -> void:
	var mid := Vector2(pos.x, floor_y)
	var l: PackedVector2Array = game.marks.line(mid, -1.1)
	l.reverse()
	l.append_array(game.marks.line(mid, 1.1).slice(1))
	var seen: Vector2 = game.marks._seen(mid)
	var p := PackedVector2Array()
	for i in range(0, SHADE.size(), 2):
		var x: float = clampf(pos.x + SHADE[i] * wide, l[0].x, l[-1].x)
		var k := 1
		while k < l.size() - 1 and l[k].x < x:
			k += 1
		var y := lerpf(l[k - 1].y, l[k].y, clampf((x - l[k - 1].x) / maxf(l[k].x - l[k - 1].x, 0.001), 0.0, 1.0)) if l.size() > 1 else floor_y
		p.append(Vector2(x, y + SHADE[i + 1] * lerpf(0.7, 1.0, wide) * seen.y + 0.03 + seen.x) * Art.CELL)
	var idx := Geometry2D.triangulate_polygon(p)
	if idx.is_empty():
		return
	RenderingServer.canvas_item_add_triangle_array(shade.get_canvas_item(), idx, p, PackedColorArray([Color("0a1210", dark)]))
	if hard:
		p.append(p[0])
		shade.draw_polyline(p, Color("ffcdb4", 0.50), 1.7, true)


## Her eye draws a line of light through the air as she falls.
func _draw_over() -> void:
	if state != "drop" or st < 3:
		return
	var at := sprite.anchor("eye", Vector2(0, -0.6)) * Art.CELL
	var long := minf(vel.y * 7.0, 2.3) * Art.CELL
	over.draw_colored_polygon(PackedVector2Array([at + Vector2(-3.4, 0), at + Vector2(0, -long), at + Vector2(3.4, 0), at + Vector2(0, 5)]), Color("e8902c", 0.75))
	over.draw_colored_polygon(PackedVector2Array([at + Vector2(-1.6, 0), at + Vector2(0, -long * 0.72), at + Vector2(1.6, 0), at + Vector2(0, 3)]), Color("ffe58a"))


## Her legs go on for a while without her.
func die(side: float, at: Vector2, way: float) -> void:
	var before: Array = game.gore.pieces.duplicate()
	super(side, at, way)
	Sfx.play("shingles", -5.0, 0.9)
	for p in game.gore.pieces:
		if p not in before and p.chunk.name.begins_with("leg"):
			p.twitch = randi_range(3, 8)
