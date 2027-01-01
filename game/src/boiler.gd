class_name Boiler
extends Node2D
## What Momo does for her on the train (People, docs/sols.md): she feeds sols to her engine, and it builds things that stay. She stops in front of her and uses the key, and up to five
## jars stand over them (Jars), one for each thing (Shop). The key once more, and what the marked one still needs runs into it, or all she has. Paid is paid, also in parts, in the
## tick in which the key goes down. When a jar is full its thing is hers for good: the picture says what it is, the jars make room, and what was in it draws together into one
## larger sol that flies into Momo's iron hand. She looks at it, throws it into the fire, and the small sun of the engine swells once, softly. Nobody has to wait for any of that.
##
## A plan flies to Momo by itself as soon as she comes near her, also when she only runs past.
##
## The keys do here what they do at Kuri's and at Nagi's: only the one that uses things opens and pays. Strike, jump and shoot do nothing, a dodge or a step away goes on. Nobody
## is asked anything who only runs past.

const STANDS := 3.7                   ## so far in front of her she stands: the mouth of the fire is between them. She is not sent there
const ROOM := Vector2(1.5, 1.3)       ## if she is no more than this closer to her or further away: then she stays where she is and only turns to her
const REACH := Vector2(1.2, 5.6)      ## so far past Momo and before her the key counts
const STOOD := 7                      ## once she has stood there for so many ticks the words come: whoever runs past is not asked anything
const NAMED := 48                     ## the first time in a run Momo's name stands there for so long before them
const SOON := 14                      ## the key pressed so many ticks too early still counts, if she has let go of every direction
const EARLY := 22                     ## so soon after the jars have come neither the key nor a finger counts: pressed twice by mistake it pays nothing
const LEANS := 20                     ## so many ticks she has to push towards where nothing is left to choose, and she goes on that way
const WALKS := 45                     ## and so many if that push has just marked another jar
const TAPS := 9                       ## a shorter push only chooses. If it is longer and points away from Momo, she stops on her way to her

const RUNS_IN := 34                   ## ticks until all of it is in the jar,
const MAKES := 46                     ## then the jars make room,
const OVER := 92                      ## and so long after a jar was full the key opens them again at the earliest
const PICTURE := 210                  ## for so many ticks the picture says what she has got
const TOLD := Vector2(100.0, 2.6)     ## Momo's words stand there for so many ticks, and so many more for every letter

const SEES := 11.0                    ## when she comes with a plan Momo waits for it from here on,
const GIVES := 7.5                    ## and here it flies to her
const CATCHES := 19                   ## on this tick of her move "take" it is in her hand,
const FLIES := 30                     ## and so long it needs at least until then
const LOOKS := 60                     ## on this one she has seen what it is, and throws it into the fire
const THROWS := 40                    ## on this tick of her move "feed" it leaves her hand,
const FALLS := 16                     ## and so many later it is in the fire
const MOUTH := Vector2(70.45, 1.36)   ## there: the column, and how high over the floor
const SUN := Vector2(65.4, 1.94)      ## the small sun of the engine stands here,
const SWELLS := 0.11                  ## and it swells by so much of its size,
const LONG := 150                     ## in so many ticks, there and back
const LAUGHS := 114                   ## with a plan in her hand she laughs. From here on it goes over into the end of her greeting,
const MEETS := 44                     ## which looks the same there
const TUCKS := 14                     ## and on this tick of the move after that it is behind her apron

enum {COMES, HELD, FLIES_IN}

## What flies to her: all that was in a jar, or a plan.
class Thing:
	var what := ""
	var roll := false
	var pos := Vector2.ZERO           ## cells
	var last := Vector2.ZERO
	var size := 1.0
	var turn := 0.0
	var t := 0
	var how := COMES
	var from := Vector2.ZERO

