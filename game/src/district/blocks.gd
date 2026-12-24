class_name Blocks
extends RefCounted
## Collects flat faces and the ink on their edges, and makes meshes of them that the shaders of the places understand (place.gdshader,
## wet.gdshader, line.gdshader, runs.gdshader). Whatever stands before the hero, z above 0, is marked: it is drawn just behind her sheet.

enum { LIGHT, SHADE, UNDER, INK }
enum { DRY, STONE, WATER, ROOFED = 4 }    ## how wet a floor is. ROOFED comes on top: no rain gets there
const TUCK := 2.0
const PART := -0.02                       ## where a strip is parted: what lies nearer is drawn just behind her sheet (tucked() in look.gdshaderinc)
const SOAK := 4.0
const UP := Vector3(0, 1, 0)
const DOWN := Vector3(0, -1, 0)
const RIGHT := Vector3(1, 0, 0)
const LEFT := Vector3(-1, 0, 0)
const NEAR := Vector3(0, 0, 1)            ## towards the viewer
const AWAY := Vector3(0, 0, -1)
const SIDES := [1.0, -1.0, -2.0, 2.0]
const SEAM := -0.16                       ## ink is drawn a touch nearer than it is, so what lies behind her has to end before her sheet

static var rows := {}                     ## the name of a colour -> its row in the picture of the colours

var pos := PackedVector3Array()
var uv := PackedVector2Array()
var wet_pos := PackedVector3Array()
var wet_uv := PackedVector2Array()
var roofed_pos := PackedVector3Array()    ## the same under a roof
var roofed_uv := PackedVector2Array()
var ink_pos := PackedVector3Array()
var ink_uv := PackedVector2Array()
var c0 := PackedFloat32Array()
var c1 := PackedFloat32Array()
var c2 := PackedFloat32Array()
var run_pos := PackedVector3Array()
var run_uv := PackedVector2Array()
var run_c0 := PackedFloat32Array()
var far := 0.0                            ## how much of the sky lies over what is added now: 0 to 1


static func id(name: String, tone := LIGHT) -> float:
	if rows.is_empty():
		var names: Array = JSON.parse_string(FileAccess.get_file_as_string("res://art/plain/rows.json"))
		for i in names.size():
			rows[names[i]] = i
	return float(int(rows[name]) * 4 + tone)


## A flat face with four corners in a row round it. n: the way it looks.
func face(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, colour: float, flag := 0.0) -> void:
	if (b - a).cross(c - a).dot(n) > 0.0 or (c - a).cross(d - a).dot(n) > 0.0:      # clockwise, seen from the front
		var t := b
		b = d
		d = t
	pos.append_array(PackedVector3Array([a, b, c, a, c, d]))
	var q := Vector2(colour, far + flag)
	uv.append_array(PackedVector2Array([q, q, q, q, q, q]))


func _wet(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, colour: float, flag: float, how: int) -> void:
	if (b - a).cross(c - a).dot(n) > 0.0:
		var t := b
		b = d
		d = t
	var six := PackedVector3Array([a, b, c, a, c, d])
	var q := Vector2(colour, flag + (0.0 if how & WATER else SOAK))
	var same := PackedVector2Array([q, q, q, q, q, q])
	if how & ROOFED:
		roofed_pos.append_array(six)
		roofed_uv.append_array(same)
	else:
		wet_pos.append_array(six)
		wet_uv.append_array(same)


## A line in the picture, drawn out from one depth to another: a floor, a ceiling, the side of a wall, a slope.
func strip(a: Vector2, b: Vector2, back: float, front: float, n: Vector3, colour: float, how := DRY) -> void:
	for part: Array in [[back, minf(front, PART), 0.0], [maxf(back, PART), front, TUCK]]:
		var z0: float = part[0]
		var z1: float = part[1]
		if z1 - z0 < 0.001:
			continue
		var p := Vector3(a.x, a.y, z0)
		var q := Vector3(b.x, b.y, z0)
		var r := Vector3(b.x, b.y, z1)
		var s := Vector3(a.x, a.y, z1)
		if how != DRY:
			_wet(p, q, r, s, n, colour, part[2], how)
		else:
			face(p, q, r, s, n, colour, part[2])


## An upright face towards the viewer.
func front(x0: float, y0: float, x1: float, y1: float, z: float, colour: float) -> void:
	face(Vector3(x0, y0, z), Vector3(x1, y0, z), Vector3(x1, y1, z), Vector3(x0, y1, z), NEAR, colour, TUCK if z > 0.0 else 0.0)


