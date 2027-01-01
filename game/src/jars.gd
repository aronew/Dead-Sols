class_name Jars
extends RefCounted
## The jars over Momo and her (Boiler), one for each thing she can pay for: iron above and below and glass between, like the one the small sun of the engine stands in. The thing itself stands
## in it, and the light of the sols rises round it as it fills. Under each stands what it is and how many sols it still needs, and under the marked one, which is larger and brighter, what it does.
## A thing whose plan is missing is only a dark shape.

const WIDE := 220.0                   ## a place in the row is so wide,
const GAP := 14.0
const JAR := Vector2(174, 237)        ## the jar in it so large,
const FOOT := 84.0                    ## and what is written under it so high
const RULE := 50.0                    ## the line under the marked one,
const KEYS := 1.05                    ## and the keys stand so far under the floor, in cells: nothing covers the two of them
const LARGE := 1.40                   ## on a phone everything is so much larger, as far as there is room beside the buttons
const LEAST := 1.0
const BUTTONS := 480.0                ## they lie so far in from the right side
const TOP := 170.0                    ## no higher than this: there is what she carries
const OVER := 2.32                    ## the lower edge of all of it so high over the floor, in cells: over their heads
const LIGHT := Color("fff6e4")        ## the light in a jar,
const DEEP := Color("ead9b8")         ## and lower down in it
const NOTHING := Color("121c1b")      ## a thing nobody has the plan of

## The picture of the jar is 440 to 600, and the light stands between these two rows and columns of it (art/sols.py)
const FILE := Vector2(440, 600)
const GLASS := Rect2(26, 52, 388, 496)

static var pictures := {}             ## those that have been read

var boiler: Boiler
var shown := 0.0                      ## how far they are there: 0 not at all
var jump := 0.0                       ## the marked one jumps
var leans := 0.0                      ## how far all of them lean towards where she pushes: she is about to go on
var nod := 0.0                        ## and it shakes when she has pressed another key, or the right one too soon
var full := 0.0                       ## one of them has just been filled
var them: Array[String] = []          ## what stands there. It does not change while they go
var marked := 0
var level := {}                       ## how full each of them looks: it follows what is paid
var stream := {}                      ## what runs into one of them: "id", "n" how many sols are seen, "t" for how many ticks
var boxes: Array[Rect2] = []
var out_of := Vector2.ZERO            ## where the jar stood that has just been filled: its thing comes out of there


func _init(of: Boiler) -> void:
	boiler = of


func empty() -> void:
	shown = 0.0
	them.clear()
	boxes.clear()
	stream.clear()
	level.clear()
	full = 0.0


## The pictures of this one are read before they are needed.
func reads(id: String) -> void:
	for n: String in Shop.LIST[id].shows:
		_picture(n)


## They come.
func comes() -> void:
	them.assign(boiler.them)
	marked = boiler.marked
	level.clear()
	stream.clear()
	full = 0.0
	for id in them:
		level[id] = float(Shop.paid(id)) / Shop.price(id)


func pours(id: String, n: int) -> void:
	stream = {"id": id, "n": clampi(n, 3, 26), "t": 0, "from": level.get(id, 0.0), "to": minf(float(Shop.paid(id) + n) / Shop.price(id), 1.0)}


func tick() -> void:
	shown = move_toward(shown, 1.0 if boiler.open else 0.0, 0.11)
	jump = move_toward(jump, 0.0, 0.09)
	leans = move_toward(leans, boiler.leaning(), 0.12)
	nod = move_toward(nod, 0.0, 0.07)
	full = move_toward(full, 0.0, 0.03)
	if boiler.open:
		marked = boiler.marked
	if stream:
		stream.t += 1
		var u := clampf((stream.t - 8.0) / (Boiler.RUNS_IN - 8.0), 0.0, 1.0)
		level[stream.id] = lerpf(stream.from, stream.to, u * (2.0 - u))
		if stream.t >= Boiler.RUNS_IN + 12:
			stream = {}


## Which jar stands there: 0 for the left one, -1 for none.
func jar_at(at: Vector2) -> int:
	for i in boxes.size():
		if boxes[i].grow(GAP * 0.5).has_point(at):
			return i
	return -1


