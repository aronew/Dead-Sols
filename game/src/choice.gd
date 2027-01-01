class_name Choice
extends RefCounted
## The two cards over Kuri's anvil (Forge): on the left her sword, on the right her gun, each as it would be when he has worked on it, and what that costs beside what
## she has. They look like the two cards in the corner of the picture: the marked one is bright, as the one she holds. What is as strong as it gets says so and is no choice.

const CARD := Vector2(330, 216)
const GAP := 16.0
const LARGE := 1.5                    ## on a phone they are so much larger
const OVER := 2.58                    ## the lower edge of them, and of the keys under them, so high over the floor: over her head and his, in cells
const KEYS := 74.0                    ## and so much room those keys need, on their dark plate
const OFF := Color("6f7f78")          ## the ground of one that is no choice

var forge: Forge
var shown := 0.0                      ## how far they are there: 0 not at all
var jump := 0.0                       ## the marked one jumps
var down := 0.0                       ## and is pressed in: the key has been heard, and he is about to have it
var leans := 0.0                      ## how far both of them lean towards where she pushes: she is about to go on
var nod := 0.0                        ## and its key, when she has pressed another one
var says: Array = []                  ## what stands on them: [name, how much harder, the price or 0, how much is missing, its picture, + or ++]. It does not change while they close,
var has := 0                          ## nor does what she has
var gun := false
var signs: Array[Edge.Sign] = [Edge.Sign.new(), Edge.Sign.new()]
var boxes: Array[Rect2] = []


func _init(of: Forge) -> void:
	forge = of
	for s in signs:
		forge.game.hud.add_child(s)


func tick() -> void:
	shown = move_toward(shown, 1.0 if forge.open else 0.0, 0.13)
	jump = move_toward(jump, 0.0, 0.09)
	down = move_toward(down, 1.0 if forge.agreed else 0.0, 0.25)
	leans = move_toward(leans, forge.leaning(), 0.12)
	nod = move_toward(nod, 0.0, 0.07)


## Which card lies there: 0, 1, or -1 for none.
func card_at(at: Vector2) -> int:
	for i in boxes.size():
		if boxes[i].grow(GAP * 0.5).has_point(at):
			return i
	return -1


func _reads() -> void:
	gun = forge.gun
	has = forge.game.road.gold.purse.has
	says.clear()
	for of_gun: bool in [false, true]:
		var a := forge.arm(of_gun)
		if a == null:
			says.append([])
			continue
		var sum := forge.price(of_gun)
		var to := mini(a.plus + 1, Forge.PRICE.size())
		says.append([Arm.named(a, to), Forge.hits(to) + (", up from %s" % Forge.hits(a.plus).trim_prefix("hits ").trim_suffix(" harder") if sum and a.plus else "") if sum else "as strong as it gets",
			sum, sum - has, Forge.BARE.get(a.name, a.name), to])


func draw(on: Hud) -> void:
	for s in signs:
		s.visible = false
	if shown <= 0.0:
		return
	if forge.open or says.is_empty():
		_reads()
	var e := shown * shown * (3.0 - 2.0 * shown)
	var touch := Pad.holding == "touch"
	var k := LARGE if touch else 1.0
	var size := CARD * k
	var mid: Vector2 = forge.game.on_screen(forge.anvil + Vector2(0.1, -OVER))
	var wide := size.x * 2.0 + GAP * k
	mid.x = clampf(mid.x, wide * 0.5 + 24.0, on.size.x - wide * 0.5 - 24.0)
	var top := maxf(mid.y - size.y - (0.0 if touch else KEYS), 150.0) + 14.0 * (1.0 - e)
	mid.x += 34.0 * k * leans
	e *= 1.0 - 0.45 * absf(leans)
	boxes = [Rect2(Vector2(mid.x - wide * 0.5, top), size), Rect2(Vector2(mid.x + GAP * k * 0.5, top), size)]
	for i in 2:
		if says[i]:
			_card(on, i, boxes[i], k, e)
	if not touch:
		var row: Array = {"keys": [["A", "D", "choose"], ["K", "leave"]], "pad": [["STICK", "choose"], ["B", "leave"]]}[Pad.holding]
		on._row(row if says.all(func(q: Array) -> bool: return not q.is_empty() and q[2] > 0) else row.slice(1), mid.x, top + size.y + 50.0, e, 0.82)


