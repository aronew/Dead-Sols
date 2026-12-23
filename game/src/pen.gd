class_name Pen
## Shapes with clean edges. Triangles have hard steps along their sides, so every side gets a rim about a pixel wide that fades out.

const RIM := 0.62               ## half of that rim, in pixels of the stage

## For every node that draws plain colours: it turns them into light, shade and ink on a stark frame.
static var FLAT: ShaderMaterial = _flat()


static func _flat() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/flat.gdshader")
	return m


## The area between two lines with the same number of points. Never fails to triangulate.
static func band(on: CanvasItem, a: PackedVector2Array, b: PackedVector2Array, col: Color) -> void:
	var n := a.size()
	if n < 2:
		return
	var away := PackedVector2Array()
	for i in n:
		var v := a[i] - b[i]
		if v.length_squared() < 0.04:                    # the two lines meet here: go by the way they run
			var d := a[mini(i + 1, n - 1)] - a[maxi(i - 1, 0)]
			v = Vector2(-d.y, d.x) if away.is_empty() or Vector2(-d.y, d.x).dot(away[i - 1]) >= 0.0 else Vector2(d.y, -d.x)
		away.append(v.normalized())
	_lay(on, a, b, away, col)


## A stroke that is thickest at `thick` of its length and runs out to nothing at both ends.
static func stroke(on: CanvasItem, pts: PackedVector2Array, width: float, col: Color, thick := 0.6) -> void:
	var n := pts.size()
	var a := PackedVector2Array()
	var b := PackedVector2Array()
	var away := PackedVector2Array()
	for i in n:
		var d := (pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var s := Vector2(-d.y, d.x)
		var u := float(i) / (n - 1)
		var w := width * 0.5 * (u / thick if u < thick else (1.0 - u) / (1.0 - thick))
		a.append(pts[i] + s * w)
		b.append(pts[i] - s * w)
		away.append(s)
	_lay(on, a, b, away, col)


## A filled shape with its ink line. Every point of its edge can be seen from the centre: a star, a flame.
static func shape(on: CanvasItem, pts: PackedVector2Array, centre: Vector2, col: Color, line := 1.9) -> void:
	var n := pts.size()
	var all := PackedVector2Array([centre])
	all.append_array(pts)
	var idx := PackedInt32Array()
	for i in n:
		idx.append_array([0, i + 1, (i + 1) % n + 1])
	RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), idx, all, PackedColorArray([col]))
	var edge := pts.duplicate()
	edge.append(pts[0])
	on.draw_polyline(edge, Color("12201d"), line, true)


static func _lay(on: CanvasItem, a: PackedVector2Array, b: PackedVector2Array, away: PackedVector2Array, col: Color) -> void:
	var n := a.size()
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	pts.resize(n * 4)
	cols.resize(n * 4)
	var none := Color(col, 0.0)
	for i in n:
		var s := away[i] * RIM
		var thin := minf(a[i].distance_to(b[i]) / (RIM * 2.0), 1.0)      # thinner than the rim: it grows fainter instead
		var mid := (a[i] + b[i]) * 0.5
		pts[i * 4] = a[i] + s
		pts[i * 4 + 1] = a[i] - s if thin >= 1.0 else mid
		pts[i * 4 + 2] = b[i] + s if thin >= 1.0 else mid
		pts[i * 4 + 3] = b[i] - s
		var full := Color(col, col.a * thin)
		cols[i * 4] = none
		cols[i * 4 + 1] = full
		cols[i * 4 + 2] = full
		cols[i * 4 + 3] = none
	for i in n - 1:
		for k in 3:
			var p := i * 4 + k
			idx.append_array([p, p + 1, p + 4, p + 1, p + 5, p + 4])
	RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), idx, pts, cols)
