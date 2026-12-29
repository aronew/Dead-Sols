extends Drink
## Barrel Roll: every roll loads her gun. It is loaded the moment the roll begins, so whatever comes out of the roll, however early, has it already. What she sees and
## hears of it are the ticks after that: the new load flies round with her, over her head and down into the gun, and there it clicks.

const CLICKS := 8                ## ticks into the roll
const COMES := Vector2(-1.05, -0.75)      ## where it comes from, behind her,
const OVER := Vector2(-0.35, -3.70)       ## and what it goes round. For a hero who looks to the right, from her feet
const TRAIL := 0.62              ## so much of its way is seen behind it
const SHINES := 9                ## ticks the gun flashes when it is in
const LOADS := {"smg": ["magazine", "well"], "double": ["shell", "breech"], "laser": ["", "lens"]}      ## the picture of a load, and where it goes in

var gun: Arm                     ## the one it flies into. null: nothing is on its way
var t := 0
var shut := 99                   ## ticks since the last one went in
var flies := Node2D.new()
var pictures := {}
var many := 1                    ## two shells, if both are gone


func drunk() -> void:
	flies.material = Pen.FLAT
	flies.draw.connect(_draw)
	flies.hide()
	hero.before.add_child(flies)
	for n: String in ["magazine", "shell"]:
		pictures[n] = Art.picture("res://art/arms/%s.png" % n)


func over() -> void:
	flies.queue_free()


func dropped() -> void:
	gun = null
	shut = 99
	flies.hide()


func rolled() -> void:
	var g := hero.carries(true)
	if g == null or not LOADS.has(g.name):
		return
	var full := g.gauge().count(1.0)
	if not g.topped():
		return
	many = g.gauge().count(1.0) - full if g.name == "double" else 1
	gun = g
	t = 0
	shut = 99
	if g.name == "smg":                                         # what is in it falls out
		Sfx.play("mag_out", -13.0, 1.1)
		game.fx.drop("magazine", _mouth(), Vector2(-hero.dir * 0.05, -0.05), 0.2 * hero.dir, 200)


func tick() -> void:
	shut += 1
	if gun and gun != hero.carries(true):
		dropped()
	elif gun and t < CLICKS:
		t += 1
		if t == CLICKS:
			_clicks()
	elif shut > SHINES:
		gun = null
	flies.visible = gun != null
	flies.queue_redraw()


func _clicks() -> void:
	shut = 0
	Sfx.play("shut", -7.0, 1.06)
	match gun.name:
		"smg": Sfx.play("mag_in", -11.0, 1.1)
		"laser": Sfx.play("lamp", -9.0, 0.78 + 0.13 * int(gun.gauge().count(1.0)))
	game.hud.show_arms(true)
	game.drinks.did(id)


## Where the load goes in: in her hands, or in what hangs on her back.
func _mouth() -> Vector2:
	if hero.arm == gun:
		return hero.pos + hero.sprite.anchor(LOADS[gun.name][1], Vector2(hero.dir * 0.3, -1.0))
	return hero.worn.lies() * Vector2(0.1, 0.0) if hero.worn.what else hero.pos + Vector2(-hero.dir * 0.2, -1.2)


## Its way, from her feet: from 0, where it comes from, to 1, where it goes in.
func _way(u: float) -> Vector2:
	var a := Vector2(COMES.x * hero.dir, COMES.y)
	var b := Vector2(OVER.x * hero.dir, OVER.y)
	return a.lerp(b, u).lerp(b.lerp(_mouth() - hero.pos, u), u)


func _draw() -> void:
	if gun == null:
		return
	var c := Art.CELL
	if t >= CLICKS:
		_flash((_mouth() - hero.pos) * c, float(shut) / SHINES)
		return
	for i in range(many - 1, -1, -1):
		_load(float(t) / CLICKS - 0.17 * i, c)


func _load(u: float, c: float) -> void:
	if u <= 0.0:
		return
	var line := PackedVector2Array()
	for i in 13:
		line.append(_way(lerpf(maxf(u - TRAIL, 0.0), u, i / 12.0)) * c)
	Pen.stroke(flies, line, 0.085 * c + 4.0, Fx.INK, 0.86)
	Pen.stroke(flies, line, 0.085 * c, colour, 0.86)
	var at := line[-1]
	var n: String = LOADS[gun.name][0]
	if n == "":                                                  # the cannon takes light
		for q: Array in [[0.125, Fx.INK], [0.100, colour], [0.062, Fx.FOAM]]:
			flies.draw_circle(at, q[0] * c, q[1], true, -1.0, true)
		return
	var size: Vector2 = pictures[n].get_size() / 288.0 * 1.4 * c
	flies.draw_set_transform(at, hero.dir * (0.6 + 0.75 * t))
	flies.draw_texture_rect(pictures[n], Rect2(-size * 0.5, size), false)
	flies.draw_set_transform(Vector2.ZERO)


## A short star on the gun, wherever it goes with her.
func _flash(at: Vector2, u: float) -> void:
	var big := 0.62 * sin(PI * pow(clampf(u + 0.12, 0.0, 1.0), 0.6)) * Art.CELL
	for q: Array in [[1.0, colour, 1.9], [0.52, Fx.FOAM, 0.0]]:
		var pts := PackedVector2Array()
		for i in 8:
			pts.append(at + Vector2.from_angle(TAU * i / 8.0) * big * q[0] * (1.0 if i % 4 == 0 else 0.5 if i % 2 == 0 else 0.10))
		Pen.shape(flies, pts, at, q[1], q[2])
