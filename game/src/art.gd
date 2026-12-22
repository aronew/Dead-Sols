extends Node
## Sprite atlases made by art/ink/pack.py. Distances in the game are in cells; one cell is 72 pixels at 1080p.

const CELL := 72.0
const INK := Color("120f20")
const CREAM := Color("fff4d8")
const GOLD := Color("ffb52e")
const DANGER := Color("ff3b4e")
const PLUM := Color("6d3a5c")
const BONE := Color("efe3cb")
const MINT := Color("a9d6bf")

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

var sets := {}
var title_font: FontFile
var ui_font: FontFile
var ui_bold: FontFile


func _enter_tree() -> void:
	for who in ["hero", "zealot", "wisp"]:
		sets[who] = _read_set(who)
	title_font = load("res://fonts/MarcellusSC.woff")
	ui_font = load("res://fonts/JosefinSans.woff")
	ui_bold = load("res://fonts/JosefinSans-SemiBold.woff")


static func read_json(path: String) -> Variant:
	return (load(path) as JSON).data


func _read_set(who: String) -> Dictionary:
	var dir := "res://art/%s/" % who
	var j: Dictionary = read_json(dir + who + ".json")
	var pages: Array[Texture2D] = []
	for p: String in j.pages:
		pages.append(load(dir + p))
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
