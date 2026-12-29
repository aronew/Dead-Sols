extends "res://tests/road.gd"
## The ride from one district to the next: how long does somebody take who only runs, does the train ever make her wait or push her, and is she the same when
## she gets out as when she got in? Both ways a train can take her on, between two maps and between the rooms of a list:
##   godot --headless --path game --fixed-fps 60 res://tests/train.tscn -- --map=30,13 --seed=4 --only=none
##   godot --headless --path game --fixed-fps 60 res://tests/train.tscn -- --stops=harbour,platform/towers,platform --only=none
##   ... --wild=20                        and then so many rides with random keys
##   ... --plan=res://district/last_stop.json,res://district/short.json,res://district/short_2.json --map=30,13      and the maps of a list come in its order

const FOOT := 0.05                        ## so much of her may go out in one tick when she steps behind the wall, in cells
const RUNNER := 10.0                      ## seconds in the train, for whoever only runs. No more than that

var keys := Bold.new()
var by_map := false
var gold := 0
var worn := ""


class Bold extends Hands:
	var once := {}                          ## what goes down in the next tick, as the pad calls it,
	var down := {}                          ## and what stays down

	func fill(pad: Pad) -> void:
		super(pad)
		for k: String in once:
			pad.set(k, once[k])
		for k: String in down:
			pad.set(k, down[k])
		once.clear()


func _ready() -> void:
	game = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(game)
	await get_tree().process_frame
	game.set_physics_process(false)
	game.set_process(false)
	hero = game.hero
	hands = keys
	keys.game = game
	keys.walks_on = false
	game.bot = keys
	by_map = game.road != null
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--plan="):
			var files := Array(a.get_slice("=", 1).split(","))
			truth("--plan: %d maps laid by hand, and the run begins with the first" % files.size(), game.run.by_hand == files.map(func(f: String) -> Dictionary: return Art.read_json(f)) and game.run.layout == game.run.by_hand[0])
	game.arms = PackedStringArray(["long", "laser"])
	hero.take_up("long")
	hero.take_up("laser")
	truth("she has the long katana and the laser cannon", await holds(0, "long") and await holds(1, "laser"))
	await _runs()
	await _hurries()
	await _stays()
	await _turns_round()
	await _through_the_door()
	await _comes_down_in_it()
	await _begins_again_there()
	await _left_out()
	if by_map:
		await _counts()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--wild="):
			await _wild(int(a.get_slice("=", 1)))
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## Which district the next one is, by its name and by the strength of those in it. A platform alone is none, a map with places is one.
func _counts() -> void:
	var given: Array = game.run.by_hand
	for q: Array in [[["last_stop"], ["DISTRICT 1", "DISTRICT 2"], [0, 5]], [["short"], ["DISTRICT 2", "DISTRICT 3"], [5, 10]],
			[["last_stop", "short", "short_2"], ["DISTRICT 1", "DISTRICT 2", "DISTRICT 3"], [0, 5, 10]]]:
		var laid: Array = q[0].map(func(n: String) -> Dictionary: return Art.read_json("res://district/%s.json" % n))
		game.run.by_hand = laid
		game.ride.over()
		var names := []
		var harder := []
		var came := []
		_to_the_train()
		var begins: Array = _harder()
		for n: int in q[1].size() + 1:
			came.append(laid.find(game.run.layout))
			if n == q[1].size():
				break
			if n > 0:
				_beside_it()
			for i in 600:
				seen()
				if game.run.riding and _shines():
					break
			_to(70.0)
			_out()
			names.append(game.hud.arrived)
			harder.append(_harder())
		truth("behind a run that begins on %s.json comes %s, and all of it is %s rooms further on than it says itself (where she begins: %s)" % [".json, ".join(q[0]), " and then ".join(names), harder, begins],
				names == q[1] and harder == q[2].map(func(k: int) -> Array: return [k]) and begins == [0] and game.run.legs == q[1].size())
		truth("  its maps come in their order, once each, and those of --map after them: %s" % str(came), came == range(laid.size()) + range(came.size() - laid.size()).map(func(_k: int) -> int: return -1))
		game.start()
		truth("  and a new run begins with the first again", game.run.layout == laid[0] and game.run.legs == 0)
		var others: String = game.run.which
		game.run.which = ""                                     # nothing is asked for after them: they come round again
		var round := []
		var behind := []
		for k in laid.size() * 2 + 1:
			game.run.legs = k
			round.append(laid.find(game.run.map_for(7, k)))
			behind.append(game.run.behind())
		truth("  without --map they come round again: %s, with %s districts behind her" % [round, behind],
				round == range(round.size()).map(func(k: int) -> int: return k % laid.size()) and range(behind.size()).all(func(k: int) -> bool: return behind[k] == round.slice(0, k).filter(func(i: int) -> bool: return laid[i].rooms.size() > 1).size()))
		game.run.legs = 0
		game.run.which = others
		await get_tree().process_frame
	game.run.by_hand = given
	game.start()


