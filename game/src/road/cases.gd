class_name Cases
extends Node2D
## Cases with a weapon in them. A case opens by itself when she comes near. She takes what floats over it, and leaves her own in its place.
## In a district they are one of the things a Road looks after; elsewhere they are only there when a room hides one (secret.gd, den.gd).
## Those of a road cost gold, and of two that stand side by side she gets one: the other shuts. What is hidden costs nothing.

const SEES := 3.4                     ## so close to a case it opens,
const NEXT := 12                      ## and so many ticks after it the one beside it opens too, or whoever runs in is past that before it is open
const NEAR := 3.2                     ## so close she can take what is in it: the words come with the lid,
const DEEP := 4.0                     ## or so close, in a den: she comes in sliding, and does not stop before the wall behind the case
const SNAP := 5                       ## ticks the lid is pressed down before it flies open
const MOUTH := 0.62                   ## how high over the floor its opening is: her gold goes in there
const SWAP := 50                      ## so long after a swap it lets go of nothing, so that a key pressed twice does not take her own weapon back
const FLOATS := 2.28                  ## how high over the floor the weapon stands in the air
const LOOKS := 24                     ## in a hidden room she first has a look round, so many ticks,
const HIDDEN := 2.1                   ## and it opens when she comes this close
const TOUCH := 2.0                    ## and there it tells what it is when she stands at it, or at the wall behind it
const PICTURE := Hud.PICTURE
const CLEAR := 1.5                    ## on a phone so much of the picture stays free of the buttons right of its middle,
const AHEAD := Vector2(9.0, 5.0)      ## all of it when she is as close as the second, nothing yet when she is as far as the first
const SINKS := 12                     ## ticks in which a weapon sinks back into its case before the lid falls shut over it
const DIM := Color(0.60, 0.64, 0.66)  ## what she cannot pay stands in the shade

class Find:
	var room: Room
	var at := Vector2.ZERO            ## the middle of the case, on the floor
	var what: Arm                     ## the weapon in it, to read from only: it is the same for all of its name (Arm.known).
	var plus := 0                     ## How far the smith has worked on this very one: that belongs to the thing, wherever it lies
	var price := 0                    ## what it costs. 0: nothing,
	var hers := false                 ## or what lies there is hers already
	var other: Find                   ## the case beside it: she gets one of the two
	var shut := -1                    ## ticks since she took the other one, and this one shut. -1: it has not
	var no := 0.0                     ## it shakes its head: she has too little
	var piece: Array                  ## the case among the pieces of its room
	var t := -1                       ## ticks since it began to open. -1: it is shut
	var up := 0                       ## ticks since this weapon came up out of it. Below 0: not yet
	var wait := 0                     ## and how long it still keeps it
	var taken := false                ## there is nothing left to find in it: she has taken something from it, or from the one beside it
	var higher := 0.0                 ## the words stand so much higher: where the ceiling is low they would cover the room
	var near := NEAR                  ## how close she has to be to take it
	var hidden := false               ## it stands in a room nobody has shown her (secret.gd)
	var pics: Array[Sprite2D] = []

var game: Node
var rng := RandomNumberGenerator.new()
var finds: Array[Find] = []
var at_hand: Find = null              ## what she can take right now
var grip := false                     ## the key that took something is still down: it does not shoot as well
var look: ShaderMaterial


func _init() -> void:
	look = ShaderMaterial.new()
	look.shader = load("res://src/road/find.gdshader")


## No case stands anywhere.
func empty() -> void:
	for f in finds:
		_forget(f)
	finds.clear()
	at_hand = null


## The swords and the guns there are for her (Shop) and she does not carry, each in an order of its own.
func _bags() -> Array:
	var hero: Hero = game.hero
	var mine := [hero.sword.name, hero.gun.name if hero.gun else ""]
	return [Arm.SWORDS, Arm.GUNS].map(func(all: Array) -> Array: return _mixed(Shop.weapons(all).filter(func(n: String) -> bool: return not n in mine)))


## One case in a room of this room that is shut off from it (secret.gd, den.gd), with a weapon that lies nowhere else yet, or with any if there is no such
## weapon. at: its column and row, as in the room file. hidden: nobody has shown her that room.
func hide_in(r: Room, at: Array, hidden := false) -> void:
	var there := finds.map(func(f: Find) -> String: return f.what.name)
	var bag: Array = _bags().reduce(func(a: Array, b: Array) -> Array: return a + b, [])
	var new := bag.filter(func(n: String) -> bool: return not n in there)
	_put(r, float(at[0]), float(at[1]), _mixed(new if new else bag), _higher(at))
	finds[-1].hidden = hidden
	finds[-1].near = TOUCH if hidden else DEEP


## The third number of a find in a room file.
static func _higher(at: Array) -> float:
	return float(at[2]) if at.size() > 2 else 0.0


## She has left these rooms behind her, and what stood in them.
func forget(before: int) -> void:
	for f in finds.filter(func(o: Find) -> bool: return o.room.index < before):
		_forget(f)
	finds = finds.filter(func(o: Find) -> bool: return o.room.index >= before)


