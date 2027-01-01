class_name Pegs
extends Node2D
## The rack in the station where every run begins (docs/sols.md): Momo sets it up when she has been paid for it, first for swords and later for guns too. What she owns lies on it, except
## for the two she has with her. She stops before it and uses the key, and one card or two open over her, like those at Kuri's anvil (Choice): her first sword, and her first gun. The key
## once more, and the next one that lies there is hers, and what she had lies in its place. That costs nothing, and the next run begins with them too.
##
## It stands behind her when she sets out: whoever runs on is asked nothing. As soon as she has left the station it is over for this run.

const AT := Vector2(2.36, 17.0)       ## the middle of it, in the station: between its first door and the wall
const BACK := 0.24                    ## it stands against the wall, so far behind her feet
const REACH := 1.25                   ## so far to each side of its middle she can be. Where a run begins is further away than that
const STOOD := 7                      ## once she has stood there for so many ticks the words come
const EARLY := 10                     ## so soon after the cards have opened the key does not count
const LOW := 0.42                     ## so high over the floor the lowest thing lies at least,
const HIGH := 3.5                     ## and so high the uppermost, also when there are few: then all of it is seen over her head,
const APART := 0.10                   ## and so much room is left between two of them, in cells
const POST := 0.47                    ## its two posts stand so far to each side of the middle
const ROWS := [["katana"], ["twin"], ["long"], ["whip"], ["giant"], ["motor"], ["laser"], ["smg", "double"]]      ## from the top down
const CARD := Vector2(330, 252)       ## the cards are a little taller than Kuri's: what is special about a weapon stands on them
const OVER := 2.66                    ## the lower edge of the keys under them, so high over the floor

class Thing:
	var name := ""
	var at := Vector2.ZERO                ## where it lies
	var out := 0.0                        ## 0: it lies there. 1: she has it
	var last := 0.0                       ## and a tick ago
	var gun := false
	var pics: Array[Sprite2D] = []

var game: Node
var post: Texture2D
var peg: Texture2D
var them: Array[Thing] = []
var foot := Vector2.INF               ## where it stands. INF: there is none
var tall := 0.0
var stood := 0
var at_hand := false
var shown := 0.0
var words := Rect2()
var open := false
var open_t := 0
var gun := false                      ## which card is marked
var stick := 0.0
var push := 0
var steps := true
var cards := 0.0                      ## how far the cards are there,
var jump := 0.0                       ## the marked one jumps,
var nod := 0.0                        ## and its key
var signs: Array[Edge.Sign] = [Edge.Sign.new(), Edge.Sign.new()]
var boxes: Array[Rect2] = []


func open_for(game_: Node) -> void:
	game = game_
	post = Art.picture("res://art/sols/post.png")
	peg = Art.picture("res://art/sols/peg.png")
	for s in signs:
		game.hud.add_child(s)


## A new run, or another place. on: she has come by train, or she goes on with a run that was left.
func begin(on: bool) -> void:
	open = false
	cards = 0.0
	shown = 0.0
	stood = 0
	foot = Vector2.INF
	for t in them:
		for p in t.pics:
			p.queue_free()
	them.clear()
	queue_redraw()
	var r: Room = game.level.rooms[0]
	if on and not game.kept.sets_out() or not Shop.picks(false) or r.name.trim_suffix("~") != Run.FIRST or game.run.legs > 0:
		return
	foot = r.out(AT.x, AT.y)
	var has: Array = Shop.weapons(Arm.SWORDS) + (Shop.weapons(Arm.GUNS) if Shop.picks(true) else [])
	var y := 0.0
	for i in range(ROWS.size() - 1, -1, -1):
		var row: Array = ROWS[i].filter(func(n: String) -> bool: return n in has)
		var high := 0.0
		for n: String in row:
			high = maxf(high, _size(n).y + (0.10 if n == "twin" else 0.0))
		for k in row.size():
			var t := Thing.new()
			t.name = row[k]
			t.gun = t.name in Arm.GUNS
			t.at = foot + Vector2((k - 0.5) * 0.98 if row.size() > 1 else 0.0, -BACK - y - high * 0.5)
			t.out = 1.0 if _hers(t) else 0.0
			t.last = t.out
			for p in 2 if t.name == "twin" else 1:
				var s := Sprite2D.new()
				s.texture = _picture(t.name)
				s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
				s.scale = Vector2.ONE * Art.CELL / Edge.PX
				add_child(s)
				t.pics.append(s)
			them.append(t)
		if row:
			y += high + APART
	var up := maxf(LOW, HIGH - y)
	for t in them:
		t.at.y -= up
	tall = y + up + 0.12