func _harder() -> Array:
	var all := []
	for r: Room in game.level.rooms:
		var k: int = game.run.far(r) - roundi(r.step)
		if not all.has(k):
			all.append(k)
	return all


# ------------------------------------------------------------------ where she is, and what she has
func _shines() -> bool:
	return game.hud.iris > 0.02


## Everything that has to come along.
func _hers() -> Array:
	return [hero.sword.name, hero.sword.plus, hero.gun.name, hero.gun.plus, game.road.gold.purse.has if by_map else 0]


## On the platform, in the train, with some gold and two marks.
func _to_the_train() -> void:
	game.start()
	alone()
	if not by_map:
		while not game.level.rooms[-1].data.has("train"):       # the rooms of the list come one after the other
			var r: Room = game.level.rooms[-1]
			hero.spawn(r.out(1.5, r.left))
			step(8)
			alone()
	for i in 200:                                               # behind the first picture of all
		if game.hud.iris >= 1.0:
			break
		seen()
	_beside_it()


func _beside_it() -> void:
	var t: Room = game.level.rooms.filter(func(r: Room) -> bool: return r.data.has("train"))[0]
	put(t, float(t.data.train[0]) + 4.0, t.left)
	game._picture_to_her()
	hero.sword.plus = 1
	hero.gun.plus = 2
	hero.hp = 40.0
	hero.flasks = 0
	if by_map:
		game.road.gold.purse.has = 333
	keys.x = 0.0


## Until she is in the train and the picture opens. Returns how many ticks it was dark.
func _aboard() -> int:
	_to_the_train()
	var dark := 0
	for i in 600:
		seen()
		dark += int(not _shines())
		if game.run.riding and _shines():
			break
	return dark


## She runs to this column of the train.
func _to(x: float, n := 900) -> bool:
	for i in n:
		var way := x - hero.pos.x
		if absf(way) < 0.2 or not game.run.riding:
			break
		keys.x = signf(way)
		seen()
	keys.x = 0.0
	return game.run.riding and absf(hero.pos.x - x) < 0.6


## To the door and out. Returns the ticks until the picture opens again in the next district, or 0.
func _out(n := 1200) -> int:
	for i in n:
		keys.x = 1.0 if not game.ride.stands() or game.ride.past() < 0.0 else -1.0
		seen()
		if not game.run.riding and _shines():
			keys.x = 0.0
			return i + 1
	keys.x = 0.0
	return 0


## In the next district, and nothing of the train is left.
func _arrived() -> bool:
	return not game.run.riding and game.goes_on == false and game.level.rooms[0].name != "train_01" and _clean()


func _clean() -> bool:
	if not (hero.scale == Vector2.ONE and hero.deep == 0.0 and Place.lean == 0.0 and game.scenery.halts == INF and hero.visible):
		print("      %s" % str([hero.scale, hero.deep, Place.lean, game.scenery.halts, hero.visible]))
	return hero.scale == Vector2.ONE and hero.deep == 0.0 and Place.lean == 0.0 and game.scenery.halts == INF and hero.visible and People.NAMES.keys().all(func(who: String) -> bool: return game.run.riding or not Art.sets.has(who))


