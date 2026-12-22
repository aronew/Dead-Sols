class_name Mob
extends Body
## What every enemy shares: life, threat, breach, knockback, the health tick under its feet, dying into ink.

var game: Node
var hero: Hero
var sprite := InkSprite.new()
var kind := ""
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
var micro := 0                  ## ticks of hit stun
var flash := 0                 ## ticks left of the flat flash after a blow
var bar := 0                    ## ticks the life bar stays up
var dead := false
var waiting := false            ## waiting for the new hour to reach it
var power := 1.0                ## multiplies the damage of every attack; grows with the hour
var heavy := 1.0                ## divides knockback
var blood := Color("3a1f49")
var shard_col := Art.BONE
var home := Vector2.ZERO


func _ready() -> void:
	add_child(sprite)
	sprite.setup(kind)


func go(s: String, clip := "", restart := true) -> void:
	state = s
	st = 0
	if clip != "":
		sprite.play(clip, restart)


func middle() -> Vector2:
	return pos + Vector2(0, -tall * 0.5)


func winding_up() -> bool:
	return false


func armoured() -> bool:
	return false


func tick() -> void:
	st += 1
	cooldown = maxi(cooldown - 1, 0)
	global_cd = maxi(global_cd - 1, 0)
	bar = maxi(bar - 1, 0)
	if not winding_up():
		breach = maxf(breach - 20.0 / 60.0, 0.0)
	micro = maxi(micro - 1, 0)
	flash = maxi(flash - 1, 0)
	sprite.set_flash(Art.CREAM, 1.0 if flash > 0 else 0.0)      # held through the freeze, then gone. It never fades
	hp_shown = lerpf(hp_shown, hp, 0.10)
	think()
	sprite.flip = dir < 0.0
	sprite.tick()
	queue_redraw()


func think() -> void:
	pass


## Threat rises 3 a second while the hero is in view; at 1.0 the enemy commits. So about a third of a second of notice.
func look(ahead := 15.0, behind := 7.0, up := 4.5, down := 2.5) -> bool:
	var d := hero.pos - pos
	var f := d.x * dir
	var seen: bool = not game.calm and hero.state != Hero.S.DEAD and f < ahead and f > -behind and d.y > -up and d.y < down \
		and room.sees(middle(), hero.pos + Vector2(0, -1.0))
	threat = minf(threat + 3.0 / 60.0, 25.0) if seen else maxf(threat - 16.0 / 60.0 * 0.12, 0.0)
	if hero.state == Hero.S.DEAD:
		threat = 0.0
	return seen


func aware() -> bool:
	return threat >= 1.0


func take(power: float, from: float, kick: float, crit: bool, big: bool) -> void:
	if dead:
		return
	hp -= power
	threat += power
	flash = 3
	bar = 150
	var at := Vector2(clampf(hero.pos.x + from * 1.5, pos.x - half * 1.6, pos.x + half * 1.6) if from != 0.0 else pos.x, clampf(hero.pos.y - 1.15, pos.y - tall, pos.y - 0.3))
	game.fx.star(at, 1.05 if big or crit else 0.72, crit)
	var side := from if from != 0.0 else signf(pos.x - hero.pos.x)
	game.fx.streaks(at, side, 8 if big else 5)
	game.fx.splat(at, side, 13 if big else 8, blood)
	bump.x += side * kick / heavy
	if winding_up():
		breach += power
	if hp <= 0.0:
		die(side)
		return
	Sfx.play("crit" if crit else ("hit3" if big else "hit%d" % randi_range(1, 2)), -2.0 if big or crit else -4.0, randf_range(0.94, 1.06))
	if breach >= 100.0:
		breach = 0.0
		broken()
	elif not armoured():
		flinch()


func flinch() -> void:
	pass


func broken() -> void:
	pass


func die(side: float) -> void:
	dead = true
	game.fx.splat(middle(), side, 26, blood, 0.14)
	game.fx.shards(pos + Vector2(0, -tall * 0.85), side, 7, shard_col, 0.17)
	game.fx.star(middle(), 1.5)
	game.fx.ring(middle(), 2.0, Art.CREAM, 0.9, 14)
	Sfx.play("die", -2.0)
	Sfx.play("hit3", -4.0)
	game.mob_died(self)


## The life bar is a thin inked rule that only shows while it matters.
func _draw() -> void:
	if bar <= 0 or dead:
		return
	var a := clampf(bar / 20.0, 0.0, 1.0)
	var wide := 1.5 * Art.CELL
	var at := Vector2(-wide * 0.5, 0.34 * Art.CELL)
	draw_rect(Rect2(at - Vector2(3, 3), Vector2(wide + 6, 13)), Color(Art.INK, a))
	draw_rect(Rect2(at, Vector2(wide * clampf(hp_shown / hp_max, 0, 1), 7)), Color(Art.CREAM, a))
	draw_rect(Rect2(at, Vector2(wide * clampf(hp / hp_max, 0, 1), 7)), Color(Color("d8506a"), a))
	if breach > 0.0:
		draw_rect(Rect2(at + Vector2(0, 11), Vector2(wide * clampf(breach / 100.0, 0, 1), 4)), Color(Art.GOLD, a))
