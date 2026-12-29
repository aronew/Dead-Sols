extends Arm
## The whip sword. Its blade is a row of steel plates on a cable: shut it is a sword behind her back, let out it reaches further than
## anything else. Round: a lash far ahead, a ring all around her, an arc over everybody's head that comes down hard, and then she shoots
## it out straight, hooks whoever is light enough, reels him in and has him on the point of the closed blade.

## Where the chain points along its length, in degrees (0 ahead, 90 up, more goes on over her head to behind her), at some ticks:
## [tick, how far apart the plates are, at the winch, a quarter, half, three quarters, at the point]. The wave always runs outwards.
const WAVES := {
	"atk1": [[0, 0.129, 120, 95, 60, 30, 0], [2, 0.171, 150, 160, 150, 125, 95], [3, 0.206, 118, 150, 165, 165, 150], [4, 0.223, 52, 110, 150, 170, 172],
		[5, 0.231, 14, 48, 108, 150, 172], [6, 0.236, 0, 10, 42, 98, 145], [7, 0.240, -3, 0, 6, 28, 70], [8, 0.240, 4, -5, -5, 2, 12],
		[10, 0.240, 12, -2, -12, 0, 14], [13, 0.236, 8, -8, -14, -2, 16], [15, 0.223, 0, -14, -14, -6, 8]],
	"atk3": [[0, 0.130, 215, 190, 180, 178, 180], [3, 0.201, 125, 165, 186, 186, 182], [5, 0.251, 84, 118, 150, 166, 176], [7, 0.291, 62, 80, 102, 126, 146],
		[9, 0.311, 50, 42, 32, 42, 72], [10, 0.316, 48, 30, 0, -12, 6], [11, 0.321, 46, 22, -26, -56, -56], [12, 0.321, 45, 18, -36, -74, -84],
		[17, 0.321, 40, 8, -38, -70, -82], [19, 0.301, 28, -4, -42, -50, -40]],
	"rush": [[0, 0.103, 200, 186, 180, 180, 180], [2, 0.171, 282, 236, 202, 186, 180], [3, 0.214, 325, 290, 238, 200, 184], [4, 0.240, 350, 332, 298, 244, 205],
		[5, 0.249, 354, 342, 338, 312, 255], [6, 0.249, 354, 340, 344, 350, 332], [7, 0.249, 352, 336, 345, 358, 374], [9, 0.249, 352, 334, 346, 360, 380],
		[12, 0.240, 350, 332, 346, 360, 370]],
	"air1": [[0, 0.120, 140, 150, 148, 135, 110], [2, 0.180, 70, 120, 150, 165, 168], [3, 0.214, 14, 68, 118, 150, 165], [4, 0.231, -14, 12, 62, 115, 150],
		[5, 0.240, -30, -20, 4, 50, 105], [6, 0.240, -34, -36, -30, -10, 30], [7, 0.240, -31, -38, -40, -36, -20], [9, 0.240, -26, -36, -42, -36, -22],
		[11, 0.231, -30, -42, -44, -38, -28]],
}
## Swings that go round: [tick, where the arm points]. The chain follows it, the point last, `late` ticks after the hand.
## flat: round her body, 0 ahead, 90 towards the one who looks on. Otherwise in the plane of the picture, as above.
const ROUNDS := {
	"atk2": {flat = true, late = 5.0, way = [[-6, 170], [0, 149], [2, 34], [4, -8], [6, -66], [8, -128], [10, -178], [12, -232], [14, -290], [16, -352], [18, -360]],
		gap = [[0, 0.120], [3, 0.231], [6, 0.317], [14, 0.317], [20, 0.249]], end = 23, high = 0.92},
	"air2": {flat = false, late = 4.5, way = [[-6, 190], [0, 92], [2, 4], [4, -86], [6, -180], [8, -268], [10, -380], [12, -394]],
		gap = [[0, 0.129], [3, 0.206], [6, 0.231]], end = 15, high = 0.0},
	"slam_land": {flat = true, late = 3.4, way = [[-6, 200], [0, 120], [2, 10], [4, -90], [6, -190], [8, -280], [10, -360]],
		gap = [[0, 0.103], [2, 0.214], [4, 0.300], [8, 0.300], [12, 0.223]], end = 11, high = 0.12},
}
const TILT := 0.24                          ## the ring is looked at from a little above
const REST := [-80.0, -60.0, -24.0, 12.0, 46.0]      ## how it hangs when she stands: down from her hand, a loop over the floor, its point up
const LAID := [-84.0, -72.0, -22.0, 0.0, -3.0]       ## and among the people on the train: all of the end lies on the floor
const FAR := 6.2                            ## how far it can be shot
const SHOT := 1.25                          ## cells per tick
const STACK := 10                           ## that many plates stay at the winch meanwhile
const LIGHT := 1.4                          ## nobody heavier than that is pulled off his feet
const STAB := 22                            ## the tick of the last blow

