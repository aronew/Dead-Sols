class_name Bench
extends Node2D
## The smith's workbench on the train platform of a district (Road, art/blender/bench.py). It has two spots, one for her sword and one for her gun. What she carries hangs over its
## bed in the light as long as she is near, with what it becomes and the price. She pays, and then he has it (Hero.lent): the hammer or the press comes down
## on it once, a hard light runs along it and leaves the new edge behind (Edge), and it flies back into her hand, wherever she is by then. She never has to
## wait: she holds the other one meanwhile, and if she reaches for this one it is hers at once. How far a weapon has been worked on belongs to that very thing
## (Arm.plus, and Find.plus as long as it lies in a case); how much harder it hits then stands in Arm.HARDER.
##
## A room has one when its file says where the two spots are: "bench": {"sword": [column, row], "gun": [column, row]}.

const SEES := 3.0                     ## so close to a spot what she carries comes up over it,
const NEAR := 2.05                    ## and so close she can have it made stronger. The two spots are 4 cells apart
const DEEP := 1.90                    ## so far behind her the weapon lies, in cells. These four are the ones of art/blender/bench.py
const BED := 2.24                     ## how high,
const RAM := 2.96                     ## and how high the lower side of the hammer and of the press is while they wait
const UP := 0.13                      ## so much over the bed a weapon hangs while she looks at it
const RISES := 0.16                   ## and so much over it the light runs along it: the bed does not hide its edge

const LAID := 5                       ## ticks until it lies on the bed. Then the hammer goes back a little,
const FALLS := 11                     ## and falls,
const HIT := 14                       ## and hits. For
const WHITE := 3                      ## ticks the weapon is nothing but light.
const SHINE := 13                     ## So long a hard light runs over it, from the hilt to the tip, and what it leaves behind
const OFF := 45                       ## is seen for 15 ticks before it sets off,
const HERS := 56                      ## and here she has it
const BACK := 64                      ## and the hammer hangs where it hung
const WAIT := 50                      ## so long after that a key pressed twice does nothing
const POURS := 5.0                    ## for so many ticks one plate of gold after the other leaves her,
const LANDS := 5.0                    ## and each of them is on the bed after so many. There they lie until the hammer falls on them

const PRICE := [300, 600]             ## for + and for ++
const BARE := {"katana": "katana_bare", "long": "long_bare", "whip": "whip_shut"}      ## out of its sheath, or no light could run over it: such a picture of it
const LOOK := preload("res://src/bench.gdshader")

var pour := Node2D.new()              ## the gold on its way to the bed, and on it

class Spot:
	var room: Room
	var at := Vector2.ZERO            ## where she stands, on the floor
	var gun := false
	var piece: Array                  ## the hammer, or the press, among the pieces of its room
	var row := 0.0                    ## and the row in which it hangs
	var sunk := 0.0                   ## and how far it has come down
	var up := 0.0                     ## how far the weapon has come up over the bed: 0 not at all, 1 it is there
	var here := 0                     ## ticks it has been there
	var what: Arm                     ## which one it is
	var now := 0                      ## and how it looks: 0, 1 for +, 2 for ++. While he works on it that is still the way it was
	var t := -1                       ## ticks since she has paid. -1: nothing goes on
	var gone := false                 ## she has it again already
	var wait := 0
	var no := 0.0                     ## it shakes its head: she has too little
	var pics: Array[Sprite2D] = []
	var gold: Array = []              ## what she has just paid: [on which tick it leaves her, from where, over which side, where on the bed it lies then]
	var star: Fx.Bit                  ## the glint on its point when she has it
	var says := []                    ## the words over it: a name, what it does, and the last line (Hud.ground)
	var words := Rect2()              ## and where they stand on the screen

var game: Node
var spots: Array[Spot] = []
var at_hand: Spot = null              ## the one she stands at


