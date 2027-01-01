class_name Secret
extends Node2D
## A small room that nobody shows her: "secret" in the room file (docs/rooms.md). A wall and leaves hide it, both only as long as she is not in it.
## The white bird knows the way in. What lies inside is a case with a weapon, and once in a run a flask is filled again.

const OPENS := 16                     ## ticks until the wall in front of it is gone. It goes in steps, one every two ticks
const STAYS := 20                     ## so long it stays gone after she has gone out: one more look at where she has been
const FILLS := 14                     ## so long after she is in, her flask is full

const BURST := 10.5                   ## so close the flock round the bird takes off
const ROUND := 3.0                    ## as far as that flock goes
const NEAR := 6.5                     ## so close the bird sees her come,
const CLOSE := 3.6                    ## and so close it goes in
const LATER := 240                    ## ticks after it went in until it comes out to look for her
const APART := 5.0                    ## it does not come out right in front of her: then it calls out of the leaves
const HEARD := 46.0                   ## so far its call is heard

class Leaf:
	var pos := Vector2.ZERO
	var last := Vector2.ZERO
	var vel := Vector2.ZERO
	var a := 0.0
	var spin := 0.0
	var size := 0.10
	var phase := 0.0
	var t := 0
	var down := false
	var ground := 0.0

var game: Node
var room: Room
var box := Rect2()                    ## the inside, in cells of the level
var mouth := Vector2.ZERO             ## its way in,
var way := 1.0                        ## and where that leads: 1 to the right
var find := Vector2.ZERO
var bird := WhiteBird.new()
var inside := false
var open := 0                         ## how far it is open, in ticks,
var bared := 0                        ## for how many ticks it has been wide open,
var stays := 0                        ## and how long it still stays so
var known := false                    ## she has struck out of it: now the others see in, and come in
var wary := {}                        ## how sure each of them was of her a tick ago
var been := false                     ## she has found it
var filled := -1                      ## ticks until her flask is full. -1: not now
var given := false                    ## it has been, in this run
var struck := -1                      ## the last stroke of its wings that was heard
var flap := 0                         ## ticks until one hears it take off, after the noise of the others
var hold := 0.0                       ## how far the picture stays with it, 0 to 1,
var held := 0.0                       ## and what is not to leave it
var rest := 0                         ## ticks until the bird does what comes next
var called := 0
var near := 0                         ## ticks it has watched her come
var leaves: Array[Leaf] = []
var push := 0.0                       ## how hard something went through the leaves that hang there,
var ago := 0                          ## and how many ticks ago
var rng := RandomNumberGenerator.new()
var between := 1.0


func _init(game_: Node, r: Room) -> void:
	game = game_
	room = r
	material = Pen.FLAT
	rng.seed = 7
	var q: Dictionary = r.data.secret
	box = Rect2(r.out(q.box[0], q.box[2]), Vector2(q.box[1] - q.box[0], q.box[3] - q.box[2]))
	mouth = r.out(q.mouth[0], q.mouth[1])
	find = r.out(q.find[0], q.find[1])
	way = 1.0 if mouth.x < box.get_center().x else -1.0
	_shuts(true)
	for what: String in ["dry", "bare"]:                         # no rain falls in there, and nothing splashes
		if what == "dry" or r.data.has(what):
			r.data.get_or_add(what, []).append([q.box[0], q.box[1], q.box[2], q.box[3]])
	bird.level = game.bare
	bird.perch = r.out(q.perch[0], q.perch[1])
	bird.mouth = mouth
	bird.way = way
	bird.nest = r.out(q.nest[0], q.nest[1]) if q.has("nest") else find + Vector2(1.9 * way, -2.3)
	bird.put(r.out(q.lookout[0], q.lookout[1]) if q.has("turned") and q.has("lookout") else bird.perch, -way)
	for b in game.birds.birds as Array[Birds.Bird]:               # the others leave it a little room
		var off := b.pos - bird.pos
		if absf(off.x) < 0.6 and absf(off.y) < 0.5:
			b.pos.x += (0.6 - absf(off.x)) * (1.0 if off.x > 0.0 else -1.0)
			b.last = b.pos
	add_child(bird)
	game.world.add_child(self)
	game.world.move_child(self, game.birds.get_index() + 1)
	rest = 1 << 20                                              # it waits for her