var chain_ := Chain.new()
var root := Vector2.ZERO                    ## the mouth of the winch, now
var root_was := Vector2.ZERO                ## and a tick ago
var hook: Mob = null                        ## who hangs on it
var out := 0.0                              ## how far the point is, while it is shot
var pull := 0.0                             ## how fast she reels
var seen := ["", -1]                        ## the clip and its tick last time
var was_shut := true
var began := 0                              ## how far into this clip it has come by itself


func _init() -> void:
	name = "whip"
	title = "WHIP SWORD"
	tells = "hits far and on all sides, and pulls the light ones in"
	art = "hero_whip"
	flick = false
	sweeps_by = false                 # the point of it is in the chain (carried)
	rise = -1
	swings = {
		"atk1": {hit = 7, next = 16, free = 18, power = 30.0, reach = Rect2(-0.2, -2.1, 5.0, 1.9), lunge = 0.18, stop = 4, kick = 0.10, cut = 4.0,
			does = [[2, "sound", "swing1", -9.0, 0.8], [4, "sound", "rattle", -9.0, 1.1], [5, "dust", -0.6, -1.0, 0.6]]},
		"atk2": {hit = 6, next = 22, free = 24, power = 17.0, reach = Rect2(-0.2, -2.0, 4.0, 2.05), lunge = 0.0, stop = 3, kick = 0.06, cut = 5.0,
			also = [{hit = 10, reach = Rect2(-3.6, -2.0, 3.7, 2.05)}, {hit = 18, reach = Rect2(-0.2, -2.0, 4.6, 2.05)}],
			does = [[2, "sound", "rattle", -9.0, 0.95], [3, "sound", "swing2", -7.0, 0.72], [9, "sound", "swing2", -8.0, 0.82], [15, "sound", "swing1", -7.0, 0.9], [4, "dust", 0.0, 1.0, 0.5], [10, "dust", 0.0, -1.0, 0.5]]},
		"atk3": {hit = 12, next = 23, free = 25, power = 40.0, reach = Rect2(0.5, -3.3, 4.5, 3.4), lunge = 0.22, stop = 6, kick = 0.08, cut = 80.0,
			does = [[3, "dust", 0.0, -1.0, 0.7], [3, "sound", "swing1", -9.0, 0.7], [6, "sound", "rattle", -8.0, 0.85], [8, "sound", "swing3", -5.0, 0.86]]},
		"atk4": {hit = STAB, again = 0, next = 34, free = 35, power = 56.0, reach = Rect2(-0.4, -2.0, 3.6, 1.95), lunge = 0.30, stop = 9, kick = 0.30, cut = -3.0, big = true,
			does = [[21, "sound", "swing3", -4.0, 1.2], [21, "wind", 5, 1.3, 2.8], [21, "dust", -0.5, -1.0, 1.0], [21, "slash", 0.35, -0.92, 4.05, -1.02, 0.012, 0.24, 11], [22, "punch", 0.03]]},
		"rush": {hit = 5, next = 14, free = 16, power = 38.0, reach = Rect2(-0.2, -1.6, 5.2, 1.65), lunge = 0.0, stop = 5, kick = 0.14, cut = -14.0, glide = [0, 9, 0.30, 0.10],
			does = [[2, "sound", "rattle", -9.0, 1.05], [3, "sound", "swing3", -6.0, 1.1], [3, "dust", 0.0, -1.0, 0.9]]},
		"air1": {hit = 6, next = 13, free = 14, power = 28.0, reach = Rect2(-0.2, -2.2, 4.2, 4.4), lunge = 0.0, stop = 4, kick = 0.08, cut = 42.0,
			does = [[2, "sound", "swing1", -9.0, 0.9], [3, "sound", "rattle", -10.0, 1.15]]},
		"air2": {hit = 4, next = 16, free = 16, power = 16.0, reach = Rect2(-2.8, -3.6, 5.6, 5.0), lunge = 0.0, stop = 2, kick = 0.04, cut = 60.0,
			also = [{hit = 9, cut = -60.0}],
			does = [[1, "sound", "rattle", -9.0, 1.0], [2, "sound", "swing2", -8.0, 0.8], [7, "sound", "swing2", -8.0, 0.95]]},
	}
	slam = {power = [42.0, 84.0], wide = [2.3, 3.0], ahead = 0.0, crack = 0.8, shake = [0.12, 0.22], stop = [4, 7], jump = 8, next = 13, free = 15}


