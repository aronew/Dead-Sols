class_name BackHand
extends Node2D
## One of the two porcelain hands on the Rackmother's back: a sleeve on its post, a rod that slides out of it, and the hand. None of it is on her
## own drawings. It is always on its way to where it is told to be (aim), a spring in the world, so it trails when she walks and swings on when she
## stops. Pictures: art/blender/rackhand.py, twelve directions of every shape; the last few degrees are turned here.
## Places are in cells from her feet as if she faced right, angles in degrees up from straight ahead.

const TURNS := 12
const SLEEVE := 0.34            ## from the joint to the end of the sleeve
const LONGEST := 2.2            ## the rod does not slide out further than this
const ROD := Color("434861")
const ROD_LIT := Color("766770")
const ROD_DARK := Color("2a2d42")

var mob: Mob
var post := ""                  ## the named point of her drawings it sits on
var at := Vector2.ZERO          ## its wrist, in the level
var vel := Vector2.ZERO
var angle := 0.0
var spin := 0.0
var goal := Vector2.ZERO
var goal_angle := 0.0
var stiff := 0.14               ## how hard it is pulled there,
var loose := 0.42               ## and how much of its speed that eats
var shape := "rest"
var bends := 1                  ## which way its fingers bend: 1 down when it points ahead, -1 up
var fixed := Vector2.INF        ## it holds on to this place of the level
var foot := Vector2.ZERO        ## the joint on its post, as if she faced right
var gone := false               ## broken off: only the sleeve and the end of a rod are left
var cracked := 0.0              ## how much of what it can take it has taken
var rods := Node2D.new()


func setup(who: Mob, on: String, first: Vector2, way: float, bend: int) -> void:
	mob = who
	post = on
	bends = bend
	angle = way
	goal_angle = way
	goal = first
	var m := ShaderMaterial.new()
	m.shader = InkSprite.SHADER
	material = m
	rods.show_behind_parent = true
	rods.material = Pen.FLAT
	rods.draw.connect(_draw_rods)
	add_child(rods)
	at = mob.pos + Vector2(first.x * mob.dir, first.y)


## Where it should be, from her feet; which way it should point; what the fingers do.
func aim(to: Vector2, way: float, as_ := "", k := 0.14, c := 0.42) -> void:
	goal = to
	goal_angle = way
	stiff = k
	loose = c
	if as_:
		shape = as_


## Its rods run behind her instead of before her face; the hand itself stays where it is.
func behind(yes: bool) -> void:
	if yes == (rods.get_parent() == mob):
		return
	rods.reparent(mob if yes else self, false)
	rods.show_behind_parent = not yes
	if yes:
		mob.move_child(rods, mob.sprite.get_index())


func joint() -> Vector2:
	var p := mob.sprite.anchor(post, Vector2(0, -2.6))
	return Vector2(p.x * mob.dir, p.y)


func tick() -> void:
	foot = joint()
	var to := mob.pos + Vector2(goal.x * mob.dir, goal.y)
	if fixed.is_finite():
		to = fixed
	vel += (to - at) * stiff - vel * loose
	at += vel
	var off := own(at) - foot
	if off.length() > LONGEST and not fixed.is_finite():
		at = mob.pos + Vector2((foot.x + off.normalized().x * LONGEST) * mob.dir, foot.y + off.normalized().y * LONGEST)
	spin += (wrapf(goal_angle - angle, -180.0, 180.0)) * stiff - spin * loose
	angle = wrapf(angle + spin, -180.0, 180.0)
	if mob.flash > 0:
		(material as ShaderMaterial).set_shader_parameter("flash", Art.CREAM)
	else:
		(material as ShaderMaterial).set_shader_parameter("flash", Color(Art.CREAM, 0.0))
	queue_redraw()
	rods.queue_redraw()


## She has turned round: it stays where it is and is told where to go from there, only its angle is counted the other way.
func turned() -> void:
	angle = wrapf(180.0 - angle, -180.0, 180.0)
	spin = -spin


func own(p: Vector2) -> Vector2:
	return Vector2((p.x - mob.pos.x) * mob.dir, p.y - mob.pos.y)