var game: Node
var foot := Vector2.INF               ## where Momo stands. INF: she is not here
var at_hand := false                  ## she stands in front of her, and there is something to pay for
var stood := 0
var asked := 0                        ## for so many ticks more the key still counts that she pressed a little too early
var shown := 0.0                      ## how far the words are there,
var words := Rect2()                  ## and where they stand on the screen
var open := false                     ## the jars are there
var open_t := 0                       ## for so many ticks
var jars: Jars
var them: Array[String] = []          ## what they stand for, from the left to the right (Shop.row)
var marked := 0
var before := false                   ## a direction has been held since before they came: as long as it is, the key does not count
var stick := 0.0                      ## which way the stick was a moment ago: one push is one step,
var push := 0                         ## and for how many ticks it has been held since,
var steps := true                     ## and whether that push has marked something
var no := 0.0                         ## it shakes its head: she has nothing, or there is no plan yet
var won := ""                         ## what is hers since a moment ago,
var won_t := 0                        ## for so many ticks
var over := 0                         ## and so long the key does not open the jars again
var says := ""                        ## what Momo says,
var says_t := 0
var feeds: Array[Thing] = []          ## what is on its way to her or in her hand. The first one is what she is busy with
var sun_t := -1                       ## for so many ticks the sun has been swelling
var hand := Node2D.new()              ## what she holds: behind her fingers
var sheet: Texture2D


func open_for(game_: Node) -> void:
	game = game_
	jars = Jars.new(self)
	sheet = Art.picture("res://art/sols/mark.png")
	material = Pen.FLAT
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	hand.material = Pen.FLAT
	hand.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	game.people.add_child(hand)
	game.people.move_child(hand, 0)
	hand.draw.connect(func() -> void: _draw_things(hand, true))
	draw.connect(func() -> void: _draw_things(self, false))


## Another district, another ride, or a new run.
func begin() -> void:
	open = false
	foot = Vector2.INF
	at_hand = false
	stood = 0
	asked = 0
	shown = 0.0
	no = 0.0
	won = ""
	over = 0
	says = ""
	feeds.clear()
	sun_t = -1
	them.clear()
	jars.empty()
	if game.run.riding and Shop.on:                             # read now, while it is dark
		them = Shop.row()
		for id in them:
			jars.reads(id)


## She is gone.
func leaves() -> void:
	open = false
	won = ""


# ------------------------------------------------------------------ what there is to do
## Is there anything left that Momo could build?
func serves() -> bool:
	return Shop.on and not them.is_empty()


## Does the key ask Momo where she stands? Else it is only a greeting (People.hands).
func minds() -> bool:
	return open or serves() and beside(game.hero.pos)


func _can() -> bool:
	var hero: Hero = game.hero
	return hero.state == Hero.S.MOVE and hero.grounded and game.ending == 0 and not game.ride.leaves()


func _free() -> bool:
	return foot != Vector2.INF and serves() and beside(game.hero.pos) and _can() and not open and over == 0


## Does the key ask Momo? Only when she has come to a stand. Pressed a little before that it is not forgotten, but whoever holds a direction only runs past.
func hears(pad: Pad) -> bool:
	asked = 0 if pad.x != 0.0 else (SOON if pad.take and _free() else maxi(asked - 1, 0))
	return asked > 0 and at_hand and _free()


func beside(at: Vector2) -> bool:
	return foot != Vector2.INF and absf(at.y - foot.y) < 1.6 and at.x > foot.x - REACH.y and at.x < foot.x + REACH.x


## Her sols are asked for: then their number stands beside her gold, even if she has none.
func asks_for_sols() -> bool:
	return open or at_hand


# ------------------------------------------------------------------ the jars
## The key, or a finger, where the words stand.
func asks() -> void:
	open = true
	open_t = 0
	asked = 0
	won = ""
	stick = signf(game.pad.x)                                   # what is held down already does not count
	before = stick != 0.0
	push = 0
	steps = true
	no = 0.0
	them = Shop.row(them)
	marked = _first()
	jars.comes()
	game.hero.forget_keys()
	game.people.calls.erase("momo")
	_name_goes(12)
	Sfx.play("lamp", -13.0, 0.9)


