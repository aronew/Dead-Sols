class_name Plain
extends Place
## A room of plain blocks, made from its grid while the game runs. Everything solid is cut open right before the hero, like in the drawings
## of an architect: what is cut is dark, every floor has a pale edge, and what lies behind is a lit room, a house front, or the sky.

const FRONT := 1.5                        ## where it is cut open, in cells before her
const LIP := 1.62                         ## the edge of a floor stands out a little
const RIM := 0.15                         ## and is so high
const BACK := -4.2                        ## the wall behind her
const PASS := -1.7                        ## the ways between two rooms are not as deep
const HOUSE := -3.4                       ## the house fronts across the street
const BOARDS := 0.22                      ## how thick boards are
const BOARDS_BACK := -2.2                 ## and how deep they reach
const ZERO := Scenery.ZERO
const HUES := "abcdef"
const FINE := 8                           ## pixels a cell has in the picture that puddles show

var b := Blocks.new()
var lv: TallLevel
var w := 0
var h := 0
var x_from := 0                           ## its columns in the level
var x_to := 0
var hue := "a"
var other := "b"
var rng := RandomNumberGenerator.new()
var mirror: Image
var pools := {}                           ## the floors under water: row * columns of the level + column


func _ready() -> void:
	pass


func build(level: TallLevel, i: int) -> void:
	lv = level
	w = level.w
	h = level.h
	var r: TallRoom = level.rooms[i]
	x_from = r.at.x
	x_to = r.at.x + r.w
	hue = r.hue
	other = HUES[(HUES.find(hue) + 2) % HUES.length()]
	rng.seed = 7 + i
	mirror = Image.create(r.w * FINE, h * FINE, false, Image.FORMAT_RGB8)
	mirror.fill(Color8(255, 0, 0))
	for q: Array in r.data.get("water", []):
		for x in range(int(q[0]), int(q[1]) + 1):
			pools[int(q[2]) * w + x_from + x] = true
	_cuts()
	_floors()
	_ceilings()
	_sides()
	_corners()
	for s: Array in r.slants:
		_slope(s[0] + x_from, s[1], s[2] + x_from, s[3], s[4])
	_boards()
	_walls()
	_ends_of_walls()
	_house_fronts()
	_doors()
	for q: Array in r.data.get("water", []):
		_canal(int(q[0]) + x_from, int(q[1]) + x_from + 1, int(q[2]))
	finish(1.0)


## Makes the meshes of everything that has been collected, with the colours of the plain rooms. soiled: what is spilled stays on it.
func finish(soiled: float) -> void:
	walls = _look("place.gdshader")
	walls.set_shader_parameter("soiled", soiled)
	if b.pos.size() > 0:
		_mesh(b.solid_arrays(), 0, walls, self)
	var shown: Texture2D = ImageTexture.create_from_image(mirror) if mirror else null
	if b.wet_pos.size() > 0:
		wet = _wet_look(shown, 1.0)
		_mesh(b.wet_arrays(), 0, wet, self)
	if b.roofed_pos.size() > 0:                            # no drops fall there
		water = _wet_look(shown, 0.0)
		_mesh(b.roofed_arrays(), 0, water, self)
	if b.ink_pos.size() > 0:
		ink(b, self)
	if b.run_pos.size() > 0:
		var a := b.run_arrays()
		a[Mesh.ARRAY_INDEX] = _squares(b.run_pos.size() / 4)
		var m := _look("runs.gdshader")
		m.render_priority = 15
		runs.append(m)
		_mesh(a, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT, m, self)
	for k in 8:
		steps.append(Vector4(0, 0, 0, 9))
	paint()
	b = null


func _wet_look(shown: Texture2D, drops: float) -> ShaderMaterial:
	var m := _look("wet.gdshader")
	m.set_shader_parameter("mirror", shown)
	m.set_shader_parameter("mirror_box", Vector4(x_from, x_to, ZERO - h, ZERO))
	m.set_shader_parameter("back", HOUSE)
	m.set_shader_parameter("river", int(Blocks.id("water")) / 4)
	m.set_shader_parameter("drops", drops)
	return m