func _ready() -> void:
	pour.material = ShaderMaterial.new()
	(pour.material as ShaderMaterial).shader = InkSprite.SHADER
	pour.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	pour.draw.connect(_draw_gold)
	add_child(pour)


## Another district. What the smith still had is hers.
func begin() -> void:
	game.hero.has_back()
	for s in spots:
		_wipe(s)
	spots.clear()
	at_hand = null
	for r: Room in game.level.rooms:
		_stands_in(r)


func _stands_in(r: Room) -> void:
	if not r.data.has("bench"):
		return
	for k: String in ["sword", "gun"]:
		var q: Array = r.data.bench[k].duplicate()
		if r.data.get("turned", false):
			q[0] = r.w - float(q[0])
		var s := Spot.new()
		s.room = r
		s.at = r.out(float(q[0]), float(q[1]))
		s.gun = k == "gun"
		s.row = float(q[1])
		s.piece = ["bench_press" if s.gun else "bench_hammer", s.row, float(q[0]), -1, Vector3.ONE]
		r.pieces.append(s.piece)
		spots.append(s)


## What moves in such a room, for Run.scenes.
static func scenes(r: Room) -> Array:
	return [["bench_hammer"], ["bench_press"]] if r.data.has("bench") else []


## What the next step costs. 0: there is none.
func price(s: Spot) -> int:
	return PRICE[s.what.plus] if s.what and s.what.plus < PRICE.size() else 0


# ------------------------------------------------------------------ every tick, before she takes hers
func tick() -> void:
	at_hand = null
	var hero: Hero = game.hero
	for s in spots:
		var d := hero.pos - s.at
		var here: bool = s.room.index == game.here and hero.state != Hero.S.DEAD and absf(d.y) < 1.6
		var mine := hero.carries(s.gun)
		s.wait = maxi(s.wait - 1, 0)
		s.no = maxf(s.no - 0.034, 0.0)
		if s.t >= 0:
			_works(s)
			continue
		if (s.what != mine or s.now != Edge.of(mine)) and (s.up == 0.0 or s.what == null):
			_holds(s, mine)
		var near := here and s.what == mine and mine != null and s.wait < WAIT - 34 and spots.any(func(o: Spot) -> bool: return o.room == s.room and absf(hero.pos.x - o.at.x) < SEES)
		s.up = move_toward(s.up, 1.0 if near else 0.0, 0.085)
		s.here = s.here + 1 if s.up > 0.0 else 0
		if near and s.up == 1.0 and s.wait == 0 and absf(d.x) < NEAR and (at_hand == null or absf(d.x) < absf(hero.pos.x - at_hand.at.x)):
			at_hand = s
	if game.road.ports.at_hand or game.road.ports.busy():      # one thing at a time: what she stands in comes before what stands beside it
		at_hand = null


## Is she close to one of the two spots? Then the key that pays does not shoot.
func beside(at: Vector2) -> bool:
	return spots.any(func(s: Spot) -> bool: return absf(at.x - s.at.x) < NEAR and absf(at.y - s.at.y) < 1.6)


func take() -> void:
	var s := at_hand
	var sum := price(s)
	if sum == 0:
		return
	var gold: Gold = game.road.gold
	_offers(s)                                                 # they may not have been drawn yet: she can pay in the very tick in which it is offered
	if not gold.purse.pays(sum):
		gold.too_little()
		s.no = 1.0
		return
	game.hero.has_back()                                       # he has the other one still: that is hers now, and he takes this one
	var n := clampi(sum / 30, 8, 14)
	s.gold.clear()
	for i in n:
		s.gold.append([POURS * i / n, game.hero.pos + Gold.HEART, (1.0 if i % 2 else -1.0) * (0.55 + 0.17 * (i * 3 % 5)), -0.48 + 0.96 * fposmod(0.1 + i * 0.618, 1.0)])
	s.what.plus += 1                                           # paid is paid, whatever she does now
	game.hero.lends(s.what)
	s.t = 0
	s.gone = false
	s.wait = WAIT + HERS
	at_hand = null
	game.note("pays %d for the %s and has %d left" % [sum, Arm.named(s.what, s.what.plus), gold.purse.has])


