class_name Bar
extends Node2D
## What Nagi has for her on the train (People, docs/drinks.md): a tray with three glasses. She stops in front of her and uses the key, and three cards open over the tray (Menu),
## the glasses in the same order as they stand on it. The key once more, and the marked one leaves the tray, flies into her free hand, and she drinks it (Sip). What a drink does
## stands in its own file, and it counts from the tick in which she takes the glass (Drinks.take): she never has to wait, and if she walks on in that tick she drinks it on her way.
## One glass on a ride, or none. What she has drunk stands small in the corner of the picture until the run is over, and nods when its drink has done something (Drinks.did).
##
## The keys do here what they do at Kuri's (Forge): only the one that uses things takes a glass. Strike, jump and shoot do nothing, a dodge or a step away goes on. Nobody is
## asked anything who only runs past.

const STANDS := 1.9                   ## so far in front of her she stands when she takes a glass. She is not sent there
const ROOM := Vector2(0.6, 0.9)       ## if she is no more than this closer to her or further away: then she stays where she is and only turns to her
const REACH := Vector2(1.2, 4.4)      ## so far past Nagi and before her the key counts
const STOOD := 7                      ## once she has stood there for so many ticks the words come: whoever runs past is not asked anything
const NAMED := 48                     ## the first time in a run Nagi's name stands there for so long before them
const SOON := 14                      ## the key pressed so many ticks too early still counts, if she has let go of every direction
const EARLY := 22                     ## so soon after the cards have opened neither the key nor a finger counts: pressed twice by mistake it takes nothing
const LEANS := 20                     ## so many ticks she has to push towards where nothing is left to choose, and she goes on that way
const WALKS := 45                     ## and so many if that push has just marked another card. As long as this one push also counts for nothing after she has taken a glass
const TAPS := 9                       ## a shorter push only chooses. If it is longer and points away from Nagi, she stops on her way to her

const HIGH := 0.225                   ## how high a glass is on the tray and in her hand, in cells,
const APART := 1.22                   ## and so much further apart than the plain ones they stand on it
const FLIES := 11                     ## ticks until the glass is with her,
const TILTS := 8                      ## and so many more until it is empty, if she has no hand for it: then it only tips at her lips
const LIPS := Vector2(0.185, 0.085)   ## from her head, there are her lips
const HOME := 26                      ## ticks from there to its place in the corner of the picture
const TOLD := Vector2(90.0, 3.4)      ## Nagi's words stand there for so many ticks, and so many more for every letter
const NEW := 230                      ## when she has left the train, the name of the drink stands beside its glass for so long

const SPOT := Vector2(364, 75)        ## where the first glass stands in the corner: beside her flasks, on the same line,
const NEXT := 47.0                    ## the next one so much further on,
const SMALL := 0.5                    ## and so large its picture is
const CALM := 90                      ## a glass nods no more often than once in so many ticks, however often its drink does something: the corner stays calm

static var pictures := {}             ## of the glasses, those that have been read

var game: Node
var foot := Vector2.INF               ## where Nagi stands. INF: she is not here
var at_hand := false                  ## she stands in front of her, and there is something on the tray
var stood := 0
var asked := 0                        ## for so many ticks more the key still counts that she pressed a little too early
var shown := 0.0                      ## how far the words over the tray are there,
var words := Rect2()                  ## and where they stand on the screen
var open := false                     ## the cards are open
var open_t := 0                       ## for so many ticks
var menu: Menu
var marked := 0                       ## which glass, from the left
var before := false                   ## a direction has been held since before the cards opened: as long as it is, the key does not count
var stick := 0.0                      ## which way the stick was a moment ago: one push is one step,
var push := 0                         ## and for how many ticks it has been held since,
var steps := true                     ## and whether that push has marked something
var rests := 0                        ## that push still counts for nothing, for so many ticks
var grip := false                     ## the key is still down that was meant for Nagi: it does not shoot

