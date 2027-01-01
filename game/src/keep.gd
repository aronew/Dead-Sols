class_name Keep
extends RefCounted
## Writes down what stays (Progress), and with it the run as it is right now, so that somebody can stop at any moment and go on with it later. docs/saving.md has the rules.
##
## Every class that has something to keep has the same two functions: keeps() says what, takes(d) has it again. _all is the list of them. What belongs to the run is written
## once a second if something is another way than before, and in the same tick when it counts: she falls, pays, drinks, takes a weapon, learns a move, or comes into another district or
## into the train. It is always one text, so nothing in it can be there twice.
##
## Going on, the district is laid out again from the same number, and so all of it lies and stands as it did. Then those who have fallen are taken away, and everybody else in the
## list has his part back. She stands at the door by which she came into the place she was in, and nobody has seen her yet.

const HERE := "user://deadsols.json"
const OWN := ["--touch", "--calm", "--new"]      ## the web page adds these: with them it is still the run as it is meant
const OFTEN := 60                     ## ticks between two writings, if nothing counts more
const BEGINS := -1                    ## she has come in by no door: this is where the district begins, or the train,
const PORT := -2                      ## or she has come out of the teleporter
const IN := 2.5                       ## so far behind her door she stands
const MERCY := 90                     ## so long nobody hurts her there. Nobody notices her either, before she does something (Main.calm)
const TRAINS := 9999                  ## no run has taken more

## What the text of a run looks like: these names, and behind each of them something of the same kind. A list with one thing in it stands for any number of them.
## Who adds something to the list of those who keep something need not write it down here. He gets only what he has kept himself: an older run says nothing of him.
const LOOKS := {"id": "", "at": 0.0, "area": "", "places": 0.0, "says": "", "parts": {
	"run": {"legs": 0.0, "dice": 0.0, "map": 0.0, "drawn": [0.0], "instead": [0.0], "wash": false, "riding": false, "sign": 0.0},
	"she": {"room": 0.0, "door": 0.0},
	"hours": {"time": 0.0, "falling": false, "left": 0.0, "clouds": 0.0, "rain": 0.0, "wet": 0.0, "mine": [[0.0, false, 0.0, 0.0, 0.0, 0.0]]},
	"game": {"fallen": [0.0], "cleared": [[0.0, false]], "met": [""], "secrets": [[false, false]]},
	"hero": {"life": 0.0, "flasks": 0.0, "sword": ["", 0.0], "gun": ["", 0.0], "shoots": false, "cuts": 0.0},
	"drinks": {"had": [""], "ride": 0.0, "taken": "", "dealt": false, "tray": [""], "shown": [""], "bags": [[""]], "runs": 0.0},
	"road": {"places": 0.0, "been": [[0.0, 0.0, 0.0]], "finds": [["", 0.0, 0.0, false, false, false, false]]},
	"ports": {"awake": [0.0]},
	"gold": {"has": 0.0, "lies": [[0.0, 0.0, 0.0, 0.0]]},
	"sols": {"sols": 0.0, "plans": [""]},
	"lesson": {"owes": "", "used": false, "stood": 0.0, "seen": [0.0]},
	"people": {"told": [""]}}}

var game: Node
var on := false                       ## is anything written down at all?
var back := {}                        ## the run she goes on with, until all of it lies there again. Empty: it is a new one, or she is in it already
var id := ""                          ## the name of this run. "": there is none, or it is over
var came := [0, BEGINS]               ## the room she is in, and which of its doors she came in by
var since := 0                        ## ticks since something was written down
var was := {}                         ## and what that was, without the hour
var had := 0                          ## her gold a tick ago
var counts: Array = []                ## what she carries and has drunk: if that is another way it is written down at once
var page: JavaScriptObject            ## the web page keeps the text (web/index.html). null: a file does
var _calls: JavaScriptObject          ## and asks for it when it is left. Whoever lets go of this is not called any more
var asks_new := false                 ## somebody wants a new run, whatever was left
var longest := 0                      ## the longest time a writing took, in microseconds


