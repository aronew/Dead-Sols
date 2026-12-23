extends Node2D
## Runs the game: time (hit stop, slow motion), the camera, who hits whom, and the run from room to room.
## The rooms are real places (Scenery). Everybody in them is drawn flat on one sheet that stands where the hero runs (stage).

const HIGH := 13.0                    ## the picture always shows this many cells from top to bottom
const WIDEST := 2560.0 / 1080.0       ## a wide window shows more of the room, up to here
const FEET := 0.76                    ## the floor sits this far down the picture
const C := Art.CELL
const AWAKE := 30.0                   ## enemies of other rooms do nothing while the hero is further away than this

var rng := RandomNumberGenerator.new()
var scenery := Scenery.new()
var level := Level.new()
var run := Run.new()
var stage := SubViewport.new()
var world := Node2D.new()
var actors := Node2D.new()
var shade := Node2D.new()
var fx := Fx.new()
var gore := Gore.new()
var birds := Birds.new()
var hud := Hud.new()
var hero := Hero.new()
var hours := Hours.new()
var mobs: Array[Mob] = []
var shots_in_air: Array[Shot] = []    ## arrows, hooks, waves
var cuts: Array = []                  ## cuts that have been made and have not opened yet: [who, ticks left, force, way]
var pad := Pad.new()
var bot: Bot

var view := Vector2(HIGH * 16.0 / 9.0, HIGH)
var cam := Vector2.ZERO               ## top left corner of the picture, in cells
var cam_last := Vector2.ZERO
var ground_y := 0.0
var lead := 0.0
var climb := 0.0                      ## the speed of the camera, up and down
var falling := 0.0                    ## how fast she drops below the last floor: the picture goes ahead of her, so the landing is seen
var gaze := 0                         ## ticks she has stood still with down held: then the picture shows what lies below
var kick_at := Vector2.ZERO
var kick_v := Vector2.ZERO
var zoom := 1.0                       ## punches in on a heavy blow
var zoom_last := 1.0
var focus := Vector2.ZERO

var frozen := 0
var slow_left := 0
var slow_rate := 1.0
var acc := 0.0
var hurt_flash := 0.0
var stark := 0                        ## ticks left of the picture as light, shade and ink only
var stark_dark := 0                   ## more than this many left: it is still the negative
var stark_wait := 0
var smooth: Smooth
var steady := false                  ## no flash frames and hardly any shaking; key N
var hush := 0.0                       ## how far the place has fallen back into the dark
var hour := 1                         ## how often the light has changed, counted from 1
var turns := 0                        ## how often the player has turned the clock: that wakes stronger enemies
var farthest := 0                     ## the last room of this run she has been in
var best := 0                         ## and of all runs since the game was opened
var cleared := {}                     ## the rooms with nobody left in them
var ending := 0
var clear_time := 0
var fought := false                   ## there was somebody here to beat
var ticks := 0
var calm := true                      ## nobody notices the hero until the player makes a first move
var here := 0                         ## the room the hero is in
var due: Array = []                   ## enemies of the rooms ahead that still have to be made, one at a time: [room, plan]
var clock_face := Vector2.ZERO
var clock_near := false
var clock_time := 0.0                 ## in hours
var clock_goal := 0.0

var shots: Array[int] = []
var shot_dir := ""
var film := Vector2i(-1, -1)
var film_dir := ""
var trace := false                    ## print what happens, for checking balance without a screen
var turn_at := -1                     ## for captures: turn the clock at this tick
var start_at := Vector2.ZERO          ## for captures: begin somewhere else
var only: PackedStringArray = []      ## for captures: only these kinds of enemies
var seed_ := 0                        ## for captures: always the same run


