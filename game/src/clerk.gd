class_name Clerk
extends Walker
## Continuity Clerk: he does not fight. He keeps out of her reach, lifts one hand, writes one short line into the air as if he signed a paper, and
## a wall of light stands there (wall.gd). He cuts the room so that somebody else can strike her: now between her and himself, now behind her back.
## Everything he does is slow, exact and a little contemptuous. Whoever reaches him while he writes has won: any blow, and all of it falls apart.
## The first wall of a run shuts her in with him and the one who fights for him. When nobody does any more he writes where she stands: then she has
## to move, or to stop him. And he lets nobody beat him in one go: the third blow in a row finds his seal, and he is gone to the other end.

const CALL := 48                ## ticks from the hand at his belt to the wall
const SHUTS := 22               ## the drawings of the hand that has shut it,
const BACK := 22                ## and of the hand that goes back to his side
const NEXT := 150               ## from one wall to the next call
const GLINT := 11               ## the glint on his open hand: 37 ticks before it shuts
const UNDONE := 46              ## so long he stands there with an empty hand when his line has been cut
const NEAR := 6.0               ## between these two he likes to stand
const FAR := 9.0
const CROWDED := 3.0            ## nearer than this he steps back
const AWAY := 0.05              ## so many cells a tick
const REACH := 11.0             ## he calls when she is this near
const APART := 5.0              ## between two walls
const OFF := 2.6                ## a wall between them stands at least so far from her, and so far from him
const BEHIND := 3.5             ## and one behind her so far from her
const WIDE := 7.0               ## the first of all rather this far: she must see it come and not land in it
const SHOWN := 30               ## four of the eight panels hang: from here on even the very first line can be cut
const FIRST := 14.0             ## he begins that one from further away, while she is still on her way down to him
const BEARS := 2                ## so many blows in a row he bears. At the next one he takes himself away,
const SLIPS := 24               ## in so many ticks,
const FARTHER := 5.0            ## so far,
const LEAST := 4.5              ## and if there is less room than this behind him he goes past her
const FORGETS := 70             ## a blow after so many ticks is a new one
const ALOOF := 0.6              ## what a small shot counts on him while he stands there with his seal,
const SEALED := 0.3             ## and while he goes behind it
const AIR := 6                  ## so many free cells over the floor: the way over it is always open
const RING := Color("ffd98a")

var wall_: Barrier              ## the one he is calling
var last_side := 0.0            ## where the last one stood, seen from her: 1 between them, -1 behind her
var look_again := 0
var borne := 0                  ## blows in a row,
var ago := 99                   ## and ticks since the last one
var nowhere := 0                ## ticks he has been looking for a place and found none
var at_once := 0                ## ticks after that in which he writes however near she is
var slip := 0.0                 ## how far he takes himself, and which way


func _init() -> void:
	kind = "clerk"
	half = 0.38
	tall = 2.5
	hp = 320.0
	hp_max = 320.0
	heavy = 1.45                                             # he does not leave the ground, whatever hits him
	machine = false
	breach_at = 60.0
	walk = 0.022
	chase = 0.034
	turn_time = 17
	stride = 0.01996
	warn = CALL - GLINT
	quick = CALL
	chips = Color("a9814f")


func _ready() -> void:
	super()
	over.add_to_group("shines")


func winding_up() -> bool:
	return state == "call"


func danger() -> Array:
	if state == "call" and wall_:
		return [maxi(CALL - st, 0), wall_.box()]
	return super()


## Half of the very first line he writes in a run is there whatever she does: she has to see what it is that she can cut.
func armoured() -> bool:
	return state == "slip" or (state == "call" and st < SHOWN and debut())


## While he goes nothing reaches him from the side he looks to: his hand and his seal are between them.
func guards(from: float, _big: bool) -> bool:
	return state == "slip" and signf(from) == -dir


func soaks(_side: float) -> float:
	return SEALED if state == "slip" else (1.0 if state in ["call", "undone", "stagger", "rise"] else ALOOF)


## He sees her come from high up, or the first one would look at her only when she has landed behind him.
func look(ahead := 15.0, behind := 7.0, up := 4.5, down := 2.5) -> bool:
	return super(maxf(ahead, 18.0), maxf(behind, 16.0), 13.0, down) if debut() else super(ahead, behind, up, down)


## Where a lift goes up and down he does not go, nor into a door, and nobody pushes him there.
func edge_ahead(way := 1.0) -> bool:
	return super(way) or (grounded and (_shaft(pos.x + dir * way * (half + 0.25)) or _leaves(pos.x, dir * way)))


