extends Node
## Sprite atlases made by art/ink/pack.py. Distances in the game are in cells; one cell is 72 pixels at 1080p.

const CELL := 72.0
const WHO := ["hero", "tech", "drone", "riot", "wire", "press", "archer"]        ## read at the start. Her other weapons come when they are needed (fetch)
const FOES := ["orb", "spare", "runner", "bailiff", "thug", "after", "cantor", "ronin", "duelist", "rack", "marshal", "clerk", "porter", "widow", "ferryman", "keeper"]      ## enemies of single districts: read when a room comes in which one of them waits (call). web/build.sh reads this line too
const WITH := {"rack": "rackhand", "keeper": "keeperlamp"}                ## a layer that belongs to an enemy and is read, and put away, with him. web/build.sh reads this line too
const INK := Color("12201d")
const CREAM := Color("f6ecd6")
const RED := Color("b9433a")
const TEAL := Color("9fd0c4")
const HOT := Color("f5a63a")

class Frame:
	var tex: Texture2D
	var late := ""          ## its page is only read when it is wanted (Art.brings): this one. Until then there is no tex
	var small := false      ## and at half its size, as the others of its set
	var src: Rect2
	var dst: Rect2          ## where to draw, in pixels from the feet
	var ticks: int
	var at := {}            ## named points (hand, tip, neck ...) in cells from the feet
	var joints := PackedVector2Array()      ## every joint, in the order of Art.joints
	var runs: Array[Array] = []             ## pictures that take turns lying on top of it, such as a running chain: [page, which part, where]

class Clip:
	var name: String
	var loop: bool
	var frames: Array[Frame] = []
	var total := 0

## Sheets that are being read while the game goes on. Another thread does it where there is one; in the browser they come in strips
## (web/build.sh), and every tick has just one small thing to do. The pages from "late" on are left out (art/ink/pack.py: LATE).
class Half:
	const STRIP := "%s.%d.webp"
	var dir: String
	var j: Dictionary
	var names: Array                        ## of the pages
	var small := false                      ## at half their size
	var pages: Array[Texture2D] = []
	var strips: Array[Image] = []
	var whole: Image = null
	var threads := false

	func _init(from: String, what: Dictionary) -> void:
		dir = from
		j = what
		names = Art.first_pages(j)
		small = Art.halves(j)
		threads = ResourceLoader.exists(dir + names[0])
		if threads:
			for p: String in names:
				ResourceLoader.load_threaded_request(dir + p)

	## Returns whether that was all.
	func more() -> bool:
		var p: String = dir + names[pages.size()]
		var strip := STRIP % [p.get_basename(), strips.size()]
		if threads:
			if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				return false
			pages.append(ResourceLoader.load_threaded_get(p))
			if small:
				pages[-1] = Art.at_half(pages[-1])
		elif whole and whole.has_mipmaps():
			pages.append(ImageTexture.create_from_image(whole))
			whole = null
		elif whole:
			whole.generate_mipmaps()
		elif FileAccess.file_exists(strip):
			strips.append(Image.load_from_file(strip))
			strips[-1].convert(Image.FORMAT_RGBA8)
			if small:
				strips[-1].shrink_x2()
		elif not strips.is_empty():
			whole = join(strips)
			strips.clear()
		else:
			pages.append(Art.at_half(Art.picture(p)) if small else Art.picture(p))
		return pages.size() == names.size()

	static func join(all: Array[Image]) -> Image:
		var high := 0
		for s in all:
			high += s.get_height()
		var out := Image.create_empty(all[0].get_width(), high, false, all[0].get_format())
		high = 0
		for s in all:
			out.blit_rect(s, Rect2i(Vector2i.ZERO, s.get_size()), Vector2i(0, high))
			high += s.get_height()
		return out

## One of the pieces an enemy falls into (art/ink/chunks.py). Lengths are in cells from its middle, angles as it is drawn on the sheet.
class Chunk:
	var name: String
	var tex: Texture2D
	var src: Rect2
	var dst: Rect2                          ## in pixels of the stage
	var hull := PackedVector2Array()        ## its outline, for bouncing
	var at := Vector2.ZERO                  ## its middle in the drawing it was taken from, seen from the feet
	var on := Vector2i(-1, -1)              ## the two joints that say where it is in any other drawing
	var way := 0.0                          ## the angle from the first to the second
	var from := Vector2.ZERO                ## the first joint
	var bleeds: Array = []                  ## where it is torn: [point, way out, width]
	var area := 0.1
	var metal := false
	var ball := 0.0                         ## a radius, if it rolls
	var hoop := false                       ## a ring: when it has rolled out it tips over, and rattles until it lies flat
	var rest := PackedVector2Array()        ## the ways it can lie: angle, height of its middle over the floor

