class_name Arm
extends RefCounted
## What she carries: the drawings that go with it, every swing it has, and what only it can do. What is written here is the katana,
## the plain case. Every other weapon has a file of its own next to this one and changes what is different.
##
## A swing. hit: the tick the blade lands. next: the earliest tick for the next swing. free: the earliest tick she can walk away.
## reach: where it hits, for a hero who faces right. cut: the way the blade travels when it lands, in degrees.
## arc: the ticks its trail covers, how far past the tip, how thick, how long it stays. flat: the trail goes round the body.
## also: further blows of the same swing, each with its own hit, reach and power. does: what happens at which tick (_do).
## Optional: big (heavy: it lifts the light ones off their feet), from_run (the tick a run goes straight into), glide (her own way:
## from tick, to tick, first and last speed), weight (how much of gravity counts in the air), through (from tick, to tick: nobody
## stands in her way), low (from tick, to tick, how tall she is meanwhile: what flies higher misses her), teeth (a saw: how long the
## fins on the outside of its trail are, in cells), last (up to this tick it does something that is no blow: a saw that bites, a sword that
## clicks. Nothing may hurry her out of it sooner), again (what comes before its blow is half of the move: broken off by a roll and taken up
## again it begins at this tick, and not just before the blow that is next).

const SWORDS := ["katana", "giant", "twin", "long", "whip", "motor"]
const GUNS := ["laser", "smg", "double"]
const HARDER := [1.0, 1.2, 1.4]       ## so many times as hard hits a weapon that has been worked on: plain, with +, with ++
static var one_each := {}

var name := "katana"
var title := "KATANA"
var tells := "quick and straight, four cuts"      ## what is special about it, in a few words
var art := "hero"                 ## the set of drawings
var is_gun := false
var plus := 0                     ## how far the smith has worked on this one: 1 for +, 2 for ++ (Forge). How it looks then: Edge
var on_the_move := false          ## a gun that fires whatever else she does: its trigger is no move of its own
var stands_for := {}              ## drawings of its own that it sometimes shows for a move everybody has: their name -> the name of that move
var run := 1.0                    ## how fast she runs with it
var firm := false                 ## a swing that has begun cannot be knocked out of her
var sweeps_by := true             ## it changes sides when she goes down on her knees, and the eye wants to see how (Hero.swings_by)
var sure := false                 ## goes through every guard
var flick := true                 ## one hand is enough to shake the rain off it
var rise := 16                    ## after a cut straight through she comes up as she does out of the rush, from this tick on. -1: that move has its own end
var hero: Hero
var game: Node

var chain := ["atk1", "atk2", "atk3", "atk4"]
var air := ["air1", "air2"]
var chaser := "atk4"             ## the big one of its round, which can come without the small ones before it (drinks/chaser.gd)
var chaser_high := ""            ## and the one in the air. "": it has none there
var swings := {
	"atk1": {hit = 6, next = 11, free = 16, power = 25.0, reach = Rect2(-0.3, -2.7, 3.0, 2.8), lunge = 0.20, stop = 3, kick = 0.10, cut = 48.0, arc = [2.0, 14.0, 1.30, 0.80, 5.0],
		does = [[6, "sound", "swing1", -6.0]]},
	"atk2": {hit = 6, next = 11, free = 16, power = 28.0, reach = Rect2(-0.3, -2.9, 3.0, 3.0), lunge = 0.20, stop = 3, kick = 0.12, cut = -42.0, arc = [2.0, 14.0, 1.30, 0.80, 5.0],
		does = [[6, "sound", "swing2", -6.0]]},
	"atk3": {hit = 7, next = 15, free = 19, power = 32.0, reach = Rect2(-2.3, -2.4, 5.2, 2.3), lunge = 0.24, stop = 4, kick = 0.14, cut = 6.0, arc = [2.0, 18.0, 1.36, 0.50, 7.0],
		does = [[7, "dust", 0.0, 0.0, 0.7], [7, "sound", "swing2", -5.0, 0.86]]},
	"atk4": {hit = 14, next = 30, free = 27, power = 50.0, reach = Rect2(-0.6, -3.2, 3.8, 3.3), lunge = 0.46, stop = 8, kick = 0.26, cut = 74.0, arc = [9.0, 18.0, 1.46, 1.02, 7.0], big = true,
		does = [[14, "dust", 1.9, 1.0, 1.1], [14, "shake", 0.03, 0.09], [14, "sound", "swing3", -4.0]]},
	"rush": {hit = 4, next = 13, free = 16, through = [0, 12], power = 36.0, reach = Rect2(-1.4, -2.3, 4.4, 2.3), lunge = 0.0, stop = 5, kick = 0.16, cut = -10.0, arc = [0.0, 11.0, 1.36, 0.80, 5.0], glide = [0, 9, 0.30, 0.13],
		does = [[4, "wind", 7, 1.7, 3.0], [4, "dust", 0.0, -1.0, 0.9], [4, "sound", "swing3", -5.0, 1.25]]},
	"air1": {hit = 6, next = 12, free = 14, power = 26.0, reach = Rect2(-0.5, -2.8, 3.1, 3.2), lunge = 0.0, stop = 3, kick = 0.10, cut = 46.0, arc = [2.0, 14.0, 1.30, 0.80, 5.0],
		does = [[6, "sound", "swing1", -6.0, 1.08]]},
	"air2": {hit = 6, next = 16, free = 17, power = 32.0, reach = Rect2(-1.6, -2.9, 4.0, 3.6), lunge = 0.0, stop = 4, kick = 0.12, cut = 68.0, arc = [2.0, 18.0, 1.30, 0.70, 7.0],
		does = [[6, "sound", "swing2", -6.0, 0.95]]},
}
## Down and strike in the air. Two numbers: from low down, and from six cells or more. ahead: where the middle of it is.
## hit: the tick after landing on which the blade is in the ground, arc: its trail on the way there.
var slam := {power = [45.0, 90.0], wide = [1.8, 2.8], ahead = 0.0, crack = 0.5, shake = [0.18, 0.30], stop = [4, 8], jump = 7, next = 10, free = 13}


