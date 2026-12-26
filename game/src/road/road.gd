class_name Road
extends Node2D
## What a district has besides its places: cases with a weapon in them at the ends of its side ways, teleporters (Ports), and the train at the end
## of its road, which takes her on to the next district. Only there when the run has a map (Run.layout, docs/district.md).
## A case opens by itself when she comes near. She takes what floats over it, and leaves her own in its place.

const SEES := 3.4                     ## so close to a case it opens,
const NEXT := 12                      ## and so many ticks after it the one beside it opens too, or whoever runs in is past that before it is open
const NEAR := 3.2                     ## so close she can take what is in it: the words come with the lid
const APART := 2.7                    ## two cases of one find stand so far to each side of its middle
const SNAP := 5                       ## ticks the lid is pressed down before it flies open
const SWAP := 50                      ## so long after a swap it lets go of nothing, so that a key pressed twice does not take her own weapon back
const FLOATS := 2.28                  ## how high over the floor the weapon stands in the air
const BOARD := 40                     ## so long she has to be in the train before its doors shut
const ROLLS := 20                     ## ticks from the doors to the first jerk,
const PULL := 0.0017                  ## and how hard it pulls away
const DARK := 78                      ## when the picture closes after it,
const ON := 112                       ## and when the next district may begin
const PICTURE := Hud.PICTURE

class Find:
	var room: Room
	var at := Vector2.ZERO            ## the middle of the case, on the floor
	var what: Arm                     ## the weapon in it
	var piece: Array                  ## the case among the pieces of its room
	var t := -1                       ## ticks since it began to open. -1: it is shut
	var up := 0                       ## ticks since this weapon came up out of it
	var wait := 0                     ## and how long it still keeps it
	var taken := false                ## she has taken something from it
	var pics: Array[Sprite2D] = []

var game: Node
var rng := RandomNumberGenerator.new()
var finds: Array[Find] = []
var at_hand: Find = null              ## what she can take right now
var grip := false                     ## the key that took something is still down: it does not shoot as well
var been := {}                        ## the rooms she has been in since this district began: how far to the left and to the right
var plan := SmallMap.new()
var ports := Ports.new()
var places := 0                       ## and how many places in this whole run: neither crossings nor the small rooms count
var stands := 0                       ## ticks she has been in the train
var gone := -1                        ## ticks since its doors have shut
var look: ShaderMaterial
var ahead: Array = []                 ## what the next district needs and is not open yet
var looked := false                   ## that has been found out


func _init() -> void:
	plan.road = self
	look = ShaderMaterial.new()
	look.shader = load("res://src/road/find.gdshader")
	add_child(ports)


## A new district lies there. on: she has come by train and keeps what she carries.
func begin(seed_: int, on: bool) -> void:
	for f in finds:
		_forget(f)
	finds.clear()
	been.clear()
	at_hand = null
	stands = 0
	gone = -1
	ahead.clear()
	looked = false
	if not on:
		places = 0
	rng.seed = seed_
	var hero: Hero = game.hero
	var mine := [hero.sword.name, hero.gun.name if hero.gun else ""]
	var bags := [_mixed(Arm.SWORDS.filter(func(n: String) -> bool: return not n in mine)), _mixed(Arm.GUNS.filter(func(n: String) -> bool: return not n in mine))]
	var k := rng.randi_range(0, 1)
	for r: Room in game.level.rooms:
		if not r.data.has("find"):
			continue
		var x := float(r.data.find[0])
		if r.data.get("big", false):
			_put(r, x - APART, bags[0])
			_put(r, x + APART, bags[1])
		else:
			_put(r, x, bags[k] if not bags[k].is_empty() else bags[1 - k])
			k = 1 - k
	ports.game = game
	ports.begin()
	plan.measure()


func _mixed(a: Array) -> Array:
	for i in range(a.size() - 1, 0, -1):
		var k := rng.randi_range(0, i)
		var x: Variant = a[i]
		a[i] = a[k]
		a[k] = x
	return a


func _put(r: Room, x: float, bag: Array) -> void:
	if bag.is_empty():
		return
	var f := Find.new()
	f.room = r
	f.at = r.out(x, float(r.data.find[1]))
	f.piece = ["case", float(r.data.find[1]), x, -1, Vector3.ONE]
	r.pieces.append(f.piece)
	finds.append(f)
	_hold(f, bag.pop_back())


## This weapon is in the case now.
func _hold(f: Find, n: String) -> void:
	f.what = Arm.known(n)
	f.up = 0
	for p in f.pics:
		p.queue_free()
	f.pics.clear()
	for i in 2 if n == "twin" else 1:
		var p := Sprite2D.new()
		p.texture = Art.picture("res://art/arms/%s.png" % PICTURE.get(n, n))
		p.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		p.material = look
		p.visible = false
		add_child(p)
		f.pics.append(p)


## How long a weapon is drawn, in cells: the small ones larger than they are.
static func _long(p: Sprite2D) -> float:
	return clampf(p.texture.get_width() / 288.0 * 1.15 + 0.5, 1.45, 2.6)