## Where the light in this one is, in the picture.
func middle_of(id: String) -> Vector2:
	var i := them.find(id)
	return boxes[i].position + boxes[i].size * Vector2(0.5, 0.42) if i >= 0 and i < boxes.size() else boiler.game.on_screen(boiler.foot + Vector2(-2.0, -4.5))


# ------------------------------------------------------------------ pictures of the things
static func _picture(n: String) -> Texture2D:
	if not pictures.has(n):
		var arm: String = Forge.BARE.get(n, n)                      # out of its sheath: a dark one would be lost in its jar
		var file := "res://art/arms/%s.png" % arm if n in Arm.SWORDS + Arm.GUNS else ("res://art/drinks/%s.png" % n if Drinks.LIST.has(n) else "res://art/sols/%s.png" % n)
		pictures[n] = Art.picture(file)
	return pictures[n]


## The thing itself. at: the middle of it. room: so wide and so high it may be. stands: a sword stands upright, else it lies across.
static func thing(on: CanvasItem, id: String, at: Vector2, room: Vector2, col := Color.WHITE, stands := true) -> void:
	var all: Array = Shop.LIST[id].shows
	var n := all.size()
	for i in n:
		var t := _picture(all[i])
		var size := t.get_size()
		var arm: bool = all[i] in Arm.SWORDS + Arm.GUNS
		var turn := 0.0
		var spot := Vector2.ZERO
		var part := room
		if arm:
			var gun: bool = all[i] in Arm.GUNS
			turn = (-0.42 if gun else -1.18) if stands else (-0.16 if gun else -0.22)
			if n > 1:                                               # two of them, one over the other
				turn = [-1.32, -1.0][i] if not gun and stands else turn
				spot = Vector2(0.0, (i - 0.5) * room.y * 0.42) if gun else (Vector2((i - 0.5) * room.x * 0.34, 0.0) if stands else Vector2(0, (i - 0.5) * room.y * 0.5))
				part = room * (Vector2(1.0, 0.62) if gun else (Vector2(0.8, 1.0) if stands else Vector2(1.0, 0.7)))
		elif n > 1:                                                 # three glasses, the middle one in front
			spot = Vector2((i - 1) * room.x * 0.31, -room.y * 0.10 if i != 1 else room.y * 0.10)
			part = room * (0.62 if stands else 0.72)
		var way := Vector2.from_angle(turn).abs()
		var wide := Vector2(size.x * way.x + size.y * way.y, size.x * way.y + size.y * way.x)
		var k := minf(part.x / wide.x, part.y / wide.y)
		on.draw_set_transform(at + spot, turn, Vector2(k, k))
		on.draw_texture(t, -size * 0.5, col)
	on.draw_set_transform(Vector2.ZERO)


# ------------------------------------------------------------------ the row
func draw(on: Hud) -> void:
	if shown <= 0.0 or them.is_empty():
		return
	var e := shown * shown * (3.0 - 2.0 * shown)
	var touch := Pad.holding == "touch"
	var n := them.size()
	var low: float = boiler.game.on_screen(boiler.foot + Vector2(0, -OVER)).y
	var under := RULE + 8.0
	var k := 1.0
	if touch:
		k = clampf(minf((on.size.x - 40.0 - BUTTONS - GAP * (n - 1)) / (n * WIDE), (low + 26.0 - TOP) / (JAR.y + FOOT + under)), LEAST, LARGE)
	var place := Vector2(WIDE, JAR.y + FOOT) * k
	var wide := place.x * n + GAP * k * (n - 1)
	var mid: Vector2 = boiler.game.on_screen(boiler.foot + Vector2(-2.0, 0))
	mid.x = clampf(mid.x, wide * 0.5 + 40.0, maxf(on.size.x - (BUTTONS if touch else 40.0) - wide * 0.5, wide * 0.5 + 40.0))
	var top := maxf(low + (26.0 if touch else 0.0) - place.y - under * k, TOP) + 16.0 * (1.0 - e)
	mid.x += 34.0 * k * leans
	e *= 1.0 - 0.45 * absf(leans)
	boxes.clear()
	for i in n:
		boxes.append(Rect2(Vector2(mid.x - wide * 0.5 + i * (place.x + GAP * k), top), place))
	on.plate(Rect2(mid.x - wide * 0.5 - 16.0 * k, top - 10.0 * k, wide + 32.0 * k, place.y + 10.0 * k), 0.55 * e)      # the pipes and lamps behind them step back
	for i in n:
		if i != marked:
			_jar(on, i, k, e)
	if marked < n:
		_jar(on, marked, k, e)
		_rule(on, them[marked], boxes[marked].get_center().x, mid.x, wide, top + place.y + 8.0 * k, k, e)
	_runs(on, k, e)
	if not touch:
		var row: Array = {"keys": [["A", "D", "choose"], ["E", "pour in"], ["K", "leave"]], "pad": [["STICK", "choose"], ["Y", "pour in"], ["B", "leave"]]}[Pad.holding]
		on._row(row if n > 1 else row.slice(1), boiler.game.on_screen(boiler.foot).x - 2.0 * 83.0, boiler.game.on_screen(boiler.foot + Vector2(0, KEYS)).y, e, 0.82)