static func _picture(n: String) -> Texture2D:
	return Art.picture("res://art/arms/%s.png" % Hud.PICTURE.get(n, n))


static func _size(n: String) -> Vector2:
	return _picture(n).get_size() / Edge.PX


func _hers(t: Thing) -> bool:
	var a: Arm = game.hero.carries(t.gun)
	return a != null and a.name == t.name


# ------------------------------------------------------------------ what there is to do
func _can() -> bool:
	var hero: Hero = game.hero
	return hero.state == Hero.S.MOVE and hero.grounded and game.ending == 0


func beside(at: Vector2) -> bool:
	return foot != Vector2.INF and absf(at.y - foot.y) < 1.2 and absf(at.x - foot.x) < REACH


## Does the key open it? Only when she has come to a stand and holds no direction.
func hears(pad: Pad) -> bool:
	return pad.take and pad.x == 0.0 and at_hand and _can()


func asks() -> void:
	open = true
	open_t = 0
	stick = signf(game.pad.x)
	push = 0
	steps = true
	game.hero.forget_keys()
	game.hud.moved = true                                       # the title makes room
	Sfx.play("lamp", -13.0, 0.9)


func shuts() -> void:
	open = false
	Sfx.play("lamp", -16.0, 0.72)


func marks(of_gun: bool) -> void:
	if of_gun == gun or of_gun and not Shop.picks(true):
		return
	gun = of_gun
	jump = 1.0
	Sfx.play("clink", -18.0, 0.8 if gun else 0.65)


## While the cards are there her keys choose, and the rest of the world goes on. Returns which way she walks meanwhile.
func reads(pad: Pad) -> float:
	open_t += 1
	var way := signf(pad.x)
	if way == 0.0 and Input.get_axis("left", "right") * stick > 0.05:      # it has not been let go yet: one push is one step, also for a hand that trembles
		way = stick
	if way != stick:
		push = 0
		var was := gun
		if way != 0.0:
			marks(way > 0.0)
		steps = gun != was
	elif way != 0.0:
		push += 1
	stick = way
	if pad.take:
		if open_t > EARLY:
			takes()
		else:
			nod = 1.0
	elif pad.dodge or pad.heal:
		shuts()
	elif push > (Forge.WALKS if steps else Forge.LEANS):
		shuts()
		return stick
	elif pad.attack or pad.jump or pad.shoot:
		nod = 1.0                                                   # that is not the key
	return 0.0


## The next one of this kind that lies there. She has it as soon as its drawings are read, and it is what the next run begins with.
func takes() -> void:
	var all := Shop.weapons(Arm.GUNS if gun else Arm.SWORDS)
	var now: Arm = game.hero.carries(gun)
	var n: String = all[(all.find(now.name) + 1) % all.size()]
	Shop.chooses(gun, n)
	game.hero.take_up(n)
	jump = 1.0
	Sfx.play("mag_in" if gun else "draw", -7.0)
	game.note("begins with the %s" % n)


func touched(at: Vector2) -> bool:
	return at_hand and _can() and Rect2(game.on_screen(foot) + Vector2(-140, -260), Vector2(280, 270)).merge(words.grow(12.0)).has_point(at)


