class_name Sip
extends Node2D
## She drinks out of one of Nagi's glasses. There is no drawing of it, but there are those in which she drinks from her flask: art/ink/sips.py takes her arm and her head out of
## them and lays them on the drawing in which she stands with her weapon hanging down. So for these moments everything over her belt is one of four pictures, and below it nothing
## changes and nothing jumps: InkSprite leaves out what lies above the line (cut). The glass is drawn behind the picture (Bar), and so her fingers close in front of it.
##
## It only fits that one drawing. The giant sword lies on her shoulder, and with it, or while she moves, the glass only tips at her lips.

## Which picture it is, one after the other, and for how many ticks: her palm, at her lips, her head thrown back, and down again.
const STEPS := [[0, 13], [1, 5], [2, 17], [3, 4], [0, 4]]
const LIPS := 15                      ## when the first swallow goes down,
const EMPTY := 31                     ## and from this tick on there is nothing in it any more

static var spec := {}                 ## which weapons there are pictures for, and where they lie on the page
static var page: Texture2D

var t := -1                           ## for how long. -1: she does not drink


func _ready() -> void:
	var m := ShaderMaterial.new()
	m.shader = InkSprite.SHADER
	material = m


static func _reads() -> void:
	if spec.is_empty():
		spec = Art.read_json("res://art/sip/sip.json")
		page = Art.picture("res://art/sip/sip.png")


## The four pictures for these drawings of hers, {}: there are none.
static func _of(who: String) -> Dictionary:
	_reads()
	return spec.sets.get(spec.like.get(who, who), {})


## Does she stand as she stands in the pictures?
static func can(hero: Hero) -> bool:
	var s := hero.sprite
	var q := _of(s.who)
	return not q.is_empty() and hero.state == Hero.S.MOVE and hero.grounded and s.clip.name == q.clip and s.index == s.clip.frames.size() - 1 and s.bent == Vector3.ZERO and not s.gone


func begins() -> void:
	t = 0


func ends() -> void:
	t = -1
	_her().cut = -INF
	queue_redraw()


func _her() -> InkSprite:
	return get_parent()


func empty() -> bool:
	return t >= EMPTY


## Once every tick, also when there is nothing left in the glass: her arm still has to come down.
func tick(hero: Hero) -> void:
	if t < 0:
		return
	t += 1
	if t >= total() or not can(hero):
		ends()


static func total() -> int:
	return STEPS.reduce(func(sum: int, q: Array) -> int: return sum + q[1], 0)


func _now() -> int:
	var left := t
	for q: Array in STEPS:
		left -= q[1]
		if left < 0:
			return q[0]
	return STEPS[-1][0]


## Where the foot of the glass is, from her feet, and how far it is tilted.
func held() -> Array:
	var s := _her()
	var q: Dictionary = _of(s.who).frames[_now()]
	var at := s.laid()
	var turn := deg_to_rad(q.turn)
	return [at * (Vector2(q.foot[0], q.foot[1]) * Art.CELL) / Art.CELL, -turn if s.flip else turn]


func show_it() -> void:
	if t < 0:
		return
	_her().cut = _of(_her().who).cut
	queue_redraw()


func _draw() -> void:
	if t < 0:
		return
	var s := _her()
	var q: Dictionary = _of(s.who).frames[_now()]
	var k := Art.CELL / float(spec.px)
	var from := Rect2(q.r[0], q.r[1], q.r[2], q.r[3])
	draw_set_transform_matrix(s.laid())
	draw_texture_rect_region(page, Rect2(Vector2(q.o[0], q.o[1]) * k, from.size * k), from)
