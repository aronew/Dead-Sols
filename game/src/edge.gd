class_name Edge
extends RefCounted
## How a weapon looks that has been worked on: + and ++. Its shape stays. The light lies on the steel of the finished drawings: for each of them the
## game knows how the weapon lies in it (res://art/edge/edge.json, made by art/weapons/edge/bake.py), and a shader does the rest (edge.gdshaderinc).
## There are three looks, and the way a weapon fights says which one it has (WEARS).

const DIR := "res://art/edge/"
const SHADER := preload("res://src/ink_edge.gdshader")
const SHINE := preload("res://src/edge_shine.gdshader")        ## the same for a weapon that lies or floats somewhere by itself
const PX := 288.0                     ## pixels of a picture of res://art/arms in one cell
const GROW := 12.0                    ## so much paper more around a drawing, in pixels of the stage
## Its colours: the light itself, the colour of it, what lies in its shade, and the pale one around it. air: what a swing leaves in the air for a while,
## for + and for ++: the crescent, its inner half, and one more line along its outer side.
const LOOKS := [
	# LONG: a longer edge, made of light
	{core = "fdf8ff", vivid = "8b3dff", deep = "4a1fa8", pale = "d9c4ff", air = [["fffaea", "c3a2ff", ""], ["d9c4ff", "8b3dff", "fdf8ff"]]},
	# NIGHT: its steel turns dark, with the wave of a tempered blade
	{core = "f2f8ff", vivid = "3f7dff", deep = "161c46", pale = "a9caff", air = [["fffaea", "9dbdf5", ""], ["161c46", "3f7dff", "f2f8ff"]]},
	# TAIL: only its end is lit, and draws a thread behind it
	{core = "fdffe6", vivid = "b4f51c", deep = "3c6b10", pale = "e6ff9e", air = [["fffaea", "d3ee86", ""], ["e6ff9e", "b4f51c", "fdffe6"]]},
]
enum {LONG, NIGHT, TAIL}
## What cuts clean, what is heavy, what is quick.
const WEARS := {"katana": LONG, "long": LONG, "laser": LONG, "giant": NIGHT, "motor": NIGHT, "double": NIGHT, "twin": TAIL, "whip": TAIL, "smg": TAIL}
const TAILS := [Vector2(20, 3.0), Vector2(38, 6.0)]          ## the thread of light at its end, for + and ++: how many ticks long, how wide

static var look := -1                 ## for pictures: all of them have this one (--look=1). -1: each has its own
static var spec := {}
static var map: Texture2D
static var busy := {}                 ## the sets that are just learning: [the set itself, which of its clips are still to come, what covers the weapon in them]


static func read() -> void:
	if spec:
		return
	spec = Art.read_json(DIR + "edge.json")
	map = Art.picture(DIR + "edge.png")


## How far a weapon has been worked on: 0, 1 for +, 2 for ++.
static func of(a: Arm) -> int:
	return a.plus if a else 0


## Which look it has. n: the name of a weapon, or of a picture of it (katana_shut).
static func kind(n: String) -> int:
	return look if look >= 0 else int(WEARS.get(n.get_slice("_", 0), LONG))


## Every drawing of a set learns how the weapon lies in it.
static func learn(who: String) -> void:
	while not learns(who):
		pass


## The same bit by bit, one clip with every call, so that nothing stands still when she has something made (Road.tick). Returns whether all of them know.
static func learns(who: String) -> bool:
	read()
	if not Art.sets.has(who) or not spec.sets.has(who):
		return true
	var set_: Dictionary = Art.sets[who]
	var first: Art.Frame = (set_["idle"] as Art.Clip).frames[0]
	if first.has_meta("knows"):
		return true
	if not busy.has(who) or not is_same(busy[who][0], set_):     # it can have been thrown away and read again
		busy[who] = [set_, spec.sets[who].keys(), {}]
	var n: String = busy[who][1].pop_back()
	var masks: Dictionary = busy[who][2]
	if busy[who][1].is_empty():
		busy.erase(who)
		first.set_meta("knows", true)
	var clip: Art.Clip = set_.get(n)
	if clip:
		var rows: Array = spec.sets[who][n]
		for i in mini(rows.size(), clip.frames.size()):
			var row: Array = rows[i]
			var page := int(row[0])
			var f := clip.frames[i]
			if not masks.has(page):
				masks[page] = Art.picture(DIR + "%s_%d.png" % [who, page])
			var lays: Array = []
			for k in range(1, row.size()):
				var q: Array = row[k]
				var how := Transform2D(Vector2(q[1], q[4]), Vector2(q[2], q[5]), Vector2(q[3], q[6]))
				lays.append(lies(q[0], how))
				var m: Dictionary = spec.maps[q[0]]
				if k == 1 or int(m.shut) in [0, 2, 4, 5]:                 # the point of it, for the thread of light that hangs there
					f.at["light" if k == 1 or not f.at.has("light") else "light2"] = how * Vector2(m.end[0], m.end[1])
			f.set_meta("edge", lays)
			f.set_meta("mask", masks[page])
			f.set_meta("ground", 1.5 if n in spec.stuck.get(who, []) else 1e6)
	return first.has_meta("knows")


