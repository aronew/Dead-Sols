class_name Road
extends Cases
## What a district has besides its places: cases with a weapon in them at the ends of its side ways, the gold to pay for them (Gold), teleporters (Ports), the
## smith on the train that comes after it (Forge), and the train at the end of its road, which takes her on to the next district. Only there when the run has a map (Run.layout,
## docs/district.md).

const APART := 2.7                    ## two cases of one find stand so far to each side of its middle
const PRICE := 200                    ## what a weapon costs that lies in one of them. What a room hides costs nothing (Cases.hide_in)

var been := {}                        ## the rooms she has been in since this district began: how far to the left and to the right
var plan := SmallMap.new()
var ports := Ports.new()
var gold := Gold.new()
var forge := Forge.new()              ## what the smith on the train does for her
var sols := Sols.new()                ## the sols and the plans,
var boiler := Boiler.new()            ## and what the engineer on the train builds for them
var pegs := Pegs.new()                ## the rack in the station, where she chooses what she begins with
var places := 0                       ## and how many places in this whole run: neither crossings nor the small rooms count


func _init() -> void:
	super()
	plan.road = self
	add_child(pegs)
	add_child(ports)
	add_child(forge)
	add_child(gold)
	add_child(sols)
	add_child(boiler)


## Once, when everything else is there.
func open() -> void:
	gold.open(game)
	sols.open(game)
	forge.open_for(game)
	boiler.open_for(game)
	pegs.open_for(game)
	Edge.read()


## A new district lies there. on: she has come by train and keeps what she carries.
func begin(seed_: int, on: bool) -> void:
	empty()
	been.clear()
	if not on:
		places = 0
	rng.seed = seed_
	var bags := _bags()
	var k := rng.randi_range(0, 1)
	for r: Room in game.level.rooms:
		if not r.data.has("find"):
			continue
		var x := float(r.data.find[0])
		var row := float(r.data.find[1])
		if r.data.get("big", false):
			var apart := float(r.data.find[3]) if r.data.find.size() > 3 else APART      # where there is less room for them, the map says how far
			for i in 2:
				_fills(bags, i)
				_put(r, x + (i * 2 - 1) * apart, row, bags[i], _higher(r.data.find))
			var two := finds.filter(func(f: Find) -> bool: return f.room == r)
			if two.size() == 2:
				two[0].other = two[1]
				two[1].other = two[0]
		else:
			if bags[1 - k].is_empty():
				_fills(bags, k)
			_put(r, x, row, bags[k] if not bags[k].is_empty() else bags[1 - k], _higher(r.data.find))
			k = 1 - k
	for f in finds:
		f.price = PRICE
	gold.begin(on, game.wealth)
	sols.begin(on, game.sols)
	forge.begin()
	boiler.begin()
	pegs.begin(on)
	ports.game = game
	ports.begin()
	plan.measure()


## As long as Momo has not built her the others there are only a few kinds, fewer than cases on some maps: then one of them lies there twice.
func _fills(bags: Array, k: int) -> void:
	if bags[k].is_empty():
		bags[k] = _bags()[k]


# ------------------------------------------------------------------ every tick
func tick() -> void:
	var hero: Hero = game.hero
	if not game.train.rides():
		var seen: Vector2 = been.get(game.here, Vector2(hero.pos.x, hero.pos.x))
		been[game.here] = Vector2(minf(seen.x, hero.pos.x), maxf(seen.y, hero.pos.x))
	super()
	for a: Arm in [hero.sword, hero.gun]:                      # long before she can pay for it the light knows how it will lie on what she carries
		if a and not Edge.learns(a.art):
			break
	if game.run.riding:                                        # and how the katana lies in her drawings: it may have to be taken out of them (Hero._slings)
		Edge.learns("hero")
	ports.tick()
	forge.tick()
	boiler.tick()
	pegs.tick()
	if ports.at_hand or ports.busy():                          # one thing at a time: what she stands in comes before what stands beside it
		at_hand = null


## Does she stand before something that has a price?
func asks() -> bool:
	return (at_hand != null and at_hand.price > 0) or forge.asks_for_gold()


## The player's hands: what lies in the case at hand is taken with a key of its own, and the same key uses the teleporter she stands in, asks the smith and pays him.
## It is a key that shoots elsewhere, but never beside one of them, and the button on a phone never does.
func hands(pad: Pad) -> void:
	if ports.choosing:                                         # time stands still while the map is open
		ports.asks(pad)
		grip = pad.take_held
		pad.clear()
		game.frozen = maxi(game.frozen, 2)
		return
	if forge.open:                                             # and at the smith's it goes on, but her keys only choose
		var way := forge.reads(pad)
		grip = pad.take_held
		var on := pad.x
		pad.clear()
		pad.x = way if forge.open or forge.work == 0 else on
		return
	if boiler.open:                                            # nor at the engineer's
		var way := boiler.reads(pad)
		grip = pad.take_held
		pad.clear()
		pad.x = way
		return
	if pegs.open:                                              # nor at the rack
		var way := pegs.reads(pad)
		grip = pad.take_held
		pad.clear()
		pad.x = way
		return
	if ports.quiet > 0:
		ports.quiet -= 1
		grip = pad.take_held                                   # and a key that goes down now does not shoot later
		pad.clear()
		return
	if pad.take and ports.usable() and not game.train.rides():
		ports.use()
		grip = true
		if ports.choosing:                                     # and what else was pressed in this tick does not happen
			pad.clear()
			game.frozen = maxi(game.frozen, 2)
		_grips(pad)
	elif forge.hears(pad):
		forge.asks()
		grip = true
		pad.clear()
	elif boiler.hears(pad):
		boiler.asks()
		grip = true
		pad.clear()
	elif pegs.hears(pad):
		pegs.asks()
		grip = true
		pad.clear()
	else:
		super(pad)


