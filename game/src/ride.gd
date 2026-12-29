class_name Ride
extends RefCounted
## The ride from one district to the next (rooms/train_01.json): she walks through the moving train. It still gathers speed when the picture opens, and rolls
## on for as long as she likes. Before the last coach it brakes, a lit platform slides in behind the red door, and the door's two halves go apart. In the
## doorway she goes on by herself, out of the train and into the picture, and what comes next is for Main to say (_go_on). Nothing in here waits for her or
## hurries her. Only there while Run.riding.

const BEGINS := 0.34                  ## so fast it goes already when the picture opens, 1 being all of it,
const GATHERS := 200                  ## and so many ticks later it goes as fast as it can
const SLOWS := 112.0                  ## So many ticks it takes to come to a stand,
const SOFT := 0.25                    ## and in this part of them the brakes take hold. They let go all at once, when it stands
const MASTS := Vector2(12.5, 15.0)    ## the masts of the line outside: the first of them, and from one to the next (art/blender/train_city.py). None of them may stand
const CLEAR := 4.6                    ## nearer than this to the middle of the door when the train does
const LEANS := 25.0                   ## how far what hangs leans when it changes its pace
const BREATH := 5                     ## ticks between its halt and the door
const OPENS := 24                     ## and so many the door takes
const AJAR := 0.66                    ## it is open enough for her: when she comes to it, it is open altogether
const SEES := 4.0                     ## Whoever runs turns towards it so many ticks before she is in front of it,
const THROUGH := 16                   ## so many ticks later she is through the wall, still running past as fast as ever: any more, and she would run on the spot
const WALL := Vector2(0.40, 2.8)      ## so far past the middle of the door, the way she runs, and so deep in the picture: with both arms out she has room between its posts there,
const THERE := Vector2(0.12, 0.20)    ## and goes that fast, in cells per tick.
const ROOM := 0.50                    ## Out of a jump she may come down further on, and goes in further on then, so far at most: any more, and she would not get past the post. From there she turns round
const ON := Vector2(0.14, 0.05)       ## Out on the platform she runs on along it, behind the wall
const POSTS := Vector2(2.54, 2.76)    ## which stands so deep in the picture, from its front to its back (art/blender/train_parts.py): its two halves are gone in it when the door is open
const SHUTS := 8                      ## and so long after her first step the picture begins to close
const RAILS := Vector2(15.0, 2.4)     ## so long is a rail, and so far behind the first pair of wheels comes the second: both are heard at every gap
const INSIDE := 0.16                  ## how much one hears in here of the rain outside. What falls on the roof has a sound of its own

var game: Node
var t := 0                            ## ticks she has been in it
var pace := 1.0                       ## how fast it goes, 1 being all of it. Scenery.pace says the same
var rode := 0.0                       ## how far it has come, in cells,
var last := 0.0                       ## and how far a tick before
var from := 0.0                       ## where it began to brake,
var first := 1.0                      ## how fast it was there,
var long := SLOWS                     ## and how many ticks it takes
var brakes := -1                      ## ticks since it began to brake. -1: it does not
var open := 0.0                       ## how far the door is open, 0 to 1
var out := -1                         ## ticks since she has stepped into the doorway. -1: she has not
var way := 1.0
var sees := Vector2(-INF, INF)        ## she is to be seen from this column to that one. What is beyond them the wall hides
var bend := PackedVector2Array()      ## her way through the door, along the train and into the picture
var halves: Array = []                ## the two halves of the door, among the pieces of the room, and where they stand when it is shut


## She is in it, behind the closed picture.
func begin() -> void:
	t = 0
	game.hours.rides = true
	last = rode
	brakes = -1
	open = 0.0
	out = -1
	_hides(-INF, INF)
	_goes(BEGINS)
	Place.lean = 0.0
	game.scenery.halts = INF
	halves.clear()
	for q: Array in game.level.rooms[0].pieces:
		halves.append([q, q[2]])


## She has left it, or a new run begins. Those who live in it are put away, also when she never came.
func over() -> void:
	game.hours.rides = false
	brakes = -1
	out = -1
	_hides(-INF, INF)
	Place.lean = 0.0
	game.scenery.halts = INF
	for who: String in People.NAMES:
		Art.half.erase(who)
		Art.drop(who)


