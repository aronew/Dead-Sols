class_name Hud
extends Control
## Small on purpose. Life is five round lamps; everything else stays out of the picture.

const LAMPS := 5
const RED := Color("b9433a")
const DIM := Color("22302d")
const LIFT := 210.0                   ## on a phone the words over a case stand so much higher: further down lie the buttons
const OVER := 96.0                     ## in a hidden room they stand higher still, on the dark wall over it: it is small, and they would cover all of it
const BUTTONS := Vector2(530, 380)     ## on a phone the buttons lie so far in from the right side, and begin so far down

var game: Node
var iris := 0.0                 ## 0 closed, 1 open
var iris_goal := 1.0
var rate := 0.0                 ## how fast it goes, a second. 0: as fast as always
var port_shown := 0.0           ## the words over the teleporter she stands in
var intro := 1.0
var began := INF                       ## where she stood at first: the words of the beginning go when she walks away from there
var moved := false
var veil := ColorRect.new()
var clear_shown := 0.0
var rest_shown := 0.0           ## that life and flasks are full again
var filled := 0.0               ## and that one flask is, away from any fight (secret.gd)
var rested := true                    ## and that has given her life and flasks back
var arrived := ""                     ## and the district she has come to, if that is why
var signs: Array[Edge.Sign] = [Edge.Sign.new(), Edge.Sign.new()]          ## the pictures on them, for a weapon that has been worked on
var marks := Node2D.new()                                                 ## and over them + or ++
var arms_shown := [0.0, 0.0]    ## the cards of her sword and her gun jump when she takes up another one
var pictures := {}              ## of the weapons on them: name -> [the picture, half its size]
var said_more := ""             ## and a smaller line under it
var pop := PackedFloat32Array([0, 0, 0, 0, 0])      ## a lamp jumps when it is hit
var life_last := 100.0
var said := ""                  ## a short answer to a key such as M
var awaited := ""               ## a line in the dark: what has to arrive on the web page before the picture opens,
var awaits := Vector2.ZERO      ## for how many seconds that has gone on, and for how many the line still stands if nobody asks for it again
var said_left := 0.0
var beside := 0.0               ## on a phone: which side of the sign its words stand on. It does not change as long as they are there


func _ready() -> void:
	for s in signs:
		add_child(s)
	add_child(marks)
	marks.draw.connect(_draw_marks)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = preload("res://src/veil.gdshader")
	veil.material = m
	veil.show_behind_parent = true
	add_child(veil)


func open_iris() -> void:
	iris = 0.0
	iris_goal = 1.0


func close_iris() -> void:
	iris_goal = 0.0


func say(what: String) -> void:
	said = what
	said_more = ""
	said_left = 1.6


## Called every tick for as long as something is waited for.
func waits(what: String) -> void:
	awaited = what
	awaits.y = 0.3


## What she has just taken up, and what is special about it. plus: how far it has been worked on.
func tell(a: Arm, plus := 0) -> void:
	said = Arm.named(a, plus)
	said_more = a.tells
	said_left = 3.4


func show_rest() -> void:
	rest_shown = 3.2
	rested = true
	arrived = ""


## One flask has been filled.
func fills() -> void:
	filled = 2.6


## She has come into another district, and the picture says which one it is. rest: she has got everything back there. If she goes on with a run she left, she has not.
func show_arrival(where: String, rest := true) -> void:
	show_rest()
	rested = rest
	arrived = where


## She carries something else now.
func show_arms(gun: bool) -> void:
	arms_shown[int(gun)] = 1.0


