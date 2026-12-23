class_name Mob
extends Body
## What every enemy shares: life, threat, breach, knockback, the thin life bar under its feet, and the way it ends.
## Machines are cut in two. People fall.

const OIL := Color("16201f")

var game: Node
var hero: Hero
var sprite := InkSprite.new()
var kind := ""
var room := 0                   ## the room of the level it belongs to
var dir := -1.0
var hp := 100.0
var hp_max := 100.0
var hp_shown := 100.0
var state := ""
var st := 0
var threat := 0.0
var cooldown := 0
var global_cd := 0              ## one second between any two attacks
var breach := 0.0
var breach_at := 100.0          ## this much damage during a wind-up breaks it
var micro := 0                  ## ticks of hit stun
var flash := 0                  ## ticks left of the flat flash after a blow
var bar := 0                    ## ticks the life bar stays up
var dying := 0                  ## a fallen person stays for a while
var dead := false               ## gone; the room may forget it
var waiting := false            ## waiting for the new hour to reach it
var flies := false
var machine := true
var shadow := 0.62              ## half as wide as the ellipse under it, in cells
var power := 1.0                ## multiplies the damage of every attack; grows with the hour
var heavy := 1.0                ## divides knockback
var chips := Color("e6dcc6")    ## what flies off it
var home := Vector2.ZERO
var held := 0                   ## cut, and does not know it yet: it stands as it stood
var sure := false               ## the next blow goes past every guard
var spent := false              ## one cut straight through for every time it loses its balance
var shake := 0.0                ## trembles while the world stands still
var sway := 0.0                 ## how far the whole figure leans: a spring from the feet up
var sway_v := 0.0
var sway_to := 0.0
var low_blow := false           ## the last blow came down on it: it folds. One from below snaps its head back
var strike_at := Rect2()        ## where the blow it is winding up for will land
var over := Node2D.new()        ## drawn on top of it: a bowstring, a line of aim
var cloth: Array[Sash] = []     ## loose ends of cloth; the drawings only show the knots
var cloth_at: Array[String] = []


func _ready() -> void:
	add_child(sprite)
	add_child(over)
	over.draw.connect(_draw_over)
	material = Pen.FLAT
	over.material = Pen.FLAT
	sprite.setup(kind)
	hp_shown = hp


## Ties two loose ends of cloth to a named point of the drawings.
func tie(at: String, ends: Array, light: Color, dark: Color, behind := false) -> void:
	var s := Sash.new()
	s.cut(ends, light, dark)
	cloth.append(s)
	cloth_at.append(at)
	add_child(s)
	if behind:
		move_child(s, 0)
	s.reset(pos + sprite.anchor(at))


func _draw_over() -> void:
	pass


func go(s: String, clip := "", restart := true) -> void:
	state = s
	st = 0
	if clip != "":
		sprite.play(clip, restart)


func middle() -> Vector2:
	return pos + Vector2(0, -tall * 0.5)


func alive() -> bool:
	return not dead and dying == 0


func winding_up() -> bool:
	return false


## Off balance: it can be cut straight through.
func open() -> bool:
	return state == "stagger" and not spent


## Does not flinch.
func armoured() -> bool:
	return false


## Does its guard stop a blow that travels this way? from: the way the hero is facing.
func guards(_from: float, _big: bool) -> bool:
	return false


## For a player who watches: ticks until its next blow lands (999: none is coming), and where.
func danger() -> Array:
	return [999, Rect2()]


func tick() -> void:
	st += 1
	bar = maxi(bar - 1, 0)
	flash = maxi(flash - 1, 0)
	sprite.set_flash(Art.CREAM, 1.0 if flash > 0 else 0.0)      # held through the freeze, then gone. It never fades
	hp_shown = lerpf(hp_shown, hp, 0.10)
	shake = 0.0
	if dying > 0:
		dying += 1
		physics()
		sprite.tick()
		modulate.a = 1.0 if dying < 74 or dying % 6 < 3 else 0.0
		dead = dying > 96
		_blow()
		queue_redraw()
		return
	if held > 0:
		held -= 1
		st -= 1
		vel = Vector2.ZERO
		_blow()
		queue_redraw()
		return
	cooldown = maxi(cooldown - 1, 0)
	global_cd = maxi(global_cd - 1, 0)
	if not winding_up():
		breach = maxf(breach - 20.0 / 60.0, 0.0)
	micro = maxi(micro - 1, 0)
	sway_to = 0.0
	think()
	_sway()
	sprite.flip = dir < 0.0
	sprite.tick()
	_blow()
	queue_redraw()


func _blow() -> void:
	over.queue_redraw()
	for i in cloth.size():
		cloth[i].tick(pos, pos + sprite.anchor(cloth_at[i]).rotated(sprite.rotation), dir, pos - last)


func think() -> void:
	pass


## It leans away before a blow, whips forward with it, and rocks when it is hit. The feet stay where they are.
func _sway() -> void:
	sway_v += (sway_to - sway) * 0.20 - sway_v * 0.30
	sway = clampf(sway + sway_v, -0.26, 0.26)
	sprite.lean = sway


## Threat rises 3 a second while the hero is in view; at 1.0 the enemy commits. So about a third of a second of notice.
func look(ahead := 15.0, behind := 7.0, up := 4.5, down := 2.5) -> bool:
	var d := hero.pos - pos
	var f := d.x * dir
	var seen: bool = not game.calm and hero.state != Hero.S.DEAD and f < ahead and f > -behind and d.y > -up and d.y < down \
		and level.sees(middle(), hero.pos + Vector2(0, -1.0))
	threat = minf(threat + 3.0 / 60.0, 25.0) if seen else maxf(threat - 16.0 / 60.0 * 0.12, 0.0)
	if hero.state == Hero.S.DEAD:
		threat = 0.0
	return seen


