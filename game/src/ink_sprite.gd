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
var rate := 1.0         ## playback speed (run speed matches ground speed)
var _acc := 0.0
var squash := Vector2.ONE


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
	clip = clips[n]
	index = 0
	time = 0
	_acc = 0.0
	left = clip.frames[0].ticks
	queue_redraw()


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
	if squash != Vector2.ONE:
		squash = squash.lerp(Vector2.ONE, 0.22)
		if squash.distance_to(Vector2.ONE) < 0.004:
			squash = Vector2.ONE
		queue_redraw()


func frame() -> Art.Frame:
	return clip.frames[index]


## A named point of the current drawing, in cells from the feet, already mirrored.
func anchor(n: String, fallback := Vector2(0, -1.2)) -> Vector2:
	var p: Vector2 = frame().at.get(n, fallback)
	return Vector2(-p.x if flip else p.x, p.y)


func set_flash(c: Color, amount: float) -> void:
	c.a = amount
	(material as ShaderMaterial).set_shader_parameter("flash", c)


func _draw() -> void:
	var f := frame()
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(-squash.x if flip else squash.x, squash.y))
	draw_texture_rect_region(f.tex, f.dst, f.src)