# ------------------------------------------------------------------ the beginning
## Before anything is opened: reads what has been kept, and finds out whether there is a run to go on with.
func opens(game_: Node) -> void:
	game = game_
	var asked := OS.get_cmdline_user_args()
	Progress.file = ""
	for a in asked:
		if a.begins_with("--keep="):                           # --keep=FILE   for tests and pictures: all of it is in this file, whatever else is asked for
			Progress.file = a.trim_prefix("--keep=")
	var meant: bool = Array(asked).all(func(a: String) -> bool: return a in OWN) and game.run.route and game.get_tree().current_scene == game and game.get_script().resource_path == "res://src/main.gd"
	on = meant or Progress.file != ""
	if on and OS.has_feature("web"):
		page = JavaScriptBridge.get_interface("deadsols")
		on = page != null
	if not on:
		return
	if page:
		_calls = JavaScriptBridge.create_callback(func(_a: Array) -> void: now())
		page.now = _calls
	elif Progress.file == "":
		Progress.file = HERE
	Progress.read(_reads())
	for m: String in Progress.moves:
		Moves.learn(m)
	game.best = maxi(int(Progress.best.get("places", 0)) - 1, 0)
	if Progress.newer:                                         # what is hers she has, but nothing is written over it, so there is no run to go on with either
		on = false
		return
	if Progress.run and game.run.route:
		if "--new" in asked or asks_new or not _fits(Progress.run):          # --new   a new run, whatever was left
			if _like(Progress.run, LOOKS):                     # her gold goes where it goes when she falls
				Shop.rests(int(Progress.run.parts.gold.has))
			Progress.ends(Progress.run.id)
		else:
			back = Progress.run
			game.run.takes(back.parts.run)
			game.thrown = 0 if game.run.riding else int(back.parts.run.dice)


## Everybody who has something to keep, by the name it is written down under, in the order in which they have it back. Road comes after Hero: what she carries lies in no case.
func _all() -> Array:
	return [["run", game.run], ["she", self], ["hours", game.hours], ["game", game], ["hero", game.hero], ["drinks", game.drinks], ["road", game.road], ["ports", game.road.ports], ["gold", game.road.gold], ["sols", game.road.sols],
		["lesson", game.lesson], ["people", game.people]]


## The district lies there again as it was laid out, or the train. Now everything in it is as she left it.
func puts_back() -> void:
	for q: Array in _all() if back else []:
		if q[0] != "run" and back.parts.has(q[0]):             # that was the first of all (opens)
			q[1].takes(back.parts[q[0]])


## Where she stands when the picture opens. first: where she would if she had not been here before.
func spot(first: Vector2) -> Vector2:
	return stands(game.level.rooms[came[0]], came[1]) if back else first


## Does she go on where the run began, and has not left that room yet?
func sets_out() -> bool:
	return not back.is_empty() and back.parts.run.legs == 0 and not back.parts.run.riding and back.parts.she.room == 0 and back.parts.she.door == BEGINS


## Is this the room she goes on in, or one beside it? Whoever stands there is there before the picture opens.
func near(room: int) -> bool:
	return not back.is_empty() and (room == came[0] or game.level.rooms[came[0]].doors.any(func(q: Array) -> bool: return q[2] == room))


## Behind this door of a room.
func stands(r: Room, door: int) -> Vector2:
	if door == PORT:
		for p: Ports.Port in game.road.ports.all:
			if p.room == r:
				return p.at
	if door < 0 or door >= r.doors.size():
		return r.begin()
	var at := r.out(IN if r.doors[door][0] == 0 else r.w - IN, r.doors[door][1])
	return Vector2(at.x, game.level.floor_below(at.x, at.y - 0.6))


