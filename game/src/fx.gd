class_name Fx
extends Node2D
## Every effect is a small drawing with an ink outline, shown for a few ticks. No soft glows, no smoke textures.

const C := Art.CELL

class Slash:
	var owner: Node2D
	var at: Vector2          ## centre, cells from the owner's feet
	var r: Vector2
	var tilt := 0.0
	var a0 := 0.0
	var a1 := 0.0
	var wide := 0.4
	var dir := 1.0
	var t := 0
	var life := 9
	var fill: Color
	var edge: Color

class Bit:
	var kind: String
	var pos: Vector2         ## cells
	var vel: Vector2
	var size := 0.1
	var rot := 0.0
	var spin := 0.0
	var t := 0
	var life := 20
	var grav := 0.0
	var drag := 1.0
	var col: Color
	var ground := 1000.0
	var pts: PackedVector2Array
	var frame: Art.Frame
	var flip := false

var trail := Node2D.new()    ## afterimages; sits behind the characters
var slashes: Array[Slash] = []
var bits: Array[Bit] = []
var room: Room
var hours: Hours
var rng := RandomNumberGenerator.new()


func _init() -> void:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type canvas_item; varying vec4 v; void vertex() { v = COLOR; } void fragment() { COLOR = vec4(v.rgb, texture(TEXTURE, UV).a * v.a); }"
	trail.material = m
	trail.draw.connect(_draw_trail)


func _draw_trail() -> void:
	for b in bits:
		if b.kind == "ghost":
			_ghost(b)


func _bit(kind: String, pos: Vector2, life: int, size: float, col: Color, vel := Vector2.ZERO) -> Bit:
	var b := Bit.new()
	b.kind = kind
	b.pos = pos
	b.life = life
	b.size = size
	b.col = col
	b.vel = vel
	bits.append(b)
	return b


# ------------------------------------------------------------------ the vocabulary
func slash(who: Node2D, dir: float, at: Vector2, r: Vector2, a0: float, a1: float, wide: float, tilt := 0.0, enemy := false, life := 9) -> void:
	var s := Slash.new()
	s.owner = who
	s.dir = dir
	s.at = at
	s.r = r
	s.a0 = deg_to_rad(a0)
	s.a1 = deg_to_rad(a1)
	s.wide = wide
	s.tilt = deg_to_rad(tilt)
	s.life = life
	s.fill = Art.DANGER if enemy else Art.CREAM
	s.edge = Color("ffd0c4") if enemy else Art.GOLD
	slashes.append(s)


func star(pos: Vector2, size: float, gold := false) -> void:
	var b := _bit("star", pos, 8, size, Art.GOLD if gold else Art.CREAM)
	b.rot = rng.randf_range(0, TAU)
	var n := 9
	for k in n * 2:
		var a := TAU * k / (n * 2.0)
		var rr := (rng.randf_range(0.62, 1.12) if k % 2 == 0 else rng.randf_range(0.20, 0.30))
		b.pts.append(Vector2(cos(a), sin(a)) * rr)


func streaks(pos: Vector2, dir: float, n := 5, speed := 0.42) -> void:
	for k in n:
		var a := rng.randf_range(-0.55, 0.55)
		var v := Vector2(cos(a) * dir, sin(a)) * speed * rng.randf_range(0.7, 1.3)
		var b := _bit("streak", pos + v, rng.randi_range(6, 10), rng.randf_range(0.03, 0.055), Art.CREAM, v)
		b.drag = 0.80


func splat(pos: Vector2, dir: float, n := 9, col := Color("2a1838"), up := 0.10) -> void:
	for k in n:
		var a := rng.randf_range(-0.9, 0.5)
		var sp := rng.randf_range(0.08, 0.34)
		var b := _bit("drop", pos + Vector2(rng.randf_range(-.15, .15), rng.randf_range(-.3, .3)), rng.randi_range(20, 38), rng.randf_range(0.035, 0.11), col,
			Vector2(cos(a) * dir * sp, sin(a) * sp - up))
		b.grav = 0.011
		b.drag = 0.965
		b.ground = room.floor_below(b.pos.x, b.pos.y)


func puff(pos: Vector2, vel: Vector2, size := 0.16, life := 16) -> void:
	var b := _bit("puff", pos, life + rng.randi_range(-3, 3), size * rng.randf_range(0.75, 1.2), Color("e9f2dc"), vel)
	b.drag = 0.88


