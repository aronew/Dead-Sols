extends "res://tests/feel.gd"
## Fights with two, three and four of them at once: how often somebody strikes, and whether she can answer every blow.
##   godot --headless --path game --fixed-fps 60 res://tests/turns.tscn -- [--fights=8] [--groups=tech+riot,press+tech+drone]
## Once she only stands there and nothing hurts anybody: so often do they strike by themselves. Then the test player fights them.
## A blow is counted in the tick in which its warning is over and it is let go. Between two of them lie 46 ticks (main.APART), or 42 if the second
## is one whose blade is drawn falling for four ticks more.

const GROUPS := ["tech", "tech+tech+riot", "riot+tech+drone", "press+tech+archer", "wire+riot+tech", "drone+drone+tech", "tech+riot+tech+riot", "press+riot+archer+drone"]
const AT := [5.0, 7.5, -6.0, -8.5]              ## where they begin, seen from her
const PLACE := Vector2(12.5, 27.0)              ## the first floor of the harbour: 24 cells without a step
const BROKEN := ["flinch", "fall", "stagger", "rise", "patrol", "notice", "chase", "hunt", "hover", "rest", ""]

var fights := 6
var out := {}                                   ## what is counted in one group


## Plays as it always does, but it goes to whoever is far away instead of on to the next room.
class Fighter extends Bot:
	func _travel(pad: Pad, h: Hero) -> void:
		leap = []
		var foe := _nearest(h)
		if foe and h.state == Hero.S.MOVE:
			_go_to(pad, h, foe.pos.x)


func _ready() -> void:
	var groups: Array = GROUPS
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fights="):
			fights = int(a.get_slice("=", 1))
		if a.begins_with("--groups="):
			groups = Array(a.get_slice("=", 1).split(","))
	main = (load("res://main.tscn") as PackedScene).instantiate()
	main.run.fixed = ["harbour"]
	main.only = PackedStringArray(["none"])
	add_child(main)
	await get_tree().process_frame
	main.set_physics_process(false)
	h = main.hero
	pad = main.pad
	print("\n%-26s | %-39s | %s" % ["", "she only stands there, 40 seconds", "the test player fights, %d times, their life is three times as long" % fights])
	print("%-26s | %6s %6s %6s %6s %6s  | %6s %6s %6s %6s %6s %6s %6s %6s" % ["", "a 10 s", "close", "double", "still", "heap", "a 10 s", "close", "double", "still", "heap", "life", "secs", "died"])
	for g: String in groups:
		var line := "%-26s |" % g
		out = {ticks = 0, blows = 0, close = 0, double = 0, still = 0, calm = 0, heap = 0, life = 0.0, died = 0}
		_fight(g, 1, false)
		line += " %6.1f %6d %5.0f%% %5.0f%% %5.0f%%  |" % [_rate(), out.close, _part(out.double), 100.0 * out.still / maxf(out.calm, 1.0), _part(out.heap)]
		out = {ticks = 0, blows = 0, close = 0, double = 0, still = 0, calm = 0, heap = 0, life = 0.0, died = 0}
		for s in fights:
			_fight(g, s + 1, true)
		line += " %6.1f %6.1f %5.0f%% %5.0f%% %5.0f%% %6.0f %6.1f %6d" % [_rate(), float(out.close) / fights, _part(out.double), 100.0 * out.still / maxf(out.calm, 1.0), _part(out.heap), out.life / fights, out.ticks / 60.0 / fights, out.died]
		print(line)
	print("""
a 10 s: blows let go in ten seconds of the fight     close: blows of two of them less than 42 ticks apart (per fight)
double: of the time, two or more show a warning     still: of the time in which somebody only waits, he has not moved for half a second
heap: of the time, two or more stand within 1.9 of her     life: what she loses in a fight""")
	get_tree().quit()


func _rate() -> float:
	return out.blows / maxf(out.ticks / 600.0, 0.01)


func _part(n: int) -> float:
	return 100.0 * n / maxf(out.ticks, 1.0)


func _fight(group: String, seed_: int, plays: bool) -> void:
	fresh(PLACE.x, PLACE.y)
	for x in range(3, 23) if "widow" in group else []:    # she needs a beam over the floor, five cells up
		main.level.stands[Vector2i(x, int(PLACE.y) - 6)] = true
	seed(seed_)
	main.rng.seed = seed_ * 31
	if main.get("lands") != null:
		main.lands = -999
	var bot := Fighter.new()
	bot.game = main
	bot.script_name = "play"
	bot.t = 200
	bot.rng.seed = seed_
	var them: Array[Mob] = []
	for k in group.split("+").size():
		var kind := group.get_slice("+", k)
		var m := foe(kind, PLACE.x + AT[k], PLACE.y - (3.5 if kind in Run.AIR else 0.0))
		m.dir = -signf(AT[k])
		m.threat = 5.0
		m.hp *= 3.0 if plays else 10000.0                   # long enough to see how they take turns
		m.hp_max = m.hp
		them.append(m)
	var wound := {}
	var rests := {}
	var last := -999
	var who := -1
	for i in (2400 if not plays else 2700):
		if plays:
			bot.fill(pad)
		else:
			h.safe = 9
			h.pos.x = PLACE.x
		var frozen: bool = main.frozen > 0
		if not frozen:
			h.hp = h.hp_max
			h.rally = h.hp
		step()
		out.life += h.hp_max - h.hp
		if frozen:
			continue
		out.ticks += 1
		var warns := 0
		var near := 0
		var left := 0
		for k in them.size():
			if not is_instance_valid(them[k]) or them[k].dead:
				continue
			left += 1
			var m := them[k]
			m.threat = maxf(m.threat, 3.0)                      # nobody loses her out of sight
			var now := m.winding_up()
			warns += int(now)
			near += int(m.grounded and absf(m.pos.x - h.pos.x) < 1.9 and absf(m.pos.y - h.pos.y) < 1.5)
			if wound.get(k, false) and not now and not m.state in BROKEN:
				out.blows += 1
				if who != k and who >= 0 and main.ticks - last < 42:
					out.close += 1
				last = main.ticks
				who = k
			wound[k] = now
			if m.state == "chase" and not now:
				rests[k] = rests.get(k, 0) + 1 if absf(m.pos.x - m.last.x) < 0.004 else 0
				out.calm += 1
				out.still += int(rests[k] > 30)
			else:
				rests[k] = 0
		out.double += int(warns > 1)
		out.heap += int(near > 1)
		if left == 0:
			break
	if h.state == Hero.S.DEAD:
		out.died += 1
