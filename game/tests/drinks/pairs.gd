extends RefCounted
## Two or three drinks at once. For each such round random hands play a while among enemies, with every sword and every gun in turn, and somebody looks at every tick
## whether anything happens that must not: an error in a script, more life than she can have, life that comes back faster than the rule says (Hero.won), a
## place outside the level or in the ground, a move that never ends, time that stays slow, a number below zero. The same for everybody else: nobody stands in a
## wall, hangs in the air, is held for ever or goes on without any life. When the keys are let go everything has to come to rest: she, they, the time and every sound.
## At the end of a round she falls in the middle of it, and then nothing of hers strikes any more, and the next run begins without a drink.
## All of it runs as the game runs it, with slow time, and with a picture now and then: so whatever a drink draws is drawn, and its errors are heard.
##   godot --headless --path game --fixed-fps 60 res://tests/drinks.tscn -- --part=pairs --share=1/3      the first third of all pairs. All of them take some minutes
##   ... --pairs=double+chaser,hops+hang+onme     only these, two or three together
##   ... --with=double       every pair with this one in it
##   ... --threes=40         so many rounds of three instead, thrown by dice
##   ... --ticks=1500 --seed=4      how long each of them plays, and with which dice
##   ... --kinds=runner,ronin,widow      other enemies than the six of the first rooms. all: every one there is (it needs memory)
##   ... --pairs=none        the same without a drink: what is found there has nothing to do with them
## --rooms=yard plays it in another room (the first one of the list).

const SWORDS := ["katana", "giant", "twin", "long", "whip", "motor"]
const GUNS := ["smg", "double", "laser"]
const FOES := ["tech", "archer", "wire", "drone", "riot", "press"]
const LASTS := {Hero.S.ATTACK: 400, Hero.S.DODGE: 90, Hero.S.SLAM: 240, Hero.S.SLAM_LAND: 120, Hero.S.CUT: 120, Hero.S.SLIDE: 900, Hero.S.MANTLE: 120}      ## more ticks of a move than any can have
const IN_AIR := 600
const HANGS := 260                       ## so many ticks nobody else is in the air who cannot fly,
const HELD := 120                        ## and so long nobody is held
const SLOW := 200                        ## so many ticks in a row time may be slow
const PICTURE := 12                      ## every so many ticks a picture is made
const HERS := ["aloft", "charge", "ratchet", "motor_cut", "motor_rev", "drag", "slide_wet", "slide_dry"]      ## sounds that go on for as long as she does something
const FREE := {"after": ["drop"], "widow": ["drop", "leap"]}      ## in these they may be in the air for longer, and the widow under her beam
const STILL := 420                       ## so many ticks in one place, whatever is pressed

var t: Node
var h: Hero
var rng := RandomNumberGenerator.new()
var ears := Ears.new()
var ticks := 900
var kinds := FOES
var found := {}                          ## what is wrong in this round
var last: Array[String] = []
var count := 0
var of_them := {}                        ## for everybody else: for how many ticks he has been in a wall, in the air, held
var slow := 0                            ## ticks in a row time has been slow
var whole := {}                          ## the names of all whole numbers of a script,
var was := {}                            ## and how large each of them was when it was last looked at


## Somebody else reads the keys: nobody does.
class Mute extends Bot:
	func fill(_pad: Pad) -> void:
		pass


## Hears every error of a script.
class Ears extends Logger:
	var heard: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT:
			heard.append("%s (%s:%d)" % [rationale if rationale else code, file, line])


func run(test: Node) -> void:
	t = test
	h = t.h
	var began := Time.get_ticks_msec()
	OS.add_logger(ears)
	var seed_ := 1
	var with := ""
	var said := ""
	var threes := 0
	var share := [1, 1]
	for a in OS.get_cmdline_user_args():
		var what := a.get_slice("=", 1)
		match a.get_slice("=", 0):
			"--ticks": ticks = int(what)
			"--seed": seed_ = int(what)
			"--with": with = what
			"--pairs": said = what
			"--threes": threes = int(what)
			"--kinds": kinds = Array(Art.WHO + Art.FOES).filter(func(k: String) -> bool: return k != "hero") if what == "all" else Array(what.split(","))
			"--share": share = [int(what.get_slice("/", 0)), int(what.get_slice("/", 1))]
	t.main.bot = Mute.new()
	rng.seed = seed_
	var them := _threes(threes) if threes else _pairs(with)
	if said:
		them.assign(Array(said.split(",")).map(func(q: String) -> Array: return Array(q.split("+")) if q != "none" else []))
	var asleep: Array = []
	for i in range(share[0] - 1, them.size(), share[1]):
		for id: String in them[i]:
			if not ResourceLoader.exists("res://src/drinks/%s.gd" % id) and not id in asleep:
				asleep.append(id)
		await _plays(them[i], i, seed_)
	if asleep:
		print("      (there is no file yet for %s)" % ", ".join(PackedStringArray(asleep)))
	OS.remove_logger(ears)
	t.main.bot = null
	print("      %d s" % ((Time.get_ticks_msec() - began) / 1000))


