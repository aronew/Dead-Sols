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
var _drawn := Vector3.ZERO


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


## Other drawings of the same figure, such as with another weapon in her hands: she goes on where she was. what: the name of it in there.
func swap(set_name: String, what: String) -> void:
	who = set_name
	clips = Art.sets[set_name]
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
	return Vector2((-p.x if flip else p.x) * squash.x - p.y * squash.y * _drawn.x, p.y * squash.y)


func set_flash(c: Color, amount: float) -> void:
	c.a = amount
	(material as ShaderMaterial).set_shader_parameter("flash", c)


func _draw() -> void:
	var f := frame()
	var high := squash.y * (1.0 + _drawn.y)
	draw_set_transform_matrix(Transform2D(Vector2(-squash.x if flip else squash.x, 0.0), Vector2(-_drawn.x * high, high), jolt))
	draw_texture_rect_region(f.tex, f.dst, f.src)
	if not f.runs.is_empty():
		var r: Array = f.runs[turn % f.runs.size()]
		draw_texture_rect_region(r[0], r[2], r[1])