var drinks := ""                      ## what she is drinking now
var since := 0                        ## ticks since she has taken it
var from := Vector2.ZERO              ## where the glass was then,
var off := 0                          ## or where it was in this tick of it, if she has pulled away the hand it was flying to
var seen := Vector2.ZERO              ## where it is in this tick
var holds := false                    ## it is in her hand, and she drinks it as one does
var owes := false                     ## Nagi has yet to draw her tray back
var sip: Sip
var glass := Sprite2D.new()
var goes := ""                        ## a glass on its way to the corner,
var goes_t := 0
var goes_from := Vector2.ZERO         ## from there on the screen,
var goes_turn := 0.0                  ## and it lay like this
var pops := 0.0                       ## and it has just got there
var nods := {}                        ## the glasses that have nodded: when it began. A nod is never broken off by the next one
var says := ""                        ## what Nagi says about it,
var says_t := 0
var fresh := ""                       ## the drink whose name stands in the corner,
var fresh_t := 0
var sway := 0.0
var dice := RandomNumberGenerator.new()


func open_for(game_: Node) -> void:
	game = game_
	menu = Menu.new(self)
	sip = Sip.new()
	(game.hero as Hero).sprite.add_child(sip)
	glass.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	glass.centered = false
	glass.visible = false
	add_child(glass)
	dice.seed = 11


## Another district, another ride, or a new run.
func begin() -> void:
	open = false
	foot = Vector2.INF
	at_hand = false
	stood = 0
	asked = 0
	shown = 0.0
	rests = 0
	owes = false
	drinks = ""
	goes = ""
	says = ""
	nods.clear()
	glass.visible = false
	sip.ends()
	fresh = game.drinks.taken if not game.run.riding else ""      # she has just got out: this one she has not tried yet
	fresh_t = 0
	for id: String in tray():                                   # read now, while it is dark
		for size: String in ["", "_small", "_tray"]:
			picture(id, size)


## She is gone.
func leaves() -> void:
	open = false
	drinks = ""
	sip.ends()


static func picture(id: String, size := "") -> Texture2D:
	var n := id + size
	if not pictures.has(n):
		pictures[n] = Art.picture("res://art/drinks/%s.png" % n)
	return pictures[n]


# ------------------------------------------------------------------ what there is to do
## What Nagi carries on this ride, from the left to the right. Also what is no longer on it: that is Drinks.taken.
func tray() -> Array[String]:
	return game.drinks.serves()


## Is there something on it for her?
func serves() -> bool:
	return game.drinks.taken == "" and not tray().is_empty()


## Does the key ask Nagi for a glass where she stands? Else it is only a greeting (People.hands).
func minds() -> bool:
	return open or serves() and beside(game.hero.pos)


func _can() -> bool:
	var hero: Hero = game.hero
	return hero.state == Hero.S.MOVE and hero.grounded and game.ending == 0 and not game.ride.leaves()


func _free() -> bool:
	return foot != Vector2.INF and serves() and beside(game.hero.pos) and _can() and not open


## Does the key ask Nagi for a glass? Only when she has come to a stand. Pressed a little before that it is not forgotten, but whoever holds a direction only runs past.
func hears(pad: Pad) -> bool:
	asked = 0 if pad.x != 0.0 else (SOON if pad.take and _free() else maxi(asked - 1, 0))
	return asked > 0 and at_hand and _free()


func beside(at: Vector2) -> bool:
	return foot != Vector2.INF and absf(at.y - foot.y) < 1.6 and at.x > foot.x - REACH.y and at.x < foot.x + REACH.x


# ------------------------------------------------------------------ her keys, before anybody else gets them
func hands(pad: Pad) -> void:
	if open:
		var way := reads(pad)
		grip = pad.take_held
		pad.clear()
		pad.x = way
		return
	if rests > 0:                                               # the push that has marked this glass does not take her away from it
		rests = rests - 1 if pad.x == stick else 0
		pad.x = 0.0 if rests > 0 else pad.x
	if hears(pad):
		asks()
		grip = true
		pad.clear()
		return
	grip = pad.take_held and (grip or pad.take and _free())
	if grip:
		pad.shoot = false
		pad.shoot_held = false


