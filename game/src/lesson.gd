class_name Lesson
extends Node3D
## The round signs over the low holes ("signs" in the room file, docs/rooms.md) and the move they show. A sign is lit when that move is hers.
## Where she gets it ("earns") somebody guards the room. When he has fallen it is quiet for a breath, and then the sign comes on like an old tube: it
## flickers, it clicks, and it burns. Nothing stops for that. If she cannot see it, it waits, and only the words come, at the side of the picture where it
## hangs. They stay until she has been under an edge.

const BREATH := 50                    ## so long after he has fallen it stays dark,
const AGAIN := 26                     ## or so long after she has come back to where she can see it
const LEANS := 16                     ## and so long after it the picture begins to lean that way, if the sign is not in it
const TUBE := [[0, 2], [10, 12], [18, 21]]      ## the ticks in which it flickers,
const BURNS := 30                     ## and from then on it burns
const SETTLES := 190                  ## so long after that its light is as calm as that of all others
const STILL := 40                     ## so long after it burns rain and music stay down,
const SOFTER := -12.0                 ## and so much softer his last pieces fall, in decibels,
const SOON := 14                      ## from so long before it comes on
const GETS := 24                      ## the picture may still be on its way to it: so long it waits for that and thinks nothing of it.
const LATE := 30                      ## If she is not there it waits for her: so long after it could have come on she gets the words without it
const SAYS := 14                      ## the words come so soon after it burns,
const READ := 100                     ## and stay at least so long, also if she has slid through before they were there
const HELD := 80                      ## and so long the picture stays with it,
const STAYS := 260                    ## or so long, for somebody who stands still and looks
const ROUND := 0.98                   ## half as wide as the sign
const EDGE := 5.0                     ## so much of the picture she keeps before her and behind her, however far it leans
const HALO := 4.2                     ## how far its light reaches, in cells,
const BEFORE := 1.62                  ## from so far before her: that is where the sign hangs,
const NEARER := 1.11                  ## and so much larger it is drawn, and further from the middle of the picture, than what stands where she does
const EMPTY := 0.9                    ## the picture leans until so much of it is left beside the sign
const SHAKES := 26                    ## when the shutter under it rattles it shakes on its bar, for so many ticks,
const SWINGS := 0.10                  ## and at first so far to each side
const POOL := Vector2(1.5, 2.3)       ## how large it lies on the wet floor under it, from side to side and into the picture,
const POOL_AT := -1.0                 ## and where in it its middle is
const DOORWAY := 3.0                  ## so far outside its room she still counts as there
const BAR := 1.19                     ## so high over its middle the bar begins that it hangs from,
const ROOF := 1.3                     ## and the ceiling: there its light ends
const NAMES := {"slide": "KNEE SLIDE"}
const NEAR := 11.0                    ## in another room the words come when she is so near

class Sign:
	var room: Room
	var move := ""
	var at := Vector2.ZERO            ## its middle, in cells of the level
	var piece: Array                  ## among the pieces of its room
	var flip := ""
	var teaches := false              ## this is where she gets it
	var lit := false
	var wait := -1                    ## ticks until it may come on. -1: he still stands there
	var alone := 0                    ## it could have, and for so many ticks she was not there to see it
	var told := false                 ## the words did not wait for it
	var seen := false                 ## she has had it in the picture: from then on it is on her map
	var t := -1                       ## ticks since it began to. -1: it has burned from the start, or it is dark

static var owes := ""                 ## a move she has got and not used yet, or whose words she has not read: they stay until then
static var used := false              ## she has been through a hole with it,
static var stood := 0                 ## and so long the words were there to be read

var game: Node
var signs: Array[Sign] = []
var said := 0.0                       ## how far the words are there,
var by: Sign = null                   ## and beside which sign
var hold := 0.0                       ## how far the picture leans to it
var low := false                      ## she was under an edge a tick ago
var moment: Sign = null               ## the one that comes on right now, or is about to
var lone := 0.0                       ## and how far the words over a case make room for that
var shook := 0                        ## ticks left of the last rattle,
var shaken: Sign = null               ## and the sign that shakes with it
var at_rest := INF                    ## where she stood when it began to burn. INF: she has walked on since
var halo := _lamp(Vector2(HALO, HALO), ROUND / HALO)
var pool := _lamp(POOL, 0.0)


