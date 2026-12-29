extends Drink
## Swap Seats. She pulls the trigger in the middle of a roll, and whoever that shot hits stands where she stood, and she where he did. He has not turned and looks
## the wrong way. She looks at his back. If he was about to strike, he has forgotten it.
## Only a new pull counts, never one that is held down, and only the shot that comes of it. Whatever would not end well stays a shot: a line that breaks off in
## front of him says that he keeps his seat.

const WAITS := 40                ## ticks the shot may still take after the roll
const FAR := 9.0                 ## cells between the two
const FALLS := 4.0               ## and so far below each place there has to be a floor: an orb hangs 3.6 over it
const UP := 1.3                  ## one that flies does not sit down on the floor: so far above it, if there is room
const THROWN := 1.6              ## he is that far off the floor at most: she comes to stand on it
const SAFE := 10                 ## ticks in which nothing hits her there. Her next blow or shot ends it
const FLIES := 7                 ## a shot of the SMG is on its way so long
const STOPS := 4                 ## the picture stands still for as long as it takes to see it
const LETS_GO := 12              ## for so long a stick that is still pushed the way she rolled does not turn her away from him: nobody lets go that fast
const HEAVIEST := 4.0            ## nobody who weighs more
const NEVER := ["marshal", "rack", "bailiff", "clerk", "keeper"]      ## those who are a fight of their own

var left := 0                    ## ticks the pull still counts. 0: there is none
var buf := 0                     ## her last pull that has not become a shot yet, as it was after her step
var watch := 0                   ## the shot is out: so many ticks until it has hit or not
var gun: Arm
var them: Array[Mob] = []        ## whom it has hit
var who: Mob                     ## and with whom she will change places in the next tick
var from := 0
var stick := 0.0                 ## where it pointed when they changed places. 0: it has been moved since, or it was let go
var since := 0


func dropped() -> void:
	left = 0
	watch = 0
	who = null
	stick = 0.0
	them.clear()


func over() -> void:
	dropped()


# ------------------------------------------------------------------ the pull, and its shot
func rolled() -> void:
	if hero.pad.shoot:
		left = WAITS


func before() -> void:
	var pulled := hero.pad.shoot or (hero.shoot_buf == Hero.SHOOT_BUFFER and hero.shoot_buf > buf)      # also one while time stood still
	if pulled and hero.state == Hero.S.DODGE:
		left = WAITS
	elif left > 0 and hero.state != Hero.S.DODGE and not _loads():
		left -= 1
	if stick != 0.0:
		since += 1
		if hero.pad.x != stick or since > LETS_GO or hero.jump_buf > 0 or hero.dodge_buf > 0:
			stick = 0.0
		else:
			hero.pad.x = 0.0


## The laser cannon fires when she lets go: until then it is still the same pull.
func _loads() -> bool:
	return hero.state == Hero.S.ATTACK and hero.swing in ["charge", "air_charge"]


func tick() -> void:
	if left > 0 and hero.state == Hero.S.DODGE and hero.shoot_buf > 0:
		hero.shoot_buf = maxi(hero.shoot_buf, 2)            # one that is pulled early waits for the end of the roll, where most guns fire
	buf = hero.shoot_buf


func shoots(by: Arm) -> void:
	if left == 0:
		return
	left = 0
	gun = by
	watch = FLIES if by.on_the_move else 1
	them.clear()


func hit(m: Mob, _power: float, by: Arm) -> void:
	if watch > 0 and by == gun and not m in them:
		them.append(m)


## A shield is no way out of it.
func stopped(m: Mob) -> void:
	if watch > 0 and not m in them:
		them.append(m)


func hurt(_power: float, _from: float) -> void:
	left = 0
	who = null


