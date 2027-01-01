class_name Drinks
extends RefCounted
## Nagi's drinks. On each of the first three rides of a run she holds out a tray with three glasses, and the hero takes one of them or none. What she has
## drunk changes one move of hers until the run is over. Here is the list of them, what stands on the tray, and what she has drunk. What a drink does stands
## in a file of its own, drinks/ID.gd (Drink), and the game calls it from here at fixed moments: docs/drinks.md says when.

const BOLD := "BOLD"
const COOL := "COOL"
const STRANGE := "STRANGE"
const MOODS := [BOLD, COOL, STRANGE]
const COLOURS := {BOLD: Color("ff8f3d"), COOL: Color("8fd3ff"), STRANGE: Color("ff77b7")}      ## in the glass, on its card, and the second tone of all it does
const RIDES := 3                      ## on so many rides of a run there is a tray,
const GLASSES := 3                    ## with so many on it
const NEVER := [["pinwheel", "upside"], ["barrel", "swap"]]      ## Of these two only one is ever served in the same run
const NODS := 24                      ## ticks a glass nods after its drink has done something

## name, mood, rule and says are what she reads. gun: it needs one. later: it is not there from the start.
const LIST := {
	"pinwheel": {name = "Pinwheel", mood = BOLD, gun = false, later = false,
		rule = "Your second jump is also a cut, all around you.",
		says = "Careful. This one spins the room, and everybody in it."},
	"hops": {name = "Extra Hops", mood = BOLD, gun = false, later = false,
		rule = "Every enemy you hit in the air gives you one more jump.",
		says = "Beer has hops. Now you do too."},
	"express": {name = "Express", mood = BOLD, gun = false, later = false,
		rule = "While a kill makes you fast, you run straight through people and cut them.",
		says = "This one does not stop at every station."},
	"nospill": {name = "No Spill", mood = BOLD, gun = false, later = true,
		rule = "Roll in the middle of a swing, and the swing goes on after the roll.",
		says = "Move how you like. My glass stays full."},
	"onme": {name = "Drinks on Me", mood = BOLD, gun = false, later = true,
		rule = "Slam down, and everybody near slides to your feet.",
		says = "Say it loud and watch them come running."},
	"barrel": {name = "Barrel Roll", mood = COOL, gun = true, later = false,
		rule = "Every roll loads your gun.",
		says = "Yes, it is a joke. No, I am not sorry."},
	"chaser": {name = "Chaser", mood = COOL, gun = true, later = false,
		rule = "Cut him, shoot him, and your next cut is the big one.",
		says = "First the strong one. Then something to wash it down."},
	"rebound": {name = "Rebound", mood = COOL, gun = false, later = false,
		rule = "Roll into a wall and you shoot back off it.",
		says = "Walls are only shy. Lean in."},
	"hang": {name = "Hang Time", mood = COOL, gun = true, later = true,
		rule = "You do not fall while you shoot.",
		says = "Up there nobody can ask you to pay."},
	"corkscrew": {name = "Corkscrew", mood = COOL, gun = true, later = true,
		rule = "Your shots bend towards the last one you cut.",
		says = "It goes in crooked and it comes out right."},
	"double": {name = "Double Vision", mood = STRANGE, gun = false, later = false,
		rule = "Your shadow repeats every cut a moment later.",
		says = "How many of me do you see? Good. It works."},
	"hisround": {name = "His Round", mood = STRANGE, gun = false, later = false,
		rule = "Roll at the last moment, and his blow hits his friends.",
		says = "This round is on him."},
	"sake": {name = "Hot Sake", mood = STRANGE, gun = false, later = false,
		rule = "After a hit, you run and cut faster until the pale part of your life is gone.",
		says = "It burns at first. Then you will like it."},
	"swap": {name = "Swap Seats", mood = STRANGE, gun = true, later = true,
		rule = "Shoot out of a roll, and you change places with whoever you hit.",
		says = "You did not like your seat? Take his."},
	"upside": {name = "Upside Down", mood = STRANGE, gun = false, later = true,
		rule = "Your jump protects you now, and your roll does not.",
		says = "Same glass, other end. Try not to spill."},
}

var game: Node
var had: Array[String] = []           ## what she has drunk in this run, the first one first,
var works: Array[Drink] = []          ## and those of them that have a file of their own
var ride := 0                         ## which ride of this run it is, or the last one was: 1 for the first
var taken := ""                       ## which glass she took off the tray of this ride
var first: Array[String] = []         ## she has drunk these from the start of every run (--drinks)
var told: Array = []                  ## what stands on the tray of each ride, if somebody has said so (--serve)
var all := false                      ## those that only come later are there too (--bar=all)

