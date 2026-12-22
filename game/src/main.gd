extends Node2D
## Runs the room: the clock (hit stop, slow motion), the camera, who hits whom, and the hour that repeats.

const VIEW := Vector2(26.6667, 15.0)  ## the view the room is composed for, in cells
const WIDEST := 2560.0 / 1080.0       ## the widest window the painting still fills
const FEET := 0.70              ## the floor sits this far down the screen; the scenery is composed around it
const C := Art.CELL
const SUN_AT := Vector2(16.2, 6.11)   ## the hole in the dead sun, in cells of its own layer

var rng := RandomNumberGenerator.new()
var room := Room.new()
var actors := Node2D.new()
var shade := Node2D.new()
var fx := Fx.new()
var air := Air.new()
var shafts := Shafts.new()
var hud := Hud.new()
var hero := Hero.new()
var dial := Dial.new()
var hours := Hours.new()
var mist := Mist.new()
var glows: Array[Glow] = []
var mobs: Array[Mob] = []
var pad := Pad.new()
var bot: Bot

var view := VIEW                ## what the window shows: always 15 high, and wider in a wide window
var cam := Vector2.ZERO
var cam_last := Vector2.ZERO
var ground_y := 0.0
var lead := 0.0
var kick_at := Vector2.ZERO
var kick_v := Vector2.ZERO

var frozen := 0
var slow_left := 0
var slow_rate := 1.0
var acc := 0.0
var hurt_flash := 0.0
var hour := 1
var ending := 0
var clear_time := 0
var ticks := 0
var calm := true                 ## nobody notices the hero until the player makes a first move
var shots: Array[int] = []
var shot_dir := ""
var film := Vector2i(-1, -1)
var trace := false              ## print what happens, for checking balance without a screen
var turn_at := -1               ## for captures: turn the dial at this tick
var start_at := Vector2.ZERO    ## for captures: begin somewhere else
var film_dir := ""


func _ready() -> void:
	Pad.register()
	_fit()
	get_window().size_changed.connect(_fit)
	rng.seed = 12
	fx.rng.seed = 5
	room.paint = hours.paint
	room.open("noon_grave_01", "noon_grave")
	fx.room = room
	fx.hours = hours
	mist.hours = hours
	for n in ["sky", "sun", "far", "mid", "near", "play"]:
		if n == "near":
			add_child(shafts)
		if n == "play":
			add_child(mist)
		add_child(room.layers[n])
		if n == "sun" or room.lamps.has(n):
			var g := Glow.new()
			g.room = room
			g.layer = n
			g.hours = hours
			if n == "sun":
				g.spots = [[SUN_AT, 1.35, "sun", "sun_k"]]
			glows.append(g)
			add_child(g)
	dial.at = Vector2(room.data.dial[0], room.data.dial[1])
	dial.material = hours.paint
	add_child(dial)
	add_child(shade)
	shade.draw.connect(_draw_shadows)
	shade.material = hours.paint          # shadows change colour with the hour, like the stone they fall on
	add_child(fx.trail)
	add_child(actors)
	add_child(room.over)
	add_child(fx)
	add_child(air)
	add_child(room.layers["front"])
	add_child(hours)
	var top := CanvasLayer.new()
	top.add_child(hud)
	add_child(top)
	hud.game = self
	hero.game = self
	hero.room = room
	hero.pad = pad
	actors.add_child(hero)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bot"):
			bot = Bot.new()
			bot.game = self
			bot.script_name = a.get_slice("=", 1) if "=" in a else "play"
		if a.begins_with("--hour="):          # --hour=3   start at a later hour
			hour = int(a.get_slice("=", 1))
			hours.jump_to(hour - 1)
		if a == "--bare":                     # no words or bars, for cover art
			hud.visible = false
		if a == "--touch":                    # the web page adds this on phones; it brings its own buttons
			Pad.holding = "touch"
		if a == "--trace":
			trace = true
		if a.begins_with("--turn="):
			turn_at = int(a.get_slice("=", 1))
		if a.begins_with("--at="):
			start_at = Vector2(float(a.get_slice("=", 1).get_slice(",", 0)), float(a.get_slice(",", 1)))
		if a.begins_with("--shots="):         # --shots=folder:90,150,240   saves those frames, then quits
			var part := a.trim_prefix("--shots=").rsplit(":", true, 1)
			shot_dir = part[0]
			for n in part[1].split(","):
				shots.append(int(n))
		if a.begins_with("--film="):          # --film=folder:120-480   saves every frame in that span as JPG, then quits
			var part := a.trim_prefix("--film=").rsplit(":", true, 1)
			film_dir = part[0]
			film = Vector2i(int(part[1].get_slice("-", 0)), int(part[1].get_slice("-", 1)))
			RenderingServer.render_loop_enabled = false
	start()
	Sfx.music()