## The key, or a finger, where the words stand.
func asks() -> void:
	open = true
	open_t = 0
	asked = 0
	stick = signf(game.pad.x)                                   # what is held down already does not count
	before = stick != 0.0
	push = 0
	steps = true
	marked = (tray().size() - 1) / 2
	menu.reads()
	game.hero.forget_keys()
	game.people.calls.erase("nagi")
	_name_goes(12)
	Sfx.play("lamp", -13.0, 1.12)


## Her name makes room, in so many ticks, and does not come back.
func _name_goes(ticks: int) -> void:
	if game.people.told.has("nagi"):
		game.people.told["nagi"] = maxi(game.people.told["nagi"], People.TOLD - ticks)


func marks(i: int) -> void:
	if i == marked or i < 0 or i >= tray().size():
		return
	marked = i
	menu.jump = 1.0
	sway = 0.0
	Sfx.play("clink", -17.0, [0.94, 1.0, 1.06][i])


func shuts() -> void:
	open = false
	Sfx.play("lamp", -16.0, 0.82)


## While the cards are open her keys choose, and the rest of the world goes on. Returns which way she walks meanwhile.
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
		if way != 0.0 and to >= 0 and to < tray().size():
			marks(to)
			steps = true
	elif way != 0.0:
		push += 1
	stick = way
	if pad.take:
		if open_t > EARLY and not before:
			takes()
			return 0.0
		menu.nod = 1.0                                          # it is the right one, only too soon
	elif pad.dodge or pad.heal:
		shuts()
		return 0.0
	elif push > (WALKS if steps else LEANS):
		shuts()
		return stick
	elif pad.attack or pad.jump or pad.shoot:
		menu.nod = 1.0                                          # that is not the key
	return _steps_up()


## How far the cards lean towards where she pushes, -1 to 1: at the end of it she goes on that way.
func leaning() -> float:
	return stick * clampf((push - (WALKS - LEANS if steps else 0)) / float(LEANS), 0.0, 1.0) if open else 0.0


## If she stands too close or too far away she takes a step, and then she turns to Nagi.
func _steps_up() -> float:
	var hero: Hero = game.hero
	var d := foot.x - STANDS - hero.pos.x
	var far := ROOM.y if d > 0.0 else ROOM.x
	if absf(d) > (far - 0.2 if absf(hero.vel.x) > 0.05 else far):
		return 0.0 if stick == -signf(d) and push >= TAPS else signf(d)
	return 1.0 if hero.dir < 0.0 else 0.0


## The marked glass is hers.
func takes() -> void:
	var id: String = tray()[marked]
	if not game.drinks.may_take(id):
		return
	from = _on_tray(marked)
	seen = from
	open = false
	rests = maxi((WALKS if steps else LEANS) - push, 0) if stick != 0.0 else 0
	game.drinks.take(id)
	drinks = id
	since = 0
	off = 0
	holds = false
	owes = true
	glass.texture = picture(id, "_tray")
	says = game.drinks.about(id).says
	says_t = 0
	Sfx.play("glass_up", -13.0, 1.0)
	game.note("drinks %s" % id)


## A touch or a click. On another card it marks that one, on the marked one a finger does what the key does: a click strikes elsewhere, it takes nothing. Beside them she
## leaves it. Returns whether it was meant for Nagi.
func tapped(at: Vector2, finger := true) -> bool:
	if not open:
		if finger and at_hand and _free() and Rect2(game.on_screen(foot) + Vector2(-190, -230), Vector2(260, 240)).merge(words.grow(12.0)).has_point(at):
			asks()
			return true
		return false
	var i := menu.card_at(at)
	if i >= 0 and i != marked:
		marks(i)
	elif i >= 0 and finger:
		if open_t > EARLY:
			takes()
		else:
			menu.nod = 1.0
	elif finger and open_t > EARLY:
		shuts()
	return true


