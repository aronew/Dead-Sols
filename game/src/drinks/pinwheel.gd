extends Drink
## Pinwheel. Her second jump is also a cut, all around her: she goes round twice, the first time so fast that one only sees a ring.
## It is as strong as the first cut her sword has in the air, and it is her sword that does it, also when she holds a gun: then the sword is in her hand for
## as long as she turns.

const Whirl := preload("res://src/drinks/whirl.gd")
const WAITS := 4                 ## ticks from the jump to the blow,
const GOES_ON := 4               ## and for so many it cuts whoever comes into it: as long as it is a whole ring
const CENTRE := Vector2(0, -1.05) ## of the ring, seen from her feet: her hips, round which she turns,
const FAR := Vector2(2.3, 2.4)   ## and how far it reaches to the side and up: 1.35 cells under her feet
## Which drawing of the somersault she is in at every tick. There are ten to a turn, and after the second one she comes out of it.
const TURNS := [1.5, 4.0, 6.3, 8.4, 10.2, 11.8, 13.2, 14.4, 15.5, 16.4, 17.2, 17.9, 18.5, 19.0, 19.5, 19.9, 20.0]
const WAYS := [164.0, 206.0, 266.0, 320.0, 369.0, 410.0, 445.0, 473.0, 498.0, 512.0, 524.0]      ## and where the blade points in each of them, in degrees
const DRAWN := 2                 ## ticks each of them is held in the clip
## How the ring looks and sounds with each sword: how thick, how many blades, how long the fins of a saw are, how high.
const LOOKS := {"katana": [0.62, 1, 0.0, 1.0], "giant": [0.92, 1, 0.0, 0.74], "twin": [0.36, 2, 0.0, 1.22], "long": [0.34, 1, 0.0, 1.08], "whip": [0.42, 1, 0.0, 1.14],
	"motor": [0.52, 1, 0.17, 0.86]}

var t := -1                      ## ticks since the jump. -1: she does not turn
var had: Array[Dictionary] = []  ## for every blow of it: who has had it
var spots := PackedVector2Array()        ## where the middle of the ring has been for as long as one sees it: whoever it has gone over is in it
var ring: Node2D
var put_by: Arm = null           ## the gun she had in her hand before


func jumped(second: bool) -> void:
	_stops()
	if not second or hero.lent == hero.sword:
		return
	t = 0
	had.clear()
	spots.clear()
	for b in _blows():
		had.append({})
	if hero.arm.is_gun and not _busy(hero.arm):
		put_by = hero.arm
		hero.draw_arm(hero.sword)
	var look: Array = LOOKS[hero.sword.name]
	var light := Edge.trail(hero.sword)
	if is_instance_valid(ring):                                    # one more jump in the middle of it: or the old ring stays in the picture for ever
		ring.queue_free()
	ring = Whirl.new()
	ring.hero = hero
	ring.dir = hero.dir
	ring.centre = CENTRE
	ring.far = FAR
	ring.thick = look[0]
	ring.blades = look[1]
	ring.teeth = look[2]
	ring.fill = light.get("fill", Fx.FOAM)
	ring.tone = colour
	ring.rim = light.get("rim", Color.TRANSPARENT)
	game.fx.add_child(ring)
	Sfx.play("whirl", -5.0, look[3])


## Its blows are those of the first cut in the air: two of them with the twin blades, one shortly after the other.
func _blows() -> Array:
	return hero.sword.blows(hero.sword.swings[hero.sword.air[0]])


## She is just firing it, or loading it: that goes on.
func _busy(gun: Arm) -> bool:
	return hero.pad.shoot_held or hero.shoot_buf > 0 or (gun.get("loading") != null and gun.get("loading") >= 0) or (gun.get("firing") != null and gun.get("firing") > 0)


func tick() -> void:
	if t < 0:
		return
	if hero.state in [Hero.S.DODGE, Hero.S.MANTLE, Hero.S.HURT, Hero.S.CUT] or (hero.grounded and t > 0):
		_stops()
		return
	var turns := hero.state == Hero.S.MOVE and hero.sprite.clip.name == "flip"
	var at: float = TURNS[t]
	if turns:
		hero.sprite.seek(mini(int(at), 20) % 10 * DRAWN if at < 20.0 else 10 * DRAWN)
	if is_instance_valid(ring):
		ring.goes(_way(at))
	if t > 0:
		spots.append(hero.pos + CENTRE)
	_cuts()
	t += 1
	if t >= TURNS.size():
		_stops()


func _way(at: float) -> float:
	var k := fmod(at, 10.0)
	return deg_to_rad(lerpf(WAYS[int(k)], WAYS[int(k) + 1], k - int(k)) + 360.0 * floorf(at / 10.0))


func _cuts() -> void:
	var blows := _blows()
	var area := Rect2(hero.pos + CENTRE - FAR, FAR * 2.0)
	var all := area
	for c in spots:
		all = all.merge(Rect2(c - FAR, FAR * 2.0))
	if t >= WAITS - 2 and t < WAITS + GOES_ON:
		game.swat(area, hero.dir)
	for i in blows.size():
		var b: Dictionary = blows[i]
		var from: int = WAITS + b.hit - blows[0].hit
		if t < from or t >= from + GOES_ON:
			continue
		var a: Dictionary = blows[0]
		var n := 0
		for side in [true, false]:                                    # those beside her it cuts from above, those under her feet or over her head along the floor
			var others := had[i].duplicate()
			for m: Mob in game.mobs:
				if beside(m) != side or not meets(m):
					others[m] = true
			n += game.drinks.strike(all, b.get("power", a.power), 0.0, a.kick, others, 72.0 if side else 8.0, a.get("big", false), hero.sword)
			for m in others:
				if typeof(m) == TYPE_OBJECT and not is_instance_valid(m):       # a door has taken him away in the meantime
					continue
				if not m is Mob or (beside(m) == side and meets(m)):
					had[i][m] = true
		if n > 0:
			game.drinks.did(id)
			game.freeze(b.get("stop", a.stop) + 1)
			game.punch(0.055 if a.get("big", false) else 0.04, hero.pos + CENTRE)


## Is he rather beside her than over or under her?
func beside(m: Mob) -> bool:
	var d := (m.middle() - hero.pos - CENTRE).abs()
	return d.x > d.y * 0.8


## Does the ring reach him, or has it, on its way up here? It is round: a corner of the box round it is outside.
func meets(m: Mob) -> bool:
	var b := m.box()
	for c in spots:
		if ((c.clamp(b.position, b.end) - c) / FAR).length() <= 1.0:
			return true
	return false


func hurt(_power: float, _from: float) -> void:
	_stops()


func dropped() -> void:
	_stops()
	if is_instance_valid(ring):
		ring.queue_free()


## She turns no longer: what is still in the air of it runs out, and the gun is in her hand again.
func _stops() -> void:
	t = -1
	if put_by and hero.arm == hero.sword and put_by == hero.gun and hero.state == Hero.S.MOVE and hero.attack_buf == 0:
		hero.draw_arm(put_by)
	put_by = null


func world() -> void:
	if t < 0 and is_instance_valid(ring):
		ring.goes(INF)