func _ends(way: float, s: float, short: float) -> bool:
	return super(way, s, short) or _leaves(pos.x + way * s, way)


func _leaves(x: float, way: float) -> bool:
	var r := level.rooms[clampi(room, 0, level.rooms.size() - 1)]
	return x < r.at.x + Level.WALL + 2.0 if way < 0.0 else x > r.at.x + r.w - Level.WALL - 2.0


func think() -> void:
	ago += 1
	at_once = maxi(at_once - 1, 0)
	if state != "patrol" and hero.state != Hero.S.DEAD and game.walls.any(func(w: Barrier) -> bool: return w.by == self and w.stands()):
		threat = maxf(threat, 1.5)                             # he knows who stands behind his own wall
	if bump.x != 0.0 and edge_ahead(signf(bump.x) * dir):
		bump.x = 0.0
	super()


func nearly_ready() -> bool:
	return super() and absf(hero.pos.x - pos.x) < _reach()


func _reach() -> float:
	return FIRST if debut() else REACH


func follow() -> void:
	var d := hero.pos.x - pos.x
	var gap := absf(d)
	look_again = maxi(look_again - 1, 0)
	if signf(d) != dir and gap > 0.3:
		if turn == 0:
			turn_round()
	elif turn > 0:
		pass
	elif look_again == 0 and (gap > CROWDED or at_once > 0 or edge_ahead(-1.0) or wall != 0) and ready_to_strike() and begin():
		pass
	elif nowhere > 90 and gap < 7.5 and not edge_ahead(-1.0):   # too close to her for a wall in between: he makes room for one
		want = -walk * 1.6
	elif gap < CROWDED:                                     # he does not run: he takes himself away, and looks at her meanwhile
		want = -AWAY
	elif gap < NEAR - 0.5 and not edge_ahead(-1.0):
		want = -walk * (1.6 if gap < NEAR - 1.5 else 1.0)
	elif gap > FAR:
		want = chase


func begin() -> bool:
	look_again = 9
	if absf(hero.pos.x - pos.x) > _reach():
		return false
	var at := _place()
	nowhere = 0 if at >= 0 or _still_up() else nowhere + look_again
	if at < 0:
		return false
	borne = 0
	pricks = 0.0
	breach = 0.0
	breach_at = 1e9 if debut() else 60.0
	go("call", "call")
	wall_ = Barrier.call_up(game, self, at, floor_at(at), signf(pos.x - at - 0.5) if absf(pos.x - at - 0.5) > 0.1 else -dir, CALL)
	last_side = 0.0 if at == floori(her) else signf(pos.x - her) * signf(at + 0.5 - her)
	Sfx.play("raise", -14.0, 1.3)
	game.takes_turn(self)
	return true


# ------------------------------------------------------------------ where it stands
var her := 0.0                  ## where she is, or where she comes down


## The column for the next wall, or -1: there is no good place now.
func _place() -> int:
	her = _comes_down()
	if absf(level.floor_below(her, hero.pos.y - 0.1) - pos.y) > 1.1:
		return -1
	var to_me := 1.0 if pos.x >= her else -1.0
	var gap := absf(pos.x - her)
	var them: Array = game.mobs.filter(_helps)
	if not them.is_empty() and _still_up():                   # she is shut in with somebody who strikes for him: that is enough until it wears off
		return -1
	var tries: Array = []                                     # [which way from her, how far, what speaks against it]
	if them.is_empty() and gap > 1.6:                         # nobody strikes for him: right where she stands
		tries.append([0.0, 0.0, -1.0 if not debut() else 0.0])
	var at := gap - OFF
	while at >= OFF:                                          # between them, rather near to him: whoever fights for him stays on her side of it
		tries.append([to_me, at, (0.0 if last_side != 1.0 else 1.5) + (0.0 if them.is_empty() else 1.0) + absf(gap - OFF - at) * 0.4])
		at -= 0.5
	for i in 15 if debut() else 5:                           # or behind her. The first one always, if he can, on the way out: it shuts her in
		var off := BEHIND - 0.5 + 0.5 * i
		tries.append([_way_on(-to_me), off, (0.0 if last_side != -1.0 or not them.is_empty() else 1.5) + (absf(off - BEHIND) * 0.5 + 0.1 if not debut() else -0.9 + absf(off - WIDE) * 0.05)])
	var best := 6.0
	var found := -1
	for q: Array in tries:
		var x: float = her + q[0] * q[1]
		if q[2] >= best or game.walls.any(func(w: Barrier) -> bool: return w.stands() and w.t < Barrier.LASTS - CALL + 3 and (w.mid() - her) * q[0] > 0.0):
			continue                                             # never two on the same side of her
		if them.any(func(m: Mob) -> bool: return not m.flies and _parts(m, floori(x) + 0.5)):
			continue                                             # nor does he shut out those who fight for him: then he waits
		if fits(floori(x)):
			best = q[2]
			found = floori(x)
	return found


