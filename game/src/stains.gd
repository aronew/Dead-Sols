class_name Stains
extends SubViewport
## Everything that has been spilled, painted into two maps of the level around the hero: the walls as seen from the front, and the
## floors as seen from above. Rooms look themselves up in them (look.gdshaderinc), so blood lies on whatever shape is there.
## A map holds how much there is at a point, not a picture: spots that touch run into one, and the edge is drawn sharp at any size.
## The maps wrap round: what the camera leaves far behind is wiped, and its place is used again for what comes ahead.

const WIDE := 96                    ## cells from left to right, then it begins again
const FINE := 24                    ## pixels per cell
const HIGH := 32                    ## rows of the wall map
const LANES := 16                   ## the floor map has a strip for every row, and begins again after so many
const LANE := 72                    ## pixels of such a strip, from the wall behind to the front edge
const BACK := -4.5                  ## how deep a strip begins (0 is where the hero runs, more is towards the viewer)
const DEEP := 6.0
const LANES_AT := HIGH * FINE + 24
const SIZE := Vector2i(WIDE * FINE, LANES_AT + LANES * LANE)
const EDGE := 0.541                 ## a dab of full strength is seen up to this part of its size

var wipe := Node2D.new()
var paint := Node2D.new()
var wash := Node2D.new()
var brush: Texture2D
var dabs: Array = []                ## what still has to be painted: [transform, colour]
var wipes: Array[Rect2] = []
var washed := 0.0                   ## how much the rain has to take away
var damp := 0                       ## ticks until everything has been washed away for sure
var lake := INF                     ## the row of open water in the picture: what is spilled into it thins out by itself, within half a minute
var thinned := 0.0
var from := Vector2i(1 << 20, 0)    ## the first column and the first row of the walls that are on the map
var lane_from := 0
var asked := false
var blind := DisplayServer.get_name() == "headless"
var storeys := false                ## several floors lie over each other (district/): what is spilled on one that is not on the map must not show on another


func _init() -> void:
	size = SIZE
	disable_3d = true
	transparent_bg = false
	render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR
	brush = _brush()
	paint.material = _blend(CanvasItemMaterial.BLEND_MODE_ADD)
	wash.material = _blend(CanvasItemMaterial.BLEND_MODE_SUB)
	for n: Node2D in [wipe, wash, paint]:
		add_child(n)
	wipe.draw.connect(func() -> void:
		for r in wipes:
			wipe.draw_rect(r, Color.BLACK))
	wash.draw.connect(func() -> void:
		if washed >= 1.0:
			wash.draw_rect(Rect2(Vector2.ZERO, SIZE), Color(floorf(washed) / 255.0, floorf(washed) / 255.0, 0.0, 1.0))
		if thinned >= 1.0 and lake < INF:
			wash.draw_rect(Rect2(0, LANES_AT + posmod(roundi(lake), LANES) * LANE, SIZE.x, LANE), Color(floorf(thinned) / 255.0, floorf(thinned) / 255.0, 0.0, 1.0)))
	paint.draw.connect(_draw_dabs)


func _ready() -> void:
	RenderingServer.frame_post_draw.connect(_drawn)


func _blend(how: CanvasItemMaterial.BlendMode) -> CanvasItemMaterial:
	var m := CanvasItemMaterial.new()
	m.blend_mode = how
	return m


## A soft round spot. Where several of them add up to a half, the edge is.
func _brush() -> Texture2D:
	const N := 64
	var im := Image.create(N, N, false, Image.FORMAT_L8)
	for y in N:
		for x in N:
			var d := Vector2(x + 0.5, y + 0.5) / N * 2.0 - Vector2.ONE
			var f := maxf(1.0 - d.length_squared(), 0.0)
			im.set_pixel(x, y, Color(f * f, 0, 0))
	return ImageTexture.create_from_image(im)


# ------------------------------------------------------------------ painting, all in cells of the level
## A spot on the floor of this row. z: how deep. r: how far it will be seen. amount: 1 is a solid spot, less is only a spray of drops.
func on_floor(x: float, z: float, row: float, r: float, amount := 1.0, oil := false, long := 1.0) -> void:
	if blind:
		return
	# the shaders round the same way. The steps of a stair are up to an eighth of a cell above or below its line, so near the border
	# between two lanes a spot goes into both
	var lane := floori(row + 0.35)
	for i in range(lane, floori(row + 0.63) + 1):
		if not storeys or (i >= lane_from and i < lane_from + LANES):
			_on_lane(posmod(i, LANES), x, z, r, amount, oil, long)


func _on_lane(lane: int, x: float, z: float, r: float, amount: float, oil: bool, long: float) -> void:
	var top := float(LANES_AT + lane * LANE)
	var half := Vector2(r * long * FINE, r * LANE / DEEP) / EDGE
	var at := Vector2(fposmod(x, WIDE) * FINE, top + (z - BACK) * LANE / DEEP)
	# it must not reach into the strips of other floors
	var box := Rect2(at - half, half * 2.0)
	var y0 := maxf(box.position.y, top)
	var y1 := minf(box.end.y, top + LANE)
	if y1 <= y0:
		return
	var src := Rect2(0, (y0 - box.position.y) / box.size.y * 64.0, 64, (y1 - y0) / box.size.y * 64.0)
	_add(Rect2(box.position.x, y0, box.size.x, y1 - y0), src, amount, oil)


