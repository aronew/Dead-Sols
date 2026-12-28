class_name Den
extends RefCounted
## A room behind a low hole: "den" in the room file (docs/rooms.md). She comes in on her knees, and while she is still under the edge the wall before it
## goes away in broad strokes. In it stands a case with a weapon. Nobody but her gets, sees or shoots in there. Where its hole is not there, as in some rooms that
## are turned round, neither is the den: then nobody gets in there.

const OPENS := 16                     ## ticks until the wall before it is gone, one step every two ticks
const EARLY := 1.7                    ## it begins to go when she has only so far to slide under the edge: so she comes out into a room that is there
const LATE := 0.5                     ## and it closes behind her when she is so far under it on her way out
const DEEP := Vector2(-9.0, 9.0)      ## how far before and behind her no rain falls while one looks in
const WET := 0.3                      ## how loud the rain is to her in there

var game: Node
var room: Room
var box := Rect2()                    ## the inside, in cells of the level
var mouth := Vector2.ZERO             ## where the hole ends and the room begins,
var way := 1.0                        ## and where that leads: 1 to the right
var find := Vector2.ZERO
var inside := false
var open := 0                         ## how far it is open, in ticks
var hold := 0.0                       ## how far the picture stays with it, 0 to 1
var roof: Array = []                  ## what keeps the rain out of the picture of it, as long as it is open (Scenery.look)


func _init(game_: Node, r: Room) -> void:
	game = game_
	room = r
	var q: Dictionary = r.data.den
	var hole := hole_of(r)
	box = Rect2(r.out(q.box[0], q.box[2]), Vector2(q.box[1] - q.box[0], q.box[3] - q.box[2]))
	find = r.out(q.find[0], q.find[1])
	way = 1.0 if hole[1] <= q.box[0] + 0.01 else -1.0
	mouth = Vector2(box.position.x if way > 0.0 else box.end.x, box.end.y - 0.7)
	for cx in range(floori(box.position.x), ceili(box.end.x)):
		for cy in range(floori(box.position.y), ceili(box.end.y)):
			game.level.shut[Vector2i(cx, cy)] = true
	for what: String in ["dry", "bare"]:                         # no rain falls in there, and nothing splashes
		if what == "dry" or r.data.has(what):
			r.data.get_or_add(what, []).append([q.box[0], q.box[1], q.box[2], q.box[3]])
	roof = [float(q.box[0]) - 0.6, float(q.box[1]) + 0.6, float(q.box[2]), DEEP.x, DEEP.y]


## The hole that leads into the den of this room, [from column, to column, row], or nothing: there is no den, or in this room, the way it stands, no way in.
static func hole_of(r: Room) -> Array:
	if not r.data.has("den"):
		return []
	var b: Array = r.data.den.box
	for q: Array in r.data.get("low", []):
		if absf(q[2] - b[3]) < 0.1 and (absf(q[1] - b[0]) < 0.1 or absf(q[0] - b[1]) < 0.1) and range(int(q[0]), int(q[1])).all(func(x: int) -> bool: return r.cell(r.at.x + x, r.at.y + int(q[2]) - 1) != 1):
			return q
	return []


## The run is over, and the wall stands there again. (The cells it has shut belong to the level, which begins anew with the next run.)
func leave() -> void:
	_uncover(0)


func place() -> Place:
	return game.scenery.stock.get(room.data.place)


func tick() -> void:
	if game.here != room.index and open == 0:
		return
	var now := _within(game.hero)
	if now != inside:
		inside = now
		game.note("%s the den" % ("is in" if now else "is out of"))
		Sfx.play("indoors", -8.0 if now else -14.0, 1.0 if now else 0.84)
	var to := OPENS if inside else 0
	if open != to:
		open += signi(to - open)
		_uncover(open)
	_keeps_out()


## Is she in there? Under the edge that depends on where she is going, so it never opens and closes for somebody who stays there.
func _within(hero: Hero) -> bool:
	var deep := (hero.pos.x - mouth.x) * way
	if hero.pos.y < box.position.y + 0.2 or hero.pos.y > box.end.y + 0.3 or deep > box.size.x + 0.5 or deep < -EARLY:
		return false
	var goes := (hero.pos.x - hero.last.x) * way
	if inside:
		return deep > -LATE or goes > -0.01
	return deep > 0.0 or goes > 0.01


## Drawn on twos.
func _uncover(k: int) -> void:
	var p := place()
	if p:
		p.uncover(float(k - k % 2) / OPENS, Vector2(mouth.x, Scenery.ZERO - mouth.y), way)
	var all: Array = room.data.get_or_add("roofs", [])
	if (k > OPENS / 2) != all.has(roof):
		if all.has(roof):
			all.erase(roof)
		else:
			all.append(roof)


## Where the picture may begin: while she is in there it ends where the room of the place ends, and shows nothing of what lies beside it.
func keeps(x: float) -> float:
	hold = move_toward(hold, 1.0 if inside else 0.0, 0.04)
	if hold == 0.0:
		return x
	var least := float(room.at.x)
	var most: float = room.at.x + room.w - game.view.x
	return lerpf(x, clampf(x, least, maxf(least, most)), smoothstep(0.0, 1.0, hold))


## Birds that flee this way fly behind the wall. Once it is gone they would be seen in there: they turn round before it (as in secret.gd).
func _keeps_out() -> void:
	var all: Array[Birds.Bird] = game.birds.birds
	for i in range(all.size() - 1, -1, -1):
		var b := all[i]
		if b.mood != "fly" or not box.grow(0.6).has_point(b.pos):
			continue
		if open == 0:
			all.remove_at(i)
		else:
			b.pos.x = mouth.x - way * 0.6
			b.dir = -way
			b.vel.x = -way * absf(b.vel.x)