## The first one she can fill, or else the one that has the least left to it. Never the dark one.
func _first() -> int:
	var best := 0
	for i in them.size():
		if not Shop.is_dark(them[i]) and (Shop.is_dark(them[best]) or Shop.needs(them[i]) < Shop.needs(them[best])):
			best = i
	return best


## Her name makes room, in so many ticks, and does not come back.
func _name_goes(ticks: int) -> void:
	if game.people.told.has("momo"):
		game.people.told["momo"] = maxi(game.people.told["momo"], People.TOLD - ticks)


func marks(i: int) -> void:
	if i == marked or i < 0 or i >= them.size() or won:
		return
	marked = i
	no = 0.0
	jars.jump = 1.0
	Sfx.play("clink", -18.0, 0.62 + 0.05 * i)


func shuts() -> void:
	open = false
	Sfx.play("lamp", -16.0, 0.72)


## While the jars are there her keys choose, and the rest of the world goes on. Returns which way she walks meanwhile.
func reads(pad: Pad) -> float:
	open_t += 1
	var way := signf(pad.x)
	if way == 0.0 and Input.get_axis("left", "right") * stick > 0.05:      # it has not been let go yet: one push is one step, also for a hand that trembles
		way = stick
	if way != stick:
		push = 0
		steps = false
		before = false
		var to := marked + int(way)
		if way != 0.0 and to >= 0 and to < them.size() and won == "":
			marks(to)
			steps = true
	elif way != 0.0:
		push += 1
	stick = way
	if pad.take:
		if open_t > EARLY and not before and won == "":
			pours()
		else:
			jars.nod = 1.0                                          # it is the right one, only too soon
	elif pad.dodge or pad.heal:
		shuts()
		return 0.0
	elif push > (WALKS if steps else LEANS):
		shuts()
		return stick
	elif pad.attack or pad.jump or pad.shoot:
		jars.nod = 1.0                                              # that is not the key
	return _steps_up()


## How far the jars lean towards where she pushes, -1 to 1: at the end of it she goes on that way.
func leaning() -> float:
	return stick * clampf((push - (WALKS - LEANS if steps else 0)) / float(LEANS), 0.0, 1.0) if open else 0.0


## If she stands too close or too far away she takes a few steps, and then she turns to Momo.
func _steps_up() -> float:
	var hero: Hero = game.hero
	var d := foot.x - STANDS - hero.pos.x
	var far := ROOM.y if d > 0.0 else ROOM.x
	if absf(d) > (far - 0.2 if absf(hero.vel.x) > 0.05 else far):
		return 0.0 if stick == -signf(d) and push >= TAPS else signf(d)
	return 1.0 if hero.dir < 0.0 else 0.0


## Into the marked jar goes what it still needs, or all she has.
func pours() -> void:
	var id := them[marked]
	var purse: Purse = game.road.sols.purse
	var n := 0 if Shop.is_dark(id) else mini(purse.has, Shop.needs(id))
	if n == 0:
		if no > 0.5:                                                # it is still shaking its head
			return
		no = 1.0
		if not Shop.is_dark(id):
			purse.nod = 1.0
		game.road.gold.too_little()
		return
	purse.pays(n)
	jars.pours(id, n)
	Shop.pays(id, n)                                                # paid is paid, whatever she does now
	Sfx.play("pour", -8.0, 1.0)
	game.note("pays %d sols for %s, %d are missing" % [n, id, Shop.needs(id)])
	if Shop.bought(id):
		_wins(id)


## The jar is full, and its thing is hers for good.
func _wins(id: String) -> void:
	won = id
	won_t = 0
	over = OVER + RUNS_IN
	if id.begins_with("flask"):                                     # a full one, at once
		game.hero.flasks = mini(game.hero.flasks + 1, Shop.flasks())


## Will a tap here ask Momo?
func touched(at: Vector2) -> bool:
	return at_hand and _free() and Rect2(game.on_screen(foot) + Vector2(-200, -260), Vector2(300, 270)).merge(words.grow(12.0)).has_point(at)


