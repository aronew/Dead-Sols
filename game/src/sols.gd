class_name Sols
extends Node
## The sols of a district (Road): how many each kind of enemy loses, how they come to her, and what she has of them (Purse, the same as for gold). Beside them the plans: whoever
## carries one, how it gets to her, and to Momo. docs/sols.md has the rules.
##
## A sol is a tiny eclipsed sun. Gold bursts out of him, hops and lies about. Sols are light: they rise out of him, hang in the air over him for a breath and then come to her by
## themselves, one after the other, from wherever she has left them. They are hers from the moment they leave him: no wall, no door, no lift, no teleporter and no train comes between.
## What she has not spent is gone when she falls: it rises out of her, all of it at once, and goes out.
##
## A plan is a roll of paper. It lies in the open on the road of the first district, or somebody strong has it in his belt and loses it when he falls. She only carries it: it is hers for good when it is
## with Momo, and it flies there by itself as soon as she comes near her in the train (Boiler).

## So many each of them loses. As with gold only those whom the map has placed have any (Main._next_due). Small ones 1, middle ones 2, the strong ones and the four elites 3.
const WORTH := {"drone": 1, "tech": 1, "archer": 2, "wire": 2, "riot": 2, "press": 2, "cantor": 1, "after": 2, "runner": 2, "marshal": 3, "orb": 1,
	"duelist": 2, "bailiff": 3, "clerk": 3, "spare": 1, "thug": 2, "ronin": 3, "rack": 3, "widow": 2, "ferryman": 2, "porter": 3, "keeper": 3}

const FURTHER := 2                    ## and this many times as many, once she has ridden on from the first district: they are stronger there, and she has more to lose

const C := Art.CELL
const TILE := 72.0                    ## art/sols.py draws them on tiles this large, twice as large as they are seen,
const FLICKERS := 4                   ## and in so many drawings its halo glows a little more and a little less,
const BEAT := 7                       ## so many ticks each
const MOST := 90                      ## in the air at once. After that a new one is worth more, and they are fewer
const RISES := 26                     ## ticks it needs to where it hangs,
const HANGS := 20                     ## there it stays for so many,
const APART := 5                      ## and each of the others for so many more
const OVER := 1.05                    ## so high over his head it hangs, in cells,
const PLACES := [Vector2(0, 0), Vector2(0.62, -0.52), Vector2(-0.58, -0.74)]      ## and the others beside it. Never two of them at the same height: they would look at her
const TOP := 0.90                     ## cells a tick at most on its way to her
const HEART := Vector2(0, -1.0)       ## where it goes to, from her feet
const GOES_OUT := [70, 130]           ## what she loses goes out after so many ticks, one sooner and one later
const MOST_LOST := 44                 ## and so many of them are seen at most
const OWN := 0.8                      ## so much of its own colour it keeps at any hour: it is light

const LIES := Vector2(65.5, 11)       ## the plan on the road: in the hall behind the stairs of the station, on the only way out of it
const TAKES := 1.5                    ## so close to it she has it
const ROLL := 0.92                    ## how long a roll is drawn when it lies there, compared to its picture
const LARGE := 1.5                    ## The one on the road is so much larger, and
const FLOATS := 0.95                  ## floats so high over the floor, like a weapon over its case: nobody runs past it for a pigeon
const WAITS := 52                     ## so long it lies at the feet of him who had it before it comes to her
const BELT := {"rack": Vector3(-0.30, -0.06, -0.52), "marshal": Vector3(-0.34, -0.04, -0.48), "clerk": Vector3(-0.30, -0.22, -0.50)}      ## where he has it: from his hips, how far behind him and how high, and how it is turned
const MOST_HELD := 99999              ## nobody has ever had more
const SAYS := 210                     ## for so many ticks the picture says what kind of plan she has found

class Sol:
	var worth := 1
	var pos := Vector2.ZERO
	var last := Vector2.ZERO
	var from := Vector2.ZERO          ## there it came out,
	var to := Vector2.ZERO            ## and here it hangs
	var vel := Vector2.ZERO
	var t := 0                        ## ticks since it came out. Below 0: not yet
	var stays := 0                    ## and so long it hangs there
	var off := 0                      ## ticks since it set off to her
	var beat := 0
	var behind := false               ## somebody is there, or a warning: it keeps behind them
	var out := -1                     ## it is lost, and goes out after so many ticks