func _process(delta: float) -> void:
	iris = move_toward(iris, iris_goal, delta * (rate if rate > 0.0 else (1.1 if iris_goal > 0.0 else 2.2)))
	var h: Hero = game.hero
	if began == INF:
		began = h.pos.x
	if absf(h.pos.x - began) > 5.0 or (not moved and game.mobs.any(func(m: Mob) -> bool: return m.alive() and not m.meek and m.aware())):      # nor does the title stand before the first one who has seen her
		moved = true
	intro = move_toward(intro, 0.0 if moved else 1.0, delta * 1.6)
	rest_shown = maxf(rest_shown - delta * (clampf(iris, 0.3, 1.0) if arrived else 1.0), 0.0)
	for i in 2:
		arms_shown[i] = move_toward(arms_shown[i], 0.0, delta * 2.6)
	said_left = maxf(said_left - delta, 0.0)
	awaits = Vector2(awaits.x + delta, awaits.y - delta) if awaits.y > 0.0 else Vector2.ZERO
	filled = maxf(filled - delta, 0.0)
	var quiet: bool = game.fought and game.left_in(game.here) == 0 and game.clear_time > 45 and game.clear_time < 210 and game.ending == 0 \
		and not game.level.rooms[game.here].data.has("earns")          # there something better comes
	clear_shown = move_toward(clear_shown, 1.0 if quiet else 0.0, delta * 2.4)
	for i in LAMPS:
		if h.hp < life_last and h.hp < (i + 1) * 20.0 and life_last > i * 20.0:
			pop[i] = 1.0
		pop[i] = move_toward(pop[i], 0.0, delta * 3.2)
	life_last = h.hp
	if game.road:
		game.road.plan.grow(delta)
		game.road.ports.nod = move_toward(game.road.ports.nod, 0.0, delta * 2.6)
		port_shown = move_toward(port_shown, 1.0 if game.road.ports.usable() and not game.road.ports.choosing else 0.0, delta * 8.0)
	var m := veil.material as ShaderMaterial
	var at := h.position / Art.CELL
	at.x -= maxf(0.6 - game.ride.room_for(at.x), 0.0) * game.ride.way        # it closes on the door by which she has left the train
	m.set_shader_parameter("centre", game.on_screen(at + Vector2(0, -1.1)) / size)
	m.set_shader_parameter("shape", size.x / size.y)
	m.set_shader_parameter("iris", iris * iris)
	m.set_shader_parameter("hurt", game.hurt_flash)
	m.set_shader_parameter("low", clampf(1.0 - h.hp / 35.0, 0.0, 1.0) * (0.5 + 0.2 * sin(Time.get_ticks_msec() * 0.006)))
	queue_redraw()


func _wide(f: Font, t: String, size_: int) -> float:
	return f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x


func _text(f: Font, at: Vector2, t: String, size_: int, col: Color, centre := false, edge := 6) -> void:
	if centre:
		at.x -= _wide(f, t, size_) * 0.5
	if edge > 0:
		draw_string_outline(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, edge, Color(Art.INK, col.a))
	draw_string(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, col)


## Quiet dark ground for words and lines: some places are full of colour behind them.
func plate(box: Rect2, dark: float) -> void:
	var face := StyleBoxFlat.new()
	face.bg_color = Color(Art.INK, dark)
	face.set_corner_radius_all(12)
	draw_style_box(face, box)


## A short line that tells what has happened, on such a ground.
func _note(at: Vector2, t: String, size_: int, e: float) -> void:
	var wide := _wide(Art.ui_bold, t, size_) + 40.0
	plate(Rect2(at.x - wide * 0.5, at.y - size_ * 1.02, wide, size_ * 1.5), 0.66 * e)
	_text(Art.ui_bold, at, t, size_, Color(Art.CREAM, e), true, 0)


## One round lamp. full: how much is left in it; shown: the same, a moment ago.
func _lamp(c: Vector2, r: float, full: float, shown: float) -> void:
	draw_circle(c, r + 3.0, Art.INK, true, -1.0, true)
	draw_circle(c, r, DIM, true, -1.0, true)
	if shown > full + 0.01:
		_level(c, r, shown, RED)
	if full > 0.0:
		_level(c, r, full, Art.CREAM)


## The part of a circle below a level, from the bottom up.
func _level(c: Vector2, r: float, k: float, col: Color) -> void:
	if k >= 0.995:
		draw_circle(c, r, col, true, -1.0, true)
		return
	var y := r * (1.0 - 2.0 * k)
	var a := asin(clampf(y / r, -1.0, 1.0))
	var pts := PackedVector2Array()
	for i in 25:
		pts.append(c + Vector2.from_angle(lerpf(a, PI - a, i / 24.0)) * r)
	if pts[0].distance_to(pts[24]) > 1.0:
		draw_colored_polygon(pts, col)


func _capsule(c: Vector2, full: bool) -> void:
	for pass_ in 2:
		var w := 9.0 if pass_ == 0 else 6.0
		var col := Art.INK if pass_ == 0 else (Color("f0b357") if full else DIM)
		draw_line(c + Vector2(0, -7), c + Vector2(0, 7), col, w * 2.0, true)
		draw_circle(c + Vector2(0, -7), w, col, true, -1.0, true)
		draw_circle(c + Vector2(0, 7), w, col, true, -1.0, true)
	if full:
		draw_line(c + Vector2(-2.4, -6), c + Vector2(-2.4, 4), Color("fff1d2"), 2.0, true)


