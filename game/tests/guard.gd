extends "res://tests/feel.gd"
## The Sweep Runner as the guard of the tram wash, fought by all kinds of players, with every weapon, in the room as it is drawn and turned round.
##   godot --headless --path game --fixed-fps 60 res://tests/guard.tscn --                    all of it, says what is wrong
##   … -- --part=rules        only the rules, without the many fights. --part=fights only the fights
##   … -- --table --who=play,novice --blade=giant --barrel=laser --seeds=1,2,3 --flip=0,1 --life=250 --verbose      measures and judges nothing

const GOOD := ["play", "gunner"]
const ALL := ["play", "gunner", "clumsy", "mash", "late", "novice"]
const SIGN := [17.67, 19.47]            ## the sign over the hole, from column, to column

var room: Room
var way := 1.0                          ## which way it goes in
var opt := {}
var lingers := 0                        ## ticks she stands in the door before each fight


## play, gunner, clumsy: as in the game (bot.gd). And
## mash: walks up and strikes, reads nothing. late: sees the strip, thinks about it, and jumps in the last moment.
## novice: the same, but forgets to jump one time in three, strikes slowly, and never while it warns or runs.
## door, out: shoots from the door, or from outside. peek: comes in, jumps, and runs out again to shoot from there. still: stands in the middle. flee: runs out as soon as it warns
class Plays extends Bot:
	var mode := "play"
	var wait := 18
	var seen_at := -1
	var fails := false
	var x0 := 0.0                       ## the inner side of the wall with the door,
	var way := 1.0                      ## and which way it goes in from there
	var beaten := 0
	var lingers := 0                    ## ticks it stands in the door first, and looks

	func deep(x: float) -> float:
		return (x - x0) * way

	func _sees(m: Mob) -> bool:
		return true if mode in ["play", "gunner"] else super(m)

	func fill(pad: Pad) -> void:
		script_name = mode if mode in ["play", "gunner", "clumsy"] else "play"
		var near := _nearest(game.hero)
		if lingers > 0:
			lingers -= 1
			pad.clear()
			pad.x = way if deep(game.hero.pos.x) < 0.4 else 0.0
			return
		if mode in ["play", "gunner", "clumsy"]:
			if near and absf(near.pos.x - game.hero.pos.x) > 10.9:      # in: which way that is only this test knows
				pad.clear()
				pad.x = way if deep(game.hero.pos.x) < 6.0 else signf(near.pos.x - game.hero.pos.x)
				return
			super(pad)
			return
		t += 1
		pad.clear()
		var h: Hero = game.hero
		if h.state == Hero.S.DEAD:
			return
		press_wait = maxi(press_wait - 1, 0)
		if jump_hold > 0:
			jump_hold -= 1
			pad.jump_held = true
		var it := near
		if it == null:
			return
		var d := it.pos.x - h.pos.x
		var gap := absf(d)
		var to := signf(d)
		seen_at = (t if seen_at < 0 else seen_at) if it.state == "windup" else -1
		var c: Array = it.danger()
		var now: bool = c[0] <= 9 and (c[1] as Rect2).grow(0.2).intersects(h.box()) and h.grounded and jump_hold == 0 and h.state in [Hero.S.MOVE, Hero.S.ATTACK]
		if mode in ["door", "out", "peek"]:
			var at := {"door": -0.6, "out": -4.0, "peek": 6.0 if beaten == 0 else -0.6}[mode] as float
			beaten = 1 if it.state == "brake" or (it.state == "charge" and it.st > 14) else beaten
			if now:
				_jump(pad)
			elif absf(deep(h.pos.x) - at) > 0.3:
				pad.x = signf(at - deep(h.pos.x)) * way
			elif h.dir != to:
				pad.x = to
			elif mode != "peek" or beaten:
				pad.shoot = t % 90 == 1
				pad.shoot_held = t % 90 < 80
			return
		if mode in ["still", "flee"]:
			if mode == "flee" and it.state in ["windup", "charge"]:
				pad.x = -way
			elif deep(h.pos.x) < 6.0:
				pad.x = way
			return
		if mode in ["late", "novice"] and it.state in ["windup", "charge"]:
			if it.state == "windup" and it.st == 1:
				fails = mode == "novice" and rng.randf() < 0.34
			if not fails and not (seen_at >= 0 and t - seen_at < wait) and now:
				_jump(pad)
			return
		pad.x = to if gap >= 2.3 or to != h.dir else 0.0
		if gap < 2.3 and press_wait == 0:
			pad.attack = true
			press_wait = rng.randi_range(22, 32) if mode == "novice" else rng.randi_range(6, 9)

	func _jump(pad: Pad) -> void:
		pad.jump = true
		pad.jump_held = true
		jump_hold = 9


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		opt[a.trim_prefix("--").get_slice("=", 0)] = a.get_slice("=", 1) if "=" in a else "1"
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["station"]
	main.only = PackedStringArray(["none"])
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	if opt.has("table"):
		_table()
		get_tree().quit()
		return
	if opt.get("part", "") in ["", "rules"]:
		await _rules()
	if opt.get("part", "") in ["", "there"]:
		await _there()
	if opt.get("part", "") in ["", "fights"]:
		await _fights()
	print("all good" if fails == 0 else "%d FAILED" % fails)
	get_tree().quit(1 if fails else 0)