## She is on the platform: the drawings of those who live in the train are read, a little in every tick. So the picture opens in it as soon as anywhere else.
func comes() -> void:
	if not game.run.with_ride:
		return
	for who: String in People.NAMES:
		if not Art.sets.has(who):
			Art.fetch(who)
			return


## Is she on her way through the door?
func leaves() -> bool:
	return out >= 0


func stands() -> bool:
	return brakes >= 0 and pace == 0.0


## How far she is past the middle of the door.
func past() -> float:
	return game.hero.pos.x - _middle(game.level.rooms[0])


# ------------------------------------------------------------------ every tick
func tick() -> void:
	var r: Room = game.level.rooms[0]
	var rides: Dictionary = r.data.rides
	var step := float(rides.speed) / 60.0
	t += 1
	last = rode
	if brakes < 0:
		_goes(lerpf(BEGINS, 1.0, smoothstep(0.0, GATHERS, t)))
		rode += pace * step
		if game.hero.pos.x - r.at.x > float(rides.brakes):
			_brakes(r, step)
	elif not stands():
		brakes += 1
		var u := minf(brakes / long, 1.0)
		_goes(first * _left(u) if u < 1.0 else 0.0)
		rode = lerpf(from, game.scenery.halts, _far(u) / _far(1.0))
		if stands():
			game.kick(Vector2(0.045, 0.0))
			game.rumble(0.25, 0.35, 0.10)
			Sfx.play("halt", -13.0)
	else:
		brakes += 1
		_door(brakes - ceili(long) - BREATH)
	_sounds()
	if out < 0 and open >= AJAR and _in_the_doorway(r):
		_goes_out()


func _goes(how: float) -> void:
	Place.lean = clampf((pace - how) * LEANS, -0.3, 0.3) if t > 1 else 0.0
	pace = how
	game.scenery.pace = how


## It will stand where no mast is in her way.
func _brakes(r: Room, step: float) -> void:
	brakes = 0
	from = rode
	first = pace
	var to := rode + first * step * SLOWS * _far(1.0)
	var off := fposmod(_middle(r) + to - MASTS.x + MASTS.y * 0.5, MASTS.y) - MASTS.y * 0.5      # how far the door is past the nearest mast
	if absf(off) < CLEAR:
		to += (CLEAR - absf(off)) * (signf(off) if off != 0.0 else 1.0)
	game.scenery.halts = to
	long = (to - from) / (first * step * _far(1.0))
	Sfx.play("brakes", -12.0, SLOWS / long)


## The brakes: how much of its speed is left after this part of the time, and how much of the way lies behind it.
static func _left(u: float) -> float:
	var k := 1.0 / (1.0 - SOFT * 0.5)
	return 1.0 - (k * u * u * 0.5 / SOFT if u < SOFT else k * (u - SOFT * 0.5))


static func _far(u: float) -> float:
	var k := 1.0 / (1.0 - SOFT * 0.5)
	return u - (k * u * u * u / (6.0 * SOFT) if u < SOFT else k * (pow(u - SOFT * 0.5, 2.0) * 0.5 + SOFT * SOFT / 24.0))


## Its halves slide into the wall: a small jerk, and then softly to the end.
func _door(k: int) -> void:
	if k < 0 or open >= 1.0:
		return
	if k == 0:
		Sfx.play("door", -11.0)
	open = 0.05 * smoothstep(0.0, 3.0, k) + 0.95 * smoothstep(0.0, 1.0, pow(clampf((k - 3.0) / (OPENS - 3.0), 0.0, 1.0), 0.8))
	var wide: float = game.level.rooms[0].data.rides.slides
	for i in halves.size():
		halves[i][0][2] = halves[i][1] + wide * open * (-1.0 if i == 0 else 1.0)


func _middle(r: Room) -> float:
	var d: Dictionary = r.data.marks.door
	return r.at.x + (float(d.from) + float(d.to)) * 0.5


func _in_the_doorway(r: Room) -> bool:
	var h: Hero = game.hero
	var d: Dictionary = r.data.marks.door
	if not (h.grounded and h.state in [Hero.S.MOVE, Hero.S.DODGE, Hero.S.SLIDE]):
		return false
	for x: float in [h.pos.x, h.pos.x + h.went * SEES]:
		if x > r.at.x + float(d.from) + 0.35 and x < r.at.x + float(d.to) - 0.35:
			return true
	return false