## A key, as a small inked cap. Returns how wide it is.
func _key(at: Vector2, t: String, a: float, big := 26) -> float:
	var k := big / 26.0
	var w := maxf(_wide(Art.ui_bold, t, big) + 20.0 * k, 36.0 * k)
	var box := StyleBoxFlat.new()
	box.bg_color = Color(Art.CREAM, a)
	box.border_color = Color(Art.INK, a)
	box.set_border_width_all(3)
	box.set_corner_radius_all(roundi(7 * k))
	box.border_width_bottom = roundi(6 * k)
	draw_style_box(box, Rect2(at.x, at.y - 28 * k, w, 41 * k))
	_text(Art.ui_bold, Vector2(at.x + w * 0.5, at.y), t, big, Color(Art.INK, a), true, 0)
	return w


# ------------------------------------------------------------------ her two weapons
const CARD := Vector2(146, 62)
const IN_HAND := Color("ddd3bc")
const PUT_AWAY := Color("87968e")
const PICTURE := {"katana": "katana_shut", "long": "long_closed", "whip": "whip_shut"}


func card(i: int) -> Rect2:
	return Rect2(Vector2(33 + i * (CARD.x + 13), 88), CARD)


## A small card: the weapon as it is drawn, brighter while it is in her hands. A gun shows how much is left in it.
func _card(i: int, a: Arm) -> void:
	var pop_ := sin(arms_shown[i] * PI) * 0.16
	var box := card(i)
	box = Rect2(box.get_center() - CARD * 0.5 * (1.0 + pop_), CARD * (1.0 + pop_))
	var held: bool = game.hero.arm == a
	var face := StyleBoxFlat.new()
	face.bg_color = IN_HAND if held else PUT_AWAY
	face.border_color = Art.INK
	face.set_border_width_all(3)
	face.set_corner_radius_all(9)
	draw_style_box(face, box)
	var loads := a.gauge()
	var n: String = PICTURE.get(a.name, a.name)
	if not pictures.has(n):
		var t := Art.picture("res://art/arms/%s.png" % n)
		pictures[n] = [t, t.get_size() * 0.5]
	var half: Vector2 = pictures[n][1]
	var way := Vector2.from_angle(-0.20)
	var room := box.size * 0.5 - Vector2(8, 5 if loads.is_empty() else 8)
	var k := minf(room.x / (half.x * way.x - half.y * way.y), room.y / (half.y * way.x - half.x * way.y))
	var middle := box.get_center() - Vector2(0, 0 if loads.is_empty() else 7)
	var worked: int = Edge.of(a) - (game.road.forge.owes(a) if game.road else 0)      # as long as the smith works on it, it is what it was
	marks.set_meta("on_%d" % i, [box.position, worked])
	marks.modulate.a = _under_map()
	marks.queue_redraw()
	signs[i].visible = false
	if worked > 0:
		signs[i].show_it(n, pictures[n][0], worked, middle, way.angle(), k, Color(1, 1, 1, _under_map()))
	else:
		draw_set_transform(middle, way.angle(), Vector2(k, k))
		draw_texture(pictures[n][0], -half)
		draw_set_transform(Vector2.ZERO)
	for j in loads.size():
		var w := (box.size.x - 22.0 + 4.0) / loads.size()
		var bar := Rect2(box.position.x + 11.0 + j * w, box.end.y - 13.0, w - 4.0, 6.0)
		draw_rect(bar.grow(1.5), Art.INK)
		draw_rect(bar, DIM)
		if loads[j] > 0.0:
			draw_rect(Rect2(bar.position, Vector2(bar.size.x * loads[j], bar.size.y)), Art.HOT if loads[j] >= 0.999 or loads.size() == 1 else Color("a8752f"))
	var key: String = {"keys": ["J", "L"], "pad": ["X", "RT"], "touch": ["", ""]}[Pad.holding][i]
	if key != "":
		_key(box.position + Vector2(-9, CARD.y + 9), key, 1.0, 19)


## What lies on the cards is drawn after everything else, and so it would shine through the open map. 1: there is none.
func _under_map() -> float:
	return 1.0 - game.road.plan.grown if game.road else 1.0


## How far it has been worked on, written on the upper edge of its card, as its key is on the lower one.
func _draw_marks() -> void:
	for i in 2 if game.hero.gun else 1:
		var on: Array = marks.get_meta("on_%d" % i, [Vector2.ZERO, 0])
		for j: int in on[1]:
			var c: Vector2 = on[0] + Vector2(16.0 + 20.0 * j, 1.0)
			for l: Array in [[9.5, 9.5, Art.INK], [6.8, 4.2, Art.CREAM]]:
				for v: Vector2 in [Vector2(l[0], 0), Vector2(0, l[0])]:
					marks.draw_line(c - v, c + v, l[2], l[1])