## The picture is about to open. goes_on: on a run that has begun already.
func begins(goes_on: bool) -> void:
	game.run.again = {}
	if back:
		id = back.id
		var doors: Array = game.level.rooms[came[0]].doors
		if came[1] >= 0 and came[1] < doors.size():
			game.hero.dir = 1.0 if doors[came[1]][0] == 0 else -1.0
		game.road.ports.mercy = MERCY
		game.fought = game.left_in(game.here) > 0                # those of other rooms have come as well, and here it may have been quiet for long
		game.hud.moved = true                                  # she has read the title
		game.hud.intro = 0.0
		back = {}
	else:
		came = [0, BEGINS]
		if on and not goes_on:
			id = "%x-%x" % [int(Time.get_unix_time_from_system() * 1000.0), randi()] if game.run.route else ""
			Progress.best.runs = int(Progress.best.get("runs", 0)) + 1
			Progress.changed()
	had = 0
	counts.clear()
	was = {}


# ------------------------------------------------------------------ on the way
## She comes into another room.
func enters(room: int) -> void:
	if game.road == null:
		return
	came = [room, BEGINS]
	if game.road.ports.busy():
		came[1] = PORT
		return
	var doors: Array = game.level.rooms[room].doors
	var leads := range(doors.size()).filter(func(k: int) -> bool: return doors[k][2] == game.here)
	if leads.is_empty():                                       # nobody has seen how she got here: the nearest one that leads anywhere
		leads = range(doors.size()).filter(func(k: int) -> bool: return doors[k][2] >= 0)
	var off := func(k: int) -> float: return stands(game.level.rooms[room], k).distance_squared_to(game.hero.pos)
	if leads:
		came[1] = leads.reduce(func(a: int, b: int) -> int: return b if off.call(b) < off.call(a) else a)


## After every tick, also one in which the world stands still.
func tick() -> void:
	if not on:
		return
	since += 1
	var much := Progress.stale
	if game.road and id:
		var hero: Hero = game.hero
		var gun := hero.carries(true)
		var now_ := [game.drinks.had.size(), hero.carries(false).name, hero.carries(false).plus, gun.name if gun else "", gun.plus if gun else 0]
		var gold: int = game.road.gold.purse.has
		much = much or now_ != counts or gold < had
		counts = now_
		had = gold
	if much or since >= OFTEN:
		writes(much)


## All of it, at once: the game is shut, or its page is left.
func now() -> void:
	if on and back.is_empty():
		writes(true)


## The run is over: she has fallen, or somebody wants a new one. From here on nobody can go back to it.
func ends() -> void:
	if on and id:
		_goes_far()
		Progress.ends(id)
		id = ""
		_writes()


## sure: also if nothing is another way but the hour.
func writes(sure := false) -> void:
	since = 0
	_goes_far()
	if id and game.ending == 0:                                # while the picture closes she is between two places. What counts is written: where she was, and where she will be
		var began := Time.get_ticks_usec()
		var parts := {}
		for q: Array in _all():
			parts[q[0]] = q[1].keeps()
		var now_ := parts.duplicate()
		now_.erase("hours")
		if now_ != was or sure:
			was = now_
			Progress.run = {"id": id, "at": _later(), "area": game.run.area(), "places": game.road.places, "says": says(), "parts": parts}
			Progress.changed()
		longest = maxi(longest, Time.get_ticks_usec() - began)
	if Progress.stale:
		_writes()


## The later one counts when there are two copies of a run. So this never goes back, also if the clock here is behind that of the device she comes from.
func _later() -> float:
	var last := float(Progress.run.get("at", 0.0))
	return maxf(snappedf(Time.get_unix_time_from_system(), 0.001), last + 0.001)


## Where she is, for the cover of the page.
func says() -> String:
	var n: int = game.road.places
	var where: String = "On the train" if game.run.riding else (Run.CALLED[game.run.area()] as String).capitalize().replace(" Of ", " of ")
	return "%s, %d %s" % [where, n, "place" if n == 1 else "places"]


## How far she ever got.
func _goes_far() -> void:
	if game.road == null or id == "":
		return
	for q: Array in [["places", game.road.places], ["trains", game.run.legs]]:
		if q[1] > int(Progress.best.get(q[0], 0)):
			Progress.best[q[0]] = q[1]
			Progress.changed()


