extends Node
## Checks the hidden rooms ("secret" in the room file) with the white bird that leads to them (src/secret.gd, src/white_bird.gd): what it does when she
## comes, from both sides; walking in and out; the wall before it; the case and the drink; who else gets in; a new run; and that other rooms have none.
##   godot --headless --path game --fixed-fps 60 res://tests/secret.tscn -- --rooms=palmhouse,palmhouse~,yard --only=none

class Hands extends Bot:
	var x := 0.0
	var jump := false
	var take := false
	var shoot := false

	func fill(pad: Pad) -> void:
		pad.clear()
		pad.x = x
		pad.jump = jump
		pad.jump_held = jump or pad.jump_held
		jump = false
		pad.take = take
		pad.take_held = take
		take = false
		pad.shoot = shoot
		pad.shoot_held = shoot
		shoot = false


var fails := 0
var game: Node
var hero: Hero
var hands := Hands.new()


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func step(n := 1) -> void:
	for i in n:
		game._physics_process(0.0)


## Until this is so, at most this many ticks. How many it took, or -1.
func until(yes: Callable, n := 400) -> int:
	for i in n:
		if yes.call():
			return i
		step()
	return n if yes.call() else -1


## She stands on the floor of this room, in its own columns and rows.
func put(r: Room, x: float, row: float) -> void:
	hands.x = 0.0
	hero.stand_at(_spot(r, x, row))
	game.ground_y = hero.pos.y
	game.here = r.index
	game.falling = 0.0
	game.slope = 0.0
	game.lead = 0.0
	game.cam = game._cam_goal()
	game.cam_last = game.cam
	step(2)


func _ready() -> void:
	game = load("res://main.tscn").instantiate()
	add_child(game)
	game.set_physics_process(false)
	hero = game.hero
	game.bot = hands
	step(3)
	var with := (game.level.rooms as Array[Room]).filter(func(r: Room) -> bool: return r.data.has("secret"))
	truth("%d of %d rooms hide another one" % [with.size(), game.level.rooms.size()], game.secrets.size() == with.size())
	if with.is_empty():
		truth("where nothing is hidden there is no bird, no closed cell but in the low holes, and no case but those of the district, unless a den lies behind a low hole", not game.world.get_children().any(func(n: Node) -> bool: return n is Secret) and (not game.dens.is_empty() or (game.cases == game.road and game.level.shut.size() == _low_cells() and not game.world.get_children().any(func(n: Node) -> bool: return n is Cases and n != game.road))))
	else:
		_nowhere_else(with)
		for r: Room in with:
			var q: Secret = game.secrets.filter(func(s: Secret) -> bool: return s.room == r)[0]
			_bird(r, q)
			_inside(r, q)
			_others(r, q)
		_again()
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)


## Nobody but her gets through a low hole, whether something lies behind it or not.
func _low_cells() -> int:
	return game.level.holes.reduce(func(n: int, q: Dictionary) -> int: return n + int(q.x1 - q.x0), 0)


func _nowhere_else(with: Array) -> void:
	var cells := _low_cells()
	for r: Room in with:
		var b: Array = r.data.secret.box
		cells += int((b[1] - b[0]) * (b[3] - b[2]))
	for d: Den in game.dens:                                        # nor does anybody else get into what lies behind a low hole
		cells += (ceili(d.box.end.x) - floori(d.box.position.x)) * (ceili(d.box.end.y) - floori(d.box.position.y))
	truth("only the inside of these is closed to everybody else (%d cells), with the holes to them, and there is one case in each" % cells, game.level.shut.size() == cells and game.hers.shut.is_empty() and game.bare.shut.is_empty() and (game.cases == game.road or game.cases.finds.size() == with.size() + game.dens.size()))