func _init() -> void:
	((halo.mesh as QuadMesh).material as ShaderMaterial).set_shader_parameter("roof", ROOF / HALO)
	pool.rotation.x = -PI * 0.5
	add_child(halo)
	add_child(pool)


static func _lamp(half: Vector2, core: float) -> MeshInstance3D:
	var one := MeshInstance3D.new()
	var face := QuadMesh.new()
	face.size = half * 2.0
	var look := ShaderMaterial.new()
	look.shader = load("res://src/lamp.gdshader")
	look.set_shader_parameter("core", core)
	face.material = look
	one.mesh = face
	one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return one


## What a room needs for its signs, as pieces: dark ones too, as long as somebody can still turn them on.
static func scenes(r: Room) -> Array:
	var out := []
	for q: Array in r.move_signs():
		for how: String in (["on"] if Moves.has(q[0]) else ["off", "on"]):
			out.append([_art(q[0], how, q[2])])
	return out


static func _art(move: String, how: String, flip: bool) -> String:
	return "%s_%s%s" % [move, how, "_flip" if flip else ""]


# ------------------------------------------------------------------ a new run
func begin() -> void:
	signs.clear()
	by = null
	said = 0.0
	hold = 0.0
	low = false
	moment = null
	lone = 0.0
	shook = 0
	shaken = null
	at_rest = INF


## The rooms before this one are gone, and with them their signs.
func forget(before: int) -> void:
	signs = signs.filter(func(s: Sign) -> bool: return s.room.index >= before)
	if by and by.room.index < before:
		by = null
		said = 0.0
	if shaken and shaken.room.index < before:
		shaken = null


func hangs(r: Room) -> void:
	for q: Array in r.move_signs():
		var s := Sign.new()
		s.room = r
		s.move = q[0]
		s.at = q[1]
		s.flip = "_flip" if q[2] else ""
		s.lit = Moves.has(s.move)
		s.teaches = r.data.get("earns", "") == s.move
		s.piece = [_art(s.move, "on" if s.lit else "off", q[2]), s.at.y - r.at.y, s.at.x - r.at.x, -1, Vector3.ONE]
		r.pieces.append(s.piece)
		signs.append(s)


# ------------------------------------------------------------------ the moment
## Somebody has fallen. If he was the one who guards a move, it is hers from now on, also if she never looks up at the sign.
func fell(m: Mob) -> void:
	var r: Room = game.level.rooms[m.room]
	var move: String = r.data.get("earns", "")
	if move == "" or Moves.has(move) or game.left_in(m.room) > 0:
		return
	Moves.learn(move)
	owes = move
	used = false
	stood = 0
	for s in signs:
		if s.room == r and s.teaches:
			s.wait = BREATH
	game.note("has the %s now" % move)


func tick() -> void:
	game.gore.softer = 0.0
	for s in signs:
		s.seen = s.seen or (s.room.index == game.here and Rect2(game.cam, game.view).encloses(Rect2(s.at, Vector2.ZERO).grow(ROUND * 0.5)))
		if s.lit:
			if s.t >= 0:
				_burns(s)
		elif not Moves.has(s.move):
			continue
		elif s.wait > 0:
			s.wait -= 1
			_still(s.wait < SOON)
		elif not s.teaches:                                        # all the others are on by the time she comes there
			_shows(s, true)
			s.lit = true
		elif not _seen(s):
			s.alone += 1
			s.told = s.told or s.alone > LATE
		elif s.alone > GETS:                                       # she is back: it leaves her a moment to look round
			s.alone = 0
			s.wait = AGAIN
		else:
			s.lit = true
			_burns(s)
	at_rest = at_rest if absf(game.hero.pos.x - at_rest) < 0.5 else INF
	moment = null
	for s in signs:
		if s.teaches and _near(s) and ((s.wait >= 0 and s.wait < BREATH - LEANS and not s.lit) or (s.t >= 0 and s.t < BURNS + HELD)):
			moment = s
	lone = move_toward(lone, 1.0 if moment else 0.0, 1.0 / 14.0)
	_shakes()
	_edge()
	_words()