## Nobody but her gets in, or sees or shoots in.
func _shuts(on: bool) -> void:
	for cx in range(int(box.position.x), int(box.end.x)):
		for cy in range(int(box.position.y), int(box.end.y)):
			if on:
				game.level.shut[Vector2i(cx, cy)] = true
			else:
				game.level.shut.erase(Vector2i(cx, cy))


## The run is over, or this room lies far behind her, and everything is as it was.
func leave() -> void:
	_shuts(false)
	_uncover(0)
	if push != 0.0 and place():
		place().stir(Vector2.ZERO, 0.0, 0)
	queue_free()


func place() -> Place:
	return game.scenery.stock.get(room.data.place)


func tick() -> void:
	var hero: Hero = game.hero
	if game.here != room.index and open == 0 and leaves.is_empty() and bird.mood != "fly":
		return
	_opens(hero)
	_gives_away(hero)
	_gives(hero)
	if hero.state != Hero.S.DEAD or bird.mood == "fly":
		_leads(hero)
	var was := bird.pos
	if flap > 0:
		flap -= 1
		if flap == 0:
			_heard("flap", -6.0, 0.80)
	bird.tick()
	if bird.mood == "fly" and bird.crouch == 0 and int(bird.beat) % 8 == 2 and int(bird.beat) != struck:      # the stroke down is what one hears
		struck = int(bird.beat)
		_heard("wing", -13.0, rng.randf_range(0.94, 1.06))
	if (was.x - mouth.x) * (bird.pos.x - mouth.x) <= 0.0 and was != bird.pos and bird.mood == "fly":      # through the leaves
		var speed := absf(bird.pos.x - was.x)
		_stirs(8 if bird.goes == "in" else 5, signf(bird.pos.x - was.x), speed)
		_heard("dive", -6.0 if bird.goes == "in" else -10.0, 1.0 if bird.goes == "in" else 1.18)
	_fall()
	_sways()
	_keeps_out()


## The pigeons that flee this way fly behind the wall, as birds do behind houses. Once it is gone they would be seen in there: they turn round before it.
func _keeps_out() -> void:
	var all: Array[Birds.Bird] = game.birds.birds
	for i in range(all.size() - 1, -1, -1):
		var b := all[i]
		if b.mood != "fly" or (b.pos.x - mouth.x) * way < 0.0 or not box.grow(0.6).has_point(b.pos):
			continue
		if open == 0:
			all.remove_at(i)
		else:
			b.pos.x = mouth.x
			b.dir = -way
			b.vel.x = -way * absf(b.vel.x)


# ------------------------------------------------------------------ the room
## Is she in there? A little further in than she has to come out, or it would flicker where she stands in the way in.
func _within(hero: Hero) -> bool:
	var deep := (hero.pos.x - mouth.x) * way
	return deep > (-0.30 if inside else 0.10) and deep < box.size.x + 0.5 and hero.pos.y > box.position.y + 0.2 and hero.pos.y < box.end.y + 0.3


func _opens(hero: Hero) -> void:
	var now := _within(hero)
	if now != inside:
		inside = now
		game.note("%s the hidden room" % ("is in" if now else "is out of"))
		if now and open == 0:
			Sfx.play("unveil", -13.0)
		_stirs(3, way if now else -way, 0.06)
		if now and not been:
			been = true
			filled = FILLS
	stays = STAYS if inside or known and not _guests().is_empty() else maxi(stays - 1, 0)
	bared = bared + 1 if open == OPENS else 0
	var to := OPENS if stays > 0 else 0
	if open != to:
		open += signi(to - open)
		_uncover(open)


## Whoever stands in there with her, or without her.
func _guests() -> Array:
	return game.mobs.filter(func(m: Mob) -> bool: return m.alive() and box.grow(m.half).has_point(m.pos + Vector2(0, -0.5)))


