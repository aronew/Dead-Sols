class_name Ports
extends Node2D
## The teleporters of a district (docs/district.md): one at the very end of every dead end, past what there is to find, one at every crossing beside
## the door that leads aside, one before the train. So nobody has to walk back through places she has already been to.
## One springs open when she comes near for the first time, and from then on she can get to it from all others. The key opens the map, and she
## chooses. In a dead end the one at the crossing where the way there began is chosen already: the key pressed twice brings her straight back.
## Only if she has been further along the road before is it the same as at a crossing: the nearest way she has not taken, or else as far as she got.
## Each is put together from pieces (art/blender/capsule.py): what stands still, asleep or awake, and the two halves of its shell, which are moved here.

const WAKES := Vector2(9.5, 4.5)      ## so near she has to come, sideways and up or down, before it wakes: in a dead end she sees it from the case,
const ACROSS := 13.0                  ## at a crossing from the other side of the shaft: the picture shows both sides at once
const LATE := 24                      ## in a dead end it waits this long, so that the case before it opens first
const NEAR := 2.6                     ## so close to its middle she can use it: also from right beside its open shell,
const BEHIND := 2.0                   ## and in a dead end as far as the wall behind it,
const STOOD := 36                     ## once she has been there for so many ticks: whoever runs past is not asked anything
const EARLY := 14                     ## so soon after the map has opened the key does not count: pressed twice by mistake it sends her nowhere
const SURE := 32                      ## and so soon a finger does not count at all: that was the second tap on the teleporter, and by chance something is drawn there now
const MOVED := 24.0                   ## so many pixels a mouse has to move before it chooses anything: one that only trembles on the table does not
const LEAVES := 5                     ## ticks the map needs to be gone when she has chosen: only then does anything move
const SNAP := 4                       ## ticks its halves are pressed together before they fly apart
const OPEN := 0.66                    ## how far each of them goes
const CLOSE := 5                      ## ticks in which they slam shut round her
const LIGHT := 7                      ## so long after that the picture closes,
const DARK := 11                      ## and so long after that she is somewhere else
const COMES := 9                      ## there it stays shut for a moment, while the picture opens
const OUT := 9                        ## and so long after it has sprung open she can move again
const MERCY := 40                     ## so long after that nobody hurts her,
const REST := 55                      ## and the picture does not ask at once whether she wants to go again
const NAMES := {"park": "CAR TOWER", "fest": "FESTIVAL TOWER", "tank": "BROKEN HOUSE", "arcade": "ARCADE", "band": "BAND ROOM", "keys": "KEY SHOP", "shrine": "FOX SHRINE", "tramwash": "TRAM WASH"}      ## of the places it stands in, as the map says them
const SLAB := Rect2(-0.65, -2.92, 1.30, 2.70)      ## the light in it, from its middle on the floor
const STEAM := Color("eef3e6")        ## the air that leaves it,
const STEAM_SHADE := Color("a9cbc3")  ## and its second tone

class Port:
	var room: Room
	var at := Vector2.ZERO            ## its middle, on the floor
	var still: Array                  ## the part that stands still, among the pieces of its room,
	var halves: Array                 ## and the left and the right half of its shell
	var home: Port = null             ## of one in a dead end: the one at the crossing where the way there began
	var reach := Vector2(NEAR, NEAR)  ## how far to its left and to its right she can use it
	var wait := 0                     ## ticks until it wakes. 0: she has not come near yet
	var t := -1                       ## ticks since then. -1: it is asleep
	var gap := 0.0                    ## how far its halves have gone apart
	var lit := 0.0                    ## how wide the light between them is while somebody goes, 0 to 1

	func awake() -> bool:
		return t >= SNAP

var game: Node
var all: Array[Port] = []             ## from the left to the right
var at_hand: Port = null              ## the one she stands in
var stood := 0                        ## and for how long. Standing still counts for more
var rest := 0
var mercy := 0
var here: Port = null                 ## where she is going from,
var there: Port = null                ## and where to
var t := -1                           ## ticks since she set out. -1: she is not on her way
var shut_t := -1                      ## and since it began to shut,
var out_t := -1                       ## and since she has been in the other one
var choosing := false                 ## the map is open, and time stands still
var open_t := 0                       ## for so many ticks, or since a key was pressed too early
var clicked := false                  ## what counts as a blow in this tick was a click on the map
var mouse := Vector2.INF              ## where the mouse was when the map opened, or when a key was pressed last. INF: it has not moved since,
var aims := false                     ## and has it moved far enough to choose?
var nod := 0.0                        ## 1: she has pressed the key where there is nowhere to go yet, and the words shake their head
var chosen: Port = null
var stick := Vector2.ZERO             ## where the stick was a moment ago: it only counts when it moves
var quiet := 0                        ## for so many ticks after the map has shut, what was pressed on it does nothing else


