extends Arm
## The twin blades, tied together by a red cord. The fastest and the shortest: many small cuts, and every one of them goes on bleeding.
## Round: a cut that crosses, a spin on one heel with one blade flying on the cord, a wheel through the air, and a slide past whoever
## still stands. After the slide she turns to them again by herself.

const BLEEDS := 156                  ## ticks a cut stays open,
const MOST := 6                      ## and how many of them count
const HOP := 0.150

var cord := Cord.new()
var from := Vector2.ZERO             ## where the slide began
var slid := -99                      ## the tick it ended


func _init() -> void:
	name = "twin"
	title = "TWIN BLADES"
	tells = "the fastest, and what they cut keeps bleeding"
	art = "hero_twin"
	run = 1.08
	flick = false
	chaser = "atk3"
	chaser_high = "air2"
	swings = {
		"atk1": {hit = 4, next = 10, free = 13, power = 11.0, reach = Rect2(-0.4, -2.0, 2.6, 2.1), lunge = 0.24, stop = 2, kick = 0.03, cut = 34.0,
			also = [{hit = 7, cut = -38.0, stop = 1}],
			does = [[3, "slash", 0.75, -1.72, 2.50, -0.40, -0.13, 0.105, 9], [5, "slash", 0.85, -0.42, 2.45, -1.68, 0.13, 0.105, 9], [3, "sound", "swing1", -8.0, 1.45], [6, "sound", "swing2", -9.0, 1.62], [4, "dust", 0.5, 1.0, 0.5]]},
		"atk2": {hit = 4, next = 16, free = 19, power = 10.0, reach = Rect2(-0.2, -1.7, 2.9, 1.8), lunge = 0.10, stop = 2, kick = 0.02, cut = 4.0, flat = true, arcs = [[3.0, 17.0, 1.03, 0.20, 8.0, "tip2"]],
			also = [{hit = 8, reach = Rect2(-2.7, -1.7, 2.8, 1.8), stop = 1}, {hit = 14, stop = 1}],
			does = [[3, "sound", "swing2", -8.0, 1.30], [8, "sound", "swing2", -11.0, 1.42], [13, "sound", "swing2", -9.0, 1.54], [4, "dust", 0.0, 1.0, 0.5], [10, "dust", 0.0, -1.0, 0.5]]},
		"atk3": {hit = 5, again = 2, next = 16, free = 18, power = 8.0, reach = Rect2(-1.4, -2.9, 3.4, 3.0), lunge = 0.0, stop = 1, kick = 0.02, cut = 72.0, weight = 1.35, jump = 9,
			arcs = [[3.0, 15.5, 1.06, 0.17, 7.0, "tip"], [3.0, 15.5, 1.06, 0.17, 7.0, "tip2"]],
			also = [{hit = 8, cut = -70.0}, {hit = 11}, {hit = 14, cut = -70.0}],
			does = [[3, "dust", 0.0, -1.0, 0.8], [3, "sound", "swing1", -8.0, 1.25], [7, "sound", "swing2", -9.0, 1.42], [11, "sound", "swing1", -9.0, 1.58], [16, "dust", 0.2, 1.0, 0.7]]},
		"atk4": {hit = 5, next = 15, free = 16, power = 11.0, reach = Rect2(-0.9, -1.6, 2.8, 1.7), lunge = 0.0, stop = 1, kick = 0.0, cut = 3.0, glide = [2, 13, 0.50, 0.20], through = [2, 16], low = [3, 14, 1.0],
			also = [{hit = 13, reach = Rect2(-4.2, -1.9, 4.4, 2.0), power = 18.0, stop = 4, cut = -7.0}],
			does = [[2, "sound", "dodge", -10.0, 1.2], [3, "wind", 5, 1.2, 2.6], [4, "dust", -0.4, -1.0, 1.0], [8, "dust", -0.4, -1.0, 0.7], [11, "sound", "swing1", -7.0, 1.5], [13, "sound", "swing2", -7.0, 1.7]]},
		"rush": {hit = 4, next = 11, free = 14, power = 17.0, reach = Rect2(-1.0, -2.2, 3.7, 2.3), lunge = 0.0, stop = 3, kick = 0.08, cut = 30.0, glide = [0, 8, 0.34, 0.14],
			also = [{hit = 7, cut = -30.0, stop = 2}],
			does = [[3, "slash", 0.35, -2.10, 3.05, -0.20, -0.12, 0.13, 10], [4, "slash", 0.45, -0.20, 3.00, -2.05, 0.12, 0.13, 10], [3, "wind", 6, 1.6, 3.0], [3, "dust", 0.0, -1.0, 0.9], [3, "sound", "swing1", -6.0, 1.32], [6, "sound", "swing2", -7.0, 1.5]]},
		"air1": {hit = 4, next = 10, free = 12, power = 11.0, reach = Rect2(-0.6, -2.5, 2.8, 3.0), lunge = 0.0, stop = 2, kick = 0.03, cut = 38.0,
			also = [{hit = 7, cut = -34.0, stop = 1}],
			does = [[3, "slash", 0.40, -1.95, 2.15, -0.25, -0.13, 0.105, 9], [5, "slash", 0.65, -0.35, 2.15, -1.80, 0.13, 0.105, 9], [3, "sound", "swing1", -8.0, 1.5], [6, "sound", "swing2", -9.0, 1.66]]},
		"air2": {hit = 4, next = 15, free = 15, power = 9.0, reach = Rect2(-1.6, -2.9, 3.4, 3.4), lunge = 0.0, stop = 1, kick = 0.02, cut = 72.0,
			arcs = [[2.0, 14.0, 1.06, 0.17, 7.0, "tip"], [2.0, 14.0, 1.06, 0.17, 7.0, "tip2"]],
			also = [{hit = 7, cut = -70.0}, {hit = 10}, {hit = 13, cut = -70.0}],
			does = [[2, "sound", "swing1", -8.0, 1.3], [6, "sound", "swing2", -9.0, 1.46], [10, "sound", "swing1", -9.0, 1.6]]},
	}
	slam = {power = [38.0, 76.0], wide = [1.5, 2.3], ahead = 0.2, crack = 0.35, shake = [0.12, 0.22], stop = [3, 6], jump = 6, next = 8, free = 12}


