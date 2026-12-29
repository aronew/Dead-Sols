extends Drink
## Chaser. She cuts somebody, shoots somebody within ROW ticks, and her next cut within ROW ticks after her last shot has hit is the big one of her sword
## (Arm.chaser), without the small ones before it. That is a beat of three, and since the big one is a cut like any other, another shot right after it goes on with the
## next big one. Only with her feet on the floor (or if that sword has a big one in the air as well): in the air it waits until she stands again. And what comes
## out of a roll or a slide stays the lunge it is. As long as the next cut is the big one, a small light stands on the grip of her sword.

const ROW := 40
const CATCHES := 4               ## a cut that has only just begun when the shot arrives becomes the big one all the same. Both hands can be faster than a bullet
const GOES_ON := {"katana": 4, "motor": 4, "twin": 2, "giant": 4}      ## The shot was the first half of raising the sword: these begin so many ticks into the big one
const WHEELS := {"atk3": 15, "air2": 14}      ## the wheel of the twin blades is four cuts, and the next shot waits for the fourth
const WHEEL := 9.0 / 8.0         ## and each of the four is that much heavier
const CLICKS := 12               ## the long katana: back in its scabbard at this tick of the draw, 8 after it has cut. It opens the cut from before and its own
const DRAWN := 5                 ## the drawings follow it: up to this tick as always, and from there on so fast that they are there when it clicks
const LIGHTS := 9                ## ticks the light takes to flash up and settle,
const FADES := 7                 ## and to go out when it has waited too long

var cut := 0                     ## for so many ticks a shot still belongs to the last cut,
var ready := 0                   ## and for so many her next cut is the big one
var big := ""                    ## the swing she is in, if it is that one
var who: Mob                     ## whom she has shot: the leap of the giant sword is meant for him,
var when := -1                   ## and when that was
var since := 0                   ## ticks the light has stood there
var light := Node2D.new()


func drunk() -> void:
	light.material = Pen.FLAT
	light.draw.connect(_draw)
	light.add_to_group("shines")
	light.hide()
	hero.before.add_child(light)


func over() -> void:
	dropped()
	light.queue_free()


func dropped() -> void:
	cut = 0
	ready = 0
	big = ""
	who = null
	light.hide()
	_soon(0)
	_pounces(false)
	_all_round()


## The light it leaves in the air has the blue of its glass, if the smith has not given it one of its own.
func before() -> void:
	if not _loads():
		cut = maxi(cut - 1, 0)
	if _could():
		ready = maxi(ready - 1, 0)
	if hero.arm != hero.sword or hero.state not in [Hero.S.ATTACK, Hero.S.SLAM, Hero.S.SLAM_LAND]:
		big = ""
	if big != "":
		_shines()


## She has pulled the trigger in time, but the gun is not ready yet: the laser cannon fills up, or there is a new load on its way into the others.
func _loads() -> bool:
	var gun := hero.arm
	return gun.is_gun and (hero.swing in ["charge", "air_charge"] and hero.state == Hero.S.ATTACK if gun.name == "laser" else int(gun.get("loading")) >= 0)


## Would her next cut be the big one, if she were ready? In the air most swords have none: then it waits until she stands again.
func _could() -> bool:
	return hero.grounded or hero.sword.chaser_high != ""


func tick() -> void:
	since += 1
	if ready > 0 and _could() and not light.visible:
		since = mini(since, LIGHTS / 3)
	light.visible = ready > 0 and (_could() or since < LIGHTS)
	light.queue_redraw()
	if big != "" and hero.sword.name == "long" and hero.state == Hero.S.ATTACK and hero.st > DRAWN and hero.st <= CLICKS:
		hero.sprite.seek(roundi(remap(hero.st, DRAWN, CLICKS, DRAWN, hero.sword.IN.atk1)))


func hit(m: Mob, _power: float, by: Arm) -> void:
	if not by.is_gun:
		cut = ROW
		return
	if cut == 0 and ready == 0:
		return
	if when != game.beat or absf(m.pos.x - hero.pos.x) < absf(who.pos.x - hero.pos.x):       # of all this shot has hit, the nearest
		who = m
		when = game.beat
	if ready == 0:
		since = 0
		Sfx.play("chaser", -9.0)
	cut = 0
	ready = ROW
	if hero.state == Hero.S.ATTACK and hero.arm == hero.sword and hero.st <= CATCHES and hero.swing in (hero.sword.chain if hero.grounded else hero.sword.air):
		var n := opens(hero.swing, false)
		if n != hero.swing or big != "":
			hero._swing(n)