func dust(pos: Vector2, dir: float, n := 3, size := 0.15) -> void:
	for k in n:
		puff(pos + Vector2(rng.randf_range(-.12, .12), -0.05), Vector2(dir * rng.randf_range(0.03, 0.10), -rng.randf_range(0.005, 0.045)), size)


func land_dust(pos: Vector2, force: float) -> void:
	var n := 3 + int(force * 1.2)
	for k in mini(n, 8):
		var s := -1.0 if k % 2 == 0 else 1.0
		puff(pos + Vector2(s * rng.randf_range(0.1, 0.35), -0.05), Vector2(s * rng.randf_range(0.05, 0.10 + 0.012 * force), -rng.randf_range(0.0, 0.03)), 0.13 + 0.012 * force)


func ring(pos: Vector2, size: float, col := Art.CREAM, flat := 0.28, life := 14) -> void:
	var b := _bit("ring", pos, life, size, col)
	b.rot = flat


func glint(pos: Vector2, size := 0.9, col := Art.DANGER) -> void:
	_bit("glint", pos, 13, size, col)


func shards(pos: Vector2, dir: float, n: int, col: Color, size := 0.16) -> void:
	for k in n:
		var a := rng.randf_range(-2.4, -0.4)
		var sp := rng.randf_range(0.08, 0.24)
		var b := _bit("shard", pos + Vector2(rng.randf_range(-.2, .2), rng.randf_range(-.3, .3)), rng.randi_range(46, 80), size * rng.randf_range(0.5, 1.2), col,
			Vector2(cos(a) * sp + dir * 0.09, sin(a) * sp))
		b.grav = 0.012
		b.drag = 0.985
		b.spin = rng.randf_range(-0.35, 0.35)
		b.ground = room.floor_below(b.pos.x, b.pos.y)
		var m := rng.randi_range(3, 5)
		for q in m:
			var t := TAU * q / m + rng.randf_range(-0.3, 0.3)
			b.pts.append(Vector2(cos(t), sin(t)) * rng.randf_range(0.6, 1.1))


func ghost(sprite: InkSprite, pos: Vector2, col: Color, life := 14) -> void:
	var b := _bit("ghost", pos, life, 1.0, col)
	b.frame = sprite.frame()
	b.flip = sprite.flip


func rays(pos: Vector2, size := 1.0, col := Art.GOLD) -> void:
	_bit("rays", pos, 20, size, col)


func line(from: Vector2, to: Vector2, life := 10) -> void:
	var b := _bit("line", from, life, 0.05, Art.CREAM)
	b.vel = to - from


# ------------------------------------------------------------------ life
func tick() -> void:
	for s in slashes:
		s.t += 1
	slashes = slashes.filter(func(s: Slash) -> bool: return s.t < s.life and is_instance_valid(s.owner))
	for b in bits:
		b.t += 1
		if b.kind in ["drop", "shard", "streak", "puff"]:
			b.vel.y += b.grav
			b.vel *= b.drag
			b.pos += b.vel
			b.rot += b.spin
			if b.pos.y > b.ground:
				b.pos.y = b.ground
				if b.kind == "shard":
					b.vel = Vector2(b.vel.x * 0.55, -absf(b.vel.y) * 0.42)
					b.spin *= 0.5
					if absf(b.vel.y) < 0.02:
						b.vel = Vector2.ZERO
						b.spin = 0.0
				else:
					b.vel = Vector2.ZERO
					b.grav = 0.0
	bits = bits.filter(func(b: Bit) -> bool: return b.t < b.life)
	queue_redraw()
	trail.queue_redraw()


# ------------------------------------------------------------------ drawing
func _draw() -> void:
	for b in bits:
		match b.kind:
			"puff": _puff(b)
			"drop": _drop(b)
			"ring": _ring(b)
			"shard": _shard(b)
			"rays": _rays(b)
	for s in slashes:
		_slash(s)
	for b in bits:
		match b.kind:
			"star": _star(b)
			"streak": _streak(b)
			"glint": _glint(b)
			"line": _line(b)


## Filled band between two edges with the same number of points. Never fails to triangulate.
func band(a: PackedVector2Array, b: PackedVector2Array, col: Color) -> void:
	var n := a.size()
	var pts := a.duplicate()
	pts.append_array(b)
	var idx := PackedInt32Array()
	for i in n - 1:
		idx.append_array([i, i + 1, n + i, i + 1, n + i + 1, n + i])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, pts, PackedColorArray([col]))


