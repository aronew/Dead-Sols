class_name Bot
extends RefCounted
## Plays the room by itself, for recording and for checking that the whole loop works. Run with:  godot --path game -- --bot
## --bot=idle stands still, --bot=tour runs through the station and shows every move, --bot=blade shows every swing on the spot.
## --bot=arms goes through everything she can do with the weapon she carries: the whole round, out of a run, in the air, from above, after a roll.
## --bot=dive comes down on them twice, and strikes out of a roll.
## --bot=saw keeps the button down in front of whoever stands there, once at the start of the round and once at its end.
## --bot=guns does the same with the gun. --bot=hail keeps its trigger down, first standing, then through everything else she can do.
## --bot=folder/steps.json plays the steps in that file, written like TOUR below, to film something particular.
## --bot=gunner plays like --bot=play, but shoots first and takes the sword when that is quicker.
## --bot=clumsy misses about half the warnings, to exercise getting hurt, drinking, dying and starting over.
## --bot=run runs through one room after the other and fights nobody, to see that every door can be reached. In a district: straight to the train.
## --bot=seek does the same in a district, but goes to every find first, takes what is there and comes back with the teleporter. So do play, gunner and clumsy.
## --bot=duel walks up to one enemy after the other, waits for the blow and answers it with the cut straight through.
## In a district it buys one of the weapons it finds, takes whatever costs nothing, and spends the rest with the smith on the train: first on its sword. Only
## --bot=seek buys whatever it can pay.
## It only presses buttons a player could press, and it reads the same warnings.

var game: Node
var script_name := "play"
var t := 0
var think := 0
var press_wait := 0
var jump_hold := 0
var want_x := 0.0
var rng := RandomNumberGenerator.new()
var below := 0               ## how long it has been hopping under somebody it cannot reach from there
var detour := 0              ## and how long it still walks elsewhere: more than 0 to the right, less than 0 to the left
var missed := {}             ## attacks the clumsy bot has decided not to see
var ways := {}               ## of every room: the next step towards its door from every place in it. tools/ways.js finds them
var leap: Array = []         ## the jump it is in the middle of
var leap_t := 0
var going := 1.0             ## the way it walked last
var pulling := 0             ## ticks it has held the trigger
var low := 0                 ## ticks it still holds down
var off_at := 0.0            ## the row in which it steps off the lift in mid-ride
var off_to := 0.0            ## and on which side. 0: it stays on until the lift stops
var out_to := 0.0            ## and the side on which it goes on from there. 0: the way says it by itself
var goal := 0                ## in a district: which of its finds it is on its way to. After the last one it goes to the train
var tour: Road.Find = null ## the district it is in, by its first case
var patience := 0            ## ticks it has spent on earning a move
var bought := false          ## it has bought a weapon in this district
var stood := Vector2.ZERO    ## where it was when it last got anywhere,
var stood_t := 0             ## and for how many ticks it has not, although somebody is near who has not noticed it
var lets_be := {}            ## whoever it could not get at then: it goes on, unless he comes for it


