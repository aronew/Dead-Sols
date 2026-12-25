extends Node
## Only for trying light in the air: pictures of one spot in many states. --spots=x,row,dir;…  --states=plain,stark1,stark2,hush,+2.5 (so many seconds later)
var game: Node
var out := "."
var spots: Array[Vector3] = []
var states: Array = ["plain"]
var state := "plain"
var orders := false


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.get_slice("=", 1)
		if a.begins_with("--states="): states = Array(a.get_slice("=", 1).split(","))
		if a == "--orders": orders = true
		if a.begins_with("--spots="):
			for q in a.get_slice("=", 1).split(";"):
				spots.append(Vector3(float(q.get_slice(",", 0)), float(q.get_slice(",", 1)), float(q.get_slice(",", 2))))
	game = load("res://main.tscn").instantiate()
	add_child(game)
	game.smooth.done = true
	RenderingServer.frame_pre_draw.connect(_before)
	_go()


func _before() -> void:
	game.scenery.stark(1 if state == "stark1" else 2 if state == "stark2" else 0)
	game.scenery.hush(1.0 if state == "hush" else 0.0)


func _go() -> void:
	for i in 6: await get_tree().process_frame
	RenderingServer.render_loop_enabled = false
	for i in 64: await get_tree().physics_frame
	var n := 0
	for s in spots:
		var h: Hero = game.hero
		h.pos = Vector2(s.x, s.y); h.last = h.pos; h.vel = Vector2.ZERO; h.dir = s.z
		game.ground_y = s.y; game.falling = 0.0; game.slope = 0.0
		for i in 40:
			await get_tree().physics_frame
			game.lead = s.z * 1.9; game.climb = 0.0
			game.cam = game._cam_goal(); game.cam_last = game.cam
		for what: String in states:
			state = what
			RenderingServer.render_loop_enabled = true
			if what.begins_with("+"):
				RenderingServer.render_loop_enabled = false
				for i in int(float(what) * 60.0): await get_tree().process_frame
				RenderingServer.render_loop_enabled = true
			for i in 3: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%02d.png" % [out, n])
			n += 1
		RenderingServer.render_loop_enabled = false
		if orders: _orders()
		if "--time" in OS.get_cmdline_user_args(): await _times()
	get_tree().quit()


## How long a picture takes with the light in the air and without it.
func _times() -> void:
	RenderingServer.render_loop_enabled = true
	for round_ in 3:
		for show in [true, false]:
			for p: Place in game.scenery.stock.values():
				if p.figures.is_empty(): continue
				for f in p.figures: f.layers = (Place.SEEN | Place.DEEP) if show else 0
				p.wet.set_shader_parameter("lights", p.mirrored.size() if show else 0)
			for i in 3: await get_tree().process_frame
			var t := Time.get_ticks_usec()
			for i in 12: await get_tree().process_frame
			print("TIME ", "with" if show else "without", " ", (Time.get_ticks_usec() - t) / 12000, " ms")


func _orders() -> void:
	for name_: String in game.scenery.stock:
		var p: Place = game.scenery.stock[name_]
		if not p.visible: continue
		var got := {}
		for m: ShaderMaterial in p.looks:
			var k := "%s %d" % [m.shader.resource_path.get_file(), m.render_priority]
			got[k] = got.get(k, 0) + 1
		print("ORDER ", name_, " ", got)
		for f in p.figures:
			if f.says.has("bends"): print("BEND ", "light" if f.says.light else "paint", " high ", f.says.high, " ", f.looks[0].get_shader_parameter("bend_by"), " at ", f.looks[0].get_shader_parameter("bend_at"))