func start() -> void:
	for m in mobs:
		m.queue_free()
	mobs.clear()
	hero.spawn(Vector2(room.data.spawn[0], room.data.spawn[1]))
	if start_at != Vector2.ZERO:
		hero.spawn(start_at)
	populate()
	calm = start_at == Vector2.ZERO
	ground_y = hero.pos.y
	lead = 0.0
	cam = _cam_goal()
	cam_last = cam
	frozen = 0
	slow_left = 0
	ending = 0
	hud.open_iris()


## later: they stay unseen until the new light reaches them.
func populate(later := false) -> void:
	var list: Array = room.data.enemies.duplicate()
	if hour > 1:
		list.append({"kind": "wisp", "x": 17, "y": 9})
	if hour > 2:
		list.append({"kind": "zealot", "x": 34, "y": 17})
	for e: Dictionary in list:
		var m: Mob = Wisp.new() if e.kind == "wisp" else Zealot.new()
		m.game = self
		m.room = room
		m.hero = hero
		m.pos = Vector2(e.x + 0.5, e.y)
		m.last = m.pos
		m.home = m.pos
		m.fall_from = m.pos.y
		m.dir = -1.0
		var k := 1.0 + 0.12 * (hour - 1)
		m.power = 1.0 + 0.18 * (hour - 1)
		m.hp *= k
		m.hp_max *= k
		m.hp_shown = m.hp
		m.waiting = later
		m.visible = not later
		mobs.append(m)
		actors.add_child(m)
		actors.move_child(m, 0)
	clear_time = 0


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
	kick_v += v


func _input(e: InputEvent) -> void:
	Pad.watch(e)
	if e is InputEventKey and e.pressed and not e.echo and (e as InputEventKey).physical_keycode == KEY_M:
		AudioServer.set_bus_mute(0, not AudioServer.is_bus_mute(0))


func _physics_process(_d: float) -> void:
	ticks += 1
	if bot:
		bot.fill(pad)
	else:
		pad.read()
		if Input.is_action_just_pressed("restart"):
			restart()
	fx.tick()
	hours.tick()
	if trace and ticks % 300 == 0:
		for m in mobs:
			note("%s waits at %.1f, %.1f, %s, threat %.1f" % [m.kind, m.pos.x, m.pos.y, m.state, m.threat])
	kick_v += -kick_at * 0.30 - kick_v * 0.30
	kick_at += kick_v
	hurt_flash = maxf(hurt_flash - 0.045, 0.0)
	if ending > 0:
		ending -= 1
		if ending == 34:
			hud.close_iris()
		if ending == 0:
			start()
	if frozen > 0:
		frozen -= 1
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
	_world_tick()