static func make(n: String) -> Arm:
	var a: Arm = Arm.new() if n == "katana" else (load("res://src/arms/%s.gd" % n) as GDScript).new()
	return a


## What it is called, with a + or two behind it when it has been worked on.
static func named(a: Arm, plus_: int) -> String:
	return a.title + (" " + "+".repeat(plus_) if plus_ else "")


## The same to read from only: its name, what it is like, its drawings. There is one of each, so whatever lies about costs nothing.
static func known(n: String) -> Arm:
	if not one_each.has(n):
		one_each[n] = make(n)
	return one_each[n]


## How hard a blow of this strength really hits. Every way in which her weapons do damage asks here (Main._hit, pierce, shot, blast, saw, cut_later, the
## cuts of the long katana, the small ones of the twin blades), and nothing else does: what a blow gives back to her goes by its plain strength,
## or by the life it really took if that was less (Hero.won). by: null if it was no weapon.
static func harder(power: float, by: Arm) -> float:
	return power * HARDER[by.plus] if by else power


func given_to(h: Hero) -> void:
	hero = h
	game = h.game


## It goes to somebody else, or away: whatever the game drew for it goes too. Also when it never reached her, and then it has no hero.
func let_go() -> void:
	pass


## Which swing comes next.
func choose(out_of_dodge: bool) -> String:
	if hero.grounded:
		return "rush" if out_of_dodge else chain[hero.combo % chain.size()]
	return air[hero.air_swings % air.size()]


## Every blow of a swing, the first one with what the swing itself says.
func blows(s: Dictionary) -> Array:
	return [s] + s.get("also", [])


## Every tick of a swing.
func swinging(s: Dictionary) -> void:
	for e: Array in s.get("does", []):
		if e[0] == hero.st:
			_do(e)


## Every tick she has it in her hands, whatever else she does.
func carried() -> void:
	pass


## Every tick the other one is in her hands, and this one hangs on her back.
func stowed() -> void:
	pass


## Which of her two weapons hangs on her back right now.
func on_her_back() -> Arm:
	return hero.gun if self == hero.sword else hero.sword


## A gun: how much is left in it, from 0 to 1 for every load it holds. The card in the corner shows it.
func gauge() -> Array[float]:
	return []


## A new run: nothing is missing, nothing is hot.
func rested() -> void:
	pass


## A gun: a new load is in it at once, whatever it is doing (the drink Barrel Roll). Returns whether there was room for it.
func topped() -> bool:
	return false


## A gun: she is hit, and the flame of her last shot goes out. The picture stands still then, and it would stand before her chest.
func goes_out() -> void:
	pass


## Which of its drawings show this move right now. starts: she is only beginning it.
func clip(n: String, _starts: bool) -> String:
	return n


## They change while she is in the middle of it: from which tick on. t: how far she was.
func goes_on_from(_n: String, t: int) -> int:
	return t


## A gun: the trigger. Returns whether that is a move of its own. If not, she goes on with whatever she does.
func shoot() -> bool:
	return false


## Does holding the button lead on to the next swing by itself?
func goes_on() -> bool:
	return true


## One of its blows went through.
func struck(_m: Mob, _force: float) -> void:
	pass


## A guard stopped it.
func stopped(_m: Mob) -> void:
	pass


## Where the blade meets him.
func where(m: Mob) -> Vector2:
	return Vector2(m.pos.x, hero.pos.y - 1.15)


## What a line of `does` says. The numbers are for a hero who faces right.
func _do(e: Array) -> void:
	var at := hero.pos
	var d := hero.dir
	if e[1] in ["dust", "stones"] and hero.floor_gap() > 0.7:                                                # a lunge can also be one in the air
		return
	match e[1]:
		"sound": Sfx.play(e[2], e[3], e[4] if e.size() > 4 else 1.0)
		"dust": game.fx.kick_up(at + Vector2(d * e[2], 0), d * e[3], e[4])                                 # where, which way, how much
		"shake": game.kick(Vector2(d * e[2], e[3]))
		"wind": game.fx.wind(at, d, e[2], e[3], e[4])
		"slash": game.fx.slash(at + Vector2(d * e[2], e[3]), at + Vector2(d * e[4], e[5]), d * e[6], e[7], e[8], 0, hero.edge > 0)      # from where, to where, how bent, how thick, how long
		"shower": game.fx.shower(at + Vector2(d * e[2], e[3]), Vector2(cos(deg_to_rad(e[4])) * d, sin(deg_to_rad(e[4]))).angle(), e[5], e[6], e[7])      # where, which way in degrees, how wide, how many, how fast
		"sparks": game.fx.sparks(at + Vector2(d * e[2], e[3]), d * e[4], e[5], e[6], Fx.HOT if e.size() > 7 else Fx.FOAM)      # where, which way, how many, how fast
		"stones": game.fx.shards(at + Vector2(d * e[2], -0.1), d * e[3], e[4], game.fx.dust_light, e[5])      # where, which way, how many, how big
		"quake": game.fx.quake(at + Vector2(d * e[2], 0), e[3])
		"punch": game.punch(e[2], at + Vector2(d * 1.4, -1.0))