## The middle of its palm, and the end of its middle finger, in the level.
func point(what := "palm") -> Vector2:
	var f := _picture(shape + ("_p" if bends > 0 else "_m"), angle)
	var p: Vector2 = (f[0] as Art.Frame).at.get(what, Vector2.ZERO)
	p = p.rotated(f[1])
	return at + Vector2(p.x * mob.dir, p.y)


## The nearest of the twelve pictures, and how far it has to be turned.
func _picture(clip: String, way: float) -> Array:
	var frames: Array[Art.Frame] = (Art.sets["rackhand"][clip] as Art.Clip).frames
	var k := roundi(way * TURNS / 360.0)
	return [frames[posmod(k, TURNS)], -deg_to_rad(way - k * 360.0 / TURNS)]


func _way_out() -> Vector2:
	var v := own(at) - foot
	return v if v.length() > 0.02 else Vector2(0.02, -0.02)


func _draw_rods() -> void:
	if not Art.sets.has("rackhand"):
		return
	foot = joint()                                          # her drawing may have changed since the tick
	rods.draw_set_transform(Vector2.ZERO, 0.0, Vector2(mob.dir, 1.0))
	var way := _way_out()
	var d := way.normalized()
	var a := (foot + d * (SLEEVE - 0.06)) * Art.CELL
	var b := (own(at) - Vector2.from_angle(-deg_to_rad(angle)) * 0.20) * Art.CELL
	if gone:                                                # snapped off, not far from the sleeve
		b = a + d * 26.0
	if (b - a).dot(d) < 2.0:
		return
	var n := (b - a).normalized().orthogonal()
	if n.y > 0.0:
		n = -n
	var far := (b - a).length()
	var mid := a + (b - a) * clampf(0.62 + 6.0 / far, 0.0, 1.0)
	for q: Array in [[a, b, 5.4], [a, mid, 7.8]]:                              # the inner rod, and the one it slides out of
		_strip(q[0], q[1], n, q[2] + 1.4, q[2] + 1.4, Art.INK)
		_strip(q[0], q[1] - (b - a).normalized() * 1.4, n, q[2], q[2], ROD)
		_strip(q[0], q[1] - (b - a).normalized() * 1.4, n, -q[2] * 0.25, q[2], ROD_DARK)
		_strip(q[0], q[1] - (b - a).normalized() * 1.4, n, q[2] * 0.72, -q[2] * 0.42, ROD_LIT)


func _strip(a: Vector2, b: Vector2, n: Vector2, up: float, down: float, c: Color) -> void:
	rods.draw_colored_polygon(PackedVector2Array([a + n * up, b + n * up, b - n * down, a - n * down]), c)


func _draw() -> void:
	if not Art.sets.has("rackhand"):
		return
	foot = joint()
	if not gone:
		_lay(shape + ("_p" if bends > 0 else "_m"), own(at), angle)
		if cracked > 0.3:
			_cracks()
	_lay("sleeve", foot, -rad_to_deg(_way_out().angle()))


## Thin lines run over the porcelain, more of them with every blow.
func _cracks() -> void:
	draw_set_transform_matrix(Transform2D(0.0, Vector2(mob.dir, 1.0), 0.0, Vector2.ZERO) * Transform2D(-deg_to_rad(angle), own(at) * Art.CELL))
	var m := Vector2(1.0, bends) * Art.CELL
	draw_polyline(PackedVector2Array([Vector2(0.06, -0.10) * m, Vector2(0.17, 0.02) * m, Vector2(0.15, 0.10) * m, Vector2(0.30, 0.19) * m]), Art.INK, 1.6)
	if cracked > 0.6:
		draw_polyline(PackedVector2Array([Vector2(0.17, 0.02) * m, Vector2(0.28, -0.03) * m, Vector2(0.36, 0.05) * m]), Art.INK, 1.6)


func _lay(clip: String, where: Vector2, way: float) -> void:
	var f := _picture(clip, way)
	var pic: Art.Frame = f[0]
	draw_set_transform_matrix(Transform2D(0.0, Vector2(mob.dir, 1.0), 0.0, Vector2.ZERO) * Transform2D(f[1] as float, where * Art.CELL))
	draw_texture_rect_region(pic.tex, pic.dst, pic.src)
