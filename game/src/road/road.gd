class_name Road
extends Cases
## What a district has besides its places: cases with a weapon in them at the ends of its side ways, teleporters (Ports), and the train at the end
## of its road, which takes her on to the next district. Only there when the run has a map (Run.layout, docs/district.md).

const APART := 2.7                    ## two cases of one find stand so far to each side of its middle

var been := {}                        ## the rooms she has been in since this district began: how far to the left and to the right
var plan := SmallMap.new()
var ports := Ports.new()
var places := 0                       ## and how many places in this whole run: neither crossings nor the small rooms count
var ahead: Array = []                 ## what the next district needs and is not open yet
var looked := false                   ## that has been found out


func _init() -> void:
	super()
	plan.road = self
	add_child(ports)


## A new district lies there. on: she has come by train and keeps what she carries.
func begin(seed_: int, on: bool) -> void:
	empty()
	been.clear()
	ahead.clear()
	looked = false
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
			_put(r, x - APART, row, bags[0], _higher(r.data.find))
			_put(r, x + APART, row, bags[1], _higher(r.data.find))
		else:
			_put(r, x, row, bags[k] if not bags[k].is_empty() else bags[1 - k], _higher(r.data.find))
			k = 1 - k
	ports.game = game
	ports.begin()
	plan.measure()


# ------------------------------------------------------------------ every tick
func tick() -> void:
	var hero: Hero = game.hero
	if not game.train.rides():
		var seen: Vector2 = been.get(game.here, Vector2(hero.pos.x, hero.pos.x))
		been[game.here] = Vector2(minf(seen.x, hero.pos.x), maxf(seen.y, hero.pos.x))
	super()
	ports.tick()
	if ports.at_hand or ports.busy():                          # one thing at a time: what she stands in comes before what stands beside it
		at_hand = null
	_leaves()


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
	if pad.take and ports.usable() and not game.train.rides():
		ports.use()
		grip = true
		if ports.choosing:                                     # and what else was pressed in this tick does not happen
			pad.clear()
			game.frozen = maxi(game.frozen, 2)
		_grips(pad)
	else:
		super(pad)


## Is there a case or a teleporter close by?
func beside(at: Vector2) -> bool:
	return super(at) or ports.all.any(func(p: Ports.Port) -> bool: return _close(at, p.at))


## She comes into a room of the district.
func enters(r: Room) -> void:
	var fresh := not been.has(r.index)
	been.get_or_add(r.index, Vector2(game.hero.pos.x, game.hero.pos.x))
	super(r)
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
	elif finger and ports.usable() and Rect2(game.on_screen(ports.at_hand.at) + Vector2(-190, -500 - Hud.LIFT), Vector2(380, 520 + Hud.LIFT)).has_point(at):
		ports.use()
	else:
		super(at, finger)


# ------------------------------------------------------------------ the train
func _leaves() -> void:
	if game.train.gone == Train.DARK:
		game.hud.close_iris()
	if game.train.gone >= Train.ON and game.ending == 0 and opens_next(true):   # unless somebody wants to begin again
		game.run.legs += 1
		game.start(true)


## The places of the next district are opened while the picture is dark, one in every tick. Each of them takes a moment, and while she still ran
## about the picture would stand still for it. Says whether all of them are open.
func opens_next(by_train: bool) -> bool:
	if not looked:
		looked = true
		ahead = game.run.needs(game.next_dice(by_train), game.run.legs + 1 if by_train else 0)      # a new run begins without any train behind her
	elif not ahead.is_empty():
		var q: Array = ahead.pop_front()
		game.scenery.prepare(q[0], q[1])
	return ahead.is_empty()


# ------------------------------------------------------------------ drawn on the sheet of the characters, behind them
func show_at(part: float, tint: Color) -> void:
	super(part, tint)
	ports.show_at(tint)
