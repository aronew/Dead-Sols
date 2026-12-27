class_name Decoy
extends Node2D
## A picture of light of somebody: any clip of any pack, at any place, drawn as light. It never hurts and nobody can hurt it, and it is no enemy:
## not in game.mobs, so nobody aims at it and no room waits for it. At one touch it tears apart, and there is no blow to be felt.
## All of them lie on a sheet of their own behind the characters (Sheet, main.pictures): so none has a shadow, or stands in a puddle.
##   var d := Decoy.new().shows("tech", "windup", at, dir)      any clip, and there it stands, drawn from the top down
##   game.pictures.add(d)
##   d.sprite.play("strike"), d.pos, d.dir, d.solid             moved by whoever threw it, or by a class of its own with act()
##   d.tear(1.0)                                                it falls into strips; d.fold(): it is taken back

const C := Art.CELL
const CORAL := [Color("a4434f"), Color("ee6f5c"), Color("ffc6ab"), Color("fff6ec")]      ## dark, middle, light, and what is ink in the drawing
const SOLID := 0.86
const DRAWN := 14               ## ticks until all of it is there
const TORN := 20                ## and until nothing is left of it
const STRIP := 0.055            ## how high one of its strips is, in cells

var game: Node
var pack := ""
var sprite := InkSprite.new()
var pos := Vector2.ZERO
var last := Vector2.ZERO
var dir := 1.0
var half := 0.40
var tall := 2.0
var colours: Array = CORAL
var solid := SOLID              ## how much one sees of it at most,
var dim := 1.0                  ## and how much of that now
var t := 0
var drawn := DRAWN              ## ticks until all of it is there: 0, and it is there at once
var fading := 0                 ## more than 0: it is being taken back
var torn := 0                   ## more than 0: it is falling apart
var side := 1.0                 ## which way
var jumps := 0                  ## ticks for which its strips jump about
var frail := true               ## tears when somebody runs into it
var own := randf() * 90.0
var look := ShaderMaterial.new()


func shows(who: String, clip: String, at: Vector2, way := 1.0, paint: Array = CORAL, much := SOLID) -> Decoy:
	pack = who
	pos = at
	last = at
	dir = way
	colours = paint
	solid = much
	sprite.setup(who)
	sprite.play(clip)
	return self


func _ready() -> void:
	look.shader = preload("res://src/decoy.gdshader")
	for i in 4:
		look.set_shader_parameter(["deep", "mid", "pale", "line"][i], colours[i])
	look.set_shader_parameter("own", own)
	material = look
	sprite.visible = false                                  # it only counts the ticks: the strips are drawn here
	add_child(sprite)


## Is all of it there?
func whole() -> bool:
	return torn == 0 and fading == 0 and t >= drawn


func gone() -> bool:
	return torn > TORN or fading > DRAWN


func box() -> Rect2:
	return Rect2(pos.x - half, pos.y - tall, half * 2.0, tall)


## One touch is enough. to: which way the strips fly. db: how loud.
func tear(to := 0.0, db := -8.0) -> void:
	if torn > 0:
		return
	torn = 1
	side = to if to != 0.0 else (1.0 if randf() < 0.5 else -1.0)
	Sfx.play("tear", db)


## Goes back into the light it came from, without a sound.
func fold() -> void:
	if fading == 0 and torn == 0:
		fading = 1


func tick() -> void:
	last = pos
	t += 1
	jumps = maxi(jumps - 1, 0)
	if torn > 0:
		torn += 1
	elif fading > 0:
		fading += 1
	else:
		if t >= drawn:
			act()
		if frail and t > 4 and game.hero.box().grow(-0.12).intersects(box().grow_individual(-0.12, 0, -0.12, 0)):
			tear(signf(game.hero.pos.x - game.hero.last.x))
	sprite.flip = dir < 0.0
	sprite.tick()
	queue_redraw()


## What it does by itself.
func act() -> void:
	pass


func place(alpha: float) -> void:
	position = last.lerp(pos, alpha) * C