func given_to(h: Hero) -> void:
	super(h)
	h.behind.add_child(chain_.far)
	h.before.add_child(chain_.near)
	chain_.far.hide()
	chain_.near.hide()


func let_go() -> void:
	if hero:
		_unhook()
	chain_.far.queue_free()
	chain_.near.queue_free()


func stowed() -> void:
	_unhook()
	out = 0.0
	chain_.far.hide()
	chain_.near.hide()


# ------------------------------------------------------------------ the fourth move
func swinging(s: Dictionary) -> void:
	super(s)
	if hero.swing != "atk4":
		return
	var t := hero.st
	if t == 1:
		_unhook()
		out = 0.0
		pull = 0.0
		Sfx.play("clack", -8.0, 1.1)
	elif t == 3:
		Sfx.play("rattle", -6.0, 1.3)
		Sfx.play("swing1", -7.0, 1.3)
		game.fx.wind(hero.pos, hero.dir, 4, 0.7, 3.0)
	if t >= 3 and t <= 9 and hook == null and not (t == 9 and out <= 0.0):
		_shoot()
	elif hook and t < STAB:
		_reel_in(t)
	elif out > 0.0:                                           # empty: it comes back faster than it flew
		out = maxf(out - 1.7, 0.0)
		if out < 1.45:
			out = 0.0


## It flies straight ahead until somebody is on it, or a wall, or the cable ends. Then there is nothing to wait for.
func _shoot() -> void:
	var before := out
	out = minf(out + SHOT, FAR)
	var d := hero.dir
	var best: Mob = null
	var near := 99.0
	for m: Mob in game.mobs:
		var x: float = (m.pos.x - root.x) * d
		if m.alive() and x < near and x > -0.9 and x - m.half < out and absf(m.middle().y - root.y) < m.tall * 0.5 + 0.55:
			best = m
			near = x
	if best:
		out = maxf(near, 0.4)
		var c := best.middle()
		var n: int = game.strike(Rect2(c - Vector2(0.05, 0.05), Vector2(0.1, 0.1)), 14.0, d, 0.0, {}, 0.0, false, false, self)
		if n > 0:
			game.freeze(4)
		if n > 0 and best.alive() and best.heavy < LIGHT:
			hook = best
			Sfx.play("hook", -4.0)
			return
		if near < 1.6:
			_go_on(17)
			return
	elif not hero.level.sees(root, root + Vector2(d * out, 0)):
		var at := root + Vector2(d * before, 0)
		game.fx.sparks(at, -d, 6, 0.34, Fx.HOT)
		Sfx.play("clank", -10.0, 1.3)
	elif out < FAR and hero.st < 9:
		return
	_go_on(17)


