extends "res://src/main.gd"
## The market in plain blocks: a district of tall rooms, to find out whether it is fun to move through one. Everybody in it, every blow and
## every weapon is the game's own; only the ground, what is drawn of it, and what there is to do are different. It has a beginning and
## an end: a train brings her, and the next one waits somewhere at the other end.
##   godot --path game res://district.tscn       and after -- what the game understands: --seed=7 --hour=18.5 --shots=... (but not --rooms)
##   --plan=12                                   always this plan
##   --bot=run --ways=folder --plan=12           a test player; tools/district/prove.js writes down the way for it

const NEAR_ROWS := 16.0                  ## enemies on other heights do nothing while she is further away than this

var plain: PlainScenery
var tall: TallLevel
var market: MarketRun
var loot := Loot.new()
var gold := 0
var chests_found := 0
var clock_ticks := 0                     ## how long this market has taken
var trail := PackedVector2Array()        ## where she has been, for the map at the end
var beaten := 0
var lately := 0                          ## how many fell since it was last quiet round her
var opened := 0                          ## ticks since a shortcut opened
var lifted := false                      ## a lift has taken her up, and the picture still looks ahead of her
var goes := false                        ## the train is on its way
var goes_t := 0
var train_v := 0.0
var car: Node3D
var car_at := Vector2.ZERO               ## the door of the train
var car_long := 0.0
var car_was := 0.0                       ## how far it has gone, a tick ago and now
var car_now := 0.0
var edge := 0.0                          ## the last column the picture shows
var done := false                        ## the map is shown
var asked := false                       ## a key was pressed while the train had her


func _init() -> void:
	scenery.free()
	hud.free()
	plain = PlainScenery.new()
	tall = TallLevel.new()
	market = MarketRun.new()
	scenery = plain
	level = tall
	run = market
	hud = MarketHud.new()
	gore.stains.storeys = true


func _ready() -> void:
	for n: String in ["coin", "chest", "rumble"]:
		Sfx.streams[n] = Art.sound("res://sound/%s.wav" % n)
	super()
	world.add_child(loot)
	world.move_child(loot, fx.get_index())


func _read_args() -> void:
	super()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--plan="):
			market.wants = int(a.get_slice("=", 1))
	if bot:
		var b := MarketBot.new()
		b.game = self
		b.script_name = bot.script_name
		bot = b


func start() -> void:
	gold = 0
	chests_found = 0
	clock_ticks = 0
	beaten = 0
	lately = 0
	opened = 0
	lifted = false
	goes = false
	goes_t = 0
	train_v = 0.0
	car_was = 0.0
	car_now = 0.0
	done = false
	asked = false
	trail.clear()
	loot.pieces.clear()
	super()


## All rooms of the plan at once: what happens at one end can matter at the other.
func _add_room() -> bool:
	if market.made > 0:
		return false
	var rooms: Array[TallRoom] = []
	while true:
		var r := market.next() as TallRoom
		if r == null:
			break
		level.add(r)
		rooms.append(r)
	tall.finish()
	loot.level = tall.still
	fx.level = tall.still
	gore.level = tall.still
	birds.level = tall.still
	for q: Array in market.plan.get("chests", []):
		var r := rooms[int(q[0])]
		var c: Array = r.data.chests[int(q[1])]
		tall.chests.append(Chest.new(r.out(float(c[0]) + 1.0, c[1]), int(q[0]), 10 + 2 * int(q[0])))
	var first: Array = rooms[0].data.train                      # its door, the row of its floor, which way it reaches from there, and how far
	var last: Array = rooms[-1].data.train
	var long := int(last[3])
	edge = level.w - float(rooms[-1].data.more)
	car_at = rooms[-1].out(last[0], last[1])
	tall.put_train(Rect2i(int(first[0]) - int(first[3]), int(first[1]) - 4, int(first[3]), 4), false)
	tall.put_train(Rect2i(int(car_at.x), int(car_at.y) - 4, long, 4), true)
	var from := Time.get_ticks_msec()
	plain.build(tall)
	note("draws the market in %d ms" % (Time.get_ticks_msec() - from))
	plain.things.add_train(rooms[0].out(first[0], first[1]), float(first[0]) - 0.6, first[2])
	car_long = long + 0.4
	car = plain.things.add_train(car_at, car_long, last[2])
	for i in rooms.size():
		birds.settle(rooms[i])
		for e: Dictionary in run.foes(rooms[i], i):
			due.append([i, e])
	return true


func make(kind: String, at: Vector2) -> Mob:
	var m := super(kind, at)
	if m:
		m.level = tall.folk                                     # nobody but her takes a lift, or the train
	return m


