class_name Worn
extends Node2D
## The one of her two weapons she does not use right now. It hangs across her back, behind her, the grip over her shoulder, and because it
## is only tied on it follows every bend of her back a moment late. Where she runs with empty hands both of them hang there, one Worn for each.

const C := Art.CELL
## For each weapon the pictures that show it, and for each picture: how steep it hangs (degrees, 90 is straight down), the spot on it that
## the strap holds (cells from the grip on towards the tip), where that is on her (along her back: 0 the hips, 1 the neck; and how far
## behind it), and -1 if it hangs the other way round.
const HANGS := {
	"katana": [["katana_shut", 60.0, 0.30, 1.00, 0.15, 1.0]],
	"giant": [["giant", 54.0, 0.36, 0.98, 0.10, -1.0]],
	"twin": [["twin", 38.0, 0.16, 0.30, 0.17, -1.0], ["twin", 12.0, 0.16, 0.24, 0.20, 1.0]],
	"long": [["long_closed", 52.0, 0.36, 0.98, 0.12, 1.0]],
	"whip": [["whip_shut", 60.0, 0.30, 0.96, 0.12, 1.0]],
	"motor": [["motor", 58.0, 0.34, 0.92, 0.12, -1.0]],
	"laser": [["laser", 97.0, 0.16, 0.82, 0.36, 1.0]],
	"smg": [["smg", 95.0, 0.05, 0.62, 0.34, 1.0]],
	"double": [["double", 98.0, 0.12, 0.66, 0.34, 1.0]],
}
const TRAILS := 160.0           ## on her knees it streams out behind her, nearly flat, like the ends of her sash,
const SLIPS := 0.34             ## and a long one slips back through the strap, so its grip does not end up between her face and what she holds
const TOUCHES := 1.5            ## one with more than that below the strap ends at the floor even when she stands up straight: it always trails behind her
const SLIM := ["katana", "twin", "long", "whip"]                  ## their end is narrow
const SWINGS := {"laser": 0.10, "smg": 0.10, "double": 0.10}      ## how far it swings out behind her when she bends forward; a sword hangs loosely

var hero: Hero
var too := false                ## this is the other one: only there while her hands are empty (Hero._slings)
var what := ""                  ## the weapon that hangs there now
var turn := 0.0                 ## how far it has turned with her back,
var turning := 0.0              ## and how fast it still turns
var dir := 1.0
var side := 0                   ## a long one that ends at the floor: 1 its end is ahead of her, -1 behind her. It stays there until she stands or turns
var slips := 0.0                ## 0 to 1: how far it has slipped back
var spec := {}
var pictures := {}
var skin := ShaderMaterial.new()
var plus := 0                   ## how far it has been worked on, and which look it has (Edge)
var kind := 0


func _init(h: Hero, too_ := false) -> void:
	hero = h
	too = too_
	spec = Art.read_json("res://art/arms/arms.json")
	skin.shader = InkSprite.SHADER
	material = skin
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func tick() -> void:
	var a := _hers()
	var n := a.name if a else ""
	visible = n != ""
	if not visible:
		what = n
		return
	var back := _back()
	var lean := atan2(back.x, -back.y)
	if what != n or dir != hero.dir or (hero.state == Hero.S.MOVE and hero.grounded and absf(hero.pos.x - hero.last.x) < 0.01):
		side = 0
	var kneels: bool = hero.sprite.clip.name == "low" or (hero.sprite.clip.name == "slide" and hero.sprite.index < 5)
	slips = lerpf(slips, 1.0 if kneels else 0.0, 0.30) if kneels or slips > 0.01 else 0.0
	var fall := clampf((hero.pos.y - hero.last.y) * 1.1, -0.16, 0.30)       # falling, its lower end lifts
	var goal: float = lean + fall + (SWINGS.get(n, 0.9) if lean > 0.0 else -0.55) * sin(lean) * maxf(cos(lean), 0.0) + clampf(absf(hero.pos.x - hero.last.x) * 0.7, 0.0, 0.12)
	if kneels:
		goal = deg_to_rad(TRAILS - HANGS[n][0][1]) + hero.sprite.tilt * hero.dir
	goal = _along_the_floor(n, back, goal) if kneels else _over_the_floor(n, back, goal)
	if what == "" or dir != hero.dir:
		turn = goal
		turning = 0.0
	if what != n:
		turning = -0.20                                         # it has just been thrown over her shoulder
	what = n
	_lit(Edge.of(a), Edge.kind(n))
	dir = hero.dir
	turning = (turning + wrapf(goal - turn, -PI, PI) * 0.34) * 0.60
	turn = wrapf(turn + turning, -PI, PI)
	var stops := _along_the_floor(n, back, turn) if kneels else _over_the_floor(n, back, turn)
	if absf(wrapf(stops - turn, -PI, PI)) > 0.001:
		turn = wrapf(stops, -PI, PI)
		turning = 0.0
	skin.set_shader_parameter("flash", hero.sash.flat)
	queue_redraw()


## What is to hang here.
func _hers() -> Arm:
	var a := hero.arm.on_her_back()
	if a == hero.lent:
		a = null
	if not hero.slung:
		return null if too else a
	return (hero.arm if a else null) if too else (a if a else hero.arm)