func _world_tick() -> void:
	cam_last = cam
	hero.last = hero.pos
	for m in mobs:
		m.last = m.pos
	hero.tick()
	if calm and (pad.attack or absf(hero.pos.x - float(room.data.spawn[0])) > 1.5):
		calm = false
	for m in mobs:
		if m.waiting:
			_reveal(m)
		elif not m.dead:
			m.tick()
	_spread()
	for m in mobs:
		if m.dead:
			m.queue_free()
	mobs = mobs.filter(func(m: Mob) -> bool: return not m.dead)
	var goal := _cam_goal()
	cam.x += (goal.x - cam.x) * 0.085
	cam.y += (goal.y - cam.y) * 0.075
	if mobs.is_empty():
		clear_time += 1
	dial.lit = mobs.is_empty()
	dial.near = mobs.is_empty() and absf(hero.pos.x - dial.at.x) < 3.2 and absf(hero.pos.y - dial.at.y) < 1.0
	if (dial.near and pad.use and ending == 0) or ticks == turn_at:
		note("turns the dial")
		dial.turn()
		hour += 1
		hero.hp = hero.hp_max
		hero.flasks = 2
		fx.rays(dial.at + Dial.HUB, 4.0)
		kick(Vector2(0, 0.2))
		Sfx.play("breach", -2.0, 0.7)
		hours.turn_to(hour - 1, (dial.at + Dial.HUB) * C)
		populate(true)
	if hero.grounded:
		ground_y = hero.pos.y


func _reveal(m: Mob) -> void:
	if hours.radius() < m.middle().distance_to(dial.at + Dial.HUB) * C and hours.t < Hours.TICKS:
		return
	m.waiting = false
	m.visible = true
	fx.splat(m.middle(), 0.6, 9, m.blood, 0.10)
	fx.splat(m.middle(), -0.6, 9, m.blood, 0.10)
	fx.ring(m.middle(), 1.3, Art.GOLD, 0.9, 12)


## Bodies of the same kind shoulder each other apart so a pack never becomes one silhouette.
func _spread() -> void:
	for i in mobs.size():
		for k in range(i + 1, mobs.size()):
			var a := mobs[i]
			var b := mobs[k]
			if a.kind == b.kind and absf(a.pos.y - b.pos.y) < 1.0 and absf(a.pos.x - b.pos.x) < 1.1:
				var s := 0.012 * (1.0 if a.pos.x >= b.pos.x else -1.0)
				a.bump.x += s
				b.bump.x -= s
	# The hero and a walker lean off each other too, so a fight stays two silhouettes. Dodging still passes through.
	if hero.state in [Hero.S.DODGE, Hero.S.MANTLE, Hero.S.SLAM, Hero.S.DEAD]:
		return
	for m in mobs:
		if m.waiting or m.dead or not m.grounded or absf(m.pos.y - hero.pos.y) > 1.6:
			continue
		var d := hero.pos.x - m.pos.x
		var room_left := absf(d) - 1.05
		if room_left < 0.0:
			var s := (1.0 if d >= 0.0 else -1.0) * minf(-room_left * 0.10, 0.05)
			hero.step_x(s)
			m.step_x(-s * (0.0 if m.armoured() else 0.8))


## A wide window shows more of the room instead of black bars.
func _fit() -> void:
	var win := get_window()
	var shape := clampf(float(win.size.x) / maxf(win.size.y, 1.0), 16.0 / 9.0, WIDEST)
	win.content_scale_size = Vector2i(roundi(1080.0 * shape), 1080)
	view.x = win.content_scale_size.x / C
	air.wide = view.x
	mist.wide = view.x