## A touch or a click: on the other card it marks that one, on the marked one a finger does what the key does. Beside them she leaves.
func tapped(at: Vector2, finger := true) -> void:
	if not open:
		asks()
		return
	for i in boxes.size():
		if boxes[i].grow(8.0).has_point(at):
			if (i == 1) != gun:
				marks(i == 1)
			elif finger and open_t > EARLY:
				takes()
			return
	if finger and open_t > EARLY:
		shuts()


# ------------------------------------------------------------------ every tick
func tick() -> void:
	cards = move_toward(cards, 1.0 if open else 0.0, 0.13)
	jump = move_toward(jump, 0.0, 0.09)
	nod = move_toward(nod, 0.0, 0.07)
	if foot == Vector2.INF:
		return
	if game.here != 0:                                           # she has set out
		foot = Vector2.INF
		open = false
	var hero: Hero = game.hero
	var here := beside(hero.pos) and _can()
	stood = stood + int(absf(hero.vel.x) < 0.09) if here else 0
	at_hand = stood >= STOOD and not open
	shown = move_toward(shown, 1.0 if at_hand else 0.0, 0.12)
	if open and not here:
		shuts()
	for t in them:
		t.last = t.out
		t.out = move_toward(t.out, 1.0 if _hers(t) else 0.0, 0.085)


# ------------------------------------------------------------------ drawn
func show_at(part: float, tint: Color) -> void:
	modulate = tint
	for t in them:
		var o := lerpf(t.last, t.out, part)
		var e := o * o * (3.0 - 2.0 * o)
		var to: Vector2 = game.hero.pos + Vector2(0.1, -1.1)
		for i in t.pics.size():
			var p := t.pics[i]
			p.visible = o < 1.0
			p.position = (t.at + Vector2(0.24, 0.05) * (i * 2 - 1) * float(t.pics.size() > 1)).lerp(to, e) * Art.CELL + Vector2(0, -0.5 * sin(e * PI)) * Art.CELL
			p.rotation = -1.1 * sin(e * PI * 0.5)
			p.modulate.a = 1.0 - smoothstep(0.75, 1.0, o)


## The two posts, and a pair of pegs under each thing, also where it does not lie just now.
func _draw() -> void:
	if them.is_empty():
		return
	var k := Art.CELL / 144.0
	var wide := post.get_width() * k
	var low := 40.0                                              # its foot, in pixels of the picture
	var stands: Vector2 = game.level.rooms[0].out(AT.x, AT.y)
	var top := (stands.y - BACK - tall) * Art.CELL
	for side: float in [-1.0, 1.0]:
		var x := (stands.x + side * POST) * Art.CELL - wide * 0.5
		var h := tall * Art.CELL - low * k
		draw_texture_rect_region(post, Rect2(x, top, wide, h), Rect2(0, 0, post.get_width(), h / k))
		draw_texture_rect_region(post, Rect2(x, top + h, wide, low * k), Rect2(0, post.get_height() - low, post.get_width(), low))
	for t in them:
		for side: float in [-1.0, 1.0]:
			if t.gun and t.name != "laser" and signf(t.at.x - stands.x) != side:
				continue
			var at := Vector2(stands.x + side * POST, t.at.y + _size(t.name).y * 0.32) * Art.CELL
			draw_texture_rect(peg, Rect2(at - peg.get_size() * k * 0.5, peg.get_size() * k), false)


## On the picture: the words, and the cards.
func tells(on: Hud) -> void:
	for s in signs:
		s.visible = false
	if foot == Vector2.INF:
		return
	if shown > 0.0:
		_offers(on, shown * (1.0 - cards))
	if cards > 0.0:
		_cards(on, cards * cards * (3.0 - 2.0 * cards))