func fill(pad: Pad) -> void:
	t += 1
	pad.clear()
	var h: Hero = game.hero
	if h.state == Hero.S.DEAD or (t < 110 and script_name != "duel"):          # long enough to read the title
		return
	press_wait = maxi(press_wait - 1, 0)
	if script_name == "idle":
		return
	if script_name.ends_with(".json") and own.is_empty():
		own = JSON.parse_string(FileAccess.get_file_as_string(script_name))
	if not own.is_empty():
		_play_list(pad, h, own)
		return
	if script_name in LISTS:
		_play_list(pad, h, LISTS[script_name])
		return
	if h.state == Hero.S.SLIDE and not h.hole.is_empty():      # on its knees through a low hole: hands off, whoever is about
		return
	if script_name in ["run", "seek"]:
		_travel(pad, h)
		return
	var foe := _nearest(h)
	if jump_hold > 0:
		jump_hold -= 1
		pad.jump_held = true
	# danger first
	for m: Mob in game.mobs:
		if not m.alive():
			continue
		var d := m.danger()
		if d[0] < (6 if script_name == "duel" else 12) and (d[1] as Rect2).grow(0.3).intersects(h.box()) and h.dodge_wait == 0 and h.state != Hero.S.DODGE and _sees(m):
			pad.dodge = true
			pad.x = signf(m.pos.x - h.pos.x)
			return
	for s: Node2D in game.shots_in_air:
		if (s.call("danger") as Rect2).intersects(h.box().grow(0.2)) and h.dodge_wait == 0 and h.state != Hero.S.DODGE:
			pad.dodge = true
			pad.x = -signf(s.get("vel").x) if s.get("vel").x != 0.0 else h.dir
			return
	if h.prey() and press_wait == 0 and h.state != Hero.S.CUT:       # somebody is off balance: straight through
		pad.attack = true
		press_wait = 16
		return
	for w: Barrier in game.walls:                                     # a wall of light stands right in its way
		var off := w.mid() - h.pos.x
		if w.stands() and absf(off) < 2.0 and absf(w.row - h.pos.y) < 1.0 and h.state != Hero.S.CUT and (foe == null or (foe.pos.x - h.pos.x) * off > 0.0):
			pad.x = signf(off) if signf(off) != h.dir else 0.0
			pad.attack = press_wait == 0
			press_wait = 7 if press_wait == 0 else press_wait
			return
	if script_name == "duel":                                         # waits for the blow, answers it, stands still
		if foe and absf(foe.pos.x - h.pos.x) > 2.4 and h.state == Hero.S.MOVE:
			_go_to(pad, h, foe.pos.x)
		return
	if script_name == "gunner" and foe and h.gun and h.state != Hero.S.CUT and leap.is_empty():
		if _shoots(pad, h, foe):
			pulling += 1
			return
		pulling = 0
	if h.hp < 45.0 and h.flasks > 0 and h.grounded and (foe == null or foe.pos.distance_to(h.pos) > 5.0):
		pad.heal = true
		return
	if foe == null or not leap.is_empty() or (_far(foe, h) and h.state == Hero.S.MOVE):
		_travel(pad, h)
		return
	var d := foe.pos - h.pos
	var gap := absf(d.x)
	if foe.guards(signf(d.x), false) and h.grounded and gap < 2.6 and h.dodge_wait == 0 and h.state != Hero.S.ATTACK:      # get behind a shield
		pad.dodge = true
		pad.x = signf(d.x)
		return
	var high := h.pos.y - foe.pos.y
	if h.state == Hero.S.ATTACK or h.state == Hero.S.SLAM:
		if press_wait == 0 and gap < 3.0 and absf(high) < 2.6:
			pad.attack = true
			press_wait = 7
		if signf(d.x) != h.dir and gap > 0.4:
			pad.x = signf(d.x)
		return
	if not h.grounded:
		pad.x = signf(d.x) if gap > 0.5 else 0.0
		if high < -1.6 and gap < 1.6 and h.vel.y > -0.05:
			pad.y = 1.0
			pad.attack = true
		elif absf(high) < 2.6 and gap < 2.4 and press_wait == 0:
			pad.attack = true
			press_wait = 12
		elif high > 1.0 and h.vel.y > -0.02 and h.air_jumps > 0:
			pad.jump = true
			pad.jump_held = true
		return
	if gap < 2.3 and absf(high) < 1.9:
		if press_wait == 0:
			pad.attack = true
			press_wait = 7
		if signf(d.x) != h.dir:
			pad.x = signf(d.x)
		return
	if high < -2.2 and gap < 3.0 and h.grounded and press_wait == 0:       # it is below: drop through the boards
		pad.y = 1.0
		pad.jump = true
		press_wait = 14
		return
	below = below + 1 if high > 4.0 and gap < 4.0 else maxi(below - 3, 0)
	if below > 150:
		below = 0
		detour = 130 if detour <= 0 else -130
	if absi(detour) > 1:
		detour -= signi(detour)
		_go_to(pad, h, h.pos.x + signf(detour) * 6.0)
		return
	_go_to(pad, h, foe.pos.x - signf(d.x) * (1.6 if high > -1.2 else -0.6))      # over the edge if it stands below
	if high > 1.4 and gap < 3.4 and press_wait == 0:
		pad.jump = true
		pad.jump_held = true
		jump_hold = 8
		press_wait = 20
	elif not foe.flies and gap > 4.2 and gap < 5.6 and high > -0.6 and int(foe.hp) % 2 == 0 and press_wait == 0:
		pad.jump = true
		pad.jump_held = true
		jump_hold = 8
		press_wait = 40


