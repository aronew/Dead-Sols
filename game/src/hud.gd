class_name Hud
extends Control
## Small on purpose. Life is five round lamps; everything else stays out of the picture.

const LAMPS := 5
const RED := Color("b9433a")
const DIM := Color("22302d")

var game: Node
var iris := 0.0                 ## 0 closed, 1 open
var iris_goal := 1.0
var intro := 1.0
var moved := false
var veil := ColorRect.new()
var clear_shown := 0.0
var ask := 0.0                  ## the prompt at the clock
var hour_shown := 0.0           ## the new time of day in big letters, for a moment
var by_clock := false           ## it was the clock that changed it
var pop := PackedFloat32Array([0, 0, 0, 0, 0])      ## a lamp jumps when it is hit
var life_last := 100.0
var said := ""                  ## a short answer to a key such as M
var said_left := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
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
	said_left = 1.6


func show_hour(turned: bool) -> void:
	hour_shown = 3.2
	by_clock = turned


func _process(delta: float) -> void:
	iris = move_toward(iris, iris_goal, delta * (1.1 if iris_goal > 0.0 else 2.2))
	var h: Hero = game.hero
	if h.pos.x > 9.0 or not game.hour == 1:
		moved = true
	intro = move_toward(intro, 0.0 if moved else 1.0, delta * 1.6)
	hour_shown = maxf(hour_shown - delta, 0.0)
	said_left = maxf(said_left - delta, 0.0)
	var quiet: bool = game.fought and game.left_in(game.here) == 0 and game.clear_time > 45 and game.clear_time < 210 and not game.clock_near and game.ending == 0
	clear_shown = move_toward(clear_shown, 1.0 if quiet else 0.0, delta * 2.4)
	ask = move_toward(ask, 1.0 if game.clock_near else 0.0, delta * 6.0)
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
func _key(at: Vector2, t: String, a: float) -> float:
	var w := maxf(_wide(Art.ui_bold, t, 26) + 20.0, 36.0)
	var box := StyleBoxFlat.new()
	box.bg_color = Color(Art.CREAM, a)
	box.border_color = Color(Art.INK, a)
	box.set_border_width_all(3)
	box.set_corner_radius_all(7)
	box.border_width_bottom = 6
	draw_style_box(box, Rect2(at.x, at.y - 28, w, 41))
	_text(Art.ui_bold, Vector2(at.x + w * 0.5, at.y), t, 26, Color(Art.INK, a), true, 0)
	return w