func _card(on: Hud, i: int, box: Rect2, k: float, e: float) -> void:
	var q: Array = says[i]
	var mine := (i == 1) == gun
	var some: bool = q[2] > 0
	var ink := Color(Art.INK, e * (1.0 if mine else 0.82))
	var at := paints(on, signs[i], q, box, k, e, mine, some, jump, down)
	on._text(Art.ui_bold, at + Vector2(0, 155.0 * k), q[1], roundi(23 * k), ink, true, 0)
	if some:
		_price(on, at + Vector2(sin(forge.no * TAU * 1.5) * 14.0 * forge.no * k * float(mine), 194.0 * k), q, mine, k, e, ink)


## A card with a weapon on it, and its name: the rack in the station uses the same (Pegs). Returns the middle of its upper edge.
static func paints(on: Hud, sign: Edge.Sign, q: Array, box: Rect2, k: float, e: float, mine: bool, some: bool, jump: float, down: float) -> Vector2:
	var ink := Color(Art.INK, e * (1.0 if mine else 0.82))
	if mine:
		var by := 1.0 + 0.045 * sin(jump * PI) - 0.05 * down
		box = Rect2(box.get_center() - box.size * 0.5 * by - Vector2(0, 5.0 - 9.0 * down), box.size * by)
	var face := StyleBoxFlat.new()
	face.bg_color = Color(Hud.IN_HAND if mine else (Hud.PUT_AWAY if some else OFF), e)
	face.border_color = Color(Art.INK, e)
	face.set_border_width_all(roundi((5.0 if mine else 3.0) * k))
	face.set_corner_radius_all(roundi(13.0 * k))
	on.draw_style_box(face, box)
	var x := box.get_center().x
	var y := box.position.y
	# the weapon as it would be
	var t := Art.picture("res://art/arms/%s.png" % q[4])
	var half := t.get_size() * 0.5
	var way := Vector2.from_angle(-0.13)
	var room := Vector2(box.size.x * 0.5 - 22.0 * k, 40.0 * k)
	var s := minf(minf(room.x / (half.x * way.x - half.y * way.y), room.y / (half.y * way.x - half.x * way.y)), 0.52 * k)
	sign.show_it(q[4], t, q[5], Vector2(x, y + 50.0 * k), way.angle(), s, Color(1, 1, 1, e * (1.0 if mine or some else 0.8)))
	# what it is then
	var size := roundi(43 * k)
	while on._wide(Art.title_font, q[0], size) > box.size.x - 30.0 * k:
		size -= 1
	on._text(Art.title_font, Vector2(x, y + 128.0 * k), q[0], size, ink, true, 0)
	return Vector2(x, y)


## The last line: the key on the marked one, the price, and what she has, or what is missing.
func _price(on: Hud, at: Vector2, q: Array, mine: bool, k: float, e: float, ink: Color) -> void:
	var purse: Purse = forge.game.road.gold.purse
	var enough: bool = q[3] <= 0
	var big := roundi(36 * k)
	var small := roundi(23 * k)
	var more: String = "of %d" % has if enough else ("you need %d more" % q[3] if mine else "")
	var cap := roundi(25 * k)
	var key := maxf(on._wide(Art.ui_bold, on._use(), cap) + 20.0 * cap / 26.0, 36.0 * cap / 26.0) + 11.0 * k if mine and enough else 0.0
	var wide := key + purse.price_wide(on, q[2], big) + 11.0 * k + on._wide(Art.ui_bold, more, small)
	var x := at.x - wide * 0.5
	if key > 0.0:
		on._key(Vector2(x, at.y - 3.0 * k - 7.0 * absf(sin(nod * TAU)) * nod), on._use(), e, cap)
		x += key
	x += purse.price(on, Vector2(x, at.y), q[2], big, e, true, Color(ink, ink.a * (1.0 if enough else 0.62))) + 11.0 * k
	on._text(Art.ui_bold, Vector2(x, at.y - 2.0 * k), more, small, ink, false, 0)