func _pairs(with: String) -> Array:
	var out := []
	var all: Array = Drinks.LIST.keys()
	for i in all.size():
		for k in range(i + 1, all.size()):
			if Drinks.never_with(all[i]) != all[k] and (with == "" or with in [all[i], all[k]]):
				out.append([all[i], all[k]])
	return out


func _threes(n: int) -> Array:
	var out := []
	while out.size() < n:
		var all: Array = Drinks.LIST.keys()
		var q := []
		while q.size() < 3:
			var id: String = all[rng.randi() % all.size()]
			if not id in q and not Drinks.never_with(id) in q:
				q.append(id)
		out.append(q)
	return out


## One round: with every gun once, and with three of the swords. The next round takes the other three.
func _plays(ids: Array, i: int, seed_: int) -> void:
	found.clear()
	was.clear()
	of_them.clear()
	slow = 0
	ears.heard.clear()
	rng.seed = hash([seed_, i])
	t.main.rng.seed = hash([seed_, i, 1])
	var fell := 0
	var hits := 0
	var arms := PackedStringArray()
	for k in 3:
		var sword: String = SWORDS[(i * 3 + k) % 6]
		var gun: String = GUNS[(i / 2 + k) % 3]
		arms.append(sword + "/" + gun)
		_stands()
		h.take_up(sword, true)
		h.take_up(gun, true, false)
		t.with_drinks("")
		await _picture()
		var had := _things()
		t.with_drinks(",".join(PackedStringArray(ids)))
		var q: Array = await _hands(ids, "%s with %s" % [sword, gun])
		fell += q[0]
		hits += q[1]
		if k == 2:
			await _falls(ids, "%s with %s" % [sword, gun])
			continue
		t.with_drinks("")
		t.fresh()
		await _picture()
		await _picture()
		if _things() > had:
			found["%d things stay in the picture when it is over" % (_things() - had)] = true
	t.with_drinks("")
	t.pad.clear()
	for e in ears.heard:
		found["an error in a script: " + e] = true
	t.truth("%s   %s: %d blows, %d fell%s" % [" + ".join(PackedStringArray(ids)), ", ".join(arms), hits, fell, "" if found.is_empty() else "   <- " + ", ".join(PackedStringArray(found.keys()))], found.is_empty())


## Somewhere on the platform, or in any other room somewhere on a floor with room for her.
func _stands() -> void:
	t.fresh(rng.randf_range(8.0, 20.0))
	var level: Level = t.main.level
	var r: Room = level.rooms[0]
	if r.name == "station":
		return
	for q in 400:
		var x := r.at.x + rng.randf_range(2.5, r.w - 2.5)
		var at := Vector2(x, level.floor_below(x, r.at.y + rng.randf_range(2.0, r.h - 1.0)))
		h.stand_at(at)
		if at.y < r.at.y + r.h and h._free(x, at.y - h.tall - 0.02) and not _in_ground():
			return