func _cam_goal() -> Vector2:
	lead = lerpf(lead, hero.dir * 2.2 + clampf((hero.pos.x - hero.last.x) * 8.0, -1.6, 1.6), 0.045)
	var y := ground_y
	if hero.pos.y > ground_y:
		y = hero.pos.y
	elif hero.pos.y < ground_y - 4.6:
		y = hero.pos.y + 4.6
	return Vector2(clampf(hero.pos.x + lead - view.x * 0.5, 0.0, room.w - view.x),
		clampf(y - FEET * VIEW.y, 0.0, float(room.data.get("cam_bottom", room.h)) - VIEW.y))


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
	var rate := slow_rate if slow_left > 0 else 1.0
	var alpha := 1.0 if frozen > 0 else clampf(acc + Engine.get_physics_interpolation_fraction() * rate, 0.0, 1.0)
	hero.place(alpha)
	for m in mobs:
		m.place(alpha)
	var at := cam_last.lerp(cam, alpha) + kick_at
	var past := (view.x - VIEW.x) * 0.5
	room.scroll_to(at, past)
	var here := -at * C
	for n: Node2D in [actors, fx, fx.trail, shade, dial]:
		n.position = here
	for g in glows:
		g.position = (room.layers[g.layer] as Node2D).position
	hours.advance(here)
	actors.modulate = hours.mixed("tint")
	mist.advance(delta, ground_y - at.y)
	room.clear_view(Rect2(hero.position + here + Vector2(-34, -160), Vector2(68, 170)), delta)
	room.animate(delta)
	shafts.at = SUN_AT + Vector2(past * 0.95, 0) - at * Vector2(0.05, 0.04)
	shafts.col = hours.mixed("ray")
	shafts.advance(delta)
	air.advance(delta, at)
	shade.queue_redraw()


func _draw_shadows() -> void:
	_shadow(hero.position, hero.pos, 0.62)
	for m in mobs:
		if not m.waiting:
			_shadow(m.position, m.pos, 0.80 if m.kind == "zealot" else 0.45)


func _shadow(at: Vector2, p: Vector2, wide: float) -> void:
	var f := room.floor_below(p.x, p.y - 0.05)
	var k := clampf(1.0 - (f - p.y) / 6.0, 0.0, 1.0)
	if k <= 0.0:
		return
	shade.draw_set_transform(Vector2(at.x, f * C - 1.0), 0.0, Vector2(1.0, 0.17))
	shade.draw_circle(Vector2.ZERO, wide * (0.55 + 0.45 * k) * C, Color(0.12, 0.27, 0.36, 0.55 * k), true, -1.0, true)
	shade.draw_set_transform(Vector2.ZERO)


# ------------------------------------------------------------------ fighting
## Hits every enemy touching the box once. Returns how many were hit this tick.
func strike(area: Rect2, power: float, dir: float, push: float, done: Dictionary, crit := false, big := false) -> int:
	var n := 0
	for m in mobs:
		if m.dead or m.waiting or done.has(m) or not area.intersects(m.box()):
			continue
		done[m] = true
		n += 1
		m.take(power * rng.randf_range(0.92, 1.08), dir, push, crit, big)
	if n > 0:
		kick(Vector2(dir * (0.10 if big else 0.045), 0.02))
	return n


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


## Neighbours of the same kind hold back, so a pack takes turns instead of swinging together.
func stagger_pack(who: Mob, wait: int) -> void:
	for m in mobs:
		if m != who and m.kind == who.kind and m.pos.distance_to(who.pos) < 25.0:
			m.cooldown = maxi(m.cooldown, wait)


func note(what: String) -> void:
	if trace:
		print("%5d  %5.1fs  hour %d  life %3d  x %4.1f  left %d  %s" % [ticks, ticks / 60.0, hour, int(hero.hp), hero.pos.x, mobs.filter(func(q: Mob) -> bool: return not q.dead).size(), what])


func mob_died(_m: Mob) -> void:
	note("%s dies" % _m.kind)
	freeze(6)
	kick(Vector2(0, 0.10))
	if mobs.filter(func(q: Mob) -> bool: return not q.dead).is_empty():
		slow(34, 0.25)
		freeze(12)


func hero_died() -> void:
	note("hero dies")
	slow(60, 0.30)
	ending = 170
	Sfx.play("die", -2.0, 0.7)


func restart() -> void:
	hour = 1
	hours.jump_to(0)
	start()