func _ready() -> void:
	Pad.register()
	rng.seed = 12
	fx.rng.seed = 5
	smooth = Smooth.new(get_viewport())
	add_child(scenery)
	scenery.level = level
	_read_args()
	for n in run.places():
		scenery.prepare(n)
	scenery.prepare_common()
	stage.transparent_bg = true
	stage.disable_3d = true
	stage.size_2d_override_stretch = true
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	stage.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(stage)
	stage.add_child(world)
	scenery.show_film(stage.get_texture())
	for n: Node2D in [shade, fx.trail, birds, gore.behind, actors, fx, gore]:
		world.add_child(n)
	shade.draw.connect(_draw_shadows)
	shade.material = Pen.FLAT
	fx.level = level
	birds.level = level
	gore.level = level
	gore.fx = fx
	gore.rng.seed = 9
	scenery.show_stains(gore.stains.get_texture())
	fx.scenery = scenery
	hours.scenery = scenery
	add_child(hours)
	var top := CanvasLayer.new()
	top.add_child(hud)
	add_child(top)
	hud.game = self
	hero.game = self
	hero.level = level
	hero.pad = pad
	actors.add_child(hero)
	_fit()
	get_window().size_changed.connect(_fit)
	hours.jump_to(hour - 1)
	smooth.done = film.x >= 0 or not shots.is_empty() or OS.has_feature("movie")
	start()
	_warm_up()
	Sfx.music()


func _read_args() -> void:
	randomize()
	for a in OS.get_cmdline_user_args():
		var what := a.get_slice("=", 1) if "=" in a else ""
		match a.get_slice("=", 0):
			"--bot":
				bot = Bot.new()
				bot.game = self
				bot.script_name = what if what else "play"
				seed_ = 1
			"--hour": hour = int(what)                      # --hour=3   start at a later hour
			"--rooms": run.fixed = what.split(",")          # --rooms=station,yard   only these rooms, in this order
			"--seed": seed_ = int(what)                     # --seed=7   always the same run
			"--bare": hud.visible = false                   # no words or bars, for cover art
			"--touch": Pad.holding = "touch"                # the web page adds this on phones; it brings its own buttons
			"--calm": steady = true                         # the web page adds this when the system asks for less motion
			"--trace": trace = true
			"--finish":                                     # --finish=3    see what a weak machine would show, 0 to 3
				smooth.settle(int(what))
				smooth.fresh = 0
			"--turn": turn_at = int(what)
			"--at": start_at = Vector2(float(what.get_slice(",", 0)), float(what.get_slice(",", 1)))
			"--only": only = what.split(",")                # --only=tech,drone   or --only=none
			"--shots":                                      # --shots=folder:90,150,240   saves those frames, then quits
				var part := what.rsplit(":", true, 1)
				shot_dir = part[0]
				for n in part[1].split(","):
					shots.append(int(n))
			"--film":                                       # --film=folder:120-480   saves every frame in that span as JPG, then quits
				var part := what.rsplit(":", true, 1)
				film_dir = part[0]
				film = Vector2i(int(part[1].get_slice("-", 0)), int(part[1].get_slice("-", 1)))
				RenderingServer.render_loop_enabled = false


## A program for the graphics card is built when something is first drawn with it, and the picture stands still for that moment.
## So everything that only appears later, such as the afterimages of a blow, is drawn once now, unseen, behind the closed iris.
func _warm_up() -> void:
	for m: Material in [Pen.FLAT, fx.trail.material]:
		var n := Node2D.new()
		n.material = m
		n.position = hero.pos * C
		n.draw.connect(func() -> void:
			var none := Color(1, 1, 1, 0)
			var pts := PackedVector2Array([Vector2.ZERO, Vector2(9, 0), Vector2(9, 9)])
			n.draw_rect(Rect2(0, 0, 9, 9), none)
			n.draw_primitive(pts, PackedColorArray([none, none, none]), PackedVector2Array())
			n.draw_colored_polygon(pts, none))
		world.add_child(n)
		get_tree().create_timer(1.0).timeout.connect(n.queue_free)
	gore.warm_up(hero.pos + Vector2(0, -3))