## The station, and behind its door the tram wash, or both the other way round.
func _lay(turned: bool) -> void:
	main.run.fixed = PackedStringArray(["tramwash~", "station~"] if turned else ["station", "tramwash"])
	main.start()
	room = main.level.rooms[0 if turned else 1]
	way = -1.0 if turned else 1.0


## A column of the tram wash as it is drawn, as a point of the level on its floor.
func _at(x: float) -> Vector2:
	return room.out(x if way > 0.0 else room.w - x, 10.0)


## And the other way: the column as it is drawn.
func _col(x: float) -> float:
	return x - room.at.x if way > 0.0 else room.w - (x - room.at.x)


## She stands before the door, and it waits in there.
func _begin(sd: int, from := -3.0) -> Runner:
	fresh(_at(from).x, _at(from).y)
	main.here = main.level.room_at(h.pos)
	main.rng.seed = sd
	seed(sd)
	main.met.clear()
	main.lands = -999
	main.ground_y = h.pos.y
	main._picture_to_her()
	h.dir = way
	for a: Arm in [h.sword, h.gun]:
		if a:
			a.rested()
	Moves.earn("slide")
	main.lesson.begin()
	for q in main.level.rooms:
		q.pieces.clear()
		main.lesson.hangs(q)
	var m := foe("runner", _at(14.9 + 0.1 * (sd % 5)).x, _at(0).y) as Runner
	m.room = room.index
	m.news = sd % 2 == 0
	var ends := [_at(2.3).x, _at(17.0).x]
	m.stands_guard(Vector2(ends.min(), ends.max()))
	if opt.has("life"):
		m.hp = float(opt.life)
		m.hp_max = m.hp
	return m