func given_to(h: Hero) -> void:
	super(h)
	h.behind.add_child(cord)
	cord.hide()


func let_go() -> void:
	cord.queue_free()


func choose(out_of_dodge: bool) -> String:
	if hero.grounded and not out_of_dodge and game.ticks - slid < 40:              # they stand behind her now
		var ahead: float = game.gap_ahead(hero.pos, hero.dir)
		if game.gap_ahead(hero.pos, -hero.dir) < minf(ahead, 4.0) and ahead > 2.4:
			hero.dir = -hero.dir
	slid = -99
	return super(out_of_dodge)


func swinging(s: Dictionary) -> void:
	super(s)
	var t := hero.st
	match hero.swing:
		"atk3":
			if t == 3:
				hero.vel.y = -HOP
				hero.grounded = false
				hero.coyote = 0
			if t >= 3 and t < 15 and not hero.grounded:                     # she rolls on over the ground, but not past them
				hero.vel.x = hero.dir * (0.19 if game.gap_ahead(hero.pos, hero.dir) > 0.5 else 0.06)
		"atk4":
			if t == 2:
				from = hero.pos
			if t == 10:                                                      # what is left of her in the air: two straight cuts
				var d := hero.dir
				for k in 2:
					var y: float = [-0.66, -0.28][k]
					game.fx.slash(from + Vector2(d * (0.1 - 0.35 * k), y), hero.pos + Vector2(d * (0.25 - 0.1 * k), y - 0.03), 0.0, 0.10, 14, k * 2)
			if t == 13:
				slid = game.ticks


func struck(m: Mob, _force: float) -> void:
	m.bleeds(BLEEDS, MOST, Arm.harder(1.0, self))


func stowed() -> void:
	cord.hide()


func carried() -> void:
	var at := hero.pos
	var a := at + hero.sprite.anchor("ring", Vector2(-0.3, -1.1))
	var b := at + hero.sprite.anchor("ring2", Vector2(0.3, -1.2))
	cord.visible = hero.sprite.who == art
	var fist := Vector2.INF
	if hero.sprite.clip.name == "atk2" and hero.sprite.index >= 1 and hero.sprite.index <= 8:      # one blade flies: the cord runs out through her other hand
		fist = at + hero.sprite.anchor("fist2", Vector2(0.3, -0.9))
	cord.level = hero.level if hero.grounded and hero.sprite.clip.name in ["slide", "low", "land_hard"] else null
	cord.tick(at, a, b, fist, 2.85 if fist == Vector2.INF else 1.45)
