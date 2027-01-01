class_name People
extends Node2D
## Those who live on the train: Nagi, Kuri and Momo. They stand on the sheet the characters are drawn on, behind everybody, where the room's file says
## ("people"), and look to the left, to her. Their drawings are read when a room with them is built and put away with it.
##
## They have a life of their own: they breathe, and now and then each of them does what is to be done. When she comes, they look up. Nagi lifts a glass to her if she only
## runs by, and holds out her tray if she stops in front of her. Momo lets go of the engine for a moment. Nobody waits for an answer. Only Kuri has something for her,
## and as long as he works for her the forge says what he does (Forge). The first time she comes near one of them the picture says who it is (Hud).

const WIDE := {"nagi": 0.42, "kuri": 0.86, "momo": 0.80}      ## half the shadow at their feet
const GLASS := Vector3(0.031, 0.040, 0.083)                    ## half as wide at its foot, half as wide at its rim, and as high as that, in cells
const LIFTED := Vector2i(24, 148)     ## while she is busy one of them is between her fingers: from this tick to that
const NAMES := {"nagi": ["NAGI", "the bar"], "kuri": ["KURI", "the forge"], "momo": ["MOMO", "the engine"]}
const HEAD := {"nagi": Vector2(-0.15, 2.62), "kuri": Vector2(-0.35, 1.98), "momo": Vector2(0.1, 3.42)}      ## over their heads, from their feet: there it stands. Momo's over the pipes on her wall
const TOLD := 132                     ## for so many ticks it says who somebody is

const NEAR := 6.2                     ## so near she is with one of them,
const SOONER := 20.0                  ## or so many ticks before that, if she runs: she is greeted before she is past
const RUNS := 0.11                    ## that is what running is, in cells a tick
const GLASS_UP := 44.0                ## and to one who runs Nagi lifts a glass: she begins so many ticks before she is in front of her
const CLOSE := 3.0                    ## so close to one of them the key which uses things does not shoot
const AWAY := 8.8                     ## and here she has gone again
const AGAIN := 480                    ## nobody makes the same jest twice in so many ticks
const STOPS := 14                     ## so long she has to stand in front of Nagi before the tray comes down,
const REACH := Vector2(0.6, 4.6)      ## no further away than this, past her and before her,
const HELD := 400                     ## and so long at most it is held out
const SERVES := 4                     ## Is there something on it for her (Bar) she need not stand there as long, and
const GREETED := 37                   ## Nagi does not finish her greeting: from here on it looks as it does before the tray comes down,
const DOWN := 24                      ## and this is when it is all the way down
const OPEN := 84                      ## so long Momo's iron hand is,
const PAST := 2.0                     ## or until somebody who runs by is so far past her
## From this tick on such a move may be left for another. Those that are not here: always, if they go on for ever, and else when they are over
const MAY := {"tap": 101, "greet": 20, "take": 16, "listen": 89, "strike": 40, "give": 11, "sorry": 12, "busy": 190}
const WHOLE := {"nagi": ["greet"], "momo": ["greet"]}           ## these two finish it
## Here somebody listens, or looks through a glass. If she comes meanwhile it is cut short: from this tick to that it goes on at the third, where it looks the same
const STILL := {"tap": [[6, 38, 98], [38, 90, 90]], "busy": [[47, 123, 123], [156, 184, 184]], "knock": [[17, 131, 131]]}
## And from one move into the greeting: [from this tick on, there the greeting begins. -1: not now]. What was seen last is the drawing of the tick before. Momo's arm is up when she has knocked, and it stays up: what the greeting
## does before that is left out. Three ticks of the knock are always seen in between, in them she straightens up
const MEETS := {"knock": [[0, 0], [7, 37], [17, -1], [134, 37], [139, 42], [166, 47], [170, 9], [174, 0]]}
const SKIPS := {"greet": {"momo": [12, 30]}}                     ## and this is left out always: Momo's hand would swing back first and be behind her
const LEAVES_OFF := {"give": 13}      ## Kuri's open hand, and then he laughs ("greet", from this tick on) instead of what follows there
const LAUGHS := 6
const LEAVES := 17.0                  ## Nobody begins with anything while she comes running from no further away than this: he will be greeting her
const NOW_AND_THEN := {"nagi": ["busy", 240, 560], "kuri": ["tap", 150, 420], "momo": ["knock", 180, 460]}      ## what they do when nobody is there, and after how many ticks
## What one hears of it: [the move, on which tick, the sound, how loud, how high]
const HEARD := {
	"nagi": [["greet", 19, "glasses", -20.0, 1.0], ["offer", 3, "glasses", -19.0, 0.96], ["offer", 25, "glasses", -23.0, 1.12], ["back", 14, "glasses", -22.0, 1.05], ["busy", 24, "glasses", -24.0, 1.25], ["busy", 148, "glasses", -21.0, 1.1]],
	"kuri": [["tap", 16, "tap", -15.0, 1.0], ["tap", 27, "tap", -18.0, 1.06]],
	"momo": [["knock", 18, "iron", -11.0, 1.0], ["knock", 35, "iron", -12.5, 0.94], ["greet", 48, "servo", -27.0, 1.0], ["back", 9, "servo", -29.0, 0.88]]}
