extends Arm
## The giant sword. Slow, and nothing stops it: it goes through shields, and a swing that has begun cannot be knocked out of her.
## Round: she rips it out of the ground, lets the weight turn her once around, leaps after it, and brings it down.

const LEAP_UP := 0.262
const LEAP_TIME := 28            ## ticks until she is down again
const LEAP_FAST := 0.158
const POUNCE_UP := 0.235         ## With Chaser (drinks/chaser.gd) the shot was the first half of it, and what is left is a pounce, low and flat:
const POUNCE_TIME := 18          ## so many ticks,
const POUNCE_FAST := 0.24        ## faster than she runs,
const POUNCE_FALLS := 7          ## the sword goes over her head from this tick of the swing on,
const POUNCE_DOWN := {shoot = 7, over = Rect2(-0.6, -3.8, 3.2, 2.1)}      ## and on its way down it meets who flies there. Her next shot does not wait until it is out of the floor
const EDGE := 1.9                ## where the sword comes down, in front of her

var after: Mob = null            ## whom she leaps after,
var first: Mob = null            ## and him before all others, if he is near enough (drinks/chaser.gd)
var pounces := false:            ## and this leap is only a pounce
	set(yes):
		pounces = yes
		slam = whole.merged(POUNCE_DOWN if yes else {})
var whole := {}                  ## how she comes down with it otherwise
var up_for := 0                  ## ticks since she left the floor


func _init() -> void:
	name = "giant"
	title = "GIANT SWORD"
	tells = "slow and heavy, goes through every shield"
	art = "hero_giant"
	run = 0.93
	firm = true
	sure = true
	flick = false
	chain = ["atk1", "atk2", "atk3"]
	air = ["air1"]
	chaser = "atk3"
	swings = {
		"atk1": {hit = 17, next = 31, free = 34, from_run = 7, power = 62.0, reach = Rect2(-0.5, -3.4, 4.0, 3.5), lunge = 0.34, stop = 8, kick = 0.16, cut = -58.0, big = true, arc = [11.0, 22.0, 1.17, 1.05, 8.0],
			does = [[3, "sound", "clank", -13.0, 0.62], [10, "dust", -0.5, -1.0, 0.8], [13, "sound", "axe", -3.0, 0.72], [13, "sparks", 0.4, -0.1, 1.0, 9, 0.44, 1], [15, "stones", 0.9, 0.7, 6, 0.24], [15, "dust", 0.8, 1.0, 1.3], [16, "shake", 0.02, -0.13]]},
		"atk2": {hit = 14, next = 33, free = 35, power = 58.0, reach = Rect2(-3.4, -2.3, 3.5, 2.1), lunge = 0.0, stop = 5, kick = 0.24, cut = 4.0, big = true, flat = true, arc = [5.0, 28.0, 1.10, 0.46, 9.0], glide = [10, 27, 0.055, 0.085],
			also = [{hit = 22, reach = Rect2(-0.3, -2.3, 3.8, 2.1), stop = 7}],
			does = [[8, "sound", "axe", -5.0, 0.62], [12, "dust", 0.0, 1.0, 0.6], [19, "sound", "axe", -3.0, 0.78], [19, "dust", 0.0, -1.0, 0.8], [22, "shake", 0.09, 0.0], [31, "sound", "clank", -11.0, 0.6], [31, "sparks", -1.7, -0.05, -1.0, 6, 0.3, 1]]},
		"atk3": {hit = 999, next = 999, free = 999, power = 0.0, reach = Rect2(), lunge = 0.0, stop = 0, kick = 0.0, cut = 0.0, weight = 0.72, jump = 9,
			does = [[5, "dust", 0.0, -1.0, 1.2], [5, "sound", "jump", -8.0, 0.8], [5, "sparks", -1.6, -0.05, -1.0, 7, 0.36, 1], [8, "sound", "axe", -8.0, 0.66]]},
		"rush": {hit = 7, next = 25, free = 27, through = [0, 12], power = 66.0, reach = Rect2(-0.8, -2.2, 4.4, 2.1), lunge = 0.0, stop = 7, kick = 0.24, cut = -8.0, big = true, flat = true, arc = [2.0, 15.0, 1.10, 0.50, 8.0], glide = [3, 12, 0.26, 0.10],
			does = [[5, "wind", 6, 1.7, 3.2], [5, "dust", 0.0, -1.0, 1.1], [5, "sound", "axe", -3.0, 0.8]]},
		"air1": {hit = 8, next = 21, free = 22, power = 58.0, reach = Rect2(-0.6, -3.0, 3.7, 3.8), lunge = 0.0, stop = 7, kick = 0.16, cut = 66.0, big = true, arc = [5.0, 16.0, 1.17, 0.95, 7.0],
			does = [[6, "sound", "axe", -4.0, 0.76]]},
	}
	slam = {hit = 2, arc = [-3.0, 6.0, 1.17, 0.74, 9.0], power = [105.0, 160.0], wide = [2.3, 3.1], ahead = 1.1, crack = 1.9, shake = [0.30, 0.42], stop = [9, 11], jump = 14, next = 19, free = 23}
	whole = slam