func _draw() -> void:
	var h: Hero = game.hero
	for i in LAMPS:
		var full := clampf((h.hp - i * 20.0) / 20.0, 0.0, 1.0)
		var shown := clampf((h.hp_shown - i * 20.0) / 20.0, 0.0, 1.0)
		var jump := sin(pop[i] * PI * 3.0) * pop[i]
		_lamp(Vector2(52 + i * 47, 52 - jump * 7.0), 16.0 * (1.0 + 0.22 * pop[i]), full, shown)
	for i in Shop.flasks():
		_capsule(Vector2(52 + LAMPS * 47 + 6 + i * 27, 52), i < h.flasks)
	game.bar.stands(self)
	_card(0, h.sword)
	if h.gun:
		_card(1, h.gun)
	if game.road:
		var at := Vector2(card(1).end.x + 20.0, card(1).get_center().y)
		var sols: Sols = game.road.sols
		game.road.gold.purse.under = sols.purse.up > 0.0 or not sols.plans.is_empty()
		game.road.gold.purse.draw(self, at)
		at.x += game.road.gold.purse.wide(self)
		sols.purse.under = true
		sols.purse.draw(self, at)
		sols.signs(self, at + Vector2(sols.purse.wide(self) - 4.0, 0))
	# which room it is, and who is left in it
	var edge := size.x - 48.0
	var where := "ROOM %d" % (game.here + 1)
	var tw := _wide(Art.ui_bold, where, 30)
	var low := 52.0
	if game.run.riding:                                             # there are no rooms on the train
		pass
	elif game.road:                                                 # in a district the map says where she is
		tw = -20.0
		low = SmallMap.EDGE.y + game.road.plan.cells.y * game.road.plan.k + 40.0
		if game.road.plan.grown == 0.0:
			game.road.plan.draw(self)
	else:
		_text(Art.ui_bold, Vector2(edge - tw, 62), where, 30, Art.CREAM, false, 6)
	for i in game.left_in(game.here) if not game.run.riding else 0:
		var p := Vector2(edge - tw - 24 - i * 21, low)
		draw_circle(p, 8.0, Art.INK, true, -1.0, true)
		draw_circle(p, 5.2, RED, true, -1.0, true)
	var half := size.x * 0.5
	if intro > 0.0:
		_title(half, ease(intro, 0.4))
	if rest_shown > 0.0:
		var e := clampf(rest_shown * 2.0, 0.0, 1.0) * clampf((3.2 - rest_shown) * 5.0, 0.0, 1.0)
		if arrived:
			_text(Art.title_font, Vector2(half, 250), arrived, 120, Color(Art.CREAM, e), true, 14)
		if rested:
			_note(Vector2(half, 302 if arrived else 250), "life and flasks are full again", 38, e)
	elif clear_shown > 0.0:
		var e: float = ease(clear_shown, 0.4) * (1.0 - game.road.plan.grown if game.road else 1.0)      # nor does it shine through the open map
		_text(Art.title_font, Vector2(half, 250), "ROOM CLEAR", 84, Color(Art.CREAM, e), true, 12)
		if game.cleared.get(game.here, false):
			_note(Vector2(half, 302), "one flask is full again", 30, e)
	elif filled > 0.0:
		_note(Vector2(half, 250), "one flask is full again", 30, ease(clampf(filled * 2.4, 0.0, 1.0), 0.4))
	if game.cases and game.cases.at_hand and h.state != Hero.S.DEAD:
		_find(game.cases.at_hand)
		said_left = minf(said_left, 0.25)                    # one name at a time: the one she has taken makes room
	if game.road and h.state != Hero.S.DEAD:
		_tags()
		game.road.forge.tells(self)
		game.road.boiler.tells(self)
		game.road.pegs.tells(self)
		game.road.sols.tells(self)
	game.bar.tells(self)
	for who: String in game.people.told:
		_introduces(who, game.people)
	if game.lesson.said > 0.0:
		_teaches(game.lesson)
	if port_shown > 0.0 and game.road.ports.at_hand:
		_teleporter(game.road.ports.at_hand, port_shown)
	if game.road and game.road.plan.grown > 0.0:                     # nothing shines through the open map
		pass
	elif said_left > 0.0 and said_more != "":
		var e := clampf(said_left * 4.0, 0.0, 1.0)
		var wide := maxf(_wide(Art.title_font, said, 66), _wide(Art.ui_bold, said_more, 31)) + 60.0
		var up := 72.0 if intro > 0.0 else 0.0                       # over the keys, as long as they are shown
		plate(Rect2(half - wide * 0.5, 874.0 - up, wide, 122.0), 0.72 * e)      # under the floor she stands on
		_text(Art.title_font, Vector2(half, 938 - up), said, 66, Color(Art.CREAM, e), true, 0)
		_text(Art.ui_bold, Vector2(half, 976 - up), said_more, 31, Color(Art.CREAM, e), true, 0)
	elif said_left > 0.0:
		_text(Art.ui_bold, Vector2(half, size.y - 40), said, 34, Color(Art.CREAM, clampf(said_left * 4.0, 0.0, 1.0)), true, 8)
	if is_instance_valid(h.target) and h.cuts_done < 3 and h.state != Hero.S.DEAD:             # until it has been learned
		var key: String = {"keys": "J", "pad": "X", "touch": "STRIKE"}[Pad.holding]
		var at: Vector2 = game.on_screen(h.target.middle())
		_key(at - Vector2(maxf(_wide(Art.ui_bold, key, 26) + 20.0, 36.0) * 0.5, 82.0), key, 1.0)
	if awaits.y > 0.0:                                                  # quietly, and not at all when it only takes a moment
		_text(Art.ui_bold, Vector2(half, 560), awaited, 32, Color(Art.CREAM, 0.7 * smoothstep(0.4, 1.0, awaits.x)), true, 0)
	if h.state == Hero.S.DEAD and game.ending < 130:
		var e := clampf((130 - game.ending) / 22.0, 0, 1)
		var n: int = game.farthest + 1
		var what := ("%d PLACE" if n == 1 else "%d PLACES") if game.road else "ROOM %d"
		if game.run.route:                                             # and where that was: not Place.area, in the dark that is the next one already
			_text(Art.ui_bold, Vector2(half, 178), Run.CALLED.get(game.run.area(), ""), 44, Color(Art.CREAM, e), true, 9)
		_text(Art.title_font, Vector2(half, 330), what % n, 170, Color(Art.CREAM, e), true, 16)
		_text(Art.ui_bold, Vector2(half, 384), "your best run so far" if game.farthest >= game.best else ("your best run: %d places" if game.road else "your best run: room %d") % (game.best + 1), 36, Color(Art.CREAM, e), true, 8)
	if game.road and game.road.plan.grown > 0.0:
		_where_to(game.road.plan.grown)