## Is there a case, a teleporter or the smith close by?
func beside(at: Vector2) -> bool:
	return super(at) or forge.beside(at) or boiler.beside(at) or pegs.beside(at) or ports.all.any(func(p: Ports.Port) -> bool: return _close(at, p.at))


## She comes into a room of the district.
func enters(r: Room) -> void:
	var fresh := not been.has(r.index)
	been.get_or_add(r.index, Vector2(game.hero.pos.x, game.hero.pos.x))
	super(r)
	if not fresh or r.crossing or r.role in ["find", "train"] or game.run.riding:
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
	elif finger and ports.usable() and Rect2(game.on_screen(ports.at_hand.at) + Vector2(-190, -500 - Hud.LIFT), Vector2(380, 520 + Hud.LIFT)).has_point(at):
		ports.use()
	elif forge.open:
		forge.tapped(at, finger)
	elif finger and forge.at_hand and Rect2(game.on_screen(forge.anvil) + Vector2(-110, -200), Vector2(330, 220)).merge(forge.words.grow(12.0)).has_point(at):
		forge.asks()
	elif boiler.open or finger and boiler.touched(at):
		boiler.tapped(at, finger)
	elif pegs.open or finger and pegs.touched(at):
		pegs.tapped(at, finger)
	else:
		super(at, finger)


# ------------------------------------------------------------------ drawn on the sheet of the characters, behind them
func show_at(part: float, tint: Color, seen: Rect2) -> void:
	super(part, tint, seen)
	pegs.show_at(part, tint)
	ports.show_at(tint)
	forge.show_at(part)
	gold.show_at(part, seen, tint)
	sols.show_at(part, seen, tint)
	boiler.show_at(part)


func warm_up() -> void:
	super()
	_once(Edge.SHADER)
	_once(Edge.SHINE)
	for bent: Vector3 in [Vector3.ZERO, Vector3(0.05, 0.0, 0.0)]:      # she herself with ++, upright and bent (InkSprite): that needs a program of its own
		var her := InkSprite.new()
		add_child(her)
		her.setup("hero")
		her.lit(2, Vector2i.ZERO)
		her.bent = bent
		_unseen(her)
	var lies := Sprite2D.new()                                     # and what lies on the anvil
	lies.texture = Art.picture("res://art/arms/giant.png")
	lies.material = Edge.lit("giant", 2, false, false)
	add_child(lies)
	_unseen(lies)
	for where: Node in [self, game.hud]:                            # what hangs on her back, and the card in the corner
		var card := Edge.Sign.new()
		if where == self:
			card.texture_filter = CanvasItem.TEXTURE_FILTER_PARENT_NODE
		where.add_child(card)
		card.show_it("katana_shut", Art.picture("res://art/arms/katana_shut.png"), 2, Vector2.ZERO, 0.0, 0.2)
		_unseen(card)
		if where != self:
			card.position = Vector2(100, 100)


# ------------------------------------------------------------------ what is kept of it (Keep)
## The places she has been to, and of every case: [what lies in it, how far that has been worked on, what it costs, whether it is hers, whether it has shut for good, whether it is
## open, whether she has taken what there was to find].
func keeps() -> Dictionary:
	return {"places": places, "been": been.keys().map(func(k: int) -> Array: return [k, snappedf(been[k].x, 0.1), snappedf(been[k].y, 0.1)]),
		"finds": finds.map(func(f: Find) -> Array: return [f.what.name, f.plus, f.price, f.hers, f.shut >= 0, f.t >= 0, f.taken])}


func takes(d: Dictionary) -> void:
	places = maxi(int(d.places), 0)
	game.farthest = maxi(places - 1, 0)
	game.best = maxi(game.best, game.farthest)
	for q: Array in d.been:
		been[int(q[0])] = Vector2(q[1], q[2])
	for i in mini(d.finds.size(), finds.size()):
		var f := finds[i]
		var q: Array = d.finds[i]
		_hold(f, q[0], clampi(int(q[1]), 0, 2))
		f.price = maxi(int(q[2]), 0)
		f.hers = q[3]
		f.taken = q[6]
		if q[5]:                                               # it is open, and what is in it floats over it
			f.t = 200
			f.up = 200
			f.piece[0] = "case_open"
		if q[4]:
			f.shut = 100
			f.up = 0
			f.piece[0] = "case"