## Returns how many have fallen, and how many blows of hers and of her drinks have gone through somebody.
func _hands(ids: Array, arms: String) -> Array:
	var pad: Pad = t.pad
	var main: Node = t.main
	var left := 0
	var x := 0.0
	var y := 0.0
	var strikes := 0                      # ticks the button stays down
	var pulls := 0
	var up := false
	var fell := 0
	var hits := 0
	var air := 0
	var box := Rect2(h.pos, Vector2.ZERO)
	last.clear()
	h.hp = h.hp_max
	for n in ticks / 3:
		if main.mobs.filter(func(m: Mob) -> bool: return m.alive()).size() < 3 and n % 20 == 0:
			var at := clampf(h.pos.x + rng.randf_range(2.5, 7.0) * (1.0 if rng.randf() < 0.5 else -1.0), 2.0, main.level.rooms[0].w - 2.0)
			_comes(kinds[rng.randi() % kinds.size()], at)
		if left <= 0:
			left = rng.randi_range(4, 40)
			x = [1.0, 1.0, -1.0, -1.0, 0.0][rng.randi() % 5]
			y = 1.0 if rng.randf() < 0.22 else 0.0
			up = rng.randf() < 0.6
			pad.jump = rng.randf() < 0.45
		left -= 1
		pad.x = x
		pad.y = y
		pad.jump_held = up
		var p := rng.randf()
		pad.jump = pad.jump or p < 0.03
		pad.attack = p > 0.03 and p < 0.17
		pad.dodge = p > 0.17 and p < 0.21
		pad.shoot = p > 0.21 and p < 0.27
		if pad.attack:
			strikes = rng.randi_range(1, 60) if rng.randf() < 0.25 else 1
		if pad.shoot:
			pulls = rng.randi_range(1, 60) if rng.randf() < 0.5 else 2
		pad.attack_held = strikes > 0
		pad.shoot_held = pulls > 0
		strikes -= 1
		pulls -= 1
		if h.hp < 30.0:                       # she must not die of it: that is another check
			h.hp = 65.0
			h.rally = 90.0
			h.rally_wait = 200
		var life := h.hp
		var had: Array = main.mobs.map(func(m: Mob) -> Array: return [m, m.hp])
		await _tick()
		var lost := 0.0
		for q: Array in had:
			var now: float = q[0].hp if is_instance_valid(q[0]) else 0.0
			if now < q[1]:
				lost += q[1] - maxf(now, 0.0)
				hits += 1
				fell += int(now <= 0.0)
		last.append("%d at %.2f, %.2f  going %.3f, %.3f  %s/%d %s  life %.1f  keys %d,%d%s%s%s%s" % [n, h.pos.x, h.pos.y, h.vel.x, h.vel.y, Hero.S.keys()[h.state], h.st, h.swing, h.hp, int(x), int(y),
				" jump" if up else "", " strike" if strikes > 0 else "", " roll" if p > 0.17 and p < 0.21 else "", " shoot" if pulls > 0 else ""])
		if last.size() > 12:
			last.pop_front()
		if h.hp > h.hp_max + 0.001:
			_wrong("more life than she can have", ids, arms)
		if h.hp - life > lost * Hero.RALLY_HIT + 0.01:
			_wrong("%.1f life back for %.0f" % [h.hp - life, lost], ids, arms)
		if h.st > LASTS.get(h.state, 1 << 30):
			_wrong("%s never ends" % Hero.S.keys()[h.state], ids, arms)
		_others(ids, arms)
		if n % 20 == 0:
			_numbers(ids, arms)
		slow = slow + 1 if main.slow_left > 0 else 0
		if slow > SLOW:
			_wrong("time stays slow", ids, arms)
		air = 0 if h.grounded else air + 1
		if air > IN_AIR:
			_wrong("she never comes down", ids, arms)
		if main.drinks.guard > 150:
			_wrong("nothing hits her any more", ids, arms)
		if main.frozen > 90:
			_wrong("time stands still", ids, arms)
		box = box.expand(h.pos)
		if n % STILL == STILL - 1:
			if maxf(box.size.x, box.size.y) < 0.8:
				_wrong("stuck", ids, arms)
			box = Rect2(h.pos, Vector2.ZERO)
		var room: Room = main.level.rooms[main.here]
		if not h.pos.is_finite() or h.pos.x < 0.0 or h.pos.x > main.level.w or h.pos.y > room.at.y + room.h + 0.2 or h.pos.y < room.at.y - 40.0:
			_wrong("out of the level", ids, arms)
			_stands()
		elif _in_ground():
			_wrong("in the ground", ids, arms)
			_stands()
		elif main.train.rides() or main.run.riding or h.state == Hero.S.DEAD:
			break
		if found.size() > 3:
			break
	await _rests(ids, arms)
	return [fell, hits]


## One tick, as the game has it. Every now and then a picture is made of it.
func _tick() -> void:
	t.main._physics_process(1.0 / 60.0)
	Sfx._hold_on()
	for k: String in ["jump", "attack", "dodge", "heal", "shoot"]:
		t.pad.set(k, false)
	count += 1
	if count % PICTURE == 0:
		await _picture()


func _picture() -> void:
	await t.get_tree().process_frame