# ------------------------------------------------------------------ the bird
## She comes, it flies in. She waits somewhere else, it comes out and calls. She comes back, it slips in.
func _bird(r: Room, q: Secret) -> void:
	var b := q.bird
	var n := r.name
	var s := -1.0 if r.name.ends_with("~") else 1.0                    # to the right in the room as it is drawn
	var at: Array = r.data.secret.perch
	var x0 := _column(r, b.perch.x)
	var mouth := q.mouth
	var up_there := b.pos.distance_to(b.perch) > 1.0
	var first := b.pos
	truth("%s: it sits there from the beginning, on a floor, with %d of the others" % [n, game.birds.birds.filter(func(o: Birds.Bird) -> bool: return o.pos.distance_to(b.pos) < 3.0).size()],
			b.mood == "sit" and absf(game.bare.floor_below(b.pos.x, b.pos.y - 0.3) - b.pos.y) < 0.05 and game.birds.birds.any(func(o: Birds.Bird) -> bool: return o.pos.distance_to(b.pos) < 3.0))
	if up_there:
		put(r, r.w - 5.0, 10.0)
	else:
		put(r, x0 - 24.0, _floor(r, x0 - 24.0, at[1]))
	step(300)
	truth("%s: as long as she cannot see it, it stays" % n, b.mood in ["sit", "call"] and b.pos == first and q.called == 0)
	# she runs towards it
	if up_there:
		put(r, _column(r, first.x) + 9.5, _row(r, first.y) + 1.0)
		hands.x = -s
	else:
		put(r, x0 - 8.8, _row(r, b.perch.y) + 2.0)
		hands.x = s
	var began := until(func() -> bool: return b.mood == "fly", 150)
	truth("%s: she runs in, the flock bursts, and %d ticks later it is up as well" % [n, began], began >= 0 and game.birds.birds.any(func(o: Birds.Bird) -> bool: return o.mood == "fly" and o.pos.distance_to(b.pos) < 5.0))
	var ticks := 0
	var lost := 0
	var highest := 0.0
	var most := 0
	while b.mood == "fly" and b.goes in ["in", "down"] and ticks < 300:
		step()
		ticks += 1
		highest = maxf(highest, first.y - b.pos.y)
		most = maxi(most, q.leaves.size())
		if not up_there and absf(hero.pos.x - b.perch.x) < 2.0:           # she stands there and looks
			hands.x = 0.0
		var seen := Rect2(game.cam, game.view).has_point(b.pos)
		if b.goes == "in" and not seen and (b.pos.x - mouth.x) * q.way < 0.0 or b.goes == "down" and not seen and ticks < 52:          # after that it is under the edge she stands on
			lost += 1
	hands.x = 0.0
	if up_there:
		truth("%s: it rises %.1f over the edge before her and dives down to its perch in %d ticks (out of the picture too soon: %d)" % [n, highest, ticks, lost], highest > 2.0 and ticks < 170 and lost == 0 and b.pos == b.perch and b.mood == "sit")
	else:
		truth("%s: up by %.1f, round, and in at the leaves: %.2f s, all of it in the picture (%d ticks not)" % [n, highest, ticks / 60.0, lost], highest > 3.0 and ticks >= 72 and ticks <= 112 and lost == 0)
		truth("%s: some leaves fall (%d)" % [n, most], most >= 4)
	truth("%s: nothing opens for a bird" % n, q.open == 0 and not q.inside and not q.been)
	# she stays outside
	put(r, x0 - 11.0, _floor(r, x0 - 11.0, at[1]))
	var out := until(func() -> bool: return b.mood in ["sit", "call"] and b.pos == b.perch, 700)
	truth("%s: she does not go in: after %.1f s it is out again and sits on its perch" % [n, out / 60.0], out >= 0)
	var calls := q.called
	var first_call := until(func() -> bool: return b.mood == "call", 400)
	until(func() -> bool: return WhiteBird.notes(b.t) > 0.5, 60)
	truth("%s: it calls, with its beak open" % n, first_call >= 0 and WhiteBird.notes(b.t) > 0.5)
	step(1100)
	truth("%s: and again every few seconds: %d times in 18 s, always from its perch" % [n, q.called - calls], q.called - calls >= 3 and q.called - calls <= 7 and b.pos == b.perch)
	# she comes
	put(r, x0 - 8.0, _floor(r, x0 - 8.0, at[1]))
	step(20)
	var looked := false
	hero.stand_at(_spot(r, x0 - 3.7, at[1]))
	game.ground_y = hero.pos.y
	for i in 12:
		step()
	looked = b.mood == "stare" and b.eyes == signf(hero.pos.x - b.pos.x)
	truth("%s: she is close: it looks at her" % n, looked)
	hands.x = s
	step(6)
	hands.x = 0.0
	var slips := until(func() -> bool: return b.mood == "fly" and b.goes == "in", 60)
	var gone := until(func() -> bool: return b.mood == "home", 200)
	truth("%s: and slips back in, to its place inside (%d and %d ticks)" % [n, slips, gone], slips >= 0 and gone >= 0 and b.pos == b.nest and q.box.has_point(b.nest))


