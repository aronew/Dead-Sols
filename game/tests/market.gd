extends Node
## Lets the test player run through whole markets in the real game, to the train: over stairs, up and down on lifts, through shutters.
##   node tools/district/prove.js 0-9 /tmp/ways
##   godot --headless --path game --fixed-fps 60 res://tests/market.tscn -- --bot=run --ways=/tmp/ways --plans=0-9
## With --foes everybody is there, and --bot=play fights them on its way.

const LONG := 60 * 240                   ## ticks a run may take
var game: Node
var plans: Array[int] = []
var n := -1
var fails := 0
var ticks := 0
var still := 0
var was := Vector2.ZERO
var out := 0                             ## ticks she was out of the picture
var out_at := Vector2.ZERO
var stuck := 0
var in_ground := 0
var ground_at := Vector2.ZERO
var rides := 0
var riding := false
var lives := 0
var spent := 0
var foes := false


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--plans="):
			for q in a.get_slice("=", 1).split(","):
				var from := int(q.get_slice("-", 0))
				for k in range(from, (int(q.get_slice("-", 1)) if "-" in q else from) + 1):
					plans.append(k)
		if a == "--foes":
			foes = true
	if plans.is_empty():
		plans = [0]
	game = (load("res://district.tscn") as PackedScene).instantiate()
	game.market.wants = plans[0]
	if not foes:
		game.only = PackedStringArray(["none"])
	add_child(game)
	_next()


func _next() -> void:
	n += 1
	if n >= plans.size():
		print("\n%s" % ("all good" if fails == 0 else "%d of %d failed" % [fails, plans.size()]))
		get_tree().quit(1 if fails else 0)
		return
	game.market.wants = plans[n]
	if n > 0:
		game.start()
	ticks = 0
	still = 0
	out = 0
	in_ground = 0
	rides = 0
	riding = false
	lives = 0
	was = game.hero.pos


func _physics_process(_d: float) -> void:
	if n >= plans.size():
		return
	ticks += 1
	var h: Hero = game.hero
	if h.state == Hero.S.DEAD and game.ending == 169:
		lives += 1
	var high: float = h.pos.y - game.cam.y
	if ticks > 90 and not game.goes and (high < 2.4 or high > game.view.y + 0.1 or h.pos.x < game.cam.x or h.pos.x > game.cam.x + game.view.x):
		out += 1
		out_at = h.pos
	if game.level.inside(h.pos + Vector2(0, -0.9)):
		in_ground += 1
		ground_at = h.pos
		if game.trace:
			game.note("in the ground at %.2f, %.2f, state %d" % [h.pos.x, h.pos.y, h.state])
	var on := false
	for l: Lift in game.tall.lifts:
		on = on or (l.on and l.vel != 0.0)
	if on and not riding:
		rides += 1
	riding = on
	still = still + 1 if h.pos.distance_to(was) < 0.02 else 0
	if still == 200 and game.trace:
		game.note("stands still at %.2f, %.2f, state %d, grounded %s, pad %.1f, way %s" % [h.pos.x, h.pos.y, h.state, h.grounded, game.pad.x, game.bot.way.get("%d,%d" % [floori(h.pos.x), roundi(h.pos.y)], [])])
	was = h.pos
	if game.trace and ticks > LONG - 1200 and ticks % 60 == 0:
		var near: Array = game.mobs.filter(func(m: Mob) -> bool: return m.alive() and m.pos.distance_to(h.pos) < 14.0).map(func(m: Mob) -> String: return "%s %.1f,%.1f" % [m.kind, m.pos.x, m.pos.y])
		game.note("still there: at %.1f, %.1f, near %s" % [h.pos.x, h.pos.y, near])
	if game.goes or ticks > LONG or (still > 500 and not foes):
		var free := 0
		for s: Shutter in game.tall.shutters:
			free += 1 if s.gone else 0
		var good: bool = game.goes and out < 8 and in_ground < 3
		fails += 0 if good else 1
		print("%s plan %4d  %5.1f s  %d rides  %d of %d shortcuts opened%s%s%s%s" % ["ok  " if good else "FAIL", plans[n], ticks / 60.0, rides, free, game.tall.shutters.size(),
			"" if game.goes else "   DID NOT ARRIVE: at %.1f, %.1f in %s (%d of it)" % [h.pos.x, h.pos.y, game.level.rooms[game.here].name, int(h.pos.x) - game.level.rooms[game.here].at.x],
			"" if out == 0 else "   out of the picture for %d ticks, last at %.1f, %.1f" % [out, out_at.x, out_at.y],
			"" if in_ground == 0 else "   in the ground for %d ticks at %.1f, %.1f in %s (%.1f of it)" % [in_ground, ground_at.x, ground_at.y, game.level.rooms[game.level.room_at(ground_at.x)].name, ground_at.x - game.level.rooms[game.level.room_at(ground_at.x)].at.x],
			"" if not foes else "   %d beaten, died %d times, %d chests, life %d" % [game.beaten, lives, game.chests_found, int(h.hp)]])
		_next()