func _offers(on: Hud, e: float) -> void:
	var line := [["key", "choose your first weapons" if Shop.picks(true) else "choose your first sword"]]
	var k := 40.0 / 29.0 if Pad.holding == "touch" else 1.0
	var box := Vector2(on._line_wide(line) + 44.0, 60.0)
	var at: Vector2 = game.on_screen(foot + Vector2(0.0, -tall - BACK - 0.55))
	at.y = maxf(at.y, on.card(0).end.y + 50.0 * k)
	words = Rect2(maxf(at.x - box.x * k * 0.5, 24.0), at.y - box.y * k * 0.5, box.x * k, box.y * k)
	on.draw_set_transform(words.position, 0.0, Vector2(k, k))
	on.plate(Rect2(Vector2.ZERO, box), 0.82 * e)
	on._line(Vector2(box.x * 0.5, 40.0), line, e)
	on.draw_set_transform(Vector2.ZERO)


func _cards(on: Hud, e: float) -> void:
	var touch := Pad.holding == "touch"
	var k := Choice.LARGE if touch else 1.0
	var n := 2 if Shop.picks(true) else 1
	var size := CARD * k
	var wide := size.x * n + Choice.GAP * k * (n - 1)
	var mid: Vector2 = game.on_screen(foot + Vector2(0.0, -OVER))
	mid.x = maxf(mid.x, on.card(1).end.x + 24.0 + wide * 0.5)
	var top := maxf(mid.y - size.y - (0.0 if touch else Choice.KEYS), 40.0) + 14.0 * (1.0 - e)
	boxes.clear()
	for i in n:
		boxes.append(Rect2(Vector2(mid.x - wide * 0.5 + (size.x + Choice.GAP * k) * i, top), size))
		var a: Arm = game.hero.carries(i == 1)
		if a == null:
			continue
		var mine := (i == 1) == gun
		var at := Choice.paints(on, signs[i], [a.title, "", 1, 0, Hud.PICTURE.get(a.name, a.name), 0], boxes[i], k, e, mine, true, jump if mine else 0.0, 0.0)
		var ink := Color(Art.INK, e * (1.0 if mine else 0.82))
		var lines := _halves(a.tells)
		for j in lines.size():
			on._text(Art.ui_bold, at + Vector2(0, 154.0 + 25.0 * j) * k, lines[j], roundi(22 * k), ink, true, 0)
		var all := Shop.weapons(Arm.GUNS if i == 1 else Arm.SWORDS)
		_next(on, at + Vector2(0, 226.0 * k), "%d of %d" % [all.find(a.name) + 1, all.size()], mine, k, e, ink)
	if not touch:
		var row: Array = {"keys": [["A", "D", "choose"], ["K", "leave"]], "pad": [["STICK", "choose"], ["B", "leave"]]}[Pad.holding]
		on._row(row if n > 1 else row.slice(1), mid.x, top + size.y + 50.0, e, 0.82)


## What is special about it, in two lines that are about as long as each other.
static func _halves(what: String) -> Array:
	if what.length() < 30:
		return [what]
	var best := -1
	for i in what.length():
		if what[i] == " " and absi(i * 2 - what.length()) < absi(best * 2 - what.length()):
			best = i
	return [what.left(best), what.substr(best + 1)]


## The last line: the key for the next one, and which one of how many this is.
func _next(on: Hud, at: Vector2, which: String, mine: bool, k: float, e: float, ink: Color) -> void:
	var cap := roundi(25 * k)
	var small := roundi(23 * k)
	var key := maxf(on._wide(Art.ui_bold, on._use(), cap) + 20.0 * cap / 26.0, 36.0 * cap / 26.0) + 11.0 * k if mine else 0.0
	var said := "next one" if mine else which
	var wide := key + on._wide(Art.ui_bold, said, small) + (22.0 * k + on._wide(Art.ui_bold, which, small) if mine else 0.0)
	var x := at.x - wide * 0.5
	if mine:
		on._key(Vector2(x, at.y - 3.0 * k - 7.0 * absf(sin(nod * TAU)) * nod), on._use(), e, cap)
		x += key
	on._text(Art.ui_bold, Vector2(x, at.y - 2.0 * k), said, small, ink, false, 0)
	if mine:
		on._text(Art.ui_bold, Vector2(x + on._wide(Art.ui_bold, said, small) + 22.0 * k, at.y - 2.0 * k), which, small, Color(ink, ink.a * 0.62), false, 0)