# ------------------------------------------------------------------ every tick, after everybody has taken a step
func tick() -> void:
	var people: People = game.people
	if foot == Vector2.INF and people.drawn.has("nagi"):
		for q: Array in people.them:
			if q[0] == "nagi":
				foot = q[1]
	var hero: Hero = game.hero
	var here := beside(hero.pos) and _can()
	stood = stood + int(absf(hero.vel.x) < 0.09) if here else 0
	at_hand = stood >= STOOD and _free()
	var named: int = people.told.get("nagi", People.TOLD)      # who she is comes first, and never both together. The key counts all the while
	if at_hand and named >= NAMED:
		_name_goes(24)
	shown = move_toward(shown, 1.0 if at_hand and named >= People.TOLD - 8 else 0.0, 0.12)
	if open and not here:
		shuts()
	sway = sway + 1.0 if open else 0.0
	if open or drinks:
		people.glasses.queue_redraw()
	_tray_goes_back()
	sip.tick(hero)
	_drinks_it()
	if drinks:
		seen = _is_at(1.0)[0]
	if goes:
		goes_t += 1
		if goes_t >= HOME:
			goes = ""
			pops = 1.0
			Sfx.play("clink", -23.0, 1.18)
	pops = move_toward(pops, 0.0, 0.055)
	for id: String in game.drinks.had:
		if game.drinks.nod(id) > 0.0 and game.ticks - int(nods.get(id, -CALM)) >= CALM:
			nods[id] = game.ticks
	if says:
		says_t += 1
		if says_t > TOLD.x + TOLD.y * says.length():
			says = ""
	if fresh and game.hud.iris > 0.6:
		fresh_t += 1
		if fresh_t > NEW:
			fresh = ""
	menu.tick()


## Nagi draws her tray back, as soon as it is all the way down.
func _tray_goes_back() -> void:
	if not owes:
		return
	var people: People = game.people
	var does := people.does("nagi")
	if does == "wait" or does == "offer" and people.since("nagi") >= People.DOWN:
		people.play("nagi", ["taken", "near"])
		owes = false
	elif does not in ["offer", "greet"]:
		owes = false


# ------------------------------------------------------------------ she drinks it
func _drinks_it() -> void:
	if drinks == "":
		return
	var hero: Hero = game.hero
	since += 1
	if since == 3 and Sip.can(hero):                            # she holds out her hand for it
		sip.begins()
		holds = true
	if holds:
		if not Sip.can(hero):                                   # she has better things to do: down with it
			if sip.t >= sip.LIPS:
				_is_empty(true)
				return
			from = seen
			holds = false
			sip.ends()
			since = mini(since, FLIES - 5)
			off = since
		elif sip.empty():
			_is_empty(false)
			return
		if holds and sip.t == sip.LIPS:
			Sfx.play("swallow", -8.5, 1.0)
		return
	if since == FLIES + 2:
		Sfx.play("swallow", -8.5, 1.0)
	if since >= FLIES + TILTS:
		_is_empty(true)


## Nothing is left in it. spills: she has drunk it in a hurry.
func _is_empty(spills: bool) -> void:
	var at := _lips()
	if spills:
		var col: Color = game.drinks.colour(drinks)
		for k in 7:
			var a := dice.randf_range(-2.5, -0.5)
			var b: Fx.Bit = game.fx._bit("bead", at, dice.randi_range(12, 20), dice.randf_range(0.022, 0.042), col, Vector2.from_angle(a) * dice.randf_range(0.03, 0.09) + Vector2(game.hero.vel.x * 0.6, 0.0))
			b.grav = 0.008
			b.drag = 0.96
			b.ground = game.hero.pos.y
	var was := _is_at(1.0)
	goes = drinks
	goes_t = 0
	goes_from = game.on_screen(was[0])
	goes_turn = was[1]
	drinks = ""
	if spills:
		sip.ends()


func _lips() -> Vector2:
	var hero: Hero = game.hero
	return hero.position / Art.CELL + hero.sprite.anchor("head") + Vector2(LIPS.x * hero.dir, LIPS.y)


## A glass on the tray, as Nagi is drawn just now: where its foot is, in cells of the level.
func _on_tray(i: int) -> Vector2:
	var s: InkSprite = game.people.drawn.nagi
	return s.position / Art.CELL + _stands(s, i)


