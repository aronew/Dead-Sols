extends Node
## Kuri and what the game asks of his drawings: that every move lasts as long as the game counts on, that his strikes land when they should, that what he holds
## lies in his hands and what he strikes on his anvil, and that nothing in him jumps while a drawing is held.
##   godot --headless --path game res://tests/kuri.tscn

const TICKS := {"idle": 187, "tap": 113, "greet": 77, "take": 62, "holds": 160, "listen": 99, "strike": 44, "give": 51, "sorry": 79}
const LOOPS := ["idle", "holds"]
const EVENTS := {"strike": {"hit": [14, 30]}, "tap": {"tap": [16, 27]}, "listen": {"tap": [27, 27]}, "take": {"carry": [16, 62]}, "give": {"off": [1, 1]}}
const FACE := 0.86                          ## the middle of a sword that lies on the anvil, over the floor, in cells
const LAST := 0.58                          ## no point goes further than this from one drawing to the next, except where he swings the hammer

var bad := 0


func _ready() -> void:
	while not Art.fetch("kuri"):
		pass
	var s := InkSprite.new()
	s.setup("kuri")
	add_child(s)
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/kuri/kuri.json")).clips
	for n: String in TICKS:
		if not s.clips.has(n):
			_says(false, "he cannot do: " + n)
			continue
		s.play(n, true)
		_says(s.clip.total == TICKS[n], "%s lasts %d ticks, not %d" % [n, s.clip.total, TICKS[n]])
		_says(s.clip.loop == LOOPS.has(n), "%s goes round, or does not" % n)
		for e: String in EVENTS.get(n, {}):
			_says(told[n].events.get(e, []).map(func(v: float) -> int: return int(v)) == EVENTS[n][e], "%s: %s at %s" % [n, e, told[n].events.get(e, [])])
		var was := {}
		for t: int in TICKS[n]:
			s.seek(t)
			var at: Dictionary = s.frame().at
			for p in ["lay", "lay1", "hammer", "face", "palmN", "palmF", "head", "mouth"]:
				_says(at.has(p), "%s at %d has no point: %s" % [n, t, p])
			if bad:
				break
			# in both hands: between them, and just over them
			if n == "holds" or n == "take" and t >= 16:
				var lay: Vector2 = at.lay
				var a: Vector2 = at.palmN
				var b: Vector2 = at.palmF
				_says(lay.x > a.x and lay.x < b.x and lay.y < maxf(a.y, b.y) and lay.y > minf(a.y, b.y) - 0.12, "%s at %d: it does not lie in his hands (%s, %s, %s)" % [n, t, lay, a, b])
			# on the anvil: there it lies still
			if n in ["listen", "strike"]:
				_says(is_equal_approx(at.lay.x, 1.7) and is_equal_approx(at.lay1.y, at.lay.y), "%s at %d: it does not lie still on the anvil" % [n, t])
			if n == "strike" and t in [14, 30]:
				_says(absf(at.face.y + FACE) < 0.04, "his hammer hits %.2f over the floor, at %d" % [-at.face.y, t])
			if n in ["listen", "tap"] and t == 27:
				_says(absf(at.face.y + FACE) < 0.04, "his hammer taps %.2f over the floor" % -at.face.y)
			if was and n != "strike":
				_says((at.head as Vector2).distance_to(was.head) < LAST, "%s at %d: his head jumps %.2f" % [n, t, (at.head as Vector2).distance_to(was.head)])
			was = at
	print("KURI: %s" % ("all good" if bad == 0 else "%d FAIL" % bad))
	get_tree().quit(mini(bad, 1))


func _says(good: bool, what: String) -> void:
	if not good:
		bad += 1
		print("FAIL ", what)