class Roll:
	var what := ""                    ## the weapon that can be built after it
	var pos := Vector2.ZERO
	var last := Vector2.ZERO
	var vel := Vector2.ZERO
	var turn := 0.0
	var t := 0
	var ground := INF
	var road := false                 ## it lies on the road and waits for her
	var comes := -1                   ## ticks since it set off to her

var game: Node
var purse := Purse.new()              ## the number beside her gold
var plans: Array[String] = []         ## the plans she carries, the first one first
var ever := false                     ## she has had some before
var air: Array[Sol] = []
var rolls: Array[Roll] = []
var spilt := false                    ## she has fallen
var back := Node2D.new()              ## those on their way to her: behind everybody
var front := Node2D.new()             ## and those that rise and hang: in front of his blood
var sheet: Texture2D
var paper: Texture2D
var mark: Texture2D
var rng := RandomNumberGenerator.new()
var clock := 0
var note := 0                         ## how many have come in a row,
var rest := 0                         ## and how many ticks ago the last one was
var came := []                        ## where one has just reached her: [spot, ticks ago]
var voices: Array[AudioStreamPlayer] = []
var voice := 0
var streams := {}
var said := ""                        ## the plan she has just found,
var said_t := 0
var pops := 0.0                       ## and its sign beside her numbers jumps
var _alpha := 1.0
var _box := Rect2()


## Once, when the sheet of the characters has everything else on it.
func open(game_: Node) -> void:
	game = game_
	rng.seed = 33
	sheet = Art.picture("res://art/sols/sol.png")
	paper = Art.picture("res://art/sols/roll.png")
	mark = Art.picture("res://art/sols/roll_mark.png")
	purse.picture = Art.picture("res://art/sols/mark.png")
	for n: Node2D in [back, front]:
		n.material = Pen.FLAT
		n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		game.world.add_child(n)
	game.world.move_child(back, game.marks.get_index())
	game.world.move_child(front, game.gore.get_index() + 1)
	back.draw.connect(_draw_back)
	front.draw.connect(_draw_front)
	for n: String in ["sol", "sols", "sols_gone", "paper"]:
		streams[n] = Art.sound("res://sound/%s.wav" % n)
	for i in 5:
		var p := AudioStreamPlayer.new()
		p.bus = "Game"
		add_child(p)
		voices.append(p)


## A new run, or another district. on: she has come by train and keeps what she has.
func begin(on: bool, first := 0) -> void:
	if on:
		settle()
		game.note("%s with %d sols and %d gold" % ["is on the train" if game.run.riding else "gets off", purse.has, game.road.gold.purse.has])
	else:
		purse.empty(first)
		plans.clear()
	spilt = false
	air.clear()
	rolls.clear()
	came.clear()
	note = 0
	said = ""
	_lays()


# ------------------------------------------------------------------ what is kept of it (Keep)
## What is on its way to her is hers already, sols and plans.
func keeps() -> Dictionary:
	var sum := purse.has
	for s in air:
		sum += s.worth if s.out < 0 else 0
	return {"sols": sum, "plans": Array(plans) + rolls.filter(func(r: Roll) -> bool: return not r.road or r.comes >= 0).map(func(r: Roll) -> String: return r.what)}


func takes(d: Dictionary) -> void:
	purse.empty(clampi(int(d.sols), 0, MOST_HELD))
	ever = ever or purse.has > 0
	plans.clear()
	for n: String in d.plans:
		if n in Shop.PLANS and misses(n):
			plans.append(n)
	rolls = rolls.filter(func(r: Roll) -> bool: return misses(r.what))


# ------------------------------------------------------------------ the plans
## Has nobody found this one yet, neither for Momo nor in this run?
func misses(what: String) -> bool:
	return Shop.on and not Shop.plans().has(what) and not Shop.bought(what) and not plans.has(what)