## In there nobody finds her as long as she keeps still. But whoever is struck out of the dark knows where that came from: he sees her, and comes in. Once all of
## them are out again it is hidden as before.
func _gives_away(hero: Hero) -> void:
	if inside and not known:
		for m: Mob in game.mobs:
			var was: float = wary.get(m, INF)
			wary[m] = m.threat
			if m.threat > was + 0.6 and m.alive() and m.pos.distance_to(hero.pos) < 18.0:
				known = true
		if known:
			_shuts(false)
			game.note("has given the hidden room away")
	elif not inside:
		wary.clear()
	if not known or inside or absf(hero.pos.x - mouth.x) < 1.2:
		return
	var here := _guests()
	if not here.is_empty() and hero.pos.distance_to(mouth) > 16.0:      # she is gone, and so are they
		for m: Mob in here:
			m.pos.x = mouth.x - way * (m.half + 0.6)
			m.last = m.pos
		here.clear()
	if here.is_empty():
		known = false
		_shuts(true)


## Drawn on twos.
func _uncover(k: int) -> void:
	var p := place()
	if p:
		p.uncover(float(k - k % 2) / OPENS, Vector2(mouth.x, Scenery.ZERO - mouth.y), way)


## One drink, once in a run, if she lacks one.
func _gives(hero: Hero) -> void:
	if filled < 0 or not inside:
		return
	filled -= 1
	if filled == -1 and not given and hero.flasks < Shop.flasks():
		given = true
		hero.flasks += 1
		game.fx.ring(hero.pos + Vector2(0, -1.0), 1.1, Fx.FOAM, 0.9, 14)
		Sfx.play("drink", -8.0, 0.9)
		game.hud.fills()
		game.note("one flask is full again")


# ------------------------------------------------------------------ the bird
func _leads(hero: Hero) -> void:
	var b := bird
	var off := hero.pos - b.pos
	var up_there := b.pos.distance_to(b.perch) > 1.0              # it sits where she comes by first
	rest = maxi(rest - 1, 0)
	if b.mood == "home" or (b.mood == "fly" and b.goes != "in"):
		if b.mood == "home" and inside and absf(hero.pos.x - b.pos.x) > 0.6 and b.t % 40 == 0:
			b.looks_at(hero.pos.x)
		if b.mood == "home" and not been and rest == 0:
			_out(hero)
		return
	if b.mood == "fly":
		if b.t >= b.trip.size() - 1:
			b.goes_home()
			rest = LATER
		return
	if called == 0 and _flock_is_up() and _in_picture(b.pos):
		_goes()
		return
	if up_there and hero.pos.y > b.pos.y + 4.0 and not _in_picture(b.pos) and not _in_picture(b.perch):      # she came another way and not past it: it is down there already
		b.put(b.perch, -way)
		return
	if not _in_picture(b.pos):                                 # she is too far away to see it: it stays, whatever frightens the others
		near = 0
	elif been and not up_there:                                  # it was still out there, and she is in already
		b.slips()
		return
	elif called == 0 and off.length() < BURST and absf(off.y) < 5.0 and (absf(hero.vel.x) > 0.04 or not hero.grounded):
		if _alone():                                            # something has frightened the others away before: then it needs no sign from them
			_goes()
		else:
			_bursts(hero)
	elif off.length() < NEAR and absf(off.y) < 4.0:
		near += 1
		if b.mood != "stare" and (called > 0 or near > 40):
			b.mood = "stare"
			b.t = 0
		if b.mood == "stare":
			b.looks_at(hero.pos.x)
			if (b.t > 13 and off.length() < CLOSE) or b.t > 110:
				if called == 0:
					_goes()
				else:
					b.slips()
					_heard("flap", -10.0, 0.9)
					game.note("the white bird slips in")
		return
	else:
		near = 0
		if b.mood == "stare":
			b.mood = "sit"
			b.t = 0
	if b.mood == "call":
		if b.t >= CALL:
			b.mood = "sit"
			b.t = 0
			rest = rng.randi_range(210, 380) if called < 9 else rng.randi_range(420, 700)
	elif (called > 0 or _alone()) and rest == 0 and b.t > 12:
		_calls()
	elif called == 0 and _alone():                               # nobody left it could take off with: it does not sit there like a statue, it calls
		rest = mini(rest, 100)