var guard := 0                        ## for so many ticks nothing hits her, because a drink says so. A blow or a shot of hers ends that (guards)
var own := false                      ## a blow is going through somebody that is not hers but a drink's (strike)
var stands := Vector2.INF             ## and it comes from here, not from where she stands. INF: from her. Whoever sets it takes it back (drinks/double.gd)
var gives := true                     ## and does what goes through somebody now give life back to her (Hero.won)

var _tray: Array[String] = []
var _dealt := false
var _shown := {}                      ## what has stood on a tray in this run
var _bags := {BOLD: [], COOL: [], STRANGE: []}      ## for each mood: what has not been on the first ride of any run since all of them were
var _dice := RandomNumberGenerator.new()            ## of its own: the dice of the run fall as if there were no bar
var _runs := 0
var _did := {}


# ------------------------------------------------------------------ the list
static func about(id: String) -> Dictionary:
	return LIST[id]


static func colour(id: String) -> Color:
	return COLOURS[LIST[id].mood]


## Those of a list with commas that there are.
static func known(list: String) -> Array[String]:
	var out: Array[String] = []
	for id in list.split(",", false):
		if LIST.has(id):
			out.append(id)
		else:
			print("there is no drink called ", id)
	return out


## The other one of a pair that is never served in one run. "": it has none.
static func never_with(id: String) -> String:
	for q: Array in NEVER:
		if id in q:
			return q[1 - q.find(id)]
	return ""


# ------------------------------------------------------------------ what she has drunk
func has(id: String) -> bool:
	return id in had


## The drink itself, with all it remembers. null: she has not had it, or it has no file.
func of(id: String) -> Drink:
	for d in works:
		if d.id == id:
			return d
	return null


## She drinks it. On a ride it is the one glass she takes off the tray. Returns whether she had not had it yet.
func take(id: String) -> bool:
	if not LIST.has(id) or has(id):
		return false
	had.append(id)
	if game.run.riding:
		taken = id
	var file := "res://src/drinks/%s.gd" % id
	if ResourceLoader.exists(file):
		var d: Drink = (load(file) as GDScript).new()
		d.id = id
		d.game = game
		d.hero = game.hero
		d.colour = colour(id)
		works.append(d)
		d.drunk()
	return true


## May she take this one off the tray? One for each ride.
func may_take(id: String) -> bool:
	return taken == "" and id in serves() and not has(id)


## It has done what it is there for: its glass nods. Only when it really did something.
func did(id: String) -> void:
	_did[id] = game.ticks


## Has it just done something? 1 in that tick, then less, then 0. Its glass nods at that (Bar).
func nod(id: String) -> float:
	var t: int = game.ticks - int(_did.get(id, -NODS))
	return clampf(1.0 - float(t) / NODS, 0.0, 1.0) if t >= 0 else 0.0


## Nothing is left of what she has drunk.
func gone() -> void:
	dropped()
	for d in works:
		d.over()
	works.clear()
	had.clear()
	taken = ""
	_did.clear()


## A new run begins. What the bags still hold stays in them.
func begins() -> void:
	gone()
	ride = 0
	_runs += 1
	_dealt = false
	_tray.clear()
	_shown.clear()
	for id in first:
		take(id)
	taken = ""


## She is in the train: another ride, another tray.
func boards() -> void:
	ride += 1
	taken = ""
	_dealt = false
	_tray.clear()


# ------------------------------------------------------------------ the tray
## What stands on the tray on this ride, from the left to the right. The same for as long as the ride lasts, also when she has taken one of them (taken).
## Empty: Nagi only greets.
func serves() -> Array[String]:
	if not game.run.riding:
		return []
	if not _dealt:
		_dealt = true
		_dice.seed = hash([game.seed_ if game.seed_ else game.run.rng.seed, _runs, ride])
		if ride <= told.size():
			_tray.assign(told[ride - 1])
		elif ride <= RIDES:
			_tray = _one_of_each() if ride == 1 else _any()
		for id in _tray:
			_shown[id] = true
	return _tray


## Could she have this one? A gun she has to have for some, and nobody drinks the same twice.
func _fits(id: String) -> bool:
	if has(id) or (LIST[id].later and not all and not Shop.pours(id)) or (LIST[id].gun and game.hero.carries(true) == null):
		return false
	var other := never_with(id)
	return other == "" or not (has(other) or _shown.has(other))


