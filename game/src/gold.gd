class_name Gold
extends Node
## The gold of a district (Road): what each kind of enemy has on him, how it gets to her, and what she has of it (Purse). docs/gold.md has the rules.
##
## It is small plates of gold with a hole in the middle, five on a cord when he had a lot. They burst out of him when he falls, hop
## over whatever floor is there, lie still and catch the light, and fly to her when she comes near, one after the other, faster and faster. Each of them is a
## note, and the notes climb.
##
## Nothing of it can be lost, and nothing calls her back:
##  - what has once heard her comes, however fast she runs, through walls and floors too, also when she takes a teleporter or a train;
##  - what falls into a hole turns round in it and comes out to her;
##  - what goes up and down on a lift stays on it;
##  - when she leaves a room, all that lies there within sight comes along. What lies further away stays, and is there if she comes back.
## It is no light and has no rays: a star and a trail of gold are a critical blow. It keeps behind everybody and every blade, and under every mark on the floor
## that warns of a blow. Only while it bursts out of him it is in front of his blood and what is left of him, and even then never in front of her, of a warning, or of
## what is about to hurt her (_look_out).

## So much each of them has on him. Only those whom the map has placed have any (Main._next_due), so nobody can be made to give more than there is.
const WORTH := {"drone": 5, "tech": 10, "archer": 10, "wire": 10, "riot": 20, "press": 25, "cantor": 10, "after": 15, "runner": 20, "marshal": 30, "orb": 10,
	"duelist": 15, "bailiff": 30, "clerk": 30, "spare": 10, "thug": 15, "ronin": 20, "rack": 30, "widow": 15, "ferryman": 15, "porter": 25, "keeper": 30}

const C := Art.CELL
const TILE := 56.0                    ## art/gold.py draws them on tiles this large, twice as large as they are seen
const LIES := 6                       ## the first drawing of one that lies there,
const SHINES := 10                    ## of the same with the light on it,
const FLIES := 14                     ## and the one that flies fast
const BUNDLE := 5                     ## worth of the large piece. The small one is worth 1
const MOST := 160                     ## pieces at once. After that a new one is worth more, and they are fewer
const MOST_OF_ONE := 40               ## small ones out of one enemy

const WEIGHT := 0.0145                ## as with everything that falls out of somebody (gore.gd)
const HOPS := 0.44                    ## so much of its speed it keeps when it hops,
const ROUGH := 0.62                   ## and of its way along the floor
const RADIUS := 0.10                  ## cells

const HEARS := 4.6                    ## so near she has to be, and nothing solid between them,
const FEELS := 2.0                    ## or so near, whatever is between them
const READY := 34                     ## it sets off after so many ticks at the earliest: first one sees it hop.
const SOON := 10                      ## If she runs on and leaves it behind, after so many,
const LEAVES := 0.1                   ## and that is: faster than this, away from it,
const BEHIND := 1.5                   ## when it is no nearer than this
const CLOSE := 1.2                    ## who falls so near to her, from middle to middle, loses it over her head: elsewhere she and what is left of him would hide it
const FIRST := 24                     ## so many ticks at most it is in front of the blood,
const CLEAR := 0.5                    ## and no lower than this over the floor he stood on: marks lie there
const SIGHT := 12.0                   ## what lies no further away than this comes along when she leaves the room
const DEEP := 3.5                     ## what falls so far below her, or below him who lost it, turns round
const LOST := 15.0                    ## and what is further away than this while it flies has arrived: she took a teleporter
const PAYS := 6                       ## ticks a plate needs from her into a case,
const POURS := 5.0                    ## one after the other leaves her, all of them in so many,
const PAID := 12                      ## and until all of them are in
const LIFTS_OFF := 5                  ## ticks it rises before it sets off
const TOP := 0.95                     ## cells a tick at most. She runs 0.164, slides 0.26, falls 0.33
const HEART := Vector2(0, -1.0)       ## where it goes to, from her feet

const OWN := 0.6                      ## so much of its own colour it keeps at any hour: the rest is the light everybody stands in

