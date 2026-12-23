extends Arm
## The giant sword. Slow, and nothing stops it: it goes through shields, and a swing that has begun cannot be knocked out of her.
## Round: she rips it out of the ground, lets the weight turn her once around, leaps after it, and brings it down.

const LEAP_UP := 0.262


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


func swinging(s: Dictionary) -> void:
	super(s)
	if hero.swing != "atk3":
		return
	if hero.st == 5:
		hero.vel = Vector2(hero.dir * 0.10, -LEAP_UP)
		hero.grounded = false
		hero.coyote = 0
	elif hero.st > 7 and (hero.vel.y > -0.045 or hero.grounded or hero.ceiling):      # at the top it is already on its way down
		hero.fall_with_it()


## She drags it: the far corner scrapes along the floor.
func carried() -> void:
	if hero.grounded and hero.sprite.who == art and hero.sprite.clip.name in ["run", "run_start", "land", "run_stop"] and absf(hero.pos.x - hero.last.x) > 0.06:
		Sfx.hold("drag", -15.0, 0.9 + absf(hero.pos.x - hero.last.x) * 1.4)
		if game.ticks % 4 == 0:
			var at := hero.pos + hero.sprite.anchor("tip")
			at.y = hero.level.floor_below(at.x, minf(at.y, hero.pos.y) - 0.6)
			if absf(at.y - hero.pos.y) < 1.2:
				game.fx.sparks(at + Vector2(0, -0.03), -hero.dir, 1 + game.ticks / 4 % 2, 0.22, Fx.HOT)