## A touch or a click. On another jar it marks that one, on the marked one a finger does what the key does: a click strikes elsewhere, it pays nothing. Beside them she leaves.
func tapped(at: Vector2, finger := true) -> void:
	if not open:
		asks()
		return
	var i := jars.jar_at(at)
	if i >= 0 and i != marked:
		marks(i)
	elif i >= 0 and finger:
		if open_t > EARLY and won == "":
			pours()
		else:
			jars.nod = 1.0
	elif finger and open_t > EARLY:
		shuts()


# ------------------------------------------------------------------ every tick, before she takes her step
func tick() -> void:
	var people: People = game.people
	if foot == Vector2.INF and people.drawn.has("momo"):
		for q: Array in people.them:
			if q[0] == "momo":
				foot = q[1]
	var hero: Hero = game.hero
	var here := beside(hero.pos) and _can()
	stood = stood + int(absf(hero.vel.x) < 0.09) if here else 0
	at_hand = stood >= STOOD and _free()
	var named: int = people.told.get("momo", People.TOLD)      # who she is comes first, and never both together. The key counts all the while
	if at_hand and named >= NAMED:
		_name_goes(24)
	shown = move_toward(shown, 1.0 if at_hand and named >= People.TOLD - 8 and says == "" else 0.0, 0.12)
	if open and not here:
		shuts()
	no = maxf(no - 0.034, 0.0)
	over = maxi(over - 1, 0)
	if won:
		_makes()
	if says:
		says_t += 1
		if says_t > TOLD.x + TOLD.y * says.length():
			says = ""
	_brings_plans()
	_sun()
	jars.tick()


## What happens after a jar is full.
func _makes() -> void:
	won_t += 1
	if won_t == RUNS_IN:
		Sfx.play("jar_full", -4.0, 1.0)
		jars.full = 1.0
	elif won_t == MAKES:
		var f := Thing.new()
		f.what = won
		jars.out_of = jars.middle_of(won)
		f.pos = _from_screen(jars.out_of)
		f.last = f.pos
		f.size = 1.6
		feeds.append(f)
		if open:
			open = false
		them = Shop.row(them)                                       # the next one takes its place
		for id in them:
			jars.reads(id)
	elif won_t > MAKES + PICTURE:
		won = ""


## A point of the picture, in cells of the level.
func _from_screen(p: Vector2) -> Vector2:
	return (p / (1080.0 / (game.view.y * Art.CELL)) - game.world.position) / (Art.CELL * game.world.scale)


## A plan she carries goes to Momo.
func _brings_plans() -> void:
	var sols: Sols = game.road.sols
	if foot == Vector2.INF or sols.plans.is_empty() or absf(game.hero.pos.x - foot.x) > GIVES or game.hero.state == Hero.S.DEAD:
		return
	for i in sols.plans.size():
		var f := Thing.new()
		f.what = sols.plans[i]
		f.roll = true
		f.pos = game.hero.pos + Gold.HEART
		f.last = f.pos
		f.t = -i * 14
		feeds.append(f)
		Shop.brings(f.what)
	says = "%s. Now I can build it." % Arm.known(sols.plans[-1]).title.capitalize()
	says_t = -30
	sols.plans.clear()
	them = Shop.row(them)
	for id in them:
		jars.reads(id)
	Sfx.play("paper", -9.0, 1.15)
	game.note("brings a plan to Momo")


# ------------------------------------------------------------------ what Momo does with it
## In the middle of what else she does? Then what lies in her hand could jump.
func _ready_for_it(s: InkSprite) -> bool:
	match s.clip.name:
		"idle", "offer", "back": return true
		"greet": return s.time >= 53
		"knock": return s.time < 3 or s.time >= 169
		"feed": return s.time >= 139
		"take": return s.time >= 113
	return false