func _forget(f: Find) -> void:
	for p in f.pics:
		p.queue_free()
	f.pics.clear()
	_let_go(f.what)


## Its drawings are not needed any more, unless she carries it.
func _let_go(a: Arm) -> void:
	if a.art == "hero" or a.name in [game.hero.sword.name, game.hero.gun.name if game.hero.gun else ""] or game.hero.coming.any(func(c: Arm) -> bool: return c != null and c.name == a.name):
		return
	Art.leave(a.art)
	Art.drop(a.art)


# ------------------------------------------------------------------ every tick
func tick() -> void:
	at_hand = null
	var hero: Hero = game.hero
	if gone < 0:
		var seen: Vector2 = been.get(game.here, Vector2(hero.pos.x, hero.pos.x))
		been[game.here] = Vector2(minf(seen.x, hero.pos.x), maxf(seen.y, hero.pos.x))
	for f in finds:
		var d := hero.pos - f.at
		if f.room.index == game.here and hero.state != Hero.S.DEAD:
			Art.fetch(f.what.art)                              # its drawings are read while she walks up to it
			if f.t < 0 and absf(d.y) < 2.6 and (absf(d.x) < SEES or finds.any(func(o: Find) -> bool: return o.room == f.room and o.t >= NEXT)):
				f.t = 0
				Sfx.play("unlock", -9.0, 1.15)
		if f.t >= 0:
			_opens(f)
		f.wait = maxi(f.wait - 1, 0)
		if f.up > 14 and f.wait == 0 and absf(d.x) < NEAR and absf(d.y) < 1.6 and hero.state != Hero.S.DEAD and (at_hand == null or _rather(f, at_hand)):
			at_hand = f
	ports.tick()
	if ports.at_hand or ports.busy():                          # one thing at a time: what she stands in comes before what stands beside it
		at_hand = null
	_board()


## Of two that she could reach the one she has not taken anything from yet, or else the nearer one.
func _rather(f: Find, than: Find) -> bool:
	return absf(game.hero.pos.x - f.at.x) < absf(game.hero.pos.x - than.at.x) if f.taken == than.taken else than.taken


func _opens(f: Find) -> void:
	f.t += 1
	var k := f.t - SNAP
	if k < 0:
		var down := 0.10 * f.t / SNAP
		f.piece[4] = Vector3(1.0 + down * 0.35, 1.0 - down, 1.0)
		return
	if k == 0:
		f.piece[0] = "case_open"
		Sfx.play("clack", -5.0, 0.85)
		game.fx.puff(f.at + Vector2(-1.3, -0.1), 0.13, Vector2(-0.05, -0.008))
		game.fx.puff(f.at + Vector2(1.3, -0.1), 0.13, Vector2(0.05, -0.008))
	var spring := 0.20 * exp(-k / 4.5) * cos(k * 0.85)
	f.piece[4] = Vector3(1.0 - spring * 0.30, 1.0 + spring, 1.0)
	f.up += 1


## Where the weapon of this case is now: over the case, and it breathes a little.
func floats(f: Find, part := 0.0) -> Vector2:
	var t := f.up + part
	var rise := 1.0 - pow(1.0 - clampf(t / 20.0, 0.0, 1.0), 3.0)
	rise += 0.10 * sin(clampf(t / 26.0, 0.0, 1.0) * PI)
	return f.at + Vector2(0, -lerpf(0.55, FLOATS, rise) + 0.055 * sin(t * 0.055))


## The player's hands: what lies in the case at hand is taken with a key of its own, and the same key uses the teleporter she stands in. It is
## a key that shoots elsewhere, but never beside one of them, and the button on a phone never does.
func hands(pad: Pad) -> void:
	if ports.choosing:                                         # time stands still while the map is open
		ports.asks(pad)
		grip = pad.take_held
		pad.clear()
		game.frozen = maxi(game.frozen, 2)
		return
	if ports.quiet > 0:
		ports.quiet -= 1
		grip = pad.take_held                                   # and a key that goes down now does not shoot later
		pad.clear()
		return
	if pad.take and ports.usable() and not rides():
		ports.use()
		grip = true
		if ports.choosing:                                     # and what else was pressed in this tick does not happen
			pad.clear()
			game.frozen = maxi(game.frozen, 2)
	elif pad.take and at_hand:
		take()
		grip = true
	elif pad.take and (Pad.holding == "touch" or beside(game.hero.pos)):
		grip = true
	if grip:
		pad.shoot = false
		pad.shoot_held = false
		grip = pad.take_held


## Is there a case or a teleporter close by?
func beside(at: Vector2) -> bool:
	var close := func(p: Vector2) -> bool: return absf(at.x - p.x) < SEES and absf(at.y - p.y) < 1.6
	return finds.any(func(f: Find) -> bool: return close.call(f.at)) or ports.all.any(func(p: Ports.Port) -> bool: return close.call(p.at))