func _draw() -> void:
	var h: Hero = game.hero
	for i in LAMPS:
		var full := clampf((h.hp - i * 20.0) / 20.0, 0.0, 1.0)
		var shown := clampf((h.hp_shown - i * 20.0) / 20.0, 0.0, 1.0)
		var jump := sin(pop[i] * PI * 3.0) * pop[i]
		_lamp(Vector2(52 + i * 47, 52 - jump * 7.0), 16.0 * (1.0 + 0.22 * pop[i]), full, shown)
	for i in 2:
		_capsule(Vector2(52 + LAMPS * 47 + 6 + i * 27, 52), i < h.flasks)
	# the time, and what is left of it
	var edge := size.x - 48.0
	var clock: String = _time(game.clock_time)
	var tw := _wide(Art.title_font, "00:00", 46)
	_text(Art.title_font, Vector2(edge - tw, 68), clock, 46, Art.CREAM, false, 7)
	for i in game.left_in(game.here):
		var p := Vector2(edge - tw - 26 - i * 21, 52)
		draw_circle(p, 8.0, Art.INK, true, -1.0, true)
		draw_circle(p, 5.2, RED, true, -1.0, true)
	if game.here > 0:
		var where := "ROOM %d" % (game.here + 1)
		_text(Art.ui_bold, Vector2(edge - _wide(Art.ui_bold, where, 26), 102), where, 26, Art.CREAM, false, 6)
	var half := size.x * 0.5
	if intro > 0.0:
		_title(half, ease(intro, 0.4))
	if hour_shown > 0.0:
		var e := clampf(hour_shown * 2.0, 0.0, 1.0) * clampf((3.2 - hour_shown) * 5.0, 0.0, 1.0)
		var title := (game.hours.title() as String).to_upper()
		if by_clock:
			var x := clampf(game.on_screen(game.clock_face).x - 460.0, 300.0, half)      # beside the clock, not on it
			_text(Art.title_font, Vector2(x, 318), clock, 190, Color(Art.CREAM, e), true, 16)
			_text(Art.ui_bold, Vector2(x, 372), title, 40, Color(Art.CREAM, e), true, 8)
		else:
			_text(Art.title_font, Vector2(half, 318), title, 170, Color(Art.CREAM, e), true, 16)
			_text(Art.ui_bold, Vector2(half, 368), "life and flasks are full again", 34, Color(Art.CREAM, e), true, 8)
	elif clear_shown > 0.0:
		var e := ease(clear_shown, 0.4)
		_text(Art.title_font, Vector2(half, 250), "ROOM CLEAR", 84, Color(Art.CREAM, e), true, 12)
		if game.cleared.get(game.here, false):
			_text(Art.ui_bold, Vector2(half, 294), "one flask is full again", 30, Color(Art.CREAM, e), true, 8)
	if said_left > 0.0:
		_text(Art.ui_bold, Vector2(half, size.y - 40), said, 34, Color(Art.CREAM, clampf(said_left * 4.0, 0.0, 1.0)), true, 8)
	if ask > 0.0:
		var key: String = {"keys": "E", "pad": "Y", "touch": "TURN"}[Pad.holding]
		var what := "set the clock forward"
		var full_w := maxf(_wide(Art.ui_bold, key, 26) + 20.0, 36.0) + 12.0 + _wide(Art.ui_bold, what, 32)
		var mid: Vector2 = game.on_screen(h.position / Art.CELL + Vector2(0, -2.95)) + Vector2(0, 10 * (1.0 - ask) + 2.5 * sin(Time.get_ticks_msec() * 0.004))
		var x := clampf(mid.x - full_w * 0.5, 40.0, size.x - 40.0 - full_w)
		var w := _key(Vector2(x, mid.y), key, ask)
		_text(Art.ui_bold, Vector2(x + w + 12, mid.y + 2), what, 32, Color(Art.CREAM, ask), false, 8)
	if is_instance_valid(h.target) and h.cuts_done < 3:             # until it has been learned
		var key: String = {"keys": "J", "pad": "X", "touch": "STRIKE"}[Pad.holding]
		var at: Vector2 = game.on_screen(h.target.middle())
		_key(at - Vector2(maxf(_wide(Art.ui_bold, key, 26) + 20.0, 36.0) * 0.5, 82.0), key, 1.0)
	if h.state == Hero.S.DEAD and game.ending < 130:
		var e := clampf((130 - game.ending) / 22.0, 0, 1)
		_text(Art.title_font, Vector2(half, 330), "ROOM %d" % (game.farthest + 1), 170, Color(Art.CREAM, e), true, 16)
		_text(Art.ui_bold, Vector2(half, 384), "your best run so far" if game.farthest >= game.best else "your best run: room %d" % (game.best + 1), 36, Color(Art.CREAM, e), true, 8)


func _title(half: float, e: float) -> void:
	var up := -14.0 * (1.0 - e)
	var x := half + 190.0
	_text(Art.title_font, Vector2(x, 330 + up), "DEAD SOLS", 196, Color(Art.CREAM, e), true, 16)
	var w := _wide(Art.title_font, "DEAD SOLS", 196)
	draw_rect(Rect2(x - w * 0.5 - 2, 350 + up, w + 4, 11), Color(Art.INK, e))
	draw_rect(Rect2(x - w * 0.5, 352 + up, w, 7), Color(RED, e))
	_text(Art.ui_bold, Vector2(x, 404 + up), "every clock in the city stopped at ten past five", 35, Color(Art.CREAM, e), true, 8)
	var rows: Array = {
		"keys": [["A", "D", "run"], ["SPACE", "jump, twice"], ["J", "strike"], ["K", "dodge through"], ["S", "J", "slam, in the air"], ["F", "drink"]],
		"pad": [["STICK", "run"], ["A", "jump, twice"], ["X", "strike"], ["B", "dodge through"], ["DOWN", "X", "slam, in the air"], ["LB", "drink"]],
		"touch": [],
	}[Pad.holding]
	var wide := -44.0
	for r: Array in rows:
		for i in r.size() - 1:
			wide += maxf(_wide(Art.ui_bold, r[i], 26) + 20.0, 36.0) + 5.0
		wide += 7.0 + _wide(Art.ui_bold, r[r.size() - 1], 29) + 44.0
	var bx := half - wide * 0.5
	for r: Array in rows:
		for i in r.size() - 1:
			bx += _key(Vector2(bx, 1026), r[i], e) + 5.0
		var what: String = r[r.size() - 1]
		_text(Art.ui_bold, Vector2(bx + 7, 1027), what, 29, Color(Art.CREAM, e), false, 7)
		bx += 7.0 + _wide(Art.ui_bold, what, 29) + 44.0


func _time(t: float) -> String:
	var m := roundi(fposmod(t, 24.0) * 60.0)
	return "%d:%02d" % [(m / 60) % 24, m % 60]
