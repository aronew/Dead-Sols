extends Drink
## Double Vision. LATER ticks after a cut of hers her shadow makes the same cut again, on the spot where she stood and looking the way she looked, with SHARE of its strength.
## It pushes nobody and gives nothing back (Drinks.strike). So she can step away and shoot while it cuts.
##
## All she does with the sword is written down tick by tick (Now): where she is, which drawing, how far the light behind the blade has come, the plates of the
## whip. The shadow is nothing but what she was LATER ticks ago, from a little before the blow until a little after it (shows). It lies behind everybody, also behind
## the red signs on the floor.

const LATER := 28
const SHARE := 0.4
const BEFORE := 6                 ## It can be seen from so many ticks before the blow
const AFTER := 9                  ## to so many after it,
const JOINS := 14                 ## and does not go away in between if the next one begins that soon
const COMES := [0.40, 0.75]       ## how much of it there is in its first ticks, and in the last ones, the other way round
const MOST := 0.92
const TONE := Color(0.345, 0.345, 0.345)      ## what shadow.gdshader prints in the colour of the drink
const LASTS := 3                  ## a blow lasts as long as one of hers
const BITES := 5                  ## The saw: every fifth bite, and with the strength of all five
const RESTS := 60                 ## so many ticks after a bite the next one is the first again
const CUTS := [Hero.S.ATTACK, Hero.S.SLAM, Hero.S.SLAM_LAND, Hero.S.CUT]

## What she was in one tick.
class Now:
	var at: Vector2
	var frame: Art.Frame
	var turn := 0
	var form: Transform2D             ## how the drawing lies about her feet
	var sweeps: Array = []            ## [which one, where its owner was, the tick and the drawing it was on, how long over, how many places]
	var cloth: Array = []             ## the points of her sash
	var chain: Array = []
	var round_ := 0                    ## which of her swings it is

var seen := {}                    ## the tick of the world -> Now
var shows: Array[Vector2i] = []   ## from which of these ticks to which her shadow is seen
var slashes: Array = []           ## [the tick it was made in, how long it still waited then, the slash]
var todo: Array = []              ## the blows that are still to come
var rounds := 0
var bitten := [0, 0.0, 0]         ## how many bites, how strong all of them were, and when the last one was
var had := [0, 0]                 ## how many sweeps and bits there were before her step
var opens_at: Array[Vector2] = []
var shade: Shade


func drunk() -> void:
	shade = Shade.new()
	shade.of = self
	shade.game = game
	var m := ShaderMaterial.new()
	m.shader = preload("res://src/shadow.gdshader")
	m.set_shader_parameter("ink", colour)
	m.set_shader_parameter("light", Fx.FOAM)
	shade.material = m
	game.marks.get_parent().add_child(shade)
	game.marks.get_parent().move_child(shade, game.marks.get_index())


func over() -> void:
	shade.queue_free()


func dropped() -> void:
	seen.clear()
	shows.clear()
	slashes.clear()
	todo.clear()
	bitten = [0, 0.0, 0]
	if shade:
		shade.shows(null, 0.0)


## Is she in the middle of a cut with her sword?
func _cuts() -> bool:
	return hero.state in CUTS and hero.arm == hero.sword


# ------------------------------------------------------------------ what she does
func before() -> void:
	had = [game.fx.sweeps.size(), game.fx.bits.size()]
	opens_at.clear()


func swings(_n: String) -> void:
	rounds += 1


func opened(m: Mob, _power: float, _by: Arm) -> void:
	opens_at.append(m.middle())              # the lines of light on him are not hers


func tick() -> void:
	if not _cuts():
		return
	for i in range(had[1], game.fx.bits.size()):
		var b: Fx.Bit = game.fx.bits[i]
		if b.kind in ["slash", "flash"] and not opens_at.any(func(q: Vector2) -> bool: return q.distance_to((b.pts[0] + b.pts[1]) * 0.5) < 0.3):
			slashes.append([game.beat, b.t, b])
	if hero.state == Hero.S.CUT and hero.st == 5:
		var way := Rect2(minf(hero.cut_from, hero.cut_to), hero.pos.y - 1.9 + minf(hero.cut_down, 0.0), absf(hero.cut_to - hero.cut_from), 1.9 + absf(hero.cut_down))
		_again(way.grow_side(SIDE_RIGHT if hero.dir > 0.0 else SIDE_LEFT, 0.3), Hero.CUT_POWER, 0.0, "cut")