## Leaning back with all her weight, the crank turning, and whoever it is comes along with his feet dragging.
func _reel_in(t: int) -> void:
	var m := hook
	if not is_instance_valid(m) or not m.alive():
		_unhook()
		_go_on(17)
		return
	var d := hero.dir
	m.held = 3
	m.sway = lerpf(m.sway, -d * 0.24, 0.35)
	m.sprite.lean = m.sway
	if t >= 9:
		pull = minf(pull + 0.085, 0.60)
		var goal := hero.pos.x + d * (1.35 + m.half)
		var way := goal - m.pos.x
		if way * d < 0.0:
			var x := m.pos.x
			m.step_x(clampf(way, -pull, pull))
			if m.flies:
				m.pos.y = move_toward(m.pos.y, root.y + m.tall * 0.5, 0.12)
			if absf(m.pos.x - x) < 0.01:                      # there is a step in the way: it stays there
				pull = 9.0
			if t % 3 == 0 and not m.flies:
				game.fx.kick_up(m.pos + Vector2(-d * 0.2, 0), d, 0.55)
			Sfx.hold("ratchet", -9.0, 0.8 + pull)
		if absf(goal - m.pos.x) < 0.12 or way * d >= 0.0 or pull > 8.0:
			if t < 18:
				_go_on(18)
		elif t == 17:                                         # it is a long way: she cranks on
			_go_on(11)


func _go_on(t: int) -> void:
	hero.st = t
	hero.sprite.seek(t)


func _unhook() -> void:
	if is_instance_valid(hook):
		hook.held = 0
	hook = null


# ------------------------------------------------------------------ the blade itself
func carried() -> void:
	var s := hero.sprite
	var here := s.who == art
	chain_.far.visible = here
	chain_.near.visible = here
	if not here:
		return
	var tip := s.anchor("tip", Vector2(0.9, -1.0))
	root_was = root
	root = hero.pos + tip
	if root_was.distance_to(root) > 4.0:
		root_was = root
	var way := (tip - s.anchor("hand", Vector2(0.5, -1.0))).angle()
	var n: String = s.clip.name
	var t := float(s.time)
	var fresh: bool = seen[0] != n or t < seen[1]
	began = began + 1 if not fresh else 1 if seen[0] == "roll" else int(t)      # a swing can go on in its middle after a roll
	if fresh and n in ["atk1", "atk2", "atk3", "atk4", "rush", "air1", "air2"]:
		chain_.path.clear()
	chain_.level = hero.level
	chain_.light_side = -hero.dir if n in ["atk2", "slam_land"] else hero.dir
	chain_.hot = hero.edge > 0
	chain_.plus = Edge.of(self)
	chain_.lit = game.fx.lit
	var kneels := n in ["slide", "low"]
	if kneels != (seen[0] in ["slide", "low"]) and n in ["slide", "low", "run", "jump", "apex"] and chain_.shut() > 0.8:      # to her other side as one blade, not through the floor
		var from := chain_.tip()
		chain_.lay(root, way)
		hero.swings_by(from - hero.pos, chain_.tip() - hero.pos)
	var goal := PackedVector2Array()
	var sides := PackedFloat32Array()
	var hard := 1.0
	chain_.quick = 0.22
	chain_.want = Chain.LOOSE
	if hero.state == Hero.S.ATTACK or hero.state == Hero.S.SLAM or hero.state == Hero.S.SLAM_LAND:
		hard = minf(0.32 + 0.30 * minf(t, began), 1.0)         # it swings over from wherever it is
		if WAVES.has(n):
			var keys: Array = WAVES[n]
			if t <= keys[keys.size() - 1][0]:
				var now := _over(n, t, began)
				var step := now - _over(n, t - 1.0, began - 1)
				goal = _wave(keys, now, root)
				var fine := 4 * maxi(roundi(step), 1)
				for k in fine:
					var u := now - step * (1.0 - (k + 1.0) / fine)
					if u >= 1.5 and u <= keys[keys.size() - 1][0] - 5.0:
						chain_.seen_at(_wave(keys, u, root_was.lerp(root, (k + 1.0) / fine))[Chain.N])
		elif ROUNDS.has(n):
			var r: Dictionary = ROUNDS[n]
			if t <= r.end:
				goal = _round(r, t, root, sides)
				for k in 4:
					var u: float = t - 0.75 + 0.25 * k
					if u >= 1.5 and u <= r.end - 2.0:
						var side := PackedFloat32Array()
						var q := _round(r, u, root_was.lerp(root, 0.25 + 0.25 * k), side)
						chain_.seen_at(q[Chain.N], side[Chain.N] if not side.is_empty() else 1.0)
		elif n == "atk4":
			chain_.want = Chain.SHUT
			chain_.quick = 0.5
			hard = 1.0 if t >= 3.0 else hard
			if hook:
				goal = _shot(root, hook.middle() + Vector2(-hero.dir * hook.half * 0.35, -0.05), t)
			elif out > 0.0:
				goal = _shot(root, root + Vector2(hero.dir * out, 0.02), t)
		elif n == "slam_fall" and t >= 3.0:
			var x := root.x + hero.dir * 0.05
			var y := minf(hero.level.floor_below(x, root.y), root.y + 7.0)
			goal = _shot(root, Vector2(x, lerpf(root.y, y, clampf((t - 2.0) / 3.0, 0.0, 1.0))), t)
			chain_.want = Chain.SHUT
	else:
		match n:
			"idle":
				goal = _rest()
				hard = 0.17
				chain_.quick = 0.09                              # the plates slide out one after another
			"run_stop", "land", "land_hard":
				goal = _rest()
				hard = 0.09
				chain_.quick = 0.09
			"run", "run_start", "turn", "roll", "slide", "low", "flip", "mantle", "iai", "heal":
				chain_.want = Chain.SHUT
				chain_.quick = 0.30
			"jump", "apex", "fall":
				chain_.want = 0.14
	chain_.weight = 0.008 if not hero.grounded else (0.003 if n == "idle" else 0.0145)      # in the air it follows her like a ribbon
	if not goal.is_empty() and hard >= 1.0:
		chain_.gap = goal[1].distance_to(goal[2])
	chain_.tick(hero.pos, root, way, goal, hard, sides)
	_lands(n, int(t), fresh)
	var shut_ := chain_.gap < Chain.SHUT + 0.006
	if shut_ and not was_shut:
		Sfx.play("clack", -14.0 if n != "atk4" else -7.0, game.rng.randf_range(0.95, 1.08))
	was_shut = shut_
	seen = [n, s.time]