func swinging(s: Dictionary) -> void:
	super(s)
	if hero.swing != "atk3":
		return
	if hero.st == 5:
		hero.vel = Vector2(0.0, -(POUNCE_UP if pounces else LEAP_UP))
		hero.grounded = false
		hero.coyote = 0
		up_for = 0
		after = _whom()
	if hero.st >= 5:
		_fly()
	if pounces and hero.st >= POUNCE_FALLS:                 # that does not wait for the top, and she is not still for a tick
		var v := hero.vel
		hero.fall_with_it()
		hero.vel = Vector2(v.x, v.y * 0.7)
		hero.st = 1
		hero.physics()
	elif hero.st > 7 and (hero.vel.y > -0.045 or hero.grounded or hero.ceiling):      # at the top it is already on its way down
		hero.fall_with_it()


## Her second blow throws light ones far away. She leaps after them; if there is only somebody right behind her, she comes down where she stands.
func _whom() -> Mob:
	var best: Mob = null
	var least := 99.0
	for m: Mob in game.mobs:
		var gap := (m.pos.x - hero.pos.x) * hero.dir
		if not m.alive() or gap < -1.6 or gap > LEAP_FAST * LEAP_TIME + EDGE + 1.0 or absf(m.pos.y - hero.pos.y) > (3.9 if m == first else 3.2):
			continue
		if m == first:
			return m
		var last := gap if gap > 0.0 else 9.0 - gap
		if last < least:
			least = last
			best = m
	return best


## So fast that the sword comes down on him, but never out over an edge.
func _fly() -> void:
	up_for += 1
	var d := hero.dir
	var left := float(maxi(POUNCE_TIME - up_for, 2) if pounces else maxi(LEAP_TIME - up_for, 5))
	var far := left * (0.110 if hero.pad.x == d else 0.050 if hero.pad.x == 0.0 else 0.0)
	if is_instance_valid(after) and after.alive():
		var slips := after.bump.x * (1.0 - pow(Body.BUMP_X, left)) / (1.0 - Body.BUMP_X) if pounces else 0.0       # the shot still pushes him: she jumps to where he will be
		far = clampf((after.pos.x + slips - hero.pos.x) * d - EDGE, 0.0, (POUNCE_FAST if pounces else LEAP_FAST) * left)
	while far > 0.0 and hero.level.floor_below(hero.pos.x + d * far, hero.pos.y - 0.5) > hero.pos.y + 6.0:
		far -= 0.25
	hero.vel.x = d * maxf(far, 0.0) / left


## She drags it: the far corner scrapes along the floor.
func carried() -> void:
	if hero.state == Hero.S.SLAM and up_for > 0:
		_fly()
	elif hero.state != Hero.S.ATTACK:
		up_for = 0
	if hero.grounded and hero.sprite.who == art and hero.sprite.clip.name in ["run", "run_start", "land", "run_stop"] and absf(hero.pos.x - hero.last.x) > 0.06:
		Sfx.hold("drag", -15.0, 0.9 + absf(hero.pos.x - hero.last.x) * 1.4)
		if game.ticks % 4 == 0 and hero.deep == 0.0:
			var at := hero.pos + hero.sprite.anchor("tip")
			at.y = hero.level.floor_below(at.x, minf(at.y, hero.pos.y) - 0.6)
			if absf(at.y - hero.pos.y) < 1.2:
				game.fx.sparks(at + Vector2(0, -0.03), -hero.dir, 1 + game.ticks / 4 % 2, 0.22, Fx.HOT)