## Steps on another floor are not heard as if they were next to her. In decibels.
func muffled(at: Vector2) -> float:
	return clampf((absf(at.y - hero.pos.y) - 4.0) * 4.0, 0.0, 40.0)


func awake(m: Mob) -> bool:
	return absf(m.pos.x - hero.pos.x) < AWAKE and absf(m.pos.y - hero.pos.y) < NEAR_ROWS


# ------------------------------------------------------------------ what moves by itself
func _things() -> void:
	if goes:                                                  # the train has her: no key moves her, but one asks for another market
		asked = pad.attack or pad.jump
		pad.clear()
	for l in tall.lifts:
		l.tick(hero)
		if l.vel != 0.0 and absf(hero.pos.x - l.x0) < 16.0 and absf(hero.pos.y - l.y) < 12.0:
			Sfx.hold("rumble", -21.0 if l.on else -27.0, 1.0 + absf(l.vel) * 1.6)
	for s in tall.shutters:
		match s.tick(hero.pos):
			1:
				Sfx.play("shut", -5.0, 0.8)
				kick(Vector2(0, -0.03))
				opened = 150
				hud.say("shortcut open")
			2: tall.open(s)
	opened = maxi(opened - 1, 0)
	for c in tall.chests:
		if c.open:
			c.t += 1
		c.wobble *= 0.86


func _world_tick() -> void:
	super()
	_keep_her()
	car_was = car_now
	if done:
		return
	if hero.state != Hero.S.DEAD and not goes:
		if trail.is_empty() or trail[-1].distance_to(hero.pos) > 0.7:
			trail.append(hero.pos)
	gold += loot.tick(hero.pos) * Loot.WORTH
	if lately > 0 and _round_her() == 0 and ticks % 30 == 0:
		lately = 0
	if not goes:                                              # the way over its roof ends where the carriage ends
		hero.pos.x = minf(hero.pos.x, car_at.x + car_long - 0.4 - hero.half)
	_leave()


## The picture runs ahead of her on the way down. Whatever stops her there, and however fast she is: from head to foot she stays in it.
func _keep_her() -> void:
	var was := hero.last.y - cam_last.y
	var least := lerpf(was, 2.9, 0.22)                        # how far under the top of the picture her feet have to be now
	var most := lerpf(was, view.y - 0.35, 0.22)
	var now := hero.pos.y - cam.y
	if hero.pos.y > TallLevel.TOP + 3.0 and (now < least or now > most) and hero.pos.distance_squared_to(hero.last) < 1.0:
		cam.y = hero.pos.y - clampf(now, least, most)
		climb = cam.y - cam_last.y


## She stands in the train: it shuts its door and leaves, and takes her along.
func _leave() -> void:
	if not goes:
		if hero.state != Hero.S.DEAD and hero.grounded and hero.pos.x > car_at.x + 4.5 and absf(hero.pos.y - car_at.y) < 1.0:
			goes = true
			goes_t = 0
			hero.safe = 9
			Sfx.play("shut", -5.0)
			for m in mobs:
				m.meek = true
		return
	goes_t += 1
	hero.safe = 9                                             # a blow already on its way does not land any more
	var sash: Node3D = plain.things.trains[-1][1]
	sash.visible = true
	sash.position.z = lerpf(-5.2, 0.0, smoothstep(0.0, 1.0, minf(goes_t / 22.0, 1.0)))
	if goes_t > 46:
		train_v = minf(train_v + 0.0021, 0.36)
		car_now += train_v
		hero.pos.x += train_v
		hero.fall_from = hero.pos.y
		Sfx.hold("rumble", -12.0, 0.75 + train_v)
	if goes_t == 46:
		Sfx.play("unlock", -8.0, 0.6)
	if goes_t == 210:
		done = true
		(hud as MarketHud).show_map()


func _physics_process(d: float) -> void:
	super(d)
	if not calm and not goes and hero.state != Hero.S.DEAD:    # also while a blow holds everything still
		clock_ticks += 1
	if done and goes_t < 100000:
		goes_t += 1
		if goes_t > 260 and (asked or (bot and goes_t > 560)):
			goes_t = 100000
			hud.close_iris()
			get_tree().create_timer(0.5).timeout.connect(func() -> void:
				if goes_t >= 100000:                              # unless she has started over by herself in the meantime
					restart())


func _enter(i: int) -> void:
	here = i
	clear_time = 0
	fought = false
	farthest = maxi(farthest, i)
	note("enters room %d, %s" % [i, level.rooms[i].name])


# ------------------------------------------------------------------ fighting
## How many are still a danger here.
func _round_her() -> int:
	var n := 0
	for m in mobs:
		n += 1 if m.alive() and absf(m.pos.x - hero.pos.x) < 15.0 and absf(m.pos.y - hero.pos.y) < 6.0 else 0
	return n