# ------------------------------------------------------------------ the ride
func _runs() -> void:
	var legs: int = game.run.legs
	_to_the_train()
	var was := _hers()
	var stop: int = game.run.stop
	var ran := {doors = 0, dark = 0, ride = 0, again = 0, after = 0}
	longest = 0.0
	var into := 0.0                                         ## the longest tick in which something of the train was opened, in ms
	var slowest := 99.0
	var through := 99.0                                     ## the same on her way through the door
	var waits := 0                                          ## ticks at the door before it was open
	var same := true
	var pale := 0.0                                         ## what she could still win back of an old wound: nobody is there for that
	var open_at := -1
	for i in 2000:
		keys.x = 1.0
		seen()
		if game.train.rides() and _shines():
			ran.doors += 1
		elif game.train.rides() or (game.run.riding and not _shines() and ran.ride == 0):
			ran.dark += 1
		elif game.run.riding and _shines():
			if ran.ride == 0:
				into = longest
				longest = 0.0
			ran.ride += 1
			if same and not (_hers() == was and hero.hp == 40.0 and hero.flasks == 0 and game.run.legs == legs and game.level.rooms.size() == 1 and game.mobs.is_empty()):
				print("      ", [ran.ride, _hers(), hero.hp, hero.flasks, game.run.legs, game.level.rooms.size(), game.mobs.size()])
			pale = maxf(pale, hero.rally - hero.hp)
			same = same and _hers() == was and hero.hp == 40.0 and hero.flasks == 0 and game.run.legs == legs and game.level.rooms.size() == 1 and game.mobs.is_empty()
			if ran.ride > 30 and not game.ride.leaves():
				slowest = minf(slowest, (hero.pos.x - hero.last.x) * 60.0)
				waits += int(hero.pos.x > 76.9 and game.ride.open < Ride.AJAR)
			if game.ride.leaves() and hero.deep > 0.0:
				through = minf(through, Vector2(hero.pos.x - hero.last.x, hero.deep - hero.deep_last).length() * 60.0)
			if open_at < 0 and game.ride.open >= Ride.AJAR:
				open_at = ran.ride
				ran.x = hero.pos.x
		elif game.run.riding:
			ran.again += 1
		elif not _shines() and ran.ride > 0:
			ran.again += 1
		elif ran.ride > 0:
			break
	keys.x = 0.0
	print("      from the doors to the dark %.1f s, dark %d ticks, in the train %.1f s, dark %d ticks. The door was open when she was at column %.1f" % [ran.doors / 60.0, ran.dark, ran.ride / 60.0, ran.again, ran.get("x", 0.0)])
	print("      the longest tick in which something is opened: %.0f ms for the train, %.0f ms for the next district" % [into, longest])
	truth("whoever only runs is through the train in %.1f s" % (ran.ride / 60.0), ran.ride > 120 and ran.ride < RUNNER * 60.0)
	truth("  nothing slows her down (never under %.1f cells a second, and %.1f through the door), and the door never makes her wait" % [slowest, through], slowest > 9.0 and through > 8.0 and waits == 0)
	truth("  on the train she is as she was: life, flasks, weapons, marks and gold %s" % str(was), same)
	truth("  only the pale part of her life is gone (%.0f): with Hot Sake she would be at the door before it opens" % pale, pale == 0.0)
	truth("  and in the next district too, only that life and flasks are full: %s" % str(_hers()), _arrived() and _hers() == was and hero.hp == hero.hp_max and hero.flasks == 2)
	truth("  the train counts once: %d, stop %d" % [game.run.legs, game.run.stop], game.run.legs == legs + 1 if by_map else (game.run.stop == (stop + 1) % game.run.stops.size()))
	truth("  places are only opened in the dark (in the light: %d)" % in_light, in_light == 0)
	truth("  nor is it dark for long: %d and %d ticks" % [ran.dark, ran.again], ran.dark < 45 and ran.again < 90)
	await get_tree().process_frame


## As fast as she can, with one roll after the other, or on her knees. Who hurries like that may see the door still opening, but not stand before it.
func _hurries() -> void:
	for how: String in ["rolling", "on her knees", "jumping", "with blows"]:
		_aboard()
		var t := 0
		var stood := 0
		var at := 0.0
		for i in 1200:
			keys.x = 1.0
			if i % 5 == 0:
				match how:
					"rolling": keys.once = {dodge = true}
					"on her knees": keys.once = {deep = 1.0}
					"jumping": keys.once = {jump = true}
					"with blows": keys.once = {attack = true}
			if game.ride.leaves() or hero.pos.x > 78.2:
				break
			seen()
			t += 1
			if hero.pos.x > 76.9 and game.ride.open < Ride.AJAR:
				stood += 1
			if at == 0.0 and game.ride.open >= Ride.AJAR:
				at = hero.pos.x
		truth("she hurries %s: at the door after %.1f s, it was open when she was at column %.1f, %d ticks too late" % [how, t / 60.0, at, stood], stood < 12)
		_out()
		await get_tree().process_frame