const NOTES := [0, 2, 5, 7, 10]       ## D E G A C: they go with every chord of the music
const TUNES := [                      ## how it climbs: two steps up and one back, never the same twice
	[0, 1, 2, 1, 2, 3, 2, 3, 4, 3, 4, 5, 4, 5, 6, 5, 6, 7, 6, 7, 8, 7, 8, 9, 8, 9, 10],
	[0, 2, 1, 3, 2, 4, 3, 5, 4, 6, 5, 7, 6, 8, 7, 9, 8, 10, 9, 8, 10],
	[0, 1, 2, 3, 2, 3, 4, 5, 4, 5, 6, 7, 6, 7, 8, 9, 8, 9, 10]]
const HANDFUL := [[0, 1, 2, 3], [0, 2, 1, 3], [0, 1, 3, 2]]      ## and for a few of them, before the last
const APART := 3                      ## ticks between two notes
const VOICES := 6

class Piece:
	var worth := 1
	var pos := Vector2.ZERO
	var last := Vector2.ZERO
	var vel := Vector2.ZERO
	var deep := 0.0                   ## towards the viewer
	var last_deep := 0.0
	var deep_v := 0.0
	var turn := 0.0                   ## how it is turned in the picture,
	var pose := 0                     ## and which drawing it began with
	var hold := 3                     ## ticks each of them stays
	var t := 0                        ## ticks since it came out of him. Below 0: not yet
	var hops := 0
	var lies := false
	var on: Lift                      ## the one it lies on
	var col := -1                     ## the column it is in,
	var ground := INF                 ## and the floor there, so that nobody has to look for it in every tick
	var foot := INF                   ## the row under which it turns round
	var first := false                ## it is just coming out of him, high enough over the floor: above this row
	var low := INF
	var over := false                 ## and so it is in front of blood and body parts, unless somebody is there
	var room := 0
	var hers := false                 ## it has heard her: whatever happens now, she gets it
	var off := -1                     ## ticks since it set off to her
	var to := Vector2.INF             ## it flies there instead, and is worth nothing: she pays with it.
	var from := Vector2.ZERO          ## She stood here,
	var by := Vector2.ZERO            ## and it goes in a curve towards this spot

var game: Node
var purse := Purse.new()
var pieces: Array[Piece] = []
var spilt := false                    ## all of it has burst out of her: from now on nobody picks anything up
var low := Node2D.new()               ## those that lie on the floor: under the marks that say where it will hurt
var high := Node2D.new()              ## those in the air: under them as well, and behind blades, blood and everybody
var front := Node2D.new()             ## and those that are just coming out of somebody
var sheet: Texture2D
var rng := RandomNumberGenerator.new()
var clock := 0
var next := 0                         ## ticks until the next one sets off
var tune: Array = []                  ## the notes of this run of pieces,
var note := 0                         ## how many of them have been played,
var rest := 0                         ## and how many ticks ago the last one was
var base := 0                         ## where it begins, in steps of the scale
var fresh := 0                        ## for so many ticks some may still be in front
var runs := 0                         ## for how many ticks she has been running, or falling
var tinks := 0                        ## ticks until the next one may be heard on the floor
var moving: Array[Lift] = []          ## the lifts that move in this tick
var ticks_ := []                      ## where one has just reached her: [spot, ticks ago, way]
var voices: Array[AudioStreamPlayer] = []
var voice := 0
var streams := {}
var _alpha := 1.0


## Once, when the sheet of the characters has everything else on it.
func open(game_: Node) -> void:
	game = game_
	rng.seed = 21
	sheet = Art.picture("res://art/gold/gold.png")
	for n: Node2D in [low, high, front]:
		var m := ShaderMaterial.new()
		m.shader = InkSprite.SHADER
		n.material = m
		n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		game.world.add_child(n)
	game.world.move_child(low, game.marks.get_index())
	game.world.move_child(high, game.marks.get_index())
	game.world.move_child(front, game.gore.get_index() + 1)
	low.draw.connect(_draw_low)
	high.draw.connect(_draw_high)
	front.draw.connect(_draw_front)
	for n: String in ["gold", "tink", "short"]:
		streams[n] = Art.sound("res://sound/%s.wav" % n)
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		p.bus = "Game"
		add_child(p)
		voices.append(p)


## A new run, or another district. on: she has come by train and keeps what she has. first: with so much she begins (--gold).
func begin(on: bool, first := 0) -> void:
	if on:
		settle()
	else:
		purse.empty(maxi(first, Shop.left()))
		Shop.rests(0)
	spilt = false
	pieces.clear()
	ticks_.clear()
	note = 0


