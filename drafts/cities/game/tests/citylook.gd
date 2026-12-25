extends Node
## Mine (cities): the sky and the far city alone, without any room.
##   --area=harbour "--hours=23,1;15,1" "--cams=11.5,3.4;60,20" --out=folder --view=13     cams: the middle of the picture, and how high the eye is over the city's zero

func _ready() -> void:
	var opt := {"out": ".", "cams": "11.5,3.4", "view": "13", "hours": "23,1", "area": "harbour"}
	for a in OS.get_cmdline_user_args():
		opt[a.trim_prefix("--").get_slice("=", 0)] = a.get_slice("=", 1)
	var scenery := Scenery.new()
	add_child(scenery)
	scenery.level = Level.new()
	Place.area = opt.area
	scenery.day = Hours.new()
	var r := Room.new(Run.full("station"))
	scenery.level.add(r)
	scenery.prepare(r.data.place)      # the city only stands behind a room that is there
	scenery.prepare_common()
	scenery.show_film(ImageTexture.create_from_image(Image.create(4, 4, false, Image.FORMAT_RGBA8)))
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var h := float(opt.view)
	var size := get_viewport().get_texture().get_size()
	var view := Vector2(h * size.x / size.y, h)
	var n := 0
	for hour: String in (opt.hours as String).split(";"):
		scenery.day.told = Vector2(float(hour.get_slice(",", 0)), float(hour.get_slice(",", 1)))
		scenery.day.open(opt.area)
		scenery.day.show()
		for cam: String in (opt.cams as String).split(";"):
			var at := Vector2(float(cam.get_slice(",", 0)) - view.x * 0.5, 17.0 - float(cam.get_slice(",", 1)) - view.y * 0.5)
			for k in 3:
				scenery.look(at, view, 1.3)
				for p: String in scenery.stock:
					if not p.begins_with("city") and p != "clouds":
						(scenery.stock[p] as Place).visible = false
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/c%02d.png" % [opt.out, n])
			n += 1
	get_tree().quit()