const GOES_ON := {"kuri": ["hearth", -16.0], "momo": ["engine", -9.5]}      ## the fire, and the engine
const FAR := Vector2(3.0, 16.0)       ## no softer from here, nothing any more from there

var game: Node
var them: Array = []                        ## [who, where they stand]
var drawn := {}                             ## who -> InkSprite
var next := {}                              ## who -> the moves that follow, one after the other
var glasses: Node2D                         ## on the tray
var rng := RandomNumberGenerator.new()
var led := false                            ## for tests and pictures: they do nothing by themselves
var clock := 0
var with := {}                              ## who -> for how many ticks she has been with them
var calls := {}                             ## who -> somebody has seen her come, and has not greeted her yet
var greeted := {}                           ## who -> when that was
var rests := {}                             ## who -> ticks until there is something to be done again
var told := {}                              ## who -> ticks since she came near for the first time in this run
var stands := 0                             ## for so long she has stood in front of Nagi,
var offered := false                        ## and the tray has been held out to her
var glass := false                          ## the glass in her hand is lifted to her
var grip := false                           ## the key that uses things is still down, and was pressed beside one of them


## fresh: a new run begins, and nobody has told her any name.
func clear(fresh := true) -> void:
	for n: String in drawn:
		(drawn[n] as Node).queue_free()
		Art.drop(n)
	for of: Dictionary in [drawn, next, with, calls, greeted, rests] + ([told] if fresh else []):
		of.clear()
	them.clear()
	stands = 0
	offered = false
	glass = false


func settle(r: Room) -> void:
	var who: Dictionary = r.data.get("people", {})
	if who:
		rng.seed = game.run.rng.seed + r.index               # the same run, the same people
	for n: String in who:
		if not FileAccess.file_exists("res://art/%s/%s.json" % [n, n]):
			continue
		while not Art.fetch(n):
			pass
		var s := InkSprite.new()
		s.setup(n)
		s.flip = true                           # they are drawn looking to the right
		var foot := Vector2(r.at.x + float(who[n][0]), r.at.y + float(who[n][1]))
		s.position = foot * Art.CELL
		add_child(s)
		drawn[n] = s
		them.append([n, foot])
		_rests(n)
	if drawn.has("nagi"):
		glasses = Node2D.new()
		glasses.material = Pen.FLAT
		glasses.show_behind_parent = true       # her fingers close in front of one
		glasses.draw.connect(_draw_glasses.bind(glasses, drawn.nagi))
		(drawn.nagi as InkSprite).add_child(glasses)


## Somebody does these things, one after the other. The last one goes on if it is a loop, or turns into the idle.
func play(who: String, moves: Array) -> void:
	next[who] = moves.slice(1)
	(drawn[who] as InkSprite).play(moves[0], true)


## What somebody is doing, and for how many ticks.
func does(who: String) -> String:
	return (drawn[who] as InkSprite).clip.name


