class_name Wake
extends Node2D
## What her knees do to the floor when she slides: a fan of water where it is wet, dust and a few splinters of light where it is dry,
## and the sound of both. It is drawn behind her, grows with her speed and dies down with it.

const KNEES := 0.30              ## so far behind the middle of her feet the water leaves the floor
const LOW := 0.45                ## at a low hole no line of the torn air is higher than that: there her face is where they are drawn elsewhere

var hero: Hero
var on := false                 ## she is down
var big := [0.0, 0.0]           ## how much dust there is and how much water, 0 to 1 and a little more right after she has gone down
var fast := 0.0                 ## how much more than that: 1 at the fastest she gets on a slope
var at := Vector2.ZERO          ## where it was last torn from the floor
var flow := 0.0
var clock := 0
var way := 1.0
var water := false


func _init() -> void:
	material = Pen.FLAT


## She goes down. push: with new speed, not only with what she had.
func begins(push: bool) -> void:
	var game: Node = hero.game
	on = true
	clock = 0
	way = hero.dir
	water = game.level.wet(hero.pos)
	at = hero.pos
	fast = 0.0
	big[int(water)] = 1.35 if push else 0.8
	var k := 1.0 if push else 0.55
	game.fx.thrown(hero.pos + Vector2(way * 0.15, 0), -way, 0.9 * k)
	if water:
		game.fx.splash(hero.pos + Vector2(way * 0.45, 0), 0.7 * k, way * 0.6)
	else:
		game.fx.cloud(hero.pos + Vector2(way * 0.35, 0), way, 0.60 * k, 0.15 * k, 16)
		game.fx.shower(hero.pos + Vector2(-way * 0.1, -0.04), Vector2(-way, -0.35).angle(), 0.35, int(5.0 * k), 0.30, 0.5)
	if push:
		game.fx.wind(hero.pos + Vector2(way * 0.4, -0.05), way, 4, _high(1.05), 2.6)
	game.kick(Vector2(way * 0.020, 0.048) * k)
	game.rumble(0.25 * k, 0.40 * k, 0.09)
	Sfx.play("knees_wet" if water else "knees_dry", -6.0 if push else -11.0)


## She comes up again, or goes on with something else: one last spray, ahead of her.
func ends() -> void:
	if not on:
		return
	on = false
	if not hero.grounded or hero.slide <= 0.0:
		return
	var k := clampf(hero.slide / Hero.SLIDE_PUSH, 0.3, 1.0)
	hero.game.fx.thrown(hero.pos + Vector2(way * 0.45, 0), way, 0.55 * k)
	if not water:
		hero.game.fx.shards(hero.pos + Vector2(way * 0.4, 0.15), way, 3, hero.game.fx.dust_light, 0.045)
	Sfx.play("wet" if water else "step", -13.0, 0.85)


## How high up the air tears.
func _high(as_always: float) -> float:
	return as_always if hero.hole.is_empty() else LOW


## Something stands in her way.
func hits(hard: bool) -> void:
	var game: Node = hero.game
	on = false
	game.fx.thrown(hero.pos + Vector2(way * 0.35, 0), -way, 0.8)
	game.kick(Vector2(way * 0.05, 0.02))
	game.rumble(0.2, 0.5, 0.10)
	Sfx.play("thud", -7.0 if hard else -10.0, 1.1)


func gone() -> void:
	on = false
	big = [0.0, 0.0]
	queue_redraw()


func tick() -> void:
	var game: Node = hero.game
	var slides: bool = hero.state == Hero.S.SLIDE and hero.grounded and hero.slide > 0.0
	var u := clampf((hero.slide - 0.09) / 0.13, 0.0, 1.0) if slides else 0.0
	var v := clampf((hero.slide - 0.18) / 0.08, 0.0, 1.0) if slides else 0.0      # on a slope: more of everything
	var most := u * (0.45 if hero.rising > 0 else 1.0)
	fast = lerpf(fast, v, 0.15)
	if slides:
		water = game.level.wet(hero.pos)
		way = hero.dir
		at = hero.pos
	for k in 2:                                                # where the wet floor ends the one falls down while the other gets up
		var mine: bool = slides and water == (k == 1)
		big[k] = lerpf(big[k], most if mine else 0.0, 0.16 if mine else 0.34)
		if big[k] < 0.02 and not mine:
			big[k] = 0.0
	queue_redraw()
	if not slides:
		return
	clock += 1
	flow += 0.55 * hero.slide + 0.06
	Sfx.hold("slide_wet" if water else "slide_dry", lerpf(-27.0, -9.0 if water else -11.0, sqrt(u)) + 2.0 * v - (6.0 if hero.rising > 0 else 0.0), 0.74 + 0.30 * u + 0.22 * v)
	var knees := hero.pos + Vector2(-way * KNEES, 0).rotated(hero.sprite.tilt)
	if hero.rising == 0:
		if water:
			if clock % 3 == 0:
				game.fx.thrown(knees, -way, 0.12 + 0.38 * u + 0.25 * v)
		else:
			if clock % 6 == 0:                                      # what stays lying behind it
				game.fx.cloud(knees + Vector2(-way * 0.9 * u, 0).rotated(hero.sprite.tilt), -way, 0.35 + 0.45 * u, 0.05 + 0.07 * u, 12 + int(9.0 * u))
			if hero.slide > 0.165 and clock % 3 == 1:               # steel on her shins, stone under them
				game.fx.sparks(knees + Vector2(-way * 0.45, -0.05), -way, 2 + int(3.0 * v), 0.26 + 0.12 * v, Fx.HOT if clock % 2 else Fx.GOLD)
				if clock % 6 == 1:
					game.fx.shower(knees + Vector2(way * 0.25, -0.03), Vector2(-way, -0.34).rotated(hero.sprite.tilt).angle(), 0.26, 1 + int(v * 1.5), 0.32 + 0.10 * v, 0.5)
	if hero.slide > 0.172:                                     # faster than she runs: the air tears, and a pale echo stays behind
		if clock % (5 - int(2.9 * v)) == 0:
			game.fx.wind(hero.pos + Vector2(-way * 0.3, -0.05), way, 1, _high(1.0 + 0.3 * v), 2.0 + 1.6 * v)
		if clock % 6 == 3:
			game.fx.ghost(hero.sprite, hero.last, Color(Fx.PALE, 0.62), 9 + int(3.0 * v), hero.sprite.tilt)
	if clock % 6 == 0:
		game.rumble(0.12 * u + 0.10 * v, 0.0, 0.12)


## It stays on the floor it was torn from, also when she is not there any more,
func _process(_delta: float) -> void:
	position = Vector2.ZERO if on or at == hero.pos else at * Art.CELL - hero.position


## and it follows every bend in that floor.
func _draw() -> void:
	for k in 2:
		var much: float = big[k]
		if much <= 0.05:
			continue
		var long := (1.85 + 1.15 * fast) * much
		var under := PackedFloat32Array([0.0])
		var y := at.y
		for i in 8:
			var x := at.x - way * (KNEES + long * (i + 1) / 8.0)
			var to: float = hero.level.floor_below(x, y - 0.4)
			if absf(to - y) < 0.4:                                  # over the end of a floor it flies straight on
				y = to
			under.append(y - at.y)
		var fx: Fx = hero.game.fx
		var from := Vector2(-way * KNEES, 0.03) * Art.CELL
		var high := (0.70 + 0.26 * fast) * pow(much, 0.8)
		if k == 1:
			fx.wing(self, from, -way, long, high, flow, under)
		else:
			fx.billow(self, from, -way, long, high, flow, under)