## One tick of a sign that comes on.
func _burns(s: Sign) -> void:
	s.t += 1
	if s.t > BURNS + SETTLES:
		return
	var on := s.t >= BURNS
	for k in TUBE.size():
		var q: Array = TUBE[k]
		if game.steady:                                            # no flickering for those who asked for less of it
			break
		on = on or (s.t >= q[0] and s.t < q[1])
		if s.t == q[0]:
			Sfx.play("starter", -9.0 + k * 1.5, 1.0 + 0.07 * k)
	_shows(s, on)
	if s.t < BURNS + STILL:
		_still(true)
	if s.t == BURNS:
		Sfx.play("tube", -1.5)
		Sfx.play("starter", -4.0, 1.34)
		game.note("the sign burns")
		at_rest = game.hero.pos.x
	if s.t >= BURNS:
		var k := s.t - BURNS
		var swells := 0.075 * exp(-k / 7.0) * cos(k * 0.55)
		s.piece[4] = Vector3(1.0 + swells, 1.0 + swells, 1.0)      # not into the picture: the rings of its light lie close to the wall behind it
		s.piece[1] = s.at.y - s.room.at.y + BAR * swells           # the bar stays under the ceiling


## Nothing is louder now than this. pieces: what is left of him neither.
func _still(pieces: bool) -> void:
	Sfx.hush(8)
	if pieces:
		game.gore.softer = SOFTER


func _shows(s: Sign, on: bool) -> void:
	s.piece[0] = _art(s.move, "on" if on else "off", s.flip != "")


## Is she there to see it, and is it in the picture?
func _seen(s: Sign) -> bool:
	return _near(s) and game.hero.state != Hero.S.DEAD and Rect2(game.cam, game.view).grow(-0.2).encloses(Rect2(drawn(s), Vector2.ZERO).grow(ROUND * NEARER))


## Its middle, where the picture shows it.
func drawn(s: Sign) -> Vector2:
	var mid: Vector2 = game.cam + game.view * 0.5
	return mid + (s.at - mid) * NEARER


## Is she in its room, or in the doorway?
func _near(s: Sign) -> bool:
	return Rect2(s.room.at, Vector2(s.room.w, s.room.h)).grow_individual(DOORWAY, 0.0, DOORWAY, 0.5).has_point(game.hero.pos)


## How bright the light round a sign is that comes on: it swells up with the note, and becomes calm. 0 for all others.
static func light(s: Sign, t: float) -> float:
	if s.t < 0 or t > BURNS + SETTLES:
		return 0.0
	if t < BURNS:
		return 0.45 if s.piece[0].contains("_on") else 0.0
	var k := t - BURNS
	return (0.45 + 0.55 * smoothstep(0.0, 34.0, k)) * (1.0 - smoothstep(60.0, float(SETTLES), k))


## The picture leans over to it a little, if she stands so far away that it is not in it. She can go wherever she likes.
func leans(goal: Vector2) -> Vector2:
	var one := moment
	for s in signs:
		if s.teaches and at_rest < INF and s.t >= BURNS and s.t < BURNS + STAYS and _near(s):
			one = s
	if one:
		by = one
	hold = move_toward(hold, 1.0 if one else 0.0, 0.022)
	if hold == 0.0 or by == null:
		return goal
	var wide: float = game.view.x
	var reach := ROUND + wide * 0.5 - (wide * 0.5 - EMPTY) / NEARER      # so far from the side of the picture its middle has to stay
	var x: float = clampf(goal.x, by.at.x + reach - wide, by.at.x - reach)
	x = clampf(x, game.hero.pos.x + EDGE - wide, game.hero.pos.x - EDGE)
	return Vector2(lerpf(goal.x, x, smoothstep(0.0, 1.0, hold)), goal.y)


