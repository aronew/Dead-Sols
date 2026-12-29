class_name InkSprite
extends Node2D
## Plays drawings from an atlas. Each drawing is held for a whole number of 60 Hz ticks, like hand animation.

const SHADER := preload("res://src/ink_sprite.gdshader")

var who := ""
var clips := {}
var clip: Art.Clip
var index := 0
var left := 0           ## ticks left on this drawing
var time := 0           ## ticks since the clip started
var flip := false:
	set(v):
		if v != flip:
			flip = v
			queue_redraw()
var rate := 1.0         ## playback speed (run speed matches ground speed); less than 0: backwards
var _acc := 0.0
var squash := Vector2.ONE
var lean := 0.0         ## slant of the whole drawing, sideways per cell of height
var tilt := 0.0:        ## turned about her feet: she lies along a slope
	set(v):
		if v != tilt:
			tilt = v
			queue_redraw()
var breathing := false
var breath := 0.0
var turn := 0:          ## which of the pictures that take turns lies on top of it now (Art.Frame.runs)
	set(v):
		if v != turn:
			turn = v
			queue_redraw()
var jolt := Vector2.ZERO:                 ## something shakes her: how far off she is drawn, in pixels of the stage
	set(v):
		if v != jolt:
			jolt = v
			queue_redraw()
var bent := Vector3.ZERO:                 ## her upper body turned about her hips, on top of the drawing: by how much, and how far to the front and
	set(v):                               ## down it moves with that, in cells. For the ticks between two drawings that lie far apart
		if v != bent:
			bent = v
			queue_redraw()
var _drawn := Vector3.ZERO
var _beats := 0
var plus := 0           ## how far what she carries has been worked on: its edge has a light of its own then (Edge),
var beside := -1        ## the same of a second weapon that is in the drawing (a sword she puts on her back). -1: there is none
var kinds := Vector2i.ZERO                ## and which look the two of them have (Edge.kind). All three are set by lit
var gone := false       ## the weapon is taken out of the drawing: her hand is empty. The same lit does that
var cut := -INF:        ## nothing of the drawing is seen above this line, in cells from her feet: something else is drawn there (Sip)
	set(v):
		if v != cut:
			cut = v
			queue_redraw()

const MESH := Vector2i(16, 10)            ## so many pieces a drawing that bends is cut into


func setup(set_name: String, first := "idle") -> void:
	who = set_name
	clips = Art.sets[set_name]
	var m := ShaderMaterial.new()
	m.shader = SHADER
	material = m
	play(first)


func play(n: String, restart := false) -> void:
	if clip and clip.name == n and not restart:
		return
	if not clips.has(n):
		if not who in Art.FOES:
			push_error("%s has no clip %s" % [who, n])
		clips[n] = Art.same(clips["idle"], n)               # not drawn yet
	clip = clips[n]
	index = 0
	time = 0
	_acc = 0.0
	left = clip.frames[0].ticks
	queue_redraw()


## Its material with or without the light of a weapon. All at once, and with the drawings it is for, or a set would learn how its weapon lies for nothing.
func lit(worked: int, looks: Vector2i, second := -1, without := false) -> void:
	if worked == plus and looks == kinds and second == beside and without == gone:
		return
	plus = worked
	kinds = looks
	beside = second
	gone = without
	var m := material as ShaderMaterial
	var on := plus > 0 or beside > 0 or gone
	m.shader = Edge.SHADER if on else SHADER
	if on:
		Edge.learn(who)
		Edge.colours(m, plus, kinds.x, kinds.y)
		m.set_shader_parameter("beside", beside)
		m.set_shader_parameter("gone", gone)
	queue_redraw()


## Other drawings of the same figure, such as with another weapon in her hands: she goes on where she was. what: the name of it in there.
## worked, looks: the light of that weapon. without: and that weapon is not there.
func swap(set_name: String, what: String, worked := 0, looks := Vector2i.ZERO, without := false) -> void:
	who = set_name
	clips = Art.sets[set_name]
	lit(worked, looks, -1, without)
	if plus > 0:
		Edge.learn(who)
	var at := time
	clip = clips.get(what, clips["idle"])
	if clip.loop:
		at = at % clip.total
	seek(at)
	time = maxi(at, 0)


func seek(tick: int) -> void:
	index = 0
	time = tick
	left = clip.frames[0].ticks
	while tick >= left and index < clip.frames.size() - 1:
		tick -= left
		index += 1
		left = clip.frames[index].ticks
	left -= tick
	queue_redraw()


func finished() -> bool:
	return not clip.loop and time >= clip.total


func tick() -> void:
	_acc += rate
	while _acc >= 1.0:
		_acc -= 1.0
		time += 1
		left -= 1
		if left <= 0:
			if index < clip.frames.size() - 1:
				index += 1
			elif clip.loop:
				index = 0
			else:
				left = 1
				continue
			left = clip.frames[index].ticks
			queue_redraw()
	while _acc <= -1.0:                         # backwards: somebody who walks away from what he looks at
		_acc += 1.0
		time = maxi(time - 1, 0)
		left += 1
		if left > clip.frames[index].ticks:
			index = posmod(index - 1, clip.frames.size()) if clip.loop else maxi(index - 1, 0)
			left = 1
			queue_redraw()
	if squash != Vector2.ONE:
		squash = squash.lerp(Vector2.ONE, 0.22)
		if squash.distance_to(Vector2.ONE) < 0.004:
			squash = Vector2.ONE
		queue_redraw()
	if plus > 0 or beside > 0:                  # its light runs on in steps, like everything that is drawn
		_beats += 1
		if _beats % 7 == 0:
			(material as ShaderMaterial).set_shader_parameter("beat", _beats / 7 % 400 * 0.35)
	breath = breath + 1.0 / 60.0 if breathing else 0.0
	var full := _lung()
	var now := Vector3(lean + 0.010 * full * (1.0 if flip else -1.0), 0.015 * full, 0.0)
	if now.distance_to(_drawn) > 0.0004:
		_drawn = now
		queue_redraw()


