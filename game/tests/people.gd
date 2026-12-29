extends Node
## Those who live on the train: do they greet her in time and turn back to their own things, are all three there and alive, has every drawing its points, and does every move they have lead back to the idle?
##   godot --headless --path game --fixed-fps 60 res://tests/people.tscn
## And to look at one of them, with a picture out of art/arms in Kuri's hands if one is named:
##   godot --path game --fixed-fps 60 res://tests/people.tscn -- --rooms=train --at=44.3,13 --only=none --still --hour=20 --weather=1 --bare --moves=kuri:greet,take,listen,strike,give --weapon=long_closed --film=FOLDER:0-300/3

const MOVES := {
	"nagi": ["idle", "busy", "greet", "near", "offer", "wait", "back", "taken", "leave"],
	"kuri": ["idle", "tap", "greet", "take", "holds", "listen", "strike", "give", "sorry"],
	"momo": ["idle", "knock", "greet", "offer", "take", "feed", "back"]}
const POINTS := {"nagi": ["trayA", "trayB", "glass0", "glass1", "glass2", "pinch"], "kuri": ["lay", "lay1", "hammer", "face"], "momo": ["hand", "knock"]}

class Keys extends Bot:
	var way := 0.0
	var use := false                      ## the key which uses things, and shoots elsewhere
	var shoot := false                    ## the one which only shoots

	func fill(pad: Pad) -> void:
		pad.take = use and not pad.take_held
		pad.take_held = use
		pad.shoot = pad.take or shoot and not pad.shoot_held
		pad.shoot_held = use or shoot
		pad.x = way


var main: Node
var keys := Keys.new()
var clock := 0
var done := {}                            ## who -> what he has done, one after the other: [what, where she was, when]
var bad := 0
var thing: Sprite2D                      ## what Kuri has in his hands, to look at


func _ready() -> void:
	main = (load("res://main.tscn") as PackedScene).instantiate()
	var moves := ""
	var weapon := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--moves="):
			moves = a.get_slice("=", 1)
		if a.begins_with("--weapon="):
			weapon = a.get_slice("=", 1)
	if moves == "":
		main.run.fixed = ["train"]
	add_child(main)
	await get_tree().process_frame
	if moves:
		main.people.led = true
		if weapon:
			_gives(weapon)
		main.people.play(moves.get_slice(":", 0), Array(moves.get_slice(":", 1).split(",")))
		return
	if main.run.which or main.run.by_hand:                           # behind the red door the same train has to come again, or nobody is left to look at
		print("PEOPLE: start it without a map: --rooms=train --only=none")
		get_tree().quit(1)
		return
	main.set_physics_process(false)
	_lives()
	_shoots()
	_asks()
	print("PEOPLE: %s" % ("all good" if bad == 0 else "%d FAIL" % bad))
	get_tree().quit(mini(bad, 1))


func _gives(n: String) -> void:
	thing = Sprite2D.new()
	thing.texture = Art.picture("res://art/arms/%s.png" % n)
	thing.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	thing.scale = Vector2.ONE * 2.0 * Art.CELL / thing.texture.get_width()
	main.people.add_child(thing)


func _process(_d: float) -> void:
	if thing:
		var at: Transform2D = main.people.lies()
		thing.position = at.origin * Art.CELL
		thing.rotation = at.get_rotation() - PI


func _says(good: bool, what: String) -> void:
	if not good:
		bad += 1
		print("FAIL ", what)


## One tick, with her going this way. What each of them has begun to do meanwhile is written down.
func _goes(way: float) -> void:
	keys.way = way
	main._physics_process(0.0)
	for who: String in main.people.drawn:
		var now: String = main.people.does(who)
		if done[who].is_empty() or done[who][-1][0] != now:
			done[who].append([now, main.hero.pos.x, clock])
	clock += 1


func _did(who: String) -> Array:
	return done[who].map(func(q: Array) -> String: return q[0])


