class_name Purse
extends RefCounted
## The gold she carries: how much it is, how the number beside her two cards counts, and how a price is written.
## It says nothing while nothing happens. Every piece that reaches her makes it jump a little, what she pays runs off it, and if she has too little it shakes its head.

const MARK := 40.0                    ## how large its sign is beside the number,
const FAST := 0.11                    ## and how much of the way the number goes in every tick
const STAYS := 80                     ## so many ticks after the last piece the sum of all that came in a row still stands beside it

var has := 0
var shown := 0.0                      ## the number as it stands there
var pop := 0.0                        ## 1 when a piece has just come, then it dies away
var nod := 0.0                        ## the same when she has too little
var row := 0                          ## what has come in a row,
var left := 0                         ## and for how many ticks that is still said
var up := 0.0                         ## how far the number is there at all: not before the first gold of a run, or the first price
var picture := Art.picture("res://art/gold/mark.png")
var under := false                    ## another number stands beside this one: then the sum of a row stands under it
var place := Vector2.ZERO             ## the middle of its sign, in the picture


## With so much she begins: with nothing.
func empty(first := 0) -> void:
	has = first
	shown = first
	up = 1.0 if first else 0.0
	pop = 0.0
	nod = 0.0
	row = 0
	left = 0


func gets(n: int) -> void:
	has += n
	row = row + n if left > 0 else n
	left = STAYS
	pop = 1.0


## Returns whether she had enough. If not, nothing is taken.
func pays(n: int) -> bool:
	if n > has:
		nod = 1.0
		return false
	has -= n
	left = 0
	return true


## In every tick. asked: she stands before something that has a price. quick: the number counts so many times as fast.
func tick(asked := false, quick := 1.0) -> void:
	var d := has - shown
	shown = float(has) if absf(d) < 1.0 else shown + d * FAST * quick + signf(d) * minf(0.6, absf(d))
	pop = maxf(pop - 0.09, 0.0)
	nod = maxf(nod - 0.034, 0.0)
	left = maxi(left - 1, 0)
	up = move_toward(up, 1.0 if has > 0 or shown > 0.0 or asked else 0.0, 0.08)


## The sign for gold. at: its middle.
func sign_at(on: CanvasItem, at: Vector2, size: float, e := 1.0, turn := 0.0) -> void:
	on.draw_set_transform(at, turn, Vector2.ONE)
	on.draw_texture_rect(picture, Rect2(-size * 0.5, -size * 0.5, size, size), false, Color(1, 1, 1, e))
	on.draw_set_transform(Vector2.ZERO)


## The number, beside her cards and as high as they are. at: the left end of it, in the middle of its height.
func draw(on: Hud, at: Vector2) -> void:
	if up <= 0.0:
		return
	var k := 1.2 if Pad.holding == "touch" else 1.0           # a phone is small, and there is no key under the cards there
	at.x += sin(nod * TAU * 1.5) * 13.0 * nod
	place = at + Vector2(MARK * 0.5 * k, 0)
	var jump := sin(pop * PI)
	var t := str(roundi(shown))
	var size := roundi(46 * k)
	on.plate(Rect2(at.x - 12.0 * k, at.y - 29.0 * k, (MARK + 12.0) * k + 11.0 + on._wide(Art.title_font, "0".repeat(t.length()), size) + 14.0 * k, 58.0 * k), 0.72 * up)      # or it is lost before a bright sign
	sign_at(on, at + Vector2(MARK * 0.5 * k, -3.0 * jump), MARK * k * (1.0 + 0.16 * jump), up, -0.16 * jump)
	on._text(Art.title_font, at + Vector2(MARK * k + 11.0, 17.0 * k), t, size, Color(Art.CREAM, up), false, 13)      # so much ink around it that it stands before a bright wall too
	if left > 0 and row > 0 and has > row:                    # with the first ones the number itself says it
		var e := up * minf(left / 14.0, 1.0)
		on._text(Art.ui_bold, at + (Vector2(MARK * k + 8.0, 57.0 * k) if under else Vector2(MARK * k + 26.0 + on._wide(Art.title_font, t, size), 15.0 * k)), "+%d" % row, roundi(30 * k), Color(Art.CREAM, e), false, 11)


## How wide it is there, with its dark ground and the room behind it. It makes room as it comes.
func wide(on: Hud) -> float:
	var k := 1.2 if Pad.holding == "touch" else 1.0
	return ((MARK + 26.0) * k + 11.0 + on._wide(Art.title_font, "0".repeat(str(roundi(shown)).length()), roundi(46 * k)) + 12.0) * up


## A price as it is written over a case: the sign and the number. Returns how wide it is. e: how far it is there, 0 to 1. col: on a bright card it is written in ink.
func price(on: Hud, at: Vector2, n: int, size: int, e: float, enough := true, col := Art.CREAM) -> float:
	var m := size * 1.12
	sign_at(on, at + Vector2(m * 0.5, -size * 0.36), m, e * (1.0 if enough else 0.55))
	on._text(Art.title_font, at + Vector2(m + size * 0.20, 0), str(n), size, Color(col if enough else SHORT, e * col.a), false, 0)
	return price_wide(on, n, size)


const SHORT := Color("a9aea4")        ## the words for what she cannot pay

func price_wide(on: Hud, n: int, size: int) -> float:
	return size * 1.32 + on._wide(Art.title_font, str(n), size)