## What happens where the point of it is.
func _lands(n: String, t: int, fresh: bool) -> void:
	if t == seen[1] and not fresh:
		return
	var at := chain_.tip()
	var d := hero.dir
	if (n == "atk1" and t == 8) or (n == "atk2" and t == 20) or (n == "air1" and t == 7) or (n == "rush" and t == 7):
		Sfx.play("crack", -4.0 if n == "atk1" else -7.0, game.rng.randf_range(0.94, 1.06))
		game.fx.star(at + Vector2(d * 0.12, 0), 0.62, hero.edge > 0)
	if n == "rush" and t >= 4 and t <= 9 and chain_.floor_at(at) - at.y < 0.15:
		game.fx.sparks(at, d, 2, 0.30, Fx.HOT)
	if n == "atk3" and t == 12:
		Sfx.play("crack", -4.0, 0.86)
		Sfx.play("stomp", -6.0, 1.25)
		game.fx.quake(at + Vector2(0, Chain.LIFT), 0.85)
		game.fx.shards(at, d, 5, game.fx.dust_light, 0.17)
		game.fx.shards(at, -d, 4, game.fx.dust_light, 0.15)
		game.kick(Vector2(0.02 * d, 0.14))


## Taken up in the middle, after a roll, the arc is still behind her: so it comes over her head all the same, only faster.
static func _over(n: String, t: float, since: int) -> float:
	return t - maxf(5.0 - 2.0 * since, 0.0) if n == "atk3" and since < t else t


# ---- its shapes
## Between two lines of numbers that begin with a tick.
static func _between(keys: Array, t: float) -> PackedFloat32Array:
	var k := 0
	while k < keys.size() - 2 and t >= keys[k + 1][0]:
		k += 1
	var a: Array = keys[k]
	var b: Array = keys[k + 1]
	var u := clampf((t - a[0]) / (b[0] - a[0]), 0.0, 1.0)
	var out_ := PackedFloat32Array()
	for i in range(1, a.size()):
		out_.append(lerpf(a[i], b[i], u))
	return out_