func _jar(on: Hud, i: int, k: float, e: float) -> void:
	var id := them[i]
	var mine := i == marked
	var dark := Shop.is_dark(id)
	var box := boxes[i]
	if mine:
		box.position += Vector2(-8.0 * sin(nod * TAU * 1.5) * nod - 13.0 * sin(boiler.no * TAU * 1.5) * boiler.no, -5.0 * k)
	var by := (1.03 + 0.05 * sin(jump * PI) if mine else 0.96) + (0.05 * sin(full * PI) if stream.get("id", "") == id or full > 0.0 and mine else 0.0)
	var size := JAR * k * by
	var at := Vector2(box.get_center().x - size.x * 0.5, box.position.y + JAR.y * k - size.y)
	var see := Color(1, 1, 1, e) if mine else Color(0.80, 0.84, 0.84, e)
	var part := size / FILE
	on.draw_texture_rect(_picture("jar"), Rect2(at, size), false, see)
	if mine and full > 0.0:                                         # it is full: light runs out from its glass
		var rim := StyleBoxFlat.new()
		var v := 1.0 - full
		rim.draw_center = false
		rim.border_color = Color(LIGHT, e * full)
		rim.set_border_width_all(ceili(14.0 * k * full))
		rim.set_corner_radius_all(roundi((14.0 + 26.0 * v) * k))
		on.draw_style_box(rim, Rect2(at, size).grow((4.0 + 40.0 * (1.0 - full * full)) * k))
	var glass := Rect2(at + GLASS.position * part, GLASS.size * part)
	# the light that is in it already, and its surface, which is never quite still
	var h: float = level.get(id, 0.0)
	var y := glass.end.y - glass.size.y * h
	var stir := 1.0 if stream.get("id", "") == id else 0.0
	if glass.end.y - y > 4.0:
		var pts := PackedVector2Array()
		var line := PackedVector2Array()
		var clock: float = boiler.game.ticks + Engine.get_physics_interpolation_fraction()
		for j in 25:
			var u := j / 24.0
			var wave := (1.6 + 3.2 * stir) * k * (sin(u * 9.0 + clock * 0.07) * 0.6 + sin(u * 15.0 - clock * 0.11) * 0.4) * clampf(minf(h - 0.02, 1.02 - h) * 14.0, 0.0, 1.0)
			line.append(Vector2(glass.position.x + glass.size.x * u, y + wave))
		pts.append_array(line)
		pts.append_array([glass.end, Vector2(glass.position.x, glass.end.y)])
		on.draw_colored_polygon(pts, LIGHT * see)
		var half := glass.end.y - (glass.end.y - y) * 0.42
		if glass.end.y - y > 40.0 * k:
			on.draw_colored_polygon(PackedVector2Array([Vector2(glass.position.x, half + 9.0 * k), Vector2(glass.end.x, half - 9.0 * k), glass.end, Vector2(glass.position.x, glass.end.y)]), DEEP * see)
		on.draw_polyline(line, Color(Art.INK, 0.55 * e), 2.0 * k, true)
	var room := Vector2(glass.size.x - 22.0 * k, glass.size.y - 26.0 * k)
	if id != boiler.won or boiler.won_t < Boiler.MAKES:              # what is hers has left its jar
		thing(on, id, glass.get_center() + Vector2(0, 2.0 * k), room, Color(NOTHING, e) if dark else see)
	if h > 0.0:                                                     # and a little of it before the thing
		on.draw_rect(Rect2(glass.position.x, y, glass.size.x, glass.end.y - y), Color(LIGHT, 0.16 * e))
	on.draw_texture_rect(_picture("jar_front"), Rect2(at, size), false, see)
	_label(on, id, Rect2(box.position.x, box.position.y + JAR.y * k - 6.0 * k, box.size.x, FOOT * k), mine, dark, k, e)
	if mine and Pad.holding == "touch":                             # there is no line of keys under the jars then
		on._key(Vector2(at.x - 14.0 * k, at.y + 30.0 * k), on._use(), e, roundi(26 * k))


