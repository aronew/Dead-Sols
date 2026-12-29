extends Node2D
## Three bubbles at her heels: she has a jump to spare. They trail a little behind her, and they burst when she uses it, or when she lands with it.

const C := Art.CELL
const SIZES := [0.17, 0.115, 0.082]
const PLACES := [Vector2(-0.22, 0.10), Vector2(0.16, 0.26), Vector2(-0.02, 0.46)]
const GROWS := 6                 ## ticks until they have their full size,
const BURSTS := 7                ## and until nothing is left of them

var hero: Hero
var colour := Color.WHITE
var age := -1                    ## ticks since they came up. -1: there are none
var burst := -1                  ## ticks since they have burst
var spots := PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])
var last := PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])


func _init() -> void:
	material = Pen.FLAT


func comes() -> void:
	age = 0
	burst = -1
	for i in 3:
		spots[i] = _heels()
		last[i] = spots[i]


func goes() -> void:
	if age >= 0 and burst < 0:
		burst = 0


func tick() -> void:
	if age < 0:
		return
	age += 1
	if burst >= 0:
		burst += 1
		if burst > BURSTS:
			age = -1
	for i in 3:
		last[i] = spots[i]
		if burst < 0:
			var to: Vector2 = _heels() + PLACES[i] * Vector2(hero.dir, 1.0) + Vector2(sin(age * 0.21 + i * 2.1) * 0.05, 0.0)
			spots[i] = spots[i].lerp(to, 0.55 - 0.10 * i)
	queue_redraw()


## Between her feet: that is where the next jump comes from.
func _heels() -> Vector2:
	return hero.pos + (hero.sprite.anchor("footN", Vector2.ZERO) + hero.sprite.anchor("footF", Vector2.ZERO)) * 0.5


func _process(_d: float) -> void:
	if age >= 0:
		queue_redraw()


func _draw() -> void:
	if age < 0:
		return
	var u: float = Engine.get_physics_interpolation_fraction()
	for i in 3:
		var at := last[i].lerp(spots[i], u) * C
		var r: float = SIZES[i] * C * minf(float(age) / GROWS, 1.0)
		if burst < 0:
			r *= 1.0 + 0.35 * maxf(1.0 - absf(age - GROWS) / 4.0, 0.0)
			draw_circle(at, r + Fx.LINE * 0.9, Fx.INK, true, -1.0, true)
			draw_circle(at, r, colour, true, -1.0, true)
			draw_circle(at + Vector2(-0.14, -0.18) * r, r * 0.74, Fx.FOAM, true, -1.0, true)
		else:                                                      # it bursts: what is left of its skin flies apart
			var v := float(burst) / BURSTS
			for k in 5:
				var a := TAU * (k + 0.35 * i) / 5.0
				var way := Vector2.from_angle(a)
				draw_line(at + way * r * (1.0 + 1.1 * v), at + way * r * (1.45 + 1.5 * v), Fx.INK, 4.4 * (1.0 - v), true)
				draw_line(at + way * r * (1.0 + 1.1 * v), at + way * r * (1.40 + 1.4 * v), Fx.FOAM, 2.4 * (1.0 - v), true)