## A slow breath, 0 empty to 1 full: in quickly, out slowly, then a short rest. The feet stay; chest and head rise and lean back
## by a few pixels.
func _lung() -> float:
	if not breathing:
		return 0.0
	var u := fposmod(breath / 2.8, 1.0)
	return smoothstep(0.0, 0.38, u) * (1.0 - smoothstep(0.46, 0.92, u))


func frame() -> Art.Frame:
	return clip.frames[index]


## A named point of the current drawing, in cells from the feet, already mirrored.
func anchor(n: String, fallback := Vector2(0, -1.2)) -> Vector2:
	var p: Vector2 = frame().at.get(n, fallback)
	if bent != Vector3.ZERO:
		p = _bends(p)
	return Vector2((-p.x if flip else p.x) * squash.x - p.y * squash.y * _drawn.x, p.y * squash.y).rotated(tilt)


## Where a point of the drawing goes when she bends. Her legs stay where they are, everything over her hips turns about them. What she
## holds out ahead of her only goes along with her shoulder and points where it pointed. p: from her feet, as if she faced right.
func _bends(p: Vector2) -> Vector2:
	var at := frame().at
	var hips: Vector2 = at.get("hips", Vector2(0, -1.0))
	var neck: Vector2 = at.get("neck", hips + Vector2(0, -0.55))
	var far := p - hips
	var over := maxf(smoothstep(0.0, 0.34, far.dot((neck - hips).normalized())), smoothstep(0.10, 0.36, -far.y))
	var arm := smoothstep(0.28, 0.66, p.x - neck.x) * smoothstep(0.10, 0.36, -far.y)
	var held := smoothstep(0.72, 0.95, p.x - neck.x)         # what reaches out further than her knee, also where it hangs lower than her hips
	if at.has("tip"):                                        # and the blade, ahead of her or behind her
		var hand: Vector2 = at.hand
		var rod := (at.tip as Vector2) - hand
		held = maxf(held, smoothstep(0.0, 0.2, (p - hand).dot(rod) / rod.length_squared()) * (1.0 - smoothstep(0.24, 0.44, absf((p - hand).cross(rod.normalized())))) * smoothstep(0.25, 0.55, absf(far.x)))
	over = maxf(over, held)
	arm = maxf(arm, held)
	var go := (far.rotated(bent.x) - far).lerp((neck - hips).rotated(bent.x) - (neck - hips), arm)
	return p + (go + Vector2(bent.y, bent.z)) * over


## A drawing on a net of small pieces, so that it can bend.
func _draw_bent(tex: Texture2D, dst: Rect2, src: Rect2) -> void:
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var ids := PackedInt32Array()
	var size := tex.get_size()
	for j in MESH.y + 1:
		for i in MESH.x + 1:
			var u := Vector2(float(i) / MESH.x, float(j) / MESH.y)
			pts.append(_bends((dst.position + dst.size * u) / Art.CELL) * Art.CELL)
			uvs.append((src.position + src.size * u) / size)
			if i < MESH.x and j < MESH.y:
				var k := j * (MESH.x + 1) + i
				ids.append_array([k, k + 1, k + MESH.x + 1, k + 1, k + MESH.x + 2, k + MESH.x + 1])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), ids, pts, PackedColorArray([Color.WHITE]), uvs, PackedInt32Array(), PackedFloat32Array(), tex.get_rid())


func set_flash(c: Color, amount: float) -> void:
	c.a = amount
	(material as ShaderMaterial).set_shader_parameter("flash", c)


## How the drawing is laid on the sheet: mirrored, stretched, slanted, turned about her feet.
func laid() -> Transform2D:
	var high := squash.y * (1.0 + _drawn.y)
	return Transform2D(tilt, Vector2.ZERO) * Transform2D(Vector2(-squash.x if flip else squash.x, 0.0), Vector2(-_drawn.x * high, high), jolt)


func _draw() -> void:
	var f := frame()
	if f.tex == null:
		Art.brings(f)
	draw_set_transform_matrix(laid())
	var draws: Callable = draw_texture_rect_region if bent == Vector3.ZERO else _draw_bent
	var over: Array = [] if f.runs.is_empty() else f.runs[turn % f.runs.size()]
	var on := f.dst
	var from := f.src
	if plus > 0 or beside > 0 or gone:
		var m := material as ShaderMaterial
		Edge.dress(m, f.get_meta("edge", []))
		if gone:
			m.set_shader_parameter("hilt", Edge.hilt("katana"))
		Edge.paper(m, f.src, f.dst)
		Edge.paper(m, over[1] if over else Rect2(), over[2] if over else Rect2(), true)
		m.set_shader_parameter("edge_mask", f.get_meta("mask", null))
		m.set_shader_parameter("ground", f.get_meta("ground", 1e6))
		var g := Edge.grown(f.dst, f.src)
		on = g[0]
		from = g[1]
	if cut > -INF:
		var less := maxf(cut * Art.CELL - on.position.y, 0.0)
		from = from.grow_side(SIDE_TOP, -less * from.size.y / on.size.y)
		on = on.grow_side(SIDE_TOP, -less)
	draws.call(f.tex, on, from)
	if over:
		draws.call(over[0], over[2], over[1])
