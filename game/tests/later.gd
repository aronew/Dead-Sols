extends Node
## On the web page the areas behind the city arrive while she plays (Later). Here a folder of its own plays the page: does the picture stay dark until the area is there, does it go on
## by itself, and what comes if it cannot be had?
##   godot --headless --path game --fixed-fps 60 res://tests/later.tscn -- --route=station,oldtown,harbour --map=30,13 --seed=4 --only=none --ride=0

const AT := "user://later/"

var game: Node
var fails := 0


func truth(what: String, yes: bool) -> void:
	if not yes:
		fails += 1
	print("%s  %s" % ["ok  " if yes else "FAIL", what])


func _ready() -> void:
	_sweep()
	game = load("res://main.tscn").instantiate()
	add_child(game)
	await _ticks(10)
	truth("everything is here at first, and nothing is waited for", Later.here("oldtown") and Later.here("harbour") and not game._awaits())
	Later.at = AT
	Later.lacks = ["oldtown", "harbour"]
	await _waits_and_goes_on()
	await _cannot_be_had()
	await _begins_again()
	await _is_broken()
	_sweep()
	print("\n%s" % ("all good" if fails == 0 else "%d failed" % fails))
	get_tree().quit(1 if fails else 0)


func _ticks(n: int) -> void:
	for k in n:
		await get_tree().physics_frame


func _sweep() -> void:
	DirAccess.make_dir_recursive_absolute(AT)
	for f in DirAccess.get_files_at(AT):
		DirAccess.remove_absolute(AT + f)


func _says(area: String, what: String) -> void:
	FileAccess.open(AT + area, FileAccess.WRITE).store_string(what)


## She stands in the train, and it takes her away: until the picture is dark, and what comes next would be opened.
func _leaves() -> void:
	var last: Room = game.level.rooms[-1]
	for r: Room in game.level.rooms:
		last = r if r.data.has("train") else last
	game.hero.pos = Vector2(last.at.x + float(last.data.train[0]) + 3.0, last.at.y + last.left)
	game.hero.vel = Vector2.ZERO
	for k in 600:
		if game.goes_on and game.ending == 1:
			return
		await _ticks(1)
	truth("the train leaves", false)


func _arrives() -> int:
	for k in 300:
		if game.ending == 0:
			return k
		await _ticks(1)
	return -1


func _waits_and_goes_on() -> void:
	_says("oldtown", "37")
	await _leaves()
	await _ticks(120)
	truth("37 percent are there: it stays dark, and the line says so: \"%s\"" % game.hud.awaited, game.ending == 1 and game.hud.iris == 0.0 and Place.area == "station" and "OLD TOWN" in game.hud.awaited and "37 %" in game.hud.awaited and game.hud.awaits.x > 1.5)
	_says("oldtown", "80")
	await _ticks(2)
	truth("80: \"%s\"" % game.hud.awaited, "80 %" in game.hud.awaited and game.ending == 1)
	var packer := PCKPacker.new()
	FileAccess.open(AT + "note", FileAccess.WRITE).store_string("here")
	packer.pck_start(AT + "oldtown.pck")
	packer.add_file("res://later_note.txt", AT + "note")
	packer.flush()
	var ticks: int = await _arrives()
	truth("it has come: %d ticks later she is there" % ticks, ticks >= 0 and Place.area == "oldtown" and game.level.rooms[0].bare() in ["oldtown", "bathhouse"] and game.run.legs == 1)
	truth("  its pack is open", FileAccess.get_file_as_string("res://later_note.txt") == "here" and not "oldtown" in Later.lacks)
	await _ticks(40)
	truth("  the line is gone, and the picture opens", game.hud.awaits.y <= 0.0 and game.hud.iris > 0.0)
	truth("  everybody there is as strong as ever: step %d" % game.run.far(game.level.rooms[0]), game.run.far(game.level.rooms[0]) == 8)


func _cannot_be_had() -> void:
	_says("harbour", "stuck")
	await _leaves()
	var ticks: int = await _arrives()
	truth("the harbour cannot be had: %d ticks later she is in another district of the city" % ticks, ticks >= 0 and Place.area == "station" and game.run.layout.get("area", "station") == "station" and game.run.legs == 2)
	truth("  as strong as after the two: step %d" % game.run.far(game.level.rooms[0]), game.run.far(game.level.rooms[0]) == 10)
	await _leaves()
	await _arrives()
	truth("  it goes on, a city further: step %d" % game.run.far(game.level.rooms[0]), Place.area == "station" and game.run.legs == 3 and game.run.far(game.level.rooms[0]) == 18)


func _begins_again() -> void:
	Later.lacks = ["oldtown", "harbour"]
	DirAccess.remove_absolute(AT + "oldtown.pck")
	_says("oldtown", "0")
	await _leaves()
	await _ticks(30)
	truth("the way round once more, and Old Town is waited for", game.ending == 1 and Place.area == "station")
	Input.action_press("restart")
	await _ticks(2)
	Input.action_release("restart")
	var ticks: int = await _arrives()
	truth("begin again, in the dark: %d ticks later a new run has begun" % ticks, ticks >= 0 and game.run.legs == 0 and Place.area == "station" and game.run.instead.is_empty())
	DirAccess.remove_absolute(AT + "oldtown")
	await _leaves()
	await _arrives()
	truth("nobody brings anything: the city goes on", Place.area == "station" and game.run.legs == 1 and game.level.rooms.size() > 5)


func _is_broken() -> void:
	FileAccess.open(AT + "harbour.pck", FileAccess.WRITE).store_string("GDPC and nothing that can be read".rpad(200))
	_says("harbour", "100")
	await _leaves()
	var ticks: int = await _arrives()
	truth("all of the harbour has come and cannot be opened: %d ticks later the city goes on" % ticks, ticks >= 0 and Place.area == "station" and game.run.legs == 2)