## She stands about for a minute.
func _stays() -> void:
	var dark := _aboard()
	_to(20.0)
	var open: int = game.scenery.stock.size()
	var from: float = game.ride.rode
	var steady := true
	seen(60)
	var at := hero.pos
	for i in 3600:
		seen()
		steady = steady and (game.ride.pace == 1.0 or i < 200) and game.run.riding and _shines()
	var gone: float = game.ride.rode - from
	truth("she stands in it for a minute: it rides on, %.0f cells, and nothing moves her or opens (%d dark ticks before)" % [gone, dark], steady and gone > 1000.0 and hero.pos == at and game.scenery.stock.size() == open and game.ride.brakes < 0)
	truth("  and then she goes on, out at the door", _out() > 0 and _arrived())
	await get_tree().process_frame


## She goes back when the train has begun to brake.
func _turns_round() -> void:
	for x: float in [52.0, 60.0, 72.0]:
		_aboard()
		_to(x)
		var back := _to(5.0)
		var stands: bool = game.ride.stands() and game.ride.open == 1.0 and game.scenery.pace == 0.0
		var rode: float = game.ride.rode
		for i in 900:
			seen()
		truth("she turns round at column %.0f and goes all the way back: the train stands, with its door open, and waits" % x, back and stands and game.run.riding and game.ride.rode == rode and game.ride.open == 1.0 and rode == game.scenery.halts)
		truth("  the platform is where the door is, and no mast in front of it (%.1f cells away)" % _mast(), _mast() >= Ride.CLEAR - 0.01)
		truth("  and then she leaves", _out() > 0 and _arrived())
		await get_tree().process_frame


## How far the nearest mast is from the middle of the door.
func _mast() -> float:
	var x: float = game.ride._middle(game.level.rooms[0]) + game.ride.rode - Ride.MASTS.x
	return absf(fposmod(x + Ride.MASTS.y * 0.5, Ride.MASTS.y) - Ride.MASTS.y * 0.5)


## Every way to come to the door: on foot, slowly, rolling, on her knees, in the air, with a blow, from the right.
func _through_the_door() -> void:
	for how: String in ["at a walk", "rolling", "on her knees", "with a jump", "with a jump that ends in it", "with a blow", "from the right", "rolling from the right", "while she shoots"]:
		_aboard()
		var before := _hers()
		var right := "right" in how
		_to(70.0)
		until(func() -> bool: return game.ride.open >= 1.0, 600)
		if right:                                           # as if she had jumped over it
			hero.stand_at(Vector2(81.6, 13.0))
			hero.dir = -1.0
		var way := -1.0 if right else 1.0
		var ticks := 0
		var struck := false
		var hides := []
		var ahead := INF                                    # how far she reaches past the post when she steps behind the wall
		for i in 400:
			keys.x = way * (0.45 if "walk" in how else 1.0)
			var past: float = game.ride.past() if game.run.riding else 0.0
			var near := absf(past)
			if game.ride.leaves() or not game.run.riding:
				keys.x = 0.0                                    # hands off: she goes on by herself
			elif ("rolling" in how or "knees" in how) and near < 3.6 and near > 3.2:
				keys.y = 1.0 if "knees" in how else 0.0
				keys.once = {"deep": 1.0} if "knees" in how else {"dodge": true}
			elif "jump" in how and near < (2.0 if not "ends" in how else 5.6) and hero.grounded:
				keys.once["jump"] = true
				keys.down = {"jump_held": true}
			elif "blow" in how and near < 1.8 and not struck:
				keys.once["attack"] = true
				struck = true
			elif "shoots" in how and near < 1.8 and not struck:
				keys.once["shoot"] = true
				struck = true
			if past * way > 0.5:
				way = -way                                        # over it: back
			seen()
			keys.y = 0.0
			if game.ride.leaves() and _shines():
				hides.append(_hidden())
				if hero.deep > Ride.POSTS.x and hero.deep_last <= Ride.POSTS.x:
					ahead = _ahead()
			if not game.run.riding and _shines():
				ticks = i
				break
		keys.down = {}
		keys.x = 0.0
		truth("%s: she goes through it and is in the next district (%.1f s)" % [how, ticks / 60.0], ticks > 0 and _arrived() and _hers() == before)
		truth("  and through the opening: nothing of her is to be seen on the wall beside it (%d ticks, %.2f cells), and nothing cut off before she is in it (%.2f)" % [hides.size(), hides.max() if hides else INF, ahead],
				hides.size() > 8 and hides.max() < 0.001 and ahead < FOOT)
		await get_tree().process_frame