func start() -> void:
	for m in mobs:
		m.queue_free()
	mobs.clear()
	due.clear()
	fought = false
	for s in shots_in_air:
		s.queue_free()
	shots_in_air.clear()
	cuts.clear()
	fx.clear()
	gore.clear()
	birds.birds.clear()
	level.clear()
	turns = 0
	farthest = 0
	cleared.clear()
	run.begin(seed_ if seed_ else randi())
	while level.rooms.size() < 3 and _add_room():
		pass
	while not due.is_empty():
		_next_due()
	hero.spawn(level.rooms[0].begin() if start_at == Vector2.ZERO else start_at)
	here = level.room_at(hero.pos.x)
	clear_time = 0
	clock_time = hours.time()
	clock_goal = clock_time
	calm = start_at == Vector2.ZERO
	ground_y = hero.pos.y
	lead = 0.0
	falling = 0.0
	climb = 0.0
	cam = _cam_goal()
	cam_last = cam
	zoom = 1.0
	zoom_last = 1.0
	frozen = 0
	slow_left = 0
	ending = 0
	stark = 0
	hud.open_iris()


## Builds the next room of the run behind the last one. Returns whether there was one.
func _add_room() -> bool:
	var r := run.next()
	if r == null:
		return false
	level.add(r)
	var i := level.rooms.size() - 1
	birds.settle(r)
	for e: Dictionary in run.foes(r, i, turns):
		due.append([i, e])
	return true


## Makes one enemy that is waiting to be made. later: it stays unseen until the new light reaches it.
func _next_due(later := false) -> void:
	var one: Array = due.pop_front()
	var e: Dictionary = one[1]
	if only.size() > 0 and not only.has(e.kind):
		return
	var m := make(e.kind, level.rooms[one[0]].out(float(e.x) + 0.5, e.y))
	if m == null:
		return
	m.room = one[0]
	m.power = 1.0 + 0.18 * e.tier
	m.hp *= 1.0 + 0.12 * e.tier
	m.hp_max = m.hp
	m.hp_shown = m.hp
	m.dir = float(e.get("dir", -1))
	m.waiting = later
	m.visible = not later


func make(kind: String, at: Vector2) -> Mob:
	var m: Mob = null
	if Art.sets.has(kind):
		m = (load("res://src/%s.gd" % kind) as GDScript).new()
		m.game = self
		m.level = level
		m.room = here
		m.hero = hero
		m.pos = at
		m.last = at
		m.home = at
		m.fall_from = at.y
		mobs.append(m)
		fought = true
		actors.add_child(m)
		actors.move_child(m, 0)
	return m


# ------------------------------------------------------------------ time
func freeze(n: int) -> void:
	frozen = maxi(frozen, n)
	if not bot and n > 1:
		var k := clampf(n / 9.0, 0.0, 1.0)
		for j in Input.get_connected_joypads():
			Input.start_joy_vibration(j, 0.55 * k, 0.9 * k, 0.05 + n * 0.012)


func slow(n: int, rate: float) -> void:
	slow_left = n
	slow_rate = rate


func kick(v: Vector2) -> void:
	kick_v += v * (0.35 if steady else 1.0)


## The camera jumps in a little and eases back out.
func punch(k: float, at: Vector2) -> void:
	if 1.0 + k > zoom:
		zoom = 1.0 + k
		zoom_last = zoom
	focus = at


## One stark drawing: only light, shade and ink. dark: that many ticks of its negative come first.
## Kept rare and short, and never red all over, so it stays easy on the eyes.
func impact(n := 3, always := false, dark := 0) -> void:
	if steady:
		return
	if stark_wait <= 0 or always:
		stark = n + dark
		stark_dark = n
		stark_wait = 40
		hush = 0.0


## The place falls back into the dark while a cut is on its way, and a little while time runs slow for the hero.
func _hush() -> void:
	var goal := 0.0
	if not cuts.is_empty() or (hero.state == Hero.S.CUT and hero.st < 8):
		goal = 1.0
	elif hero.edge > 0 and slow_left > 0:
		goal = 0.42
	hush += clampf(goal - hush, -0.10, 0.17)