## Its first flight, the one that shows her the way.
func _goes() -> void:
	if bird.pos.distance_to(bird.perch) > 1.0:
		bird.dives()
		called = 1                                                # and down there it calls
		rest = 0
	else:
		bird.flees()
	flap = 7
	game.note("the white bird flies")


## Where the picture may begin: as long as the bird flies in for the first time the hole stays in it, also when she is running away from it. When it dives down
## from its lookout the bird does, and then the place where it comes down. She keeps enough of the picture before her, less of it while she falls beside it.
func keeps(x: float) -> float:
	var shows := bird.mood == "fly" and (bird.goes == "in" and called == 0 or bird.goes == "down")
	hold = move_toward(hold, 1.0 if shows else 0.0, 0.05)
	if hold == 0.0:
		return x
	var wide: float = game.view.x
	var at: float = game.hero.pos.x
	if shows:
		var to := bird.perch.x if bird.t > bird.trip.size() * 0.45 else bird.pos.x
		held = mouth.x + 2.6 * way if bird.goes == "in" else to + 1.6 * signf(to - at)
	var least := 6.5 if bird.goes == "in" else 5.0
	if held > at:
		return lerpf(x, maxf(x, minf(held - wide, at - least)), hold)
	return lerpf(x, minf(x, maxf(held, at + least - wide)), hold)


const CALL := 84                      ## ticks its call takes, with its body stretched


func _calls() -> void:
	called += 1
	bird.calls()
	_heard("call", -5.0, [1.0, 0.95, 1.04, 0.98, 0.93, 1.02][called % 6])      # never twice the same


## It comes out to look for her. If she stands right before the leaves it calls from in there.
func _out(hero: Hero) -> void:
	if game.here != room.index or hero.state == Hero.S.DEAD:
		return
	if hero.pos.distance_to(bird.perch) > APART:
		bird.pos = mouth + Vector2(0.8 * way, 0)
		bird.last = bird.pos
		bird.comes()
		called = maxi(called, 1)
		rest = 40
	else:
		called = maxi(called, 1)
		rest = 300
		_heard("call", -9.0, 0.98)
		_stirs(3, -way, 0.05)


func _in_picture(p: Vector2) -> bool:
	return Rect2(game.cam, game.view).grow(-0.8).has_point(p + Vector2(0, -0.5))


## The flock it sits in bursts a little sooner than others do, or she would run past under all of it. All of them go one way, and the bird goes the other.
func _bursts(hero: Hero) -> void:
	for p: Birds.Bird in game.birds.birds:
		if p.mood != "fly" and p.wait < 0 and p.home.distance_to(bird.pos) < ROUND:
			p.wait = rng.randi_range(0, 5)
			p.away = signf(p.pos.x - hero.pos.x) if absf(p.pos.x - hero.pos.x) > 0.5 else way


## No pigeon sits round it any more, and none has just taken off.
func _alone() -> bool:
	return not game.birds.birds.any(func(b: Birds.Bird) -> bool: return b.home.distance_to(bird.pos) < ROUND and (b.mood != "fly" or b.t < 40))


## The pigeons round it have taken off.
func _flock_is_up() -> bool:
	return game.birds.birds.any(func(b: Birds.Bird) -> bool: return b.mood == "fly" and b.t > 9 and b.t < 40 and b.home.distance_to(bird.pos) < ROUND)


## A sound of the bird, softer the further away it is.
func _heard(what: String, db: float, pitch: float) -> void:
	var d: float = game.hero.pos.distance_to(bird.pos)
	if d < HEARD:
		Sfx.play_from(what, db - maxf(d - 5.0, 0.0) * 0.45, pitch, clampf((bird.pos.x - game.hero.pos.x) / 14.0, -0.75, 0.75))