func world() -> void:
	if who:
		if game.beat > from:                                # the picture of the hit has been seen
			if is_instance_valid(who) and who.alive() and not (_may(who) and _changes(who)):
				_stays(who)
			who = null
		return
	if watch == 0:
		return
	watch -= 1
	if them.is_empty():
		return
	watch = 0
	var near := func(a: Mob, b: Mob) -> bool: return a.middle().distance_squared_to(hero.pos) < b.middle().distance_squared_to(hero.pos)
	them.sort_custom(near)
	if gun.name == "laser":                                  # it goes through all of them, and the last one counts
		them.reverse()
	for m in them:
		if _may(m):
			who = m
			from = game.beat
			break
	if who == null and them[0].alive():
		_stays(them[0])
	them.clear()


# ------------------------------------------------------------------ is there a seat for both?
func _may(m: Mob) -> bool:
	if not m.alive() or m.held > 0 or m.kind in NEVER or m.heavy > HEAVIEST or m.pos.distance_to(hero.pos) > FAR or _hangs(m):
		return false
	if hero.state in [Hero.S.DEAD, Hero.S.HURT, Hero.S.CUT, Hero.S.MANTLE, Hero.S.SLIDE] or hero.under():
		return false
	var level := hero.level
	var heart := hero.pos + Vector2(0, -1.0)                 # as he sees it: for her a low hole and a hidden room are open, and she would be behind them
	if level.room_at(m.pos) != level.room_at(hero.pos) or not m.level.sees(heart, m.middle()) or game.shut_off(heart, m.middle()):
		return false
	return _on_a_lift(m.pos) == false and _on_a_lift(hero.pos) == false and _seat(hero, _floor_of(m)) != Vector2.INF and _seat(m, hero.pos) != Vector2.INF


## Somebody who is fast to something: under a beam, or with his hands in the floor.
func _hangs(m: Mob) -> bool:
	return (m is Widow and ((m as Widow).under_beam() or m.state in ["drop", "leap"])) or (m is Porter and m.state in ["slam", "stuck", "lift", "asleep", "wake", "settles"])


func _on_a_lift(p: Vector2) -> bool:
	return game.lifts.any(func(l: Lift) -> bool: return p.x > l.x0 - 0.5 and p.x < l.x1 + 1.5 and p.y > l.top - 1.5 and p.y < l.foot + 0.1)


## Whom the shot has thrown up a little: the floor under him is his place. She wants to stand there and cut, not to fall.
func _floor_of(m: Mob) -> Vector2:
	if m.grounded or m.flies:
		return m.pos
	var y := m.level.floor_below(m.pos.x, m.pos.y - 0.1)
	return Vector2(m.pos.x, y) if y - m.pos.y < THROWN else m.pos


## Where b would stand if it came there: as near to it as it fits in. INF: it does not fit, or there is no floor.
func _seat(b: Body, at: Vector2) -> Vector2:
	var level := b.level
	if b is Mob and (b as Mob).flies and _fits(b, at + Vector2(0, -UP)):
		return at + Vector2(0, -UP)
	for off: float in [0.0, 0.2, -0.2, 0.4, -0.4, 0.6, -0.6]:
		var x := at.x + off
		var y := level.path(at, x, 0.62) if off != 0.0 else at.y
		if y == INF:
			y = at.y
		if (b is Mob and (b as Mob).strays(x - b.half)) or (b is Mob and (b as Mob).strays(x + b.half)) or not _fits(b, Vector2(x, y)):
			continue
		if level.floor_below(x, y - 0.1) - y <= FALLS:
			return Vector2(x, y)
	return Vector2.INF


func _fits(b: Body, at: Vector2) -> bool:
	var level := b.level
	var low := 0.55 if level.slants.has(floori(at.x)) else 0.1
	for side: float in [-b.half, 0.0, b.half]:
		var h := low
		while h < b.tall:
			if level.inside(at + Vector2(side, -h)):
				return false
			h += 0.4
		if level.inside(at + Vector2(side, -b.tall)):
			return false
	return true