func _input(e: InputEvent) -> void:
	Pad.watch(e)
	if e is InputEventKey and e.pressed and not e.echo:
		var key := (e as InputEventKey).physical_keycode
		if key == KEY_M:
			AudioServer.set_bus_mute(0, not AudioServer.is_bus_mute(0))
			hud.say("sound off" if AudioServer.is_bus_mute(0) else "sound on")
		elif key == KEY_N:
			steady = not steady
			stark = 0
			hud.say("flash frames off, camera steady" if steady else "flash frames on")


func _physics_process(_d: float) -> void:
	ticks += 1
	if bot:
		bot.fill(pad)
	else:
		pad.read()
		if Input.is_action_just_pressed("restart"):
			restart()
	hours.tick()
	if trace and ticks % 300 == 0:
		note("is at %.2f, %.2f in room %d" % [hero.pos.x - level.rooms[here].at.x, hero.pos.y - level.rooms[here].at.y, here])
		for m in mobs:
			note("%s waits at %.1f, %.1f, %s, threat %.1f" % [m.kind, m.pos.x, m.pos.y, m.state, m.threat])
	kick_v += -kick_at * 0.30 - kick_v * 0.30
	kick_at += kick_v
	hurt_flash = maxf(hurt_flash - 0.045, 0.0)
	stark = maxi(stark - 1, 0)
	if frozen <= 0:
		_hush()
	stark_wait = maxi(stark_wait - 1, 0)
	zoom_last = zoom
	if frozen <= 0:
		zoom += (1.0 - zoom) * 0.085
	if ending > 0:
		ending -= 1
		if ending == 34:
			hud.close_iris()
		if ending == 0:
			restart()
	if frozen > 0:
		frozen -= 1
		fx.tick()
		gore.tick()
		hero.remember_only()
		acc = 1.0
		return
	var rate := 1.0
	if slow_left > 0:
		slow_left -= 1
		rate = slow_rate
	acc += rate
	if acc < 0.9999:
		hero.remember_only()
		return
	acc = minf(acc - 1.0, 0.99)
	fx.tick()
	gore.tick()
	_world_tick()


func _world_tick() -> void:
	cam_last = cam
	hero.last = hero.pos
	for m in mobs:
		m.last = m.pos
	hero.tick()
	if calm and (pad.attack or absf(hero.pos.x - level.rooms[0].begin().x) > 1.5):
		calm = false
	if level.room_at(hero.pos.x) != here:
		_enter(level.room_at(hero.pos.x))
	if not due.is_empty() and ticks % 4 == 0:
		_next_due()
	for m in mobs:
		if m.waiting:
			_reveal(m)
		elif not m.dead and awake(m):
			m.tick()
	for s in shots_in_air.duplicate():
		s.tick()
	shots_in_air = shots_in_air.filter(func(s: Shot) -> bool: return not s.is_queued_for_deletion())
	if trace:
		for b: Body in [hero] + mobs:
			if b == hero and (hero.pos.y - cam.y < 2.5 or hero.pos.y - cam.y > HIGH - 0.6):
				note("OUT OF THE PICTURE: hero at %.1f of %.0f, in room %d" % [hero.pos.y - cam.y, HIGH, here])
			if level.solid(int(floorf(b.pos.x)), int(floorf(b.pos.y - 0.5))):
				note("INSIDE THE GROUND: %s at %.2f, %.2f in room %d" % ["hero" if b == hero else (b as Mob).kind, b.pos.x - level.rooms[here].at.x, b.pos.y - level.rooms[here].at.y, here])
	fx.body_tick()
	gore.body_tick()
	birds.tick(hero, Rect2(cam, view))
	_open_cuts()
	_spread()
	for m in mobs:
		if m.dead:
			m.queue_free()
	mobs = mobs.filter(func(m: Mob) -> bool: return not m.dead)
	var goal := _cam_goal()
	cam.x += (goal.x - cam.x) * 0.085
	climb += (goal.y - cam.y) * 0.022 - climb * 0.297          # like a spring that never swings past: it starts and stops softly
	cam.y += climb
	var desk := clock_desk()
	if left_in(here) == 0:
		clear_time += 1
		if clear_time % 60 == 1 and desk != Vector2.INF:
			Sfx.play("tick", -9.0 if clear_time % 120 == 1 else -11.0, 1.0 if clear_time % 120 == 1 else 0.86)
	var falls := scenery.mixed("rain", 0.0, hours.blend())
	Sfx.rain(falls)
	gore.stains.rinse(falls / 45.0)                            # in the rain a pool is washed away within two minutes
	clock_near = clear_time > 70 and absf(hero.pos.x - desk.x) < 2.6 and absf(hero.pos.y - desk.y) < 1.0
	clock_time = lerpf(clock_time, clock_goal, 0.055)
	if (clock_near and pad.use and ending == 0) or ticks == turn_at:
		turn_clock()
	if hero.grounded:
		ground_y = hero.pos.y