## What lies in the case before her, and the key that takes it.
func _find(f: Cases.Find) -> void:
	var box := ground_of(f)
	box.position.x += sin(f.no * TAU * 1.5) * 16.0 * f.no
	offer(box, Arm.named(f.what, f.plus), f.what.tells, _deal(f), clampf((f.up - 14) / 9.0, 0.0, 1.0) * (1.0 - game.lesson.lone))      # while a sign comes on nothing else is said


## The ground on which the words over a case stand. A finger on it takes what is in it (Cases.tapped).
func ground_of(f: Cases.Find) -> Rect2:
	var at: Vector2 = game.on_screen(f.at - Vector2(0, f.higher))
	if Pad.holding == "touch":
		at.y -= LIFT
	if f.hidden:
		at.y -= OVER
	return ground(at, Arm.named(f.what, f.plus), f.what.tells, _deal(f))


## The same for whatever stands there on the floor: its name, what is to be said about it, and the last line (_line).
func ground(at: Vector2, name_: String, tells: String, line: Array) -> Rect2:
	var wide := maxf(maxf(_wide(Art.title_font, name_, 58), _wide(Art.ui_bold, tells, 27)), _line_wide(line)) + 56.0
	var side := maxf(250.0, wide * 0.5 + 16.0) if game.road else 250.0
	at.x = clampf(at.x, side, size.x - side)
	if at.y - 434.0 < card(1).end.y + 12.0:                   # beside what she carries, not over it
		at.x = maxf(at.x, card(1).end.x + 14.0 + wide * 0.5)
	var low := 170.0 if line else 112.0
	return Rect2(at.x - wide * 0.5, at.y - 264.0 - low, wide, low)


## And these words themselves. e: how far they are there, 0 to 1.
func offer(box: Rect2, name_: String, tells: String, line: Array, e: float) -> void:
	var at := Vector2(box.get_center().x, box.position.y)
	plate(box, 0.82 * e)
	_text(Art.title_font, at + Vector2(0, 60), name_, 58, Color(Art.CREAM, e), true, 0)
	_text(Art.ui_bold, at + Vector2(0, 97), tells, 27, Color(Art.CREAM, e), true, 0)
	_line(at + Vector2(0, 144), line, e)


## The last line over a case: what she can do, what it costs, and what is missing.
func _deal(f: Cases.Find) -> Array:
	if f.price == 0:
		return [["key", "take"], ["says", "yours"]] if f.hers and game.road else [["key", "take"]]
	return cost(f.price, "buy", "only one of the two" if f.other else "")