## The way a blade travels through a clip, read from its drawings: where the hand is and where the tip is, at any moment between them.
const TILT := 0.23
const GRIP := {"tip2": "ring2"}         ## where another blade than the one in her near hand is held

class Blade:
	var at := PackedFloat32Array()          ## the tick each drawing starts on
	var hand := PackedVector2Array()
	var turn := PackedFloat32Array()        ## its angle, wound on without jumps
	var long := PackedFloat32Array()
	var ring := false                       ## a flat circle round the body; its far half passes behind
	var tips := PackedVector2Array()        ## for a ring that is drawn: where the tip is, seen from the front,
	var deep := PackedFloat32Array()        ## and how far in front of the body
	var before := 0                         ## drawings taken over from the clip before

	func _init(clip: Clip, windup: Clip = null, end := "tip") -> void:
		var t := 0
		var last := 0.0
		var frames := clip.frames.duplicate()
		if windup:                              # the arc begins where the raised blade was held
			frames.push_front(windup.frames[windup.frames.size() - 1])
			before = 1
			t = -3
		for f: Frame in frames:
			var h: Vector2 = f.at.get(GRIP.get(end, "hand"), Vector2(0, -1))
			var v: Vector2 = (f.at.get(end, h + Vector2(1, 0)) as Vector2) - h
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
			if not tips.is_empty():
				var e0 := maxi(i - 1, 0)
				var e3 := mini(k + 1, n - 1)
				return PackedVector2Array([hand[i].cubic_interpolate(hand[k], hand[e0], hand[e3], u), tips[i].cubic_interpolate(tips[k], tips[e0], tips[e3], u),
					Vector2(cubic_interpolate(deep[i], deep[k], deep[e0], deep[e3], u), 0)])
			var d := Vector2(cos(a), sin(a) * 0.21)
			return PackedVector2Array([hand[i] + d * 0.30, hand[i] + d * long[i], Vector2(sin(a), 0)])
		var h0 := hand[maxi(i - 1, 0)]
		var h3 := hand[mini(k + 1, n - 1)]
		var h := hand[i].cubic_interpolate(hand[k], h0, h3, u)
		return PackedVector2Array([h, h + Vector2.from_angle(a) * lerpf(long[i], long[k], u), Vector2.ZERO])

var sets := {}
var half := {}                              ## sets that are being read (Half)
var brought := {}                           ## the pages that had to be read later (brings)
var phone := false                          ## a small screen, and little memory for pictures (--touch): some sheets are read at half their size there
var called: Array[String] = []              ## enemies whose drawings are on their way
var joints := {}                            ## for every enemy: the names of its joints and their places in Frame.joints
var chunks := {}                            ## for every enemy: the pieces it falls into, the ones at the back first
var blades := {}
var title_font: FontFile
var ui_font: FontFile
var ui_bold: FontFile


func _enter_tree() -> void:
	for who: String in WHO:
		if ResourceLoader.exists("res://art/%s/%s.json" % [who, who]):
			sets[who] = _read_set(who)
		if ResourceLoader.exists("res://art/%s/%s_chunks.json" % [who, who]):
			chunks[who] = _read_chunks(who, picture("res://art/%s/%s_chunks.png" % [who, who]))
	title_font = font("res://fonts/SairaCondensed-800.woff")
	ui_font = font("res://fonts/SairaCondensed-500.woff")
	ui_bold = font("res://fonts/SairaCondensed-600.woff")


## flat: the blade goes round the body. end: the named point of the drawings that cuts, if it is not the tip.
func blade(who: String, clip: String, flat := false, end := "tip") -> Blade:
	var key := who + "/" + clip + ("" if end == "tip" else "/" + end)
	if not blades.has(key):
		if end != "tip" or flat:
			blades[key] = _path(sets[who][clip], flat, end)
			return blades[key]
		var up: String = {"strike": "windup", "slam": "windup", "slam_land": "slam_fall"}.get(clip, "")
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