## Returns whether it has its finger on the trigger.
func _shoots(pad: Pad, h: Hero, foe: Mob) -> bool:
	var d := foe.pos - h.pos
	var gap := absf(d.x)
	var way := signf(d.x)
	var level: bool = absf(foe.middle().y - h.pos.y + 1.15) < 0.95 and game.level.sees(h.pos + Vector2(0, -1.0), foe.middle())
	pad.shoot = pulling == 0
	pad.shoot_held = true
	match h.gun.name:
		"laser":                                             # fills it up, unless somebody comes too close
			if (pulling == 0 and level and gap > 2.0 and gap < 11.0) or (pulling > 0 and pulling < 74 and (gap > 2.4 or pulling < 16)):
				pad.x = way if way != h.dir else 0.0
				return true
		"smg":                                               # never stands still for it
			if level and gap < 9.0 and (pulling > 0 or h.state != Hero.S.ATTACK):
				pad.x = way if gap > 3.2 or way != h.dir else 0.0
				if gap < 2.4 and h.grounded and h.dodge_wait == 0:
					pad.dodge = true
					pad.x = way
				elif pulling % 90 == 40 and h.grounded:
					pad.jump = true
					pad.jump_held = true
					jump_hold = 8
				elif not h.grounded and h.vel.y > -0.02 and h.air_jumps > 0:
					pad.jump = true
				return true
		"double":                                            # right in the face, and up with it to those who are higher
			if press_wait == 0 and gap < 2.6 and level:
				pad.x = way if way != h.dir else 0.0
				press_wait = 22
				return true
			if press_wait == 0 and h.grounded and gap < 3.0 and h.pos.y - foe.pos.y > 2.6 and h.pos.y - foe.pos.y < 5.5 and game.level.sees(h.pos + Vector2(0, -1.0), foe.middle()):
				pad.shoot = false
				pad.shoot_held = false
				pad.jump = true
				pad.jump_held = true
				jump_hold = 10
				press_wait = 12
				return true
			if press_wait == 0 and not h.grounded and h.pos.y - foe.pos.y > 1.4:
				press_wait = 30
				return true
	pad.shoot = false
	pad.shoot_held = false
	return false


func _nearest(h: Hero) -> Mob:
	if h.pos.distance_to(stood) > 1.5:
		stood = h.pos
		stood_t = 0
	var best: Mob = null
	var score := 1e9
	for m: Mob in game.mobs:
		if not m.alive() or (lets_be.has(m.get_instance_id()) and not m.aware()):
			continue
		var s := absf(m.pos.x - h.pos.x) + absf(m.pos.y - h.pos.y) * 1.4 + (0.0 if m.aware() else 2.0)
		if s < score:
			score = s
			best = m
	if best and not best.aware():              # on stairs, where he is on another floor one step on and on hers one step back, it would go to and fro for ever
		stood_t += 1
		if stood_t > 240:
			stood_t = 0
			lets_be[best.get_instance_id()] = true
	return best


## Too far away to bother, or on another floor. Or she hangs at the end of her beam, out of reach, and comes no nearer: it goes on.
func _far(m: Mob, h: Hero) -> bool:
	if m is Widow and m.lurks and m.under_beam() and absf(m.pos.x - h.pos.x) > 1.6:
		return true
	return absf(m.pos.x - h.pos.x) > 11.0 or absf(m.pos.y - h.pos.y) > (4.5 if m.flies else 2.6) or not game.level.sees(h.pos + Vector2(0, -1.0), m.middle())