## The first ride: one glass of each mood, out of its bag. A bag is only filled again when it is empty, however many runs that takes: so nobody sees the
## same three every time. What does not suit her now stays in it.
func _one_of_each() -> Array[String]:
	var lies: Array = []
	for mood: String in MOODS:
		if _bags[mood].is_empty():
			_bags[mood] = _shuffled(_all_of(mood))
		var out: Array = _bags[mood].filter(_fits)
		if out.is_empty():                                    # nothing in the bag is for her: then once more one that has been out of it already
			out = _shuffled(_all_of(mood).filter(_fits))
		lies.append(out if out else [""])
	var best: Array[String] = []
	for a: String in lies[0]:
		for b: String in lies[1]:
			for c: String in lies[2]:
				var three: Array[String] = [a, b, c]
				if three.any(func(id: String) -> bool: return id != "" and never_with(id) in three):
					continue
				if best.is_empty():
					best = three
				if _ends_well(three):                          # or the last two in the bags could be a pair
					return _out_of_the_bags(three)
	return _out_of_the_bags(best)


func _out_of_the_bags(three: Array[String]) -> Array[String]:
	for id in three:
		if id:
			_bags[LIST[id].mood].erase(id)
	var out: Array[String] = []
	out.assign(three.filter(func(id: String) -> bool: return id != ""))
	return _filled(out, _shuffled(LIST.keys().filter(_fits)))


## If these three are taken out, is what stays in the bags no pair that is never served together?
func _ends_well(three: Array[String]) -> bool:
	for q: Array in NEVER:
		var alone := func(id: String) -> bool:
			var rest: Array = _bags[LIST[id].mood].filter(func(o: String) -> bool: return not o in three)
			return rest == [id]
		if alone.call(q[0]) and alone.call(q[1]):
			return false
	return true


## The second and the third ride: whatever she has not drunk, and first of all what has not been on a tray in this run. One she has left may come back.
func _any() -> Array[String]:
	var fit := _shuffled(LIST.keys().filter(_fits))
	var new := fit.filter(func(id: String) -> bool: return not _shown.has(id))
	var old := fit.filter(func(id: String) -> bool: return _shown.has(id))
	return _filled([], new + old)


## Three glasses, as far as there are so many.
func _filled(tray: Array[String], out_of: Array) -> Array[String]:
	for id: String in out_of:
		if tray.size() < GLASSES and not id in tray and not never_with(id) in tray:
			tray.append(id)
	return tray


func _all_of(mood: String) -> Array:
	return LIST.keys().filter(func(id: String) -> bool: return LIST[id].mood == mood and (all or not LIST[id].later))


func _shuffled(them: Array) -> Array:
	var out := them.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var k := _dice.randi_range(0, i)
		var q: String = out[i]
		out[i] = out[k]
		out[k] = q
	return out


# ------------------------------------------------------------------ for the drinks
## Nothing hits her for so many ticks. Her next blow or shot ends it, whichever drink it came from.
func guards(ticks: int) -> void:
	guard = maxi(guard, ticks)


## A blow that is not hers but a drink's: as Main.strike, but it is never critical, no drink is told of it, so it gives no hop and calls no other drink, and it
## gives no life back unless back says so.
func strike(area: Rect2, power: float, dir: float, push: float, done: Dictionary, angle := 0.0, big := false, by: Arm = null, back := false) -> int:
	var was := [own, gives]
	own = true
	gives = back
	var n: int = game.strike(area, power, dir, push, done, angle, false, big, by)
	own = was[0]
	gives = was[1]
	return n


# ------------------------------------------------------------------ the moments: every one of them is told to all she has drunk
func before() -> void:
	guard = maxi(guard - 1, 0)
	if game.hero.state != Hero.S.DEAD:
		for d in works:
			d.before()


func tick() -> void:
	if game.hero.state != Hero.S.DEAD:
		for d in works:
			d.tick()


func world() -> void:
	for d in works:
		d.world()


func jumped(second: bool) -> void:
	for d in works:
		d.jumped(second)


func lands() -> void:
	for d in works:
		d.lands()


func will_roll() -> void:
	for d in works:
		d.will_roll()


func rolled() -> void:
	for d in works:
		d.rolled()


func rolling() -> bool:
	for d in works:
		if d.rolling():
			return true
	return false


func meets_wall() -> bool:
	for d in works:
		if d.meets_wall():
			return true
	return false