## One tick of the work.
func _works(s: Spot) -> void:
	s.t += 1
	var hero: Hero = game.hero
	if not s.gone and hero.lent != s.what:                     # she has reached for it: it is hers at once
		s.gone = true
		_hers_again(s)
	for i in s.gold.size():
		if i % 2 == 0 and s.t == ceili(s.gold[i][0] + LANDS):
			game.road.gold._sound("gold", -17.0, Gold._pitch(10 - i / 2))      # what she pays goes down
	if s.t == HIT:
		s.gold.clear()
	if s.t == LAID and not s.gone:
		Sfx.play("clamp", -9.0, 1.1)
	if s.t == HIT and not s.gone:
		var on := _on_sheet(s.at.x, _top(s))
		game.kick(Vector2(0, 0.06))
		game.fx.star(on, 0.62)
		game.fx.sparks(on, 1.0, 5, 0.30)
		game.fx.sparks(on, -1.0, 5, 0.30)
		Sfx.play("anvil", -3.0, 0.92 if s.gun else 1.0)
	if s.t == HIT + WHITE and not s.gone:
		_holds(s, s.what)
		_light(s, 0.0, 0.001)
		for p in s.pics:
			(p.material as ShaderMaterial).set_shader_parameter("before", s.what.plus - 1)
	if s.t == OFF and not s.gone:
		Sfx.play("swing1", -15.0, 1.5)
	if s.t == HERS and not s.gone:
		s.gone = true
		hero.has_back()
		_hers_again(s)
	s.sunk = s.sunk * 0.84 if s.gone and s.t <= HERS else _down(s, s.t)
	s.piece[1] = s.row + s.sunk
	if s.t >= BACK:
		s.t = -1
		s.up = 0.0
		s.here = 0
		_holds(s, hero.carries(s.gun))                         # as it is now, when it comes up again


## It is in her hand, or on her back.
func _hers_again(s: Spot) -> void:
	if s.what != game.hero.sword and s.what != game.hero.gun:  # or she has given it away for another one meanwhile
		return
	game.hud.arms_shown[int(s.gun)] = 1.0
	Sfx.play("ting", -4.0, 1.0)
	s.star = game.fx._bit("glint", game.hero.pos + Gold.HEART, 11, 0.36, Fx.FOAM)


## How far the hammer has come down on this tick. It goes back a little first.
func _down(s: Spot, t: float) -> float:
	var far := RAM - _top(s)
	if t < LAID or t >= BACK:
		return 0.0
	if t < FALLS:
		return -0.08 * sin(clampf((t - LAID) / (FALLS - LAID), 0.0, 1.0) * PI * 0.5)
	if t < HIT:
		return lerpf(-0.08, far, pow((t - FALLS) / (HIT - FALLS), 2.0))
	if t < HIT + WHITE:
		return far
	return far * (1.0 - smoothstep(0.0, 1.0, (t - HIT - WHITE) / (BACK - HIT - WHITE - 14)))


# ------------------------------------------------------------------ what lies there
## This weapon lies on the bed now, as it looks now.
func _holds(s: Spot, a: Arm) -> void:
	_wipe(s)
	s.what = a
	if a == null:
		return
	s.now = a.plus
	var n: String = BARE.get(a.name, a.name)
	for i in 2 if a.name == "twin" else 1:
		var p := Sprite2D.new()
		p.texture = Art.picture("res://art/arms/%s.png" % n)
		p.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		p.material = lit(n, s.now, s.gun)
		p.visible = false
		p.flip_h = i == 1
		p.set_meta("grip", _grip(n))
		add_child(p)
		s.pics.append(p)
	move_child(pour, -1)