# ------------------------------------------------------------------ a new district
func begin() -> void:
	all.clear()
	forget()
	for r: Room in game.level.rooms:
		if not r.data.has("port"):
			continue
		var p := Port.new()
		p.room = r
		p.at = r.out(float(r.data.port[0]), float(r.data.port[1]))
		p.still = _piece(r, "capsule")
		p.halves = [_piece(r, "capsule_left"), _piece(r, "capsule_right")]
		all.append(p)
	for p in all:
		if p.room.role == "find":
			p.home = begins(p.room)
			p.reach["y" if p.at.x > p.room.middle() else "x"] = BEHIND
			for f: Road.Find in game.road.finds:                  # beside a case that stands close by she can use what she is nearer to
				if f.room == p.room:
					var side := "x" if f.at.x < p.at.x else "y"
					p.reach[side] = minf(p.reach[side], absf(f.at.x - p.at.x) * 0.5)
	all.sort_custom(func(a: Port, b: Port) -> bool: return a.at.x < b.at.x or (a.at.x == b.at.x and a.at.y < b.at.y))


func _piece(r: Room, what: String) -> Array:
	var q := [what, float(r.data.port[1]), float(r.data.port[0]), -1, Vector3.ONE]
	r.pieces.append(q)
	return q


## The teleporter of the crossing where the way to this room leaves the road.
func begins(r: Room) -> Port:
	var been := {r.index: true}
	var next: Array[Room] = [r]
	while not next.is_empty():
		var one: Room = next.pop_front()
		if one.crossing:
			for p in all:
				if p.room == one:
					return p
			return null
		for d: Array in one.doors:
			if d[2] >= 0 and not been.has(d[2]):
				been[d[2]] = true
				next.append(game.level.rooms[d[2]])
	return null


## Whatever she was doing with one of them is over.
func forget() -> void:
	at_hand = null
	stood = 0
	rest = 0
	mercy = 0
	quiet = 0
	here = null
	there = null
	t = -1
	choosing = false
	chosen = null
	game.hero.visible = true
	game.hud.rate = 0.0


# ------------------------------------------------------------------ every tick
func tick() -> void:
	var hero: Hero = game.hero
	mercy = maxi(mercy - 1, 0)
	rest = maxi(rest - 1, 0)
	var was := at_hand
	at_hand = null
	for p in all:
		var d := hero.pos - p.at
		if p.t >= 0:
			p.t += 1
			if p != here and p != there and p.t < 90:
				_springs(p, p.t - SNAP)
		elif p.wait > 0:
			p.wait -= 1
			if p.wait == 0:
				p.t = 0
				Sfx.play("unlock", -9.0, 0.8)
		elif absf(d.x) < (ACROSS if p.room.crossing else WAKES.x) and absf(d.y) < WAKES.y and hero.state != Hero.S.DEAD and _comes(p):
			p.wait = LATE if p.home and p.room.low.is_empty() else 1
		if p.awake() and t < 0 and d.x > -p.reach.x and d.x < p.reach.y and absf(d.y) < 0.6 and hero.grounded and hero.state == Hero.S.MOVE:
			at_hand = p
	stood = stood + (4 if absf(hero.vel.x) < 0.09 else 1) if at_hand and at_hand == was else 0


## One behind a low hole sleeps until she is on her way through, and then it springs open before her. Awake any sooner it would take her in there without
## the slide.
func _comes(p: Port) -> bool:
	return p.room.low.all(func(q: Array) -> bool:
		var middle: float = p.room.at.x + (q[0] + q[1]) * 0.5
		return (game.hero.pos.x - middle) * (p.at.x - middle) > 0.0)


## Its halves, k ticks after they were let go.
func _springs(p: Port, k: int) -> void:
	var press := 0.05 * (k + SNAP) / SNAP if k < 0 else 0.0
	for q: Array in p.halves:
		q[4] = Vector3(1.0 + press * 0.5, 1.0 - press, 1.0)
	if k < 0:
		return
	if k == 0:
		p.still[0] = "capsule_on"
		Sfx.play("port_open", -6.0)
		_steam(p)
	p.gap = _swing(k)
	_apart(p)