# ------------------------------------------------------------------ the inside
func _inside(r: Room, q: Secret) -> void:
	var n := r.name
	var s := q.way
	var col := _column(r, q.mouth.x)
	var row := _row(r, q.box.end.y)
	var place := q.place()
	put(r, col - 4.5, row)
	truth("%s: closed" % n, q.open == 0 and place.gone == 0.0)
	hero.flasks = 1
	hands.x = s
	var walked := until(func() -> bool: return q.inside, 90)
	truth("%s: plain running takes her in, in %d ticks" % [n, walked], walked >= 0 and walked < 45 and hero.grounded)
	var opened := until(func() -> bool: return q.open == Secret.OPENS, 40)
	truth("%s: what hides it is gone %d ticks later" % [n, opened], opened >= 0 and opened <= 18 and place.gone == 1.0)
	var case := (game.cases.finds as Array[Cases.Find]).filter(func(f: Cases.Find) -> bool: return f.room == r)[0] as Cases.Find
	var there := until(func() -> bool: return absf(hero.pos.x - q.find.x) < 0.5, 60)
	hands.x = 0.0
	truth("%s: no rain falls in there, and her steps are dry" % n, game.level.sheltered(hero.pos) and not game.level.wet(hero.pos))
	truth("%s: nothing stands in her way to the case" % n, there >= 0 and absf(hero.pos.y - q.box.end.y) < 0.05)
	step(30)
	truth("%s: one of her flasks is full again" % n, hero.flasks == 2 and q.given)
	truth("%s: the case waits until she has had a look round (%d ticks)" % [n, Cases.LOOKS], case.hidden and (case.t < 0 or q.bared - case.t >= Cases.LOOKS))
	until(func() -> bool: return game.cases.at_hand == case, 120)
	var what: String = case.what.name
	var is_gun: bool = case.what.is_gun
	var mine: String = (hero.gun if is_gun else hero.sword).name
	hands.take = true
	step(2)
	var hers: Arm = hero.coming[int(is_gun)] if hero.coming[int(is_gun)] else (hero.gun if is_gun else hero.sword)
	truth("%s: the case is open, and she changes %s for %s" % [n, mine, what], case.t > 0 and hers.name == what and case.what.name == mine)
	step(Cases.SWAP + 40)
	hands.take = true
	step(2)
	hers = hero.coming[int(is_gun)] if hero.coming[int(is_gun)] else (hero.gun if is_gun else hero.sword)
	truth("%s: and back, if she likes her own better" % n, hers.name == mine and case.what.name == what)
	truth("%s: the bird has stayed where it is" % n, q.bird.mood == "home" and q.bird.pos == q.bird.nest)
	hands.x = -s
	var left := until(func() -> bool: return not q.inside, 90)
	var shut := until(func() -> bool: return q.open == 0, 40)
	truth("%s: she runs out again, and it closes behind her, not at once (%d and %d ticks)" % [n, left, shut], left >= 0 and shut >= Secret.STAYS and place.gone == 0.0 and (hero.pos.x - q.mouth.x) * s < 0.0)
	step(3)
	truth("%s: from out there one can neither read nor take what is in the case" % n, game.cases.at_hand == null)
	hands.x = 0.0
	hero.flasks = 1
	put(r, col - 3.0, row)
	hands.x = s
	until(func() -> bool: return q.inside, 90)
	hands.x = 0.0
	step(120)
	truth("%s: the second time there is no drink any more" % n, q.inside and hero.flasks == 1)
	for i in 5:                                                       # she stands right in the way in
		hero.stand_at(Vector2(q.mouth.x + (0.02 if i % 2 else -0.05) * s, q.box.end.y))
		step(4)
	truth("%s: where she stands in the way in it does not open and close all the time" % n, q.inside)
	hero.flasks = 2