const PX := 288.0                     ## pixels of such a picture in one cell

## Where the grip is in this picture of res://art/arms.
static func _grip(n: String) -> Vector2:
	var q: Array = Art.read_json("res://art/arms/arms.json")[n].grip
	return Vector2(q[0], q[1])


## How such a picture looks by itself, here or over a case (Cases): a pale rim around it, and the light of its edge.
static func lit(n: String, plus: int, gun: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = LOOK
	m.set_shader_parameter("wide", 13.0 if gun else 8.0)       # a thin blade with a broad rim is only a bar
	m.set_shader_parameter("room", 50.0 if plus > 1 else 0.0)
	m.set_shader_parameter("shade", 0.0 if gun or plus else 1.0)
	Edge.colours(m, plus, Edge.kind(n))
	Edge.alone(m, n.trim_suffix("_bare"), Art.picture("res://art/arms/%s.png" % n).get_size(), _grip(n), PX, 1.8)
	m.set_shader_parameter("band", 1.0 if plus else 0.0)
	return m


func _wipe(s: Spot) -> void:
	for p in s.pics:
		p.queue_free()
	s.pics.clear()


## How long it is drawn, in cells: the small ones larger than they are, as over a case.
static func _long(p: Sprite2D) -> float:
	return clampf(p.texture.get_width() / PX * 1.15 + 0.5, 1.45, 2.6)


static func _tall(p: Sprite2D) -> float:
	return _long(p) * p.texture.get_height() / p.texture.get_width()


## The height of its middle when it lies on the bed: a sword lies on its edge, and the grip of a gun hangs down between the two forks.
func _lies(s: Spot) -> float:
	return BED + (0.04 if s.gun else maxf(_tall(s.pics[0]) * 0.42, 0.06)) if s.pics else BED


func _top(s: Spot) -> float:
	return minf(_lies(s) + _tall(s.pics[0]) * 0.46, RAM - 0.12) if s.pics else BED


## How it will lie in her hand in what she is doing right now: from cells of the weapon (0 its grip, x on to its tip, y up) to cells of the world. k: the
## first or the second one of two. feet: where she is.
func _in_hand(a: Arm, k: int, feet: Vector2) -> Transform2D:
	var hero: Hero = game.hero
	var how := Transform2D(Vector2(0.5, 0.0), Vector2(0.0, -0.5), Vector2(0, -1.05))
	var clips: Dictionary = Art.sets.get(a.art, {})
	var n := hero._doing()
	if not clips.has(n):
		n = "idle"
	var rows: Array = Edge.spec.sets.get(a.art, {}).get(n, [])
	if clips.has(n):
		var clip: Art.Clip = clips[n]
		var at := hero.sprite.time % maxi(clip.total, 1) if clip.loop else mini(hero.sprite.time, clip.total - 1)
		var i := 0
		while i < clip.frames.size() - 1 and at >= clip.frames[i].ticks:
			at -= clip.frames[i].ticks
			i += 1
		if i < rows.size() and rows[i].size() > 1:
			var q: Array = rows[i][mini(1 + k, rows[i].size() - 1)]
			how = Transform2D(Vector2(q[1], q[4]), Vector2(q[2], q[5]), Vector2(q[3], q[6]))
	for j in 3:
		how[j].x *= hero.dir
	how.origin += feet
	return how


# ------------------------------------------------------------------ drawn on the sheet of the characters, behind them
var _mid := Vector2.ZERO              ## the middle of the picture. What lies deeper in it is smaller and nearer to that middle

## Where something at this depth is seen on the sheet of the characters.
func _on_sheet(x: float, height: float) -> Vector2:
	var row: float = game.ground_y if spots.is_empty() else spots[0].at.y
	return _mid + (Vector2(x, row - height) - _mid) * Scenery.FAR / (Scenery.FAR + DEEP)


func _light(s: Spot, white: float, band: float) -> void:
	for p in s.pics:
		var m := p.material as ShaderMaterial
		m.set_shader_parameter("white", white)
		m.set_shader_parameter("band", band)
		m.set_shader_parameter("shade", 1.0)


## It fans out on both sides of her, falls onto the bed and lies there.
func _draw_gold() -> void:
	var gold: Gold = game.road.gold
	var far := Scenery.FAR / (Scenery.FAR + DEEP)
	for s in spots:
		for i in s.gold.size():
			var q: Array = s.gold[i]
			var u: float = (s.t + _part - q[0]) / LANDS
			var to := _on_sheet(s.at.x + q[3], BED)
			if u >= 1.0:
				gold._put(pour, to * Art.CELL - Vector2(0, 6), 0.0, Vector2(far, far), Gold.LIES + i % 4, 0)
			elif u > 0.0:
				u = u * (0.55 + 0.45 * u)
				var from: Vector2 = q[1]
				var over := Vector2(lerpf(from.x, to.x, 0.5) + q[2], to.y - 0.25)
				var way := (over - from).lerp(to - over, u)
				gold._put(pour, (from.lerp(over, u)).lerp(over.lerp(to, u), u) * Art.CELL, way.angle(), Vector2(1.35, 0.92), Gold.FLIES, 0)
	pour.draw_set_transform(Vector2.ZERO)

var _part := 0.0


func show_at(part: float, tint: Color, seen: Rect2) -> void:
	_part = part
	_mid = seen.get_center()
	var own := tint.lerp(Color.WHITE, Gold.OWN)                 # it keeps its colour, as all of it does
	pour.modulate = Color(own.r / tint.r, own.g / tint.g, own.b / tint.b)
	pour.queue_redraw()
	var hero: Hero = game.hero
	var far := Scenery.FAR / (Scenery.FAR + DEEP)
	var feet := hero.last.lerp(hero.pos, part)
	for s in spots:
		if s.star:                                             # it goes with the point of the blade, or with the muzzle
			var chain: Variant = hero.arm.get("chain_")
			if hero.arm == s.what and (chain or hero.sprite.frame().at.has("light")) and s.star.t < s.star.life:
				s.star.pos = (chain as Chain).tip() if chain else feet + hero.sprite.anchor("light")
			else:
				game.fx.bits.erase(s.star)
				s.star = null
		var on_it: bool = s.t < 0 or (not s.gone and hero.lent == s.what)
		var there := (s.up > 0.0 or s.t >= 0) and on_it and not s.pics.is_empty()
		for p in s.pics:
			p.visible = there
		if not there:
			continue
		var t := s.t + part if s.t >= 0 else -1.0
		var e := 1.0 - pow(1.0 - s.up, 3.0)
		var big := far * e * (1.0 + 0.22 * sin(e * PI)) if t < 0.0 else far
		var lies := _lies(s)
		var hangs := lies + UP + 0.028 * sin(s.here * 0.055)
		var at := _on_sheet(s.at.x, lerpf(BED - 0.25, hangs, e))
		var flies := 0.0
		if t >= 0.0:
			var down := pow(clampf(t / LAID, 0.0, 1.0), 2.0)
			var again := smoothstep(0.0, 1.0, clampf((t - HIT - WHITE) / 14.0, 0.0, 1.0))
			at = _on_sheet(s.at.x, lerpf(hangs, lies, down * (1.0 - again)) + (RISES - UP) * again)
			flies = clampf((t - OFF) / (HERS - OFF), 0.0, 1.0)
			flies = flies * flies * (1.6 - 0.6 * flies)
			var k := s.t - HIT
			if k >= 0:
				_light(s, 1.0 if k < WHITE else 0.0, clampf((t - HIT - WHITE) / SHINE, 0.002, 1.0) if k >= WHITE else 0.0)
		var cross := 1.0 if t < 0.0 else 1.0 - clampf(t / LAID, 0.0, 1.0)     # two of them hang crossed, and lie side by side
		for i in s.pics.size():
			var p := s.pics[i]
			var k := _long(p) * Art.CELL / p.texture.get_width() * big
			var side := 0.0 if s.pics.size() == 1 else (-1.0 if i == 0 else 1.0)
			p.position = (at + Vector2(0, side * 0.09 * (1.0 - cross))) * Art.CELL
			p.scale = Vector2(k, k)
			p.rotation = side * 0.42 * cross
			if flies > 0.0:                                    # into her hand, in a curve, and it arrives as it lies there
				var how := _in_hand(s.what, i, feet)
				var g: Vector2 = p.get_meta("grip")
				var mid := (p.texture.get_size() * 0.5 - g) / PX
				var to := how * Vector2(mid.x, -mid.y)
				var over := signf(how.x.cross(-how.y))
				var u := (t - OFF) / (HERS - OFF)               # it turns once round itself. In the middle of that it is fastest, and there it comes to lie the other way
				var size := lerpf(k, how.x.length() * Art.CELL / PX, flies)      # round, if it has to: thinner than it is it never gets
				p.visible = at.distance_to(to) < 14.0          # she has taken a teleporter: it is simply hers
				p.position = (p.position / Art.CELL).lerp(to, flies) * Art.CELL + Vector2(0, -0.70 * sin(flies * PI)) * Art.CELL
				p.rotation = lerp_angle(p.rotation, how.x.angle(), flies) + TAU * smoothstep(0.0, 1.0, u) * (1.0 if to.x >= at.x else -1.0)
				p.scale = Vector2(size, size * (over if u > 0.5 else 1.0))
				(p.material as ShaderMaterial).set_shader_parameter("coarse", lerpf(1.8, 1.0, flies))


# ------------------------------------------------------------------ and what is written there
## What her weapon becomes, how much harder it hits, and the price. The price alone over the other spot.
func tells(on: Hud) -> void:
	for s in spots:
		if s.what == null or s.room.index != game.here:
			continue
		var e := clampf(s.here / 12.0 - 0.6, 0.0, 1.0) * s.up if s.t < 0 else clampf(1.0 - s.t / 5.0, 0.0, 1.0)
		if e <= 0.0:
			continue
		var at := Vector2(game.on_screen(_on_sheet(s.at.x, 0.0)).x, game.on_screen(s.at).y)      # over the weapon, which lies deeper in the picture than she stands
		var sum := price(s)
		if s == at_hand or s.t >= 0:
			_says(on, at, s, e)
		elif sum > 0:
			on.tag(Vector2(at.x, game.on_screen(_on_sheet(s.at.x, BED - 0.62)).y), sum, e)


func _says(on: Hud, at: Vector2, s: Spot, e: float) -> void:
	if s.t < 0:                                                # once she has paid they go as they were
		_offers(s)
	if Pad.holding == "touch":
		at.y -= Hud.LIFT
	s.words = on.ground(at, s.says[0], s.says[1], s.says[2])
	s.words.position.x += sin(s.no * TAU * 1.5) * 16.0 * s.no
	on.offer(s.words, s.says[0], s.says[1], s.says[2], e)


func _offers(s: Spot) -> void:
	var sum := price(s)
	s.says = [Arm.named(s.what, mini(s.what.plus + 1, PRICE.size())), hits(s.what.plus + 1) if sum else "as strong as it gets", game.hud.cost(sum, "upgrade") if sum else []]


## How much harder it hits. With the second step it says that the first one is in it: nobody pays 600 for 40 on top of the 20 he has.
static func hits(to: int) -> String:
	var more := func(i: int) -> int: return roundi((Arm.HARDER[i] - 1.0) * 100.0)
	return "hits %d%% harder" % more.call(to) + (", up from %d%%" % more.call(to - 1) if to > 1 else "")