func blow(area: Rect2, power: float, angle: float, _big: bool, _crit: bool, _met: int) -> void:
	_again(area, power, angle, hero.swing)


func slammed(area: Rect2, power: float, _crit: bool, _met: int) -> void:
	_again(area, power, 86.0, "slam")


func bites(area: Rect2, power: float, _met: int) -> void:
	if power > 30.0:                                             # she tears it out: that is a blow
		_again(area, power, -62.0, hero.swing)
		return
	if game.beat - int(bitten[2]) > RESTS:
		bitten = [0, 0.0, 0]
	bitten = [bitten[0] + 1, bitten[1] + power, game.beat]
	if bitten[0] == BITES:
		_again(area, bitten[1], -20.0, hero.swing)
		bitten = [0, 0.0, game.beat]


## One more blow for her shadow.
func _again(area: Rect2, power: float, angle: float, n: String) -> void:
	var now: int = game.beat
	todo.append({at = now, area = area, power = power * SHARE, angle = angle, swing = n, dir = hero.dir, by = hero.sword, done = {}})
	var from := now
	var joins: bool = not shows.is_empty() and now - BEFORE <= shows[-1].y + JOINS
	while seen.has(from - 1) and (from > now - BEFORE and (seen[from - 1] as Now).round_ == rounds or joins and from > shows[-1].y + 1):
		from -= 1
	if joins and from <= shows[-1].y + 1:
		shows[-1].y = now + AFTER
	else:
		shows.append(Vector2i(maxi(from, now - BEFORE), now + AFTER))


# ------------------------------------------------------------------ and what her shadow does
func world() -> void:
	var now: int = game.beat
	if _cuts():
		seen[now] = _looks()
	elif seen.is_empty():
		return
	var then := now - LATER
	var last := then if shows.is_empty() else _last(then)
	for t: int in seen.keys():
		if t < last:
			seen.erase(t)
	slashes = slashes.filter(func(q: Array) -> bool: return then - q[0] < 24)
	for q: Dictionary in todo:
		if then >= q.at and then < q.at + LASTS:
			_strike(q, then)
	todo = todo.filter(func(q: Dictionary) -> bool: return then < q.at + LASTS - 1)
	while not shows.is_empty() and then > shows[0].y:
		shows.pop_front()
	_show(then)


## The last tick before this one that she can be seen in.
func _last(t: int) -> int:
	while not seen.has(t) and t > shows[0].x:
		t -= 1
	return t


func _show(then: int) -> void:
	if shows.is_empty() or then < shows[0].x:
		shade.shows(null, 0.0)
		return
	var t := _last(then)
	if not seen.has(t):
		shows.pop_front()
		shade.shows(null, 0.0)
		return
	if t < then:                                                 # she has broken it off there: her shadow stops too, and goes
		shows[0].y = mini(shows[0].y, t + COMES.size())
	var edge := mini(then - shows[0].x, shows[0].y - then)
	shade.shows(seen[t], MOST * (COMES[edge] if edge < COMES.size() and edge >= 0 else 1.0), then)


func _strike(q: Dictionary, then: int) -> void:
	var here: Now = seen.get(q.at)
	var on: Now = seen.get(then, here)
	if here == null:
		return
	var area: Rect2 = q.area
	area.position += on.at - here.at
	if then == q.at:
		Sfx.play("shadow", -13.0, randf_range(0.94, 1.06))
	var was := [hero.bump, game.frozen, game.kick_v, game.fx.lit]
	game.fx.lit = {fill = Fx.FOAM, tone = colour}
	game.drinks.stands = on.at
	if q.by.name == "long":
		q.by.again = [q.swing, q.dir]
	var n: int = game.drinks.strike(area, q.power, q.dir if q.swing != "slam" else 0.0, 0.0, q.done, q.angle, false, q.by)
	if q.by.name == "long":
		q.by.again = []
	game.drinks.stands = Vector2.INF
	hero.bump = was[0]                                           # a shield throws nobody back who is not there
	game.frozen = was[1]
	game.kick_v = was[2]
	game.fx.lit = was[3]
	if n > 0:
		game.drinks.did(id)


