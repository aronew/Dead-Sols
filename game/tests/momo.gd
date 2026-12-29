extends Node
## Shows everything Momo can do, in her engine room: she waits, knocks on the engine, greets, holds out her hand, takes something, throws it into
## the fire. What she takes is a plain disc here; it lies behind her picture, at the point `hand`, so the fingers close in front of it.
##   godot --path game --resolution 1920x1080 --fixed-fps 60 res://tests/momo.tscn -- --rooms=train --at=69.4,13 --only=none --still --hour=20 --weather=1 --bare --moves=greet,offer,take,feed

const MOUTH := Vector2(70.45, 1.36)          # and one cell deep
var main: Node
var disc := Node2D.new()
var flies := -1


func _ready() -> void:
	process_physics_priority = 100             # after her picture has moved on, or the disc is a tick late
	main = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(main)
	await get_tree().process_frame
	if not main.people.drawn.has("momo"):
		print("MOMO: she is only on the train. Start it with --rooms=train --at=69.4,13 --only=none")
		get_tree().quit(1)
		return
	var moves := ["idle", "knock", "idle", "greet", "offer", "take", "feed", "idle"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--moves="):
			moves = Array(a.trim_prefix("--moves=").split(","))
	disc.draw.connect(func() -> void:
		disc.draw_circle(Vector2.ZERO, 0.085 * Art.CELL, Color("12201d"), true, -1.0, true)
		disc.draw_circle(Vector2.ZERO, 0.066 * Art.CELL, Color("9fd0c4"), true, -1.0, true))
	disc.z_index = 0
	main.people.add_child(disc)
	main.people.move_child(disc, 0)
	main.people.led = true                     # and she does nothing by herself
	if not moves.is_empty():
		main.people.play("momo", moves)


func _physics_process(_dt: float) -> void:
	if not main or not main.people.drawn.has("momo"):
		return
	var s: InkSprite = main.people.drawn["momo"]
	var hand := s.position + s.anchor("hand") * Art.CELL
	var goal := Vector2(MOUTH.x, 13.0 - MOUTH.y) * Art.CELL
	disc.visible = s.clip.name in ["take", "feed"]
	if s.clip.name == "feed" and s.time >= 40:
		var u := clampf((s.time - 40) / 16.0, 0.0, 1.0)
		if flies < 0:
			disc.set_meta("from", hand)
		flies = s.time
		disc.position = (disc.get_meta("from") as Vector2).lerp(goal, u) + Vector2(0, -0.55 * Art.CELL * sin(PI * u))
		disc.scale = Vector2.ONE * lerpf(1.0, 0.8, u)
		disc.visible = u < 1.0
	else:
		flies = -1
		disc.position = hand
		disc.scale = Vector2.ONE