## The same from her feet. Three glasses, two, or one in the middle.
func _stands(s: InkSprite, i: int) -> Vector2:
	var n := tray().size()
	var mid := s.anchor("glass1")
	return mid + (s.anchor("glass%d" % (i if n == 3 else (1 if n == 1 else i * 2))) - mid) * APART


## Where the glass is now: [its foot in cells, how far it is tilted].
func _is_at(part: float) -> Array:
	var hero: Hero = game.hero
	var way := hero.dir
	var goal := _lips() + Vector2(0.05 * way, HIGH)
	var tilt := 0.0
	if holds:
		var q := sip.held()
		goal = hero.position / Art.CELL + q[0]
		tilt = q[1]
	elif since + part - 1.0 >= FLIES:                           # at her lips it tips, about its rim
		tilt = -way * 1.75 * smoothstep(0.0, 0.7, (since + part - 1.0 - FLIES) / TILTS)
		goal = _lips() + Vector2(0.03 * way, 0.0) + Vector2(0, HIGH).rotated(tilt)
	var u := clampf((since + part - 1.0 - off) / (FLIES - off), 0.0, 1.0)
	if u >= 1.0:
		return [goal, tilt]
	var e := 1.0 - (1.0 - u) * (1.0 - u)
	return [from.lerp(goal, e) + Vector2(0, (-0.34 if off == 0 else 0.0) * sin(PI * e)), sin(PI * u) * 0.35 * signf(goal.x - from.x)]


# ------------------------------------------------------------------ drawn on the sheet of the characters
func show_at(part: float) -> void:
	sip.show_it()
	glass.visible = drinks != ""
	if drinks == "":
		return
	var q := _is_at(part)
	var k := HIGH * Art.CELL / 54.0
	glass.position = (q[0] as Vector2) * Art.CELL
	glass.offset = Vector2(-24, -60)
	glass.rotation = q[1]
	glass.scale = Vector2(k, k)


## The glasses on Nagi's tray, on her own sheet (People). Returns false if there are none for her: then she carries her plain ones.
func fills(on: Node2D, s: InkSprite) -> bool:
	var them := tray()
	if them.is_empty():
		return false
	var k := HIGH * Art.CELL / 54.0
	for i in them.size():
		if them[i] == game.drinks.taken:
			continue
		var at := _stands(s, i)
		var turn := 0.0
		if i == them.size() - 1 and s.clip.name == "busy" and s.time >= People.LIFTED.x and s.time < People.LIFTED.y:
			at = s.anchor("pinch") + Vector2(0, 0.022)
		elif open and i == marked:                              # it cannot wait
			at.y -= 0.075 * smoothstep(0.0, 6.0, sway) + 0.05 * maxf(sin(sway * 0.5), 0.0) * exp(-sway * 0.09)
			turn = 0.13 * sin(sway * 0.20)
		on.draw_set_transform(at * Art.CELL, turn, Vector2(k, k))
		on.draw_texture(picture(them[i], "_tray"), Vector2(-24, -60))
	on.draw_set_transform(Vector2.ZERO)
	return true


# ------------------------------------------------------------------ and what is written, on the sheet of the picture
func tells(on: Hud) -> void:
	if foot == Vector2.INF:
		return
	if shown > 0.0:
		_offers(on, shown * (1.0 - menu.shown))
	menu.draw(on)
	if says and menu.shown == 0.0:
		_speaks(on)


## How much there is already to be read over Nagi: her name makes room for it.
func talks() -> float:
	return maxf(maxf(shown, menu.shown), 1.0 if says else 0.0)


## The key, and what it is for. On a phone as large as what Nagi says.
func _offers(on: Hud, e: float) -> void:
	var line := [["key", "take a drink"]]
	var k := 40.0 / 29.0 if Pad.holding == "touch" else 1.0
	var box := Vector2(on._line_wide(line) + 44.0, 60.0)
	var wide := box.x * k
	var at: Vector2 = game.on_screen(foot + Vector2(-0.95, -3.2))
	words = Rect2(clampf(at.x, wide * 0.5 + 16.0, on.size.x - wide * 0.5 - 16.0) - wide * 0.5, at.y + 30.0 - box.y * k, wide, box.y * k)
	on.draw_set_transform(words.position, 0.0, Vector2(k, k))
	on.plate(Rect2(Vector2.ZERO, box), 0.82 * e)
	on._line(Vector2(box.x * 0.5, 40.0), line, e)
	on.draw_set_transform(Vector2.ZERO)