## On towards the next room.
func _travel(pad: Pad, h: Hero) -> void:
	if game.road and game.road.ports.choosing:           # the map of a teleporter is open, and the way back is chosen already
		pad.take = press_wait == 0
		press_wait = 12 if pad.take else press_wait
		return
	if game.frozen > 0:
		return
	if not leap.is_empty():
		leap_t += 1
		if (h.state == Hero.S.MOVE and not (leap_t > 2 and h.grounded)) or h.state == Hero.S.MANTLE:
			_leaping(pad)
			return
		leap = []
	if h.state != Hero.S.MOVE:
		return
	if not h.grounded:                                  # over an edge: on, all the way down. That is how the ways were tried
		pad.x = going
		return
	if game.run.riding:                                 # through the train, and out at its door
		if not _upgrades(pad, h) and not _feeds(pad, h):
			pad.x = 1.0 if not game.ride.stands() or game.ride.past() < 0.0 else -1.0
			going = pad.x
		return
	var lift := _lift()
	if lift and lift.vel != 0.0:
		_carried(pad, h, lift)
		return
	if lift and lift.been and lift.y != lift.top and lift.y != lift.foot and absf(lift.y - off_at) > 0.6:
		return                                          # it only stops for a moment at a floor she does not want: she stays on it
	var r: Room = game.level.rooms[game.here]
	if game.run.layout:                                   # one way for the whole district, in its own columns and rows
		if _collects(pad, h) or _upgrades(pad, h) or _goes_back(pad, h):
			return
		r = Room.new()
		r.name = _leg()
		r.w = 100000
	elif r.data.has("train"):                             # rooms in a row that end at a train: into it
		pad.x = 1.0
		going = 1.0
		return
	if not ways.has(r.name):
		var file := "res://tests/ways/%s.json" % r.name.replace("_01~", "_flip").replace("_01", "")
		ways[r.name] = Art.read_json(file) if ResourceLoader.exists(file) else {}
		if game.run.layout and ways[r.name].is_empty():
			push_warning("the test player does not know its way: there is no %s (tools/plan/way.js makes it)" % file)
	var x := floori(h.pos.x) - r.at.x
	var there: float = game.level.path(h.pos, floorf(h.pos.x) + 0.5, 0.8)         # on stairs a place is the middle of its column
	var y := roundi((there if there < INF else h.pos.y) - r.at.y)
	var off := h.pos.x - floorf(h.pos.x) - 0.5
	var how: Array = ways[r.name].get("%d,%d" % [x, y], [])
	if x >= r.w - 1:                                    # through the door
		pad.x = 1.0
		going = 1.0
	elif how.is_empty() and lift:                       # it has brought her: out. Or it stood in the way of a fall: down with it
		pad.x = (out_to if out_to != 0.0 else going) if lift.been else 0.0
		if pad.x != 0.0 and h.wall == signf(pad.x):           # not that side: it had been taken up without asking
			out_to = -pad.x
			pad.x = out_to
		going = pad.x if pad.x != 0.0 else going
	elif how.is_empty():                                # half over an edge: on, and down. Or against a wall where the way never comes: back
		if h.wall != 0 and signf(going) == signf(h.wall):
			going = -going
		pad.x = going
	elif str(how[0]) == "lift":                         # ["lift", from column, to column, the row she wants to get to, on which side of it]
		_takes(pad, h, lift, r.at.x + int(how[1]), r.at.x + int(how[2]) - 1, r.at.y + float(how[3]), float(how[4]))
		out_to = float(how[4])
	elif str(how[0]) == "slide":                        # ["slide", which way, the column where she comes out]: on her knees through the low hole beside her
		_slips_under(pad, float(how[1]))
	elif how.size() == 1:
		pad.x = how[0]
		going = pad.x
	elif absf(off) > 0.07:                              # the jumps were tried from the middle of a place
		pad.x = -signf(off) * 0.35
	elif absf(h.pos.x - h.last.x) < 0.004:
		leap = how
		leap_t = 0
		game.note("leaps from %d, %d: %s" % [x, y, how])
		_leaping(pad)


## Down, with the stick towards a low hole. It lets go of both at once: she goes through by herself.
func _slips_under(pad: Pad, way: float) -> void:
	pad.x = way
	pad.y = 1.0 if press_wait == 0 else 0.0
	press_wait = 14 if press_wait == 0 else press_wait
	going = way


## On its way to x along this floor: through a low hole, if one is in between. Returns whether there is one that it cannot get through.
func _shut_out(pad: Pad, h: Hero, x: float) -> bool:
	var way := signf(x - h.pos.x)
	var q: Dictionary = h.level.hole_ahead(h.pos + Vector2(way * h.half, 0), way, absf(x - h.pos.x))
	if q.is_empty() or h.under():
		return false
	if not Moves.has("slide"):
		return true
	if (q.x0 - h.pos.x if way > 0.0 else h.pos.x - q.x1) < 2.0:
		_slips_under(pad, way)
	return false