## One fight. Returns what came of it.
func _one(mode: String, sd: int, secs: float, sword := "katana", gun := "smg", from := -3.0) -> Dictionary:
	if h.sword.name != sword:
		h.take_up(sword, true, true)
	if h.gun.name != gun:
		h.take_up(gun, true, false)
	var m := _begin(sd, from - 0.43 * (sd % 7))
	var bot := Plays.new()
	bot.game = main
	bot.mode = mode
	bot.rng.seed = sd
	bot.t = 110
	bot.lingers = int(opt.get("lingers", lingers))
	bot.wait = 14 + bot.rng.randi_range(0, 9)
	bot.x0 = _at(2.3).x
	bot.way = way
	main.bot = bot
	var r := {"won": false, "secs": secs, "hits": 0, "lost": 0.0, "runs": 0, "passed": -1.0, "least": INF, "low": 1.0, "crash": 0, "out": 0.0, "fell": 0.0, "she": 0.0, "seen": false, "short": INF, "far": 0.0, "early": false, "burns": -1.0}
	var began := -1
	var was := ""
	var start := 0.0
	for t in int(secs * 60):
		var hp: float = h.hp
		main._physics_process(1.0 / 60.0)
		if h.hp < hp - 0.01:
			r.lost += hp - h.hp
			r.hits += 1
		h.hp = maxf(h.hp, 60.0)
		h.flasks = 2
		if not is_instance_valid(m) or not m.alive():
			r.won = true
			r.secs = (t - maxi(began, 0)) / 60.0
			r.early = r.passed < 0.0
			break
		if began < 0 and m.aware() and bot.lingers == 0:
			began = t
		if m.asks:
			r.low = m.hp / m.hp_max
		elif r.passed < 0.0:
			r.passed = (t - maxi(began, 0)) / 60.0
		r.out = maxf(r.out, maxf(2.3 - (_col(m.pos.x) - m.half), (_col(m.pos.x) + m.half) - 17.0))
		if m.state != was:
			if m.state == "charge":
				r.runs += 1
				start = m.pos.x
				r.short = minf(r.short, m.long)
				r.far = maxf(r.far, m.long)
			if was == "charge" and m.state == "stagger" and m.stun_time == 66:
				r.crash += 1
			if opt.has("verbose"):
				print("   %5.2f s  %-8s it %5.1f she %5.1f %-7s  life %3.0f" % [t / 60.0, m.state, _col(m.pos.x), _col(h.pos.x), Hero.S.keys()[h.state], m.hp])
			was = m.state
		r.fell = _col(m.pos.x)
	r.she = _col(h.pos.x)
	r.seen = _sign_seen()
	main.bot = null                                         # she lets go of all keys: how long until it burns?
	pad.clear()
	for i in 400 if r.won else 0:
		main._physics_process(1.0 / 60.0)
		pad.clear()
		if main.lesson.signs.any(func(s: Lesson.Sign) -> bool: return s.teaches and s.t >= Lesson.BURNS):
			r.burns = i / 60.0
			r.seen = _sign_seen()
			break
	if opt.has("verbose"):
		print("   %s after %.1f s, it at %.1f, she at %.1f, sign %s" % ["fell" if r.won else "STANDS", r.secs, r.fell, r.she, "seen" if r.seen else "not seen"])
	for i in 40:
		main._physics_process(1.0 / 60.0)
	return r


## Is the sign over the hole in the picture?
func _sign_seen() -> bool:
	var a := _at(SIGN[0]).x
	var b := _at(SIGN[1]).x
	return minf(a, b) > main.cam.x + 0.05 and maxf(a, b) < main.cam.x + main.view.x - 0.05


func _mean(l: Array) -> float:
	return l.reduce(func(s: float, v: float) -> float: return s + v, 0.0) / maxf(l.size(), 1.0)


## A line for a number of fights.
func _say(name_: String, all: Array) -> String:
	var won := all.filter(func(r: Dictionary) -> bool: return r.won)
	var secs := won.map(func(r: Dictionary) -> float: return r.secs)
	return "%-26s %2d of %2d  %4.1f s (%.1f to %.1f)  hits %.1f, life %2.0f  runs %.1f, into the wall %.1f  shown after %.1f s, life then %2.0f %%, fell before %d  sign seen %d of %d, burns after %.1f to %.1f s, it fell at %4.1f (%.1f to %.1f)  strips %.1f to %.1f  out %.2f" % [
		name_, won.size(), all.size(), _mean(secs), secs.min() if secs else 0.0, secs.max() if secs else 0.0,
		_mean(all.map(func(r: Dictionary) -> float: return r.hits)), _mean(all.map(func(r: Dictionary) -> float: return r.lost)),
		_mean(all.map(func(r: Dictionary) -> float: return r.runs)), _mean(all.map(func(r: Dictionary) -> float: return r.crash)),
		_mean(all.map(func(r: Dictionary) -> float: return r.passed)), 100.0 * _mean(all.map(func(r: Dictionary) -> float: return r.low)), all.filter(func(r: Dictionary) -> bool: return r.early).size(),
		won.filter(func(r: Dictionary) -> bool: return r.seen).size(), won.size(), won.map(func(r: Dictionary) -> float: return r.burns).min() if won else 0.0, won.map(func(r: Dictionary) -> float: return r.burns).max() if won else 0.0, _mean(won.map(func(r: Dictionary) -> float: return r.fell)),
		won.map(func(r: Dictionary) -> float: return r.fell).min() if won else 0.0, won.map(func(r: Dictionary) -> float: return r.fell).max() if won else 0.0,
		all.map(func(r: Dictionary) -> float: return r.short).min(), all.map(func(r: Dictionary) -> float: return r.far).max(), all.map(func(r: Dictionary) -> float: return r.out).max()]