# ------------------------------------------------------------------ out of somebody
## How many small and how many large pieces a sum falls into: 5 is a handful, 30 a shower, 100 one that takes a while.
static func split(sum: int) -> Vector2i:
	var few := sum if sum <= 10 else mini(floori(sum * 2.0 / 3.0 / BUNDLE) * BUNDLE, MOST_OF_ONE)
	return Vector2i(few + (sum - few) % BUNDLE, (sum - few) / BUNDLE)


## Gold bursts out of somebody. at: out of his middle, feet: the row he stood on.
func burst(at: Vector2, sum: int, feet: float) -> void:
	if sum <= 0:
		return
	var n := split(sum)
	var room_left := maxi(MOST - pieces.size(), 4)
	var all := []
	for i in n.x:
		all.append(1)
	for i in n.y:
		all.insert(rng.randi_range(0, all.size()), BUNDLE)
	while all.size() > room_left:                             # there is too much lying about: two become one
		all[rng.randi_range(0, all.size() - 2)] += all.pop_back()
	var much := clampf(all.size() / 24.0, 0.0, 1.0)
	var to_her := signf(game.hero.pos.x - at.x)
	var near: bool = game.hero.pos.distance_to(at - HEART) < HEARS and not spilt      # she stands beside him: she may run on at once
	var rides := 0.0
	for l: Lift in game.lifts:                                # over a lift on its way: it goes with that
		if l.over(at.x) and feet > l.y - 4.0 and feet < l.y + 0.5:
			rides = l.y - l.last
	var wide := 0.26
	if spilt:                                                 # all she had, out of her whole body and not out of one spot
		wide = 0.50
	elif absf(game.hero.pos.x - at.x) < CLOSE and absf(game.hero.pos.y - feet) < 1.6:      # he falls right on top of her: over her head it can be seen from the first tick
		var over: float = game.hero.box().position.y - 0.5
		while at.y > over and not _shut(floori(at.x), floori(at.y - 0.45)):
			at.y -= 0.2
	var n_all := all.size()
	var places := range(n_all)                                # a fan, open to both sides, and none of them flies where another one does
	for i in n_all:
		places.append(places.pop_at(rng.randi_range(0, n_all - 1 - i)))
	for i in n_all:
		var side: float = ((places[i] + rng.randf()) / n_all) * 2.0 - 1.0
		var p := _piece(at + Vector2(side * wide, rng.randf_range(-0.30, 0.10)), all[i])
		var up := (rng.randf_range(0.17, 0.25) + 0.10 * much * rng.randf()) * (1.0 - 0.25 * side * side)
		p.vel = Vector2(side * (0.060 + 0.035 * much) + 0.012 * to_her, -up) * (0.88 if p.worth >= BUNDLE else 1.0)
		if spilt:                                             # and as an open fan from the first moment: some of it ahead of the rest
			p.vel *= Vector2(1.4, 1.0) * (1.25 if i % 7 == 0 else 1.0)
		p.vel.y += rides
		p.t = -int(maxf(i - n_all * 0.5, 0.0) * 0.7)            # half of them at once, and the others pour out after them
		p.foot = maxf(feet, game.ground_y) + DEEP
		p.hers = near
		p.first = not spilt
		p.low = feet - CLEAR
		while _shut(floori(p.pos.x), floori(p.pos.y)) and absf(p.pos.x - at.x) > 0.02:
			p.pos.x = lerpf(p.pos.x, at.x, 0.5)
		p.last = p.pos
	fresh = maxi(fresh, FIRST + n_all)


func _piece(at: Vector2, worth: int) -> Piece:
	var p := Piece.new()
	p.worth = worth
	p.pos = at
	p.last = at
	p.turn = rng.randf_range(-0.5, 0.5)
	p.pose = rng.randi_range(0, 5)
	p.hold = rng.randi_range(2, 4)
	p.deep_v = rng.randf_range(-0.022, 0.030)
	p.room = game.here
	pieces.append(p)
	return p


## She falls, or wants to begin again, and what she has carried bursts out of her like out of everybody else. Nobody picks it up, and the number beside her cards
## runs down to nothing while the picture closes, or to what Momo has built for her that outlives her.
func spill(at: Vector2) -> void:
	if spilt:
		return
	settle()
	spilt = true
	var rest := Shop.rests(purse.has)
	var sum := purse.has - rest
	purse.has = rest
	purse.left = 0
	if sum > 0:
		burst(at, sum, game.hero.pos.y)