## The way it follows in a district: to the find it wants next, or to the train. tools/plan/way.js finds them.
func _leg() -> String:
	var first: Road.Find = game.road.finds[0] if not game.road.finds.is_empty() else null
	if tour != first:                                   # another district, or the same one from the start
		tour = first
		goal = 0
		patience = 0
		bought = false
	var name := "map_%d" % int(game.run.layout.get("id", 0)) + ("e" if game.level.rooms.any(func(r: Room) -> bool: return r.data.has("earns")) else "")
	var to := _wanted()
	if script_name == "run" or goal >= to.size():
		return name
	return name + ("_den" if not to[goal].data.has("find") else "_%d" % (goal + 1))


## The rooms with something to find, in the order in which it goes to them: as they lie along the road. After them the one behind a low hole.
func _wanted() -> Array:
	var out: Array = game.level.rooms.filter(func(r: Room) -> bool: return r.data.has("find"))
	out.sort_custom(func(a: Room, b: Room) -> bool: return a.step < b.step)
	if Moves.has("slide"):
		out.append_array(game.level.rooms.filter(func(r: Room) -> bool: return r.data.has("den")))
	return out


## It stands before a case: takes what is in it, waits until that is hers, and has the next goal when there is nothing more for it in this room.
func _collects(pad: Pad, h: Hero) -> bool:
	_leg()
	if script_name == "run" or goal >= _wanted().size():
		return false
	var r: Room = _wanted()[goal]
	if game.here != r.index or h.state != Hero.S.MOVE or not h.grounded:
		return false
	var left: Array = game.road.finds.filter(func(f: Road.Find) -> bool: return f.room == r and not f.taken and _wants(f))
	if left.is_empty() and script_name != "seek" and _learns(pad, h, r):
		return true
	if left.is_empty():
		goal += 1
		game.note("has been to find %d of %d" % [goal, _wanted().size()])
		return false
	left.sort_custom(func(a: Road.Find, b: Road.Find) -> bool: return absf(a.at.x - h.pos.x) < absf(b.at.x - h.pos.x))
	var f: Road.Find = left[0]
	if absf(f.at.x - h.pos.x) > 5.5 or absf(f.at.y - h.pos.y) > 1.5:
		return false
	if game.road.at_hand == f:
		pad.take = press_wait == 0
		bought = bought or (pad.take and f.price > 0)
		press_wait = 12 if pad.take else press_wait
	elif absf(f.at.x - h.pos.x) > 0.8:
		pad.x = signf(f.at.x - h.pos.x)
		going = pad.x
		_shut_out(pad, h, f.at.x)
	return true


func _wants(f: Road.Find) -> bool:
	return f.price == 0 or (f.price <= game.road.gold.purse.has and (script_name == "seek" or not bought))


## On the train: it stops at the smith's and has its sword worked on as long as it can pay, and then its gun. As long as this says true it is busy with him.
func _upgrades(pad: Pad, h: Hero) -> bool:
	if script_name == "run" or game.road == null or not game.people.drawn.has("kuri") or game.ride.leaves():
		return false
	var forge: Forge = game.road.forge
	if forge.work >= 0 or forge.held != null and not forge.open:      # it waits until it is hers again. A player need not
		return true
	var has: int = game.road.gold.purse.has
	var gun := forge.price(false) == 0 or forge.price(false) > has
	if forge.price(gun) == 0 or forge.price(gun) > has:
		if forge.open and press_wait == 0:
			pad.dodge = true
			press_wait = 12
		return forge.open
	if forge.open:
		if press_wait == 0 and forge.open_t > Forge.EARLY:
			if forge.gun != gun:
				pad.x = 1.0 if gun else -1.0
			else:
				pad.take = true
			press_wait = 12
	elif forge.at_hand:
		pad.take = press_wait == 0
		press_wait = 12 if pad.take else press_wait
	elif h.state != Hero.S.MOVE or not h.grounded:
		return false
	elif forge.foot != Vector2.INF and absf(forge.anvil.x - Forge.STANDS - h.pos.x) > 0.6:
		_go_to(pad, h, forge.anvil.x - Forge.STANDS)
	return true