## Drawn in strips, always: two of them have slipped a little, more when it has just jumped, and all of them fly when it tears.
func _draw() -> void:
	var f := sprite.frame()
	var beat := t / 8
	look.set_shader_parameter("solid", solid * dim)
	look.set_shader_parameter("clock", float(beat))
	var shown := 1.0 - clampf(fading / float(DRAWN), 0.0, 1.0) if fading > 0 else (1.0 if drawn == 0 else clampf(t / float(drawn), 0.0, 1.0))
	look.set_shader_parameter("upto", lerpf(-tall * 1.35 * C, 30.0, shown * shown) if shown < 1.0 else 9999.0)
	look.set_shader_parameter("hot", clampf(torn / 5.0, 0.0, 0.55) if torn > 0 else 0.0)
	var high := sprite.squash.y
	draw_set_transform_matrix(Transform2D(Vector2(-sprite.squash.x if sprite.flip else sprite.squash.x, 0.0), Vector2(0.0, high), Vector2.ZERO))
	var roll := RandomNumberGenerator.new()
	roll.seed = int(own * 1000.0) + (0 if torn > 0 else (t / 2 if jumps > 0 else beat) * 31)
	var y := f.dst.position.y
	var end := f.dst.end.y
	if torn > 0:
		var u := torn / float(TORN)
		while y < end:
			var h := minf(STRIP * C * roll.randf_range(0.6, 2.2), end - y)
			var fast := roll.randf_range(0.15, 1.0)
			var goes := (side if roll.randf() < 0.78 else -side) * (-1.0 if sprite.flip else 1.0)
			var left := clampf((roll.randf_range(0.45, 1.0) - u) * 5.0, 0.0, 1.0)
			_strip(f, y, h * (1.0 - 0.5 * u), goes * fast * 1.5 * C * (1.0 - pow(1.0 - u, 2.2)), left, -roll.randf_range(0.0, 0.25) * C * u)
			y += h
		return
	var slips := []
	for k in (2 if jumps == 0 else 7):
		slips.append([-roll.randf_range(0.42, tall) * C, roll.randf_range(0.035, 0.085) * C, (roll.randf_range(0.035, 0.075) if jumps == 0 else roll.randf_range(0.08, 0.34)) * C * (1.0 if roll.randf() < 0.5 else -1.0)])
	slips.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for s: Array in slips:
		var from := maxf(s[0], y)
		var h := minf(s[1], end - from)
		if h <= 0.0 or s[0] + s[1] < y:
			continue
		_strip(f, y, from - y, 0.0)
		_strip(f, from, h, s[2])
		y = from + h
	_strip(f, y, end - y, 0.0)


func _strip(f: Art.Frame, y: float, high: float, off: float, much := 1.0, up := 0.0) -> void:
	if high <= 0.0 or much <= 0.0:
		return
	var k := f.src.size.y / f.dst.size.y
	draw_texture_rect_region(f.tex, Rect2(f.dst.position.x + off, y + up, f.dst.size.x, high), Rect2(f.src.position.x, f.src.position.y + (y - f.dst.position.y) * k, f.src.size.x, high * k), Color(1, 1, 1, much))


## The light on its way from an edge (a0, a1) to what it draws (b0, b1): a haze that thins out, and a few straight lines. All in cells.
static func cone(on: CanvasItem, a0: Vector2, a1: Vector2, b0: Vector2, b1: Vector2, much: float, clock: float, haze: Color = CORAL[1], rays: Color = CORAL[3]) -> void:
	var n := 8
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	for i in n + 1:
		var u := float(i) / n
		pts.append_array([a0.lerp(b0, u) * C, a1.lerp(b1, u) * C])
		var c := Color(haze, lerpf(0.46, 0.05, sqrt(u)) * much)
		cols.append_array([c, c])
		if i < n:
			idx.append_array([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2])
	RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), idx, pts, cols)
	for i in 8:
		var u: float = [0.0, 0.11, 0.24, 0.41, 0.55, 0.72, 0.88, 1.0][i]
		if i > 0 and i < 7:
			u += 0.045 * sin(clock * (0.021 + 0.007 * i) + i * 2.1)
		var p := a0.lerp(a1, u) * C
		var q := b0.lerp(b1, u) * C
		var k: float = [0.95, 0.35, 0.6, 0.3, 0.55, 0.3, 0.45, 0.95][i] * much
		on.draw_polyline_colors(PackedVector2Array([p, p.lerp(q, 0.35), p.lerp(q, 0.7), q]), PackedColorArray([Color(rays, k), Color(rays, k * 0.72), Color(rays, k * 0.38), Color(rays, k * 0.06)]), 1.7, true)


