class_name Menu
extends RefCounted
## The three cards over Nagi's tray (Bar), one for each glass on it and in the same order: the glass, its name, its mood, and what it does in one sentence. They look like the
## cards at Kuri's (Choice): the marked one is bright.

const WIDE := 424.0                   ## a card is so wide,
const GAP := 14.0
const LARGE := 1.40                   ## on a phone everything is so much larger, as far as there is room beside the buttons
const LEAST := 1.16                   ## and never less than this
const BUTTONS := 480.0                ## they lie so far in from the right side
const OVER := 2.70                    ## the lower edge of the cards, and of the keys under them, so high over the floor: over her head and Nagi's, in cells
const KEYS := 74.0                    ## and so much room those keys need, on their dark plate
const TOP := 162.0                    ## no higher than this: there is what she carries
const NAME := 44                      ## the letters: the name,
const MOOD := 24                      ## the mood,
const RULE := 27                      ## and what it does
const PIC := 148.0                    ## and so high the glass is
const FIRST := 203.0                  ## the first line of the rule stands so far down,
const LINE := 30.0                    ## the next one so much further,
const FOOT := 22.0                    ## and so much is left under the last one

static var folded := {}               ## sentences whose lines are known already

var bar: Bar
var shown := 0.0                      ## how far they are there: 0 not at all
var jump := 0.0                       ## the marked one jumps
var leans := 0.0                      ## how far all of them lean towards where she pushes: she is about to go on
var nod := 0.0                        ## and it shakes when she has pressed another key, or the right one too soon
var them: Array[String] = []          ## what stands on them. It does not change while they close
var marked := 0
var boxes: Array[Rect2] = []


func _init(of: Bar) -> void:
	bar = of


func reads() -> void:
	them.assign(bar.tray())


func tick() -> void:
	shown = move_toward(shown, 1.0 if bar.open else 0.0, 0.13)
	jump = move_toward(jump, 0.0, 0.09)
	leans = move_toward(leans, bar.leaning(), 0.12)
	nod = move_toward(nod, 0.0, 0.07)
	if bar.open:
		marked = bar.marked


## Which card lies there: 0 for the left one, -1 for none.
func card_at(at: Vector2) -> int:
	for i in boxes.size():
		if boxes[i].grow(GAP * 0.5).has_point(at):
			return i
	return -1


## A sentence in lines that are no wider than this. None of them is one short word if that can be helped.
static func wrapped(on: Hud, f: Font, what: String, size: int, wide: float) -> Array[String]:
	var key := [what, size, roundi(wide)]
	if folded.has(key):
		return folded[key]
	var best: Array[String] = []
	for less: float in [1.0, 0.94, 0.88, 0.82]:                # a little narrower, and the lines are more alike
		var rows: Array[String] = [""]
		for word in what.split(" "):
			var longer := word if rows[-1] == "" else rows[-1] + " " + word
			if rows[-1] != "" and on._wide(f, longer, size) > wide * less:
				rows.append(word)
			else:
				rows[-1] = longer
		if best.is_empty() or rows.size() == best.size():
			best = rows
	folded[key] = best
	return best


