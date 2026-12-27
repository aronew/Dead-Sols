class_name Lamp
extends Node2D
## The lantern on the Lantern Keeper's hook. It is in none of her drawings: it hangs there by its ring, is always late, swings on when she
## stops, and turns a little about its own axis. Pictures: art/blender/keeperlamp.py, six directions, lit and out.
## Its light is its own: a hard-edged glow round it, and a pale spot on the floor under it. When it goes out, both are gone in the same tick.

const TURNS := 6
const LONG := 0.46              ## from the hook to its middle
const HEAVY := 0.022            ## how hard it wants to hang straight down
const SLOW := 0.975             ## what is left of its swing after a tick
const GLOW := Color("ffc266")
const SHINES := [[0.98, 0.09], [0.60, 0.16]]       ## how far the light reaches, in cells, and how strong it is there

var mob: Mob
var at := Vector2.ZERO          ## the hook, in the level
var way := 0.0                  ## how far it hangs from straight down, in radians, against the clock
var spin := 0.0
var round_ := 0.0               ## turned about its own axis, in degrees
var rolls := 0.0
var lit := true
var bright := 1.0               ## how far it shines now: more while it is held up,
var wants := 1.0                ## and where to
var shine := Node2D.new()       ## the light itself: the night does not darken it
var carried := Vector2.ZERO     ## what the hook did in the last tick


func setup(who: Mob) -> void:
	mob = who
	var m := ShaderMaterial.new()
	m.shader = InkSprite.SHADER
	material = m
	shine.material = Pen.FLAT
	shine.add_to_group("shines")
	shine.draw.connect(_draw_shine)
	add_child(shine)
	at = mob.pos + mob.sprite.anchor("hook")


## Its middle, in the level.
func middle() -> Vector2:
	return at + Vector2(0, LONG).rotated(-way)


func tick() -> void:
	var to := mob.pos + mob.sprite.anchor("hook")
	var step := to - at
	if step.length() > 3.0:                                 # she has been put somewhere else
		carried = Vector2.ZERO
		step = Vector2.ZERO
	at = to
	var jerk := (step - carried).limit_length(0.30)         # the drawings change on twos and threes: the hook jumps, the weight below does not
	carried = step
	spin -= (jerk.x * cos(way) - jerk.y * sin(way)) * 0.42 / LONG
	spin -= sin(way) * HEAVY / LONG
	spin = clampf(spin * SLOW, -0.22, 0.22)
	way += spin
	if absf(way) > 1.25:                                    # it never goes over the top
		way = signf(way) * 1.25
		spin *= -0.3
	bright = lerpf(bright, wants, 0.18)
	rolls = lerpf(rolls, spin * 26.0, 0.10)
	round_ += rolls
	if mob.flash > 0:
		(material as ShaderMaterial).set_shader_parameter("flash", Art.CREAM)
	else:
		(material as ShaderMaterial).set_shader_parameter("flash", Color(Art.CREAM, 0.0))


## Drawn anew with every picture: a blow can change her drawing while the world stands still, and the lantern has to be on the hook then too.
func _process(_delta: float) -> void:
	queue_redraw()
	shine.queue_redraw()


func _draw() -> void:
	if not Art.sets.has("keeperlamp"):
		return
	var frames: Array[Art.Frame] = (Art.sets["keeperlamp"]["lit" if lit else "out"] as Art.Clip).frames
	var pic := frames[posmod(roundi(round_ * TURNS / 60.0), TURNS)]
	draw_set_transform((mob.sprite.anchor("hook")) * Art.CELL + mob.sprite.position, -way)      # not where it was in the tick: her drawing may have changed since
	draw_texture_rect_region(pic.tex, pic.dst, pic.src)