func _lit(p: int, k: int) -> void:
	if p == plus and k == kind:
		return
	plus = p
	kind = k
	skin.shader = Edge.SHADER if plus > 0 else InkSprite.SHADER
	if plus > 0:
		Edge.colours(skin, plus, kind)


## A long one does not go through the floor: its end slides along it instead, and stays on the side it is on. There is no room for it to get past her feet to the other one,
## so it does not do that in the air either.
func _over_the_floor(n: String, back: Vector2, goal: float) -> float:
	var h: Array = HANGS[n][0]
	var way := wrapf(deg_to_rad(h[1]) + goal, -PI * 0.5, PI * 1.5)
	if side != 0:
		way = minf(way, PI * 0.5 - 0.02) if side > 0 else maxf(way, PI * 0.5 + 0.02)
	var gap := 0.0 if hero.grounded else hero.floor_gap()
	var s: Dictionary = spec[h[0]]
	var long: float = (s.size[0] - s.grip[0]) / s.px - _held(h)
	var high: float = gap - hero.sprite.anchor("hips", Vector2(0, -1.0)).y - back.y * h[3]
	if gap <= 2.5 and long * sin(way) > high - 0.05:
		if side == 0:
			side = 1 if way < PI * 0.5 - 0.15 and long < TOUCHES else -1
		var most := asin(clampf((high - 0.05) / long, 0.0, 1.0))
		way = most if side > 0 else PI - most
	return way - deg_to_rad(h[1])


## The same in the slide, where her back is so low that every hand's breadth counts: how far behind her back it hangs, how thick its end
## is, and how steep the floor. It always lies behind her, whichever side it comes from.
func _along_the_floor(n: String, back: Vector2, goal: float) -> float:
	var h: Array = HANGS[n][0]
	var s: Dictionary = spec[h[0]]
	var long: float = (s.size[0] - s.grip[0]) / s.px - _held(h)
	var steep: float = hero.steep_behind(long + 0.4) * hero.dir
	var slope := atan(steep)
	var at := _strap(h, back)
	var high := (steep * at.x - at.y - 0.05) * cos(slope)                # from the strap straight to the floor
	var way := wrapf(deg_to_rad(h[1]) + goal - slope, -PI, PI)
	var to := way
	for rim: float in [-s.grip[1], s.size[1] - s.grip[1]]:               # both corners of its end
		var end := Vector2(long, rim / s.px * h[5] * (0.3 if n in SLIM else 0.8))
		var most := asin(clampf(high / end.length(), 0.0, 1.0))
		if absf(way) < PI * 0.5 or end.length() * sin(way + end.angle()) > high:
			to = maxf(to, PI - most - end.angle())
	return goal + to - way


## Where the strap holds it, from her feet, for a hero who faces right.
func _strap(h: Array, back: Vector2) -> Vector2:
	var hips := hero.sprite.anchor("hips", Vector2(0, -1.0))
	var up := back.normalized()
	return Vector2(hips.x * hero.dir, hips.y) + back * h[3] + Vector2(up.y, -up.x) * h[4]


## And which spot on it that is.
func _held(h: Array) -> float:
	return h[2] - (SLIPS * slips if h[3] > 0.9 else 0.0)


## From her hips to her neck, for a hero who faces right.
func _back() -> Vector2:
	var way := hero.sprite.anchor("neck", Vector2(0, -1.6)) - hero.sprite.anchor("hips", Vector2(0, -1.0))
	return Vector2(way.x * hero.dir, way.y)


## Where it hangs now: from cells of the weapon (0 its grip, x on to its tip, y up) to cells of the world. k: the first or the second one of two.
func lies(k := 0) -> Transform2D:
	var back := _back()
	var h: Array = HANGS[what][mini(k, HANGS[what].size() - 1)]
	var way := Vector2.from_angle(deg_to_rad(h[1]) + turn)
	var up: Vector2 = Vector2(way.y, -way.x) * h[5]
	var q := Transform2D(way, up, _strap(h, back) - way * _held(h))
	for j in 3:
		q[j].x *= hero.dir
	q.origin += hero.pos
	return q


func _draw() -> void:
	if what == "":
		return
	var back := _back()
	for h: Array in HANGS[what]:
		var n: String = h[0]
		var s: Dictionary = spec[n]
		if not pictures.has(n):
			pictures[n] = Art.picture("res://art/arms/%s.png" % n)
		var at := _strap(h, back)
		var way := Vector2.from_angle(deg_to_rad(lerpf(h[1], minf(HANGS[what][0][1], h[1] + 16.0), slips)) + turn)      # two of them close up
		var px: float = s.px
		var x := way * C / px
		var y: Vector2 = Vector2(-way.y, way.x) * C / px * h[5]
		var o: Vector2 = at * C - x * (s.grip[0] + _held(h) * px) - y * s.grip[1]
		draw_set_transform_matrix(Transform2D(Vector2(x.x * hero.dir, x.y), Vector2(y.x * hero.dir, y.y), Vector2(o.x * hero.dir, o.y)))
		var whole := Rect2(Vector2.ZERO, pictures[n].get_size())
		if plus > 0:                                                # with paper around it for its light
			var more := Edge.GROW * px / C
			whole = whole.grow(more)
			Edge.alone(skin, n, pictures[n].get_size(), Vector2(s.grip[0], s.grip[1]), px)
		draw_texture_rect_region(pictures[n], whole, whole)