func _mixed(a: Array) -> Array:
	for i in range(a.size() - 1, 0, -1):
		var k := rng.randi_range(0, i)
		var x: Variant = a[i]
		a[i] = a[k]
		a[k] = x
	return a


## Puts the last weapon of this bag into a case on the floor of this row. higher: so much higher stand the words over it.
func _put(r: Room, x: float, row: float, bag: Array, higher := 0.0) -> void:
	if bag.is_empty():
		return
	var f := Find.new()
	f.room = r
	f.at = r.out(x, row)
	f.higher = higher
	f.piece = ["case", row, x, -1, Vector3.ONE]
	r.pieces.append(f.piece)
	finds.append(f)
	_hold(f, bag.pop_back())


## This weapon is in the case now. plus: how far it has been worked on.
func _hold(f: Find, n: String, plus := 0) -> void:
	f.what = Arm.known(n)
	f.plus = plus
	f.up = 0
	for p in f.pics:
		p.queue_free()
	f.pics.clear()
	for i in 2 if n == "twin" else 1:
		var p := Sprite2D.new()
		p.texture = Art.picture("res://art/arms/%s.png" % PICTURE.get(n, n))
		p.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		p.material = Edge.lit(PICTURE.get(n, n), plus, f.what.is_gun) if plus else look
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
	for f in finds:
		var d := hero.pos - f.at
		f.no = maxf(f.no - 0.034, 0.0)
		if f.room.index == game.here and hero.state != Hero.S.DEAD and f.shut < 0:
			if Art.fetch(f.what.art) and f.plus:               # its drawings are read while she walks up to it, and where its light lies in them
				Edge.learns(f.what.art)
			if f.t < 0 and absf(d.y) < 2.6 and (_seen(f) and absf(d.x) < HIDDEN if f.hidden else absf(d.x) < SEES or finds.any(func(o: Find) -> bool: return o.room == f.room and o.t >= NEXT)):
				f.t = 0
				Sfx.play("unlock", -9.0, 1.15)
		if f.t >= 0:
			_opens(f)
		f.wait = maxi(f.wait - 1, 0)
		if f.up > 14 and f.wait == 0 and f.shut < 0 and absf(d.x) < f.near and absf(d.y) < 1.6 and hero.state != Hero.S.DEAD and (at_hand == null or _rather(f, at_hand)):
			at_hand = f


## The wall before a hidden room has been gone for a while.
func _seen(f: Find) -> bool:
	return game.secrets.any(func(q: Secret) -> bool: return q.room == f.room and q.bared >= LOOKS)


## Of two that she could reach the one she has not taken anything from yet, or else the nearer one.
func _rather(f: Find, than: Find) -> bool:
	return absf(game.hero.pos.x - f.at.x) < absf(game.hero.pos.x - than.at.x) if f.taken == than.taken else than.taken


func _opens(f: Find) -> void:
	if f.shut >= 0:
		_shuts(f)
		return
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
	if f.up == 0:                                              # the last of her gold is in
		game.fx._bit("glint", f.at + Vector2(0.9, -MOUTH - 0.1), 11, 0.40, Fx.FOAM)


## She has taken the other one of the two: the weapon sinks back into its case, and the lid falls shut.
func _shuts(f: Find) -> void:
	f.shut += 1
	f.up = maxi(22 - f.shut * 2, 0) if f.up > 0 else 0
	var k := f.shut - SINKS
	if k == 0:
		f.piece[0] = "case"
		Sfx.play("clack", -8.0, 0.7)
		game.fx.puff(f.at + Vector2(-1.3, -0.1), 0.10, Vector2(-0.04, -0.006))
		game.fx.puff(f.at + Vector2(1.3, -0.1), 0.10, Vector2(0.04, -0.006))
	if k >= 0:
		var spring := 0.13 * exp(-k / 4.0) * cos(k * 0.9)
		f.piece[4] = Vector3(1.0 + spring * 0.30, 1.0 - spring, 1.0)


## Where the weapon of this case is now: over the case, and it breathes a little.
func floats(f: Find, part := 0.0) -> Vector2:
	var t := f.up + part
	var rise := 1.0 - pow(1.0 - clampf(t / 20.0, 0.0, 1.0), 3.0)
	rise += 0.10 * sin(clampf(t / 26.0, 0.0, 1.0) * PI)
	return f.at + Vector2(0, -lerpf(0.55, FLOATS, rise) + 0.055 * sin(t * 0.055))


## On a phone the buttons lie over the right end of the picture, and a case in the last corner of a room would be under them:
## the picture goes on past the end of the room until it is not. x: where the picture would begin. wide: how many cells of it there are.
func clears(x: float, wide: float) -> float:
	if Pad.holding != "touch":
		return x
	var free: float = wide - SmallMap.buttons(game.hud) / 1080.0 * game.view.y - CLEAR
	var to := x
	for f in finds:
		var d: Vector2 = (game.hero.pos - f.at).abs()
		if not f.hidden and d.y < 4.0 and d.x < AHEAD.x:
			to = maxf(to, lerpf(x, f.at.x - free, smoothstep(AHEAD.x, AHEAD.y, d.x)))
	return to


