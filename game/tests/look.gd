extends Node
## Takes stills of a place without the game: godot --path game res://tests/look.tscn -- --place=station --out=folder --at=0,7.1 [--view=13]

func _ready() -> void:
	var opt := {"place": "station", "out": ".", "at": "0,7.1", "view": "13", "hour": "1"}
	for a in OS.get_cmdline_user_args():
		opt[a.trim_prefix("--").get_slice("=", 0)] = a.get_slice("=", 1)
	var place := Place.new()
	add_child(place)
	place.open("res://art/%s/" % opt.place)
	place.jump_to(int(opt.hour) - 1)
	var blank := ImageTexture.create_from_image(Image.create(4, 4, false, Image.FORMAT_RGBA8))
	place.sheet.set_shader_parameter("stage", blank)
	place.wet.set_shader_parameter("stage", blank)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var h := float(opt.view)
	var size := get_viewport().get_texture().get_size()
	var view := Vector2(h * size.x / size.y, h)
	var n := 0
	for spot: String in (opt.at as String).split(";"):
		place.look(Vector2(float(spot.get_slice(",", 0)), float(spot.get_slice(",", 1))), view, 1.3)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s_%d.png" % [opt.out, opt.place, n])
		n += 1
	get_tree().quit()
