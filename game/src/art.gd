extends Node
## Sprite atlases made by art/ink/pack.py. Distances in the game are in cells; one cell is 72 pixels at 1080p.

const CELL := 72.0
const WHO := ["hero", "tech", "drone", "riot", "wire", "press", "archer"]
const INK := Color("12201d")
const CREAM := Color("f6ecd6")
const RED := Color("b9433a")
const TEAL := Color("9fd0c4")
const HOT := Color("f5a63a")

class Frame:
	var tex: Texture2D
	var src: Rect2
	var dst: Rect2          ## where to draw, in pixels from the feet
	var ticks: int
	var at := {}            ## named points (hand, tip, neck ...) in cells from the feet

class Clip:
	var name: String
	var loop: bool
	var frames: Array[Frame] = []
	var total := 0

## The way a blade travels through a clip, read from its drawings: where the hand is and where the tip is, at any moment between them.
class Blade:
	var at := PackedFloat32Array()          ## the tick each drawing starts on
	var hand := PackedVector2Array()
	var turn := PackedFloat32Array()        ## its angle, wound on without jumps
	var long := PackedFloat32Array()
	var ring := false                       ## a flat circle round the body; its far half passes behind
	var before := 0                         ## drawings taken over from the clip before

	func _init(clip: Clip, windup: Clip = null) -> void:
		var t := 0
		var last := 0.0
		var frames := clip.frames.duplicate()
		if windup:                              # the arc begins where the raised blade was held
			frames.push_front(windup.frames[windup.frames.size() - 1])
			before = 1
			t = -3
		for f: Frame in frames:
			var h: Vector2 = f.at.get("hand", Vector2(0, -1))
			var v: Vector2 = (f.at.get("tip", h + Vector2(1, 0)) as Vector2) - h
			var a := v.angle()
			if at.size() > 0:
				a = last + wrapf(a - last, -PI, PI)
			last = a
			at.append(t)
			hand.append(h)
			turn.append(a)
			long.append(v.length())
			t = 0 if t < 0 else t + f.ticks

	## The hand, the tip, and in the third one how far in front of the body the blade is (only for a ring).
	func sample(time: float) -> PackedVector2Array:
		var n := at.size()
		var i := 0
		while i < n - 2 and time >= at[i + 1]:
			i += 1
		var u := clampf((time - at[i]) / maxf(at[i + 1] - at[i], 1.0), 0.0, 1.0) if n > 1 else 0.0
		var k := mini(i + 1, n - 1)
		var a := lerpf(turn[i], turn[k], u)
		if ring:
			var d := Vector2(cos(a), sin(a) * 0.21)
			return PackedVector2Array([hand[i] + d * 0.30, hand[i] + d * long[i], Vector2(sin(a), 0)])
		var h0 := hand[maxi(i - 1, 0)]
		var h3 := hand[mini(k + 1, n - 1)]
		var h := hand[i].cubic_interpolate(hand[k], h0, h3, u)
		return PackedVector2Array([h, h + Vector2.from_angle(a) * lerpf(long[i], long[k], u), Vector2.ZERO])

var sets := {}
var blades := {}
var title_font: FontFile
var ui_font: FontFile
var ui_bold: FontFile


func _enter_tree() -> void:
	for who: String in WHO:
		if ResourceLoader.exists("res://art/%s/%s.json" % [who, who]):
			sets[who] = _read_set(who)
	title_font = font("res://fonts/SairaCondensed-800.woff")
	ui_font = font("res://fonts/SairaCondensed-500.woff")
	ui_bold = font("res://fonts/SairaCondensed-600.woff")


func blade(who: String, clip: String) -> Blade:
	var key := who + "/" + clip
	if not blades.has(key):
		var up: String = {"strike": "windup", "slam": "windup"}.get(clip, "")
		var b := Blade.new(sets[who][clip], sets[who].get(up))
		if key == "hero/atk3":                      # one and a half turns, flat, at the height of the ribs
			b.ring = true
			b.at = PackedFloat32Array([0, 2, 4, 6, 8, 10, 12, 14, 16, 34])
			var turns := [170, 180, 25, -20, -180, -205, -290, -355, -520, -530]
			b.hand.clear()
			b.turn.clear()
			b.long.clear()
			for i in turns.size():
				b.hand.append(Vector2(0.05, -1.32))
				b.turn.append(deg_to_rad(turns[i]))
				b.long.append(1.72)
		blades[key] = b
	return blades[key]


## Pictures, fonts and sounds normally come through Godot's importer. The web page ships the plain files instead,
## so these four read the file itself when there is no imported copy.
static func picture(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return load(path)
	var im := Image.load_from_file(path)
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


static func font(path: String) -> FontFile:
	if ResourceLoader.exists(path):
		return load(path)
	var f := FontFile.new()
	f.data = FileAccess.get_file_as_bytes(path)
	f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_AUTO
	return f


static func sound(path: String) -> AudioStream:
	return load(path) if ResourceLoader.exists(path) else AudioStreamWAV.load_from_file(path)


static func song(path: String) -> AudioStreamOggVorbis:
	return load(path) if ResourceLoader.exists(path) else AudioStreamOggVorbis.load_from_file(path)


static func read_json(path: String) -> Variant:
	return (load(path) as JSON).data


func _read_set(who: String) -> Dictionary:
	var dir := "res://art/%s/" % who
	var j: Dictionary = read_json(dir + who + ".json")
	var pages: Array[Texture2D] = []
	for p: String in j.pages:
		pages.append(picture(dir + p))
	var k: float = CELL / float(j.px)
	var out := {}
	for n: String in j.clips:
		var c := Clip.new()
		c.name = n
		c.loop = j.clips[n].loop
		for f: Dictionary in j.clips[n].frames:
			var fr := Frame.new()
			fr.tex = pages[int(f.p)]
			fr.src = Rect2(f.r[0], f.r[1], f.r[2], f.r[3])
			fr.dst = Rect2(f.o[0] * k, f.o[1] * k, f.r[2] * k, f.r[3] * k)
			fr.ticks = int(f.d)
			for key: String in f:
				if f[key] is Array and key != "r" and key != "o":
					fr.at[key] = Vector2(f[key][0], f[key][1])
			c.frames.append(fr)
			c.total += fr.ticks
		out[n] = c
	return out