func since(who: String) -> int:
	return (drawn[who] as InkSprite).time


## Can somebody turn to something else now, without a jump?
func may(who: String) -> bool:
	var s: InkSprite = drawn[who]
	return s.clip.loop or (s.clip.name not in WHOLE.get(who, []) and s.time >= MAY.get(s.clip.name, s.clip.total))


## On which tick the greeting can begin now, or -1.
func meets(who: String) -> int:
	var s: InkSprite = drawn[who]
	var at := 0 if may(who) else -1
	for q: Array in MEETS.get(s.clip.name, []):
		if s.time >= q[0]:
			at = q[1]
	return at


## Somebody who listens or looks at something in peace is quicker about it.
func hurries(who: String) -> void:
	var s: InkSprite = drawn[who]
	for still: Array in STILL.get(s.clip.name, []):
		if s.time >= still[0] and s.time < still[1]:
			s.seek(still[2])
			return


## Is somebody so close by that the key which uses things does not shoot at him?
func beside(at: Vector2) -> bool:
	return them.any(func(q: Array) -> bool: return absf(at.x - q[1].x) < CLOSE and absf(at.y - q[1].y) < 1.6)


## The player's hands. It is a key that shoots elsewhere, but never at one of them: beside them it stops, and as long as it is held down it does not begin again. Nagi nods
## to her for it, Momo waves, and Kuri laughs where it does not ask him for his work.
func hands(pad: Pad) -> void:
	grip = pad.take_held and (grip or beside(game.hero.pos))
	if pad.take and grip and not led:
		for q: Array in them:
			if absf(game.hero.pos.x - q[1].x) < CLOSE and does(q[0]) in ["near", "idle", "tap"] and not (q[0] == "kuri" and game.road and game.road.forge.minds()) and not (q[0] == "nagi" and game.bar.minds()) and not (q[0] == "momo" and game.road and game.road.boiler.minds()):
				calls[q[0]] = true
	if grip:
		pad.shoot = false
		pad.shoot_held = false


## A named point of somebody, in cells of the level: as he is drawn just now, or on this tick of this move.
func point(who: String, n: String, move := "", t := 0) -> Vector2:
	var s: InkSprite = drawn[who]
	var p: Vector2 = _drawing(who, move, t).at[n]
	return s.position / Art.CELL + (Vector2(-p.x if s.flip else p.x, p.y) if move else s.anchor(n))


func _drawing(who: String, move: String, t: int) -> Art.Frame:
	var s: InkSprite = drawn[who]
	if move == "":
		return s.frame()
	var all := (s.clips[move] as Art.Clip).frames
	for f: Art.Frame in all:
		t -= f.ticks
		if t < 0:
			return f
	return all[-1]


## Once every tick of the world, when she has taken her step.
func tick() -> void:
	clock += 1
	for q: Array in them:
		var who: String = q[0]
		var s: InkSprite = drawn[who]
		var was := s.index
		s.tick()
		var then: Array = next.get(who, [])
		var did := s.clip.name
		var skips: Array = SKIPS.get(did, {}).get(who, [-1])
		if s.time == skips[0]:
			s.seek(skips[1])
		if s.finished() or s.time >= LEAVES_OFF.get(did, INF) or (s.clip.loop and not then.is_empty() and s.time >= s.clip.total and s.time % s.clip.total == 0):
			s.play("idle" if then.is_empty() else then.pop_front(), true)
			if did == "give" and s.clip.name == "greet":
				s.seek(LAUGHS)
		if not led:
			_sees(who, q[1])
			call("_" + who, s)
		_heard(who, s, q[1])
		if who == "nagi" and (s.index != was or s.time == 0 or s.clip.name == "busy"):
			glasses.queue_redraw()