func draw(on: Hud) -> void:
	if shown <= 0.0 or them.is_empty():
		return
	var e := shown * shown * (3.0 - 2.0 * shown)
	var touch := Pad.holding == "touch"
	var n := them.size()
	var room := on.size.x - 40.0 - (BUTTONS if touch else 40.0)
	var k := maxf(minf(LARGE, (room - GAP * (n - 1) * LARGE) / (n * WIDE)), LEAST) if touch else 1.0
	var size := roundi(RULE * k)
	var rules := them.map(func(id: String) -> Array: return wrapped(on, Art.ui_bold, Drinks.about(id).rule, size, (WIDE - 44.0) * k))
	var rows: int = rules.map(func(r: Array) -> int: return r.size()).max()
	var card := Vector2(WIDE, FIRST + (maxi(rows, 2) - 1) * LINE + FOOT) * k
	var wide := card.x * n + GAP * k * (n - 1)
	var mid: Vector2 = bar.game.on_screen(bar.foot + Vector2(-0.95, -OVER))
	mid.x = clampf(mid.x, wide * 0.5 + 40.0, maxf(on.size.x - (BUTTONS if touch else 40.0) - wide * 0.5, wide * 0.5 + 40.0))
	var top := maxf(mid.y - card.y - (0.0 if touch else KEYS), TOP) + 14.0 * (1.0 - e)
	mid.x += 34.0 * k * leans
	e *= 1.0 - 0.45 * absf(leans)
	boxes.clear()
	for i in n:
		boxes.append(Rect2(Vector2(mid.x - wide * 0.5 + i * (card.x + GAP * k), top), card))
	for i in n:
		if i != marked:
			_card(on, i, rules[i], k, e)
	if marked < n:
		_card(on, marked, rules[marked], k, e)
	if not touch:
		var row: Array = {"keys": [["A", "D", "choose"], ["E", "take"], ["K", "leave"]], "pad": [["STICK", "choose"], ["Y", "take"], ["B", "leave"]]}[Pad.holding]
		on._row(row if n > 1 else row.slice(1), mid.x, top + card.y + 50.0, e, 0.82)


func _card(on: Hud, i: int, rule: Array, k: float, e: float) -> void:
	var id := them[i]
	var q := Drinks.about(id)
	var mine := i == marked
	var box := boxes[i]
	var ink := Color(Art.INK, e * (1.0 if mine else 0.82))
	if mine:
		var by := 1.0 + 0.035 * sin(jump * PI)
		box = Rect2(box.get_center() - box.size * 0.5 * by - Vector2(8.0 * sin(nod * TAU * 1.5) * nod, 5.0), box.size * by)
	var face := StyleBoxFlat.new()
	face.bg_color = Color(Hud.IN_HAND if mine else Hud.PUT_AWAY, e)
	face.border_color = Color(Art.INK, e)
	face.set_border_width_all(roundi((5.0 if mine else 3.0) * k))
	face.set_corner_radius_all(roundi(13.0 * k))
	on.draw_style_box(face, box)
	# the glass, on the left
	var at := box.position
	var t := Bar.picture(id)
	var s := PIC * k / 292.0
	var lift := (6.0 * k + 9.0 * k * sin(jump * PI)) if mine else 0.0
	on.draw_set_transform(at + Vector2(92.0 * k, 168.0 * k - lift), 0.10 * sin(jump * TAU) * jump if mine else 0.0, Vector2(s, s))
	on.draw_texture(t, Vector2(-168, -312), Color(1, 1, 1, e * (1.0 if mine else 0.86)))
	on.draw_set_transform(Vector2.ZERO)
	# its name, and under it the mood on its own colour
	var x := at.x + 178.0 * k
	var size := roundi(NAME * k)
	while on._wide(Art.title_font, q.name, size) > (WIDE - 178.0 - 18.0) * k:
		size -= 1
	on._text(Art.title_font, Vector2(x, at.y + 82.0 * k), q.name, size, ink, false, 0)
	var small := roundi(MOOD * k)
	var pill := Rect2(x, at.y + 101.0 * k, on._wide(Art.ui_bold, q.mood, small) + 24.0 * k, 35.0 * k)
	var tone := StyleBoxFlat.new()
	tone.bg_color = Color(Drinks.colour(id), e)
	tone.border_color = Color(Art.INK, e)
	tone.set_border_width_all(roundi(2.6 * k))
	tone.set_corner_radius_all(roundi(9.0 * k))
	on.draw_style_box(tone, pill)
	on._text(Art.ui_bold, Vector2(pill.get_center().x, pill.end.y - 9.0 * k), q.mood, small, Color(Art.INK, e), true, 0)
	# what it does
	var big := roundi(RULE * k)
	for r in rule.size():
		on._text(Art.ui_bold, at + Vector2(22.0 * k, (FIRST + r * LINE) * k), rule[r], big, ink, false, 0)
	if mine and Pad.holding == "touch":                         # there is no line of keys under the cards then
		on._key(Vector2(at.x - 12.0 * k, box.end.y + 8.0 * k), on._use(), e, roundi(26 * k))