func aware() -> bool:
	return threat >= 1.0


## A blow from the hero. angle: the way the blade travels, for a hero who faces right. Returns whether it got through.
func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	if not alive():
		return false
	bar = 150
	var side := from if from != 0.0 else (signf(pos.x - hero.pos.x) if pos.x != hero.pos.x else 1.0)
	var at := Vector2(clampf(hero.pos.x + from * 1.5, pos.x - half * 1.5, pos.x + half * 1.5) if from != 0.0 else pos.x, clampf(hero.pos.y - 1.15, pos.y - tall * 0.9, pos.y - 0.35))
	if sure:
		at.x = pos.x
	elif guards(from, big):
		blocked(force, side, Vector2(pos.x + dir * (half + 0.35), at.y))
		return false
	hp -= force
	threat += force
	flash = 3
	shake = 1.0
	var way := Vector2(cos(angle) * side, sin(angle)).angle()
	game.fx.cut(at, way, big or crit, crit)
	game.fx.sparks(at, side, 9 if big or crit else 5, 0.42 if big else 0.34, Fx.HOT if crit else Fx.FOAM)
	if machine:
		game.fx.shards(at, side, 4 if big else 2, chips, 0.10)
	game.fx.drops(at, side, 6 if big else 3, OIL, 0.08, 0.055)
	bump.x += side * kick / heavy
	sway_v += side * (0.085 if big or crit else 0.045) / maxf(heavy, 0.8)
	sprite.squash = Vector2(0.93, 1.05) if not (big or crit) else Vector2(0.88, 1.09)
	if winding_up():
		breach += force
	low_blow = angle > 0.0 and not big
	if hp <= 0.0:
		die(side, at, way)
		return true
	Sfx.play("crit" if crit else ("hit3" if big else "hit%d" % randi_range(1, 2)), -2.0 if big or crit else -4.0, randf_range(0.94, 1.06))
	if breach >= breach_at or sure:                             # whoever is cut through and lives goes down on his knees
		breach = 0.0
		broken()
	elif not armoured():
		if big and grounded and not flies and heavy < 1.4:      # the light ones leave the ground, and can be kept there
			vel.y = -clampf(0.31 / heavy, 0.20, 0.29)
			grounded = false
		elif not grounded and not flies:
			vel.y = minf(vel.y, -0.055)
		flinch()
	return true


func blocked(_force: float, side: float, at: Vector2) -> void:
	game.fx.star(at, 0.62)
	game.fx.sparks(at, -side, 7, 0.36)
	Sfx.play("block", -5.0, randf_range(0.95, 1.08))


func flinch() -> void:
	pass


func broken() -> void:
	pass


func die(side: float, at: Vector2, way: float) -> void:
	hp = 0.0
	bar = 0
	Sfx.play("cutdown" if machine else "die", -2.0)
	Sfx.play("hit3", -4.0)
	if machine:
		dead = true
		sprite.set_flash(Art.CREAM, 0.0)
		over.visible = false
		# a flat or steep cut both look good; one along the body would only shave it
		var a := wrapf(way, -PI * 0.5, PI * 0.5)
		a = clampf(a, -1.05, 1.05)
		game.fx.split(sprite, pos + sprite.position / Art.CELL, Vector2(pos.x, clampf(at.y, pos.y - tall * 0.72, pos.y - tall * 0.42)), a, side)
		game.fx.shards(middle(), side, 9, chips, 0.14)
		game.fx.drops(middle(), side, 14, OIL, 0.13, 0.08)
	else:
		dying = 1
		state = "down"                                   # whatever was on its way, such as an aim, ends here
		st = 0
		dir = -side
		sprite.flip = dir < 0.0
		sprite.play("death", true)
		sprite.rate = 1.0
		bump = Vector2(side * 0.16 / heavy, -0.09)
		grounded = false
	game.fx.ring(middle(), 1.9, Fx.FOAM, 0.9, 13)
	game.mob_died(self)


## Drawing position; while the world stands still the one who was hit trembles.
func place(alpha: float) -> void:
	super(alpha)
	if shake > 0.0 and game.frozen > 0:
		position.x += (3.5 if game.frozen % 2 == 0 else -3.5)


## The life bar is a thin inked rule that only shows while it matters.
func _draw() -> void:
	if bar <= 0 or not alive():
		return
	var a := clampf(bar / 20.0, 0.0, 1.0)
	var wide := 1.35 * Art.CELL
	var at := Vector2(-wide * 0.5, 0.30 * Art.CELL)
	draw_rect(Rect2(at - Vector2(2.5, 2.5), Vector2(wide + 5, 9)), Color(Art.INK, a))
	draw_rect(Rect2(at, Vector2(wide * clampf(hp_shown / hp_max, 0, 1), 4)), Color(Art.CREAM, a))
	draw_rect(Rect2(at, Vector2(wide * clampf(hp / hp_max, 0, 1), 4)), Color(Fx.RED, a))
	if breach > 0.0:
		draw_rect(Rect2(at + Vector2(0, 8), Vector2(wide * clampf(breach / breach_at, 0, 1), 3)), Color(Fx.HOT, a))