## Such a line for something that has a price. does: what the key does. more: what else she has to know before she pays, whether she can or not.
func cost(price: int, does: String, more := "") -> Array:
	var lacks: int = price - game.road.gold.purse.has
	var out := [["price", price, lacks <= 0]] + ([["warns", more]] if more else [])
	return out + [["says", "you need %d more" % lacks]] if lacks > 0 else [["key", does]] + out


## The price alone, on the case she does not stand at. And on the one that has shut: why.
func _tags() -> void:
	for f: Cases.Find in game.road.finds:
		if f.room.index != game.here or f.price == 0:
			continue
		var at: Vector2 = game.on_screen(f.at)
		if f.shut > 30:
			if absf(game.hero.pos.x - f.at.x) < Cases.TOUCH and absf(game.hero.pos.y - f.at.y) < 1.6:
				_note(at + Vector2(0, -196.0), "you took the other one", 27, clampf((f.shut - 30) / 10.0, 0.0, 1.0))
		elif f.shut < 0 and f != game.road.at_hand and f.up > 14:
			tag(at + Vector2(0, -37.0), f.price, clampf((f.up - 14) / 9.0, 0.0, 1.0) * smoothstep(0.6, 1.0, iris))      # not in the dark when the train has left with her


## A price by itself, small. at: the middle of it.
func tag(at: Vector2, price: int, e: float) -> void:
	var purse: Purse = game.road.gold.purse
	var wide := purse.price_wide(self, price, 30)
	plate(Rect2(at.x - wide * 0.5 - 13.0, at.y - 21.0, wide + 26.0, 42.0), 0.82 * e)
	purse.price(self, at + Vector2(-wide * 0.5, 11.0), price, 30, e, purse.has >= price)


## Who that is, small and quiet, over somebody she comes near for the first time. A phone is small: there only the name, and larger.
func _introduces(who: String, people: People) -> void:
	if not people.drawn.has(who) or people.told[who] >= People.TOLD:
		return
	var t := float(people.told[who])
	var e := smoothstep(0.0, 14.0, t) * smoothstep(0.0, 24.0, People.TOLD - t) * smoothstep(0.6, 1.0, iris)      # not in the dark when she has gone on
	if game.road and who == "kuri":
		e *= 1.0 - maxf(game.road.forge.shown, game.road.forge.choice.shown)
	if who == "nagi":
		e *= 1.0 - game.bar.talks()
	if game.road and who == "momo":
		e *= 1.0 - game.road.boiler.talks()
	var touch := Pad.holding == "touch"
	var at: Vector2 = game.on_screen(people.drawn[who].position / Art.CELL + Vector2(People.HEAD[who].x, -People.HEAD[who].y))
	at.y -= 8.0 - 6.0 * (1.0 - e)
	_text(Art.title_font, at + Vector2(0, 0.0 if touch else -26.0), People.NAMES[who][0], 70 if touch else 46, Color(Art.CREAM, e), true, 14 if touch else 9)
	if not touch:
		var wide := _wide(Art.ui_bold, People.NAMES[who][1], 25)
		plate(Rect2(at.x - wide * 0.5 - 13.0, at.y - 24.0, wide + 26.0, 34.0), 0.75 * e)      # it may stand on a lamp or on pipes
		_text(Art.ui_bold, at, People.NAMES[who][1], 25, Color(Art.CREAM, e), true, 0)


## Under a sign that has just come on: what she can do now, and how. In the style of the words over a case. If she cannot see it yet they stand at the side
## of the picture where it hangs.
const HOW := {"slide": {"keys": ["S", "while you run"], "pad": ["DOWN", "while you run"], "touch": ["", "pull the stick down quickly while you run"]}}

