extends Drink
## Hang Time: she does not fall while she shoots. One float for each time in the air, and only the floor gives it back: the red SMG holds her up for as long as it fires, the
## laser cannon while it fills up, and the second shot of the double-barrel lifts her as well. It ends when the magazine is empty or the beam goes off.
## Where the red SMG points meanwhile stands in arms/smg.gd (DOWN).

const LASTS := 150               ## ticks of one float
const CATCHES := 0.45            ## of her fall, every tick, until she hangs
const KEEPS := 0.689             ## of her way through the air, every tick: that makes half her speed
const LIFTS := 0.225             ## how fast the second shot straight down sends her up: one cell
const STREAMS := 7               ## strokes of air under her,
const ROUND := 13                ## and the ticks one of them takes

var left := LASTS
var spent := false               ## the magazine is empty, or the beam has gone off
var lifted := false
var on := false                  ## the air holds her now
var held := 0                    ## for so many ticks already
var much := 0.0                  ## 0 to 1: how strongly the air streams under her
var air := Node2D.new()


func drunk() -> void:
	air.material = Pen.FLAT
	air.draw.connect(_draw)
	hero.behind.add_child(air)


func over() -> void:
	_lets_go()
	air.queue_free()


func dropped() -> void:
	_lets_go()
	_whole()
	much = 0.0
	air.queue_redraw()


func lands() -> void:
	_whole()


func _whole() -> void:
	left = LASTS
	spent = false
	lifted = false


func _lets_go() -> void:
	on = false
	held = 0
	if hero.gun and hero.gun.name == "smg":
		hero.gun.set("hangs", false)


func shoots(gun: Arm) -> void:
	if gun.name == "laser" and not hero.grounded:
		spent = true


func floats(n: int) -> int:
	return n if spent else maxi(n, LASTS)


func lifts(n: float) -> float:
	if lifted:
		return n
	lifted = true
	much = 1.0
	Sfx.play("jump2", -9.0, 0.8)
	game.fx.fall_lines(hero.pos + Vector2(0, 0.6), 4)
	game.drinks.did(id)
	return maxf(n, LIFTS)


func tick() -> void:
	if hero.grounded:
		_whole()
	var was := on
	on = not hero.grounded and _holds()
	if on:
		held += 1
		if hero.arm.name == "smg" and hero.vel.y > -Body.GRAVITY:  # who falls is caught within a few ticks, and then does not sink at all
			left -= 1
			hero.vel.y = (hero.vel.y * CATCHES if hero.vel.y > 0.04 else 0.0) - Body.GRAVITY
		hero.vel.x *= lerpf(1.0, KEEPS, minf(held / 8.0, 1.0))
		hero.fall_from = minf(hero.fall_from, hero.pos.y)
		hero.sprite.jolt.y += 2.6 * sin(held * 0.21)
		hero.sash.breeze = maxf(hero.sash.breeze, 0.9)
		Sfx.hold("aloft", lerpf(-26.0, -18.0, minf(held / 10.0, 1.0)), 1.0 if hero.arm.name == "smg" else 0.85)
		if hero.arm.name == "smg" and hero.arm.gauge()[0] <= 0.0:
			spent = true
		_blows()
	else:
		held = 0
	if on and not was and hero.vel.y > -0.10:
		game.drinks.did(id)
	if hero.gun and hero.gun.name == "smg":
		hero.gun.set("hangs", on)
	much = move_toward(much, 1.0 if on else 0.0, 0.14 if on else 0.07)
	air.visible = much > 0.0
	if air.visible:
		air.queue_redraw()


## Is it her gun that holds her up?
func _holds() -> bool:
	if left <= 0 or spent:
		return false
	match hero.arm.name:
		"smg": return hero.state == Hero.S.MOVE and hero.arm.call("_pulled") and hero.arm.call("_ready")
		"laser": return hero.state == Hero.S.ATTACK and hero.swing == "air_charge" and int(hero.arm.get("floated")) < LASTS
	return false


## What it does to the ground, if that is near.
func _blows() -> void:
	if held % 11 != 5:
		return
	var low := hero.level.floor_below(hero.pos.x, hero.pos.y)
	if low - hero.pos.y < 5.0:
		var side := 1.0 if held % 22 < 11 else -1.0
		game.fx.kick_up(Vector2(hero.pos.x + side * 0.4, low), side, 0.75 - 0.10 * (low - hero.pos.y))


## The air streams down past her and away under her feet.
func _draw() -> void:
	if much <= 0.0:
		return
	var c := Art.CELL
	for i in STREAMS:
		var u := fposmod(float(game.ticks) / ROUND + i * 0.618, 1.0)
		var side := (float(i) + 0.5) / STREAMS * 2.0 - 1.0
		var top := Vector2(side * 0.42, -0.95 + 0.30 * sin(i * 2.4))
		var line := PackedVector2Array()
		for k in 9:
			var v := lerpf(maxf(u * 1.25 - 0.42, 0.0), minf(u * 1.25, 1.0), k / 8.0)
			line.append((top + Vector2(side * 0.75 * v * v, 1.9 * v)) * c)
		var w := (0.050 + 0.028 * absf(sin(i * 1.7))) * c * much * sin(PI * minf(u + 0.08, 1.0))
		if w > 0.4:
			Pen.stroke(air, line, w, colour if i % 3 != 1 else Fx.FOAM, 0.7)