func _table() -> void:
	var seeds := PackedStringArray(str(opt.get("seeds", "1,2,3,4,5,6,7,8")).split(","))
	for flip: String in str(opt.get("flip", "0")).split(","):
		_lay(flip == "1")
		for sword: String in str(opt.get("blade", "katana")).split(","):
			for gun: String in str(opt.get("barrel", "smg")).split(","):
				for mode: String in str(opt.get("who", ",".join(ALL))).split(","):
					var all := []
					for sd in seeds:
						all.append(_one(mode, int(sd), float(opt.get("secs", "30")), sword, gun))
					print(_say("%s %s%s" % [mode, gun if mode in ["gunner", "door", "out", "peek"] else sword, " turned" if flip == "1" else ""], all))


# ------------------------------------------------------------------ the rules
func _rules() -> void:
	_lay(false)
	if opt.has("grid"):
		for y in range(-4, 13):
			var row := ""
			for x in range(-20, 28):
				var p := _at(x + 0.5) + Vector2(0, y - 10)
				row += "#" if main.level.solid(floori(p.x), floori(p.y)) else ("=" if main.level.one_way(floori(p.x), floori(p.y)) else ".")
			print(row)
	for turned: bool in [false, true]:
		_lay(turned)
		var t := " (turned)" if turned else ""
		_never_out(t)
		_from_outside(t)
		_asks_first(t)
		_backs_off(t)
		_waits(t)
		await get_tree().process_frame


## She stands there and does nothing, and nothing happens to her.
func _hold(x: float, n: int, each := func() -> bool: return false) -> int:
	for i in n:
		h.pos = _at(x)
		h.vel = Vector2.ZERO
		h.bump = Vector2.ZERO
		h.safe = 9
		h.hp = h.hp_max
		step()
		if each.call():
			return i
	return -1


func _never_out(t: String) -> void:
	for x: float in [3.3, 15.8]:
		for big: bool in [false, true]:
			var m := _begin(1, 6.0)
			m.asks = false
			m.hp = 9e9
			m.pos.x = _at(x).x
			var most := [INF, -INF]
			for k in 60:                                           # thrown towards the door and towards the wall, whatever he does
				m.take(20.0, (-way if x < 9.0 else way), 1.5, -0.4, false, big)
				_hold(9.0, 5)
				most = [minf(most[0], _col(m.pos.x) - m.half), maxf(most[1], _col(m.pos.x) + m.half)]
			truth("thrown about at %4.1f with %s blows it stays between %.2f and %.2f%s" % [x, "heavy" if big else "light", most[0], most[1], t], most[0] > 2.299 and most[1] < 17.001)
	var m := _begin(1, 9.0)                                       # and broken in full run
	var most := INF
	for k in 12:
		m.asks = false
		m.go("charge", "charge")
		m.pos = _at(3.6 + 0.5 * k)
		m.dir = -way
		m.long = 4.0
		m.st = 3
		m.breach_at = 5.0
		m.hp = 900.0
		m.take(20.0, -way, 0.4, 0.0, false, true)
		for i in 90:
			_hold(12.0, 1)
			most = minf(most, _col(m.pos.x) - m.half)
	truth("felled in full run it slides no further than %.2f%s" % [most, t], most > 2.299)
	m = _begin(2, -9.0)                                    # nobody there: it paces before the hole
	var from := INF
	var to := -INF
	for i in 1500:
		h.pos = _at(-9.0)
		step()
		from = minf(from, _col(m.pos.x))
		to = maxf(to, _col(m.pos.x))
	truth("as long as nobody is there it paces from %.1f to %.1f%s" % [from, to, t], from > 12.5 and to < 16.2 and to - from > 1.0 and m.state == "patrol")


## All she has, from outside, from the door, and from one step inside: nothing of it reaches him.
func _from_outside(t: String) -> void:
	for gun: String in Arm.GUNS:
		if h.gun.name != gun:
			h.take_up(gun, true, true)
		for x: float in [-6.0, 1.0, 3.8]:
			var m := _begin(1, x)
			var rang := [0, 0]
			for i in 500:
				h.pos = _at(x)
				h.vel = Vector2.ZERO
				h.bump = Vector2.ZERO
				h.dir = way
				pad.shoot = i % 100 == 20
				pad.shoot_held = i % 100 >= 20 and i % 100 < 96
				step()
				rang[0] += int(m.bar == 149)
				rang[1] += int(m.state == "ward")
			pad.clear()
			truth("the %-6s from %4.1f: %3d of 500 ticks something meets it, %3d it stands dug in, life %.0f %%%s" % [gun, x, rang[0], rang[1], 100.0 * m.hp / m.hp_max, t], m.hp == m.hp_max and (x < 0.0 or (rang[1] > 300 and (rang[0] > 0 or gun == "double"))))      # shot does not fly that far
	h.take_up("smg", true, false)