## The hero comes into another room. Two more are always ready ahead.
func _enter(i: int) -> void:
	here = i
	clear_time = 0
	fought = left_in(i) > 0
	note("enters room %d, %s" % [i, level.rooms[i].name])
	while level.rooms.size() < i + 3 and _add_room():
		pass
	if i > farthest:
		farthest = i
		best = maxi(best, i)
		if i % Run.PART == 0:
			_next_part(level.rooms[i])
	for m in mobs:                                        # nobody comes back from that far behind
		if m.room < i - 2:
			m.queue_free()
	mobs = mobs.filter(func(m: Mob) -> bool: return m.room >= i - 2)
	birds.forget(level.rooms[maxi(i - 2, 0)].at.x)
	gore.forget(level.rooms[maxi(i - 2, 0)].at.x)


## Every few rooms the light changes. The new one spreads from the gate she has just come through, and gives her strength back.
func _next_part(r: Room) -> void:
	hour += 1
	_rest()
	clock_face = r.out(0.0, r.left - 2.0)
	fx.rays(hero.pos + Vector2(0, -1.0), 2.0)
	kick(Vector2(0, 0.10))
	Sfx.play("breach", -4.0, 0.7)
	hours.turn_to(hour - 1, clock_face)
	_set_clock_on()
	hud.show_hour(false)


func _rest() -> void:
	hero.hp = hero.hp_max
	hero.rally = hero.hp
	hero.flasks = 2


func _set_clock_on() -> void:
	clock_goal = hours.time()
	while clock_goal < clock_time + 1.0:
		clock_goal += 12.0


func awake(m: Mob) -> bool:
	return m.room == here or absf(m.pos.x - hero.pos.x) < AWAKE


## How many of the enemies of a room are still alive.
func left_in(i: int) -> int:
	var n := 0
	for m in mobs:
		n += 1 if m.room == i and not m.dead else 0
	return n


## Where the station clock is turned, if there is one in this room.
func clock_desk() -> Vector2:
	var r := level.rooms[here]
	return r.out(r.data.dial[0], r.data.dial[1]) if r.data.has("dial") else Vector2.INF


func turn_clock() -> void:
	note("turns the clock")
	clock_face = scenery.clock_middle()
	hour += 1
	turns += 1
	_rest()
	fx.rays(clock_face, 3.4)
	kick(Vector2(0, 0.2))
	Sfx.play("breach", -2.0, 0.7)
	hours.turn_to(hour - 1, clock_face, true)
	_set_clock_on()
	hud.show_hour(true)
	clear_time = 0
	cleared.erase(here)
	for e: Dictionary in run.foes(level.rooms[here], here, turns):
		due.push_front([here, e])
		_next_due(true)
	birds.settle(level.rooms[here], hero.pos)