func opens(n: String, out_of_dodge: bool) -> String:
	big = ""
	var its := hero.sword.chaser if hero.grounded else hero.sword.chaser_high
	if ready == 0 or out_of_dodge or n == "rush" or its == "":          # also the lunge off a wall (Rebound), whichever glass she had first
		return n
	big = its
	_shines()
	return big


func swings(n: String) -> void:
	if n == big:                                           # it is only spent now: another drink may have made something else of this cut
		if ready > 0:
			ready = 0
			if hero.grounded:
				hero.combo = maxi(hero.sword.chain.find(big), 1)   # she is that far in her round now: so she steps after somebody whom the shot has pushed away
			game.drinks.did(id)
		if GOES_ON.has(hero.sword.name):
			hero.st = GOES_ON[hero.sword.name]
			hero.sprite.seek(hero.st)
	elif n != "slam" or big != "atk3":                     # her leap with the giant sword comes down, and is still the same blow
		big = ""
	if n != "slam" or big == "":
		_pounces(big != "")
	_all_round()
	_soon(CLICKS if big == "atk1" else 0)


## Whoever else stands where she comes down with the giant sword has only what a blow from low down does.
func weighs(power: float, m: Mob) -> float:
	if big == "atk3" and hero.sword.name == "twin":
		return power * WHEEL
	if big == "atk3" and hero.state == Hero.S.SLAM_LAND and m != who:
		return power * hero.sword.slam.power[0] / hero.sword.slam.power[1]
	return power


## Her leap with the giant sword is a short one then, and it is meant for him.
func _pounces(yes: bool) -> void:
	if hero.sword and hero.sword.name == "giant":
		hero.sword.set("pounces", yes)
		hero.sword.set("first", who if yes and is_instance_valid(who) else null)


func _all_round() -> void:
	if hero.sword and hero.sword.name == "twin":
		for n: String in WHEELS:
			hero.sword.swings[n].erase("shoot")
			if big == n:
				hero.sword.swings[n].shoot = WHEELS[n]


func _soon(t: int) -> void:
	if hero and hero.sword.name == "long":
		hero.sword.soon = t


func _shines() -> void:
	if game.fx.lit.is_empty():
		game.fx.lit = {fill = Fx.FOAM, tone = colour, rim = Color.TRANSPARENT, wave = 0.0, stays = 1.0}


# ------------------------------------------------------------------ the light that says so
## Where her sword ends behind her hand: over her shoulder, or in her hand.
func _grip() -> Vector2:
	if hero.worn.visible and hero.worn.what == hero.sword.name:
		var s: Dictionary = hero.worn.spec[Worn.HANGS[hero.sword.name][0][0]]
		return hero.worn.lies() * Vector2(-0.8 * s.grip[0] / s.px, 0.0)
	return hero.pos + hero.sprite.anchor("hand", Vector2(0, -1.6))


## A star with four points: large when the shot hits, small and steady while it waits.
func _draw() -> void:
	if ready == 0:
		return
	var u := minf(float(since) / LIGHTS, 1.0)
	var out := minf(float(ready) / FADES, 1.0)
	var k := (lerpf(0.76, 0.30, smoothstep(0.25, 1.0, u)) if u < 1.0 else 0.30 + 0.025 * sin(since * 0.45)) * minf(float(since + 1) / 2.0, 1.0) * out * Art.CELL
	var at := (_grip() - hero.pos) * Art.CELL
	for q: Array in [[1.0, colour, 2.0], [0.55, Fx.FOAM, 0.0]]:
		var pts := PackedVector2Array()
		for i in 8:
			pts.append(at + Vector2.from_angle(TAU * i / 8.0 - PI * 0.5) * k * q[0] * (1.0 if i % 2 == 0 else 0.24))
		Pen.shape(light, pts, at, q[1], q[2])