func _path(clip: Clip, flat: bool, end: String) -> Blade:
	var b := Blade.new(clip, null, end)
	b.ring = flat
	if flat:                                    # looked at from a little above, so what passes in front runs lower than what passes behind
		for i in clip.frames.size():
			var at := clip.frames[i].at
			var tip: Vector2 = at[end]
			var deep := (at.get("deep" if end == "tip" else end + "_deep", Vector2.ZERO) as Vector2).x
			b.tips.append(tip + (Vector2(0, deep * TILT) if end == "tip" else Vector2.ZERO))        # one that flies on a cord is drawn on its tilted circle already
			b.deep.append(deep)
			b.hand[i] = Vector2(b.hand[i].x * 0.6, tip.y) if end == "tip" else Vector2(0, at.hips.y + 0.1)
	return b


## Pictures, fonts and sounds normally come through Godot's importer. The web page ships the plain files instead,
## so these four read the file itself when there is no imported copy.
static func picture(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return load(path)
	var im := Image.load_from_file(path if FileAccess.file_exists(path) else path.get_basename() + ".webp")       # the browser version carries the same pixels as WebP, half the size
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


## The pages of a set that are read with it. The others hold what nobody plays yet.
static func first_pages(j: Dictionary) -> Array:
	return (j.pages as Array).slice(0, int(j.get("late", j.pages.size())))


## Are the sheets of this set read at half their size?
func halves(j: Dictionary) -> bool:
	return phone and j.get("small", false)


static func at_half(t: Texture2D) -> Texture2D:
	var im := t.get_image()
	im.clear_mipmaps()
	im.shrink_x2()
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


## A drawing is to be seen whose page has not been read yet. That is done at once, so it is only good for looking at what the game does not play.
func brings(f: Frame) -> void:
	if not brought.has(f.late):
		var h := Half.new(f.late.get_base_dir() + "/", {"pages": [f.late.get_file()], "small": f.small})
		while not h.more():
			pass
		brought[f.late] = h.pages[0]
	f.tex = brought[f.late]


## The drawings of one of her weapons, or of an enemy, bit by bit, so that nothing stands still meanwhile. Returns whether they are all there.
func fetch(who: String) -> bool:
	if WITH.has(who) and not fetch(WITH[who]):
		return false
	if sets.has(who):
		return true
	var dir := "res://art/%s/" % who
	var falls := ResourceLoader.exists(dir + who + "_chunks.json")      # the pieces an enemy falls into are one page more
	if not half.has(who):
		var j: Dictionary = (read_json(dir + who + ".json") as Dictionary).duplicate()
		if falls:
			j.pages = j.pages + [who + "_chunks.png"]
		half[who] = Half.new(dir, j)
		return false
	if not (half[who] as Half).more():
		return false
	var h: Half = half[who]
	half.erase(who)
	sets[who] = _read_set(who, h.j, h.pages)
	if falls:
		chunks[who] = _read_chunks(who, h.pages[-1])
	if who.begins_with("hero_"):
		for n: String in sets["hero"]:                      # what has not been drawn with it yet, she does with the katana
			if not sets[who].has(n):
				sets[who][n] = sets["hero"][n]
	return true


# ------------------------------------------------------------------ enemies of single districts
## These kinds are coming: their drawings are read, bit by bit (more), or at_once. Those of all others may go if only is set.
func call_for(kinds: Array, at_once := false, only := false) -> void:
	if only:
		for who: String in FOES:
			if not who in kinds:
				called.erase(who)
				half.erase(who)
				chunks.erase(who)
				drop(who)
	for who: String in kinds:
		if who in FOES and not who in called and not here(who):
			called.append(who)
	while at_once and not more():
		pass


## A little more of what has been called for, once a tick. Returns whether everything is there.
func more() -> bool:
	if not called.is_empty() and fetch(called[0]):
		called.pop_front()
	return called.is_empty()


## Can somebody of this kind come? One without a pack has no drawings yet: he comes as a plain box (stand_in).
func here(who: String) -> bool:
	return sets.has(who) or not ResourceLoader.exists("res://art/%s/%s.json" % [who, who])


## A plain box as large as the body, for whoever has no drawings yet. Every clip is that box (InkSprite.play).
func stand_in(half_wide: float, tall: float) -> Dictionary:
	var im := Image.create_empty(maxi(int(half_wide * 2.0 * CELL), 8), maxi(int(tall * CELL), 8), false, Image.FORMAT_RGBA8)
	im.fill(INK)
	im.fill_rect(Rect2i(3, 3, im.get_width() - 6, im.get_height() - 6), CREAM)
	im.fill_rect(Rect2i(im.get_width() - 14, 10, 8, 8), RED)                       # this way it looks
	var f := Frame.new()
	f.tex = ImageTexture.create_from_image(im)
	f.src = Rect2(Vector2.ZERO, im.get_size())
	f.dst = Rect2(Vector2(-im.get_width() * 0.5, -im.get_height()), im.get_size())
	f.ticks = 20
	var c := Clip.new()
	c.name = "idle"
	c.loop = true
	c.frames.append(f)
	c.total = 20
	return {"idle": c}


## A clip nobody has drawn yet: the figure stands as in the first one, so many ticks, and then it is over.
func same(as_: Clip, n: String) -> Clip:
	var c := Clip.new()
	c.name = n
	c.loop = n in ["walk", "scuttle", "roll", "move", "back"]
	c.frames = [as_.frames[0]]
	c.total = as_.frames[0].ticks
	return c


## Nobody waits for it any more.
func leave(who: String) -> void:
	if half.has(who) and not (half[who] as Half).threads:
		half.erase(who)


func drop(who: String) -> void:
	if WITH.has(who):
		drop(WITH[who])
	sets.erase(who)
	for p: String in brought.keys():
		if p.begins_with("res://art/%s/" % who):
			brought.erase(p)
	Edge.busy.erase(who)                                    # it may have been about to learn how the weapon lies in them
	for key: String in blades.keys():
		if key.begins_with(who + "/"):
			blades.erase(key)


func _read_set(who: String, j: Dictionary = {}, pages: Array[Texture2D] = []) -> Dictionary:
	var dir := "res://art/%s/" % who
	if j.is_empty():
		j = read_json(dir + who + ".json")
		for p: String in first_pages(j):
			pages.append(picture(dir + p))
	var half_ := 0.5 if halves(j) else 1.0
	var k: float = CELL / float(j.px)
	var out := {}
	joints[who] = {}
	for n: String in j.get("joints", []):
		joints[who][n] = joints[who].size()
	for n: String in j.clips:
		var c := Clip.new()
		c.name = n
		c.loop = j.clips[n].loop
		for f: Dictionary in j.clips[n].frames:
			var fr := Frame.new()
			if int(f.p) < pages.size():
				fr.tex = pages[int(f.p)]
			else:
				fr.late = dir + j.pages[int(f.p)]
				fr.small = j.get("small", false)
			fr.src = Rect2(f.r[0] * half_, f.r[1] * half_, f.r[2] * half_, f.r[3] * half_)
			fr.dst = Rect2(f.o[0] * k, f.o[1] * k, f.r[2] * k, f.r[3] * k)
			fr.ticks = int(f.d)
			for key: String in f:
				if f[key] is Array and not key in ["r", "o", "j", "t"]:
					fr.at[key] = Vector2(f[key][0], f[key][1])
			for q: Array in f.get("t", []):
				fr.runs.append([pages[int(q[0])], Rect2(q[1], q[2], q[3], q[4]), Rect2(q[5] * k, q[6] * k, q[3] * k, q[4] * k)])
			var js: Array = f.get("j", [])
			for i in js.size() / 2:
				fr.joints.append(Vector2(js[i * 2], js[i * 2 + 1]))
			c.frames.append(fr)
			c.total += fr.ticks
		out[n] = c
	return out


func _read_chunks(who: String, tex: Texture2D) -> Array[Chunk]:
	var j: Dictionary = read_json("res://art/%s/%s_chunks.json" % [who, who])
	var k: float = CELL / float(j.px)
	var out: Array[Chunk] = []
	for p: Dictionary in j.pieces:
		var c := Chunk.new()
		c.name = p.name
		c.tex = tex
		c.src = Rect2(p.r[0], p.r[1], p.r[2], p.r[3])
		c.dst = Rect2(p.off[0] * CELL, p.off[1] * CELL, p.r[2] * k, p.r[3] * k)
		for q: Array in p.hull:
			c.hull.append(Vector2(q[0], q[1]))
		c.at = Vector2(p.at[0], p.at[1])
		if p.has("on"):
			c.on = Vector2i(joints[who][p.on[0]], joints[who][p.on[1]])
			c.way = p.way
			c.from = Vector2(p.from[0], p.from[1])
		for q: Array in p.bleeds:
			c.bleeds.append([Vector2(q[0], q[1]), Vector2(q[2], q[3]), float(q[4])])
		c.area = p.area
		c.metal = p.stuff == "metal" or (p.stuff == "thing" and j.stuff == "metal")
		c.ball = p.get("round", 0.0)
		c.hoop = c.ball > 0.0 and c.name.begins_with("ring")
		for q: Array in p.rest:
			if q[1] < 1.6 * float(p.rest[0][1]) + 0.03:          # it does not stay standing on its edge
				c.rest.append(Vector2(q[0], q[1]))
		out.append(c)
	return out