func keeps() -> Dictionary:
	return {"room": came[0], "door": came[1]}


func takes(d: Dictionary) -> void:
	came = [int(d.room), int(d.door)]


# ------------------------------------------------------------------ the text
func _reads() -> String:
	if page:
		return str(page.text)
	var all := ["", ".new", ".old"].map(func(end: String) -> String: return FileAccess.get_file_as_string(Progress.file + end) if FileAccess.file_exists(Progress.file + end) else "")
	for t: String in all:
		if Progress.whole(t):
			return t
	return all[0]


## The new text lies there whole before the old one is touched, and the old one stays beside it.
func _writes() -> void:
	var began := Time.get_ticks_usec()
	var text := Progress.text()
	if page:
		page.write(text)
	else:
		var f := FileAccess.open(Progress.file + ".new", FileAccess.WRITE)
		if f == null or not f.store_string(text):              # nowhere to write: it is asked for again with the next change
			return
		f.close()
		if FileAccess.file_exists(Progress.file):
			DirAccess.rename_absolute(Progress.file, Progress.file + ".old")
		DirAccess.rename_absolute(Progress.file + ".new", Progress.file)
	Progress.stale = false
	longest = maxi(longest, Time.get_ticks_usec() - began)


# ------------------------------------------------------------------ does it fit?
## Can she go on with this one? It may be broken, or from before a change to the maps, the rooms or who stands in them.
func _fits(d: Dictionary) -> bool:
	if not _like(d, LOOKS):
		return false
	var p: Dictionary = d.parts
	if p.run.legs < 0 or p.run.legs > TRAINS or not p.run.drawn.all(func(n: float) -> bool: return not game.run.map_of(int(n)).is_empty()) or game.run.map_of(int(p.run.map)).is_empty():
		return false
	var arms: Array = [[p.hero.sword[0], Arm.SWORDS], [p.hero.gun[0], Arm.GUNS]] + p.road.finds.map(func(q: Array) -> Array: return [q[0], Arm.SWORDS + Arm.GUNS])
	if arms.any(func(q: Array) -> bool: return not q[0] in q[1]) or (p.drinks.had + p.drinks.tray + p.drinks.shown).any(func(n: String) -> bool: return not Drinks.LIST.has(n)):
		return false
	var r := Run.new()
	r.route = game.run.route
	r.which = "new"
	r.maps = game.run.maps
	r.areas = game.run.areas
	r.takes(p.run)
	if r.area() != d.area or (r.area() != "station" and not Later.here(r.area())):
		return false
	var level := Level.new()
	if not p.run.riding:
		r.begin(int(p.run.dice))
		if r.layout.get("area", "station") != d.area:
			return false
	r.lay(level)
	var due := []
	for q: Room in r.in_order(level) if not p.run.riding else []:
		for e: Dictionary in r.foes(q, r.far(q)):
			due.append([q.index, e])
	return signs(level, due) == int(p.run.sign) and p.she.room >= 0 and p.she.room < level.rooms.size()


## A number that says where all rooms lie, what there is to find in them and who stands where: if it is the same, the district is.
static func signs(level: Level, due: Array) -> int:
	return hash([level.rooms.map(func(r: Room) -> Array: return [r.name, r.at, r.w, r.h, r.doors.map(func(q: Array) -> Array: return [q[0], q[1], q[2]]), r.data.get("find"), r.data.get("port")]),
		due.map(func(q: Array) -> Array: return [q[0], q[1].kind, float(q[1].x), float(q[1].y)])])


static func _like(what: Variant, how: Variant) -> bool:
	if how is Dictionary:
		return what is Dictionary and (how as Dictionary).keys().all(func(k: String) -> bool: return what.has(k) and _like(what[k], how[k]))
	if how is Array:
		if not what is Array or (how.size() > 1 and what.size() != how.size()):
			return false
		return range(what.size()).all(func(k: int) -> bool: return _like(what[k], how[k] if how.size() > 1 else how[0]))
	if how is float:
		return (what is float and is_finite(what)) or what is int
	return typeof(what) == typeof(how)