## Somebody comes, where there is room for him.
func _comes(kind: String, x: float) -> void:
	var level: Level = t.main.level
	for k in 12:
		var y := level.floor_below(x, h.pos.y - 1.0 - k * 0.5)
		var flies := kind in Run.AIR
		if y < level.rooms[t.main.here].at.y + level.rooms[t.main.here].h and _is_free(level, Vector2(x, y), 0.8, 2.9 if not flies else 5.0):
			t.foe(kind, x, y if not flies else y - 2.6)
			return
		x = clampf(x + rng.randf_range(-1.5, 1.5), 2.0, level.rooms[0].w - 2.0)


func _is_free(level: Level, at: Vector2, half: float, tall: float) -> bool:
	for dx: float in [-half, 0.0, half]:
		var up := 0.3
		while up < tall:
			if level.inside(at + Vector2(dx, -up)):
				return false
			up += 0.4
	return true


## Everybody else: in a wall, in the air, held, out of the level, or on his feet without any life.
func _others(ids: Array, arms: String) -> void:
	var main: Node = t.main
	var now := {}
	for m: Mob in main.mobs:
		if not m.alive():
			continue
		var q: Array = of_them.get(m, [0, 0, 0, 0])
		now[m] = q
		if not main.awake(m) or main.frozen > 0:
			continue
		var level: Level = main.level
		var by := "%s, %s for %d ticks at %.2f, %.2f" % [m.kind, m.state, m.st, m.pos.x, m.pos.y]
		q[0] = q[0] + 1 if level.inside(m.pos + Vector2(0, -0.3)) or level.inside(m.pos + Vector2(0, -m.tall * 0.6)) else 0
		if q[0] == 4:
			_wrong("%s is in the ground" % m.kind, ids, arms, by)
		q[1] = q[1] + 1 if not m.grounded and not m.flies and not m.state in FREE.get(m.kind, []) and not (m is Widow and (m as Widow).under_beam()) else 0
		if q[1] == HANGS:
			_wrong("%s hangs in the air" % m.kind, ids, arms, by)
		q[2] = q[2] + 1 if m.held > 0 else 0
		if q[2] == HELD:
			_wrong("%s is held for ever" % m.kind, ids, arms, by)
		q[3] = q[3] + 1 if m.hp <= 0.0 else 0
		if q[3] == 3:
			_wrong("%s goes on without any life" % m.kind, ids, arms, by)
		if not m.pos.is_finite() or m.pos.x < 0.0 or m.pos.x > level.w or m.pos.y > level.rooms[level.room_at(m.pos)].at.y + level.rooms[level.room_at(m.pos)].h + 0.2:
			_wrong("%s is out of the level" % m.kind, ids, arms, by)
			m.queue_free()
			main.mobs.erase(m)
	of_them = now


## No number of hers, of what she carries or of what she has drunk runs down below zero. -1 is a word of its own, it is not on, and so is -99: long ago.
func _numbers(ids: Array, arms: String) -> void:
	for o: Object in [h, h.sword, h.gun, t.main.drinks] + t.main.drinks.works + t.main.mobs:
		var file: String = (o.get_script() as Script).resource_path
		if not whole.has(file):
			whole[file] = o.get_property_list().filter(func(q: Dictionary) -> bool: return q.type == TYPE_INT and q.usage & PROPERTY_USAGE_SCRIPT_VARIABLE).map(func(q: Dictionary) -> String: return q.name)
		for n: String in whole[file]:
			var now := int(o.get(n))
			var key := "%s of %s %d" % [n, file, o.get_instance_id()]
			if now < -1 and now < int(was.get(key, now)) and n != "hoist":      # below 0 the marshal sets his blade down
				_wrong("%s of %s runs below zero" % [n, file.get_file()], ids, arms, "%d" % now)
			was[key] = now
	for q: Array in [["flasks", h], ["air_jumps", h], ["hold", h], ["safe", h], ["edge", h], ["guard", t.main.drinks], ["frozen", t.main], ["slow_left", t.main]]:
		if int(q[1].get(q[0])) < 0:
			_wrong("%s is below zero" % q[0], ids, arms)


## How much there is in the picture right now.
func _things() -> int:
	var main: Node = t.main
	return h.find_children("*", "", true, false).size() + [main.fx, main.fx.trail, main.marks, main.behind, main.before].reduce(func(n: int, q: Node) -> int: return n + q.find_children("*", "", true, false).size(), 0)