## And then it stops at Momo's: all its sols go into her jars, first into the one that needs the least. As long as this says true it is busy with her.
func _feeds(pad: Pad, h: Hero) -> bool:
	if script_name == "run" or game.road == null or not game.people.drawn.has("momo") or game.ride.leaves():
		return false
	var momo: Boiler = game.road.boiler
	var open := momo.them.filter(func(id: String) -> bool: return not Shop.is_dark(id))
	if not momo.serves() or open.is_empty() or game.road.sols.purse.has == 0:
		if momo.open and press_wait == 0:
			pad.dodge = true
			press_wait = 12
		return momo.open
	if momo.open:
		if press_wait == 0 and momo.open_t > Boiler.EARLY and momo.won == "":
			open.sort_custom(func(a: String, b: String) -> bool: return Shop.needs(a) < Shop.needs(b))
			var to := momo.them.find(open[0])
			if momo.marked != to:
				pad.x = signf(to - momo.marked)
			else:
				pad.take = true
			press_wait = 12
	elif momo.at_hand:
		pad.take = press_wait == 0
		press_wait = 12 if pad.take else press_wait
	elif h.state != Hero.S.MOVE or not h.grounded:
		return false
	elif momo.foot != Vector2.INF and absf(momo.foot.x - Boiler.STANDS - h.pos.x) > 0.6:
		_go_to(pad, h, momo.foot.x - Boiler.STANDS)
	return true


## In the room where a move is to be earned: to the one who has it, and then a moment of patience. Not for ever: he may be somewhere it does not get to.
func _learns(pad: Pad, h: Hero, r: Room) -> bool:
	if not r.data.has("earns") or Moves.has(r.data.earns) or patience > 1800:
		return false
	patience += 1
	for m: Mob in game.mobs:
		if m.alive() and m.room == r.index:
			_go_to(pad, h, m.pos.x)
			going = pad.x if pad.x != 0.0 else going
			break
	return true


## At the end of a dead end, with nothing left to take there: into the teleporter behind it.
func _goes_back(pad: Pad, h: Hero) -> bool:
	if script_name == "run" or h.state != Hero.S.MOVE or not h.grounded:
		return false
	for p: Ports.Port in game.road.ports.all:
		if p.home and p.room.index == game.here:
			if game.road.ports.usable():
				pad.take = press_wait == 0
				press_wait = 12 if pad.take else press_wait
			elif absf(p.at.x - h.pos.x) > 0.6:
				if _shut_out(pad, h, p.at.x):                 # behind a low hole, and it has not learned to slide: back the way it came
					pad.clear()
					return false
				pad.x = signf(p.at.x - h.pos.x)
				going = pad.x
			return true
	return false


## The lift she stands on.
func _lift() -> Lift:
	for l: Lift in game.lifts:
		if l.on:
			return l
	return null


## It is on its way with her: she stays on it, or steps off where the way says so.
func _carried(pad: Pad, h: Hero, lift: Lift) -> void:
	if off_to == 0.0:
		return
	var rim := lift.x1 + 0.5 if off_to > 0.0 else lift.x0 + 0.5
	if lift.y < off_at + 0.6 if lift.vel < 0.0 else lift.y > off_at - 1.0:
		pad.x = off_to
		going = off_to
	elif absf(h.pos.x - rim) > 0.15:
		pad.x = signf(rim - h.pos.x) * (1.0 if absf(h.pos.x - rim) > 0.8 else 0.35)


## The next step is the lift between these two columns, to this row, and off it on this side.
func _takes(pad: Pad, h: Hero, lift: Lift, x0: int, x1: int, to: float, side: float) -> void:
	var mid := (x0 + x1 + 1.0) * 0.5
	var that: Lift = null
	for l: Lift in game.lifts:
		if l.x0 == x0 and l.x1 == x1:
			that = l
	if lift == null and that and absf(that.y - h.pos.y) > 0.05:      # it is still on its way: wait beside it
		return
	if lift and lift.been:                              # it has just brought her: off it, and on again
		pad.x = 1.0 if h.pos.x > mid else -1.0
		if game.level.solid(x1 + 1 if pad.x > 0.0 else x0 - 1, roundi(h.pos.y) - 1):      # not into the wall beside it
			pad.x = -pad.x
		going = pad.x
		return
	off_at = to
	off_to = side if that and to != that.top and to != that.foot else 0.0
	if absf(h.pos.x - mid) > 0.4:
		pad.x = signf(mid - h.pos.x)
		going = pad.x