## The first wall of all shuts the way on, wherever he stands himself. All the others: elsewhere.
func _way_on(elsewhere: float) -> float:
	var r := level.rooms[level.room_at(pos)]
	if not debut() or (r.onward < 0 and not level.grid.is_empty()):
		return elsewhere                                       # beside the road there is no way on
	return -1.0 if r.onward == 0 else 1.0                     # rooms in a row are left on the right


## Does one of his own stand, and will for longer than it takes him to write the next?
func _still_up() -> bool:
	return game.walls.any(func(w: Barrier) -> bool: return w.by == self and w.stands() and w.t < Barrier.LASTS - CALL + 3)


## Where she stands, or where she comes down if she steers no more.
func _comes_down() -> float:
	if hero.grounded:
		return hero.pos.x
	var x := hero.pos.x
	var y := hero.pos.y
	var v := hero.vel.y
	for i in CALL * 2:
		v = (v + GRAVITY) * DRAG
		if y + v > level.floor_below(x, y - 0.05):
			break
		y += v
		x = clampf(x + hero.vel.x, 1.0, level.w - 2.0)
	return x


## Somebody who strikes for him, and is here.
func _helps(m: Mob) -> bool:
	return m != self and m.alive() and not m.meek and absf(m.pos.x - her) < 16.0 and absf(m.pos.y - pos.y) < (9.0 if m.flies else 1.5)


## Would a wall at x stand between this one and her, or shut on him? What counts is where he is when it shuts.
func _parts(m: Mob, x: float) -> bool:
	var then := m.pos.x
	if m is Duelist and m.state in ["aim", "lunge"]:
		then += m.dir * (m as Duelist).long
	var side := signf(her - x)
	return minf((m.pos.x - x) * side, (then - x) * side) < m.half + 0.7


func floor_at(at: int) -> float:
	return float(roundi(level.floor_below(at + 0.5, pos.y - 1.2)))


## Can one stand in this column? Level floor on both sides, air over it, and it never shuts a door, a lift, an edge or a teleporter off.
func fits(at: int) -> bool:
	if at < 3 or at > level.w - 4 or absf(pos.y - roundf(pos.y)) > 0.02:
		return false
	var y := int(floor_at(at))
	if absf(y - pos.y) > 1.1 or game.walls.any(func(w: Barrier) -> bool: return (w.state == "called" or (w.stands() and w.t < Barrier.LASTS - CALL + 3)) and absf(w.col - at) < APART):
		return false
	for x in range(at - 2, at + 3):
		if absi(x - at) == 2 and level.slants.has(x):         # stairs may begin right beside it
			continue
		if not level.solid(x, y) or level.slants.has(x):
			return false
		for k in range(1, AIR + 1 if x == at else Barrier.HIGH + 1):
			if level.solid(x, y - k) or level.one_way(x, y - k):
				return false
	var r := level.rooms[level.room_at(Vector2(at, y))]
	for d: Array in r.doors:                                  # [side, row, the room behind it or -1]
		if (at - r.at.x if d[0] == 0 else r.at.x + r.w - 1 - at) < Level.WALL + 2:
			return false
	if r.data.has("port") and absf(r.at.x + float(r.data.port[0]) - at) < 3.0:
		return false
	for l: Lift in game.lifts:
		if at > l.x0 - 3.0 and at < l.x1 + 3.0 and y > l.top - 0.1 and y < l.foot + Barrier.HIGH:
			return false
	return not game.mobs.any(func(m: Mob) -> bool:            # who gets behind a Bailiff finds room there
		return m is Bailiff and m.alive() and absf(m.pos.y - y) < 1.5 and (at + 0.5 - m.pos.x) * m.dir < 0.0 and absf(at + 0.5 - m.pos.x) < 4.0)


# ------------------------------------------------------------------ the call
func act() -> void:
	match state:
		"slip": _slips()
		"call":
			if st == SHOWN and debut():
				breach = 0.0
				pricks = 0.0
				breach_at = 60.0
			if st == GLINT:
				game.fx.glint(pos + sprite.anchor("palm", Vector2(dir * 0.8, -2.6)), 0.95)
				Sfx.play("warn", -8.0, 0.9)
			if st >= CALL:
				_shut()
		"shut":
			if st >= SHUTS:
				go("back", "back")
		"back":
			if st >= BACK:
				state = "rest"
				st = rest_time
		"undone":
			pace = 0.30
			if st >= UNDONE:
				go("chase", "idle")