func _goes_out() -> void:
	var h: Hero = game.hero
	var goes := clampf(h.went, -0.16, 0.16)
	out = 0
	game.drinks.dropped()
	way = signf(goes) if absf(goes) > 0.03 else -1.0 if past() > 0.0 else 1.0
	if past() * way > ROOM - 0.1:                           # past it already: she turns round
		way = -way
	const PART := THROUGH / 3.0
	var a := Vector2(h.pos.x, 0.0)
	var b := Vector2(_middle(game.level.rooms[0]) + clampf(past() * way + 0.1, WALL.x, ROOM) * way, WALL.y)
	var on := Vector2(goes, 0.0)
	if goes * way > 0.0:                                    # never back while her legs run on: what she has no room for along the train she goes into the picture
		on.x = minf(absf(goes), (b.x - a.x) * way * 0.5 / PART) * way
		on.y = sqrt(goes * goes - on.x * on.x)
	var into := Vector2(minf(THERE.x, (b.x - a.x - on.x * PART) * way / PART) * way, THERE.y)
	bend = [a, a + on * PART, b - into * PART, b]


## In place of what she does by herself: she turns into the picture and runs through the door, out onto the platform.
func carry() -> void:
	var h: Hero = game.hero
	out += 1
	if out > SHUTS and game.hud.iris == 0.0:                # nobody sees her any more
		return
	game.pad.clear()
	game.pad.x = way
	h.forget_keys()
	h.deep_last = h.deep
	h.tick()
	var to := bend[0].bezier_interpolate(bend[1], bend[2], bend[3], float(out) / THROUGH) if out <= THROUGH else Vector2(h.last.x + ON.x * way, h.deep + ON.y)
	h.pos.x = to.x
	h.deep = to.y
	if out == SHUTS:
		game._go_on()


# ------------------------------------------------------------------ what one hears of it, and what one sees between two ticks
func _sounds() -> void:
	if pace > 0.0:
		Sfx.hold("rolling", -29.0 + 8.0 * pace, 0.80 + 0.20 * pace)
		for i in 2:
			if floorf((last - i * RAILS.y) / RAILS.x) != floorf((rode - i * RAILS.y) / RAILS.x):
				Sfx.play("joint", -19.5 - 3.0 * i, 0.92 + 0.08 * pace)
	if game.hours.rain > 0.01:
		Sfx.hold("roof_rain", -20.0 + linear_to_db(game.hours.rain))


## middle: of the picture. What is further away is smaller and nearer to it.
func show_at(part: float, middle: Vector2) -> void:
	game.scenery.rode = lerpf(last, rode, part)
	if out >= 0:
		var h: Hero = game.hero
		var deep := lerpf(h.deep_last, h.deep, part)
		var k := Scenery.FAR / (Scenery.FAR + deep)
		h.position = h.position * k + middle * Art.CELL * (1.0 - k)
		h.scale = Vector2.ONE * k
		if deep > POSTS.x:
			_hides(_post(-1.0, middle.x), _post(1.0, middle.x))


## Where the opening ends on this side, seen from the middle of the picture: the front of the post or its back, whichever takes more of it away.
func _post(side: float, middle: float) -> float:
	var r: Room = game.level.rooms[0]
	var d: Dictionary = r.data.marks.door
	var x := r.at.x + float(d.to if side > 0.0 else d.from) - middle
	return middle + minf(x * side * Scenery.FAR / (Scenery.FAR + POSTS.x), x * side * Scenery.FAR / (Scenery.FAR + POSTS.y)) * side


## She goes through the opening, not past it: from the front of the wall on it hides whatever of her is beyond these two columns. As long as she is before it nothing
## does: she would be cut off on the floor of the train. Without an end on either side nothing hides her.
func _hides(from_: float, to: float) -> void:
	sees = Vector2(from_, to)
	var on := is_finite(from_) or is_finite(to)
	var a := maxf(from_, game.cam.x - 100.0)
	var her: RID = game.actors.get_canvas_item()
	RenderingServer.canvas_item_set_custom_rect(her, on, Rect2(Vector2(a, -100.0) * Art.CELL, Vector2(minf(to, a + 300.0) - a, 200.0) * Art.CELL) if on else Rect2())
	RenderingServer.canvas_item_set_clip(her, on)


## How far it is from this column to that wall, for whoever is still to be seen in the doorway.
func room_for(x: float) -> float:
	return sees.y - x if way > 0.0 else x - sees.x