static func _swing(k: int) -> float:
	return OPEN * (1.0 - exp(-(k + 1) / 4.0) * cos((k + 1) * 0.50))


## front: they stand before her, not behind her.
func _apart(p: Port, front := false) -> void:
	p.halves[0][0] = "capsule_left_front" if front else "capsule_left"
	p.halves[1][0] = "capsule_right_front" if front else "capsule_right"
	p.halves[0][2] = p.still[2] - p.gap
	p.halves[1][2] = p.still[2] + p.gap


## Air that leaves it on both sides and rolls away over the floor. In a dead end there is no room for it between the shell and the wall.
func _steam(p: Port, much := 1.0) -> void:
	for way: float in [-1.0, 1.0]:
		if p.home and way == signf(p.at.x - p.room.middle()):
			continue
		game.fx.cloud(p.at + Vector2(way * 1.20, 0), way, 0.85 * much, 0.25 * much, 15, STEAM, STEAM_SHADE)


## Can she use the one she stands in? Then the picture says what it does, and the key does it. Not once a new run is on its way.
func usable() -> bool:
	return at_hand != null and stood >= STOOD and rest == 0 and t < 0 and game.hero.state == Hero.S.MOVE and game.hero.grounded and game.ending == 0


## Where else she can get to from there.
func others(p: Port) -> Array[Port]:
	return all.filter(func(q: Port) -> bool: return q != p and q.awake())


## The key.
func use() -> void:
	if others(at_hand).is_empty():
		nod = 1.0
		Sfx.play("lamp", -14.0, 0.6)
	else:
		opens_map()


# ------------------------------------------------------------------ the map
func opens_map() -> void:
	choosing = true
	open_t = 0
	clicked = false
	here = at_hand
	stick = _stick(game.pad)                                    # what is held down already does not count
	_rests()
	game.road.plan.arrange(game.hud)
	var list := others(here)
	var fresh := list.filter(func(p: Port) -> bool: return unseen(p))
	if here.home in list and not list.any(func(p: Port) -> bool: return p.home == null and p.room.step > here.home.room.step):
		chosen = here.home                                      # the way back,
	elif fresh:                                                 # or the nearest way she has not taken yet,
		fresh.sort_custom(func(a: Port, b: Port) -> bool: return a.at.distance_squared_to(here.at) < b.at.distance_squared_to(here.at))
		chosen = fresh[0]
	else:                                                       # or as far on as she has been. A dead end comes after its crossing
		var far := func(p: Port) -> float: return p.room.step - (0.5 if p.home else 0.0)
		list.sort_custom(func(a: Port, b: Port) -> bool: return far.call(a) > far.call(b))
		chosen = list[0]
	Sfx.play("lamp", -10.0, 0.8)


## The room at the end of the way that leads aside there, or the one it stands in, if that is a dead end.
func _end(p: Port) -> Room:
	if p.home:
		return p.room
	for q in all:
		if q.home == p:
			return q.room
	return null


## Is there something to find that she has not come to yet?
func unseen(p: Port) -> bool:
	var end := _end(p)
	return end != null and (_kept(end) or game.road.finds.any(func(f: Road.Find) -> bool: return f.room == end and f.t < 0))


## Is there a move to be earned there still?
static func _kept(r: Room) -> bool:
	return r.data.has("earns") and not Moves.has(r.data.earns)


## What the map says about one of them: [where it is, what there is].
func about(p: Port) -> Array:
	var end := _end(p)
	if end == null:
		return ["PLATFORM", "the train to the next district waits here"]
	if here and p == here.home:
		return [_name(p), "back to where this way began"]
	if _kept(end) and game.road.been.has(end.index):
		return [NAMES[end.bare()], "somebody still waits here"] if p.home else [_name(p), "somebody still waits at the end of its side way"]
	var left: int = game.road.finds.filter(func(f: Road.Find) -> bool: return f.room == end and not f.taken).size()
	if p.home:
		return [NAMES.get(end.bare(), "DEAD END"), ["nothing is left to find here", "one weapon is still here", "two weapons are still here"][left]]
	return [_name(p), ["nothing is left to find at the end of its side way", "one weapon is still at the end of its side way", "two weapons are still at the end of its side way"][left] \
		if game.road.been.has(end.index) else "a side way begins here that you have not followed to its end"]