func _shut() -> void:
	shows()
	breach_at = 60.0
	cooldown = NEXT
	go("shut", "hold")
	sway_v += dir * 0.05
	wall_.shuts()
	wall_ = null


## The line is cut: the ring in his hand breaks, and everything that hung on it comes down.
func _cut_off() -> void:
	if wall_ == null:
		return
	wall_.falls()
	wall_ = null
	var hand := pos + sprite.anchor("ring", Vector2(dir * 1.0, -2.0))
	game.fx.star(hand, 0.8, true)
	game.fx.sparks(hand, dir, 9, 0.36, Fx.GOLD)
	game.fx.ring(hand, 0.7, RING, 0.9, 12)


## He does not coil before it and does not tremble, and nobody sees him breathe.
func legs() -> void:
	super()
	sprite.breathing = false
	if winding_up():
		sway_to = 0.0


func flinch() -> void:
	if state == "stagger":
		return
	borne = borne + 1 if ago < FORGETS else 1
	ago = 0
	if winding_up():
		shows()                                              # she has seen half of it, and what one does about it
		borne = 0
		_cut_off()
		micro = 6
		cooldown = NEXT
		game.freeze(5)
		game.punch(0.035, middle())
		game.slow(12, 0.35)
		Sfx.play("breach", -8.0, 1.25)
		go("undone", "hurt")
		return
	if borne > BEARS and _takes_off():
		return
	super()


## Enough: his hand between them, and he is five cells away before her next blow is there. Backwards, or past her if there is a wall behind him.
func _takes_off() -> bool:
	var way := -signf(hero.pos.x - pos.x) if hero.pos.x != pos.x else -dir
	var far := clear_run(way, FARTHER, 0.6)
	if far < LEAST:
		var past := absf(hero.pos.x - pos.x)
		var there := clear_run(-way, past + FARTHER, 0.6)
		if there - past > far:
			way = -way
			far = there
	if far < 1.0 or not grounded:
		return false
	slip = way * far
	borne = 0
	bump = Vector2.ZERO
	turn = 0
	go("slip", "hold")
	Sfx.play("seal", -13.0, 1.5)
	game.fx.wind(pos + Vector2(0, -0.2), way, 6, 1.8, 2.4)
	game.fx.kick_up(pos, -way, 0.8)
	return true


## He glides: fast at first, and he comes to rest without a step. Then he writes, at once.
func _slips() -> void:
	var u := float(st) / SLIPS
	var was := 1.0 - pow(1.0 - float(st - 1) / SLIPS, 2.2)
	want = 0.0
	speed = 0.0
	vel.x = 0.0
	step_x(slip * (1.0 - pow(1.0 - u, 2.2) - was))
	if st % 4 == 1 and st < 18:
		game.fx.ghost(sprite, pos, Fx.GOLD if st % 8 == 1 else Fx.PALE, 9)
	var side := signf(hero.pos.x - pos.x)
	if side != 0.0 and absf(hero.pos.x - pos.x) > 0.6:       # his face to her, wherever he is
		dir = side
	if st >= SLIPS:
		cooldown = 0
		global_cd = 0
		look_again = 0
		at_once = 40
		go("chase", "idle")


func broken() -> void:
	_cut_off()
	super()
	cooldown = NEXT


func die(side: float, at: Vector2, way: float) -> void:
	for w: Barrier in game.walls:
		if w.by == self:
			w.falls()
	wall_ = null
	super(side, at, way)


## The ring of light between his thumb and his finger. It is there as soon as the hand is open, and he writes with it.
func _draw_over() -> void:
	if state != "call" or st < 10:
		return
	var at := sprite.anchor("ring", Vector2(1.2 * dir, -2.0))
	if at.length() > 6.0:
		return
	at = at.rotated(sprite.rotation) * Art.CELL
	var r := (0.09 + 0.09 * clampf((st - 10) / 12.0, 0.0, 1.0)) * Art.CELL
	over.draw_arc(at, r, 0.0, TAU, 28, Fx.INK, 5.6, true)
	over.draw_arc(at, r, 0.0, TAU, 28, RING, 3.2, true)
	over.draw_arc(at, r, st * 0.5, st * 0.5 + 1.4, 10, Fx.FOAM, 3.2, true)