## A spot on whatever wall is behind this point. long: how much it is drawn out, turn: which way.
func on_wall(p: Vector2, r: float, amount := 1.0, oil := false, long := 1.0, turn := 0.0) -> void:
	if blind or (storeys and from.x != 1 << 20 and (p.y < from.y or p.y >= from.y + HIGH)):
		return
	var half := Vector2(r * long, r) * FINE / EDGE
	var at := Vector2(fposmod(p.x, WIDE) * FINE, fposmod(p.y, HIGH) * FINE)
	dabs.append([Transform2D(turn, at), Rect2(-half, half * 2.0), Rect2(0, 0, 64, 64), Color(0.0, amount, 0.0) if oil else Color(amount, 0.0, 0.0)])
	damp = 60 * 60 * 4


func _add(box: Rect2, src: Rect2, amount: float, oil: bool) -> void:
	dabs.append([Transform2D.IDENTITY, box, src, Color(0.0, amount, 0.0) if oil else Color(amount, 0.0, 0.0)])
	damp = 60 * 60 * 4


func _draw_dabs() -> void:
	for d: Array in dabs:
		var t: Transform2D = d[0]
		var box: Rect2 = d[1]
		var far := box.size.length()
		var x := t.origin.x + box.get_center().x if t.origin != Vector2.ZERO else box.get_center().x
		paint.draw_set_transform_matrix(t)
		paint.draw_texture_rect_region(brush, box, d[2], d[3])
		for s: float in [-1.0, 1.0]:                     # over the seam, where the map begins again
			if (s < 0.0 and x + far > SIZE.x) or (s > 0.0 and x - far < 0.0):
				paint.draw_set_transform_matrix(t.translated(Vector2(s * SIZE.x, 0)))
				paint.draw_texture_rect_region(brush, box, d[2], d[3])


## Rain takes a little away every now and then. One step is a 255th.
func rinse(k: float) -> void:
	if damp > 0:
		damp -= 1
		washed += k
		if lake < INF:
			thinned += 0.17


func clear() -> void:
	dabs.clear()
	washed = 0.0
	thinned = 0.0
	damp = 0
	from = Vector2i(1 << 20, 0)
	wipes = [Rect2(Vector2.ZERO, SIZE)]


## The map follows the middle of the picture.
func follow(eye: Vector2) -> void:
	var to := Vector2i(floori(eye.x) - WIDE / 2, floori(eye.y) - HIGH / 2)
	var lane := floori(eye.y) - LANES / 2
	if blind or (to == from and lane == lane_from):
		return
	var fresh := from.x == 1 << 20                           # nothing has left the map yet: the first spots stay
	var had := wipes.size()
	if absi(to.x - from.x) >= WIDE or absi(to.y - from.y) >= HIGH or absi(lane - lane_from) >= LANES:
		wipes = [Rect2(Vector2.ZERO, SIZE)]
		had = 0
	else:
		for c in _coming(from.x, to.x, WIDE):
			wipes.append(Rect2(posmod(c, WIDE) * FINE, 0, FINE, SIZE.y))
		for r in _coming(from.y, to.y, HIGH):
			wipes.append(Rect2(0, posmod(r, HIGH) * FINE, SIZE.x, FINE))
		for r in _coming(lane_from, lane, LANES):
			wipes.append(Rect2(0, LANES_AT + posmod(r, LANES) * LANE, SIZE.x, LANE))
	from = to
	lane_from = lane
	if storeys and not fresh and not dabs.is_empty() and wipes.size() > had:      # what still waits to be painted there belongs to the place that has left the map
		var gone := wipes.slice(had)
		dabs = dabs.filter(func(d: Array) -> bool:
			var t: Transform2D = d[0]
			var box: Rect2 = d[1]
			var at := t * box.get_center()
			return not gone.any(func(r: Rect2) -> bool: return r.has_point(at)))


## The columns that are new on the map when its first one moves from a to b.
func _coming(a: int, b: int, n: int) -> Array:
	return range(a + n, b + n) if b > a else range(b, a)


## Before every picture.
func show_up() -> void:
	if blind or (dabs.is_empty() and wipes.is_empty() and washed < 1.0 and thinned < 1.0):
		return
	for n: Node2D in [wipe, wash, paint]:
		n.queue_redraw()
	render_target_update_mode = SubViewport.UPDATE_ONCE
	asked = true


## Only what has really been drawn is forgotten: pictures can be left out.
func _drawn() -> void:
	if not asked:
		return
	asked = false
	dabs.clear()
	wipes.clear()
	washed -= floorf(washed)
	thinned -= floorf(thinned)
	for n: Node2D in [wipe, wash, paint]:
		n.queue_redraw()