## Every tick, after her drawing has gone on. Returns whether she is busy with her: then she does nothing by herself (People).
func leads(s: InkSprite) -> bool:
	var people: People = game.people
	if feeds.is_empty():
		var hero: Hero = game.hero
		if not game.road.sols.plans.is_empty() and absf(hero.pos.x - foot.x) < SEES:      # she brings her something
			people.calls.erase("momo")
			people.hurries("momo")
			return true
		if open:                                                    # her iron hand is held out as long as the jars are there
			if s.clip.name != "offer" and s.clip.name != "greet":
				if _ready_for_it(s):
					people.play("momo", ["offer"])
				else:
					people.hurries("momo")
			return s.clip.name != "greet" or not people.next.get("momo", []).is_empty()
		return s.clip.name in ["take", "feed"]
	for f in feeds:
		f.last = f.pos
		f.t += 1
	var f := feeds[0]
	var there := s.position / Art.CELL + s.anchor("hand")
	for g in feeds.slice(1):                                         # the others wait over her
		if g.t > 0:
			g.pos = g.pos.lerp(foot + Vector2(-1.5, -3.0), 0.09)
	match f.how:
		COMES:
			var takes := s.clip.name == "take" and s.time <= CATCHES
			if not takes and f.t >= FLIES - CATCHES:
				if _ready_for_it(s):
					people.play("momo", ["take"])
					people.calls.erase("momo")
					takes = true
				else:
					people.hurries("momo")
			if f.t > 0:
				if takes:
					var left := maxf(CATCHES - s.time, 1.0)
					f.pos += (there - f.pos) / left
					f.size += (1.0 - f.size) / left
				else:
					f.pos = f.pos.lerp(foot + Vector2(-1.6, -2.3), 0.10)
				f.turn += 0.14 if f.roll else 0.0
				if takes and s.time >= CATCHES:
					f.how = HELD
					f.pos = there
					Sfx.play("clamp" if not f.roll else "paper", -14.0, 1.5)
		HELD:
			f.pos = there
			f.turn = lerp_angle(f.turn, -0.5, 0.2)
			if f.roll:
				if s.clip.name == "take" and s.time >= LAUGHS:
					people.play("momo", ["greet", "back"])
					s.seek(MEETS)
				elif s.clip.name == "back" and s.time >= TUCKS or s.clip.name not in ["take", "greet", "back"]:
					feeds.pop_front()
			elif s.clip.name == "take" and s.time >= LOOKS:
				people.play("momo", ["feed"])
			elif s.clip.name == "feed" and s.time >= THROWS:
				f.how = FLIES_IN
				f.from = f.pos
				f.t = 0
				Sfx.play("swing1", -15.0, 0.8)
			elif s.clip.name not in ["take", "feed"]:                  # something has come between: into the fire with it
				f.how = FLIES_IN
				f.from = f.pos
				f.t = 0
		FLIES_IN:
			var u := minf(f.t / float(FALLS), 1.0)
			var goal := Vector2(foot.x - 73.1 + MOUTH.x, foot.y - MOUTH.y)
			f.pos = f.from.lerp(goal, u) + Vector2(0, -0.55 * sin(PI * u))
			f.size = lerpf(1.0, 0.7, u)
			if u >= 1.0:
				_in_the_fire(goal)
				feeds.pop_front()
	return true


func _in_the_fire(at: Vector2) -> void:
	Sfx.play("blaze", -5.0, 1.0)
	sun_t = 0
	for i in 12:
		var a := randf_range(-2.6, -0.5)
		var b: Fx.Bit = game.fx._bit("bead", at + Vector2(randf_range(-0.2, 0.2), 0.1), randi_range(16, 34), randf_range(0.018, 0.036), Color("fff1d2"), Vector2.from_angle(a) * randf_range(0.03, 0.10))
		b.grav = -0.0006
		b.drag = 0.95


## The small sun of the engine swells once and comes back, as slowly as one breathes. Its light stays what it was.
func _sun() -> void:
	if sun_t < 0:
		return
	sun_t += 1
	var u := clampf(sun_t / float(LONG), 0.0, 1.0)
	var k := 1.0 + SWELLS * sin(PI * pow(u, 0.62)) ** 2
	for p: Place in game.scenery.stock.values() if foot != Vector2.INF else []:
		for q in p.figures:
			if absf(q.home.x - SUN.x) < 0.1 and absf(q.home.y - SUN.y) < 0.1:
				q.scale = Vector3.ONE * float(q.says.high) * k
				q.position = q.home - Vector3(0, float(q.says.high) * (k - 1.0) * 0.5, 0)
	if sun_t >= LONG:
		sun_t = -1