func _teaches(l: Lesson) -> void:
	var name: String = Lesson.NAMES[l.by.move]
	var how: Array = HOW[l.by.move][Pad.holding]
	var e := l.said * l.said * (3.0 - 2.0 * l.said) * (1.0 - port_shown)      # a teleporter has words of its own
	var mid: Vector2 = game.on_screen(l.drawn(l.by))
	var at := Vector2(mid.x, game.on_screen(l.by.at + Vector2(0, Lesson.ROUND)).y + 26.0 - 10.0 * (1.0 - e))
	var kw := maxf(_wide(Art.ui_bold, how[0], 34) + 26.0, 48.0) + 12.0 if how[0] else 0.0
	var line := kw + _wide(Art.ui_bold, how[1], 31)
	var wide := maxf(_wide(Art.title_font, name, 66), line) + 60.0
	var touch := Pad.holding == "touch"
	if touch:                                                 # under it are the buttons: beside it, towards the middle
		if l.said < 0.1 or beside == 0.0:
			beside = 1.0 if mid.x < size.x * 0.5 else -1.0
		at = Vector2(mid.x + beside * (at.y - mid.y + wide * 0.5), mid.y - 104.0)
	at.x = clampf(at.x, wide * 0.5 + 40.0, size.x - wide * 0.5 - 40.0)
	if touch:                                                 # and over them, as far as it reaches to where they are
		at.y -= maxf(at.y + 134.0 - BUTTONS.y, 0.0) * smoothstep(-90.0, 0.0, at.x + wide * 0.5 - (size.x - BUTTONS.x))
	plate(Rect2(at.x - wide * 0.5, at.y, wide, 134.0), 0.82 * e)
	_text(Art.title_font, at + Vector2(0, 62), name, 66, Color(Art.CREAM, e), true, 0)
	if how[0]:
		_key(Vector2(at.x - line * 0.5, at.y + 107.0), how[0], e, 34)
	_text(Art.ui_bold, Vector2(at.x - line * 0.5 + kw, at.y + 108.0), how[1], 31, Color(Art.CREAM, e), false, 0)


## One line of such words, piece by piece: ["key", what it does] for the key that takes a weapon, uses a teleporter and asks the smith, ["price", how much,
## whether she has it], ["says", something] or ["warns", something she must not miss]. at: the middle of it. On a phone only the page of a district has a
## button for that key. Elsewhere one taps these words, and there one can.
func _line(at: Vector2, line: Array, e: float) -> void:
	var x := at.x - _line_wide(line) * 0.5
	for q: Array in line:
		if q[0] == "key":
			var kw := _key(Vector2(x, at.y), _use(), e)
			_text(Art.ui_bold, Vector2(x + kw + 9.0, at.y + 1.0), q[1], 29, Color(Art.CREAM, e), false, 0)
		elif q[0] == "price":
			(game.road.gold.purse as Purse).price(self, Vector2(x, at.y + 5.0), q[1], 38, e, q[2])
		else:
			_text(Art.ui_bold, Vector2(x, at.y + 1.0), q[1], 29, Color(Art.CREAM if q[0] == "warns" else Purse.SHORT, e), false, 0)
		x += _piece_wide(q) + 22.0


func _line_wide(line: Array) -> float:
	return line.reduce(func(sum: float, q: Array) -> float: return sum + 22.0 + _piece_wide(q), -22.0)


func _piece_wide(q: Array) -> float:
	match q[0]:
		"key": return maxf(_wide(Art.ui_bold, _use(), 26) + 20.0, 36.0) + 9.0 + _wide(Art.ui_bold, q[1], 29)
		"price": return (game.road.gold.purse as Purse).price_wide(self, q[1], 38)
	return _wide(Art.ui_bold, q[1], 29)


func _use() -> String:
	return {"keys": "E", "pad": "Y", "touch": "USE" if game.road else "TAP"}[Pad.holding]


## The teleporter she stands in: where it leads, and the key.
func _teleporter(p: Ports.Port, e: float) -> void:
	var at: Vector2 = game.on_screen(p.at)
	var ports: Ports = game.road.ports
	var alone: bool = ports.others(p).is_empty()
	var tells := "find others, and you can go to them from here" if alone else "to every other one you have found"
	if Pad.holding == "touch":
		at.y -= LIFT * 0.6
	at.x = clampf(at.x, 250.0, size.x - 250.0) + sin(ports.nod * TAU * 1.5) * 16.0 * ports.nod
	at.y = maxf(at.y - 505.0, 24.0)
	var wide := maxf(_wide(Art.title_font, "TELEPORTER", 58), _wide(Art.ui_bold, tells, 27)) + 56.0
	plate(Rect2(at.x - wide * 0.5, at.y, wide, 112.0 if alone else 170.0), 0.82 * e)
	_text(Art.title_font, at + Vector2(0, 60), "TELEPORTER", 58, Color(Art.CREAM, e), true, 0)
	_text(Art.ui_bold, at + Vector2(0, 97), tells, 27, Color(Art.CREAM, e), true, 0)
	if not alone:
		_line(at + Vector2(0, 144), [["key", "open the map"]], e)


const UNDER := [Vector2(850, 66), Vector2(892, 31), Vector2(978, 31)]      ## the words under the open map: how far down, and how large. A name, what there is, what to do
const TAP := "tap a teleporter to go there, or beside the map to stay"
var words := []                       ## what the open map says about it

