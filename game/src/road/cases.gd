class_name Cases
extends Node2D
## Cases with a weapon in them. A case opens by itself when she comes near. She takes what floats over it, and leaves her own in its place.
## In a district they are one of the things a Road looks after; elsewhere they are only there when a room hides one (secret.gd, den.gd).

const SEES := 3.4                     ## so close to a case it opens,
const NEXT := 12                      ## and so many ticks after it the one beside it opens too, or whoever runs in is past that before it is open
const NEAR := 3.2                     ## so close she can take what is in it: the words come with the lid,
const DEEP := 4.0                     ## or so close, in a den: she comes in sliding, and does not stop before the wall behind the case
const SNAP := 5                       ## ticks the lid is pressed down before it flies open
const SWAP := 50                      ## so long after a swap it lets go of nothing, so that a key pressed twice does not take her own weapon back
const FLOATS := 2.28                  ## how high over the floor the weapon stands in the air
const LOOKS := 24                     ## in a hidden room she first has a look round, so many ticks,
const HIDDEN := 2.1                   ## and it opens when she comes this close
const TOUCH := 2.0                    ## and there it tells what it is when she stands at it, or at the wall behind it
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


## The swords and the guns she does not carry, each in an order of its own.
func _bags() -> Array:
	var hero: Hero = game.hero
	var mine := [hero.sword.name, hero.gun.name if hero.gun else ""]
	return [_mixed(Arm.SWORDS.filter(func(n: String) -> bool: return not n in mine)), _mixed(Arm.GUNS.filter(func(n: String) -> bool: return not n in mine))]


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
	for f in finds:
		var d := hero.pos - f.at
		if f.room.index == game.here and hero.state != Hero.S.DEAD:
			Art.fetch(f.what.art)                              # its drawings are read while she walks up to it
			if f.t < 0 and absf(d.y) < 2.6 and (_seen(f) and absf(d.x) < HIDDEN if f.hidden else absf(d.x) < SEES or finds.any(func(o: Find) -> bool: return o.room == f.room and o.t >= NEXT)):
				f.t = 0
				Sfx.play("unlock", -9.0, 1.15)
		if f.t >= 0:
			_opens(f)
		f.wait = maxi(f.wait - 1, 0)
		if f.up > 14 and f.wait == 0 and absf(d.x) < f.near and absf(d.y) < 1.6 and hero.state != Hero.S.DEAD and (at_hand == null or _rather(f, at_hand)):
			at_hand = f


## The wall before a hidden room has been gone for a while.
func _seen(f: Find) -> bool:
	return game.secrets.any(func(q: Secret) -> bool: return q.room == f.room and q.bared >= LOOKS)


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
	var hero: Hero = game.hero
	var next: Arm = hero.coming[int(a.is_gun)]
	return next if next else (hero.gun if a.is_gun else hero.sword)


## She gets this weapon in another way: hers goes into the case where it lies, or it would be there twice.
func instead(n: String) -> void:
	for f in finds:
		var old := _hers(f.what)
		if f.what.name == n and old and old.name != n:
			_hold(f, old.name)


## They change places: the weapon goes to her, and hers into the case.
func take() -> void:
	var f := at_hand
	var hero: Hero = game.hero
	var old := _hers(f.what)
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
func show_at(part: float, tint: Color) -> void:
	modulate = tint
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