## She pays: a few plates pour from her into that spot, and all of them are there after PAID ticks. What they are worth has
## already left her purse. wide: how broad the opening is.
func pay_out(to: Vector2, sum: int, wide := 0.0) -> void:
	var n := clampi(sum / 25, 4, 12)
	for i in n:
		var p := _piece(game.hero.pos + HEART + Vector2(0, 0.1), 0)
		p.from = p.pos
		p.to = to + Vector2(wide * (fposmod(0.1 + i * 0.618, 1.0) - 0.5), 0)
		p.by = Vector2(lerpf(p.from.x, p.to.x, 0.5), minf(p.from.y, p.to.y) - 0.65 - 0.13 * (i * 3 % 5))
		p.hers = true
		p.t = -floori(POURS * i / n)
		p.off = 0
		p.pose = i                                             # every other one is heard
		p.deep_v = 0.0


# ------------------------------------------------------------------ every tick of the world
func tick() -> void:
	clock += 1
	rest += 1
	tinks = maxi(tinks - 1, 0)
	if rest > 44:
		note = 0
	var hero: Hero = game.hero
	var her := hero.pos + HEART
	var free := not spilt and hero.state != Hero.S.DEAD
	var way := hero.pos - hero.last
	runs = runs + 1 if way.length() > LEAVES else 0
	var on := runs > 2                                        # one tick alone is a teleporter, or a blow that throws her
	purse.tick(game.road.asks(), 2.5 if spilt and (hero.state != Hero.S.DEAD or game.ending <= game.SHUT) else 1.0)      # who begins again has no time to look at it
	if game.train.rides() or game.road.ports.busy():      # she is carried off: what is in sight comes along
		comes_along(-1)
	moving.clear()
	for l: Lift in game.lifts:
		if l.y != l.last:
			moving.append(l)
	var waits: Array[Piece] = []
	var late := false
	var over := false
	for i in pieces.size():
		var p := pieces[i]
		p.last = p.pos
		if p.lies and not p.hers and (clock + i) % 3 != 0 and moving.is_empty():      # most of them, most of the time
			p.t += 1
			continue
		p.last_deep = p.deep
		p.t += 1
		if p.t <= 0:
			continue
		if p.off >= 0:
			_comes(p, her, free)
			over = over or p.off == -2
			continue
		if p.lies:
			_rides(p)
		else:
			_falls(p, free)
		if not free:
			continue
		if not p.hers and (clock + i) % 3 == 0:                 # also while it still hops: she may strike and run on
			var off := p.pos.distance_to(her)
			p.hers = off < FEELS or (off < HEARS and game.bare.sees(p.pos + Vector2(0, -0.2), her))
		if p.hers and p.t > READY and (p.lies or p.hops > 0 or p.t > READY * 3):
			waits.append(p)
		elif p.hers and on and p.t > SOON and way.dot(her - p.pos) > 0.0 and p.pos.distance_to(her) > BEHIND:
			waits.append(p)
			late = true
	next = maxi(next - 1, 0)
	if next == 0 and not waits.is_empty():                    # one after the other, the nearest first: that is what makes a tune of them
		next = 2 if late else clampi(ceili(44.0 / waits.size()), 2, 4)
		for i in 1 + waits.size() / 40:
			var first := waits[0]
			for p in waits:
				if p.pos.distance_squared_to(her) < first.pos.distance_squared_to(her):
					first = p
			_sets_off(first, her)
			waits.erase(first)
	if over:
		pieces = pieces.filter(func(p: Piece) -> bool: return p.off != -2)
	if fresh > 0:
		fresh -= 1
		_look_out(her)
	for q: Array in ticks_:
		q[1] += 1
	ticks_ = ticks_.filter(func(q: Array) -> bool: return q[1] < 7)


## Those in front of the blood step back behind everybody: for good after a moment or when they come down to the floor, and for as long as they pass her, whoever is
## about to strike, anything that flies at her, or a mark on another floor.
func _look_out(_her: Vector2) -> void:
	var keep := minds()
	for p in pieces:
		if p.first and p.t > 0:
			p.first = p.t < FIRST and p.hops == 0 and p.pos.y < p.low
			p.over = p.first
			for r in keep if p.first else []:
				if r.has_point(p.pos):
					p.over = false
					break