func fan(pts: PackedVector2Array, centre: Vector2, col: Color) -> void:
	var p := PackedVector2Array([centre])
	p.append_array(pts)
	var idx := PackedInt32Array()
	var n := pts.size()
	for i in n:
		idx.append_array([0, i + 1, (i + 1) % n + 1])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, p, PackedColorArray([col]))


func outline(pts: PackedVector2Array, width: float, col := Art.INK) -> void:
	var p := pts.duplicate()
	p.append(pts[0])
	draw_polyline(p, col, width, true)


func _slash(s: Slash) -> void:
	var u := float(s.t - s.t % 2) / s.life           # drawn on twos
	var c := s.owner.position + s.at * Vector2(s.dir, 1.0) * C
	var tail := lerpf(s.a0, s.a1, clampf(u * 1.25 - 0.12, 0.0, 0.86))
	var w := s.wide * pow(1.0 - u, 0.8)
	_crescent(s, c, tail, s.a1, w, 1.0, 0.0, s.fill, true)
	if u < 0.62:
		_crescent(s, c, lerpf(tail, s.a1, 0.18), lerpf(tail, s.a1, 0.97), w * 0.30, 1.0 - w * 0.62, 0.0, s.edge, false)
	# two dry-brush lines outside the main stroke
	for k in 2:
		var off := 1.07 + 0.075 * k + u * 0.10
		var p := PackedVector2Array()
		var f0 := lerpf(tail, s.a1, 0.30 + 0.22 * k)
		var f1 := lerpf(tail, s.a1, 0.80 + 0.12 * k)
		for i in 13:
			p.append(_arc(s, c, lerpf(f0, f1, i / 12.0), off))
		draw_polyline(p, s.fill, 3.5 * (1.0 - u) + 0.8, true)


func _arc(s: Slash, c: Vector2, a: float, k: float) -> Vector2:
	var v := (Vector2(cos(a) * s.r.x, sin(a) * s.r.y) * k * C).rotated(s.tilt)
	v.x *= s.dir
	return c + v


func _crescent(s: Slash, c: Vector2, a0: float, a1: float, w: float, k: float, _g: float, col: Color, inked: bool) -> void:
	const N := 26
	var outer := PackedVector2Array()
	var inner := PackedVector2Array()
	for i in N + 1:
		var t := float(i) / N
		var a := lerpf(a0, a1, t)
		var th := w * pow(sin(PI * pow(t, 1.55)), 0.75)
		outer.append(_arc(s, c, a, k))
		inner.append(_arc(s, c, a, k - th))
	band(outer, inner, col)
	var p := outer.duplicate()
	var q := inner.duplicate()
	q.reverse()
	p.append_array(q)
	draw_polyline(p, Art.INK if inked else col, 4.0 if inked else 1.5, true)


func _star(b: Bit) -> void:
	var c := b.pos * C
	var u := float(b.t) / b.life
	var stage := b.t / 2
	var grow: float = [0.75, 1.15, 1.35, 1.5][mini(stage, 3)]
	var pts := PackedVector2Array()
	for i in b.pts.size():
		var thin := 1.0 if i % 2 == 0 else (1.0 - u * 1.1)
		pts.append(c + b.pts[i].rotated(b.rot) * b.size * grow * maxf(thin, 0.12) * C)
	fan(pts, c, b.col)
	outline(pts, 3.5)
	if stage == 0:
		draw_circle(c, b.size * 0.30 * C, Art.INK)


func _streak(b: Bit) -> void:
	var u := float(b.t) / b.life
	var a := b.pos * C
	var e := (b.pos - b.vel * 2.6) * C
	draw_line(a, e, Art.INK, b.size * 2.6 * (1.0 - u) * C + 3.0, true)
	draw_line(a, e, b.col, b.size * 2.0 * (1.0 - u) * C + 0.8, true)


