class_name Hud
extends Control
## Small on purpose. Life is five round lamps; everything else stays out of the picture.

const LAMPS := 5
const RED := Color("b9433a")
const DIM := Color("22302d")
const LIFT := 210.0                   ## on a phone the words over a case stand so much higher: further down lie the buttons

var game: Node
var iris := 0.0                 ## 0 closed, 1 open
var iris_goal := 1.0
var intro := 1.0
var began := INF                       ## where she stood at first: the words of the beginning go when she walks away from there
var moved := false
var veil := ColorRect.new()
var clear_shown := 0.0
var rest_shown := 0.0           ## that life and flasks are full again
var arrived := ""                     ## and the district she has come to, if that is why
var arms_shown := [0.0, 0.0]    ## the cards of her sword and her gun jump when she takes up another one
var pictures := {}              ## of the weapons on them: name -> [the picture, half its size]
var said_more := ""             ## and a smaller line under it
var pop := PackedFloat32Array([0, 0, 0, 0, 0])      ## a lamp jumps when it is hit
var life_last := 100.0
var said := ""                  ## a short answer to a key such as M
var said_left := 0.0


func _ready() -> void:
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


## What she has just taken up, and what is special about it.
func tell(a: Arm) -> void:
	said = a.title
	said_more = a.tells
	said_left = 3.4


func show_rest() -> void:
	rest_shown = 3.2
	arrived = ""


## The train has brought her on: every district begins in the same station, so the picture says which one it is.
func show_arrival(n: int) -> void:
	show_rest()
	arrived = "DISTRICT %d" % n


## She carries something else now.
func show_arms(gun: bool) -> void:
	arms_shown[int(gun)] = 1.0


func _process(delta: float) -> void:
	iris = move_toward(iris, iris_goal, delta * (1.1 if iris_goal > 0.0 else 2.2))
	var h: Hero = game.hero
	if began == INF:
		began = h.pos.x
	if absf(h.pos.x - began) > 5.0:
		moved = true
	intro = move_toward(intro, 0.0 if moved else 1.0, delta * 1.6)
	rest_shown = maxf(rest_shown - delta * (clampf(iris, 0.3, 1.0) if arrived else 1.0), 0.0)
	for i in 2:
		arms_shown[i] = move_toward(arms_shown[i], 0.0, delta * 2.6)
	said_left = maxf(said_left - delta, 0.0)
	var quiet: bool = game.fought and game.left_in(game.here) == 0 and game.clear_time > 45 and game.clear_time < 210 and game.ending == 0
	clear_shown = move_toward(clear_shown, 1.0 if quiet else 0.0, delta * 2.4)
	for i in LAMPS:
		if h.hp < life_last and h.hp < (i + 1) * 20.0 and life_last > i * 20.0:
			pop[i] = 1.0
		pop[i] = move_toward(pop[i], 0.0, delta * 3.2)
	life_last = h.hp
	var m := veil.material as ShaderMaterial
	m.set_shader_parameter("centre", game.on_screen(h.position / Art.CELL + Vector2(0, -1.1)) / size)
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
	draw_set_transform(box.get_center() - Vector2(0, 0 if loads.is_empty() else 7), way.angle(), Vector2(k, k))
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


func _draw() -> void:
	var h: Hero = game.hero
	for i in LAMPS:
		var full := clampf((h.hp - i * 20.0) / 20.0, 0.0, 1.0)
		var shown := clampf((h.hp_shown - i * 20.0) / 20.0, 0.0, 1.0)
		var jump := sin(pop[i] * PI * 3.0) * pop[i]
		_lamp(Vector2(52 + i * 47, 52 - jump * 7.0), 16.0 * (1.0 + 0.22 * pop[i]), full, shown)
	for i in 2:
		_capsule(Vector2(52 + LAMPS * 47 + 6 + i * 27, 52), i < h.flasks)
	_card(0, h.sword)
	if h.gun:
		_card(1, h.gun)
	# which room it is, and who is left in it
	var edge := size.x - 48.0
	var where := "ROOM %d" % (game.here + 1)
	var tw := _wide(Art.ui_bold, where, 30)
	var low := 52.0
	if game.road:                                                   # in a district the map says where she is
		tw = -20.0
		low += game.road.plan.draw(self) - 12.0
	else:
		_text(Art.ui_bold, Vector2(edge - tw, 62), where, 30, Art.CREAM, false, 6)
	for i in game.left_in(game.here):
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
		_note(Vector2(half, 302 if arrived else 250), "life and flasks are full again", 38, e)
	elif clear_shown > 0.0:
		var e := ease(clear_shown, 0.4)
		_text(Art.title_font, Vector2(half, 250), "ROOM CLEAR", 84, Color(Art.CREAM, e), true, 12)
		if game.cleared.get(game.here, false):
			_note(Vector2(half, 302), "one flask is full again", 30, e)
	if game.road and game.road.at_hand and h.state != Hero.S.DEAD:
		_find(game.road.at_hand)
		said_left = minf(said_left, 0.25)                    # one name at a time: the one she has taken makes room
	if said_left > 0.0 and said_more != "":
		var e := clampf(said_left * 4.0, 0.0, 1.0)
		var wide := maxf(_wide(Art.title_font, said, 66), _wide(Art.ui_bold, said_more, 31)) + 60.0
		var up := 72.0 if intro > 0.0 else 0.0                       # over the keys, as long as they are shown
		plate(Rect2(half - wide * 0.5, 874.0 - up, wide, 122.0), 0.72 * e)      # under the floor she stands on
		_text(Art.title_font, Vector2(half, 938 - up), said, 66, Color(Art.CREAM, e), true, 0)
		_text(Art.ui_bold, Vector2(half, 976 - up), said_more, 31, Color(Art.CREAM, e), true, 0)
	elif said_left > 0.0:
		_text(Art.ui_bold, Vector2(half, size.y - 40), said, 34, Color(Art.CREAM, clampf(said_left * 4.0, 0.0, 1.0)), true, 8)
	if is_instance_valid(h.target) and h.cuts_done < 3:             # until it has been learned
		var key: String = {"keys": "J", "pad": "X", "touch": "STRIKE"}[Pad.holding]
		var at: Vector2 = game.on_screen(h.target.middle())
		_key(at - Vector2(maxf(_wide(Art.ui_bold, key, 26) + 20.0, 36.0) * 0.5, 82.0), key, 1.0)
	if h.state == Hero.S.DEAD and game.ending < 130:
		var e := clampf((130 - game.ending) / 22.0, 0, 1)
		var n: int = game.farthest + 1
		var what := ("%d PLACE" if n == 1 else "%d PLACES") if game.road else "ROOM %d"
		_text(Art.title_font, Vector2(half, 330), what % n, 170, Color(Art.CREAM, e), true, 16)
		_text(Art.ui_bold, Vector2(half, 384), "your best run so far" if game.farthest >= game.best else ("your best run: %d places" if game.road else "your best run: room %d") % (game.best + 1), 36, Color(Art.CREAM, e), true, 8)