func _draw_shine() -> void:
	if not lit or not mob.alive():
		return
	var hook := (mob.sprite.anchor("hook")) * Art.CELL + mob.sprite.position
	glow_at(shine, hook + Vector2(0, LONG).rotated(-way) * Art.CELL, bright, mob.game.beat)
	# and what of it lies on the floor
	var foot := middle()
	var floor_: float = mob.level.floor_below(foot.x, foot.y)
	var k := clampf(1.0 - (floor_ - foot.y) / 3.4, 0.0, 1.0)
	if k <= 0.0:
		return
	var l: PackedVector2Array = mob.game.marks.line(Vector2(foot.x, floor_), -0.95 * bright)
	l.reverse()
	l.append_array(mob.game.marks.line(Vector2(foot.x, floor_), 0.95 * bright).slice(1))
	var up := PackedVector2Array()
	var low := PackedVector2Array()
	for p in l:
		var h := sqrt(maxf(1.0 - pow((p.x - foot.x) / (0.95 * bright), 2.0), 0.0)) * 0.95 * bright * Marks.FLAT
		up.append((p - mob.pos - Vector2(0, h)) * Art.CELL)
		low.append((p - mob.pos + Vector2(0, h)) * Art.CELL)
	Pen.band(shine, up, low, Color(GLOW, 0.20 * k))


## A flame behind paper: two flat discs, one in the other. They are never quite still.
static func glow_at(on: CanvasItem, c: Vector2, size: float, beat: int) -> void:
	var flick := 1.0 + 0.025 * sin(beat / 5 * 2.4) + 0.02 * sin(beat / 7 * 5.1)
	for s: Array in SHINES:
		on.draw_circle(c, float(s[0]) * size * flick * Art.CELL, Color(GLOW, s[1]), true, -1.0, true)


## The lantern when nobody holds it any more: it rolls (gore.gd), burns on for two seconds, gutters and goes out.
class Fallen extends Node2D:
	const BURNS := 120
	const GUTTERS := 34
	const TAKES := 9                ## out of her hand a dead wick takes fire once more

	var game: Node
	var piece: Gore.Piece
	var looks := {}                 ## the same piece with a flame and without one
	var on := true
	var t := 0
	var beat := 0

	func _init() -> void:
		material = Pen.FLAT

	func follow(who: Node, p: Gore.Piece, lit: bool) -> void:
		on = lit
		game = who
		piece = p
		beat = game.beat
		for n: String in ["lit", "out"]:
			var f: Art.Frame = (Art.sets["keeperlamp"][n] as Art.Clip).frames[0]
			var c := Art.Chunk.new()
			for q: String in ["name", "hull", "at", "on", "way", "from", "bleeds", "area", "metal", "ball", "hoop", "rest"]:
				c.set(q, p.chunk.get(q))
			c.tex = f.tex
			c.src = f.src
			c.dst = Rect2(p.chunk.dst.get_center() - f.dst.size * 0.5, f.dst.size)
			looks[n] = c
		piece.chunk = looks["lit" if on else "out"]

	func _process(_delta: float) -> void:
		if not piece in game.gore.pieces:
			queue_free()
			return
		while beat < game.beat:
			beat += 1
			t += 1
			if t == TAKES and not on:
				on = true
				Sfx.play("kindle", -11.0)
			if t > BURNS - GUTTERS and t < BURNS:                              # twice it is nearly gone, and comes back
				var u := t - (BURNS - GUTTERS)
				on = not (u in [6, 7, 8, 18, 19, 20, 21, 22])
			if t == BURNS:
				on = false
				Sfx.play("snuff", -9.0)
			if t >= BURNS and t % 10 == 0:
				game.fx.puff(piece.pos + Vector2(0, -0.25), 0.08, Vector2(0.002, -0.020), 32)
			piece.chunk = looks["lit" if on else "out"]
			if t > BURNS + 32:
				queue_free()
				return
		queue_redraw()

	func _draw() -> void:
		if on and t < BURNS:
			Lamp.glow_at(self, game.gore.seen(piece.pos, piece.deep) * Art.CELL, 0.95 if t < BURNS - GUTTERS else 0.72, beat)