func _leaping(pad: Pad) -> void:
	var again := int(leap[3])
	var down := int(leap[4]) == 1
	pad.x = 0.0 if down and leap_t < 8 else float(leap[0] if leap_t < int(leap[2]) else leap[1])
	pad.y = 1.0 if down and leap_t == 0 else 0.0
	pad.jump = leap_t == 0 or (again > 0 and leap_t == again)
	pad.jump_held = leap_t < 8 or (again > 0 and leap_t >= again and leap_t < again + 8)


func _go_to(pad: Pad, h: Hero, x: float) -> void:
	var d := x - h.pos.x
	pad.x = signf(d) if absf(d) > 0.3 else 0.0
	if pad.x != 0.0 and h.wall != 0 and h.grounded:
		pad.jump = true
		pad.jump_held = true
		jump_hold = 8


## Each step: how to hold the stick, what ends the step, what to press then. x: a place, t: ticks, g: the next touch of the ground.
const TOUR := [
	[1, "x", 9.6, "jump+"], [1, "t", 15, "jump"], [1, "g", 0, ""], [1, "x", 15.2, "dodge"], [1, "t", 11, "jump+"], [1, "g", 0, ""], [1, "x", 28.4, "jump+"],
	[1, "t", 16, "air"], [1, "t", 13, "air"], [1, "g", 0, ""], [1, "x", 38.2, "jump+"], [1, "t", 14, "jump"], [1, "g", 0, ""], [1, "x", 44.6, "jump+"], [1, "t", 15, "slam"], [0, "g", 0, ""], [0, "t", 26, ""],
	[1, "t", 1, "strike"], [1, "t", 13, "strike"], [1, "t", 14, "strike"], [1, "t", 18, "strike"], [0, "t", 38, ""],
	[-1, "t", 34, ""], [1, "t", 8, "dodge"], [1, "t", 17, "strike"], [1, "t", 14, "strike"], [1, "t", 26, ""], [1, "x", 57.4, "jump+"], [1, "t", 16, "jump"], [1, "g", 0, ""], [1, "x", 63.6, ""], [0, "t", 90, "use"], [0, "t", 200, ""],
]
const BLADE := [
	[0, "t", 20, "strike"], [0, "t", 14, "strike"], [0, "t", 16, "strike"], [0, "t", 20, "strike"], [0, "t", 60, "strike"], [0, "t", 14, "strike"], [0, "t", 16, "strike"], [0, "t", 20, "strike"], [0, "t", 60, ""],
	[1, "t", 40, "dodge"], [1, "t", 17, "strike"], [1, "t", 14, "strike"], [0, "t", 16, "strike"], [0, "t", 50, ""], [-1, "t", 60, "jump+"], [-1, "t", 14, "air"], [-1, "t", 13, "air"], [-1, "g", 0, ""], [0, "t", 40, ""],
	[1, "t", 6, "jump+"], [1, "t", 20, "jump"], [1, "t", 20, "slam"], [0, "g", 0, ""], [0, "t", 60, ""],
]
const ARMS := [
	[0, "t", 12, "hold", 150], [0, "t", 215, ""], [1, "t", 46, "strike"], [0, "t", 80, ""], [-1, "t", 24, "jump+"], [-1, "t", 12, "air"], [-1, "g", 0, ""], [0, "t", 50, ""],
	[1, "t", 6, "jump+"], [1, "t", 18, "jump"], [1, "t", 18, "slam"], [0, "g", 0, ""], [0, "t", 70, ""], [1, "t", 30, "dodge"], [1, "t", 17, "strike"], [0, "t", 80, ""], [-1, "t", 60, ""], [0, "t", 60, ""],
]
const SAW := [
	[0, "t", 12, "grip", 125], [0, "t", 190, "strike"], [0, "t", 30, "strike"], [0, "t", 20, "strike"], [0, "t", 30, "grip", 110], [0, "t", 200, ""],
]
## Standing: a short pull, a long one, and the moment after it. Out of a run, in the air, out of a roll, and the sword in between.
const GUNS := [
	[0, "t", 12, "shoot", 3], [0, "t", 70, "shoot", 84], [0, "t", 190, ""], [1, "t", 40, "shoot", 40], [0, "t", 100, ""], [-1, "t", 10, "jump+"], [-1, "t", 10, "jump"], [-1, "t", 14, "shoot", 40], [-1, "g", 0, ""], [0, "t", 60, ""],
	[1, "t", 24, "jump+"], [1, "t", 12, "shoot", 70], [1, "g", 0, ""], [0, "t", 90, ""], [-1, "t", 30, "dodge"], [-1, "t", 17, "shoot", 6], [0, "t", 30, "strike"], [0, "t", 14, "strike"], [0, "t", 14, "shoot", 3], [0, "t", 60, ""],
]
const HAIL := [
	[0, "t", 12, "shoot", 165], [0, "t", 260, ""], [1, "t", 16, "shoot", 560], [1, "t", 26, "dodge"], [1, "t", 56, "jump+"], [1, "t", 14, "jump"], [1, "g", 0, ""], [1, "t", 30, ""],
	[-1, "t", 50, "dodge"], [-1, "t", 56, "jump+"], [-1, "t", 14, "jump"], [-1, "g", 0, ""], [0, "t", 60, "dodge"], [0, "t", 90, ""],
]
## Down out of a double jump, then once more out of a low one, then a strike out of a roll.
const DIVE := [
	[0, "t", 12, ""], [1, "t", 4, "jump+"], [1, "t", 17, "jump"], [1, "t", 17, "slam"], [0, "g", 0, ""], [0, "t", 60, ""], [-1, "t", 4, "jump+"], [-1, "t", 15, "slam"], [0, "g", 0, ""],
	[0, "t", 60, ""], [1, "t", 6, "dodge"], [1, "t", 17, "strike"], [0, "t", 90, ""],
]
const LISTS := {"dive": DIVE, "tour": TOUR, "blade": BLADE, "arms": ARMS, "saw": SAW, "guns": GUNS, "hail": HAIL}
var own: Array = []          ## steps from a file
var hold_on := 0             ## ticks the strike button stays down
var grips := false           ## and it does so although the weapon in her hands does something else then
var pull := 0                ## ticks the trigger stays down
var step := 0
var step_t := 0
var step_air := false