## how: from the picture of a weapon, in cells from its grip, x to its tip and y up, to cells from her feet. Returns the way back, from pixels
## of the stage to pixels of the map.
static func lies(plate: String, how := Transform2D(Vector2.RIGHT, Vector2.UP, Vector2.ZERO)) -> Array:
	read()
	var m: Dictionary = spec.maps[plate]
	var inv := Transform2D(how.x * Art.CELL, how.y * Art.CELL, how.origin * Art.CELL).affine_inverse()
	var px: float = spec.px
	var g := Vector2(m.g[0], m.g[1])
	return [Vector4(inv.x.x * px, inv.y.x * px, -inv.x.y * px, -inv.y.y * px), Vector2(inv.origin.x * px, -inv.origin.y * px) + g,
		Vector4(m.r[0], m.r[1], m.r[2], m.r[3]), Vector3(g.x + m.span[0] * px, g.x + m.span[1] * px, m.shut)]


## Where the grip of a weapon is on its map.
static func hilt(plate: String) -> Vector2:
	read()
	return Vector2(spec.maps[plate].g[0], spec.maps[plate].g[1])


## What a swing of it leaves in the air. Nothing if nobody has worked on it.
static func trail(a: Arm) -> Dictionary:
	return air(of(a), kind(a.name)) if a else {}


static func air(p: int, k: int) -> Dictionary:
	if p == 0:
		return {}
	var c: Array = LOOKS[k].air[p - 1]
	return {fill = Color(c[0] as String), tone = Color(c[1] as String), rim = Color(c[2] as String) if c[2] else Color.TRANSPARENT,
		wave = 0.17 if k == NIGHT and p > 1 else 0.0, stays = (1.35 if p == 1 else 1.9) if k == TAIL else 1.0}


## The light of a shot. With + it stays what it was, and only its inner half has a colour, like a swing. With ++ all of it has.
static func flash(a: Arm, plain: Color) -> Color:
	return hue(kind(a.name), "vivid") if of(a) > 1 else plain


static func inside(a: Arm) -> Color:
	return hue(kind(a.name), "vivid") if of(a) == 1 else Color.TRANSPARENT


## The same for the thin rim of a beam, which has no inner half.
static func rim(a: Arm, plain: Color) -> Color:
	var k := kind(a.name)
	return hue(k, "vivid") if of(a) > 1 else (Color(LOOKS[k].air[0][1] as String) if of(a) == 1 else plain)


## The same in single colours, for what is drawn by the game itself: the plates of the whip.
static func steel(plus: int, k: int) -> Color:
	return Color("4a5590") if plus > 1 and k == NIGHT else Color.WHITE


static func line(plus: int, k: int) -> Color:
	return hue(k, "core" if plus > 1 and k == NIGHT else "vivid")


static func halo(k: int) -> Array[Color]:
	if k == TAIL:
		return []
	return [hue(k, "vivid"), hue(k, "core" if k == NIGHT else "pale")]


## The thread of light at the end of it. What hangs on her back has none: its light would be one more line behind her. A gun is held out before her,
## so its thread is short and leans back over it.
static func thread(t: Lightline, plus: int, a: Arm) -> void:
	var k := kind(a.name)
	var on := plus > 0 and k == TAIL
	t.long = int(TAILS[plus - 1].x * (0.5 if a.is_gun else 1.0)) if on else 0
	t.leans = 0.018 if a.is_gun else 0.007
	if on:
		t.wide = TAILS[plus - 1].y
		t.fill = hue(k, "core")
		t.tone = hue(k, "vivid")


static func hue(k: int, n: String) -> Color:
	return Color(LOOKS[k][n] as String)


## beside: the look of a second weapon in the same drawing.
static func colours(m: ShaderMaterial, plus: int, k: int, beside := LONG) -> void:
	read()
	m.set_shader_parameter("edge_map", map)
	m.set_shader_parameter("plus", plus)
	m.set_shader_parameter("look", k)
	m.set_shader_parameter("look2", beside)
	for n: String in ["core", "vivid", "deep", "pale"]:
		m.set_shader_parameter("e_" + n, hue(k, n))
		m.set_shader_parameter("e_" + n + "2", hue(beside, n))