## They change places: the weapon goes to her, and hers into the case.
func take() -> void:
	var f := at_hand
	var hero: Hero = game.hero
	var k := int(f.what.is_gun)
	var old: Arm = hero.coming[k] if hero.coming[k] else (hero.gun if f.what.is_gun else hero.sword)
	hero.take_up(f.what.name)
	game.hud.tell(f.what)
	game.note("takes %s and leaves %s" % [f.what.name, old.name if old else "nothing"])
	Sfx.play("mag_in" if f.what.is_gun else "draw", -5.0)
	game.fx.ring(floats(f), 0.9, Fx.FOAM, 0.9, 12)
	f.taken = true
	for o in finds:                                            # the one beside it as well: a second press changes nothing more
		o.wait = SWAP
	if old:
		_hold(f, old.name)
	at_hand = null                                             # once in a tick is enough


## Is this weapon in a case of the room she is in? Then its drawings are still needed.
func holds(n: String) -> bool:
	return finds.any(func(f: Find) -> bool: return f.room.index == game.here and f.what.name == n)


## She comes into a room of the district.
func enters(r: Room) -> void:
	var fresh := not been.has(r.index)
	been.get_or_add(r.index, Vector2(game.hero.pos.x, game.hero.pos.x))
	for f in finds:
		if f.room != r:
			_let_go(f.what)
	if not fresh or r.crossing or r.role in ["find", "train"]:
		return
	places += 1
	game.farthest = maxi(game.farthest, places - 1)
	game.best = maxi(game.best, game.farthest)
	if places > 1 and (places - 1) % Run.PART == 0:
		game._rest()


## A touch of the screen: on what she stands before, it takes that. A mouse only counts on the open map.
func tapped(at: Vector2, finger := true) -> void:
	if ports.choosing:
		ports.tapped(at, finger)
	elif not finger:
		return
	elif ports.usable() and Rect2(game.on_screen(ports.at_hand.at) + Vector2(-190, -500 - Hud.LIFT), Vector2(380, 520 + Hud.LIFT)).has_point(at):
		ports.use()
	elif at_hand and Rect2(game.on_screen(at_hand.at) + Vector2(-190, -360 - Hud.LIFT), Vector2(380, 380 + Hud.LIFT)).has_point(at):
		take()


# ------------------------------------------------------------------ the train
func rides() -> bool:
	return gone >= 0


func _board() -> void:
	var hero: Hero = game.hero
	var r: Room = game.level.rooms[game.here]
	if r.role != "train" or not r.data.has("train"):
		stands = 0
		return
	if gone < 0:
		var x := hero.pos.x - r.at.x
		stands = stands + 1 if hero.grounded and x > float(r.data.train[0]) and x < float(r.data.train[1]) and hero.state != Hero.S.DEAD else 0
		if stands > BOARD:
			gone = 0
			game.note("the doors shut behind her")
			Sfx.play("shut", -3.0, 0.8)
		return
	gone += 1
	if gone == ROLLS:
		game.kick(Vector2(0.10, 0.02))
		Sfx.play("clank", -8.0, 0.7)
	if gone > ROLLS:
		Sfx.hold("rumble", -15.0, 0.8 + minf((gone - ROLLS) * 0.012, 0.9))
	if gone == DARK:
		game.hud.close_iris()
	if gone >= ON and game.ending == 0 and opens_next(true):   # unless somebody wants to begin again
		game.run.legs += 1
		game.start(true)


## The places of the next district are opened while the picture is dark, one in every tick. Each of them takes a moment, and while she still ran
## about the picture would stand still for it. Says whether all of them are open.
func opens_next(by_train: bool) -> bool:
	if not looked:
		looked = true
		ahead = game.run.needs(game.next_dice(by_train))
	elif not ahead.is_empty():
		var q: Array = ahead.pop_front()
		game.scenery.prepare(q[0], q[1])
	return ahead.is_empty()


## The train pulls away with her: she stands in it.
func carry() -> void:
	var hero: Hero = game.hero
	var r: Room = game.level.rooms[game.here]
	var t := maxi(gone - ROLLS, 0)
	var to := PULL * t * t
	hero.carried_by(to - r.shift)
	r.shift = to


# ------------------------------------------------------------------ drawn on the sheet of the characters, behind them
func show_at(part: float, tint: Color) -> void:
	modulate = tint
	ports.show_at(tint)
	for f in finds:
		var there := f.up > 0
		var at := floats(f, part) * Art.CELL
		var big := minf((f.up + part) / 9.0, 1.0)
		big = big * (1.0 + 0.28 * sin(minf(big, 1.0) * PI))
		for i in f.pics.size():
			var p := f.pics[i]
			p.visible = there
			if not there:
				continue
			var k := _long(p) * Art.CELL / p.texture.get_width() * big
			p.position = at
			p.scale = Vector2(k, k)
			p.rotation = -0.20 if f.pics.size() == 1 else (-0.62 if i == 0 else 0.62)
			p.flip_h = i == 1


## Draws once, unseen, what only a find needs: see Main._warm_up.
func warm_up() -> void:
	var p := Sprite2D.new()
	p.texture = Art.picture("res://art/arms/katana_shut.png")
	p.material = look
	p.self_modulate = Color(1, 1, 1, 0.004)
	p.position = game.hero.pos * Art.CELL
	add_child(p)
	get_tree().create_timer(1.0).timeout.connect(p.queue_free)