## The parts of the picture nothing may cover that somebody has lost: she, whoever is about to strike, what flies at her, and the marks on the floor.
func minds() -> Array[Rect2]:
	var her: Vector2 = game.hero.pos + HEART
	var keep: Array[Rect2] = [game.hero.box().grow(0.35)]
	for m: Mob in game.mobs:
		if m.alive() and (m.strikes() or m.winding_up()) and m.pos.distance_to(her) < 16.0:
			keep.append(m.box().grow(0.6))
	for s: Shot in game.shots_in_air:
		keep.append(s.box().grow(0.5))
	for q: Array in game.marks.laid + game.marks.fine:
		keep.append(_round(q[0]))
	for q: Array in game.marks.round_:
		for l: PackedVector2Array in q[0]:
			keep.append(_round(l))
	return keep


static func _round(line: PackedVector2Array) -> Rect2:
	var r := Rect2(line[0], Vector2.ZERO) if line else Rect2()
	for q in line:
		r = r.expand(q)
	return r.grow(0.4)


## The ground as gold knows it: her lifts carry it, a wall of light holds it, and it rolls neither into a low hole nor into a hidden room.
func _shut(cx: int, cy: int) -> bool:
	return game.hers.solid(cx, cy) or game.level.shut.has(Vector2i(cx, cy))


func _falls(p: Piece, free: bool) -> void:
	var level: Level = game.hers
	p.vel = Vector2(p.vel.x * 0.992, p.vel.y + WEIGHT)
	p.deep = clampf(p.deep + p.deep_v, -1.1, 1.0)
	var col := floori(p.pos.x)
	var row := floori(p.pos.y - 0.05)
	var next_col := floori(p.pos.x + p.vel.x + signf(p.vel.x) * RADIUS)
	if next_col != col and _shut(next_col, row) and not _shut(col, row):
		p.vel.x *= -0.45
	else:
		p.pos.x += p.vel.x
		col = floori(p.pos.x)
	if p.vel.y < 0.0:
		var over := floori(p.pos.y + p.vel.y - RADIUS)
		if over != row and _shut(col, over):
			p.vel.y *= -0.2
		p.pos.y += p.vel.y
		if moving.is_empty() or _under(p) == null:            # a lift may be faster than it
			return
	else:
		p.pos.y += p.vel.y
	if p.pos.y > p.foot and free:              # down a hole: out again
		p.hers = true
		if p.pos.distance_to(game.hero.pos + HEART) < SIGHT * 2.0:
			_sets_off(p, game.hero.pos + HEART)
			return
	if col != p.col or not level.stands.is_empty():           # a wall of light may shut under it
		p.col = col
		p.ground = level.floor_below(p.pos.x, p.last.y - 0.05)
	var f := p.ground
	if level.slants.has(col):
		f = minf(level.floor_below(p.pos.x, p.last.y - 0.05), level.meets(p.last, p.pos))
	var on := _under(p)
	if on:
		f = minf(f, on.y)
	if p.pos.y < f - 0.001:
		return
	var rides := on.y - on.last if on and f == on.y else 0.0      # on a lift it hops as it does on firm ground, whichever way that goes, and however fast
	var hard := p.vel.y - rides
	p.pos.y = f
	var tilt := level.steep(Vector2(p.pos.x, f))
	p.vel.x = p.vel.x * ROUGH + tilt * 0.012
	if tinks == 0 and hard > 0.09:
		tinks = 3
		_sound("tink", -25.0 + 40.0 * minf(hard, 0.3), rng.randf_range(0.86, 1.22) * (0.8 if p.worth >= BUNDLE else 1.0))
	if hard > 0.055 and p.hops < 4:
		if p.hops == 0 and hard > 0.2 and clock % 3 == 0 and game.level.wet(Vector2(p.pos.x, f)):
			game.fx.splash(Vector2(p.pos.x, f), 0.16)
		p.hops += 1
		p.vel.y = rides - hard * HOPS
		p.deep_v *= 0.6
		p.pose = rng.randi_range(0, 5)
		return
	p.lies = true
	p.last_deep = p.deep
	p.on = on
	p.vel = Vector2.ZERO
	p.pose = rng.randi_range(0, 3)
	p.turn = atan(tilt)