func _drop(b: Bit) -> void:
	var u := float(b.t) / b.life
	var r := b.size * (1.0 - u * u) * C
	var p := b.pos * C
	var speed := b.vel.length()
	if speed > 0.03:                                  # a drop in flight: round head, long tapering tail
		var d := b.vel / speed
		var n := Vector2(-d.y, d.x)
		var tail := p - d * (r * 1.6 + speed * 2.4 * C)
		var pts := PackedVector2Array()
		for i in 9:
			var a := lerpf(-1.75, 1.75, i / 8.0)
			pts.append(p + (d * cos(a) + n * sin(a)) * r)
		pts.append(p - d * (r + speed * 0.7 * C) + n * r * 0.42)
		pts.append(tail)
		pts.append(p - d * (r + speed * 0.7 * C) - n * r * 0.42)
		fan(pts, p, b.col)
		outline(pts, 1.5, b.col)
	else:
		draw_set_transform(p, 0.0, Vector2(1.5, 0.45))
		draw_circle(Vector2.ZERO, r, b.col, true, -1.0, true)
		draw_set_transform(Vector2.ZERO)


func _puff(b: Bit) -> void:
	var u := float(b.t) / b.life
	var r := b.size * (0.55 + 0.75 * minf(u * 3.0, 1.0)) * (1.0 - pow(u, 2.5)) * C
	var p := b.pos * C
	draw_circle(p, r + 2.2, hours.shade(0.36), true, -1.0, true)     # dust has the colour of the stone it comes from
	draw_circle(p, r, hours.shade(0.90), true, -1.0, true)


func _ring(b: Bit) -> void:
	var u := float(b.t) / b.life
	var r := b.size * (1.0 - pow(1.0 - u, 3.0)) * C
	var pts := PackedVector2Array()
	for i in 41:
		var a := TAU * i / 40.0
		pts.append(b.pos * C + Vector2(cos(a), sin(a) * b.rot) * r)
	var w := 9.0 * (1.0 - u) + 0.8
	draw_polyline(pts, Art.INK, w + 3.5 * (1.0 - u), true)
	draw_polyline(pts, b.col, w, true)


func _glint(b: Bit) -> void:
	var u := float(b.t) / b.life
	var k := sin(PI * pow(u, 0.6))
	var c := b.pos * C
	var pts := PackedVector2Array()
	for i in 8:
		var a := TAU * i / 8.0 + u * 0.5
		var rr := b.size * k * (1.0 if i % 4 == 0 else (0.62 if i % 2 == 0 else 0.11))
		pts.append(c + Vector2(cos(a), sin(a)) * rr * C)
	fan(pts, c, b.col)
	outline(pts, 2.5)
	var inner := PackedVector2Array()
	for p in pts:
		inner.append(c + (p - c) * 0.5)
	fan(inner, c, Color.WHITE)


func _shard(b: Bit) -> void:
	var u := float(b.t) / b.life
	var s := b.size * (1.0 - pow(u, 6.0)) * C
	var pts := PackedVector2Array()
	for p in b.pts:
		pts.append(b.pos * C + p.rotated(b.rot) * s)
	fan(pts, b.pos * C, b.col)
	outline(pts, 2.5)


func _rays(b: Bit) -> void:
	var u := float(b.t) / b.life
	var c := b.pos * C
	for i in 14:
		var a := TAU * i / 14.0
		var d := Vector2(cos(a), sin(a))
		var r0 := b.size * (0.55 + 0.9 * u) * C
		var r1 := r0 + b.size * (0.55 if i % 2 == 0 else 0.3) * (1.0 - u) * C
		var w := Vector2(-d.y, d.x) * b.size * 0.055 * (1.0 - u) * C
		var tri := PackedVector2Array([c + d * r0, c + d * lerpf(r0, r1, 0.35) + w, c + d * r1, c + d * lerpf(r0, r1, 0.35) - w])
		fan(tri, c + d * lerpf(r0, r1, 0.4), b.col)
		outline(tri, 2.8)


func _line(b: Bit) -> void:
	var u := float(b.t) / b.life
	draw_line(b.pos * C, (b.pos + b.vel) * C, Color(b.col, 0.9 * (1.0 - u)), 5.0 * (1.0 - u), true)


func _ghost(b: Bit) -> void:
	var u := float(b.t) / b.life
	trail.draw_set_transform(b.pos * C, 0.0, Vector2(-1.0 if b.flip else 1.0, 1.0))
	trail.draw_texture_rect_region(b.frame.tex, b.frame.dst, b.frame.src, Color(b.col, 0.62 * (1.0 - u)))
	trail.draw_set_transform(Vector2.ZERO)