## What it is, and what it still needs.
func _label(on: Hud, id: String, box: Rect2, mine: bool, dark: bool, k: float, e: float) -> void:
	var face := StyleBoxFlat.new()
	face.bg_color = Color(Hud.IN_HAND if mine else Hud.PUT_AWAY, e)
	face.border_color = Color(Art.INK, e)
	face.set_border_width_all(roundi((5.0 if mine else 3.0) * k))
	face.set_corner_radius_all(roundi(10.0 * k))
	on.draw_style_box(face, box)
	var ink := Color(Art.INK, e * (1.0 if mine else 0.85))
	var name_: String = "PLAN MISSING" if dark else Shop.LIST[id].name
	var size := roundi(36 * k)
	while on._wide(Art.title_font, name_, size) > box.size.x - 22.0 * k:
		size -= 1
	var mid := box.get_center().x
	on._text(Art.title_font, Vector2(mid, box.position.y + 39.0 * k), name_, size, ink, true, 0)
	if dark:
		var s := 40.0 * k
		on.draw_texture_rect(boiler.game.road.sols.mark, Rect2(mid - s * 0.5, box.position.y + 45.0 * k, s, s), false, Color(1, 1, 1, 0.55 * e))
		return
	var purse: Purse = boiler.game.road.sols.purse
	var left := roundi(Shop.price(id) * (1.0 - level.get(id, 0.0)))
	if left == 0:
		on._text(Art.ui_bold, Vector2(mid, box.position.y + 71.0 * k), "yours", roundi(30 * k), ink, true, 0)
		return
	var big := roundi(31 * k)
	var more := " more" if level.get(id, 0.0) > 0.0 else ""
	var small := roundi(25 * k)
	var wide := purse.price_wide(on, left, big) + (on._wide(Art.ui_bold, more, small) if more else 0.0)
	var w := purse.price(on, Vector2(mid - wide * 0.5, box.position.y + 76.0 * k), left, big, e, true, ink)
	if more:
		on._text(Art.ui_bold, Vector2(mid - wide * 0.5 + w, box.position.y + 75.0 * k), more, small, ink, false, 0)


## What the marked one does, under it as far as there is room.
func _rule(on: Hud, id: String, x: float, mid: float, row: float, y: float, k: float, e: float) -> void:
	var t: String = Shop.LIST[id].who if Shop.is_dark(id) else Shop.LIST[id].rule
	var size := roundi(31 * k)
	var wide := on._wide(Art.ui_bold, t, size) + 44.0 * k
	var half := maxf((row - wide) * 0.5, 0.0)
	x = clampf(x, mid - half, mid + half)
	on.plate(Rect2(x - wide * 0.5, y, wide, RULE * k), 0.86 * e)
	on._text(Art.ui_bold, Vector2(x, y + 36.0 * k), t, size, Color(Art.CREAM, e), true, 0)