# ------------------------------------------------------------------ and now
func _changes(m: Mob) -> bool:
	var hers := hero.pos
	var his := m.pos
	var floor_there := _floor_of(m)
	var to := _seat(hero, floor_there)
	var back := _seat(m, hers)
	_forgets(m)
	if m.strikes():                                          # nothing brings him off it
		return false
	var stood := hero.grounded
	if hero.state in [Hero.S.DODGE, Hero.S.SLAM]:
		if hero.state == Hero.S.DODGE:
			hero.dodge_wait = Hero.DODGE_WAIT
		hero._go(Hero.S.MOVE)
	_sits(hero, to, m.grounded or floor_there != his)
	_sits(m, back, stood)
	m.threat = maxf(m.threat, 2.0)
	var was := hero.dir
	if m.pos.x != hero.pos.x:
		hero.dir = signf(m.pos.x - hero.pos.x)
		hero.sprite.flip = hero.dir < 0.0
		stick = hero.pad.x if hero.pad.x == -hero.dir else 0.0
		since = 0
	hero.sash.comes(hero.pos, hero.pos + hero._knot(), hero.dir != was)
	for i in m.cloth.size():
		m.cloth[i].comes(m.pos, m.pos + m.sprite.anchor(m.cloth_at[i]), false)
	game.fx.breaks_off(hero)
	game.fx.breaks_off(m)
	game.drinks.guards(SAFE)
	_takes_along(hers, his, m, hero.dir == was)
	_shows(hers, his, m)
	game.drinks.did(id)
	return true


func _sits(b: Body, at: Vector2, stood: bool) -> void:
	b.pos = at
	b.last = at
	b.vel = Vector2.ZERO
	b.bump = Vector2.ZERO
	b.wall = 0
	b.drop_y = Body.NOWHERE
	b.fall_from = at.y
	b.grounded = stood


func _forgets(m: Mob) -> void:
	if m.strikes() or m.winding_up():
		m.flinch()
	if m is Walker:
		if m.strikes():
			(m as Walker).rest()
		(m as Walker).turn = 0


## The star of the shot is still in the air, and it is on him, not on her. The fire of the double-barrel would stay behind and look as if somebody shot at
## her back: it is out, and its smoke comes along. same: she looks the way she did.
func _takes_along(hers: Vector2, his: Vector2, m: Mob, same: bool) -> void:
	if gun and gun.name == "double":
		gun.since = maxi(gun.since, 5)
		gun.flare.hide()
		gun.spot = hero.pos + (gun.spot - hers) * Vector2(1.0 if same else -1.0, 1.0)
	if hero.target == m:                                     # the ring that says he can be cut through is on him too
		game.fx.mark_at = m.cut_here()
	for b in game.fx.bits:
		if b.kind in ["star", "spark", "flash", "glint", "splinter"] and b.t < 6 and absf(b.pos.x - his.x) < m.half + 1.2 and absf(b.pos.y - his.y + 1.2) < 1.8:
			b.pos += m.pos - his


## Two lines go past each other, hers above and his below. Where they end somebody stands.
func _shows(hers: Vector2, his: Vector2, m: Mob) -> void:
	var up := Vector2(0, -1.25)
	var low := Vector2(0, -0.55)
	game.fx.flash_step(hers + up, his + up, false, colour, true)
	game.fx.flash_step(his + low, hers + low, false, colour, true)
	for p: Vector2 in [hero.pos, m.pos]:
		game.fx.ring(p, 0.8, Fx.FOAM, 0.24, 11)
	hero.sprite.squash = Vector2(0.86, 1.14)
	m.sprite.squash = Vector2(0.86, 1.14)
	Sfx.play("swapped", -4.0)
	game.freeze(STOPS)
	game.eases = 14


## He keeps his seat: the line that would have taken her there breaks off in front of him, and nothing nods.
func _stays(m: Mob) -> void:
	var a := hero.pos + Vector2(0, -1.25)
	var way := (m.middle() - a).normalized()
	var b := m.middle() - way * (m.half + 0.45)
	if (b - a).dot(way) > 0.6:
		game.fx.flash_step(a, b, false, colour, true)
	game.fx.prick(b, way.angle(), 0.62)
	game.fx.ring(m.pos, 0.8, colour, 0.24, 9)
	m.jerk = 8
	Sfx.play("block", -9.0, 0.8)
