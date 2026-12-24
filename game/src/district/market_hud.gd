class_name MarketHud
extends Hud
## What the market shows: life, her weapons, the gold she has found, and at the end the map of this market with the way she took.

const GOLD := Color("f3c24e")
const PAPER := Color("101a19")
const FINE := 6                           ## pixels a cell of the map has
const TONES := {"o": Color("43605f"), "f": Color("4d6a66"), "i": Color("b59d74"), "b": Color("2c4745"), "#": Color("0d1514"), "=": Color("d8b893")}

var map: ImageTexture
var map_shown := 0.0                      ## 0 not at all, then it comes up
var way_shown := 0.0                      ## how much of her way has been drawn
var gold_shown := 0.0
var gold_pop := 0.0


func open_iris() -> void:
	super()
	map = null
	map_shown = 0.0
	way_shown = 0.0
	gold_shown = 0.0


func _process(delta: float) -> void:
	super(delta)
	if gold_shown < game.gold:
		gold_pop = minf(gold_pop + delta * 9.0, 1.0)
		gold_shown = minf(gold_shown + maxf((game.gold - gold_shown) * 9.0, 40.0) * delta, game.gold)
	gold_pop = maxf(gold_pop - delta * 4.0, 0.0)
	if game.goes:                                                   # she leaves the picture: the iris stays where it is
		(veil.material as ShaderMaterial).set_shader_parameter("centre", Vector2(0.5, 0.5))
	if map:
		map_shown = minf(map_shown + delta * 1.3, 1.0)
		if map_shown >= 1.0:
			way_shown = minf(way_shown + delta / 3.4, 1.0)


func _coin(c: Vector2, r: float) -> void:
	draw_circle(c, r + 3.0, Art.INK, true, -1.0, true)
	draw_circle(c, r, Color("c78d2c"), true, -1.0, true)
	draw_circle(c - Vector2(r, r) * 0.12, r * 0.76, GOLD, true, -1.0, true)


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
	var edge := size.x - 48.0
	var many := str(roundi(gold_shown))
	var big := roundi(34 * (1.0 + 0.16 * gold_pop))
	var tw := _wide(Art.ui_bold, many, big)
	_text(Art.ui_bold, Vector2(edge - tw, 64), many, big, Art.CREAM, false, 6)
	_coin(Vector2(edge - tw - 26, 52), 13.0 * (1.0 + 0.2 * gold_pop))
	var half := size.x * 0.5
	if intro > 0.0:
		_title(half, ease(intro, 0.4))
	if said_left > 0.0 and said_more != "":
		var e := clampf(said_left * 4.0, 0.0, 1.0)
		_text(Art.title_font, Vector2(half, 866), said, 66, Color(Art.CREAM, e), true, 12)
		_text(Art.ui_bold, Vector2(half, 904), said_more, 31, Color(Art.CREAM, e), true, 8)
	elif said_left > 0.0:
		_text(Art.ui_bold, Vector2(half, size.y - 40), said, 34, Color(Art.CREAM, clampf(said_left * 4.0, 0.0, 1.0)), true, 8)
	var key: String = {"keys": "J", "pad": "X", "touch": "STRIKE"}[Pad.holding]
	var chest: Chest = game.chest_near()
	if is_instance_valid(h.target) and h.cuts_done < 3:             # until it has been learned
		_hint(h.target.middle(), key)
	elif chest and game.chests_found < 2:
		_hint(chest.at + Vector2(0, -1.0), key)
	for s: Shutter in game.tall.shutters:
		if s.denies(h.pos):
			_text(Art.ui_bold, game.on_screen(h.pos + Vector2(0, -2.7)), "opens from the other side", 28, Art.CREAM, true, 8)
	if h.state == Hero.S.DEAD and game.ending < 130:
		var e := clampf((130 - game.ending) / 22.0, 0, 1)
		_text(Art.title_font, Vector2(half, 330), "THE MARKET WINS", 150, Color(Art.CREAM, e), true, 16)
		_text(Art.ui_bold, Vector2(half, 384), "the next one is laid out anew", 36, Color(Art.CREAM, e), true, 8)
	if map:
		_map(half)


func _hint(at: Vector2, key: String) -> void:
	_key(game.on_screen(at) - Vector2(maxf(_wide(Art.ui_bold, key, 26) + 20.0, 36.0) * 0.5, 82.0), key, 1.0)


func _title(half: float, e: float) -> void:
	var up := -14.0 * (1.0 - e)
	var x := half + 190.0
	_text(Art.title_font, Vector2(x, 330 + up), "THE MARKET", 176, Color(Art.CREAM, e), true, 16)
	var w := _wide(Art.title_font, "THE MARKET", 176)
	draw_rect(Rect2(x - w * 0.5 - 2, 350 + up, w + 4, 11), Color(Art.INK, e))
	draw_rect(Rect2(x - w * 0.5, 352 + up, w, 7), Color(RED, e))
	_text(Art.ui_bold, Vector2(x, 402 + up), "in plain blocks. Find the train at the other end", 34, Color(Art.CREAM, e), true, 8)
	var rows: Array = {
		"keys": [[["A", "D", "run"], ["SPACE", "jump, twice"], ["S", "take the stairs down"], ["S", "SPACE", "drop through boards"], ["K", "dodge through"]],
			[["J", "strike"], ["S", "J", "slam, in the air"], ["L", "shoot"], ["1 – 9", "another weapon"], ["F", "drink"]]],
		"pad": [[["STICK", "run"], ["A", "jump, twice"], ["DOWN", "take the stairs down"], ["DOWN", "A", "drop through boards"], ["B", "dodge through"]],
			[["X", "strike"], ["DOWN", "X", "slam, in the air"], ["RT", "shoot"], ["LT", "another sword"], ["R3", "another gun"], ["LB", "drink"]]],
		"touch": [],
	}[Pad.holding]
	for i in rows.size():
		_row(rows[i], half, 970.0 + i * 62.0, e)