## The sols on their way from her number into the jar, one after the other.
func _runs(on: Hud, k: float, e: float) -> void:
	var i := them.find(stream.get("id", ""))
	if i < 0 or boxes.is_empty():
		return
	var purse: Purse = boiler.game.road.sols.purse
	var t := purse.picture
	var from := purse.place                                      # out of the number, which runs down meanwhile: from herself they would fly across the names of the other jars
	var to := boxes[i].position + Vector2(boxes[i].size.x * 0.5, 6.0 * k)
	var now: float = stream.t + Engine.get_physics_interpolation_fraction()
	for j: int in stream.n:
		var u: float = (now - (Boiler.RUNS_IN - 16.0) * j / stream.n) / 15.0
		if u <= 0.0 or u >= 1.0:
			continue
		var side := (j * 7 % 5 - 2) * 26.0 * k
		var over := Vector2(lerpf(from.x, to.x, 0.55) + side, minf(from.y, to.y) - (24.0 + j * 5 % 4 * 14.0) * k)
		var q := u * u * (3.0 - 2.0 * u)
		var at := from.lerp(over, q).lerp(over.lerp(to, q), q)
		var s := 38.0 * k * lerpf(1.0, 0.72, u)
		on.draw_texture_rect(t, Rect2(at - Vector2(s, s) * 0.5, Vector2(s, s)), false, Color(1, 1, 1, e))


# ------------------------------------------------------------------ what she has got
## The thing before a large sun that is eclipsed, its name, and what it changes. t: for how many ticks, long: of how many.
func wins(on: Hud, id: String, t_: int, long: int) -> void:
	var t: float = t_ + Engine.get_physics_interpolation_fraction()
	var e: float = smoothstep(0.0, 26.0, long - t)
	if e <= 0.0 or shown > 0.0 and boiler.open:
		return
	var k := 1.05 if Pad.holding == "touch" else 1.0
	var u := clampf(t / 20.0, 0.0, 1.0)
	var comes := 1.0 - (1.0 - u) ** 3                               # out of its jar into the middle,
	var opens := smoothstep(7.0, 19.0, t)                           # and the sun opens behind it
	var c := out_of.lerp(Vector2(on.size.x * 0.5, 276.0 if Pad.holding == "touch" else 300.0), comes) - Vector2(0, 46.0 * k * sin(PI * comes))
	var r := 130.0 * k * (opens + 0.12 * sin(opens * PI))
	if t > 14.0 and t < 40.0:                                       # one ring of light runs out from it
		var v := (t - 14.0) / 26.0
		on.draw_arc(c, r + 190.0 * k * (1.0 - (1.0 - v) ** 3), 0.0, TAU, 90, Color(LIGHT, 0.8 * (1.0 - v)), 9.0 * k * (1.0 - v) + 1.0, true)
	var half := r * 380.0 / 180.0                                   # so large is the picture of it, and so large the disc in it (art/sols.py)
	on.draw_texture_rect(_picture("sun"), Rect2(c - Vector2(half, half), Vector2(half, half) * 2.0), false, Color(1, 1, 1, e * smoothstep(0.0, 0.3, opens)))
	thing(on, id, c + Vector2(0, -2.0), Vector2(250, 178).lerp(Vector2(360, 178), comes) * k, Color(1, 1, 1, e), false)
	var what: Dictionary = Shop.LIST[id]
	var y := c.y + 126.0 * k
	var wide := maxf(on._wide(Art.title_font, what.name, roundi(74 * k)), on._wide(Art.ui_bold, what.gives, roundi(31 * k))) + 70.0
	var come := smoothstep(15.0, 27.0, t)
	on.plate(Rect2(c.x - wide * 0.5, y - 14.0 * come, wide, 122.0 * k), 0.86 * e * come)
	on._text(Art.title_font, Vector2(c.x, y + 60.0 * k - 14.0 * come), what.name, roundi(74 * k), Color(Art.CREAM, e * come), true, 0)
	on._text(Art.ui_bold, Vector2(c.x, y + 103.0 * k - 14.0 * come), what.gives, roundi(31 * k), Color(Art.CREAM, e * come), true, 0)