## What Nagi says when a glass has gone, over her head. If she walks on it stays at the edge of the picture for a while.
func _speaks(on: Hud) -> void:
	var t := float(says_t)
	var e := smoothstep(8.0, 20.0, t) * smoothstep(0.0, 18.0, TOLD.x + TOLD.y * says.length() - t) * (1.0 - smoothstep(15.0, 18.0, absf(game.hero.pos.x - foot.x))) * smoothstep(0.6, 1.0, on.iris)
	if e <= 0.0:
		return
	var touch := Pad.holding == "touch"
	var big := 40 if touch else 29
	var rows := Menu.wrapped(on, Art.ui_bold, says, big, 620.0 if touch else 460.0)
	var wide: float = rows.map(func(r: String) -> float: return on._wide(Art.ui_bold, r, big)).max() + big * 1.3
	var high := rows.size() * big * 1.2 + big * 0.75
	var at: Vector2 = game.on_screen(foot + Vector2(-0.15, -2.72))
	at.x = clampf(at.x, wide * 0.5 + 16.0, on.size.x - wide * 0.5 - 16.0)
	at.y -= high - 6.0 * (1.0 - e)
	on.plate(Rect2(at.x - wide * 0.5, at.y, wide, high), 0.82 * e)
	for i in rows.size():
		on._text(Art.ui_bold, at + Vector2(0, big * (1.28 + 1.2 * i)), rows[i], big, Color(Art.CREAM, e), true, 0)


## Where glass number i stands in the corner.
static func corner(i: int) -> Vector2:
	return SPOT + Vector2(NEXT * i + 27.0 * (Shop.flasks() - Shop.FLASKS), 0)


## What she has drunk in this run.
func stands(on: Hud) -> void:
	var had: Array[String] = game.drinks.had
	for i in had.size():
		var id := had[i]
		if id == drinks or id == goes:                          # she has it in her hand yet
			continue
		var last := i == had.size() - 1
		var nod := _nod(id)
		var pop := sin(pops * PI) * 0.24 if last else 0.0
		_one(on, id, corner(i) - Vector2(0, 9.0 * sin(nod * PI)), 0.34 * sin(nod * TAU * 1.5) * nod, SMALL * (1.0 + pop + 0.10 * sin(nod * PI)))
	if goes:
		var u := clampf((goes_t + Engine.get_physics_interpolation_fraction()) / HOME, 0.0, 1.0)
		var e := u * u * (3.0 - 2.0 * u)
		var to := corner(had.find(goes))
		_one(on, goes, goes_from.lerp(to, e) + Vector2(0, -90.0 * sin(PI * e)), lerpf(goes_turn, TAU if goes_turn > 0.0 else -TAU, e), SMALL * lerpf(0.47, 1.0, e) * (1.0 + 0.5 * sin(PI * e)))
	if fresh and fresh in had:
		var t := float(fresh_t)
		var e := smoothstep(0.0, 14.0, t) * smoothstep(0.0, 30.0, NEW - t)
		var touch := Pad.holding == "touch"
		on._text(Art.title_font, corner(had.size() - 1) + Vector2(33.0 - 8.0 * (1.0 - e), -8.0 if touch else -11.0), Drinks.about(fresh).name, 46 if touch else 36, Color(Art.CREAM, e), false, 9)


## How much it nods right now: 1 when it begins, then less, then 0.
func _nod(id: String) -> float:
	return clampf(1.0 - float(game.ticks - int(nods.get(id, -CALM))) / Drinks.NODS, 0.0, 1.0)


func _one(on: Hud, id: String, at: Vector2, turn: float, k: float) -> void:
	on.draw_set_transform(at, turn, Vector2(k, k))
	on.draw_texture(picture(id, "_small"), Vector2(-48.0, -89.14))
	on.draw_set_transform(Vector2.ZERO)