## What the crossing is called at which it stands.
func _name(p: Port) -> String:
	return NAMES[p.room.pieces[0][0].get_slice("_", 0)]


static func _stick(pad: Pad) -> Vector2:
	return Vector2(pad.x, 0.0 if absf(pad.y) < 0.5 else signf(pad.y))


## While the map is open the keys only choose.
func asks(pad: Pad) -> void:
	open_t += 1
	if not game.road.plan.suits(game.hud):                       # somebody turned the phone, or put the gamepad down
		game.road.plan.arrange(game.hud)
	var way := _stick(pad)
	if way.x == 0.0 and Input.get_axis("left", "right") * stick.x > 0.05:       # it has not been let go yet: one push is one step, also for a hand that trembles
		way.x = stick.x
	if way.y == 0.0 and pad.y * stick.y > 0.1:
		way.y = stick.y
	var up := (way.y < 0.0 and stick.y == 0.0) or Input.is_action_just_pressed("up")      # the key for up jumps as well
	if way.x != stick.x and way.x != 0.0:
		_steers(Vector2(way.x, 0))
		_rests()
	elif way.y != stick.y and way.y != 0.0:
		_steers(Vector2(0, way.y))
		_rests()
	stick = way
	if pad.take or (pad.attack and not clicked) or (pad.jump and not up):
		if open_t > EARLY or chosen == here.home:
			goes(chosen)
		open_t = 0
	elif pad.dodge or pad.heal:
		stays()
	clicked = false


## The next one in this direction: rather on the same line of the map than nearer on another. Where there is none it stays where it is.
func _steers(way: Vector2) -> void:
	var best := chosen
	var score := INF
	for p in others(here):
		var d := p.at - chosen.at
		var far := absf(d.x) + 2.5 * absf(d.y) if way.x != 0.0 else absf(d.x) + 2.0 * absf(d.y)
		if d.dot(way) > (1.0 if way.x != 0.0 else 2.0) and far < score:
			score = far
			best = p
	choose(best)


func choose(p: Port) -> void:
	if p != chosen:
		Sfx.play("tick", -13.0, 1.5)
	chosen = p


func stays() -> void:
	choosing = false
	here = null
	quiet = 8
	game.hero.forget_keys()
	Sfx.play("lamp", -14.0, 0.6)


func goes(p: Port) -> void:
	choosing = false
	_goes(here, p)


## The one that is drawn here on the map, for a finger or a mouse. The round picture beside it counts as well, and the train for the one before it. Where she stands
## herself is no choice.
func on_map(at: Vector2) -> Port:
	var aside: SmallMap.Aside = game.road.plan.aside_at(game.hud, at)
	if aside:
		return aside.port if aside.port in others(here) else null
	var best: Port = null
	var near := 74.0
	for p in others(here):
		var d: float = at.distance_to(game.road.plan.spot(game.hud, p.at))
		if p.room.role == "train":
			d = minf(d, at.distance_to(game.road.plan.train_spot(game.hud)))
		if d < near:
			near = d
			best = p
	return null if game.road.plan.is_her(game.hud, at, near) else best


## The mouse chooses again only when it has moved a bit.
func _rests() -> void:
	mouse = Vector2.INF
	aims = false


## A mouse that moves over the open map chooses what it points at.
func pointed(at: Vector2) -> void:
	if mouse == Vector2.INF:
		mouse = at
	aims = aims or (open_t > EARLY and at.distance_to(mouse) > MOVED)
	var p := on_map(at) if aims else null
	if p:
		choose(p)


## A touch or a click while the map is open: on one of them she goes there, beside the map she stays. A finger that comes down again right after the
## map has opened means nothing: it was tapping the teleporter twice.
func tapped(at: Vector2, finger := true) -> void:
	clicked = true
	if open_t <= (SURE if finger else EARLY):
		return
	var p := on_map(at)
	if p:
		choose(p)
		goes(p)
	elif open_t > SURE and not game.road.plan.box(game.hud).grow(100.0).has_point(at):
		stays()


# ------------------------------------------------------------------ on her way
func busy() -> bool:
	return t >= 0


func _goes(from: Port, to: Port) -> void:
	here = from
	there = to
	t = 0
	shut_t = -1
	out_t = -1
	quiet = 8
	game.note("goes from the teleporter in %s to the one in %s" % [from.room.name, to.room.name])


