extends Node
## What a run costs to open: time and buffers on the graphics card.
func _ready() -> void:
	var plan: Dictionary = {}
	var run := Run.new()
	var who := "today"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--plan="):
			run.layout = Art.read_json(a.get_slice("=", 1))
			who = "district"
	Place.area = "station"
	var s := Scenery.new()
	add_child(s)
	s.level = Level.new()
	s.day = Hours.new()
	s.day.open("station")
	var b0 := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)
	var t := Time.get_ticks_msec()
	var names := run.places()
	for n in names:
		s.prepare(n)
	var t1 := Time.get_ticks_msec()
	s.prepare_common()
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	print("%s: %d pictures of places opened in %d ms, %.0f MB of buffers; the walls, the far city and the clouds %d ms" % [who, names.size(), t1 - t,
		(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) - b0) / 1048576.0, Time.get_ticks_msec() - t1])
	get_tree().quit()