static func dress(m: ShaderMaterial, lays: Array) -> void:
	m.set_shader_parameter("lays", mini(lays.size(), 2))
	if lays.is_empty():
		return
	var a: Array = lays[0]
	var b: Array = lays[mini(1, lays.size() - 1)]
	m.set_shader_parameter("lay_m", [a[0], b[0]])
	m.set_shader_parameter("lay_t", PackedVector2Array([a[1], b[1]]))
	m.set_shader_parameter("lay_r", [a[2], b[2]])
	m.set_shader_parameter("lay_s", PackedVector3Array([a[3], b[3]]))


## Where on its page a picture is that is about to be drawn, and where it goes, in pixels of the stage from her feet.
static func paper(m: ShaderMaterial, src: Rect2, dst: Rect2, second := false) -> void:
	var n := "2" if second else ""
	m.set_shader_parameter("page" + n, Vector4(src.position.x, src.position.y, src.size.x, src.size.y))
	m.set_shader_parameter("paper" + n, dst.position)
	m.set_shader_parameter("fine" + n, dst.size.x / maxf(src.size.x, 0.001))


## The same for a picture that shows nothing but the weapon. coarse: how many times thicker its light is, for a small one.
static func alone(m: ShaderMaterial, plate: String, size: Vector2, grip: Vector2, px: float, coarse := 1.0) -> void:
	m.set_shader_parameter("coarse", coarse)
	m.set_shader_parameter("edge_alone", true)
	dress(m, [lies(plate)])
	paper(m, Rect2(Vector2.ZERO, size), Rect2(-grip / px * Art.CELL, size / px * Art.CELL))


## Where the grip is in this picture of res://art/arms.
static func grip(n: String) -> Vector2:
	var q: Array = Art.read_json("res://art/arms/arms.json")[n].grip
	return Vector2(q[0], q[1])


## How such a picture looks by itself, over a case (Cases) or at the smith's (Forge): with the light of its edge. rim: a pale one around it, as over a case. A light can
## run along it from the hilt to the tip and leave the new edge behind it: "band", 0 to 1.
static func lit(n: String, plus: int, gun: bool, rim_ := true) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHINE
	m.set_shader_parameter("wide", (13.0 if gun else 8.0) if rim_ else 0.0)      # a thin blade with a broad rim is only a bar
	m.set_shader_parameter("line", 4.0 if rim_ else 2.0)
	m.set_shader_parameter("room", 50.0 if plus > 1 else 0.0)
	colours(m, plus, kind(n))
	alone(m, n.trim_suffix("_bare"), Art.picture("res://art/arms/%s.png" % n).get_size(), grip(n), PX, 1.8 if rim_ else 1.4)
	m.set_shader_parameter("band", 1.0 if plus else 0.0)
	return m


## A picture with so much paper more around it (in pixels of the stage): [where it goes, which part of the page].
static func grown(dst: Rect2, src: Rect2) -> Array[Rect2]:
	return [dst.grow(GROW), src.grow(GROW * src.size.x / dst.size.x)]


## A small picture of a weapon with its light: on a card.
class Sign extends Node2D:
	var plate := ""
	var picture: Texture2D
	var plus := 0

	func _init() -> void:
		material = ShaderMaterial.new()
		(material as ShaderMaterial).shader = SHADER
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		visible = false

	## at: where its middle goes. k: how many pixels of the card one of the picture is.
	func show_it(n: String, t: Texture2D, p: int, at: Vector2, angle: float, k: float, bright := Color.WHITE) -> void:
		visible = true
		transform = Transform2D(angle, Vector2(k, k), 0.0, at)
		modulate = bright
		if n == plate and p == plus:
			return
		plate = n
		plus = p
		picture = t
		var s: Dictionary = Art.read_json("res://art/arms/arms.json")[n]
		Edge.colours(material, p, Edge.kind(n))
		Edge.alone(material, n.trim_suffix("_bare"), t.get_size(), Vector2(s.grip[0], s.grip[1]), s.px, clampf(83.0 / (k * s.px), 1.0, 2.2))
		queue_redraw()

	func _draw() -> void:
		if picture:
			var r := Rect2(Vector2.ZERO, picture.get_size()).grow(100.0)
			draw_set_transform(-picture.get_size() * 0.5)
			draw_texture_rect_region(picture, r, r)