## Whoever else is there.
func _others(r: Room, q: Secret) -> void:
	var n := r.name
	var s := q.way
	var row := _row(r, q.box.end.y)
	put(r, _column(r, q.find.x) + 1.0, row)
	step(30)
	hero.hp = hero.hp_max
	var foes: Array[Mob] = []
	for kind: String in ["riot", "drone"]:
		var m: Mob = game.make(kind, _spot(r, _column(r, q.mouth.x) - 3.0, row - (0.0 if kind == "riot" else 2.5)))
		m.room = r.index
		m.dir = s
		foes.append(m)
	var deepest := -INF
	var aware := 0.0
	for i in 500:
		step()
		for m in foes:
			deepest = maxf(deepest, (m.pos.x - q.mouth.x) * s)
			aware = maxf(aware, m.threat)
	truth("%s: she stands inside. Nobody follows her (%.2f before it), nobody sees her, nobody hurts her" % [n, -deepest], deepest < 0.0 and aware < 1.0 and hero.hp == hero.hp_max)
	truth("%s: a look from outside ends at the wall, and so does what they shoot" % n, not game.level.sees(q.mouth - Vector2(2.0 * s, 1.0), q.find - Vector2(0, 1.0)) and game.level.solid(floori(q.mouth.x + 0.5 * s), floori(q.mouth.y)))
	truth("%s: what she shoots, what she throws and what flies off anybody does not" % n, game.hers.reaches(q.find - Vector2(0, 1.0), Vector2(-s, 0), 9.0) > 6.0 and not game.bare.solid(floori(q.mouth.x + 0.5 * s), floori(q.mouth.y)))
	truth("%s: with the wall before it her own shots end just inside the hole, and one does not see where" % n, _swallows(q))
	# she strikes out of the dark
	var m := foes[0]
	m.threat += 1.0
	step(2)
	truth("%s: whoever is struck from in there knows now where she is, and gets in" % n, q.known and not game.level.shut.has(Vector2i(floori(q.find.x), floori(q.find.y - 1.0))))
	put(r, _column(r, q.mouth.x) - 3.5, row)
	until(func() -> bool: return not q.known, 60)
	truth("%s: when she is out again and nobody is left in there, it is closed to them as before" % n, not q.known and game.level.shut.has(Vector2i(floori(q.find.x), floori(q.find.y - 1.0))))
	for o in foes:
		o.queue_free()
		game.mobs.erase(o)
	step(60)
	_left_alone(r, q)


func _swallows(q: Secret) -> bool:
	var was := q.open
	q.open = 0
	var out := q.mouth - Vector2(4.0 * q.way, 1.2)
	var far: float = game.swallowed(out, Vector2(q.way, 0), 12.0)
	var past: float = game.swallowed(out - Vector2(0, 5.0), Vector2(q.way, 0), 12.0)
	q.open = was
	return far > 4.0 and far < 5.0 and past == INF