## What they do by themselves when she comes, stops, and goes on.
func _lives() -> void:
	var people: People = main.people
	var hero: Hero = main.hero
	main.bot = keys
	for who: String in MOVES:
		done[who] = []
	# ---- she runs past all three
	hero.spawn(Vector2(8.0, 13.0))
	for t in 700:
		_goes(1.0 if hero.pos.x < 75.0 else 0.0)
	for q: Array in people.them:                                     # Nagi lifts a glass to her
		var greets: Array = done[q[0]].filter(func(d: Array) -> bool: return d[0] == ("busy" if q[0] == "nagi" else "greet") and d[1] < q[1].x)
		_says(greets.size() == 1 and q[1].x - greets[0][1] > 4.0, "%s greets her %s, as she runs past him at %.1f" % [q[0], greets, q[1].x])
	_says(people.told.size() == 3 and people.told.values().all(func(t: int) -> bool: return t > 0), "who they are has not been told: %s" % people.told)
	print("she runs past: ", MOVES.keys().map(func(who: String) -> String: return "%s %s" % [who, _did(who)]))
	# ---- and stops in front of each of them, stays, and goes on
	for q: Array in people.them:
		var who: String = q[0]
		hero.spawn(Vector2(5.0, 13.0))
		for t in People.AGAIN:                                       # nobody is there for a while
			_goes(0.0)
		for one: String in MOVES:
			done[one] = []
		var told: int = people.told[who]
		hero.spawn(Vector2(q[1].x - 14.0, 13.0))
		for t in 700:
			_goes(1.0 if hero.pos.x < q[1].x - 3.6 or t > 520 else 0.0)
		_says(people.told[who] > told, "%s is told again" % who)
		match who:
			"nagi": _says(_in_order(_did(who), ["busy", "near", "offer", "wait", "back", "near", "leave"]), "Nagi does %s" % [_did(who)])
			"kuri": _says(_in_order(_did(who), ["greet", "idle"]) and not _did(who).any(func(n: String) -> bool: return n in ["take", "holds", "strike"]), "without a road Kuri does %s" % [_did(who)])
			"momo": _says(_in_order(_did(who), ["greet", "offer", "back", "idle"]), "Momo does %s" % [_did(who)])
		print("she stops at %s: %s" % [who, _did(who)])
	# ---- nobody is there: now and then each of them has something to do
	for one: String in MOVES:
		done[one] = []
	hero.spawn(Vector2(6.0, 13.0))
	for t in 2400:
		_goes(0.0)
	for q: Array in [["nagi", "busy"], ["kuri", "tap"], ["momo", "knock"]]:
		_says(_did(q[0]).count(q[1]) >= 2, "%s does nothing for 40 seconds: %s" % [q[0], _did(q[0])])
	print("nobody is there: ", MOVES.keys().map(func(who: String) -> String: return "%s %s" % [who, _did(who)]))
	main.start()
	_says(people.told.is_empty(), "a new run, and who they are is known already")
	main.bot = null


## She stands in front of each of them and presses the key: no shot. The one which only shoots does, there as anywhere.
func _shoots() -> void:
	for q: Array in main.people.them:
		var hero: Hero = main.hero
		var gun: Arm = hero.gun
		for off: float in [-2.6, -1.0, 1.5]:
			hero.spawn(Vector2(q[1].x + off, 13.0))
			main.bot = keys
			var was: int = gun.get("fired")
			for t in 40:
				keys.use = t % 10 < 6
				main._physics_process(0.0)
			keys.use = false
			_says(gun.get("fired") == was, "the key which uses things shoots at %s" % q[0])
			if main.road:
				main.road.forge.leaves()                             # Kuri has been asked by it
			for t in 40:
				keys.shoot = t > 8
				main._physics_process(0.0)
			keys.shoot = false
			_says(gun.get("fired") != was, "the key which shoots does not, beside %s" % q[0])
	main.bot = null
	print("the key which uses things shoots at nobody")


## These come one after the other, whatever is in between.
func _in_order(all: Array, want: Array) -> bool:
	var i := 0
	for n: String in all:
		if i < want.size() and n == want[i]:
			i += 1
	return i == want.size()


## So many drawings of it begin on the first of these ticks or later, and before the second.
func _left_out(c: Art.Clip, ticks: Array) -> int:
	var n := 0
	var at := 0
	for f: Art.Frame in c.frames:
		n += int(not ticks.is_empty() and at >= ticks[0] and at < ticks[1])
		at += f.ticks
	return n


func _asks() -> void:
	var people: People = main.people
	people.led = true
	for who: String in MOVES:
		_says(people.drawn.has(who), "%s is not there" % who)
		if not people.drawn.has(who):
			continue
		var s: InkSprite = people.drawn[who]
		_says(s.flip, "%s looks away from her" % who)
		for m: String in MOVES[who]:
			_says(s.clips.has(m), "%s has no move %s" % [who, m])
			if not s.clips.has(m):
				continue
			for f: Art.Frame in s.clips[m].frames:
				for p: String in POINTS[who]:
					_says(f.at.has(p), "%s, %s: a drawing without the point %s" % [who, m, p])
			people.play(who, [m])
			var seen := {}
			for i in s.clips[m].total + 2:
				seen[s.index] = true
				main._world_tick()
			var all: int = s.clips[m].frames.size() - _left_out(s.clips[m], People.SKIPS.get(m, {}).get(who, [])) - _left_out(s.clips[m], [People.LEAVES_OFF.get(m, 99999), 99999])
			_says(seen.size() == all, "%s, %s: %d of %d drawings were shown" % [who, m, seen.size(), all])
			_says(people.does(who) == ("idle" if not s.clips[m].loop else m), "%s goes on with %s after %s" % [who, people.does(who), m])
		people.play(who, ["idle"])
		print(who, " ", MOVES[who].map(func(m: String) -> String: return "%s %d" % [m, s.clips[m].total if s.clips.has(m) else 0]))
	people.clear()
	_says(people.drawn.is_empty() and people.them.is_empty() and not Art.sets.has("momo"), "somebody stays behind")