# ------------------------------------------------------------------ drawn on the sheet of the characters
func show_at(part: float) -> void:
	_part = part
	queue_redraw()
	hand.queue_redraw()

var _part := 1.0


func _draw_things(on: Node2D, held: bool) -> void:
	for i in feeds.size():
		var f := feeds[i]
		if (f.how == HELD) != held or f.t <= 0 and f.how == COMES:
			continue
		var at := (f.pos if held else f.last.lerp(f.pos, _part)) * Art.CELL
		var k := f.size
		if f.roll:
			var t: Texture2D = game.road.sols.paper
			var size := t.get_size() * 0.5 * 0.92
			on.draw_set_transform(at, f.turn, Vector2.ONE * k)
			on.draw_texture_rect(t, Rect2(-size * 0.5, size), false)
		else:
			if f.how == FLIES_IN:
				on.draw_set_transform(Vector2.ZERO)
				on.draw_line((f.pos - (f.pos - f.last) * 2.4) * Art.CELL, at, Color(1.0, 0.97, 0.90, 0.5), 9.0, true)
			on.draw_set_transform(at, 0.0, Vector2.ONE * k)
			on.draw_texture_rect(sheet, Rect2(-24.0, -24.0, 48.0, 48.0), false)
	on.draw_set_transform(Vector2.ZERO)


# ------------------------------------------------------------------ and what is written, on the sheet of the picture
func tells(on: Hud) -> void:
	if foot == Vector2.INF:
		return
	if shown > 0.0:
		_offers(on, shown * (1.0 - jars.shown))
	jars.draw(on)
	if won and won_t >= MAKES:
		jars.wins(on, won, won_t - MAKES, PICTURE)
	elif says and says_t > 0 and jars.shown == 0.0:
		_speaks(on)


## How much there is already to be read over Momo: her name makes room for it.
func talks() -> float:
	return maxf(maxf(shown, jars.shown), 1.0 if won or says else 0.0)


## The key, and what it is for. On a phone as large as what is said elsewhere.
func _offers(on: Hud, e: float) -> void:
	var line := [["key", "give Momo sols"]]
	var k := 40.0 / 29.0 if Pad.holding == "touch" else 1.0
	var box := Vector2(on._line_wide(line) + 44.0, 60.0)
	var wide := box.x * k
	var at: Vector2 = game.on_screen(foot + Vector2(-0.6, -3.45))
	words = Rect2(clampf(at.x, wide * 0.5 + 16.0, on.size.x - wide * 0.5 - 16.0) - wide * 0.5, at.y + 30.0 - box.y * k, wide, box.y * k)
	on.draw_set_transform(words.position, 0.0, Vector2(k, k))
	on.plate(Rect2(Vector2.ZERO, box), 0.82 * e)
	on._line(Vector2(box.x * 0.5, 40.0), line, e)
	on.draw_set_transform(Vector2.ZERO)


## What Momo says when she gets a plan, over her head.
func _speaks(on: Hud) -> void:
	var t := float(says_t)
	var e := smoothstep(0.0, 12.0, t) * smoothstep(0.0, 18.0, TOLD.x + TOLD.y * says.length() - t) * smoothstep(0.6, 1.0, on.iris)
	if e <= 0.0:
		return
	var big := 40 if Pad.holding == "touch" else 31
	var wide := on._wide(Art.ui_bold, says, big) + big * 1.3
	var at: Vector2 = game.on_screen(foot + Vector2(-0.2, -3.2))
	at.x = clampf(at.x, wide * 0.5 + 16.0, on.size.x - wide * 0.5 - 16.0)
	on.plate(Rect2(at.x - wide * 0.5, at.y - big * 1.7, wide, big * 1.7), 0.82 * e)
	on._text(Art.ui_bold, at + Vector2(0, -big * 0.55), says, big, Color(Art.CREAM, e), true, 0)