## The sheet they lie on: one place behind that of the characters, drawn only as long as there is something on it.
class Sheet extends SubViewport:
	var game: Node
	var all: Array[Decoy] = []
	var world := Node2D.new()
	var beams := Node2D.new()                   ## behind the pictures: light on its way to them. Whoever throws them draws here (beams.draw)
	var lit := 0                                ## ticks for which it is still needed without any picture on it
	var film: MeshInstance3D

	func open(main: Node) -> void:
		game = main
		transparent_bg = true
		disable_3d = true
		size_2d_override_stretch = true
		render_target_update_mode = UPDATE_DISABLED
		canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		main.add_child(self)
		add_child(world)
		world.add_child(beams)
		beams.material = Pen.FLAT
		var m := Place.painted("stage.gdshader")
		m.set_shader_parameter("stage", get_texture())
		film = Place.over_all(m, 9)
		film.visible = false
		main.scenery.add_child(film)

	func add(d: Decoy) -> Decoy:
		d.game = game
		all.append(d)
		world.add_child(d)
		d.place(1.0)
		return d

	func clear() -> void:
		for d in all:
			d.queue_free()
		all.clear()
		lit = 0

	func tick() -> void:
		lit = maxi(lit - 1, 0)
		for d in all:
			d.tick()
			if d.gone():
				d.queue_free()
		all = all.filter(func(d: Decoy) -> bool: return not d.gone())

	## May one of them stand here: floor under both feet, room for it, no lift, and nothing behind it that shines as it does ("no_ghosts" of the room)?
	func fits(p: Vector2) -> bool:
		var level: Level = game.level
		if level.inside(p + Vector2(0, -0.6)) or level.inside(p + Vector2(0, -1.9)) or level.floor_below(p.x - 0.3, p.y - 0.6) > p.y + 0.5 or level.floor_below(p.x + 0.3, p.y - 0.6) > p.y + 0.5:
			return false
		if game.lifts.any(func(l: Lift) -> bool: return p.x > l.x0 - 0.4 and p.x < l.x1 + 1.4 and p.y > l.top - 0.2 and p.y < l.foot + 0.2):
			return false
		var r: Room = level.rooms[level.room_at(p)]
		return not r.data.get("no_ghosts", []).any(func(q: Array) -> bool: return p.x - r.at.x > q[0] and p.x - r.at.x < q[1] and absf(p.y - r.at.y - q[2]) < 3.0)

	## A blade, a saw or a shot goes through here: from a to b, or this area.
	func touched(area: Rect2, to: float, a := Vector2.INF, b := Vector2.INF) -> void:
		for d in all:
			if d.torn == 0 and d.t > 2 and (area.intersects(d.box()) if a == Vector2.INF else game._crosses(d.box(), a, b)):
				d.tear(to)

	func show_at(alpha: float) -> void:
		var on := lit > 0 or not all.is_empty()
		film.visible = on
		render_target_update_mode = UPDATE_ALWAYS if on else UPDATE_DISABLED
		if not on:
			return
		if size != game.stage.size:
			size = game.stage.size
		if size_2d_override != game.stage.size_2d_override:
			size_2d_override = game.stage.size_2d_override
		world.scale = game.world.scale
		world.position = game.world.position
		for d in all:
			d.place(alpha)
		beams.queue_redraw()