## The last one of a fight falls slowly, wherever that was.
func mob_died(m: Mob) -> void:
	note("%s dies" % m.kind)
	beaten += 1
	lately += 1
	hero.won(true, 0.0)
	var last := lately >= 3 and _round_her() == 0
	freeze(13 if last else 7)
	kick(Vector2(0, 0.10))
	punch(0.10 if last else 0.045, m.middle())
	if last:
		lately = 0
		impact(4)
		slow(40, 0.22)


func _hit(them: Array[Mob], area: Rect2, power: float, dir: float, push: float, already: Dictionary, angle: float, crit: bool, big: bool, by: Arm) -> int:
	_strike_chests(area.grow(0.1))
	return super(them, area, power, dir, push, already, angle, crit, big, by)


func shot(a: Vector2, b: Vector2, power: float, push: float, crit: bool, by: Arm) -> float:
	for c in tall.chests:
		if not c.open and _crosses(c.box().grow_side(SIDE_TOP, 0.8), a, b):       # guns are held higher than a chest is
			_open_chest(c)
			return a.distance_to(c.at + Vector2(0, -0.5))
	return super(a, b, power, push, crit, by)


func saw(area: Rect2, power: float, dir: float, mess: float, by: Arm) -> int:
	_strike_chests(area)
	return super(area, power, dir, mess, by)


## The double-barrel asks for everything in front of it at once.
func swat(area: Rect2, dir: float) -> void:
	if hero.arm == hero.gun:
		_strike_chests(area)
	super(area, dir)


func _strike_chests(area: Rect2) -> void:
	for c in tall.chests:
		if not c.open and area.intersects(c.box()) and not _walled(c):
			_open_chest(c)


## No blade goes through a wall or a floor.
func _walled(c: Chest) -> bool:
	return not tall.still.sees(hero.pos + Vector2(0, -1.0), c.at + Vector2(0, -0.6))


## It bursts open. Whoever finds one gets a drink back as well.
func _open_chest(c: Chest) -> void:
	c.open = true
	c.wobble = 0.09
	chests_found += 1
	loot.burst(c.at + Vector2(0, -0.8), c.worth)
	Sfx.play("chest", -4.0)
	freeze(4)
	punch(0.035, c.at)
	kick(Vector2(0, 0.05))
	if hero.flasks < 2:
		hero.flasks += 1
		hud.say("one flask is full again")
	note("opens a chest")


## The nearest chest she could strike, for the hint over it.
func chest_near() -> Chest:
	for c in tall.chests:
		if not c.open and absf(c.at.x - hero.pos.x) < 2.6 and absf(c.at.y - hero.pos.y) < 1.2 and not _walled(c):
			return c
	return null


# ------------------------------------------------------------------ the picture
func _cam_goal() -> Vector2:
	var up := false
	for l in tall.lifts:                                      # going up on one, the picture may not run away from her
		if l.on and l.vel < 0.0:
			var v := hero.pos.y - hero.last.y
			slope = (lerpf(slope, v * 17.0, 0.05) - 0.05 * v * 31.0) / 0.95
			up = true
	if up:
		lifted = true
	elif lifted:                                              # off it, or at the top: the picture comes back to her, also while she is in the air
		slope *= 0.90
		lifted = absf(slope) > 0.1
	var to := super()
	to.x = edge - view.x if goes else minf(to.x, edge - view.x)
	if hero.pos.y > ground_y + 0.2 and hero.vel.y > 0.0 and not hero.grounded:       # a long way down: the picture is at the landing before she is
		var slam := hero.state == Hero.S.SLAM
		var land := level.floor_below(hero.pos.x, hero.pos.y)
		for i in 6 if slam else 0:                            # she breaks through boards
			if level.one_way(floori(hero.pos.x), roundi(land)):
				land = level.floor_below(hero.pos.x, land + 1.0)
		var ends := level.limits(hero.pos.x)
		to.y = clampf(minf(maxf(land, hero.pos.y), hero.pos.y + (14.0 if slam else falling * 31.0)) - FEET * view.y, ends.x, ends.y - view.y)
	return to


func _process(delta: float) -> void:
	var part := Engine.get_physics_interpolation_fraction()
	var alpha := 1.0 if frozen > 0 else clampf(acc + part * (slow_rate if slow_left > 0 else 1.0), 0.0, 1.0)
	plain.things.show_at(alpha)
	if goes:
		car.position.x = car_at.x + lerpf(car_was, car_now, alpha)
	loot.show_at(alpha)
	super(delta)
	for m in mobs:                                            # those on the floors overhead
		if awake(m):
			m.position.y = tall.drawn_at(m.position.y / Art.CELL, gore.eye.y) * Art.CELL