## The plan somebody of this kind carries. "": none.
func borne_by(kind: String) -> String:
	var what: String = Shop.BEARERS.get(kind, "")
	return what if what and misses(what) and not rolls.any(func(r: Roll) -> bool: return r.what == what) else ""


## The first one lies on the road of the first district, whenever a run begins there, until she has brought it.
func _lays() -> void:
	if not misses(Shop.PLANS[0]) or game.run.riding or game.run.legs > 0 or game.level.rooms.is_empty() or game.level.rooms[0].name.trim_suffix("~") != Run.FIRST:
		return
	var r := Roll.new()
	r.what = Shop.PLANS[0]
	r.road = true
	r.pos = game.level.rooms[0].out(LIES.x, LIES.y)
	r.last = r.pos
	r.ground = r.pos.y
	r.turn = -0.14
	rolls.append(r)


## He who had it has fallen.
func _drops(what: String, at: Vector2) -> void:
	var r := Roll.new()
	r.what = what
	r.pos = at
	r.last = at
	var way := signf(game.hero.pos.x - at.x)
	r.vel = Vector2(0.035 * way, -0.20)
	rolls.append(r)
	_sound("paper", -9.0, 0.92)


## How high the one on the road is just now.
func _floats() -> float:
	return FLOATS + 0.055 * sin(clock * 0.055)


func _finds(r: Roll) -> void:
	plans.append(r.what)
	pops = 1.0
	said = r.what
	said_t = 0
	_sound("paper", -7.0, 1.06)
	game.note("finds the plan of the %s" % Arm.known(r.what).title)


func _rolls() -> void:
	var her: Vector2 = game.hero.pos + HEART
	for r in rolls:
		r.last = r.pos
		r.t += 1
		if r.comes >= 0:
			r.comes += 1
			var way := her - r.pos
			var fast := minf(0.05 + 0.0016 * r.comes * r.comes, TOP)
			r.vel = r.vel.lerp(way.normalized() * fast, 0.24)
			r.pos += r.vel
			r.turn += 0.16 * signf(r.vel.x if r.vel.x else 1.0)
			if way.length() < fast + 0.3 or way.length() > 16.0:
				_finds(r)
				r.t = -1
			continue
		if r.road:
			if absf(r.pos.x - game.hero.pos.x) < TAKES and absf(r.pos.y - game.hero.pos.y) < 1.8 and not spilt and game.hero.state != Hero.S.DEAD:
				r.comes = 0
				r.vel = Vector2(0, -0.12)
				r.pos.y -= _floats()
				r.last = r.pos
			continue
		if r.pos.y < r.ground:                                      # it falls out of him, and lies there for a moment
			r.vel.y += 0.0135
			r.vel.x *= 0.985
			if r.t < 3 or not game.road.gold._shut(floori(r.pos.x + r.vel.x), floori(r.pos.y - 0.3)):
				r.pos.x += r.vel.x
			r.ground = game.level.floor_below(r.pos.x, r.last.y - 0.05)
			r.pos.y = minf(r.pos.y + r.vel.y, r.ground)
			r.turn += 0.05 * signf(r.vel.x)
			if r.pos.y >= r.ground:
				r.turn = 0.06
				r.vel = Vector2.ZERO
				_sound("paper", -15.0, 1.3)
		if r.t > WAITS and not spilt:
			r.comes = 0
			r.vel = Vector2(0, -0.12)
	rolls = rolls.filter(func(r: Roll) -> bool: return r.t >= 0)


# ------------------------------------------------------------------ out of somebody
## He has fallen: what he had rises out of him. at: his middle. top: the row over his head.
func rise(m: Mob) -> void:
	if m.plan and misses(m.plan):
		_drops(m.plan, m.middle())
	if m.sols <= 0 or spilt:
		return
	var at := m.middle()
	var over := m.pos.y - m.tall - OVER
	while over < at.y - 0.4 and game.road.gold._shut(floori(at.x), floori(over - 0.2)):      # under a low ceiling it hangs lower
		over += 0.25
	var many := mini(m.sols, maxi(MOST - air.size(), 1))
	for i in many:
		var s := Sol.new()
		s.worth = m.sols / many + int(i < m.sols % many)
		s.from = at + Vector2((i - (many - 1) * 0.5) * 0.20, 0.0)
		s.to = Vector2(at.x, over) + PLACES[i % PLACES.size()] - Vector2(0, 0.9 * (i / PLACES.size()))
		s.pos = s.from
		s.last = s.from
		s.t = -i * 3
		s.stays = HANGS + i * APART
		s.beat = rng.randi_range(0, 60)
		air.append(s)