## Something has frightened the pigeons away, and there is no flock any more that the bird could take off with.
func _left_alone(r: Room, q: Secret) -> void:
	var n := r.name
	var kept: Array[Birds.Bird] = game.birds.birds.duplicate()
	var out := []
	for shy: bool in [true, false]:                                      # she runs in, or she stands a little way off
		q.been = false
		q.called = 0
		q.near = 0
		q.rest = 1 << 20
		q.bird.put(q.bird.perch, -q.way)
		game.birds.birds.clear()
		var x0 := _column(r, q.bird.perch.x)
		put(r, x0 - (10.0 if shy else 8.0), _floor(r, x0 - (10.0 if shy else 8.0), _row(r, q.bird.perch.y)))
		hands.x = q.way if shy else 0.0
		out.append(until(func() -> bool: return q.bird.mood == ("fly" if shy else "call"), 200))
		hands.x = 0.0
		until(func() -> bool: return q.bird.mood in ["home", "sit"], 300)
	truth("%s: without its flock it does not sit there like a statue: it flies when she comes (%d ticks), and calls when she does not (%d)" % [n, out[0], out[1]], out[0] >= 0 and out[0] < 90 and out[1] >= 0 and out[1] <= 130)
	game.birds.birds.assign(kept)
	q.been = true


# ------------------------------------------------------------------ a new run
func _again() -> void:
	var q: Secret = game.secrets[-1]
	put(q.room, _column(q.room, q.find.x), _row(q.room, q.box.end.y))
	step(30)
	truth("she stands inside when the run ends", q.inside and q.open == Secret.OPENS)
	game.start()
	step(3)
	var many: int = game.level.rooms.filter(func(r: Room) -> bool: return r.data.has("secret")).size()          # another map can have another number of them
	truth("a new run: %d hidden rooms, all closed, not found, with their drink" % many, game.secrets.size() == many and game.secrets.all(func(o: Secret) -> bool: return o.open == 0 and not o.been and not o.given and not o.inside and o.place().gone == 0.0))
	truth("the birds sit where they sat first and have called nobody", game.secrets.all(func(o: Secret) -> bool: return o.bird.mood == "sit" and o.called == 0 and (o.bird.pos == o.bird.perch or o.room.data.secret.has("lookout"))))
	for o: Secret in game.secrets:
		_from_below(o.room, o)
	truth("the cases are shut", game.cases.finds.all(func(f: Cases.Find) -> bool: return f.t < 0 and not f.taken) and (game.cases == game.road or game.cases.finds.size() == many + game.dens.size()))
	truth("nothing of the old ones is left", game.world.get_children().filter(func(o: Node) -> bool: return o is Secret and not o.is_queued_for_deletion()).size() == many)


# ------------------------------------------------------------------
## In the turned room she may come to the rock without having passed the bird.
func _from_below(r: Room, q: Secret) -> void:
	var x0 := _column(r, q.bird.perch.x)
	var at: Array = r.data.secret.perch
	if q.bird.pos == q.bird.perch:
		return
	put(r, x0 - 24.0, _floor(r, x0 - 24.0, at[1]))
	step(5)
	truth("%s: if she comes along the ground, the bird sits on the rock already" % r.name, q.bird.pos == q.bird.perch and q.bird.mood == "sit" and q.called == 0)


## A point of the room as it is drawn, also where it stands the other way round.
func _spot(r: Room, x: float, row: float) -> Vector2:
	return r.out(r.w - x if r.name.ends_with("~") else x, row)


func _column(r: Room, x: float) -> float:
	return r.w - (x - r.at.x) if r.name.ends_with("~") else x - r.at.x


func _row(r: Room, y: float) -> float:
	return y - r.at.y


## The floor at this column of the room as it is drawn, near this row.
func _floor(r: Room, x: float, row: float) -> float:
	return _row(r, game.level.floor_below(_spot(r, x, row).x, r.at.y + row - 3.0))
