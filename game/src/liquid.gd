class_name Liquid
extends SubViewport
## Blood and oil in the air: a picture of how much of it there is at every point, not of the drops themselves. What comes close runs
## into one with a neck between, and the edge is drawn sharp where the amount reaches a half (liquid.gdshader).
## Red: in front of everybody. Green: behind them. Blue: how much of it is oil.

const C := Art.CELL
const SOFT := 1.848                 ## a drop is felt this much further out than it is seen
const MOST := 640

var ink := Node2D.new()             ## the ribbons
var dots := MultiMeshInstance2D.new()
var many := MultiMesh.new()         ## the single drops
var front := Node2D.new()           ## the two sheets that show it all
var back := Node2D.new()
var area: Array[Rect2] = [Rect2(), Rect2()]
var points := PackedVector2Array()
var spots := PackedVector2Array()
var amounts := PackedColorArray()
var order := PackedInt32Array()
var buffer := PackedFloat32Array()
var n := 0
var blind := DisplayServer.get_name() == "headless"


func _init() -> void:
	disable_3d = true
	transparent_bg = true
	size = Vector2i(16, 16)
	size_2d_override_stretch = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	ink.material = _painted(preload("res://src/liquid_dab.gdshader"))
	ink.draw.connect(_draw_ink)
	add_child(ink)
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	many.mesh = q
	many.transform_format = MultiMesh.TRANSFORM_2D
	many.use_colors = true
	many.instance_count = MOST
	many.visible_instance_count = 0
	buffer.resize(MOST * 12)
	dots.multimesh = many
	dots.material = _painted(preload("res://src/liquid_drop.gdshader"))
	# the engine only measures it once, while it is still empty, and would then think that it is out of the picture
	RenderingServer.canvas_item_set_custom_rect(dots.get_canvas_item(), true, Rect2(-1e7, -1e7, 2e7, 2e7))
	add_child(dots)
	for k in 2:
		var on := front if k == 0 else back
		var s := _painted(preload("res://src/liquid.gdshader"))
		s.set_shader_parameter("behind", k)
		s.set_shader_parameter("blood", Gore.BLOOD)
		s.set_shader_parameter("blood_dark", Gore.BLOOD_DARK)
		s.set_shader_parameter("blood_light", Gore.BLOOD_LIGHT)
		s.set_shader_parameter("oil", Gore.OIL)
		s.set_shader_parameter("oil_dark", Gore.OIL_DARK)
		s.set_shader_parameter("oil_light", Gore.OIL_LIGHT)
		s.set_shader_parameter("flow", get_texture())
		on.material = s
		on.draw.connect(func() -> void:
			if area[k].size.x > 0.0:
				on.draw_rect(area[k], Color.WHITE))


func _painted(with: Shader) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = with
	return m


func begin() -> void:
	points.clear()
	spots.clear()
	amounts.clear()
	order.clear()
	n = 0
	area = [Rect2(), Rect2()]


## at: where it is, r: how far it is seen, both in pixels of the stage. way: where it flies. tail: how far that draws it out, in radii.
func drop(at: Vector2, r: float, way: Vector2, tail: float, behind: bool, oil: bool) -> void:
	if n >= MOST:
		return
	var big := r * SOFT
	var i := n * 12
	n += 1
	tail = maxf(tail / SOFT, 1.0)
	var half := big * (1.0 + tail)
	var mid := at + way * (big * (1.0 - tail) * 0.5)
	buffer[i] = way.x * half
	buffer[i + 1] = -way.y * big * 2.0
	buffer[i + 3] = mid.x
	buffer[i + 4] = way.y * half
	buffer[i + 5] = way.x * big * 2.0
	buffer[i + 7] = mid.y
	buffer[i + 8] = 0.0 if behind else 1.0
	buffer[i + 9] = 1.0 if behind else 0.0
	buffer[i + 10] = 1.0 if oil else 0.0
	buffer[i + 11] = tail
	var k := 1 if behind else 0
	area[k] = area[k].expand(at) if area[k].size.x > 0.0 else Rect2(at, Vector2.ONE)


## A row of points with the radius at each.
func ribbon(at: PackedVector2Array, r: PackedFloat32Array, behind: bool, oil: bool) -> void:
	var last := at.size() - 1
	var c := Color(0.0 if behind else 1.0, 1.0 if behind else 0.0, 1.0 if oil else 0.0)
	var box := area[1 if behind else 0]
	if box.size.x <= 0.0:
		box = Rect2(at[0], Vector2.ONE)
	var first := points.size()
	var from := at[0]
	for i in last + 1:
		var here := at[i]
		var to := at[mini(i + 1, last)]
		var b := (to - from).normalized().orthogonal() * r[i] * SOFT
		points.append(here - b)
		points.append(here + b)
		from = here
		box = box.expand(here)
	for i in last + 1:
		spots.append(Vector2(0, -1))
		spots.append(Vector2(0, 1))
		amounts.append(c)
		amounts.append(c)
	for k in range(first, first + last * 2, 2):
		order.append(k)
		order.append(k + 1)
		order.append(k + 3)
		order.append(k)
		order.append(k + 3)
		order.append(k + 2)
	area[1 if behind else 0] = box
	_end(first, (at[0] - at[1]).normalized() * r[0] * SOFT, c)
	_end(first + last * 2, (at[last] - at[last - 1]).normalized() * r[last] * SOFT, c)


## A round end on a ribbon, out: how far it reaches.
func _end(k: int, out: Vector2, c: Color) -> void:
	var i := points.size()
	points.append(points[k])
	points.append(points[k + 1])
	points.append(points[k + 1] + out)
	points.append(points[k] + out)
	spots.append(Vector2(0, -1))
	spots.append(Vector2(0, 1))
	spots.append(Vector2(1, 1))
	spots.append(Vector2(1, -1))
	for j in 4:
		amounts.append(c)
	order.append(i)
	order.append(i + 1)
	order.append(i + 2)
	order.append(i)
	order.append(i + 2)
	order.append(i + 3)


## Now it can be drawn: the same part of the level at the same size as the sheet of the characters.
func done(stage: SubViewport, world: Node2D) -> void:
	var any := (n > 0 or not order.is_empty()) and not blind
	front.visible = any
	back.visible = any
	render_target_update_mode = SubViewport.UPDATE_ONCE if any else SubViewport.UPDATE_DISABLED
	if not any:
		return
	var px := stage.size / (2 if stage.size.y > 1300 else 1)
	if size != px:
		size = px
	if size_2d_override != stage.size_2d_override:
		size_2d_override = stage.size_2d_override
	ink.transform = world.transform
	ink.queue_redraw()
	dots.transform = world.transform
	many.visible_instance_count = n
	if n > 0:
		many.buffer = buffer
	var whole := Vector2(stage.size_2d_override)
	for k in 2:
		var on := front if k == 0 else back
		if area[k].size.x > 0.0:
			area[k] = area[k].grow(80.0)
		(on.material as ShaderMaterial).set_shader_parameter("fit", Vector4(world.scale.x / whole.x, world.scale.y / whole.y, world.position.x / whole.x, world.position.y / whole.y))
		on.queue_redraw()


func _draw_ink() -> void:
	if not order.is_empty():
		RenderingServer.canvas_item_add_triangle_array(ink.get_canvas_item(), order, points, amounts, spots)