# ------------------------------------------------------------------ what they do by themselves
## Is she with somebody? Then he has seen her come.
func _sees(who: String, foot: Vector2) -> void:
	var hero: Hero = game.hero
	var way := foot.x - hero.pos.x
	var goes := hero.pos.x - hero.last.x
	var near := NEAR + (absf(goes) * SOONER if goes * way > 0.0 else 0.0)
	if told.has(who):
		told[who] += 1
	if hero.state != Hero.S.DEAD and absf(foot.y - hero.pos.y) < 3.0 and absf(way) < (maxf(near, AWAY) if with.has(who) else near):
		if not with.has(who):
			calls[who] = clock - int(greeted.get(who, -AGAIN)) >= AGAIN or who == "nagi"      # Nagi always turns to her
		with[who] = with.get(who, 0) + 1
		if absf(way) < NEAR and not told.has(who):
			told[who] = 0
	else:
		with.erase(who)
		calls.erase(who)


## Has somebody greeted her now? then: what comes after it.
func _greets(who: String, then := []) -> bool:
	if not calls.get(who, false):
		return false
	hurries(who)
	var from := meets(who)
	if from < 0:
		return false
	calls.erase(who)
	greeted[who] = clock
	play(who, ["greet"] + then)
	if from > 0:
		(drawn[who] as InkSprite).seek(from)
	return true


func _rests(who: String) -> void:
	rests[who] = rng.randi_range(NOW_AND_THEN[who][1], NOW_AND_THEN[who][2])


## What there is to do when nobody is there.
func _now_and_then(who: String, s: InkSprite) -> void:
	var way: float = s.position.x / Art.CELL - game.hero.pos.x
	if s.clip.name != "idle" or with.has(who) or (absf(way) < LEAVES and (game.hero.pos.x - game.hero.last.x) * way > 0.0):
		return
	rests[who] -= 1
	if rests[who] <= 0 and s.index == 0:                       # from the first drawing of it: there both are the same
		_rests(who)
		play(who, [NOW_AND_THEN[who][0]])


func _nagi(s: InkSprite) -> void:
	var hero: Hero = game.hero
	var bar: Bar = game.bar
	var pours := bar.serves()
	var way: float = s.position.x / Art.CELL - hero.pos.x
	var goes := hero.pos.x - hero.last.x
	stands = stands + 1 if with.has("nagi") and hero.grounded and absf(hero.vel.x) < 0.03 and way > -REACH.x and way < REACH.y else 0
	if glass or s.clip.name in ["idle", "leave"] and calls.get("nagi", false) and absf(goes) > RUNS and goes * way > 0.0:
		_lifts_a_glass(s, way / goes if goes * way > 0.0 else -INF)
		return
	if pours and (stands > SERVES or bar.open) and (s.clip.name == "near" or s.clip.name == "greet" and s.time >= GREETED):
		offered = true
		calls.erase("nagi")
		play("nagi", ["offer", "wait"])
		return
	match s.clip.name:
		"near":
			if not with.has("nagi"):
				calls.erase("nagi")
				offered = false
				play("nagi", ["leave"])
			elif not _greets("nagi", ["near"]) and stands > STOPS and not offered and game.drinks.taken == "":
				offered = true
				play("nagi", ["offer", "wait"])
		"wait":
			if (stands == 0 or s.time > HELD) if not pours else (not bar.beside(hero.pos) or absf(goes) > RUNS):
				play("nagi", ["back", "near"])
		"idle", "busy", "leave":
			if not _greets("nagi", ["near"]):
				_now_and_then("nagi", s)


## To one who comes running, and who will not stop: so high that she sees it over her head as she runs by. It goes down again when she is past, or when she stops
## after all; then the tray is held out to her. ahead: ticks until she is in front of her.
func _lifts_a_glass(s: InkSprite, ahead: float) -> void:
	if not glass:
		if ahead > GLASS_UP:
			return
		glass = true
		greeted["nagi"] = clock
		calls.erase("nagi")
		play("nagi", ["busy"])
	elif s.clip.name != "busy":                                    # it is down again
		glass = false
	elif absf(game.hero.pos.x - game.hero.last.x) < 0.03 or not with.has("nagi"):
		hurries("nagi")
	if glass and with.has("nagi") and may("nagi"):
		glass = false
		play("nagi", ["near"])


func _kuri(s: InkSprite) -> void:
	if s.clip.name in ["idle", "tap"] and not _greets("kuri"):
		_now_and_then("kuri", s)