func _reveal(m: Mob) -> void:
	if hours.radius() < m.middle().distance_to(clock_face) and hours.t < Hours.TICKS:
		return
	m.waiting = false
	m.visible = true
	fx.ring(m.middle(), 1.5, Fx.FOAM, 0.9, 14)
	fx.rays(m.middle(), 0.9)


## Bodies of the same kind shoulder each other apart so a pack never becomes one silhouette.
func _spread() -> void:
	for i in mobs.size():
		for k in range(i + 1, mobs.size()):
			var a := mobs[i]
			var b := mobs[k]
			if a.flies == b.flies and absf(a.pos.y - b.pos.y) < 1.0 and absf(a.pos.x - b.pos.x) < 1.1:
				var s := 0.012 * (1.0 if a.pos.x >= b.pos.x else -1.0)
				a.bump.x += s
				b.bump.x -= s
	# The hero and a walker lean off each other too, so a fight stays two silhouettes. Dodging still passes through.
	if hero.state in [Hero.S.DODGE, Hero.S.MANTLE, Hero.S.SLAM, Hero.S.DEAD] or hero.passing():
		return
	for m in mobs:
		if m.waiting or m.dead or not m.grounded or absf(m.pos.y - hero.pos.y) > 1.6:
			continue
		var d := hero.pos.x - m.pos.x
		var room_left := absf(d) - (0.62 + m.half)
		if room_left < 0.0:
			var s := (1.0 if d >= 0.0 else -1.0) * minf(-room_left * 0.10, 0.05)
			hero.step_x(s)
			m.step_x(-s * (0.0 if m.armoured() else 0.8 / m.heavy))


func _fit() -> void:
	var win := get_window()
	var shape := clampf(float(win.size.x) / maxf(win.size.y, 1.0), 16.0 / 9.0, WIDEST)
	win.content_scale_size = Vector2i(roundi(1080.0 * shape), 1080)
	view = Vector2(HIGH * win.content_scale_size.x / 1080.0, HIGH)


## The sheet of the characters has exactly as many pixels as the window, so its ink stays sharp. For a window smaller than full HD it is
## drawn larger and then reduced in one clean step (stage.gdshader): lines about a pixel wide would break into blocks otherwise.
func _fit_stage() -> void:
	var win := get_viewport().get_visible_rect().size * get_viewport().get_stretch_transform().get_scale()     # real pixels: the size of the viewport's own texture is only right at full HD
	var px := Vector2i((win * clampf(1080.0 / maxf(win.y, 1.0), 1.0, 2.0)).round())
	if stage.size != px and px.x > 0:
		stage.size = px
	var want := Vector2i((view * C).round())
	if stage.size_2d_override != want:
		stage.size_2d_override = want


func _cam_goal() -> Vector2:
	lead = lerpf(lead, hero.dir * 1.9 + clampf((hero.pos.x - hero.last.x) * 9.0, -1.7, 1.7), 0.045)
	var ends := level.limits(hero.pos.x)
	var y := ground_y
	falling = lerpf(falling, maxf(hero.vel.y, 0.0) if hero.pos.y > ground_y + 0.2 and not hero.grounded else 0.0, 0.20)
	gaze = gaze + 1 if pad.y > 0.5 and hero.grounded and absf(hero.pos.x - hero.last.x) < 0.01 else 0
	if hero.pos.y > ground_y:
		y = hero.pos.y
	elif hero.pos.y < ground_y - 4.2:
		y = hero.pos.y + 4.2
	y += falling * 19.0
	if gaze > 16:
		y += 4.5
	return Vector2(clampf(hero.pos.x + lead - view.x * 0.5, 0.0, level.w - view.x),
		clampf(y - FEET * HIGH, ends.x, ends.y - HIGH))


func _save_shots() -> void:
	if shots.is_empty():
		return
	RenderingServer.render_loop_enabled = ticks >= shots[0] - 1      # nothing is drawn between shots, so captures are quick
	if ticks < shots[0]:
		return
	var n: int = shots.pop_front()
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%05d.png" % [shot_dir, n])
	if shots.is_empty():
		get_tree().quit()