## The player's hands: what lies in the case at hand is taken with a key of its own. It is a key that shoots elsewhere, but never beside a case,
## and the button on a phone never does.
func hands(pad: Pad) -> void:
	if pad.take and at_hand:
		take()
		grip = true
	elif pad.take and (Pad.holding == "touch" or beside(game.hero.pos)):
		grip = true
	_grips(pad)


func _grips(pad: Pad) -> void:
	if grip:
		pad.shoot = false
		pad.shoot_held = false
		grip = pad.take_held


static func _close(at: Vector2, p: Vector2) -> bool:
	return absf(at.x - p.x) < SEES and absf(at.y - p.y) < 1.6


## Is there a case close by?
func beside(at: Vector2) -> bool:
	return finds.any(func(f: Find) -> bool: return _close(at, f.at) or (absf(at.x - f.at.x) < f.near and absf(at.y - f.at.y) < 1.6))


## The one she carries of the same kind.
func _hers(a: Arm) -> Arm:
	return game.hero.carries(a.is_gun)


## She gets this weapon in another way: hers goes into the case where it lies, or it would be there twice.
func instead(n: String) -> void:
	for f in finds:
		var old := _hers(f.what)
		if f.what.name == n and old and old.name != n:
			_hold(f, old.name, old.plus)


## They change places: the weapon goes to her, and hers into the case, each as it is. If it costs something she pays first, and without enough gold nothing
## happens at all.
func take() -> void:
	var f := at_hand
	var hero: Hero = game.hero
	var old := _hers(f.what)
	var paid := f.price > 0
	if paid and not _pays(f):
		return
	var said := Arm.named(f.what, f.plus)
	hero.take_up(f.what.name, false, true, f.plus)
	if game.road:                                              # what is special about it she has just read over the case
		game.hud.say(said)
	else:
		game.hud.tell(f.what, f.plus)
	game.note("takes %s and leaves %s" % [said, Arm.named(old, old.plus) if old else "nothing"])
	Sfx.play("mag_in" if f.what.is_gun else "draw", -5.0)
	game.fx.ring(floats(f), 0.9, Fx.FOAM, 0.9, 12)
	f.taken = true
	f.hers = true
	for o in finds:                                            # the one beside it as well: a second press changes nothing more
		o.wait = SWAP
	if old:
		_hold(f, old.name, old.plus)
		if paid:                                               # first her gold goes in, and then her own comes up out of it
			f.up = -Gold.PAID
	at_hand = null                                             # once in a tick is enough


## Only in a district (Road). What she pays flies into the case, and the one beside it shuts for good.
func _pays(f: Find) -> bool:
	var gold: Gold = game.road.gold
	if not gold.purse.pays(f.price):
		f.no = 1.0
		gold.too_little()
		game.note("cannot pay the %s: %d of %d" % [f.what.name, gold.purse.has, f.price])
		return false
	gold.pay_out(f.at + Vector2(0, -MOUTH), f.price, 1.6)
	game.note("pays %d for the %s and has %d left" % [f.price, f.what.name, gold.purse.has])
	f.price = 0
	if f.other:
		f.other.shut = 0
		f.other.taken = true
	return true


## Is this weapon in a case of the room she is in? Then its drawings are still needed.
func holds(n: String) -> bool:
	return finds.any(func(f: Find) -> bool: return f.room.index == game.here and f.what.name == n)


## She comes into another room: what lies in the cases of the others need not be there to draw.
func enters(r: Room) -> void:
	for f in finds:
		if f.room != r:
			_let_go(f.what)


## A touch of the screen: on what she stands before, or on the words over it, it takes that. A mouse does nothing here.
func tapped(at: Vector2, finger := true) -> void:
	if finger and at_hand and Rect2(game.on_screen(at_hand.at) + Vector2(-190, -360), Vector2(380, 380)).merge(game.hud.ground_of(at_hand).grow(12.0)).has_point(at):
		take()


# ------------------------------------------------------------------ drawn on the sheet of the characters, behind them
## seen: what the picture shows, in cells.
func show_at(part: float, tint: Color, _view: Rect2) -> void:
	modulate = tint
	for f in finds:
		var there := f.up > 0
		var short: bool = f.price > 0 and f.shut < 0 and f.price > game.road.gold.purse.has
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
			p.self_modulate = DIM if short else Color.WHITE


## Draws once, unseen, what only a find needs: see Main._warm_up.
func warm_up() -> void:
	_once(look.shader)


func _once(what: Shader) -> void:
	var p := Sprite2D.new()
	p.texture = Art.picture("res://art/arms/katana_shut.png")
	p.material = ShaderMaterial.new()
	(p.material as ShaderMaterial).shader = what
	add_child(p)
	_unseen(p)


## In the picture, but so faint that nobody sees it, and gone after a second.
func _unseen(p: Node2D) -> void:
	p.self_modulate = Color(1, 1, 1, 0.004)
	p.position = game.hero.pos * Art.CELL
	get_tree().create_timer(1.0).timeout.connect(p.queue_free)