## Out of a jump that ends anywhere in the doorway. In its middle and a little past it she goes on as she came. Further on she turns round. In both her legs run the way
## she goes, she keeps her pace, and nothing hides any of her as long as she stands before the wall.
func _comes_down_in_it() -> void:
	for right: bool in [false, true]:
		var side := -1.0 if right else 1.0
		var lands := []
		var wrong := []
		var turned := 0
		for k in 24:
			_aboard()
			_to(70.0)
			until(func() -> bool: return game.ride.open >= 1.0, 600)
			var off := (4.3 if right else 5.5) - k * 0.08       # she jumps off so far before the middle, always with the same run-up: so she comes down 0.08 further on every time
			hero.stand_at(Vector2(game.ride._middle(game.level.rooms[0]) - (off + (0.4 if right else 4.0)) * side, 13.0))
			hero.dir = side
			var land := NAN
			var back := 0.0
			var pace := INF
			var ahead := INF
			var hides := 0.0
			for i in 400:
				if not game.ride.leaves():
					keys.x = side
					if hero.grounded and not is_nan(off) and game.ride.past() * side > -off:
						off = NAN
						keys.once["jump"] = true
						keys.down = {} if right else {"jump_held": true}      # a short one from there: she has little room to run
				seen()
				if not game.run.riding or not _shines() or (hero.grounded and not game.ride.leaves() and game.ride.past() * side > 1.5):
					break                                       # she is out, or came down behind it
				if game.ride.leaves():
					keys.x = 0.0
					if is_nan(land):
						land = game.ride.past() * side
						turned += int(game.ride.way != side)
					hides = maxf(hides, _hidden())
					if hero.deep > Ride.POSTS.x and hero.deep_last <= Ride.POSTS.x:
						ahead = _ahead()
					if hero.deep > 0.0:
						if game.ride.way == side:               # who turns round slides on for a moment, as everywhere
							back = maxf(back, (hero.last.x - hero.pos.x) * side)
						pace = minf(pace, Vector2(hero.pos.x - hero.last.x, hero.deep - hero.deep_last).length() * 60.0)
			keys.down = {}
			keys.x = 0.0
			if is_nan(land):
				continue
			lands.append(snappedf(land, 0.01))
			if back > 0.001 or pace < (8.0 if land < Ride.ROOM - 0.1 else 5.0) or ahead > FOOT or hides > 0.001:
				wrong.append([snappedf(land, 0.01), back, pace, ahead, hides])
			await get_tree().process_frame
		lands.sort()
		var gap := 0.0
		for i in range(1, lands.size()):
			gap = maxf(gap, lands[i] - lands[i - 1])
		truth("she comes down in the doorway%s, %d times from %.2f to %.2f past its middle: her legs run the way she goes, and nothing is cut off before she is in it. %d times she turns round %s" % [" from the right" if right else "", lands.size(), lands[0], lands[-1], turned, str(wrong)],
				wrong.is_empty() and lands[0] < 0.0 and lands[-1] > 0.75 and gap < 0.25 and turned > 0 and turned < lands.size() / 2)


## How far her drawing reaches past the post ahead of her, in cells of the picture. She steps behind the wall now: whatever is there goes out in one tick.
func _ahead() -> float:
	var ride: Ride = game.ride
	var middle: Vector2 = game.cam + game.view * 0.5
	hero.place(1.0)
	ride.show_at(1.0, middle)
	var box: Rect2 = hero.sprite.frame().dst
	var reach := (box.end.x if hero.sprite.flip == (ride.way < 0.0) else -box.position.x) * hero.scale.x / Art.CELL
	return reach - (ride._post(ride.way, middle.x) - hero.position.x / Art.CELL) * ride.way


## How far she is to be seen beyond the opening on her way out, in cells of the picture: the opening is as wide as the door, both halves are in the wall, and the wall is
## as thick as it is drawn. As long as she is before its front nothing may hide her, and from there on it does, on both sides.
func _hidden() -> float:
	var ride: Ride = game.ride
	var door: Dictionary = game.level.rooms[0].data.marks.door
	var middle: Vector2 = game.cam + game.view * 0.5
	hero.place(1.0)
	ride.show_at(1.0, middle)
	var worst := 0.0
	for side: float in [-1.0, 1.0]:
		var half: Array = ride.halves[int(side > 0.0)][0]              # the half on this side, which is half as wide as the door
		var inner: float = float(half[2]) + (0.0 if side > 0.0 else (float(door.to) - float(door.from)) * 0.5)
		var post: float = door.to if side > 0.0 else door.from
		worst = maxf(worst, (post - inner) * side)
		var ends: float = ride.sees.y if side > 0.0 else ride.sees.x
		if hero.deep <= Ride.POSTS.x:
			worst = maxf(worst, 9.0 if is_finite(ends) else 0.0)
		else:
			for deep: float in [Ride.POSTS.x, Ride.POSTS.y]:
				worst = maxf(worst, (ends - middle.x - (post - middle.x) * Scenery.FAR / (Scenery.FAR + deep)) * side)
	return worst