# ------------------------------------------------------------------ her knees, and the words
## She comes up against the shutter, or wants to get under it, and cannot: it rattles, and the sign over it shakes. hole: which one (Level.holes).
func rattles(hole: Dictionary) -> void:
	if shook > SHAKES - 8:
		return
	shook = SHAKES
	if shaken:                                                     # the one that shook before hangs still again
		shaken.piece[2] = shaken.at.x - shaken.room.at.x
	shaken = null
	for s in signs:
		if s.room.index == hole.room and s.at.x > hole.x0 - 2.0 and s.at.x < hole.x1 + 2.0:
			shaken = s
	Sfx.play("slats", -16.0, 1.1)


func _shakes() -> void:
	if shook == 0:
		return
	shook -= 1
	if shaken:
		var k := float(shook) / SHAKES
		shaken.piece[2] = shaken.at.x - shaken.room.at.x + SWINGS * k * k * sin((SHAKES - shook) * 1.15)


## The slats of a shutter rattle softly when she goes under them. The first time she has done it with a move she was given here, it is learned.
func _edge() -> void:
	var now: bool = game.hero.under()
	if now and not low:
		Sfx.play("slats", -13.0)
	if low and not now and owes == "slide" and not used:
		used = true
		game.note("knows how to slide")
	low = now
	if used and (stood >= READ or (game.road and game.road.ports.at_hand)):      # a teleporter has its own words
		owes = ""


func _words() -> void:
	var one: Sign = null
	for s in signs:
		if s.move == owes and ((_near(s) and (s.told or s.t > BURNS + SAYS)) or (s.lit and s.t < 0 and s.room.index == game.here and absf(game.hero.pos.x - s.at.x) < NEAR)):
			one = s
	if one and one != by:
		by = one
		said = 0.0
	said = move_toward(said, 1.0 if one and game.hero.state != Hero.S.DEAD else 0.0, 1.0 / 14.0)
	stood += int(one != null and said == 1.0)


# ------------------------------------------------------------------ its light
func show_at(part: float) -> void:
	var shines: Sign = null
	for s in signs:
		if light(s, s.t) > 0.0:
			shines = s
	if shines:
		var k := light(shines, shines.t + part)
		halo.position = Vector3(shines.at.x, Scenery.ZERO - shines.at.y, BEFORE)
		pool.position = Vector3(shines.at.x, Scenery.ZERO - _floor(shines.at) + 0.02, POOL_AT)
		_shine(k)
	elif warm == 0:
		halo.visible = false
		pool.visible = false
	warm = maxi(warm - 1, 0)


## The floor under it: that of the low hole it hangs over, for the wall in between is only a wall.
func _floor(p: Vector2) -> float:
	for q: Dictionary in game.level.holes:
		if p.x > q.x0 - 2.0 and p.x < q.x1 + 2.0 and q.row > p.y and q.row < p.y + 8.0:
			return q.row
	return game.level.floor_below(p.x, p.y + 1.0)


func _shine(k: float) -> void:
	for q: MeshInstance3D in [halo, pool]:
		q.visible = true
		((q.mesh as QuadMesh).material as ShaderMaterial).set_shader_parameter("strength", k * (0.72 if q == halo else 0.6))


var warm := 0                         ## for so many pictures it is drawn unseen (Main._warm_up)

func warm_up() -> void:
	warm = 20
	halo.position = Vector3(game.hero.pos.x, Scenery.ZERO - game.hero.pos.y, BEFORE)
	pool.position = halo.position
	_shine(0.0)


# ------------------------------------------------------------------ what is kept of it (Keep)
## The words she has not read yet, and which signs she has seen. Whether they are lit the moves say.
func keeps() -> Dictionary:
	return {"owes": owes, "used": used, "stood": stood, "seen": range(signs.size()).filter(func(i: int) -> bool: return signs[i].seen)}


func takes(d: Dictionary) -> void:
	owes = d.owes if Moves.has(d.owes) else ""
	used = d.used
	stood = int(d.stood)
	for i: float in d.seen:
		if i >= 0 and i < signs.size():
			signs[int(i)].seen = true