## Hands off, and nobody does anything to her: whatever she was in the middle of has to be over soon, and she stands there as always. So do the others, the time,
## and whatever sounds.
func _rests(ids: Array, arms: String) -> void:
	var main: Node = t.main
	if main.train.rides() or main.run.riding or h.state == Hero.S.DEAD:
		return
	var still := 0
	var up := false
	for i in 420:
		t.pad.clear()                                              # in every tick, as the game does: a drink may hold the stick for her
		for m: Mob in main.mobs:
			m.meek = true
		h.safe = 5
		t.pad.clear()
		await _tick()
		_others(ids, arms)
		still = still + 1 if h.state == Hero.S.MOVE and h.grounded and h.vel.length() < 0.01 and h.visible and main.frozen == 0 and main.drinks.guard == 0 and main.slow_left == 0 else 0
		if still > 60:                        # so long the motor sword takes to run down
			up = true
			break
	last.append("and then, with no key: %s/%d %s at %.2f, %.2f  going %.3f, %.3f%s%s  guard %d, frozen %d, slow %d" % [Hero.S.keys()[h.state], h.st, h.swing, h.pos.x, h.pos.y, h.vel.x, h.vel.y, "" if h.grounded else " in the air", "" if h.visible else " unseen", main.drinks.guard, main.frozen, main.slow_left])
	if not up:
		_wrong("she does not come to rest", ids, arms)
		return
	if h.aloft.length() > 0.01 or (absf(h.sprite.tilt) > 0.02 and h.level.steep(h.pos) == 0.0) or h.tall != Hero.TALL or not h.arm in [h.sword, h.gun] or h.lent != null or not h.pos.is_finite():
		_wrong("she does not stand there as always", ids, arms, "aloft %s, tilt %.3f, tall %.2f, %s in her hand" % [h.aloft, h.sprite.tilt, h.tall, h.arm.name])
	for n in HERS:
		if Sfx.held.has(n) and Sfx.held[n][0].playing and Sfx.held[n][2] < 12:
			_wrong("one still hears %s" % n, ids, arms)
	for m: Mob in main.mobs:
		if m.alive() and (m.held > 0 or (m.state in ["flinch", "rise"] and m.st > 120) or (m.state == "stagger" and m.st > 200)):
			_wrong("%s does not come to himself" % m.kind, ids, arms, "%s for %d ticks, held %d" % [m.state, m.st, m.held])


## She falls in the middle of something. From then on nothing she has drunk does anything, and the run that begins after it begins without.
func _falls(ids: Array, arms: String) -> void:
	var main: Node = t.main
	var pad: Pad = t.pad
	if main.train.rides() or main.run.riding or h.state == Hero.S.DEAD:
		return
	for i in 90 + rng.randi_range(0, 60):
		pad.x = 1.0 if i % 40 < 20 else -1.0
		pad.y = float(i % 50 > 40)
		pad.jump = rng.randf() < 0.05
		pad.attack = rng.randf() < 0.12
		pad.dodge = rng.randf() < 0.05
		pad.shoot = rng.randf() < 0.08
		pad.shoot_held = pad.shoot or i % 30 < 12
		h.hp = maxf(h.hp, 60.0)
		await _tick()
	for i in 200:
		h.safe = 0
		h.hp = 1.0
		if main.frozen == 0 and h.hurt(50.0, 1.0, h.pos + Vector2(0, -1.0)):
			break
		await _tick()
	if h.state != Hero.S.DEAD:
		_wrong("nothing hurts her", ids, arms)
		return
	var at: int = main.ticks
	var been := false
	for i in 420:
		pad.jump = rng.randf() < 0.1
		pad.attack = rng.randf() < 0.1
		pad.dodge = rng.randf() < 0.1
		pad.shoot = rng.randf() < 0.1
		await _tick()
		if h.state != Hero.S.DEAD:
			been = true
			break
		if i > 1 and not been:
			for id: String in ids:
				if int(main.drinks._did.get(id, -1)) > at + 1:
					_wrong("%s goes on when she is dead" % id, ids, arms)
	if not been:
		_wrong("no new run begins", ids, arms)
	elif not main.drinks.works.is_empty() or not main.drinks.had.is_empty():
		_wrong("she has drunk something before the run began", ids, arms)
	pad.clear()
	main.calm = false


func _in_ground() -> bool:
	return h.state != Hero.S.MANTLE and (t.main.hers.inside(h.pos + Vector2(0, -0.3)) or t.main.hers.inside(h.pos + Vector2(0, -1.0)))


func _wrong(what: String, ids: Array, arms: String, more := "") -> void:
	var key := what if not what.contains(" life back for ") else "life comes back too fast"
	if not found.has(key):
		print("\n%s: %s, %s%s\n    %s" % [what, " + ".join(PackedStringArray(ids)), arms, "   (%s)" % more if more else "", "\n    ".join(last)])
	found[key] = true