# ------------------------------------------------------------------ the map at the end
func show_map() -> void:
	var lv: TallLevel = game.tall
	var im := Image.create(lv.w * FINE, lv.h * FINE, false, Image.FORMAT_RGBA8)
	im.fill(TONES["#"])
	for y in lv.h:
		var x := 0
		while x < lv.w:
			var k := y * lv.w + x
			var x1 := x + 1
			while x1 < lv.w and lv.ground[k + x1 - x] == lv.ground[k] and lv.zones[k + x1 - x] == lv.zones[k]:
				x1 += 1
			if lv.ground[k] != 1:
				im.fill_rect(Rect2i(x * FINE, y * FINE, (x1 - x) * FINE, FINE), TONES["ofib"[lv.zones[k]]])
				if lv.ground[k] == 2:
					im.fill_rect(Rect2i(x * FINE, y * FINE, (x1 - x) * FINE, 2), TONES["="])
			x = x1
	for cx: int in lv.still.slants:                                 # stairs and slopes
		for s: Array in lv.still.slants[cx]:
			for k in FINE:
				var y := Level._high(s, cx + (k + 0.5) / FINE)
				var from := roundi(y * FINE)
				im.fill_rect(Rect2i(cx * FINE + k, from, 1, 2 if s[4] else maxi(roundi(ceilf(y)) * FINE - from, 1)), TONES["="] if s[4] else TONES["#"])
	map = ImageTexture.create_from_image(im)


func _map(half: float) -> void:
	var e := ease(map_shown, 0.4)
	var lv: TallLevel = game.tall
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.05, 0.05, 0.80 * e))
	var k := minf((size.x - 220.0) / lv.w, 8.4)                     # pixels for a cell
	var wide := Vector2(lv.w, lv.h) * k
	var at := Vector2(half - wide.x * 0.5, 392.0 - 18.0 * (1.0 - e))
	_text(Art.title_font, Vector2(half, 196), "ON TO THE NEXT PLACE", 128, Color(Art.CREAM, e), true, 14)
	var secs := int(game.clock_ticks / 60.0)
	_text(Art.ui_bold, Vector2(half, 262), "%d:%02d minutes      %d of %d chests      %d enemies beaten" % [secs / 60, secs % 60, game.chests_found, lv.chests.size(), game.beaten], 36, Color(Art.CREAM, e), true, 8)
	draw_rect(Rect2(at, wide).grow(9.0), Color(Art.INK, e))
	draw_rect(Rect2(at, wide).grow(5.0), Color(PAPER, e))
	draw_texture_rect(map, Rect2(at, wide), false, Color(1, 1, 1, e))
	for l in lv.lifts:
		draw_line(at + Vector2((l.x0 + l.x1 + 1) * 0.5, l.top) * k, at + Vector2((l.x0 + l.x1 + 1) * 0.5, l.foot) * k, Color(Art.CREAM, 0.55 * e), 3.0, true)
	for s in lv.shutters:
		draw_rect(Rect2(at + Vector2((s.x0 + s.x1 + 1) * 0.5 - 0.4, s.foot - 4) * k, Vector2(0.8, 4) * k), Color(GOLD if s.gone else Color("7b3029"), e))
	for c in lv.chests:
		var p := at + (c.at + Vector2(0, -1.1)) * k
		if c.open:
			draw_circle(p, 6.5, Color(Art.INK, e), true, -1.0, true)
			draw_circle(p, 4.6, Color(GOLD, e), true, -1.0, true)
		else:
			draw_circle(p, 5.0, Color(GOLD, e), false, 2.0, true)
	var way: PackedVector2Array = game.trail                        # her way, as a red line
	if way.size() > 2 and way_shown > 0.0:
		var n := maxi(int(way.size() * way_shown), 2)
		var pts := PackedVector2Array()
		for i in n:
			pts.append(at + (way[i] + Vector2(0, -0.9)) * k)
		draw_polyline(pts, Color(Art.INK, 0.7 * e), 8.0, true)
		draw_polyline(pts, Color(Color("e0503f"), e), 4.4, true)
		draw_circle(pts[0], 8.0, Color(Art.CREAM, e), true, -1.0, true)
		draw_circle(pts[-1], 8.0, Color(Color("e0503f"), e), true, -1.0, true)
	if way_shown >= 1.0:
		var key: String = {"keys": "J", "pad": "X", "touch": "STRIKE"}[Pad.holding]
		var more := "another market"
		var w := _wide(Art.ui_bold, key, 30) + 24.0 + 14.0 + _wide(Art.ui_bold, more, 36)
		var y := at.y + wide.y + 92.0
		var kw := _key(Vector2(half - w * 0.5, y), key, e, 30)
		_text(Art.ui_bold, Vector2(half - w * 0.5 + kw + 14.0, y + 2.0), more, 36, Color(Art.CREAM, e), false, 8)