func _momo(s: InkSprite) -> void:
	if game.road and game.road.boiler.leads(s):                  # she has something to do for her
		return
	if s.clip.name == "offer":
		var way: float = s.position.x / Art.CELL - game.hero.pos.x
		var past: bool = absf(way) > PAST and (game.hero.pos.x - game.hero.last.x) * signf(way) < -RUNS
		if s.time > OPEN or past or not with.has("momo"):
			play("momo", ["back"])
	elif s.clip.name in ["idle", "knock"] and not _greets("momo", ["offer"]):
		_now_and_then("momo", s)


# ------------------------------------------------------------------ what one hears of them
func _heard(who: String, s: InkSprite, foot: Vector2) -> void:
	var way := foot.x - (game.hero as Hero).pos.x
	var k := 1.0 - smoothstep(FAR.x, FAR.y, absf(way))
	if k <= 0.0:
		return
	var less := linear_to_db(k)
	if GOES_ON.has(who):
		Sfx.hold(GOES_ON[who][0], GOES_ON[who][1] + less)
	for q: Array in HEARD[who]:
		if s.clip.name == q[0] and s.time == q[1]:
			Sfx.play_from(q[2], q[3] + less, q[4] * rng.randf_range(0.98, 1.02), clampf(way / 12.0, -0.8, 0.8))


# ------------------------------------------------------------------ what they have in their hands
## Where what Kuri has of hers lies: its middle in cells of the level, and its first side runs along it, away from him and towards her. In his hands or on the anvil,
## as he is drawn just now, or on this tick of this move.
func lies(move := "", t := 0) -> Transform2D:
	var s: InkSprite = drawn.kuri
	var f := _drawing("kuri", move, t)
	var a: Vector2 = f.at.lay
	var b: Vector2 = f.at.lay1
	var way := Vector2(a.x - b.x, b.y - a.y)                    # he looks to the left
	return Transform2D(way.angle(), s.position / Art.CELL + Vector2(-a.x, a.y))


## Does it lie on the anvil, and not in his hands?
func on_anvil() -> bool:
	return absf(lies().get_rotation()) > PI - 0.001


## What Nagi has for her, or three plain glasses with nothing in them.
func _draw_glasses(on: Node2D, s: InkSprite) -> void:
	if game.bar.fills(on, s):
		return
	var k := Art.CELL
	for i in 3:
		var foot := s.anchor("glass%d" % i)
		if i == 2 and s.clip.name == "busy" and s.time >= LIFTED.x and s.time < LIFTED.y:
			foot = s.anchor("pinch") + Vector2(0, 0.022)
		var f := func(x: float, up: float) -> Vector2: return (foot + Vector2(x * lerpf(GLASS.x, GLASS.y, up), -up * GLASS.z)) * k
		on.draw_colored_polygon(PackedVector2Array([f.call(-1.0, 0.0), f.call(-1.0, 1.0), f.call(1.0, 1.0), f.call(1.0, 0.0)]), Color("dfeef2a6"))
		on.draw_colored_polygon(PackedVector2Array([f.call(-1.0, 0.0), f.call(-1.0, 0.20), f.call(1.0, 0.20), f.call(1.0, 0.0)]), Color("9fb9c4"))
		on.draw_colored_polygon(PackedVector2Array([f.call(-0.62, 0.26), f.call(-0.62, 0.9), f.call(-0.22, 0.9), f.call(-0.22, 0.26)]), Color("ffffff"))
		on.draw_polyline(PackedVector2Array([f.call(-1.0, 1.0), f.call(-1.0, 0.0), f.call(1.0, 0.0), f.call(1.0, 1.0), f.call(-1.0, 1.0)]), Art.INK, 1.3, true)


# ------------------------------------------------------------------ what is kept of it (Keep)
## Whose name she has read already.
func keeps() -> Dictionary:
	return {"told": told.keys()}


func takes(d: Dictionary) -> void:
	for who: String in d.told:
		if NAMES.has(who):
			told[who] = TOLD