## The lift it has come down on in this tick, or that has come up under it.
func _under(p: Piece) -> Lift:
	for l: Lift in game.lifts:
		if l.over(p.pos.x) and p.last.y < l.last + 0.06 and p.pos.y > l.y - 0.001:
			return l
	return null


## On a lift it goes where that goes.
func _rides(p: Piece) -> void:
	if p.on == null:
		for l in moving:
			if l.over(p.pos.x) and absf(l.last - p.pos.y) < 0.03:
				p.on = l
	if p.on:
		p.pos.y = p.on.y


func _sets_off(p: Piece, her: Vector2) -> void:
	p.hers = true
	p.off = 0
	p.lies = false
	p.col = -1
	p.on = null
	p.hold = 2
	p.vel = Vector2(-signf(her.x - p.pos.x) * rng.randf_range(0.0, 0.05), -rng.randf_range(0.07, 0.13))


## It rises a little, turns to her, and is faster with every tick. In the end nothing she does is as fast.
func _comes(p: Piece, her: Vector2, free: bool) -> void:
	p.off += 1
	if p.to != Vector2.INF:
		_pays(p)
		return
	if not free:                                              # she has fallen: it drops where it is
		p.off = -1
		p.hers = false
		p.hops = 0
		p.vel *= 0.4
		return
	var way := her - p.pos
	var far := way.length()
	if p.off > LIFTS_OFF:
		var k := p.off - LIFTS_OFF
		var fast := minf(0.05 + 0.0011 * k * k, TOP)
		p.vel = p.vel.lerp(way / maxf(far, 0.001) * fast, minf(0.10 + 0.022 * k, 1.0))
		if far < maxf(fast, 0.2) + 0.25 or far > LOST:
			_arrives(p, far < LOST)
			return
	else:
		p.vel *= 0.86
	p.pos += p.vel
	p.deep *= 0.86
	var on: Lift = null if moving.is_empty() else _under(p)
	if on and her.y < on.y:                                   # she goes up on it, and it is still faster than her gold
		p.pos.y = on.y


## One that she pays with, on its way into the case.
func _pays(p: Piece) -> void:
	var u := minf(float(p.off) / PAYS, 1.0)
	u *= 0.55 + 0.45 * u
	p.pos = (p.from.lerp(p.by, u)).lerp(p.by.lerp(p.to, u), u)
	p.vel = p.pos - p.last
	if p.off > PAYS:                                          # for one picture it is seen right at the opening
		p.off = -2
		if p.pose % 2 == 0:
			_sound("gold", -17.0, _pitch(10 - p.pose / 2))        # what she pays goes down


func _arrives(p: Piece, seen: bool) -> void:
	p.off = -2
	purse.gets(p.worth)
	if seen:
		ticks_.append([p.pos + p.vel * 0.5, 0, p.vel.angle() + PI])
	_plays(p.worth)


# ------------------------------------------------------------------ hers
## She leaves a room (or, with -1, wherever it lies): what lies there in sight of her comes along.
func comes_along(room: int) -> void:
	var her: Vector2 = game.hero.pos + HEART
	for p in pieces:
		if not p.hers and p.t > 0 and (room < 0 or p.room == room) and p.pos.distance_to(her) < SIGHT:
			p.hers = true


## All that is on its way to her is there.
func settle() -> void:
	var sum := 0
	for p in pieces:
		sum += p.worth if p.hers else 0
	pieces = pieces.filter(func(p: Piece) -> bool: return not p.hers)
	if sum > 0:
		purse.gets(sum)


# ------------------------------------------------------------------ what one hears
static func _pitch(step: int) -> float:
	return 0.5 * pow(2.0, floori(step / 5.0) + NOTES[posmod(step, 5)] / 12.0)      # the sound itself is a D, and the tune begins an octave below it


func _plays(worth: int) -> void:
	var more := 0
	for p in pieces:
		more += int(p.hers and p.to == Vector2.INF and p.off != -2)
	if note == 0:
		var few := more < 6
		tune = (HANDFUL if few else TUNES)[rng.randi_range(0, 2)]
		base = 5 if few else (3 if more < 14 else 0)
	elif rest < APART and more > 0:
		return
	var step: int = base + (tune[note] if note < tune.size() else tune[-1 - (note - tune.size()) % 4])
	if more == 0 and note > 1:                                # the last one comes home
		step = ceili(step / 5.0) * 5
	_sound("gold", (-15.0 if more == 0 else -18.0) - 0.25 * maxi(step - 5, 0), _pitch(step))
	if worth >= BUNDLE or (more == 0 and note > 1):
		_sound("gold", -19.0, _pitch(step - 5))
	note += 1
	rest = 0