## Whatever she does to him: he falls only after his first run has gone past her.
func _asks_first(t: String) -> void:
	var met_ := {}
	for how: String in ["blows", "cuts", "shots", "saw"]:
		var m := _begin(1, 9.8)
		main.met["runner"] = true                                  # she knows his kind
		var past := false
		var felled := ""
		for i in 400:
			var asked := m.asks
			h.pos = _at(9.8) + Vector2(0, -3.0 if m.state == "charge" else 0.0)
			h.vel = Vector2.ZERO
			h.safe = 9
			step()
			if not is_instance_valid(m) or not m.alive():
				break
			met_[m.state] = true
			past = past or (m.pos.x - h.pos.x) * -way > 0.0
			if asked and m.state in ["stagger", "flinch"]:
				felled = m.state
			if i % 3 == 0 and m.asks:
				match how:
					"blows": m.take(60.0, way, 0.2, 0.0, false, true)
					"cuts": m.take(95.0, way, 0.2, 0.0, true, true)
					"shots": m.pricked(30.0, way, m.middle(), 0.0, 0.02, false)
					"saw": m.sawn(20.0, way, m.middle(), 0.5)
			if not m.asks and felled == "":
				felled = "stands, life %.0f %%" % (100.0 * m.hp / m.hp_max)
				m.take(9999.0, way, 0.2, 0.0, false, true)
				break
		truth("%-5s all the time: it runs past her first (%s), and then it %s%s" % [how, felled, "falls" if not m.alive() else "STANDS", t], past and felled.begins_with("stands") and not m.alive())
		step(20)


## She stands at the door: it goes back to the hole, looks at her, and digs in. She comes in: it runs at her again.
func _backs_off(t: String) -> void:
	for x: float in [0.5, 2.2, 3.7]:
		var m := _begin(1, x)
		m.asks = false
		m.pos = _at(8.0)
		m.dir = -way
		var there := _hold(x, 400, func() -> bool: return m.state == "ward")
		var at := _col(m.pos.x)
		var again := _hold(9.8, 200, func() -> bool: return m.state == "windup")
		truth("she stands at %.1f: after %3d ticks it is at %.1f and digs in, and when she comes in it begins again after %d%s" % [x, there, at, again, t], there > 0 and absf(at - x - 11.4) < 0.4 and again > 0 and again < 60 and m.dir == -way)
	var m := _begin(1, 3.0)                                       # and it does not hurt her at the door
	m.asks = false
	var hit := 0
	for i in 900:
		h.pos = _at(3.0)
		h.vel = Vector2.ZERO
		h.safe = 0
		var hp := h.hp
		step()
		hit += int(h.hp < hp)
	truth("a quarter of a minute in the door, and it hits her %d times%s" % [hit, t], hit == 0)


## She has come in and stands by the case: it lets her read. But not for ever, and not if she shoots.
func _waits(t: String) -> void:
	for shoots: bool in [false, true]:
		var m := _begin(1, 5.0)
		var wait := _hold(5.0, 900, func() -> bool:
			if shoots and h.st % 20 == 0:
				m.pricked(9.0, way, m.middle(), 0.0, 0.0, false)
			return m.state == "windup")
		truth("she stands by the case%s: it runs at her after %.1f s%s" % [" and shoots" if shoots else "", wait / 60.0, t], (wait > 240 and wait < 420) if not shoots else (wait > 40 and wait < 180))


