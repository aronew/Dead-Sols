extends Node
## Films one enemy in a real place, with her beside it, the way it moves in the game:
##   godot --path game --fixed-fps 60 res://tests/foe.tscn -- --rooms=oldtown,yard --only=none --still --hour=19 --weather=0 --foe=thug --put=32,26,1 --her=29,26
##       "--do=0:calm;200:wild;320:hit" --out=folder --span=0-400 --step=3
## do: what happens at which tick. calm: it paces and sees nobody. wild: it has seen her. still: it only stands. hit, low, big, break: she strikes it. turn. her:x puts her elsewhere. set:name:value: something about it is so.
## --hands="b33:roll:-1;b48:strike;b60:run:1;b70:stop": what she does. A number is a tick, b and a number so many ticks after its blow began; from then on
##       "fight" has her follow and strike it. --also=kind,x,y,dir puts a second one there.
## cam: middle of the picture in cells, if it is not to follow the enemy.

var game: Node
var mob: Mob
var opt := {"foe": "riot", "put": "5,25,1", "her": "3,25", "do": "0:calm", "out": ".", "span": "0-200", "step": "3", "cam": "", "safe": "", "hands": "", "also": ""}
var todo: Array[PackedStringArray] = []
var t := -70
var hush := false
var hands: Array[PackedStringArray] = []
var began := -1
var fights := false
var shoots := false


class Held extends Pad:                 # nobody else presses anything
	func read() -> void:
		pass



func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		opt[a.trim_prefix("--").get_slice("=", 0)] = a.get_slice("=", 1)
	for q: String in (opt["do"] as String).split(";"):
		todo.append(q.split(":"))
	for q: String in (opt["hands"] as String).split(";", false):
		hands.append(q.split(":"))
	game = load("res://main.tscn").instantiate()
	add_child(game)
	game.smooth.done = true
	if hands:
		game.pad = Held.new()
		game.hero.pad = game.pad


func _spot(s: String) -> Vector2:
	return Vector2(float(s.get_slice(",", 0)), float(s.get_slice(",", 1)))


func _physics_process(_delta: float) -> void:
	t += 1
	if t < 0:
		return
	var h: Hero = game.hero
	if t == 0:
		h.pos = _spot(opt.her)
		h.last = h.pos
		h.vel = Vector2.ZERO
		game.ground_y = h.pos.y
		mob = game.make(opt.foe, _spot(opt.put))
		mob.dir = float((opt.put as String).get_slice(",", 2))
		h.dir = signf(mob.pos.x - h.pos.x)
		if opt.also:
			var q: PackedStringArray = (opt.also as String).split(",")
			game.make(q[0], Vector2(float(q[1]), float(q[2]))).dir = float(q[3])
	for q in todo:
		if int(q[0]) == t and is_instance_valid(mob):
			_do(q)
	if hands:
		_hands()
	if hush:
		game.calm = true
		if is_instance_valid(mob):
			mob.threat = 0.0
	if opt.safe:
		h.hp = h.hp_max if "hp_max" in h else 100.0
	if is_instance_valid(mob) or opt.cam:
		var mid := _spot(opt.cam) if opt.cam else mob.pos + Vector2(0, -1.6)
		game.climb = 0.0
		game.cam = mid - game.view * 0.5
		game.cam_last = game.cam


func _hands() -> void:
	var pad: Pad = game.pad
	pad.attack = false
	pad.dodge = false
	pad.jump = false
	pad.shoot = shoots and t % 4 == 0
	pad.shoot_held = shoots
	if began < 0 and is_instance_valid(mob) and mob.winding_up():
		began = t
	for q in hands:
		var at := int(q[0].trim_prefix("b")) + began if q[0].begins_with("b") else int(q[0])
		if at != t or (q[0].begins_with("b") and began < 0):
			continue
		match q[1]:
			"roll":
				pad.dodge = true
				pad.x = float(q[2])
			"strike": pad.attack = true
			"shoot":
				pad.shoot = true
				pad.shoot_held = q[2] == "1" if q.size() > 2 else true
			"jump":
				pad.jump = true
				pad.jump_held = true
			"run": pad.x = float(q[2])
			"stop":
				pad.x = 0.0
				pad.jump_held = false
			"fight": fights = true
			"shoot": shoots = q[2] == "1"
	if fights and is_instance_valid(mob):
		var d: float = mob.pos.x - game.hero.pos.x
		pad.x = signf(d) if absf(d) > 1.9 or game.hero.dir != signf(d) else 0.0
		pad.attack = t % 5 == 0 and absf(d) < (4.4 if game.hero.edge > 0 else 2.9)


func _do(q: PackedStringArray) -> void:
	var side: float = signf(mob.pos.x - game.hero.pos.x)
	match q[1]:
		"calm":
			hush = true
			mob.meek = false
			mob.threat = 0.0
		"wild":
			hush = false
			game.calm = false
			mob.meek = false
		"still": mob.meek = true
		"hit": mob.take(12.0, side, 0.10, -0.5, false, false)
		"low": mob.take(12.0, side, 0.10, 0.9, false, false)
		"big": mob.take(20.0, side, 0.2, 0.2, false, true)
		"break": mob.broken()
		"die": mob.take(999.0, side, 0.2, 0.2, false, true)
		"turn": mob.call("turn_round")
		"life": mob.hp = mob.hp_max * float(q[2])
		"go": mob.go(q[2], q[3])
		"her": game.hero.pos.x = float(q[2])
		"set": mob.set(q[2], str_to_var(q[3]))


func _process(_delta: float) -> void:
	var a := int((opt.span as String).get_slice("-", 0))
	var b := int((opt.span as String).get_slice("-", 1))
	var step := int(opt.step)
	RenderingServer.render_loop_enabled = t < -66 or (t >= a - 2 and (t % step == 0 or t < a))
	if t < a or t % step != 0:
		return
	var n := t
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%05d.png" % [opt.out, n])
	if n + step > b:
		get_tree().quit()