## A box, with ink. Which of its faces have which tone is always the same: its top is in the light.
func box(x0: float, y0: float, x1: float, y1: float, back: float, near: float, name: String, ink := true, wide := 1.0) -> void:
	front(x0, y0, x1, y1, near, id(name, LIGHT))
	strip(Vector2(x0, y1), Vector2(x1, y1), back, near, UP, id(name, LIGHT))
	strip(Vector2(x0, y0), Vector2(x1, y0), back, near, DOWN, id(name, UNDER))
	strip(Vector2(x0, y0), Vector2(x0, y1), back, near, LEFT, id(name, SHADE))
	strip(Vector2(x1, y0), Vector2(x1, y1), back, near, RIGHT, id(name, SHADE))
	if ink:
		edges(x0, y0, x1, y1, back, near, id(name, INK), wide)


## The ink of a box.
func edges(x0: float, y0: float, x1: float, y1: float, back: float, near: float, colour: float, wide := 1.0) -> void:
	for z: float in [near, back]:
		var n := NEAR if z == near else AWAY
		line(Vector3(x0, y1, z), Vector3(x1, y1, z), UP, n, colour, wide)
		line(Vector3(x0, y0, z), Vector3(x1, y0, z), DOWN, n, colour, wide)
		line(Vector3(x0, y0, z), Vector3(x0, y1, z), LEFT, n, colour, wide)
		line(Vector3(x1, y0, z), Vector3(x1, y1, z), RIGHT, n, colour, wide)
	for c: Array in [[x0, y0, LEFT, DOWN], [x0, y1, LEFT, UP], [x1, y0, RIGHT, DOWN], [x1, y1, RIGHT, UP]]:
		line(Vector3(c[0], c[1], back), Vector3(c[0], c[1], near), c[2], c[3], colour, wide)


## Ink along an edge. n1, n2: the faces that meet there: it shows if one of them does. always: a line that is drawn whatever is round it.
func line(a: Vector3, b: Vector3, n1: Vector3, n2: Vector3, colour: float, wide := 1.0, always := false) -> void:
	if (a.z - SEAM) * (b.z - SEAM) < -0.0001:
		var m := a.lerp(b, (a.z - SEAM) / (a.z - b.z))
		line(a, m, n1, n2, colour, wide, always)
		line(m, b, n1, n2, colour, wide, always)
		return
	var q := Vector2(colour, far + (TUCK if (a.z + b.z) * 0.5 > SEAM else 0.0))
	ink_pos.append_array(PackedVector3Array([a, a, b, b]))
	ink_uv.append_array(PackedVector2Array([q, q, q, q]))
	for k in 4:
		var o := b if k < 2 else a
		c0.append_array(PackedFloat32Array([o.x, o.y, o.z, SIDES[k]]))
		c1.append_array(PackedFloat32Array([n1.x, n1.y, n1.z, wide]))
		c2.append_array(PackedFloat32Array([n2.x, n2.y, n2.z, 2.0 if always else 0.0]))


## Water. how: 0 drops fall from here, 2 rain hits the floor here, 3 such a drop lands. deep: how far it falls.
func water(p: Vector3, how: float, deep: float, when: float, which: float) -> void:
	for q: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(-1, 1), Vector2(1, 1)]:
		run_pos.append(p)
		run_uv.append(q)
		run_c0.append_array(PackedFloat32Array([how, deep, when, which]))


# ------------------------------------------------------------------ the meshes
func solid_arrays() -> Array:
	return _arrays(pos, uv)


func wet_arrays() -> Array:
	return _arrays(wet_pos, wet_uv)


func roofed_arrays() -> Array:
	return _arrays(roofed_pos, roofed_uv)


func _arrays(p: PackedVector3Array, q: PackedVector2Array) -> Array:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = p
	a[Mesh.ARRAY_TEX_UV] = q
	return a


func ink_arrays() -> Array:
	var a := _arrays(ink_pos, ink_uv)
	a[Mesh.ARRAY_CUSTOM0] = c0
	a[Mesh.ARRAY_CUSTOM1] = c1
	a[Mesh.ARRAY_CUSTOM2] = c2
	return a


func run_arrays() -> Array:
	var a := _arrays(run_pos, run_uv)
	a[Mesh.ARRAY_CUSTOM0] = run_c0
	return a