func ink(from: Blocks, hub: Node3D, m: ShaderMaterial = null) -> ShaderMaterial:
	var a := from.ink_arrays()
	a[Mesh.ARRAY_INDEX] = _squares(from.ink_pos.size() / 4)
	var rgba := Mesh.ARRAY_CUSTOM_RGBA_FLOAT
	if m == null:
		m = _look("line.gdshader")
	_mesh(a, (rgba << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (rgba << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT), m, hub)
	return m


## Everything in it gets the picture of the colours.
func paint() -> void:
	Blocks.id("cut")
	var pal := _colours("res://art/plain/palette.bin", Blocks.rows.size() * 4)
	for m in looks:
		m.set_shader_parameter("pal", pal)


# ------------------------------------------------------------------ what is where
func solid(x: int, y: int) -> bool:
	return x < 0 or x >= w or y >= h or lv.ground[maxi(y, 0) * w + x] == 1


## A solid slope or stair lies in this cell: 1 up to the right, 2 up to the left.
func slope_in(x: int, y: int) -> int:
	if x < 0 or x >= w or y < 0 or y >= h:
		return 0
	var s := lv.lean[y * w + x]
	return s if s < 3 else 0


func door(x: int, y: int) -> bool:
	return x >= 0 and x < w and y >= 0 and y < h and lv.doors[y * w + x] == 1


## What kind of space this cell is: its zone, or 4 in a way between two rooms.
func kind(x: int, y: int) -> int:
	return 4 if door(x, y) else lv.zone_at(x, y)


func deep(k: int) -> float:
	return PASS if k == 4 else BACK


func side_row(k: int) -> String:
	match k:
		TallRoom.INSIDE: return "in_" + hue
		TallRoom.BELOW: return "deep_" + hue
		4: return "in_stone"
	return "house_" + hue


func floor_row(k: int, y: int) -> String:
	match k:
		TallRoom.INSIDE: return "in_floor"
		TallRoom.BELOW, 4: return "in_stone"
	return "flat" if y < 24 else "street"


func up(row: float) -> float:
	return ZERO - row


# ------------------------------------------------------------------ the solid ground
## The dark face of everything that is cut open.
func _cuts() -> void:
	var done := PackedByteArray()
	done.resize(w * h)
	var colour := Blocks.id("cut")
	for y in h:
		var x := x_from
		while x < x_to:
			if done[y * w + x] == 1 or not solid(x, y):
				x += 1
				continue
			var x1 := x
			while x1 < x_to and done[y * w + x1] == 0 and solid(x1, y):
				x1 += 1
			var y1 := y + 1
			while y1 < h:
				var whole := true
				for k in range(x, x1):
					if done[y1 * w + k] == 1 or not solid(k, y1):
						whole = false
						break
				if not whole:
					break
				y1 += 1
			for q in range(y, y1):
				for k in range(x, x1):
					done[q * w + k] = 1
			b.front(x - 0.004, up(y1 + (6 if y1 == h else 0)) - 0.004, x1 + 0.004, up(y - (12 if y == 0 else 0)) + 0.004, FRONT, colour)
			x = x1


## Every floor on solid ground: its top, its pale edge, and the ink round it.
func _floors() -> void:
	for y in range(1, h):
		var x := x_from
		while x < x_to:
			if not solid(x, y) or solid(x, y - 1) or slope_in(x, y - 1) > 0:
				x += 1
				continue
			var k := kind(x, y - 1)
			var x1 := x + 1
			while x1 < x_to and solid(x1, y) and not solid(x1, y - 1) and slope_in(x1, y - 1) == 0 and kind(x1, y - 1) == k:
				x1 += 1
			_floor(x, x1, y, k)
			x = x1


func _floor(x0: int, x1: int, y: int, k: int) -> void:
	var at := up(y)
	var back := deep(k)
	var from := x0
	while from < x1:                                      # under water there is nothing to see of it, and the rain does not get everywhere
		var under := pools.has(y * w + from)
		var how := _wetness(k, from, y - 1)
		var to := from + 1
		while to < x1 and pools.has(y * w + to) == under and _wetness(k, to, y - 1) == how:
			to += 1
		if not under:
			b.strip(Vector2(from, at), Vector2(to, at), back, LIP, Blocks.UP, Blocks.id(floor_row(k, y)), how)
		from = to
	_lip(Vector2(x0, at), Vector2(x1, at), LIP, RIM, "cut_lip")
	var c := Blocks.id("cut", Blocks.INK)
	b.line(Vector3(x0, at, back), Vector3(x1, at, back), Blocks.UP, Blocks.AWAY if k == TallRoom.SKY else Blocks.NEAR, c, 1.0 if k == TallRoom.SKY else 0.8)
	if k <= TallRoom.FRONT:
		_splashes(x0, x1, at)


## How wet the floor of this cell is, if this is what lies behind it.
func _wetness(k: int, x: int, y: int) -> int:
	if k > TallRoom.FRONT:
		return Blocks.DRY
	return Blocks.STONE if lv.rained(x, y) else Blocks.STONE | Blocks.ROOFED


## The pale edge along a floor or a slope.
func _lip(p: Vector2, q: Vector2, z: float, high: float, name: String) -> void:
	var down := Vector2(0, -high)
	b.face(Vector3(p.x, p.y, z), Vector3(q.x, q.y, z), Vector3(q.x, q.y - high, z), Vector3(p.x, p.y - high, z), Blocks.NEAR, Blocks.id(name), Blocks.TUCK)
	b.strip(p + down, q + down, z - 0.12, z, Blocks.DOWN, Blocks.id(name, Blocks.UNDER))
	var c := Blocks.id("cut", Blocks.INK)
	b.line(Vector3(p.x, p.y, z), Vector3(q.x, q.y, z), Blocks.UP, Blocks.NEAR, c)
	b.line(Vector3(p.x, p.y - high, z), Vector3(q.x, q.y - high, z), Blocks.NEAR, Blocks.DOWN, c)
	b.line(Vector3(p.x, p.y, z), Vector3(p.x, p.y - high, z), Blocks.NEAR, Blocks.LEFT, c)
	b.line(Vector3(q.x, q.y, z), Vector3(q.x, q.y - high, z), Blocks.NEAR, Blocks.RIGHT, c)


func _ceilings() -> void:
	for y in range(0, h - 1):
		var x := x_from
		while x < x_to:
			if not solid(x, y) or solid(x, y + 1):
				x += 1
				continue
			var k := kind(x, y + 1)
			var x1 := x + 1
			while x1 < x_to and solid(x1, y) and not solid(x1, y + 1) and kind(x1, y + 1) == k:
				x1 += 1
			var at := up(y + 1)
			b.strip(Vector2(x, at), Vector2(x1, at), deep(k), FRONT, Blocks.DOWN, Blocks.id(side_row(k), Blocks.UNDER))
			var c := Blocks.id("cut", Blocks.INK)
			b.line(Vector3(x, at, FRONT), Vector3(x1, at, FRONT), Blocks.DOWN, Blocks.NEAR, c)
			b.line(Vector3(x, at, deep(k)), Vector3(x1, at, deep(k)), Blocks.DOWN, Blocks.AWAY if k == TallRoom.SKY else Blocks.NEAR, c, 0.8)
			if k <= TallRoom.FRONT:
				_drips(x, x1, y + 1)
			x = x1


func _sides() -> void:
	for x in range(x_from, x_to):
		for way: int in [1, -1]:                          # the side of a cell that looks to the right, and the one to the left
			var y := 0
			while y < h:
				if not _side(x, y, way):
					y += 1
					continue
				var k := kind(x + way, y)
				var y1 := y + 1
				while y1 < h and _side(x, y1, way) and kind(x + way, y1) == k:
					y1 += 1
				var at := float(x + 1 if way > 0 else x)
				var n := Blocks.RIGHT if way > 0 else Blocks.LEFT
				var high := up(y - (12 if y == 0 else 0))
				var tone := Blocks.LIGHT if way > 0 and k <= TallRoom.FRONT else Blocks.SHADE
				b.strip(Vector2(at, high), Vector2(at, up(y1)), deep(k), FRONT, n, Blocks.id(side_row(k), tone))
				var c := Blocks.id("cut", Blocks.INK)
				b.line(Vector3(at, high, FRONT), Vector3(at, up(y1), FRONT), n, Blocks.NEAR, c)
				b.line(Vector3(at, high, deep(k)), Vector3(at, up(y1), deep(k)), n, Blocks.AWAY if k == TallRoom.SKY else Blocks.NEAR, c, 0.8)
				y = y1


## Is there a free side on this side of the cell? The high end of a slope closes it.
func _side(x: int, y: int, way: int) -> bool:
	return solid(x, y) and not solid(x + way, y) and slope_in(x + way, y) != (2 if way > 0 else 1)


## The edges that run into the picture.
func _corners() -> void:
	var c := Blocks.id("cut", Blocks.INK)
	for y in range(1, h):
		for x in range(x_from, x_to + 1):
			var a := int(solid(x - 1, y - 1))
			var d := int(solid(x, y - 1))
			var e := int(solid(x - 1, y))
			var f := int(solid(x, y))
			var n := a + d + e + f
			if (n != 1 and n != 3) or slope_in(x - 1, y - 1) + slope_in(x, y - 1) + slope_in(x - 1, y) + slope_in(x, y) > 0:
				continue
			var one := n == 1                             # one cell stands out, or one is missing. Where it is:
			var left := a + e == 1
			var top := a + d == 1
			var free := Vector2i(x - 1 if left != one else x, y - 1 if top else y)
			var side := (Blocks.RIGHT if left else Blocks.LEFT) if one else (Blocks.LEFT if left else Blocks.RIGHT)
			var flat := (Blocks.DOWN if top else Blocks.UP) if one else (Blocks.UP if top else Blocks.DOWN)
			b.line(Vector3(x, up(y), deep(kind(free.x, free.y))), Vector3(x, up(y), FRONT), side, flat, c)


# ------------------------------------------------------------------ slopes, stairs, boards
func _slope(x0: float, y0: float, x1: float, y1: float, boards: bool) -> void:
	var rises := y1 < y0                                  # to the right
	var a := Vector2(x0, up(y0))
	var z := Vector2(x1, up(y1))
	var n := int(roundf((x1 - x0) * 2.0)) if (x1 - x0) < 2.6 * absf(y1 - y0) else 0       # a stair has steps, a slope has none
	var cx := int(x0 if rises else x1 - 1)
	var row := int(minf(y0, y1))
	var k := kind(cx, row)
	if boards:
		_open_stair(a, z, n, k)
		return
	var low := minf(a.y, z.y)
	var back := deep(k)
	var cut := Blocks.id("cut")
	var c := Blocks.id("cut", Blocks.INK)
	if n == 0:
		b.face(Vector3(a.x, a.y, FRONT), Vector3(z.x, z.y, FRONT), Vector3(z.x if rises else a.x, low - 0.004, FRONT), Vector3(z.x if rises else a.x, low - 0.004, FRONT), Blocks.NEAR, cut, Blocks.TUCK)
		b.strip(a, z, back, LIP, Blocks.UP, Blocks.id(floor_row(k, row)), _wetness(k, cx, row))
		_lip(a, z, LIP, RIM, "cut_lip")
		b.line(Vector3(a.x, a.y, back), Vector3(z.x, z.y, back), Blocks.UP, Blocks.AWAY if k == TallRoom.SKY else Blocks.NEAR, c, 0.8)
		return
	var high := absf(z.y - a.y) / n
	for i in n:
		var xa := lerpf(a.x, z.x, float(i) / n)
		var xb := lerpf(a.x, z.x, float(i + 1) / n)
		var at := low + high * ((i if rises else n - 1 - i) + 0.5)
		b.front(xa, low - 0.004, xb, at, FRONT, cut)
		b.strip(Vector2(xa, at), Vector2(xb, at), back, LIP, Blocks.UP, Blocks.id(floor_row(k, row)), _wetness(k, floori((xa + xb) * 0.5), floori(ZERO - at - 0.3)))
		_lip(Vector2(xa, at), Vector2(xb, at), LIP, 0.11, "cut_lip")
		b.line(Vector3(xa, at, back), Vector3(xb, at, back), Blocks.UP, Blocks.AWAY if k == TallRoom.SKY else Blocks.NEAR, c, 0.6)
		var foot := xa if rises else xb                   # the face of the step looks down the stair
		var from := at - high if (i > 0 if rises else i < n - 1) else low
		b.strip(Vector2(foot, from), Vector2(foot, at), back, LIP, Blocks.LEFT if rises else Blocks.RIGHT, Blocks.id(side_row(k), Blocks.SHADE))
		b.line(Vector3(foot, at, back), Vector3(foot, at, LIP), Blocks.UP, Blocks.LEFT if rises else Blocks.RIGHT, c, 0.8)
	var end := z.x if rises else a.x                      # half a step more, up to the floor it leads to
	var top := low + high * n
	b.strip(Vector2(end, top - high * 0.5), Vector2(end, top), back, LIP, Blocks.LEFT if rises else Blocks.RIGHT, Blocks.id(side_row(k), Blocks.SHADE))
	b.line(Vector3(end, top, back), Vector3(end, top, LIP), Blocks.UP, Blocks.LEFT if rises else Blocks.RIGHT, c, 0.8)


## Stairs of boards: treads on two beams, open underneath.
func _open_stair(a: Vector2, z: Vector2, n: int, _k: int) -> void:
	var c := Blocks.id("wood", Blocks.INK)
	n = maxi(n, int(roundf((z.x - a.x) * 2.0)))
	for d: float in [0.95, -1.35]:                        # the beams
		var p := a - Vector2(0, 0.10)
		var q := z - Vector2(0, 0.10)
		var t := Vector2(0, 0.24)
		var flag := Blocks.TUCK if d > 0.0 else 0.0
		b.face(Vector3(p.x, p.y, d), Vector3(q.x, q.y, d), Vector3(q.x, q.y - t.y, d), Vector3(p.x, p.y - t.y, d), Blocks.NEAR, Blocks.id("wood"), flag)
		b.line(Vector3(p.x, p.y, d), Vector3(q.x, q.y, d), Blocks.UP, Blocks.NEAR, c)
		b.line(Vector3(p.x, p.y - t.y, d), Vector3(q.x, q.y - t.y, d), Blocks.DOWN, Blocks.NEAR, c)
	var rises := z.y > a.y
	var low := minf(a.y, z.y)
	var high := absf(z.y - a.y) / n
	for i in n:
		var xa := lerpf(a.x, z.x, float(i) / n)
		var xb := lerpf(a.x, z.x, float(i + 1) / n)
		var at := low + high * ((i if rises else n - 1 - i) + 0.5)
		b.strip(Vector2(xa, at), Vector2(xb, at), -1.4, 1.0, Blocks.UP, Blocks.id("wood_top"))
		b.strip(Vector2(xa, at - 0.10), Vector2(xb, at - 0.10), -1.4, 1.0, Blocks.DOWN, Blocks.id("wood", Blocks.UNDER))
		b.front(xa, at - 0.10, xb, at, 1.0, Blocks.id("wood_lip"))
		b.line(Vector3(xa, at, 1.0), Vector3(xb, at, 1.0), Blocks.UP, Blocks.NEAR, c)
		b.line(Vector3(xa, at - 0.10, 1.0), Vector3(xb, at - 0.10, 1.0), Blocks.DOWN, Blocks.NEAR, c)
		for x: float in [xa, xb]:
			b.line(Vector3(x, at, 1.0), Vector3(x, at - 0.10, 1.0), Blocks.NEAR, Blocks.LEFT if x == xa else Blocks.RIGHT, c)


func _boards() -> void:
	for y in h:
		var x := x_from
		while x < x_to:
			if lv.ground[y * w + x] != 2:
				x += 1
				continue
			var x1 := x + 1
			while x1 < x_to and lv.ground[y * w + x1] == 2:
				x1 += 1
			var at := up(y)
			b.box(x, at - BOARDS, x1, at, BOARDS_BACK, 1.0, "wood_top", false)
			b.front(x, at - BOARDS, x1, at, 1.04, Blocks.id("wood_lip"))
			b.edges(x, at - BOARDS, x1, at, BOARDS_BACK, 1.04, Blocks.id("wood", Blocks.INK))
			for j in range(x + 2, x1 - 1, 2):             # the gaps between them
				b.line(Vector3(j, at, BOARDS_BACK), Vector3(j, at, 1.0), Blocks.UP, Blocks.UP, Blocks.id("wood", Blocks.SHADE), 0.6)
			if lv.outside(x, y - 1):
				_splashes(x, x1, at, 1.0)
				_drips(x, x1, y, 1.04, BOARDS)
			x = x1


# ------------------------------------------------------------------ what lies behind
## Merges all cells a test is true for into boxes: calls make(x0, y0, x1, y1) for each, in cells.
func _areas(test: Callable, make: Callable) -> void:
	var done := PackedByteArray()
	done.resize(w * h)
	for y in h:
		var x := x_from
		while x < x_to:
			if done[y * w + x] == 1 or not test.call(x, y):
				x += 1
				continue
			var x1 := x + 1
			while x1 < x_to and done[y * w + x1] == 0 and test.call(x1, y):
				x1 += 1
			var y1 := y + 1
			while y1 < h:
				var whole := true
				for k in range(x, x1):
					if done[y1 * w + k] == 1 or not test.call(k, y1):
						whole = false
						break
				if not whole:
					break
				y1 += 1
			for q in range(y, y1):
				for k in range(x, x1):
					done[q * w + k] = 1
			make.call(x, y, x1, y1)
			x = x1


func _walls() -> void:
	for k: int in [TallRoom.INSIDE, TallRoom.BELOW, 4]:
		var name := side_row(k)
		var z := deep(k)
		_areas(func(x: int, y: int) -> bool: return not solid(x, y) and kind(x, y) == k,
			func(x0: int, y0: int, x1: int, y1: int) -> void:
				b.front(x0 - 0.004, up(y1) - 0.004, x1 + 0.004, up(y0) + 0.004, z, Blocks.id(name))
				mirror.fill_rect(Rect2i((x0 - x_from) * FINE, y0 * FINE, (x1 - x0) * FINE, (y1 - y0) * FINE), Color8(int(Blocks.id(name)) / 4, Blocks.SHADE, 0)))
	# a darker band over every floor, and posts, so one sees how fast one runs
	for y in range(2, h):
		var x := x_from
		while x < x_to:
			var k := kind(x, y - 1)
			if not _is_floor(x, y) or (k != TallRoom.INSIDE and k != TallRoom.BELOW):
				x += 1
				continue
			var x1 := x + 1
			while x1 < x_to and _is_floor(x1, y) and kind(x1, y - 1) == k:
				x1 += 1
			b.front(x, up(y), x1, up(y) + 0.95, BACK + 0.05, Blocks.id(side_row(k), Blocks.SHADE))
			b.line(Vector3(x, up(y) + 0.95, BACK + 0.05), Vector3(x1, up(y) + 0.95, BACK + 0.05), Blocks.UP, Blocks.NEAR, Blocks.id(side_row(k), Blocks.INK), 0.55, true)
			x = x1
	for x in range(x_from, x_to):
		if posmod(x, 7) != 3:
			continue
		var y := 0
		while y < h:
			if solid(x, y) or kind(x, y) not in [TallRoom.INSIDE, TallRoom.BELOW]:
				y += 1
				continue
			var k := kind(x, y)
			var y1 := y + 1
			while y1 < h and not solid(x, y1) and kind(x, y1) == k:
				y1 += 1
			if y1 - y > 3:
				b.box(x + 0.22, up(y1), x + 0.78, up(y), BACK, BACK + 0.35, side_row(k), true, 0.7)
				var hangs := k == TallRoom.INSIDE and y1 - y > 4            # a lamp hangs beside it
				for q in range(x, x + 4):
					hangs = hangs and solid(q, y - 1) and not solid(q, y) and kind(q, y) == k
				if hangs:
					b.box(x + 1.6, up(y) - 1.05, x + 2.5, up(y) - 0.75, -2.6, -1.9, "in_lamp", true, 0.8)
					b.line(Vector3(x + 2.05, up(y), -2.25), Vector3(x + 2.05, up(y) - 0.75, -2.25), Blocks.NEAR, Blocks.NEAR, Blocks.id("cut", Blocks.INK), 0.7, true)
			y = y1


func _is_floor(x: int, y: int) -> bool:
	return solid(x, y) and not solid(x, y - 1) and slope_in(x, y - 1) == 0


## Where a room opens to the street or the sky, its wall goes on behind the opening: so it is a door, and not a missing side.
func _ends_of_walls() -> void:
	for x in range(x_from, x_to - 1):
		var y := 0
		while y < h:
			var way := _change(x, y, x + 1, y)
			if way == 0:
				y += 1
				continue
			var y1 := y + 1
			while y1 < h and _change(x, y1, x + 1, y1) == way:
				y1 += 1
			var k := kind(x, y) if way > 0 else kind(x + 1, y)              # the room, or the way between two rooms
			var o := kind(x + 1, y) if way > 0 else kind(x, y)
			var x0 := x + 1.0
			var near := PASS if k == 4 else -1.5
			var thick := 0.35 if k != 4 else 0.0
			var c := Blocks.id("cut", Blocks.INK)
			var n := Blocks.RIGHT if way > 0 else Blocks.LEFT
			b.strip(Vector2(x0, up(y)), Vector2(x0, up(y1)), BACK, near, n, Blocks.id(side_row(o), Blocks.SHADE))
			b.line(Vector3(x0, up(y), near), Vector3(x0, up(y1), near), n, Blocks.NEAR, c)
			b.line(Vector3(x0, up(y), near), Vector3(x0, up(y), BACK), n, Blocks.UP, c, 0.8)
			if thick > 0.0:
				var xi := x0 - thick * way
				b.front(minf(x0, xi), up(y1), maxf(x0, xi), up(y), near, Blocks.id(side_row(o)))
				b.strip(Vector2(xi, up(y)), Vector2(xi, up(y1)), BACK, near, -n, Blocks.id(side_row(k), Blocks.SHADE))
				b.strip(Vector2(x0, up(y)), Vector2(xi, up(y)), BACK, near, Blocks.UP, Blocks.id(side_row(o)))
				b.strip(Vector2(x0, up(y1)), Vector2(xi, up(y1)), BACK, near, Blocks.DOWN, Blocks.id(side_row(o), Blocks.UNDER))
				b.line(Vector3(xi, up(y), near), Vector3(xi, up(y1), near), -n, Blocks.NEAR, c)
			y = y1
	# and the same over a hatch in a roof
	for y in range(1, h):
		var x := x_from
		while x < x_to:
			if solid(x, y) or solid(x, y - 1) or kind(x, y) not in [TallRoom.INSIDE, TallRoom.BELOW] or kind(x, y - 1) > TallRoom.FRONT:
				x += 1
				continue
			var shut := lv.ground[y * w + x] == 2                  # boards lie in it: the roof ends flush with their back edge
			var x1 := x + 1
			while x1 < x_to and not solid(x1, y) and not solid(x1, y - 1) and kind(x1, y) == kind(x, y) and kind(x1, y - 1) <= TallRoom.FRONT and (lv.ground[y * w + x1] == 2) == shut:
				x1 += 1
			var near := BOARDS_BACK if shut else -1.5
			var foot := up(y) - (BOARDS if shut else 0.3)
			b.strip(Vector2(x, up(y)), Vector2(x1, up(y)), BACK, near, Blocks.UP, Blocks.id("flat"))
			b.line(Vector3(x, up(y), BACK), Vector3(x1, up(y), BACK), Blocks.UP, Blocks.AWAY, Blocks.id("cut", Blocks.INK))
			if not shut:
				b.line(Vector3(x, up(y), near), Vector3(x1, up(y), near), Blocks.UP, Blocks.NEAR, Blocks.id("cut", Blocks.INK))
				b.front(x, foot, x1, up(y), near, Blocks.id("house_" + hue, Blocks.SHADE))
			b.strip(Vector2(x, foot), Vector2(x1, foot), BACK, near, Blocks.DOWN, Blocks.id(side_row(kind(x, y)), Blocks.UNDER))
			x = x1


## 1: a room ends here and the open begins, on the right. -1: the other way round. The same between a room and a way between two rooms.
func _change(x: int, y: int, x1: int, y1: int) -> int:
	if solid(x, y) or solid(x1, y1):
		return 0
	var a := kind(x, y)
	var c := kind(x1, y1)
	if a == c or (a <= TallRoom.FRONT and c <= TallRoom.FRONT):
		return 0
	if a == 4 or c == 4:
		return 1 if a == 4 else -1
	if a > TallRoom.FRONT and c > TallRoom.FRONT:
		return 0
	return 1 if a > TallRoom.FRONT else -1


## The houses across the street, with windows that light up at dusk.
func _house_fronts() -> void:
	var name := "house_" + other
	var is_front := func(x: int, y: int) -> bool: return not solid(x, y) and kind(x, y) == TallRoom.FRONT
	var row := int(Blocks.id(name)) / 4
	_areas(is_front, func(x0: int, y0: int, x1: int, y1: int) -> void:
		b.front(x0 - 0.004, up(y1) - 0.004, x1 + 0.004, up(y0) + 0.004, HOUSE, Blocks.id(name))
		mirror.fill_rect(Rect2i((x0 - x_from) * FINE, y0 * FINE, (x1 - x0) * FINE, (y1 - y0) * FINE), Color8(row, 0, 0)))
	var c := Blocks.id(name, Blocks.INK)
	for y in range(1, h):                                  # their roofs
		var x := x_from
		while x < x_to:
			if not is_front.call(x, y) or solid(x, y - 1) or kind(x, y - 1) != TallRoom.SKY:
				x += 1
				continue
			var x1 := x + 1
			while x1 < x_to and is_front.call(x1, y) and not solid(x1, y - 1) and kind(x1, y - 1) == TallRoom.SKY:
				x1 += 1
			b.box(x - 0.2, up(y) - 0.12, x1 + 0.2, up(y) + 0.3, HOUSE - 5.0, HOUSE + 0.55, "roof", true)
			x = x1
	for x in range(x_from, x_to - 1):                      # and their corners
		for way: int in [1, -1]:
			var y := 0
			while y < h:
				var xi := x if way > 0 else x + 1
				var xo := x + 1 if way > 0 else x
				if not is_front.call(xi, y) or solid(xo, y) or kind(xo, y) != TallRoom.SKY:
					y += 1
					continue
				var y1 := y + 1
				while y1 < h and is_front.call(xi, y1) and not solid(xo, y1) and kind(xo, y1) == TallRoom.SKY:
					y1 += 1
				var n := Blocks.RIGHT if way > 0 else Blocks.LEFT
				b.strip(Vector2(x + 1, up(y)), Vector2(x + 1, up(y1)), HOUSE - 5.0, HOUSE, n, Blocks.id(name, Blocks.SHADE))
				b.line(Vector3(x + 1, up(y), HOUSE), Vector3(x + 1, up(y1), HOUSE), n, Blocks.NEAR, c)
				b.line(Vector3(x + 1, up(y), HOUSE - 5.0), Vector3(x + 1, up(y1), HOUSE - 5.0), n, Blocks.AWAY, c)
				y = y1
	const EVE := ["eve_a", "eve_b", "pane", "eve_c", "eve_d", "pane", "eve_e", "eve_f", "pane"]
	for y in range(4, h - 4):
		if posmod(y, 5) != 0:
			continue
		for x in range(x_from + 1, x_to - 3):
			if posmod(x, 4) != 1:
				continue
			var whole := true
			for q in range(y - 1, y + 3):
				for k in range(x - 1, x + 3):
					whole = whole and lv.zone_at(k, q) == TallRoom.FRONT and k >= x_from and k < x_to
			if whole:
				_window(x + 0.15, up(y + 2) + 0.2, x + 1.75, up(y), HOUSE, EVE[rng.randi() % EVE.size()], name)


func _window(x0: float, y0: float, x1: float, y1: float, z: float, pane: String, wall: String) -> void:
	b.front(x0, y0, x1, y1, z + 0.03, Blocks.id(pane))
	b.box(x0 - 0.12, y0 - 0.16, x1 + 0.12, y0, z, z + 0.22, wall, true, 0.7)
	var c := Blocks.id(wall, Blocks.INK)
	var p := z + 0.04
	for e: Array in [[x0, y0, x0, y1], [x1, y0, x1, y1], [x0, y1, x1, y1], [(x0 + x1) * 0.5, y0, (x0 + x1) * 0.5, y1], [x0, lerpf(y0, y1, 0.62), x1, lerpf(y0, y1, 0.62)]]:
		b.line(Vector3(e[0], e[1], p), Vector3(e[2], e[3], p), Blocks.NEAR, Blocks.NEAR, c, 0.8, true)
	if mirror:
		mirror.fill_rect(Rect2i(int((x0 - x_from) * FINE), int((ZERO - y1) * FINE), int((x1 - x0) * FINE), int((y1 - y0) * FINE)), Color8(int(Blocks.id(pane)) / 4, 0, 0))


## Over every way between two rooms burns a small red lamp, unless a shutter keeps her out on this side.
func _doors() -> void:
	for y: int in TallRoom.FLOORS:
		for x: int in [x_from, x_to - 1]:
			var way := 1 if x == x_from else -1            # into this room
			if x + way < 0 or x + way >= w or not door(x, y - 1) or door(x + 2 * way, y - 1):
				continue
			var at := x + (2.0 if way > 0 else -1.0)
			var lit := true
			for s in lv.shutters:
				if s.foot == y and x >= s.x0 and x <= s.x1 and s.from != way:
					lit = false
			b.box(minf(at, at + way * 0.2), up(y - Level.DOOR) + 0.30, maxf(at, at + way * 0.2), up(y - Level.DOOR) + 0.95, -0.75, -0.25, "neon_b" if lit else "steel_dark", true, 0.8)
			var frame := x + (1.55 if way > 0 else -0.90)   # and it has a frame
			b.box(frame, up(y), frame + 0.35, up(y - Level.DOOR), PASS, PASS + 0.3, "steel_dark", true, 0.7)


# ------------------------------------------------------------------ water
func _canal(x0: int, x1: int, y: int) -> void:
	var at := up(y) + 0.09
	var from := x0
	while from < x1:
		var rains := lv.rained(from, y - 1)
		var to := from + 1
		while to < x1 and lv.rained(to, y - 1) == rains:
			to += 1
		b.strip(Vector2(from, at), Vector2(to, at), BACK, LIP, Blocks.UP, Blocks.id("water"), Blocks.WATER if rains else Blocks.WATER | Blocks.ROOFED)
		from = to
	b.line(Vector3(x0, at, LIP), Vector3(x1, at, LIP), Blocks.UP, Blocks.NEAR, Blocks.id("water"), 1.0, true)
	b.front(x0, at - 0.09, x1, at, LIP + 0.01, Blocks.id("water", Blocks.SHADE))


## Rain on a floor.
func _splashes(x0: float, x1: float, at: float, front := LIP) -> void:
	for i in int((x1 - x0) * 2.0):
		var near := rng.randf() < 0.4
		var p := Vector3(rng.randf_range(x0 + 0.4, x1 - 0.4), at + 0.01, front - 0.03 if near else rng.randf_range(-3.6, front - 0.2))
		var one := rng.randf()
		var two := rng.randf()
		if lv.rained(floori(p.x), floori(ZERO - at - 0.5)):        # not under a roof, and not in a carriage
			b.water(p, 2.0, 0.0, one, two)


## Drops that fall from an edge, onto whatever is under it.
func _drips(x0: int, x1: int, y: int, front := FRONT, lower := 0.0) -> void:
	for i in maxi(int((x1 - x0) * 0.45), 1):
		var x := rng.randf_range(x0 + 0.15, x1 - 0.15)
		var land := lv.still.floor_below(x, y + 0.5)
		var fall := land - y - lower
		var top := y - 1                                      # where the water comes from: whatever lies on the other side of it
		while top > 0 and solid(floori(x), top):
			top -= 1
		if fall < 1.0 or land >= h or not lv.outside(floori(x), y) or not lv.rained(floori(x), top):
			continue
		var when := rng.randf()
		var which := rng.randf()
		b.water(Vector3(x, up(y) - lower, front), 0.0, minf(fall, 9.0), when, which)
		if fall < 9.0:
			b.water(Vector3(x, up(land) + 0.01, front), 3.0, fall, when, which)