func roll_over() -> void:
	for d in works:
		d.roll_over()


func swings(n: String) -> void:
	guard = 0
	for d in works:
		d.swings(n)


func blow(area: Rect2, power: float, angle: float, big: bool, crit: bool, met: int) -> void:
	for d in works:
		d.blow(area, power, angle, big, crit, met)


func bites(area: Rect2, power: float, met: int) -> void:
	for d in works:
		d.bites(area, power, met)


func slammed(area: Rect2, power: float, crit: bool, met: int) -> void:
	for d in works:
		d.slammed(area, power, crit, met)


func shoots(gun: Arm) -> void:
	guard = 0
	for d in works:
		d.shoots(gun)


func hit(m: Mob, power: float, by: Arm) -> void:
	if own or game.hero.state == Hero.S.DEAD:               # a shot that was still on its way when she fell gives her nothing any more
		return
	for d in works:
		d.hit(m, power, by)


func stopped(m: Mob) -> void:
	if own:
		return
	for d in works:
		d.stopped(m)


func opened(m: Mob, power: float, by: Arm) -> void:
	for d in works:
		d.opened(m, power, by)


func killed(m: Mob) -> void:
	for d in works:
		d.killed(m)


func hurt(power: float, from: float) -> void:
	guard = 0
	for d in works:
		d.hurt(power, from)


func slipped(by: Mob, area: Rect2, what: Shot, first_: bool) -> void:
	for d in works:
		d.slipped(by, area, what, first_)


func spared() -> void:
	for d in works:
		d.spared()


func enters(room: int) -> void:
	for d in works:
		d.enters(room)


func dropped() -> void:
	guard = 0
	for d in works:
		d.dropped()


# ------------------------------------------------------------------ the questions: each gets what it would be without a drink, and gives back what it is
func slips(t: int) -> int:
	for d in works:
		t = d.slips(t)
	return t


func hit_box(r: Rect2) -> Rect2:
	for d in works:
		r = d.hit_box(r)
	return r


func dives(yes: bool) -> bool:
	for d in works:
		yes = d.dives(yes)
	return yes


func passes(yes: bool) -> bool:
	for d in works:
		yes = d.passes(yes)
	return yes


func goes_on(yes: bool) -> bool:
	for d in works:
		yes = d.keeps(yes)
	return yes


func breaks_off(yes: bool) -> bool:
	for d in works:
		yes = d.breaks_off(yes)
	return yes


func pace(much: float) -> float:
	for d in works:
		much = d.pace(much)
	return much


func waits(t: int, s: Dictionary) -> int:
	for d in works:
		t = d.waits(t, s)
	return t


func every(n: int) -> int:
	for d in works:
		n = d.every(n)
	return n


## What the last swing has left in the air is not the light of the next one, not even if that goes straight on from it.
func opens(n: String, out_of_dodge: bool) -> String:
	game.fx.lit = Edge.trail(game.hero.arm)
	for d in works:
		n = d.opens(n, out_of_dodge)
	return n


func floats(n: int) -> int:
	for d in works:
		n = d.floats(n)
	return n


func lifts(much: float) -> float:
	for d in works:
		much = d.lifts(much)
	return much


func weighs(power: float, m: Mob) -> float:
	if own:
		return power
	for d in works:
		power = d.weighs(power, m)
	return power


func bends(by: Arm, from: Vector2, way: Vector2, far: float) -> Bend:
	for d in works:
		var bend := d.bends(by, from, way, far)
		if bend:
			return bend
	return null


# ------------------------------------------------------------------ what is kept of it (Keep)
## What she has drunk, what stands on the tray, and what still lies in the bags: so nobody gets another tray for leaving.
func keeps() -> Dictionary:
	return {"had": had.duplicate(), "ride": ride, "taken": taken if game.run.riding else "", "dealt": _dealt, "tray": _tray.duplicate(), "shown": _shown.keys(), "bags": MOODS.map(func(m: String) -> Array: return (_bags[m] as Array).duplicate()), "runs": _runs}


func takes(d: Dictionary) -> void:
	gone()
	for id: String in d.had:
		take(id)
	ride = int(d.ride)
	taken = d.taken
	_dealt = d.dealt
	_tray.assign(d.tray)
	_shown.clear()
	for id: String in d.shown:
		_shown[id] = true
	for i in mini(MOODS.size(), d.bags.size()):
		_bags[MOODS[i]] = d.bags[i].filter(func(id: String) -> bool: return id in _all_of(MOODS[i]))
	_runs = int(d.runs)