func _film() -> void:
	if film.x < 0 or ticks < film.x - 1:
		return
	RenderingServer.render_loop_enabled = true
	var n := ticks
	if n < film.x:
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%05d.jpg" % [film_dir, n], 0.96)
	if n >= film.y:
		get_tree().quit()


func _process(delta: float) -> void:
	_save_shots()
	_film()
	_fit_stage()
	smooth.frame()
	if smooth.fresh > 0 and not smooth.done:
		hud.iris = 0.0
	var rate := slow_rate if slow_left > 0 else 1.0
	var part := Engine.get_physics_interpolation_fraction()
	var alpha := 1.0 if frozen > 0 else clampf(acc + part * rate, 0.0, 1.0)
	hero.place(alpha)
	for m in mobs:
		if awake(m):
			m.place(alpha)
	for s in shots_in_air:
		s.place(alpha)
	var k := lerpf(zoom_last, zoom, part)
	var at := cam_last.lerp(cam, alpha) + kick_at
	var seen := view / k
	at = focus - (focus - at) / k                     # the focus of a punch stays where it is on screen
	world.scale = Vector2.ONE * k
	world.position = -at * C * k
	scenery.set_clock(clock_time, 1.0 if left_in(here) == 0 else 0.0)
	scenery.look(at, seen, delta * (0.0 if frozen > 0 else rate), hours.blend())
	scenery.stark(0 if stark <= 0 else (2 if stark > stark_dark else 1))
	scenery.hush(hush)
	hours.advance(at, 1080.0 / seen.y)
	actors.modulate = hours.tint()
	birds.modulate = actors.modulate
	birds.show_at(alpha, Rect2(at, seen))
	gore.show_at(alpha, part if frozen > 0 else alpha, at + seen * 0.5, actors.modulate, stage, world)
	shade.queue_redraw()
	fx.queue_redraw()


## Where a point of the level is on the screen, in the pixels the HUD is drawn in.
func on_screen(p: Vector2) -> Vector2:
	return (p * C * world.scale + world.position) * (1080.0 / (HIGH * C))


func _draw_shadows() -> void:
	gore.shadows(shade)
	_shadow(hero.position, hero.pos, 0.60)
	for m in mobs:
		if not m.waiting and awake(m):
			_shadow(m.position, m.pos, m.shadow)


## A flat dark ellipse right under the feet; it shrinks as the body rises.
func _shadow(at: Vector2, p: Vector2, wide: float) -> void:
	var f := level.floor_below(p.x, p.y - 0.05)
	var k := clampf(1.0 - (f - p.y) / 6.0, 0.0, 1.0)
	if k <= 0.0:
		return
	shade.draw_set_transform(Vector2(at.x, f * C + 1.0), 0.0, Vector2(1.0, 0.13))
	shade.draw_circle(Vector2.ZERO, wide * (0.5 + 0.5 * k) * C, Color(0.055, 0.105, 0.095, 0.62 * k), true, -1.0, true)
	shade.draw_set_transform(Vector2.ZERO)


# ------------------------------------------------------------------ fighting
## Hits every enemy touching the box once. angle: the way the blade travels, in degrees. Returns how many were hit this tick.
func strike(area: Rect2, power: float, dir: float, push: float, done: Dictionary, angle := 0.0, crit := false, big := false) -> int:
	var n := 0
	gore.stir(area, dir)
	for m in mobs:
		if m.dead or m.waiting or done.has(m) or not area.intersects(m.box()):
			continue
		done[m] = true
		if m.take(power * rng.randf_range(0.92, 1.08), dir, push, deg_to_rad(angle), crit, big):
			n += 1
			hero.won(false, power)
	if n > 0:
		birds.scare(area.get_center(), 5.5)
		kick(Vector2.from_angle(deg_to_rad(angle)) * Vector2(dir if dir != 0.0 else 1.0, 1.0) * (0.11 if big else 0.05))
	return n