func _sound(n: String, db: float, pitch: float) -> void:
	var p := voices[voice]
	voice = (voice + 1) % VOICES
	p.stream = streams[n]
	p.volume_db = db
	p.pitch_scale = pitch
	p.play()


## She asks for something she cannot pay.
func too_little() -> void:
	_sound("short", -9.0, 1.0)


# ------------------------------------------------------------------ drawing
## seen: what the picture shows, in cells.
func show_at(alpha: float, seen: Rect2, tint: Color) -> void:
	_alpha = alpha
	_box = seen.grow(0.5)
	var own := tint.lerp(Color.WHITE, OWN)
	for n: Node2D in [low, high, front]:
		n.modulate = own
		n.queue_redraw()

var _box := Rect2()


func _draw_low() -> void:
	for p in pieces:
		if p.lies:
			var at: Vector2 = game.gore.seen(p.last.lerp(p.pos, _alpha), p.deep)
			if _box.has_point(at):
				var big := int(p.worth >= BUNDLE)
				var u := (clock + int(p.pos.x * 23.0)) % 150      # the light goes over all of them from the left to the right
				_put(low, at * C - Vector2(0, 9.5 if big else 6.5), p.turn, Vector2.ONE, (SHINES if u < 7 else LIES) + p.pose, big)
	low.draw_set_transform(Vector2.ZERO)


func _draw_high() -> void:
	for q: Array in ticks_:                                   # where one came in: two short strokes, no star
		var u := float(q[1]) / 7.0
		for s: float in [-0.5, 0.5]:
			var way := Vector2.from_angle(q[2] + s)
			high.draw_line(q[0] * C + way * (12.0 + 14.0 * u), q[0] * C + way * (12.0 + 14.0 * u + 9.0 * (1.0 - u)), Color(Art.CREAM, 1.0 - u * u), 2.4, true)
	_draw_air(high, false)


func _draw_front() -> void:
	if fresh > 0:
		_draw_air(front, true)


func _draw_air(on: Node2D, over: bool) -> void:
	for p in pieces:
		if p.lies or p.t <= 0 or p.over != over:
			continue
		var at: Vector2 = game.gore.seen(p.last.lerp(p.pos, _alpha), lerpf(p.last_deep, p.deep, _alpha))
		if not _box.has_point(at):
			continue
		var big := int(p.worth >= BUNDLE)
		var fast := p.vel.length()
		if fast > 0.24 and (p.off > LIFTS_OFF or p.to != Vector2.INF):
			_put(on, at * C, p.vel.angle(), Vector2(minf(1.0 + (fast - 0.24) * 1.6, 1.7), 0.92), FLIES, big)
		else:
			_put(on, at * C - Vector2(0, 7), p.turn, Vector2.ONE, (p.pose + p.t / p.hold) % LIES, big)
	on.draw_set_transform(Vector2.ZERO)


func _put(on: Node2D, at: Vector2, turn: float, big: Vector2, col: int, row: int) -> void:
	on.draw_set_transform(at, turn, big)
	on.draw_texture_rect_region(sheet, Rect2(-TILE * 0.25, -TILE * 0.25, TILE * 0.5, TILE * 0.5), Rect2(col * TILE, row * TILE, TILE, TILE))


# ------------------------------------------------------------------ what is kept of it (Keep)
## What is on its way to her she has already. What lies about lies there again: [its room, where, how much].
func keeps() -> Dictionary:
	var sum := purse.has
	var lies := []
	for p in pieces:
		if p.hers:
			sum += p.worth
		else:
			lies.append([p.room, snappedf(p.pos.x, 0.01), snappedf(p.pos.y, 0.01), p.worth])
	return {"has": sum, "lies": lies}


func takes(d: Dictionary) -> void:
	purse.empty(maxi(int(d.has), 0))
	pieces.clear()
	for q: Array in d.lies:
		var p := _piece(Vector2(q[1], q[2]), int(q[3]))
		p.room = int(q[0])
		p.foot = p.pos.y + DEEP