func _looks() -> Now:
	var s := hero.sprite
	var n := Now.new()
	n.at = hero.pos
	n.round_ = rounds
	n.frame = s.frame()
	n.turn = s.turn
	var high := s.squash.y * (1.0 + s._drawn.y)
	n.form = Transform2D(s.tilt, Vector2.ZERO) * Transform2D(Vector2(-s.squash.x if s.flip else s.squash.x, 0.0), Vector2(-s._drawn.x * high, high), Vector2.ZERO)
	for w: Fx.Sweep in game.fx.sweeps:
		if w.owner == hero:
			n.sweeps.append([w, hero.pos, s.time, s.index, w.over, w.seen, w.spots.size()])
	for t: Sash.Tail in hero.sash.tails:
		n.cloth.append(t.p.duplicate())
	if hero.arm.name == "whip":
		var c: Chain = hero.arm.chain_
		n.chain = [c.p.duplicate(), c.deep.duplicate(), c.path.duplicate(), c.clock, c.light_side, c.gap]
	return n


## Her shadow in the picture.
class Shade extends Node2D:
	const C := Art.CELL
	var of: Drink
	var game: Node
	var now: Now
	var tick := 0
	var sweeps: Array[Fx.Sweep] = []
	var stands := Body.new()                 ## in place of her, for her sweeps
	var wears := InkSprite.new()
	var cloth := Sash.new()
	var chain: Chain

	func _init() -> void:
		for n: Node2D in [stands, wears]:
			n.hide()
			add_child(n)
		cloth.use_parent_material = true
		cloth.show_behind_parent = true
		add_child(cloth)

	func shows(what: Now, much: float, t := 0) -> void:
		if what == null and now == null:
			return
		now = what
		tick = t
		visible = now != null
		if now == null:
			return
		(material as ShaderMaterial).set_shader_parameter("much", much)
		cloth.position = now.at * C
		cloth.origin = now.at
		for i in mini(cloth.tails.size(), now.cloth.size()):
			cloth.tails[i].p = now.cloth[i]
		cloth.queue_redraw()
		queue_redraw()

	func _draw() -> void:
		if now == null:
			return
		var fx: Fx = game.fx
		sweeps.clear()
		for q: Array in now.sweeps:
			sweeps.append(_like(q))
		stands.position = now.at * C
		_chain(-1.0)
		for w in sweeps:
			if w.blade.ring:
				fx._sweep(self, w, -1.0)
		var f := now.frame
		if f.tex == null:
			Art.brings(f)
		draw_set_transform_matrix(Transform2D(0.0, now.at * C) * now.form)
		draw_texture_rect_region(f.tex, f.dst, f.src)
		if not f.runs.is_empty():
			var over: Array = f.runs[now.turn % f.runs.size()]
			draw_texture_rect_region(over[0], over[2], over[1])
		draw_set_transform(Vector2.ZERO)
		_chain(1.0)
		for w in sweeps:
			fx._sweep(self, w, 1.0 if w.blade.ring else 0.0)
		for q: Array in of.slashes:
			var was: Fx.Bit = q[2]
			var b := Fx.Bit.new()
			b.t = q[1] + tick - int(q[0])
			b.life = was.life
			if b.t < 0 or b.t >= b.life or tick < int(q[0]):
				continue
			b.pts = was.pts
			b.rot = was.rot
			b.size = was.size
			b.col = Fx.FOAM
			b.tone = TONE
			if was.kind == "flash":
				fx._flash(b, self)
			else:
				fx._slash(b, self)

	## A sweep of hers as it was then.
	func _like(q: Array) -> Fx.Sweep:
		var was: Fx.Sweep = q[0]
		var w := Fx.Sweep.new()
		w.owner = stands
		w.sprite = wears
		wears.time = q[2]
		wears.index = q[3]
		w.clip = was.clip
		w.blade = was.blade
		w.dir = was.dir
		w.from = was.from
		w.to = was.to
		w.reach = was.reach
		w.thick = was.thick
		w.lag = was.lag
		w.ground = was.ground
		w.teeth = was.teeth
		w.tone = TONE
		w.over = q[4]
		w.seen = q[5]
		w.spots = was.spots.slice(0, q[6])
		return w

	func _chain(side: float) -> void:
		if now.chain.is_empty():
			return
		if chain == null:
			chain = Chain.new()
			for n: Node2D in [chain.far, chain.near]:
				n.hide()
				add_child(n)
		chain.p = now.chain[0]
		chain.deep = now.chain[1]
		chain.path = now.chain[2]
		chain.clock = now.chain[3]
		chain.light_side = now.chain[4]
		chain.gap = now.chain[5]
		chain._draw(self, side)