## What lies in the case before her, and the key that takes it.
func _find(f: Road.Find) -> void:
	var at: Vector2 = game.on_screen(f.at)
	if Pad.holding == "touch":
		at.y -= LIFT
	var e := clampf((f.up - 14) / 9.0, 0.0, 1.0)
	at.x = clampf(at.x, 250.0, size.x - 250.0)
	var wide := maxf(_wide(Art.title_font, f.what.title, 58), _wide(Art.ui_bold, f.what.tells, 27)) + 56.0
	plate(Rect2(at.x - wide * 0.5, at.y - 434.0, wide, 170.0), 0.82 * e)
	_text(Art.title_font, at + Vector2(0, -374), f.what.title, 58, Color(Art.CREAM, e), true, 0)
	_text(Art.ui_bold, at + Vector2(0, -337), f.what.tells, 27, Color(Art.CREAM, e), true, 0)
	var key: String = {"keys": "E", "pad": "Y", "touch": "TAKE"}[Pad.holding]
	var more := "" if Pad.holding == "touch" else "take"
	var kw := maxf(_wide(Art.ui_bold, key, 26) + 20.0, 36.0)
	var x := at.x - (kw + (9.0 + _wide(Art.ui_bold, more, 29) if more else 0.0)) * 0.5
	_key(Vector2(x, at.y - 290), key, e)
	if more:
		_text(Art.ui_bold, Vector2(x + kw + 9.0, at.y - 289), more, 29, Color(Art.CREAM, e), false, 0)


func _title(half: float, e: float) -> void:
	var up := -14.0 * (1.0 - e)
	var x := half + 190.0
	_text(Art.title_font, Vector2(x, 330 + up), "DEAD SOLS", 196, Color(Art.CREAM, e), true, 16)
	var w := _wide(Art.title_font, "DEAD SOLS", 196)
	draw_rect(Rect2(x - w * 0.5 - 2, 350 + up, w + 4, 11), Color(Art.INK, e))
	draw_rect(Rect2(x - w * 0.5, 352 + up, w, 7), Color(RED, e))
	var rows: Array = {
		"keys": [[["A", "D", "run"], ["SPACE", "jump, twice"], ["K", "dodge through"], ["F", "drink"]],
			[["J", "strike"], ["S", "J", "slam, in the air"], ["L", "shoot"], ["1 – 9", "another weapon"]]],
		"pad": [[["STICK", "run"], ["A", "jump, twice"], ["B", "dodge through"], ["LB", "drink"]],
			[["X", "strike"], ["DOWN", "X", "slam, in the air"], ["RT", "shoot"], ["LT", "another sword"], ["R3", "another gun"]]],
		"touch": [],
	}[Pad.holding]
	if game.road and rows.size() > 1:                               # there other weapons have to be found
		rows[1] = rows[1].slice(0, 3) + [["E" if Pad.holding == "keys" else "Y", "take what you find"]]
	for i in rows.size():
		_row(rows[i], half, 970.0 + i * 62.0, e)


## One line of keys and what they do, in the middle of the picture.
func _row(row: Array, half: float, y: float, e: float) -> void:
	var wide := -44.0
	for r: Array in row:
		for i in r.size() - 1:
			wide += maxf(_wide(Art.ui_bold, r[i], 26) + 20.0, 36.0) + 5.0
		wide += 7.0 + _wide(Art.ui_bold, r[r.size() - 1], 29) + 44.0
	var bx := half - wide * 0.5
	for r: Array in row:
		for i in r.size() - 1:
			bx += _key(Vector2(bx, y), r[i], e) + 5.0
		var what: String = r[r.size() - 1]
		_text(Art.ui_bold, Vector2(bx + 7, y + 1.0), what, 29, Color(Art.CREAM, e), false, 7)
		bx += 7.0 + _wide(Art.ui_bold, what, 29) + 44.0
