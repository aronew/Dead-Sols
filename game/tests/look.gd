extends Node
## Takes stills of rooms without the game:
##   godot --path game res://tests/look.tscn -- --rooms=station --out=folder "--at=0,7.1;18,7.1" [--view=13] [--hour=15.5] [--weather=1]
## at: the top left corners of the pictures, in cells of the first room.

func _ready() -> void:
	var opt := {"rooms": "station", "out": ".", "at": "0,7.1", "view": "13", "hour": "15.5", "weather": "1", "area": ""}
	for a in OS.get_cmdline_user_args():
		opt[a.trim_prefix("--").get_slice("=", 0)] = a.get_slice("=", 1)
	var scenery := Scenery.new()
	add_child(scenery)
	scenery.level = Level.new()
	var run := Run.new()
	run.fixed = (opt.rooms as String).split(",")
	run.asked = opt.area
	Place.area = run.area()
	scenery.day = Hours.new()
	scenery.day.told = Vector2(float(opt.hour), float(opt.weather))
	scenery.day.open(Place.area)
	scenery.day.show()
	for n: String in (opt.rooms as String).split(","):
		var r := Room.new(Run.full(n))
		scenery.prepare(r.data.place)
		scenery.level.add(r)
	scenery.prepare_common()
	scenery.show_film(ImageTexture.create_from_image(Image.create(4, 4, false, Image.FORMAT_RGBA8)))
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var h := float(opt.view)
	var size := get_viewport().get_texture().get_size()
	var view := Vector2(h * size.x / size.y, h)
	var n := 0
	for spot: String in (opt.at as String).split(";"):
		scenery.look(Vector2(float(spot.get_slice(",", 0)), float(spot.get_slice(",", 1))), view, 1.3)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s_%d.png" % [opt.out, opt.rooms.get_slice(",", 0), n])
		n += 1
	get_tree().quit()
