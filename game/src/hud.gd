class_name Hud
extends Control
## Small on purpose. Life is a ruled bar next to a sundial; everything else stays out of the picture.

const ROMAN := ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

var game: Node
var iris := 0.0                 ## 0 closed, 1 open
var iris_goal := 1.0
var intro := 1.0
var moved := false
var veil := ColorRect.new()
var clear_shown := 0.0
var ask := 0.0                  ## the prompt at the dial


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


func _process(delta: float) -> void:
	iris = move_toward(iris, iris_goal, delta * (1.1 if iris_goal > 0.0 else 2.2))
	var h: Hero = game.hero
	if h.pos.x > 9.0 or not game.hour == 1:
		moved = true
	intro = move_toward(intro, 0.0 if moved else 1.0, delta * 1.2)
	clear_shown = move_toward(clear_shown, 1.0 if game.mobs.is_empty() and game.clear_time > 50 and game.clear_time < 330 and not game.dial.near else 0.0, delta * 1.6)
	ask = move_toward(ask, 1.0 if game.dial.near else 0.0, delta * 5.0)
	var m := veil.material as ShaderMaterial
	var c: Vector2 = (h.position + game.actors.position + Vector2(0, -80)) / size
	m.set_shader_parameter("centre", c)
	m.set_shader_parameter("shape", size.x / size.y)
	m.set_shader_parameter("iris", iris * iris)
	m.set_shader_parameter("hurt", game.hurt_flash)
	m.set_shader_parameter("low", clampf(1.0 - h.hp / 35.0, 0.0, 1.0) * (0.5 + 0.2 * sin(Time.get_ticks_msec() * 0.006)))
	queue_redraw()


func _text(f: Font, at: Vector2, t: String, size_: int, col: Color, centre := false, edge := 10) -> void:
	if centre:
		at.x -= f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x * 0.5
	if edge > 0:
		draw_string_outline(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, edge, Color(Art.INK, col.a))
	draw_string(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, col)


func _slab(x: float, y: float, w: float, h: float, col: Color) -> void:
	if w <= 0.5:
		return
	var k := h * 0.45
	draw_colored_polygon(PackedVector2Array([Vector2(x + k, y), Vector2(x + k + w, y), Vector2(x + w, y + h), Vector2(x, y + h)]), col)


