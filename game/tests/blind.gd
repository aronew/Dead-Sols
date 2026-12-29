extends Node
## Plays a few steps from where she stood last, and takes pictures on the way. For somebody who has to find the way through a room by
## looking only, as a player does who sees it for the first time:
##   godot --path game --fixed-fps 60 res://tests/blind.tscn -- --rooms=station,decks,yard --in=1 --only=none --still --hour=13 --weather=1 --state=/tmp/a.json --out=/tmp/a "--do=right 2; right+jump 0.6"
## in: the room it begins in. do: keys and seconds. The keys are right, left, up, down, jump, roll, strike and take.
## With --map=7 instead of the rooms it is a whole district, from its first room on.

const OPEN := 70                         ## ticks until the first picture has opened
const SETTLE := 40                       ## ticks she stands before the keys go down
const EVERY := 40                        ## ticks between two pictures
var game: Node
var steps: Array = []                    ## [keys, from this tick, to that one]
var total := 0
var out := "."
var file := ""
var from := 0
var t := -OPEN - SETTLE
var still := 0
var over := -99999                       ## the tick of the last picture
var n := 0
var shown := -1                          ## the teleporter that was chosen on the map when she stopped


class Keys extends Bot:
	var by: Node

	func fill(pad: Pad) -> void:
		pad.clear()
		for s: Array in by.steps:
			if by.t >= s[1] and by.t < s[2]:
				pad.x = float("right" in s[0]) - float("left" in s[0])
				pad.y = float("down" in s[0]) - float("up" in s[0])
				pad.jump_held = "jump" in s[0]
				pad.attack_held = "strike" in s[0]
				if by.t == s[1]:
					pad.jump = "jump" in s[0]
					pad.dodge = "roll" in s[0]
					pad.attack = "strike" in s[0]
					pad.take = "take" in s[0]


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var what := a.get_slice("=", 1)
		match a.get_slice("=", 0):
			"--out": out = what
			"--state": file = what
			"--in": from = int(what)
			"--do":
				for q in what.split(";", false):
					var w := q.strip_edges().split(" ", false)
					var ticks := int(float(w[1]) * 60.0) if w.size() > 1 else 30
					steps.append([w[0].split("+"), total, total + ticks])
					total += ticks
	game = load("res://main.tscn").instantiate()
	add_child(game)
	game.run.with_ride = false                                # this is about the way through a district
	game.smooth.done = true
	var keys := Keys.new()
	keys.by = self
	game.bot = keys


func _physics_process(_delta: float) -> void:
	t += 1
	var h: Hero = game.hero
	if t == -SETTLE:
		var r: Room = game.level.rooms[from]
		var at := {"x": r.at.x + 1.0, "y": r.at.y + r.left, "dir": 1.0}
		if game.road:
			at = {"x": r.begin().x, "y": r.begin().y, "dir": 1.0}
		if FileAccess.file_exists(file):
			at = JSON.parse_string(FileAccess.get_file_as_string(file))
			var rows: Array = at.get("lifts", [])
			for i in mini(rows.size(), game.lifts.size()):      # they stand where she left them
				game.lifts[i].put(rows[i])
			if game.road:
				_put_back(at)
		h.pos = Vector2(at.x, at.y)
		h.last = h.pos
		h.vel = Vector2.ZERO
		h.dir = at.dir
		game.ground_y = h.pos.y
	if t == -3 and game.road and shown >= 0:                      # the map was open when she stopped: it is again
		var ports: Ports = game.road.ports
		for p in ports.all:
			if absf(p.at.x - h.pos.x) < Ports.NEAR and absf(p.at.y - h.pos.y) < 0.6:
				ports.at_hand = p
				ports.opens_map()
				ports.choose(ports.all[shown])
				ports.open_t = Ports.EARLY                    # she has been looking at it for long enough
	if t >= -SETTLE and t < -4:
		game.lead = h.dir * 1.9
		game.climb = 0.0
		game.falling = 0.0
		game.slope = 0.0
		game.cam = game._cam_goal()
		game.cam_last = game.cam
	if t > total:
		still = still + 1 if h.grounded and h.vel.length() < 0.01 and game.lifts.all(func(l: Lift) -> bool: return l.y == l.goal) else 0
		if over < 0 and (still > 40 or t > total + 200):
			over = t + 3


## In a district: which rooms she has seen, what lies in the cases and what it costs, what she carries, and her gold.
func _put_back(at: Dictionary) -> void:
	var road: Road = game.road
	for k: String in at.been:
		road.been[int(k)] = Vector2(at.been[k][0], at.been[k][1])
	for i in road.finds.size():
		var f := road.finds[i]
		var q: Array = at.finds[i]
		if q[0] != f.what.name or q[3] != f.plus:
			road._hold(f, q[0], q[3])
		f.taken = q[1]
		f.price = q[4]
		f.hers = q[5]
		if q[2]:
			f.t = 200
			f.up = 200
			f.piece[0] = "case_open"
			f.piece[4] = Vector3.ONE
		if q[6]:                                              # she has taken the one beside it
			f.shut = 99
			f.up = 0
			f.piece[0] = "case"
	road.gold.purse.empty(at.gold)
	game.hero.take_up(at.arms[0], true, true, at.plus[0])
	game.hero.take_up(at.arms[1], true, false, at.plus[1])


	for i in road.ports.all.size():
		if at.has("ports") and at.ports[i]:
			var p := road.ports.all[i]
			p.t = 200
			p.still[0] = "capsule_on"
			p.gap = Ports.OPEN
			road.ports._apart(p)
	shown = int(at.get("map", -1))


## The other way round: what the next steps have to begin with.
func _keep() -> Dictionary:
	var road: Road = game.road
	var been := {}
	for k: int in road.been:
		been[str(k)] = [road.been[k].x, road.been[k].y]
	return {"been": been, "finds": road.finds.map(func(f: Road.Find) -> Array: return [f.what.name, f.taken, f.t >= 0, f.plus, f.price, f.hers, f.shut >= 0]),
			"arms": [game.hero.sword.name, game.hero.gun.name], "plus": [game.hero.sword.plus, game.hero.gun.plus], "gold": game.road.gold.purse.has,
			"ports": road.ports.all.map(func(p: Ports.Port) -> bool: return p.awake()), "map": road.ports.all.find(road.ports.chosen) if road.ports.choosing else -1}


func _process(_delta: float) -> void:
	var now := (t > 0 and t < total and t % EVERY == 0) or t == over
	var soon := (t > 0 and t < total and (t + 2) % EVERY < 2) or (over > 0 and t >= over - 2)
	RenderingServer.render_loop_enabled = now or soon or t < -OPEN - SETTLE + 4      # nothing is drawn in between, so it is quick
	if not now:
		return
	var i := n
	n += 1
	var last := t == over
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, "now" if last else "%02d" % i])
	if not last:
		return
	var h: Hero = game.hero
	var i_room: int = game.level.room_at(h.pos)
	var kept := {"x": h.pos.x, "y": h.pos.y, "dir": h.dir, "room": i_room, "at": h.pos.x - game.level.rooms[i_room].at.x, "lifts": game.lifts.map(func(l: Lift) -> float: return l.y)}
	if game.road:
		kept.merge(_keep())
		kept["in"] = game.level.rooms[i_room].name
		print("PLACE %s" % ("the next one" if game.run.legs > 0 else "this one"))
	else:
		print("PLACE %s" % ("the next one" if i_room > from else ("the one before" if i_room < from else "this one")))
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(kept))
	get_tree().quit()