func _wave(keys: Array, t: float, from: Vector2) -> PackedVector2Array:
	var v := _between(keys, t)
	var line := _bent(from, v[0], v.slice(1))
	if keys == WAVES.atk3 and t >= 10.0:                    # its point always finds the floor, a step up or down
		var n := Chain.N
		var h := clampf(chain_.floor_at(line[n]) - line[n].y, -1.3, 1.3) * clampf((t - 10.0) / 2.0, 0.0, 1.0)
		for i in range(1, n + 1):
			line[i].y += h * pow(maxf((float(i) / n - 0.35) / 0.65, 0.0), 1.2)
	return line


## A line of plates that starts there and runs the way these angles say.
func _bent(from: Vector2, gap: float, ways: PackedFloat32Array) -> PackedVector2Array:
	var line := PackedVector2Array([from])
	var q := from
	for i in Chain.N:
		var s := (i + 0.5) / Chain.N * 4.0
		var k := mini(int(s), 3)
		var a := deg_to_rad(cubic_interpolate(ways[k], ways[k + 1], ways[maxi(k - 1, 0)], ways[mini(k + 2, 4)], s - k))
		q += Vector2(cos(a) * hero.dir, -sin(a)) * gap
		q.y = minf(q.y, chain_.floor_at(q))
		line.append(q)
	return line


func _rest() -> PackedVector2Array:
	var ways := PackedFloat32Array(LAID if game.run.riding else REST)
	for i in 5:
		ways[i] += sin(game.ticks * 0.030 - i * 0.9) * (2.0 + (0.4 if game.run.riding else 2.2) * i)       # it is never quite still
	return _bent(root, Chain.LOOSE, ways)


## Round her, or round in the air: every plate is where the arm pointed a little earlier.
func _round(r: Dictionary, t: float, from: Vector2, sides: PackedFloat32Array) -> PackedVector2Array:
	var gap := _between(r.gap, t)[0]
	var line := PackedVector2Array([from])
	var q := from
	var nearer := (hero.sprite.frame().at.get("deep", Vector2.ZERO) as Vector2).x
	sides.append(1.0 if nearer >= -0.05 else -1.0)
	var x := from.x
	var high: float = hero.pos.y - from.y
	for i in range(1, Chain.N + 1):
		var a := deg_to_rad(_between(r.way, t - r.late * (i - 0.5) / Chain.N)[0])
		if r.flat:
			x += cos(a) * gap * hero.dir
			nearer += sin(a) * gap
			var u := smoothstep(0.0, 5.0, float(i))
			q = Vector2(x, hero.pos.y - lerpf(high, r.high, u) + nearer * TILT * u)
			sides.append(1.0 if nearer >= 0.0 else -1.0)
		else:
			q += Vector2(cos(a) * hero.dir, -sin(a)) * gap
			sides.append(1.0)
		q.y = minf(q.y, chain_.floor_at(q))
		line.append(q)
	return line


## Shot out straight: most of the plates still sit at the winch, the last ones fly ahead with the cable singing behind them.
func _shot(from: Vector2, to: Vector2, t: float) -> PackedVector2Array:
	var line := PackedVector2Array([from])
	var way := to - from
	var long := maxf(way.length(), 0.01)
	way /= long
	var side := Vector2(-way.y, way.x)
	var n := Chain.N
	for i in range(1, n + 1):
		var s: float
		if i <= STACK:
			s = minf(0.045 + Chain.SHUT * (i - 1), long * i / float(n))
		else:
			s = maxf(long - (n - i) * 0.24, long * i / float(n) if long < 1.6 else 0.045 + Chain.SHUT * (i - 1))
		var sing := sin(t * 2.4 + s * 2.1) * 0.035 * sin(PI * clampf(s / long, 0.0, 1.0))
		line.append(from + way * s + side * sing)
	return line
