class_name Worn
extends Node2D
## The one of her two weapons she does not use right now. It hangs across her back, behind her, the grip over her shoulder, and because it
## is only tied on it follows every bend of her back a moment late.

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
const SWINGS := {"laser": 0.10, "smg": 0.10, "double": 0.10}      ## how far it swings out behind her when she bends forward; a sword hangs loosely

var hero: Hero
var what := ""                  ## the weapon that hangs there now
var turn := 0.0                 ## how far it has turned with her back,
var turning := 0.0              ## and how fast it still turns
var dir := 1.0
var spec := {}
var pictures := {}
var skin := ShaderMaterial.new()


func _init(h: Hero) -> void:
	hero = h
	spec = Art.read_json("res://art/arms/arms.json")
	skin.shader = InkSprite.SHADER
	material = skin
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func tick() -> void:
	var a := hero.arm.on_her_back()
	var n := a.name if a else ""
	visible = n != ""
	if not visible:
		what = n
		return
	var back := _back()
	var lean := atan2(back.x, -back.y)
	var fall := clampf((hero.pos.y - hero.last.y) * 1.1, -0.16, 0.30)       # falling, its lower end lifts
	var goal: float = lean + fall + (SWINGS.get(n, 0.9) if lean > 0.0 else -0.55) * sin(lean) * maxf(cos(lean), 0.0) + clampf(absf(hero.pos.x - hero.last.x) * 0.7, 0.0, 0.12)
	goal = _over_the_floor(n, back, goal)
	if what == "" or dir != hero.dir:
		turn = goal
		turning = 0.0
	if what != n:
		turning = -0.20                                         # it has just been thrown over her shoulder
	what = n
	dir = hero.dir
	turning = (turning + wrapf(goal - turn, -PI, PI) * 0.34) * 0.60
	turn = wrapf(turn + turning, -PI, PI)
	var stops := _over_the_floor(n, back, turn)
	if absf(wrapf(stops - turn, -PI, PI)) > 0.001:
		turn = wrapf(stops, -PI, PI)
		turning = 0.0
	skin.set_shader_parameter("flash", hero.sash.flat)
	queue_redraw()


## A long one does not go through the floor when she kneels: its end slides along it instead.
func _over_the_floor(n: String, back: Vector2, goal: float) -> float:
	var gap := 0.0 if hero.grounded else hero.floor_gap()
	if gap > 2.5:
		return goal
	var h: Array = HANGS[n][0]
	var s: Dictionary = spec[h[0]]
	var long: float = (s.size[0] - s.grip[0]) / s.px - h[2]
	var high: float = gap - hero.sprite.anchor("hips", Vector2(0, -1.0)).y - back.y * h[3]
	var way := wrapf(deg_to_rad(h[1]) + goal, -PI, PI)
	if long * sin(way) < high - 0.05:
		return goal
	var most := asin(clampf((high - 0.05) / long, 0.0, 1.0))
	return (most if way < PI * 0.5 - 0.15 else PI - most) - deg_to_rad(h[1])


## From her hips to her neck, for a hero who faces right.
func _back() -> Vector2:
	var way := hero.sprite.anchor("neck", Vector2(0, -1.6)) - hero.sprite.anchor("hips", Vector2(0, -1.0))
	return Vector2(way.x * hero.dir, way.y)


func _draw() -> void:
	if what == "":
		return
	var back := _back()
	var up := back.normalized()
	var hips := hero.sprite.anchor("hips", Vector2(0, -1.0))
	hips.x *= hero.dir
	for h: Array in HANGS[what]:
		var n: String = h[0]
		var s: Dictionary = spec[n]
		if not pictures.has(n):
			pictures[n] = Art.picture("res://art/arms/%s.png" % n)
		var at: Vector2 = hips + back * h[3] + Vector2(up.y, -up.x) * h[4]
		var way := Vector2.from_angle(deg_to_rad(h[1]) + turn)
		var px: float = s.px
		var x := way * C / px
		var y: Vector2 = Vector2(-way.y, way.x) * C / px * h[5]
		var o: Vector2 = at * C - x * (s.grip[0] + h[2] * px) - y * s.grip[1]
		draw_set_transform_matrix(Transform2D(Vector2(x.x * hero.dir, x.y), Vector2(y.x * hero.dir, y.y), Vector2(o.x * hero.dir, o.y)))
		draw_texture(pictures[n], Vector2.ZERO)