## Somebody has been cut through, but the cut only opens in a moment.
func cut_later(m: Mob, wait: int, power: float, way: float) -> void:
	m.held = wait + 2
	cuts.append([m, wait, power, way])


func _open_cuts() -> void:
	for c: Array in cuts:
		c[1] -= 1
		if c[1] > 0 or not is_instance_valid(c[0]) or not (c[0] as Mob).alive():
			continue
		var m: Mob = c[0]
		var at := m.middle() + Vector2(0, -0.12)
		m.held = 0
		m.sure = true
		note("%s is cut through" % m.kind)
		m.take(c[2], c[3], 0.12, deg_to_rad(-9.0), true, true)
		m.sure = false
		m.spent = true
		hero.won(false, c[2])
		fx.open_cut(at, Vector2(c[3], -0.16).angle())
		freeze(11)
		impact(4, true, 2)
		punch(0.11, at)
		kick(Vector2(c[3] * 0.13, 0.03))
		Sfx.play("sever", -1.0)
	cuts = cuts.filter(func(c: Array) -> bool: return c[1] > 0)


func raining() -> bool:
	return scenery.mixed("rain", 0.0, hours.blend()) > 0.3


## Is there anybody near who means trouble?
func close_by(at: Vector2, far: float) -> bool:
	for m in mobs:
		if m.alive() and not m.waiting and m.aware() and m.pos.distance_to(at) < far:
			return true
	return false


## Arrows and hooks can be struck out of the air, for as long as the blade is moving.
func swat(area: Rect2, dir: float) -> void:
	for s: Shot in shots_in_air:
		if area.grow(0.25).intersects(s.box()):
			s.parry(dir)


## The floor shakes, less the further away it happens.
func shudder(at: Vector2, amount: float) -> void:
	kick(Vector2(0, amount * clampf(1.2 - hero.pos.distance_to(at) / 12.0, 0.0, 1.0)))


func gap_ahead(from: Vector2, dir: float) -> float:
	var best := 99.0
	for m in mobs:
		if m.waiting:
			continue
		var d := (m.pos.x - from.x) * dir - m.half
		if d > -0.4 and d < best and absf(m.pos.y - from.y) < 2.2:
			best = d
	return best


func inside_mob(b: Rect2) -> bool:
	for m in mobs:
		if not m.waiting and m.box().grow(-0.1).intersects(b):
			return true
	return false


## Neighbours hold back, so a pack takes turns instead of swinging together.
func stagger_pack(who: Mob, wait: int) -> void:
	for m in mobs:
		if m != who and m.pos.distance_to(who.pos) < 9.0:
			m.cooldown = maxi(m.cooldown, wait if m.kind == who.kind else wait / 2)


func note(what: String) -> void:
	if trace:
		print("%5d  %5.1fs  hour %d  life %3d  x %4.1f  left %d  %s" % [ticks, ticks / 60.0, hour, int(hero.hp), hero.pos.x, left_in(here), what])


func mob_died(m: Mob) -> void:
	note("%s dies" % m.kind)
	hero.won(true, 0.0)
	var last := m.room == here and left_in(here) == 0
	freeze(13 if last else 7)
	kick(Vector2(0, 0.10))
	punch(0.10 if last else 0.045, m.middle())
	if last:
		impact(4)
		slow(40, 0.22)
		if not cleared.has(here):                         # whoever fights gets a drink back
			cleared[here] = hero.flasks < 2
			hero.flasks = mini(hero.flasks + 1, 2)


func hero_died() -> void:
	note("hero dies")
	slow(60, 0.30)
	impact(4)
	punch(0.12, hero.pos + Vector2(0, -1.0))
	ending = 170
	Sfx.play("die", -2.0, 0.7)


func restart() -> void:
	hour = 1
	hours.jump_to(0)
	start()