func _play_list(pad: Pad, h: Hero, list: Array) -> void:
	if jump_hold > 0:
		jump_hold -= 1
		pad.jump_held = true
	if hold_on > 0:
		hold_on -= 1
		if grips or h.arm.goes_on():
			pad.attack_held = true
		else:
			pad.attack = hold_on % 8 == 0
	if pull > 0:
		pull -= 1
		pad.shoot_held = true
	if low > 0:
		low -= 1
		pad.y = 1.0
	if step >= list.size():
		return
	var s: Array = list[step]
	pad.x = s[0]
	step_t += 1
	step_air = step_air or not h.grounded
	var done := false
	match s[1]:
		"x": done = h.pos.x >= float(s[2])
		"t": done = step_t >= int(s[2])
		"g": done = (step_air and h.grounded) or step_t > 180
	if not done:
		return
	game.note("step %d %s at %.1f, %.1f on %s" % [step, s[3], h.pos.x, h.pos.y, h.sprite.clip.name])
	step += 1
	step_t = 0
	step_air = not h.grounded
	match s[3]:
		"jump": pad.jump = true
		"jump+":
			pad.jump = true
			pad.jump_held = true
			jump_hold = 8
		"dodge": pad.dodge = true
		"take": pad.take = true
		"strike", "air": pad.attack = true
		"hold", "grip":
			pad.attack = true
			hold_on = int(s[4])
			grips = s[3] == "grip"
		"slide":                                              # down, for as long as it says
			pad.y = 1.0
			low = int(s[4]) if s.size() > 4 else 8
		"slam":
			pad.y = 1.0
			pad.attack = true
		"shoot":
			pad.shoot = true
			pad.shoot_held = true
			pull = int(s[4])


## One decision per attack, made the moment it starts to matter.
func _sees(m: Mob) -> bool:
	if script_name != "clumsy":
		return true
	var key := m.get_instance_id()
	var old: Array = missed.get(key, [-999, true])
	if t - old[0] > 45:
		old = [t, rng.randf() < 0.45]
	missed[key] = [t, old[1]]
	return old[1]