# ------------------------------------------------------------------ in the game itself
## Nobody puts it there but the game: from the room file, both ways round, in the short district too. And again when she has died.
func _there() -> void:
	Moves.earn("slide")
	main.only = PackedStringArray(["runner"])
	for turned: bool in [false, true]:
		var t := " (turned)" if turned else ""
		_lay(turned)
		var m := await _guard()
		_right(m, "in the tram wash%s" % t)
		if m == null:
			continue
		var bot := Plays.new()
		bot.game = main
		bot.t = 110
		bot.x0 = _at(2.3).x
		bot.way = way
		h.stand_at(_at(-2.0))
		h.dir = way
		main.here = main.level.room_at(h.pos)
		main.bot = bot
		for i in 900:
			main._physics_process(1.0 / 60.0)
			if not m.asks:
				break
		main.bot = null
		pad.clear()
		m.hp = 40.0
		for i in 300:
			if h.hurt(9999.0, -way, h.pos):                     # as soon as she can be hurt
				break
			main._physics_process(1.0 / 60.0)
		var died := h.state == Hero.S.DEAD
		for i in 900:
			main._physics_process(1.0 / 60.0)
			if h.state != Hero.S.DEAD:
				break
		var gone := m
		m = await _guard()
		_right(m, "she has died (%s) and begins again: a new one (%s)%s" % [died, m != gone, t])
		var plain := main.make("runner", _at(12.0)) as Runner
		truth("one that guards nothing has %.0f life, no room of its own, and gives way as ever%s" % [plain.hp, t], plain.hp == 140.0 and plain.bounds == Vector2.ZERO and not plain.asks and not plain.strays(-9999.0) and plain.costs(20.0) == 20.0)
		plain.pricked(20.0, way, plain.middle(), 0.0, 0.0, false)
		truth("and a shot from the door costs it something (%.0f)%s" % [plain.hp, t], plain.hp < 140.0)


func _guard() -> Runner:
	for i in 300:
		for m in main.mobs:
			if m is Runner and m.bounds != Vector2.ZERO:
				return m
		await get_tree().process_frame
		main._physics_process(1.0 / 60.0)
	return null


func _right(m: Runner, what: String) -> void:
	if m == null:
		truth("%s NOBODY is there" % what, false)
		return
	var ends := [_col(m.bounds.x) if absf(m.bounds.x) < INF else INF, _col(m.bounds.y) if absf(m.bounds.y) < INF else INF]
	ends.sort()
	truth("%s stands at %.1f with %.0f of %.0f life, and guards from %.1f to %s" % [what, _col(m.pos.x), m.hp, m.hp_max, ends[0], "the wall" if ends[1] == INF else str(ends[1])],
			m.asks and m.hp == Runner.LIFE and m.hp_max == Runner.LIFE and absf(ends[0] - 2.3) < 0.31 and ends[1] == INF and _col(m.pos.x) > 12.5 and m.dir == -way)


# ------------------------------------------------------------------ the fights
func _fights() -> void:
	var seeds := [1, 2, 3, 4, 5, 6, 7, 8]
	for mode: String in ALL:
		var all := []
		for sd: int in seeds:
			if sd in [1, 5]:
				_lay(sd == 5)
			all.append(_one(mode, sd, 30.0))
		_judge(mode, all, 5.6 if mode in GOOD else 10.0)
		await get_tree().process_frame
	lingers = 260                                          # and when she has looked in from the door first, and it has dug in
	for mode: String in ["play", "gunner", "late", "novice"]:
		var all := []
		for sd in [1, 2, 3, 4]:
			if sd in [1, 3]:
				_lay(sd == 3)
			all.append(_one(mode, sd, 30.0))
		_judge("%s, after a look" % mode, all, 6.0 if mode in GOOD else 10.0)
		await get_tree().process_frame
	lingers = 0
	var rest: Array = Arm.SWORDS.filter(func(n: String) -> bool: return n != "katana").map(func(n: String) -> Array: return ["play", n, "smg"])
	rest.append_array(Arm.SWORDS.filter(func(n: String) -> bool: return n != "katana").map(func(n: String) -> Array: return ["novice", n, "smg"]))
	rest.append_array([["gunner", "katana", "laser"], ["gunner", "katana", "double"]])
	for q: Array in rest:
		_lay(rest.find(q) % 2 == 1)
		var all := []
		for sd in [1, 2, 3]:
			all.append(_one(q[0], sd, 30.0, q[1], q[2]))
		_judge("%s, %s" % [q[0], q[2] if q[0] == "gunner" else q[1]], all, 5.6 if q[0] in GOOD else 10.0)
		await get_tree().process_frame


func _judge(name_: String, all: Array, most: float) -> void:
	var ok := all.all(func(r: Dictionary) -> bool: return r.won and r.secs < most and r.secs > 2.8 and r.out <= 0.001 and not r.early and r.runs > 0)
	truth(_say(name_, all), ok)
