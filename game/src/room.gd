class_name Room
extends Node2D
## One painted room: parallax layers, moving props, and the collision grid they were painted around.

const CELL := Art.CELL
const ORDER := ["sky", "sun", "far", "mid", "near", "play", "front"]

class Prop:
	var node: Sprite2D
	var kind: String
	var phase: float
	var speed: float
	var at: Vector2          ## cells, in its own layer
	var bend := 0.0          ## pushed by things running past
	var bend_v := 0.0
	var base_scale: Vector2
	var px := 72.0           ## texture pixels per cell

var grid: PackedStringArray
var w := 0
var h := 0
var data := {}
var layers := {}             ## name -> Node2D
var scroll := {}
var props: Array[Prop] = []
var stirrable: Array[Prop] = []
var lamps := {}              ## layer name -> props that give light
var front: Array[Prop] = []  ## plants in front of the action; they fade when the hero is behind them
var paint: ShaderMaterial    ## repaints every layer for the hour of the day
var over := Node2D.new()     ## grass in front of the characters
var clock := 0.0


func open(room_name: String, art_name: String) -> void:
	data = Art.read_json("res://rooms/%s.json" % room_name)
	grid = PackedStringArray(data.grid)
	w = grid[0].length()
	h = grid.size()
	var dir := "res://art/%s/" % art_name
	var index: Dictionary = Art.read_json(dir + "layers.json")
	var pj: Dictionary = Art.read_json(dir + "props.json")
	for n: String in ORDER:
		var layer := Node2D.new()
		layer.name = n
		var L: Dictionary = index[n]
		scroll[n] = Vector2(L.scroll[0], L.scroll[1])
		_place_props(layer, pj, n, "back", dir)
		var k: float = CELL / float(L.px)
		for p: Dictionary in L.parts:
			var s := Sprite2D.new()
			s.texture = Art.picture(dir + p.file)
			s.centered = false
			s.scale = Vector2(k, k)
			s.position = Vector2(p.x, p.y) * k
			s.material = paint
			layer.add_child(s)
		_place_props(layer, pj, n, "front", dir)
		layers[n] = layer
	_place_props(over, pj, "play", "over", dir)


func _place_props(parent: Node2D, pj: Dictionary, layer: String, order: String, dir: String) -> void:
	for q: Dictionary in pj.props:
		if q.layer != layer or q.order != order:
			continue
		var t: Dictionary = pj.textures[q.tex]
		var p := Prop.new()
		var s := Sprite2D.new()
		s.texture = Art.picture(dir + t.file)
		s.centered = false
		s.offset = -Vector2(t.pivot[0], t.pivot[1])
		var k: float = CELL / float(t.px) * float(q.s)
		p.base_scale = Vector2(-k if q.flip else k, k)
		s.scale = p.base_scale
		s.position = Vector2(q.x, q.y) * CELL
		p.node = s
		p.kind = q.kind
		p.phase = q.phase
		p.speed = q.speed
		p.at = Vector2(q.x, q.y)
		p.px = float(t.px)
		s.material = paint
		parent.add_child(s)
		if q.kind == "lantern":
			if not lamps.has(layer):
				lamps[layer] = []
			lamps[layer].append(p)
		if layer == "front":
			front.append(p)
		props.append(p)
		if layer == "play" and q.kind in ["sunflower", "tuft", "lantern"]:
			stirrable.append(p)


## Everything in the room breathes a little. Gears move like a clock: one tick a second.
func animate(delta: float) -> void:
	clock += delta
	var beat := floorf(clock) + ease(minf(fposmod(clock, 1.0) * 5.0, 1.0), 0.25)
	for p in props:
		var a := clock * p.speed + p.phase
		p.bend_v += (-p.bend * 60.0 - p.bend_v * 5.0) * delta
		p.bend += p.bend_v * delta
		match p.kind:
			"gear":
				p.node.rotation = beat * p.speed * 1.5 + p.phase
			"lantern":
				p.node.rotation = sin(a * 1.7) * 0.035 + p.bend * 0.8
			"tall":
				p.node.skew = (sin(a * 1.3) * 0.012 + sin(clock * 0.7 - p.at.x * 0.35) * 0.014) * signf(p.base_scale.x)
			"banner":
				p.node.skew = sin(a * 1.1) * 0.030 + sin(a * 2.7) * 0.012
				p.node.scale.x = p.base_scale.x * (1.0 + sin(a * 1.9) * 0.025)
			_:
				var gust := sin(clock * 0.7 - p.at.x * 0.35)
				var d := signf(p.base_scale.x)
				p.node.skew = (sin(a * 2.1) * 0.022 + gust * 0.035 + p.bend) * d


## who: the hero's box on screen, in pixels.
func clear_view(who: Rect2, delta: float) -> void:
	for p in front:
		var r := p.node.get_global_transform() * p.node.get_rect()
		var goal := 0.28 if r.grow(-20.0).intersects(who) else 1.0
		p.node.modulate.a = move_toward(p.node.modulate.a, goal, delta * 4.0)


## Plants and lamps near x lean away from whatever just went past.
func stir(at: Vector2, force: float, reach := 1.1) -> void:
	for p in stirrable:
		var d := p.at - at
		if absf(d.x) < reach and absf(d.y) < 2.4:
			p.bend_v += force * (1.0 - absf(d.x) / reach) * (3.0 if p.kind == "tuft" else 2.0)


## `past`: how far a wide window reaches beyond the composed view on each side. It keeps every layer centred on its composition.
func scroll_to(cam: Vector2, past := 0.0) -> void:
	for n: String in layers:
		(layers[n] as Node2D).position = (Vector2(past * (1.0 - scroll[n].x), 0) - cam * scroll[n]) * CELL
	over.position = -cam * CELL


# ---------------------------------------------------------------- collision, in cells
func solid(cx: int, cy: int) -> bool:
	if cx < 0 or cx >= w:
		return true
	if cy < 0:
		return grid[0][cx] == "#"
	if cy >= h:
		return true
	return grid[cy][cx] == "#"


func one_way(cx: int, cy: int) -> bool:
	return cx >= 0 and cx < w and cy >= 0 and cy < h and grid[cy][cx] == "="


## First floor at or below y (solid or one-way), or h.
func floor_below(x: float, y: float) -> float:
	var cx := int(floorf(x))
	for cy in range(int(ceilf(y - 0.02)), h + 1):
		if solid(cx, cy) or one_way(cx, cy):
			return cy
	return h


## Clear line of sight through solid cells.
func sees(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) * 2.0) + 1
	for i in range(1, n):
		var p := a.lerp(b, float(i) / n)
		if solid(int(floorf(p.x)), int(floorf(p.y))):
			return false
	return true