## The key that begins again, in every part of the ride.
func _begins_again_there() -> void:
	for how: String in ["while the doors shut", "in the dark before", "when the picture opens", "on the way", "while it brakes", "when it stands", "in the doorway", "while the picture closes", "in the dark after"]:
		_to_the_train()
		until(func() -> bool: return game.train.gone >= 5, 200)
		if how != "while the doors shut":
			var there := func() -> bool: return false
			match how:
				"in the dark before": there = func() -> bool: return game.goes_on and game.hud.iris < 0.01
				"when the picture opens": there = func() -> bool: return game.run.riding and _shines()
				"on the way": there = func() -> bool: return game.run.riding and hero.pos.x > 30.0
				"while it brakes": there = func() -> bool: return game.ride.brakes > 40
				"when it stands": there = func() -> bool: return game.ride.stands() and game.ride.open > 0.4
				"in the doorway": there = func() -> bool: return game.ride.out == 3
				"while the picture closes": there = func() -> bool: return game.ride.out > Ride.SHUTS + 8
				"in the dark after": there = func() -> bool: return game.run.riding and game.ride.out > 8 and game.hud.iris < 0.01
			for i in 1500:
				if there.call():
					break
				keys.x = 1.0
				seen()
		var riding: bool = game.run.riding
		keys.x = 0.0
		game.bot = null
		_key(KEY_R, true)
		seen()
		_key(KEY_R, false)
		seen()
		game.bot = keys
		var ticks := 0
		for i in 400:
			seen()
			ticks += 1
			if _shines() and game.ending == 0 and not game.run.riding and game.level.rooms[0].name != "train_01" and game.hud.iris_goal == 1.0:
				break
		truth("she begins again %s: a new run, after %d ticks, without gold and marks" % [how, ticks], ticks < 200 and _clean() and not game.train.rides() and not game.goes_on and game.run.legs == 0 and (not by_map or (game.road.gold.purse.has == 0 and hero.sword.plus == 0 and hero.gun.plus == 0)) and hero.hp == hero.hp_max and (riding or how in ["while the doors shut", "in the dark before"]))
		alone()
		await get_tree().process_frame


## --ride=0: it leads straight into the next district, as ever.
func _left_out() -> void:
	game.run.with_ride = false
	_to_the_train()
	var was := _hers()
	var dark := 0
	longest = 0.0
	var rode := false
	for i in 600:
		seen()
		dark += int(not _shines())
		rode = rode or game.run.riding
		if dark > 0 and _shines():
			break
	truth("without the ride the train leads straight into the next district, %d dark ticks, the longest %.0f ms" % [dark, longest], not rode and _arrived() and _hers() == was)
	game.run.with_ride = true
	await get_tree().process_frame


## Random keys, all the way.
func _wild(many: int) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 12
	var wrong := []
	var longest_ := 0
	for n in many:
		_aboard()
		var was := _hers()
		var ticks := 0
		for i in 20000:
			ticks += 1
			if i % 14 == 0:
				keys.x = [-1.0, 0.0, 1.0, 1.0, 1.0][dice.randi_range(0, 4)]
				keys.y = [0.0, 0.0, 1.0, -1.0][dice.randi_range(0, 3)]
				keys.down = [{}, {attack_held = true}, {shoot_held = true}, {jump_held = true}][dice.randi_range(0, 3)]
			for k: String in ["attack", "jump", "dodge", "shoot", "heal"]:
				if dice.randf() < 0.05:
					keys.once[k] = true
			seen()
			if game.run.riding and (hero.pos.x < -0.5 or hero.pos.x > 83.0 or hero.pos.y > 13.1 or hero.pos.y < 7.9):
				wrong.append([n, i, "she is at", hero.pos])
				break
			if not game.run.riding and _shines():
				break
		keys.down = {}
		longest_ = maxi(longest_, ticks)
		if not _arrived() or _hers() != was:
			wrong.append([n, "she arrives", _arrived(), _hers()])
		await get_tree().process_frame
	truth("%d rides with random keys, the longest %.0f s: she always comes out as she went in %s" % [many, longest_ / 60.0, str(wrong.slice(0, 4))], wrong.is_empty())
