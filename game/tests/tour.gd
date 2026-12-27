extends Node
## Takes pictures of a room from inside the game, with her in it, as the player sees them one after the other:
##   godot --path game --fixed-fps 60 res://tests/tour.tscn -- --rooms=decks,yard --only=none --still --hour=13 --weather=1 --out=folder "--spots=3,25,1;40,27,-1"
## With --marks a red strip and two dark shadows lie on the floor next to her (src/marks.gd).
## spots: x and row of the level, and which way she looks. In the shaft of a lift the lift comes along, in any row of its way. Everything else is an option of the game itself.

const SETTLE := 40                       ## ticks she stands there before the picture is taken
var game: Node
var spots: Array[Vector3] = []
var out := "."
var n := 0
var marks := false
var t := -70                             ## the picture opens first


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a == "--marks":
			marks = true
		if a.begins_with("--out="):
			out = a.get_slice("=", 1)
		if a.begins_with("--spots="):
			for q in a.get_slice("=", 1).split(";"):
				spots.append(Vector3(float(q.get_slice(",", 0)), float(q.get_slice(",", 1)), float(q.get_slice(",", 2)) if q.count(",") > 1 else 1.0))
	game = load("res://main.tscn").instantiate()
	add_child(game)
	game.smooth.done = true


func _physics_process(_delta: float) -> void:
	t += 1
	if n >= spots.size():
		return
	var s := spots[n]
	if t == 0:
		var h: Hero = game.hero
		h.pos = Vector2(s.x, s.y)
		h.last = h.pos
		h.vel = Vector2.ZERO
		h.dir = s.z
		game.ground_y = s.y
		for l: Lift in game.lifts:                # over a shaft she stands on the lift, also half way up
			if l.over(s.x) and s.y >= l.top and s.y <= l.foot:
				l.put(s.y)
		game.falling = 0.0
		game.slope = 0.0
	if t < 0 or t >= SETTLE - 4:
		return
	game.lead = s.z * 1.9
	game.climb = 0.0
	game.cam = game._cam_goal()
	game.cam_last = game.cam


## So far before her on the floor, or behind her.
func _by(s: Vector3, by: float) -> Vector2:
	var l: PackedVector2Array = game.marks.line(Vector2(s.x, s.y), by * s.z)
	return l[-1]


func _process(_delta: float) -> void:
	RenderingServer.render_loop_enabled = t >= SETTLE - 2 or t < -66      # nothing is drawn in between, so it is quick
	if n >= spots.size():
		return
	if marks:
		var s := spots[n]
		game.marks.wipe()
		game.marks.runs(null, _by(s, 1.6), 9.0 * s.z, true, 0)
		game.marks.falls(null, _by(s, -2.2), 0.62, 1.0, 0)
		game.marks.falls(null, _by(s, -4.2), 0.62, 0.0, 0)
	if t < SETTLE:
		return
	t = -1
	var i := n
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%02d.png" % [out, i])
	n += 1
	if n >= spots.size():
		get_tree().quit()