# ------------------------------------------------------------------ what falls out of the leaves
func _stirs(n: int, to: float, speed: float) -> void:
	push = to * (0.05 + 0.9 * minf(speed, 0.17))
	ago = 0
	for i in n:
		var l := Leaf.new()
		l.pos = Vector2(mouth.x - way * rng.randf_range(0.05, 0.55), rng.randf_range(box.position.y + 0.6, mouth.y + 0.2))
		l.last = l.pos
		l.vel = Vector2(rng.randf_range(-0.03, 0.03) - way * 0.02 + to * speed * 0.10, rng.randf_range(-0.05, 0.01))
		l.a = rng.randf() * TAU
		l.spin = rng.randf_range(-0.14, 0.14)
		l.size = rng.randf_range(0.10, 0.17)
		l.phase = rng.randf() * TAU
		l.ground = game.bare.floor_below(l.pos.x, box.end.y - 0.5)
		leaves.append(l)


## Those that hang there give way and swing back.
func _sways() -> void:
	if push == 0.0:
		return
	ago += 1
	var p := place()
	if ago > 64:
		push = 0.0
	if p and (ago % 2 == 0 or push == 0.0):
		p.stir(Vector2(mouth.x, Scenery.ZERO - mouth.y), push, ago)


func _fall() -> void:
	for l in leaves:
		l.t += 1
		l.last = l.pos
		if l.down:
			continue
		var s := sin(l.t * 0.085 + l.phase)
		l.vel.x = l.vel.x * 0.95 + s * 0.0022
		l.vel.y = minf(l.vel.y + 0.0022, 0.026 + 0.012 * absf(s))
		l.pos += l.vel
		l.a += l.spin * (0.4 + absf(s))
		if (l.pos.x - mouth.x) * way > -0.12:                    # the wall is there
			l.pos.x = mouth.x - way * 0.12
		if l.pos.y >= l.ground - 0.03:
			l.pos.y = l.ground - 0.03
			l.down = true
			l.a = 0.0
	leaves = leaves.filter(func(l: Leaf) -> bool: return l.t < 420)


func show_at(part: float, seen: Rect2, tint: Color) -> void:
	between = part
	visible = seen.grow(3.0).intersects(box.expand(bird.perch).expand(bird.pos).grow(1.0))
	if not visible:
		return
	modulate = tint
	var at: Transform2D = (game.world as Node2D).transform
	var hole := at * ((mouth + Vector2(0.10 * way, 0)) * Art.CELL)
	var look: ShaderMaterial = bird.material
	look.set_shader_parameter("hole", Vector3(hole.x, hole.y, way if open == 0 else 0.0))       # once the wall is gone it is as light in there as before it
	look.set_shader_parameter("cell", at.get_scale().x * Art.CELL)
	bird.visible = bird.mood != "home" or open > 0
	bird.show_at(part)
	queue_redraw()


func _draw() -> void:
	for l in leaves:
		var fade := clampf((420 - l.t) / 40.0, 0.0, 1.0)
		var p := l.last.lerp(l.pos, between) * Art.CELL
		var s := l.size * Art.CELL
		var flat := 0.30 if l.down else 0.35 + 0.65 * absf(cos(l.t * 0.09 + l.phase))
		var at := Transform2D(l.a, p) * Transform2D(Vector2(s, 0), Vector2(0, s * flat), Vector2.ZERO) if not l.down else Transform2D(Vector2(s, 0), Vector2(0, s * flat), p)
		var green: Color = [Color("4f8f63"), Color("6fa86c"), Color("3d7a5a")][int(l.phase * 10.0) % 3]
		var pts := at * PackedVector2Array([Vector2(-1, 0), Vector2(-0.55, -0.40), Vector2(0.1, -0.50), Vector2(0.65, -0.28), Vector2(1.05, 0), Vector2(0.65, 0.28), Vector2(0.1, 0.50), Vector2(-0.55, 0.40)])
		Pen.shape(self, pts, p, Color(green, fade), 1.5 * fade)
		draw_line(at * Vector2(-0.8, 0), at * Vector2(0.75, 0), Color(WhiteBird.INK, 0.5 * fade), 1.0, true)