## She falls, or wants to begin again: everything she has rises out of her and goes out.
func spill(at: Vector2) -> void:
	if spilt:
		return
	settle()
	spilt = true
	rolls = rolls.filter(func(r: Roll) -> bool: return r.road)
	var many := mini(purse.has, MOST_LOST)
	purse.has = 0
	purse.left = 0
	plans.clear()                                                # the plans wait where she found them
	if many == 0:
		return
	game.note("loses her sols")
	_sound("sols_gone", -7.0, 1.0)
	for i in many:
		var s := Sol.new()
		var side := ((i * 7 % many) + rng.randf()) / many * 2.0 - 1.0
		s.pos = at + Vector2(side * 0.35, rng.randf_range(-0.5, 0.4))
		s.last = s.pos
		s.vel = Vector2(side * 0.105, -rng.randf_range(0.07, 0.19) * (1.0 - 0.35 * absf(side)))
		s.t = -int(i * 0.25)
		s.out = rng.randi_range(GOES_OUT[0], GOES_OUT[1])
		s.beat = rng.randi_range(0, 60)
		air.append(s)


## So many leave her for this spot in the picture: it only counts, what one sees of it is drawn with the jars (Jars).
func pays(n: int) -> bool:
	return purse.pays(n)


# ------------------------------------------------------------------ every tick of the world
func tick() -> void:
	clock += 1
	rest += 1
	if rest > 40:
		note = 0
	var hero: Hero = game.hero
	purse.tick(game.road.boiler.asks_for_sols(), 2.5 if spilt and (hero.state != Hero.S.DEAD or game.ending <= game.SHUT) else 1.0)
	ever = ever or purse.has > 0
	purse.up = maxf(purse.up, 0.0)
	pops = maxf(pops - 0.05, 0.0)
	if said:
		said_t += 1
		if said_t > SAYS:
			said = ""
	if game.train.rides() or game.road.ports.busy():              # she is carried off, and so are they
		settle()
	var her := hero.pos + HEART
	var over := false
	for s in air:
		s.last = s.pos
		s.t += 1
		if s.t <= 0:
			continue
		if s.out >= 0:
			s.vel = Vector2(s.vel.x * 0.968 + 0.0011 * sin((clock + s.beat) * 0.11), s.vel.y * 0.975 - 0.0006)
			s.pos += s.vel
			over = over or s.t > s.out
		elif s.t <= RISES:
			var u := s.t / float(RISES)
			var e := 1.0 - pow(1.0 - u, 2.4)
			s.pos = Vector2(lerpf(s.from.x, s.to.x, smoothstep(0.0, 1.0, u)), lerpf(s.from.y, s.to.y, e))
		elif s.t <= RISES + s.stays:
			s.pos = s.to + Vector2(0, 0.045 * sin((s.t - RISES) * 0.16))
		else:
			over = _comes(s, her) or over
	if over:
		air = air.filter(func(s: Sol) -> bool: return s.off >= 0 and (s.out < 0 or s.t <= s.out))
	if not air.is_empty() and not spilt:
		var keep: Array[Rect2] = game.road.gold.minds()
		for s in air:
			s.behind = s.off > 0 or keep.any(func(r: Rect2) -> bool: return r.has_point(s.pos))
	for q: Array in came:
		q[1] += 1
	came = came.filter(func(q: Array) -> bool: return q[1] < 9)
	if not rolls.is_empty():
		_rolls()