## The map in the middle of the picture, and the teleporter she would go to.
func _where_to(e: float) -> void:
	var ports: Ports = game.road.ports
	var plan: SmallMap = game.road.plan
	draw_rect(Rect2(Vector2.ZERO, size), Color(Art.INK, 0.96 * e))       # the place can still be felt, but nothing in it looks like a mark of the map
	plan.draw(self)
	var half := plan.middle(self)
	var shown := clampf(e * 2.0 - 1.0, 0.0, 1.0)
	if shown == 0.0 or ports.chosen == null:
		return
	_text(Art.title_font, Vector2(half, 150), "WHERE TO?", 92, Color(Art.CREAM, shown), true, 0)
	if ports.choosing or words.is_empty():                               # while it closes they stay as they were
		words = ports.about(ports.chosen)
	var low := plan.under(self)
	_text(Art.title_font, Vector2(low, UNDER[0].x), words[0], int(UNDER[0].y), Color(Art.CREAM, shown), true, 0)
	_text(Art.ui_bold, Vector2(low, UNDER[1].x), words[1], int(UNDER[1].y), Color(Art.CREAM, shown), true, 0)
	var row: Array = {"keys": [["W", "A", "S", "D", "choose"], ["E", "go there"], ["K", "stay here"]], "pad": [["STICK", "choose"], ["A", "go there"], ["B", "stay here"]], "touch": []}[Pad.holding]
	if row:
		_row(row, low, UNDER[2].x, shown)
	else:
		_text(Art.ui_bold, Vector2(low, UNDER[2].x), TAP, int(UNDER[2].y), Color(Art.CREAM, shown), true, 0)




func _title(half: float, e: float) -> void:
	var up := -14.0 * (1.0 - e)
	var x := half + 190.0
	_text(Art.title_font, Vector2(x, 330 + up), "DEAD SOLS", 196, Color(Art.CREAM, e), true, 16)
	var w := _wide(Art.title_font, "DEAD SOLS", 196)
	draw_rect(Rect2(x - w * 0.5 - 2, 350 + up, w + 4, 11), Color(Art.INK, e))
	draw_rect(Rect2(x - w * 0.5, 352 + up, w, 7), Color(RED, e))
	var rows := keys(Pad.holding)
	for i in rows.size():
		_row(rows[i], half, 970.0 + i * 62.0, e)


## What the beginning says about her keys. holding: see Pad.
func keys(holding: String) -> Array:
	var rows: Array = {
		"keys": [[["A", "D", "run"], ["SPACE", "jump, twice"], ["S", "slide, while you run"], ["K", "dodge through"], ["F", "heal"]],
			[["J", "strike"], ["S", "J", "slam, in the air"], ["L", "shoot"], ["1 – 9", "another weapon"]]],
		"pad": [[["STICK", "run"], ["A", "jump, twice"], ["DOWN", "slide, while you run"], ["B", "dodge through"], ["LB", "heal"]],
			[["X", "strike"], ["DOWN", "X", "slam, in the air"], ["RT", "shoot"], ["LT", "another sword"], ["R3", "another gun"]]],
		"touch": [],
	}[holding]
	if rows and not Moves.has("slide"):                             # what she has yet to earn is not among her keys
		rows[0] = rows[0].filter(func(r: Array) -> bool: return not (r[-1] as String).begins_with("slide"))
	if game.road and rows.size() > 1:                               # there other weapons have to be found
		rows[1] = rows[1].slice(0, 3) + [["E" if holding == "keys" else "Y", "buy, drink, upgrade, teleport"]]
	return rows


## One line of keys and what they do, in the middle of the picture. dark: with a dark ground behind it, where there is a lot to be seen.
func _row(row: Array, half: float, y: float, e: float, dark := 0.0) -> void:
	var wide := -44.0
	for r: Array in row:
		for i in r.size() - 1:
			wide += maxf(_wide(Art.ui_bold, r[i], 26) + 20.0, 36.0) + 5.0
		wide += 7.0 + _wide(Art.ui_bold, r[r.size() - 1], 29) + 44.0
	if dark > 0.0:
		plate(Rect2(half - wide * 0.5 - 20.0, y - 38.0, wide + 40.0, 60.0), dark * e)
	var bx := half - wide * 0.5
	for r: Array in row:
		for i in r.size() - 1:
			bx += _key(Vector2(bx, y), r[i], e) + 5.0
		var what: String = r[r.size() - 1]
		_text(Art.ui_bold, Vector2(bx + 7, y + 1.0), what, 29, Color(Art.CREAM, e), false, 0 if dark > 0.0 else 7)
		bx += 7.0 + _wide(Art.ui_bold, what, 29) + 44.0