## In place of what she does by herself: she steps into its middle, it slams shut, and the other one opens.
func carry() -> void:
	var hero: Hero = game.hero
	t += 1
	if shut_t < 0:
		var d := here.at.x - hero.pos.x
		if t <= LEAVES:
			hero.carried_by(0.0)
			return
		if absf(d) > 0.14 and t < LEAVES + 24:
			game.pad.clear()
			game.pad.x = signf(d)
			hero.forget_keys()
			hero.tick()
			return
		hero.pos.x = here.at.x
		shut_t = 0
	hero.carried_by(0.0)
	if out_t < 0:
		_goes_out()
	else:
		_comes_out()


func _goes_out() -> void:
	shut_t += 1
	var u := minf(float(shut_t) / CLOSE, 1.0)
	here.gap = OPEN * (1.0 - u * u)
	_apart(here, true)
	if shut_t == CLOSE - 2:                                     # the light takes her before the shell is shut: her blade is longer than the shell is wide
		game.hero.visible = false
		here.lit = 1.0
	elif shut_t == CLOSE:
		game.kick(Vector2(0, 0.10))
		game.punch(0.07, here.at + Vector2(0, -1.5))
		game.rumble(0.4, 0.8, 0.14)
		game.fx.rays(here.at + Vector2(0, -1.6), 1.25)
		_steam(here, 1.3)
		Sfx.play("port_shut", -4.0)
	elif shut_t == CLOSE + LIGHT and game.ending == 0:
		game.hud.rate = 6.0
		game.hud.close_iris()
	elif shut_t == CLOSE + LIGHT + DARK:
		here.lit = 0.0
		here.gap = OPEN
		_apart(here)
		there.lit = 1.0
		there.gap = 0.0
		there.still[0] = "capsule_on"
		_apart(there, true)
		game.hero.stand_at(there.at)
		game.arrive()
		if game.ending == 0:                                    # unless she wants to begin again
			game.hud.rate = 3.4
			game.hud.open_iris()
		out_t = 0


func _comes_out() -> void:
	out_t += 1
	var k := out_t - COMES
	if k < 0:
		return
	if k == 2:                                                  # first the light, then her
		game.hero.visible = true
	elif k == 0:
		game.kick(Vector2(0, -0.06))
		_steam(there, 1.3)
		Sfx.play("port_open", -3.0, 0.9)
	there.t = SNAP + k
	there.gap = _swing(k)
	_apart(there, k < 2)
	there.lit = maxf(1.0 - (k + 1.0) / OUT, 0.0)
	if k == OUT:
		here = null
		there = null
		t = -1
		mercy = MERCY
		rest = REST
		game.hud.rate = 0.0


# ------------------------------------------------------------------ drawn on the sheet of the characters, behind them
func show_at(tint: Color) -> void:
	self_modulate = Color(1.0 / tint.r, 1.0 / tint.g, 1.0 / tint.b)       # it is light itself: the night does not darken it
	queue_redraw()


func _draw() -> void:
	for p: Port in [here, there]:
		if p == null or p.lit <= 0.0:
			continue
		for q: Array in [[1.0, Fx.PALE], [0.72, Fx.FOAM]]:
			var half: float = SLAB.size.x * 0.5 * p.lit * p.lit * q[0]
			var pts := PackedVector2Array()
			for i in 25:                                        # round at its top and at its foot, like the opening
				var a := TAU * i / 24.0
				var round := Vector2(half, 0.62) if sin(a) < 0.0 else Vector2(half, 0.34)
				pts.append((p.at + Vector2(cos(a) * round.x, (SLAB.position.y + 0.62 if sin(a) < 0.0 else SLAB.end.y - 0.34) + sin(a) * round.y)) * Art.CELL)
			draw_colored_polygon(pts, q[1])
			pts.append(pts[0])
			draw_polyline(pts, q[1], 1.6, true)


# ------------------------------------------------------------------ what is kept of it (Keep)
## Those that are awake, from the left to the right.
func keeps() -> Dictionary:
	return {"awake": range(all.size()).filter(func(i: int) -> bool: return all[i].t >= 0)}


func takes(d: Dictionary) -> void:
	for i: float in d.awake:
		if i >= 0 and i < all.size():
			var p := all[int(i)]
			p.t = 100
			p.still[0] = "capsule_on"
			_springs(p, 90)