## It leans back a little, and then it is faster with every tick. Returns whether it is there.
func _comes(s: Sol, her: Vector2) -> bool:
	s.off += 1
	var way := her - s.pos
	var far := way.length()
	var fast := minf(-0.02 + 0.0017 * s.off * s.off, TOP)
	if fast < 0.0:
		s.pos += -way / maxf(far, 0.001) * -fast + Vector2(0, -0.012)
		return false
	s.vel = s.vel.lerp(way / maxf(far, 0.001) * fast, minf(0.14 + 0.03 * s.off, 1.0))
	s.pos += s.vel
	if far > fast + 0.25 and far < 40.0 and s.off < 200:
		return false
	s.off = -1
	purse.gets(s.worth)
	came.append([s.pos, 0])
	_plays()
	return true


## All that is on its way to her is there, and what somebody has just lost.
func settle() -> void:
	var sum := 0
	for s in air:
		sum += s.worth if s.out < 0 else 0
	air = air.filter(func(s: Sol) -> bool: return s.out >= 0)
	if sum > 0:
		purse.gets(sum)
	for r: Roll in rolls.duplicate():
		if not r.road or r.comes >= 0:
			_finds(r)
			rolls.erase(r)


# ------------------------------------------------------------------ what one hears
const NOTES := [0, 2, 5, 7, 10]       ## the same notes as gold, but these swell and hang in the air where gold clicks

## One after the other they climb. The last one of many has a chord of its own.
func _plays() -> void:
	var more := air.any(func(s: Sol) -> bool: return s.out < 0 and s.off >= 0)
	if not more and note >= 3:
		_sound("sols", -10.0, 1.0)
	elif rest > 2 or note == 0:
		var step := mini(note, 9)
		_sound("sol", -13.0, pow(2.0, floori(step / 5.0) + NOTES[step % 5] / 12.0))
	note += 1
	rest = 0


func _sound(n: String, db: float, pitch: float) -> void:
	var p := voices[voice]
	voice = (voice + 1) % voices.size()
	p.stream = streams[n]
	p.volume_db = db
	p.pitch_scale = pitch
	p.play()


# ------------------------------------------------------------------ drawing
## seen: what the picture shows, in cells.
func show_at(alpha: float, seen: Rect2, tint: Color) -> void:
	_alpha = alpha
	_box = seen.grow(0.6)
	for n: Node2D in [back, front]:
		n.modulate = tint.lerp(Color.WHITE, OWN)
		n.queue_redraw()
	for m: Mob in game.mobs:
		if m.plan:
			_in_his_belt(m)


## The roll in the belt of whoever carries one, in front of him. Once it is out of there, or she has it from somewhere else, there is none.
func _in_his_belt(m: Mob) -> void:
	var on := m.get_node_or_null("plan") as Sprite2D
	if not misses(m.plan):
		m.plan = ""
		if on:
			on.queue_free()
		return
	if on == null:
		on = Sprite2D.new()
		on.name = "plan"
		on.texture = paper
		on.material = Pen.FLAT
		on.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		on.scale = Vector2.ONE * 0.5
		m.add_child(on)
	var q: Vector3 = BELT.get(m.kind, Vector3.ZERO)
	var way := -1.0 if m.sprite.flip else 1.0
	on.position = m.sprite.position + (m.sprite.anchor("hips") + Vector2(q.x * way, q.y)) * C
	on.rotation = q.z * way
	on.visible = m.sprite.visible


func _draw_back() -> void:
	for q: Array in came:                                         # where one came in: a thin breath of light
		var u := float(q[1]) / 9.0
		back.draw_arc(q[0] * C, 9.0 + 13.0 * u, 0.0, TAU, 28, Color(1.0, 0.985, 0.94, 0.85 * (1.0 - u)), 2.2 * (1.0 - 0.6 * u), true)
	for s in air:
		if s.behind:
			_sol(back, s)
	back.draw_set_transform(Vector2.ZERO)


func _draw_front() -> void:
	for r in rolls:
		_roll(r)
	for s in air:
		if not s.behind:
			_sol(front, s)
	front.draw_set_transform(Vector2.ZERO)