func _draw() -> void:
	var h: Hero = game.hero
	# sundial
	var c := Vector2(76, 74)
	draw_circle(c, 34, Art.INK, true, -1.0, true)
	draw_circle(c, 29, Color("2b2f63"), true, -1.0, true)
	draw_arc(c, 25, 0, TAU, 48, Art.GOLD, 2.5, true)
	for i in 12:
		var a := TAU * i / 12.0
		draw_line(c + Vector2.from_angle(a) * 19, c + Vector2.from_angle(a) * 23, Art.GOLD, 2.0, true)
	var sweep := -PI * 0.5 + TAU * (1.0 - h.hp / h.hp_max)
	draw_colored_polygon(PackedVector2Array([c + Vector2.from_angle(sweep) * 19, c + Vector2.from_angle(sweep + 1.9) * 6, c + Vector2.from_angle(sweep - 1.9) * 6]), Art.CREAM)
	# life
	var x := 118.0
	var y := 56.0
	var full := 390.0
	_slab(x - 5, y - 5, full + 12, 32, Art.INK)
	_slab(x, y, full, 22, Color("2a2347"))
	_slab(x, y, full * h.hp_shown / h.hp_max, 22, Color("d8506a"))
	_slab(x, y, full * h.hp / h.hp_max, 22, Art.CREAM if h.hp > 35.0 else Color("ff9a86"))
	for i in range(1, 10):
		var tx := x + full * i / 10.0
		draw_line(Vector2(tx + 3, y + 15), Vector2(tx, y + 22), Color(Art.INK, 0.45), 2.0, true)
	for i in 2:
		var p := Vector2(x + 18 + i * 34, y + 46)
		var d := PackedVector2Array([p + Vector2(0, -13), p + Vector2(10, 0), p + Vector2(0, 13), p + Vector2(-10, 0)])
		draw_colored_polygon(d, Art.GOLD if i < h.flasks else Color("2a2347"))
		d.append(d[0])
		draw_polyline(d, Art.INK, 4.0, true)
	# hour and what is left of it
	var left: int = game.mobs.size()
	var title: String = "Hour " + ROMAN[mini(game.hour, 12)]
	var tw := Art.title_font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
	var plate := maxf(tw, left * 26.0) + 44.0
	var edge := size.x - 68.0
	_slab(edge - plate - 16, 40, plate, 44.0 + (34.0 if left > 0 else 0.0), Art.INK)
	_text(Art.title_font, Vector2(edge - 20 - tw, 74), title, 34, Art.CREAM, false, 0)
	for i in left:
		var p := Vector2(edge - 31 - i * 26, 98)
		var d := PackedVector2Array([p + Vector2(0, -9), p + Vector2(7, 0), p + Vector2(0, 9), p + Vector2(-7, 0)])
		draw_colored_polygon(d, Color("d8506a"))
		d.append(d[0])
		draw_polyline(d, Art.INK, 3.5, true)
	var half := size.x * 0.5
	if intro > 0.0:
		var e := ease(intro, 0.4)
		_text(Art.title_font, Vector2(half + 230, 330 - 16 * (1.0 - e)), "Dead Sols", 150, Color(Art.CREAM, e), true, 26)
		_text(Art.ui_font, Vector2(half + 230, 384 - 16 * (1.0 - e)), "the sun stopped at noon", 38, Color(Art.CREAM, e), true, 12)
		var rows: Array = {
			"keys": [["A  D", "run"], ["Space", "jump, twice"], ["J", "strike"], ["K", "dodge through"], ["S + J", "slam, in the air"], ["F", "drink"]],
			"pad": [["Stick", "run"], ["A", "jump, twice"], ["X", "strike"], ["B", "dodge through"], ["Down + X", "slam, in the air"], ["LB", "drink"]],
			"touch": [],
		}[Pad.holding]
		var bx := half - 760.0
		for r: Array in rows:
			_text(Art.ui_bold, Vector2(bx, 1010), r[0], 32, Color(Art.GOLD, e))
			var w := Art.ui_bold.get_string_size(r[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 32).x
			_text(Art.ui_font, Vector2(bx + w + 14, 1010), r[1], 30, Color(Art.CREAM, e))
			bx += w + 14 + Art.ui_font.get_string_size(r[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x + 52
	if clear_shown > 0.0:
		var e := ease(clear_shown, 0.4)
		_text(Art.title_font, Vector2(half, 300), "The hour is yours", 86, Color(Art.CREAM, e), true, 22)
		_text(Art.ui_font, Vector2(half, 350), "the great dial is awake, to the east", 34, Color(Art.CREAM, e), true, 12)
	if ask > 0.0:
		var key: String = {"keys": "E", "pad": "Y", "touch": "Turn"}[Pad.holding]
		var what := "turn back the hour"
		var kw := maxf(Art.ui_bold.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x + 26.0, 46.0)
		var ww := Art.ui_font.get_string_size(what, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
		var full_w := kw + ww + 58.0
		var mid: Vector2 = h.position + game.actors.position + Vector2(0, -262 + 14 * (1.0 - ask) + 3.0 * sin(Time.get_ticks_msec() * 0.004))
		var left_x := clampf(mid.x - full_w * 0.5, 40.0, size.x - 40.0 - full_w)
		_slab(left_x - 14, mid.y - 34, full_w, 68, Color(Art.INK, ask))
		_slab(left_x + 14, mid.y - 23, kw, 46, Color(Art.GOLD, ask))
		_text(Art.ui_bold, Vector2(left_x + 24 + kw * 0.5, mid.y + 12), key, 34, Color(Art.INK, ask), true, 0)
		_text(Art.ui_font, Vector2(left_x + kw + 42, mid.y + 11), what, 34, Color(Art.CREAM, ask), false, 0)
	if h.state == Hero.S.DEAD and game.ending < 130:
		_text(Art.title_font, Vector2(half, 320), "The day ends", 110, Color(Art.CREAM, clampf((130 - game.ending) / 30.0, 0, 1)), true, 24)