func _sol(on: Node2D, s: Sol) -> void:
	if s.t <= 0:
		return
	var at := s.last.lerp(s.pos, _alpha)
	if not _box.has_point(at):
		return
	var k := 1.0
	if s.out >= 0:                                                # it goes out: smaller, and the light first
		k = smoothstep(0.0, 26.0, s.out - s.t) * smoothstep(0.0, 6.0, s.t)
	elif s.t < 12:
		k = lerpf(0.45, 1.0, s.t / 12.0)
	var fast := s.vel.length()
	if s.off > 0 and fast > 0.12:                                 # a short tail of light
		var tail := at - s.vel * minf(3.2, 0.9 / fast)
		on.draw_set_transform(Vector2.ZERO)
		on.draw_line(tail * C, at * C, Color(1.0, 0.97, 0.90, 0.40), 5.0, true)
		on.draw_line(at.lerp(tail, 0.55) * C, at * C, Color(1.0, 0.99, 0.95, 0.75), 7.0, true)
	on.draw_set_transform(at * C, 0.0, Vector2(k, k))
	var i := (clock + s.beat) / BEAT % FLICKERS
	on.draw_texture_rect_region(sheet, Rect2(-TILE * 0.25, -TILE * 0.25, TILE * 0.5, TILE * 0.5), Rect2(i * TILE, 0, TILE, TILE))


func _roll(r: Roll) -> void:
	var at := r.last.lerp(r.pos, _alpha)
	if not _box.has_point(at):
		return
	var size := paper.get_size() * 0.5 * ROLL * (lerpf(LARGE, 1.0, clampf(r.comes / 16.0, 0.0, 1.0)) if r.road else 1.0)
	var up := -_floats() * C if r.road and r.comes < 0 else -8.0
	if r.pos.y >= r.ground and r.comes < 0:                       # its shadow, and the light that runs over it now and then
		front.draw_set_transform(at * C + Vector2(0, 1.0), 0.0, Vector2(1.0, 0.16))
		front.draw_circle(Vector2.ZERO, size.x * 0.46, Color(0.055, 0.105, 0.095, 0.6), true, -1.0, true)
	front.draw_set_transform(at * C + Vector2(0, up), r.turn, Vector2.ONE)
	front.draw_texture_rect(paper, Rect2(-size * 0.5, size), false)


# ------------------------------------------------------------------ beside her numbers
## A small roll of paper for every plan she carries. at: the left end of it, in the middle of its height.
func signs(on: Hud, at: Vector2) -> void:
	var k := 1.2 if Pad.holding == "touch" else 1.0
	for i in plans.size():
		var last := i == plans.size() - 1
		var by := (1.0 + 0.35 * sin(pops * PI)) if last else 1.0
		on.draw_set_transform(at + Vector2((24.0 + 40.0 * i) * k, 0), 0.0, Vector2.ONE * by)
		on.draw_texture_rect(mark, Rect2(-Vector2(27, 27) * k, Vector2(54, 54) * k), false)
	on.draw_set_transform(Vector2.ZERO)


## What she has just found, and what for: where the name of a weapon stands that she has just taken.
func tells(on: Hud) -> void:
	if said == "" or game.road.plan.grown > 0.0:
		return
	var t := float(said_t)
	var e := smoothstep(0.0, 12.0, t) * smoothstep(0.0, 24.0, SAYS - t)
	var name_ := "PLAN: %s" % Arm.known(said).title
	var more := "Momo can build it. She is on the train."
	on.said_left = minf(on.said_left, 0.0)
	var wide := maxf(on._wide(Art.title_font, name_, 66), on._wide(Art.ui_bold, more, 31)) + 164.0
	var x := on.size.x * 0.5 - wide * 0.5
	var y := 874.0 - (72.0 if on.intro > 0.0 else 0.0)
	on.plate(Rect2(x, y, wide, 122.0), 0.8 * e)
	on.draw_texture_rect(mark, Rect2(x + 14.0, y + 13.0, 96, 96), false, Color(1, 1, 1, e))
	on._text(Art.title_font, Vector2(x + wide * 0.5 + 48.0, y + 64.0), name_, 66, Color(Art.CREAM, e), true, 0)
	on._text(Art.ui_bold, Vector2(x + wide * 0.5 + 48.0, y + 102.0), more, 31, Color(Art.CREAM, e), true, 0)
