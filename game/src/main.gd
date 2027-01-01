extends Node2D
## Runs the game: time (hit stop, slow motion), the camera, who hits whom, and the run from room to room.
## The rooms are real places (Scenery). Everybody in them is drawn flat on one sheet that stands where the hero runs (stage).

const HIGH := 13.0                    ## the picture always shows this many cells from top to bottom
const WIDEST := 2560.0 / 1080.0       ## a wide window shows more of the room, up to here
const FEET := 0.76                    ## the floor sits this far down the picture
const C := Art.CELL
const EASES := 16.0                   ## ticks in which the picture sets off softly after her when she has changed places with somebody
const AWAKE := 30.0                   ## enemies of other rooms do nothing while the hero is further away than this
const NEAR_ROWS := 16.0               ## and those on another floor when that one is further away than this
const SHUT := 35                      ## so many ticks before a new run the picture begins to close
const APART := Hero.DODGE_TICKS + Hero.DODGE_WAIT      ## so many ticks lie between two of her rolls, and at least as many between the blows of two enemies
const AIR := 0.75                     ## and so many cells of air between the bodies of two who stand beside each other
const DEEPLY := 0.8                  ## nearer than that they are one picture: then they hurry
const INSIDE := 0.6                   ## nearer than this part of it somebody does not stand beside him but in him
const DEEP := 2.5                     ## who comes down in a lift's shaft so many rows below his own floor has fallen into it

var rng := RandomNumberGenerator.new()
var scenery := Scenery.new()
var level := Level.new()
var hers := Level.new()               ## the same ground with its lifts. Nobody but the hero takes them, so nobody else asks it
var bare := Level.new()               ## and without anything that comes and goes: for blood, splinters, birds
var walls: Array[Barrier] = []        ## the walls of light that are being called, stand or fall (wall.gd)
var behind := Node2D.new()            ## the half of each that reaches back, behind everybody,
var before := Node2D.new()            ## and the half before them
var lifts: Array[Lift] = []           ## all of them, room after room
var run := Run.new()
var stage := SubViewport.new()
var world := Node2D.new()
var actors := Node2D.new()
var people := People.new()             ## those who live on the train
var shade := Node2D.new()
var fx := Fx.new()
var marks := Marks.new()              ## what lies on the floor and says where it will hurt
var pictures := Decoy.Sheet.new()     ## people made of light, behind those who are really there
var gore := Gore.new()
var birds := Birds.new()
var leaves := Leaves.new()
var hud := Hud.new()
var hero := Hero.new()
var hours := Hours.new()
var mobs: Array[Mob] = []
var shots_in_air: Array[Shot] = []    ## arrows, hooks, waves
var cuts: Array = []                  ## cuts that have been made and have not opened yet: [who, ticks left, force, way, with what]
var pad := Pad.new()
var bot: Bot
var road: Road                        ## in a district: what there is to find
var cases: Cases                      ## the cases with a weapon in them: those of the road, or one of its own where a room hides one. Mostly there are none
var secrets: Array[Secret] = []       ## the hidden rooms of this run,
var dens: Array[Den] = []             ## those behind its low holes,
var lesson := Lesson.new()            ## and the signs over these: the move she needs there, and how she gets it
var train := Train.new()              ## the one at the end of it, if there is one,
var ride := Ride.new()                ## and what goes on in it while it takes her to the next
var drinks := Drinks.new()            ## what she has drunk there in this run,
var bar := Bar.new()                  ## and Nagi, who pours it

var view := Vector2(HIGH * 16.0 / 9.0, HIGH)
var wide_at := Vector2.INF
var near := 1.0                      ## films may stand closer (--near)
var cam := Vector2.ZERO               ## top left corner of the picture, in cells
var cam_last := Vector2.ZERO
var ground_y := 0.0
var held := -INF                     ## how far down the picture was at the edge of a deep hole: on the way into it, it does not come up again
var slope := 0.0                     ## how far the picture goes ahead of her on stairs, up or down
var lead := 0.0
var climb := 0.0                      ## the speed of the camera, up and down
var eases := 0.0                      ## she has gone to another place in one tick: for so many the picture still sets off softly after her (drinks/swap.gd)
var lifted := false                   ## a lift has taken her up, and the picture still looks ahead of her
var outside := 1.0                    ## how loud the rain is to her: under the roofs of a place with several floors it is softer
var falling := 0.0                    ## how fast she drops below the last floor: the picture goes ahead of her, so the landing is seen
var gaze := 0                         ## ticks she has stood still with down held: then the picture shows what lies below
var kick_at := Vector2.ZERO
var kick_v := Vector2.ZERO
var rattle_left := 0                 ## ticks it still shakes,
var rattle_from := 1                 ## out of so many,
var rattle_k := 0.0                  ## and how hard, in cells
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
var trigger := false                 ## the left trigger is down
var smooth: Smooth
var steady := false                  ## no flash frames and hardly any shaking; key N
var hush := 0.0                       ## how far the place has fallen back into the dark
var farthest := 0                     ## the last room of this run she has been in
var best := 0                         ## and of all runs since the game was opened
var cleared := {}                     ## the rooms with nobody left in them
var ending := 0
var goes_on := false                  ## the picture closes because she goes on: into the train, out of it, or on foot into another district
var to_open: Array = []               ## what of the next one has not been opened yet: [name, what the game calls it],
var looked := false                   ## and whether that has been found out
var beat := 0                         ## the ticks of the world: they stand still when it does
var striker: Mob                      ## whose turn it is to strike, or whose it was last
var lands := -APART                   ## the beat of the last blow, or of one that is on its way,
var lands_by: Mob                     ## and whose it is
var clear_time := 0
var fought := false                   ## there was somebody here to beat
var ticks := 0
var met := {}                         ## the kinds of whom she has seen a blow in this run (Mob.debut)
var calm := true                      ## nobody notices the hero until the player makes a first move
var here := 0                         ## the room the hero is in
var due: Array = []                   ## enemies of the rooms ahead that still have to be made, one at a time: [room, plan]

var shots: Array[int] = []
var shot_dir := ""
var film := Vector2i(-1, -1)
var film_dir := ""
var film_step := 1                   ## only every so many frames of it (--film=folder:120-480/3)
var trace := false                    ## print what happens, for checking balance without a screen
var start_at := Vector2.ZERO          ## for captures: begin somewhere else
var only: PackedStringArray = []      ## for captures: only these kinds of enemies
var stand: PackedStringArray = []     ## for captures: enemies next to her who only stand there
var fight: PackedStringArray = []     ## for captures: enemies next to her who begin at once
var seed_ := 0                        ## for captures: always the same run
var arms: PackedStringArray = []
var worked := 0                       ## for captures: what she begins with has been worked on so far: 1 for +, 2 for ++
var wealth := 0                       ## and in a district she begins with so much gold,
var sols := 0                         ## and so many sols
var thrown := 0                       ## the number the next run begins with, if it has been asked for already
var kept := Keep.new()                ## what stays when the game is shut, and the run she can go on with (docs/saving.md)
var fallen: Array[int] = []           ## those of this district who have fallen, by the number they were given when it was laid out: on going on they do not stand there again
var began := 0.0                      ## the column she stands in when the picture opens


func _ready() -> void:
	Pad.register()
	rng.seed = 12
	fx.rng.seed = 5
	smooth = Smooth.new(get_viewport())
	smooth.deep = scenery.deep
	add_child(scenery)
	scenery.level = level
	_read_args()
	kept.opens(self)
	Place.area = run.area()
	hours.open(Place.area)
	if not (run.layout or run.which or run.boards(false, false)):   # a district opens what its map needs when it is laid out, and so does the train
		for n in run.places():
			scenery.prepare(n)
		for q: Array in run.pieces():
			scenery.prepare(q[0], q[1])
	scenery.prepare_common()
	stage.transparent_bg = true
	stage.disable_3d = true
	stage.size_2d_override_stretch = true
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	stage.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(stage)
	stage.add_child(world)
	scenery.show_film(stage.get_texture())
	pictures.open(self)
	for n: Node2D in [shade, marks, fx.trail, birds, leaves, gore.behind, behind, people, bar, actors, before, fx, gore]:
		world.add_child(n)
	shade.draw.connect(_draw_shadows)
	shade.material = Pen.FLAT
	marks.game = self
	lesson.game = self
	scenery.add_child(lesson)
	fx.level = bare
	birds.level = bare
	leaves.level = bare
	gore.level = bare
	gore.fx = fx
	gore.rng.seed = 9
	scenery.show_stains(gore.stains.get_texture())
	fx.scenery = scenery
	scenery.day = hours
	var top := CanvasLayer.new()
	top.add_child(hud)
	add_child(top)
	hud.game = self
	train.game = self
	ride.game = self
	people.game = self
	drinks.game = self
	if run.layout or run.which or run.riding:
		road = Road.new()
		_with_cases(road)
		road.open()
	hero.game = self
	hero.level = hers
	hero.pad = pad
	actors.add_child(hero)
	bar.open_for(self)
	if Shop.begins(false) != hero.sword.name:
		hero.take_up(Shop.begins(false), true)
	for n in arms:
		hero.take_up(n, true)
	if hero.gun == null:
		hero.take_up(Shop.begins(true), true, false)                            # on her back from the start
	for a: Arm in [hero.sword, hero.gun]:
		a.plus = worked
	_fit()
	get_window().size_changed.connect(_fit, CONNECT_DEFERRED)     # not in the middle of it: the window would lay the picture out for the old shape, squeezed between black edges
	smooth.done = film.x >= 0 or not shots.is_empty() or OS.has_feature("movie")
	start(not kept.back.is_empty(), run.riding and not kept.back.is_empty())
	_warm_up()
	Sfx.music()


func _read_args() -> void:
	randomize()
	Shop.on = false
	Shop.tries = false
	for a in OS.get_cmdline_user_args():
		var what := a.get_slice("=", 1) if "=" in a else ""
		match a.get_slice("=", 0):
			"--bot":
				bot = Bot.new()
				bot.game = self
				bot.script_name = what if what else "play"
				seed_ = seed_ if seed_ else 1           # unless one is asked for, before it or after it
			"--hour": hours.told.x = float(what)            # --hour=18.5   the time it begins at
			"--weather": hours.told.y = float(what)         # --weather=1   always rain, 0 never
			"--still": hours.still = true                   # the time of day stands
			"--rooms": run.fixed = what.split(",")          # --rooms=station,yard   only these rooms, in this order
			"--stops":                                      # --stops=harbour,harbour~/towers,towers~   the rooms of several districts, one district after the other
				for q in what.split("/"):
					run.stops.append(q.split(","))
				run.visit(run.stop)
			"--ride": run.with_ride = what != "0"           # --ride=0   a train leads straight into the next district, without the way through it
			"--stop":                                       # --stop=1   begins with the second of them
				run.stop = int(what)
				if run.stops:
					run.visit(run.stop)
			"--plan":                                       # --plan=res://district/short.json,res://district/short_2.json   the first maps of every run, one behind the train of the other. After the last come those of --map, or these again
				if what.ends_with(".json"):                   # a number is a plan of the market (district/market.gd)
					run.by_hand = Array(what.split(",")).map(func(f: String) -> Dictionary: return Art.read_json(f))
					run.layout = run.by_hand[0]
			"--map": run.which = what                       # --map=new   a district with another map every time, or the number of one, or of several: 4,13,24
			"--route": run.route = Run.ROUTE if what == "all" else what.split(",")      # --route=harbour,village   the real run, but through these areas. all: as it is without this, for use together with --map or --first
			"--first": run.first = int(what)                # --first=30   the map of the very first run, one of those of --map
			"--legs":                                       # --legs=4   every run begins after so many trains: in the area that comes then, and everybody as strong as there. She has nothing but what --sword, --plus, --gold and --drinks say
				run.ahead = maxi(int(what), 0)
				run.legs = run.ahead
			"--earn": Moves.earn(what)                      # --earn=slide   she begins without this move, and gets it on her way
			"--area": run.asked = what                      # --area=harbour   everything in the colours of this area
			"--seed": seed_ = int(what)                     # --seed=7   always the same run
			"--sword", "--gun": arms.append(what)           # --sword=giant --gun=smg   what she carries from the start
			"--plus": worked = clampi(int(what), 0, 2)      # --plus=2   both of them have been worked on: 1 for +, 2 for ++
			"--look": Edge.look = clampi(int(what), -1, 2)  # --look=1   and all of them look like this then, 0 to 2
			"--gold": wealth = int(what)                    # --gold=900   in a district: so much gold she begins with
			"--sols": sols = int(what)                      # --sols=80    and so many sols
			"--shop": Shop.opens(what)                      # --shop=   Momo's shop as if nothing had been paid yet. --shop=flask_3,long,whip:20,plan:motor   these are hers, so much of this one is paid, and of that one she has only brought the plan. Nothing of it is kept
			"--drinks": drinks.first = Drinks.known(what)   # --drinks=pinwheel,hops   she has drunk these from the start of every run
			"--serve":                                      # --serve=pinwheel,chaser,double/hops   the tray of the first ride of a run is exactly this, that of the second the one behind the /
				for q in what.split("/"):
					drinks.told.append(Drinks.known(q))
			"--bar": drinks.all = what == "all"             # --bar=all   also those that only come later
			"--wide":                                       # --wide=64,43.3,8.6   the camera so far away, and what it looks at. With --near
				Scenery.away = float(what.get_slice(",", 0))
				wide_at = Vector2(float(what.get_slice(",", 1)), float(what.get_slice(",", 2)))
			"--near": near = float(what)                    # --near=1.3     a closer camera, for films
			"--bare": hud.visible = false                   # no words or bars, for cover art
			"--touch":                                      # the web page adds this on phones; it brings its own buttons
				Pad.holding = "touch"
				Art.phone = true
			"--calm": steady = true                         # the web page adds this when the system asks for less motion
			"--trace": trace = true
			"--finish":                                     # --finish=3    see what a weak machine would show, 0 to 3
				smooth.settle(int(what))
				smooth.fresh = 0
			"--at": start_at = Vector2(float(what.get_slice(",", 0)), float(what.get_slice(",", 1)))
			"--only": only = what.split(",")                # --only=tech,drone   or --only=none
			"--stand": stand = what.split(",")              # --stand=press:2.6,tech:-3   next to her, and they never strike
			"--fight": fight = what.split(",")              # --fight=tech:5,drone:-4   the same, but these come at her at once. --only=none keeps the others away
			"--shots":                                      # --shots=folder:90,150,240   saves those frames, then quits
				var part := what.rsplit(":", true, 1)
				shot_dir = part[0]
				for n in part[1].split(","):
					shots.append(int(n))
			"--film":                                       # --film=folder:120-480   saves every frame in that span as JPG, then quits. 120-480/3: every third
				var part := what.rsplit(":", true, 1)
				film_dir = part[0]
				film = Vector2i(int(part[1].get_slice("-", 0)), int(part[1].get_slice("-", 1).get_slice("/", 0)))
				film_step = maxi(int(part[1].get_slice("/", 1)), 1) if "/" in part[1] else 1
				RenderingServer.render_loop_enabled = false
	if run.route or not (run.fixed or run.stops or run.which or run.by_hand or run.its_own()):      # nothing else is asked for: the run as it is meant. The market in plain blocks has one of its own
		run.sets_out(run.route if run.route else Run.ROUTE)
		Shop.on = true                                         # only what Momo has built for her is there
		if not OS.get_cmdline_user_args().has("--earn="):    # --earn=   she has every move
			Moves.earn("slide")


## A program for the graphics card is built when something is first drawn with it, and the picture stands still for that moment.
## So everything that only appears later, such as the afterimages of a blow, is drawn once now, unseen, behind the closed iris.
func _warm_up() -> void:
	for m: Material in [Pen.FLAT, fx.trail.material, WhiteBird.LOOK]:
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
	scenery.warm_up()
	lesson.warm_up()
	if road:
		road.warm_up()


## Cases stand behind everybody, in front of what lies about.
func _with_cases(c: Cases) -> void:
	cases = c
	cases.game = self
	world.add_child(cases)
	world.move_child(cases, actors.get_index())


## A room that hides another one, or has one behind a low hole. In a run without a road the only cases there are stand in there.
func _hides(r: Room, dice: int) -> void:
	lesson.hangs(r)
	var den := not Den.hole_of(r).is_empty()
	if not r.data.has("secret") and not den:
		return
	if cases == null:
		_with_cases(Cases.new())
		cases.warm_up.call_deferred()                            # when she stands in the picture
	if cases != road:
		cases.rng.seed = dice + r.index
	if r.data.has("secret"):
		cases.hide_in(r, r.data.secret.find, true)
		secrets.append(Secret.new(self, r))
	if den:
		cases.hide_in(r, r.data.den.find)
		dens.append(Den.new(self, r))


## on: she comes into the next district and keeps what she carries. aboard: into the train that takes her there.
func start(on := false, aboard := false) -> void:
	for m in mobs:
		m.queue_free()
	mobs.clear()
	due.clear()
	fought = false
	for s in shots_in_air:
		s.queue_free()
	shots_in_air.clear()
	for w in walls:
		w.gone()
	walls.clear()
	striker = null
	lands = beat - APART
	cuts.clear()
	marks.wipe()
	pictures.clear()
	fx.clear()
	gore.clear()
	birds.birds.clear()
	leaves.leaves.clear()
	people.clear(not on)
	for q in secrets:
		q.leave()
	secrets.clear()
	for q in dens:
		q.leave()
	dens.clear()
	lesson.begin()
	if cases and cases != road:
		cases.empty()
	level.clear()
	hers.clear()
	bare.clear()
	lifts.clear()
	train.begin()
	if not (on and road):                                          # in a district the places of the whole run count (Road.enters)
		farthest = 0
	cleared.clear()
	fallen.clear()
	if not on:
		met.clear()
	for q: Array in to_open:                                       # asked for a new run in the dark between two districts
		scenery.prepare(q[0], q[1])
	to_open.clear()
	looked = false
	if not on:
		run.legs = run.ahead
		run.instead.clear()
		drinks.begins()
		drinks.ride = run.legs
	if run.route and run.area() != Place.area:                 # it has not been opened in the dark (_what_next)
		_comes_to(run.area())
		scenery.prepare_common()
	if run.boards(on, aboard):
		_build(0, on)
		ride.begin()
		drinks.boards()
	else:
		ride.over()
		var dice := next_dice(false)
		thrown = 0
		run.begin(dice)
		if seed_:
			hours.rng.seed = seed_
		if run.layout:
			_build(dice, on)
		while run.layout.is_empty() and level.rooms.size() < 3 and _add_room():
			pass
	kept.puts_back()
	bar.begin()
	Art.call_for(due.map(func(q: Array) -> String: return q[1].kind), true, true)
	while not due.is_empty() and (level.rooms[due[0][0]].step < 1.0 or kept.near(due[0][0])):      # in a district the others come while she is on her way
		_next_due()
	var at := kept.spot(level.rooms[0].begin() if start_at == Vector2.ZERO or on else start_at)
	if on and (run.riding or kept.back):                                       # she only goes on through the train: her life and her flasks are full again where she gets out
		hero.stand_at(at)
		hero.dir = 1.0
		hero.rally = hero.hp                                       # the fight is over, and so is what she could have won back in it. Hot Sake would carry her past the door before it opens
	else:
		hero.spawn(at)
	here = level.room_at(hero.pos)
	if cases:
		cases.enters(level.rooms[here])
	for s in stand + fight:
		var spot := hero.pos + Vector2(float(s.get_slice(":", 1)), 0)
		var kind := s.get_slice(":", 0)
		var m := make(kind, spot - Vector2(0, 3.5) if kind in Run.AIR else Vector2(spot.x, level.floor_below(spot.x, spot.y - 1.0)))
		m.dir = -signf(spot.x - hero.pos.x)
		m.meek = s in stand
		m.gold = 0 if m.meek else Gold.WORTH.get(kind, 0)
		m.sols = 0 if m.meek else Sols.WORTH.get(kind, 0)
		m.plan = road.sols.borne_by(kind) if road else ""
	clear_time = 0
	calm = start_at == Vector2.ZERO and fight.is_empty()
	began = hero.pos.x
	_picture_to_her()
	frozen = 0
	slow_left = 0
	ending = 0
	goes_on = false
	stark = 0
	hud.open_iris()
	if on and not run.riding:
		hud.show_arrival(Run.CALLED.get(Place.area, "") if run.stops or run.route else "DISTRICT %d" % (run.behind() + 1), kept.back.is_empty())
	kept.begins(on)


## All of a sudden she is somewhere else: the picture is there at once, as if it had never been anywhere else.
func _picture_to_her() -> void:
	ground_y = hero.pos.y
	lead = 0.0
	falling = 0.0
	slope = 0.0
	climb = 0.0
	lifted = false
	cam = _cam_goal()
	cam_last = cam
	zoom = 1.0
	zoom_last = 1.0


## She has come out of a teleporter.
func arrive() -> void:
	_enter(level.room_at(hero.pos))
	_picture_to_her()


## The number the next run begins with. Asked for beforehand it stays the same. on: she will have taken another train by then.
func next_dice(on: bool) -> int:
	if thrown == 0:
		thrown = seed_ + (run.legs + int(on)) * 7919 if seed_ else randi()
	return thrown


## Builds a whole district at once.
func _build(dice: int, on: bool) -> void:
	if not on and ticks > 0:                                   # a new run: she has what she began with
		for k in 2:
			var all: Array = Arm.GUNS if k == 1 else Arm.SWORDS
			var given := Array(arms).filter(func(n: String) -> bool: return n in all)
			hero.take_up(given[-1] if given else Shop.begins(k == 1), true, k == 0, worked)
	lifts = run.lay(level)
	if road:
		road.begin(dice, on)
	hers.follow(level)
	bare.follow(level, true)
	scenery.only_these(run.scenes(level), run.riding and road != null and run.area_after(run.legs + 1) == Place.area)      # in another area nothing of this one is needed again
	for r in level.rooms:
		people.settle(r)
	var order := run.in_order(level)
	for r: Room in order:
		birds.settle(r)
		leaves.settle(r)
		_hides(r, dice)
		for e: Dictionary in run.foes(r, run.far(r)):
			due.append([r.index, e])
	for k in due.size():
		due[k][1].no = k
	run.made_of = Keep.signs(level, due)


## Builds the next room of the run behind the last one. Returns whether there was one.
func _add_room() -> bool:
	var r := run.next()
	if r == null:
		return false
	level.add(r)
	lifts.append_array(r.set_lifts())
	hers.follow(level)
	bare.follow(level, true)
	var i := level.rooms.size() - 1
	birds.settle(r)
	people.settle(r)
	leaves.settle(r)
	_hides(r, run.rng.seed)
	for e: Dictionary in run.foes(r, i):
		due.append([i, e])
	Art.call_for(due.map(func(q: Array) -> String: return q[1].kind))
	return true


## Makes one enemy that is waiting to be made. Whose drawings are not there yet waits a little longer.
func _next_due() -> void:
	var one: Array = due.pop_front()
	var e: Dictionary = one[1]
	if not Art.here(e.kind):
		due.append(one)
		return
	if only.size() > 0 and not only.has(e.kind):
		return
	var at := level.rooms[one[0]].out(float(e.x) + 0.5, e.y)
	if not e.kind in Run.AIR:
		at.y = level.floor_below(at.x, at.y - 1.0)             # on stairs the floor lies between two rows
	var m := make(e.kind, at)
	if m == null:
		return
	m.room = one[0]
	m.no = e.get("no", -1)
	m.power = 1.0 + 0.18 * e.tier
	m.hp *= 1.0 + 0.12 * e.tier
	m.hp_max = m.hp
	m.hp_shown = m.hp
	m.dir = float(e.get("dir", -1))
	m.gold = Gold.WORTH.get(e.kind, 0)
	m.sols = Sols.WORTH.get(e.kind, 0) * (Sols.FURTHER if run.legs > 0 else 1)
	m.plan = road.sols.borne_by(e.kind) if road else ""
	m.news = e.kind in Art.FOES                             # the older ones have nothing to show
	if e.has("post"):
		m.set("post", level.rooms[one[0]].out(float(e.post) + 0.5, e.y).x)
	if e.has("stay"):
		m.set("roams", float(e.stay))
	for what: String in ["guards", "keeps"]:                 # from which to which column of his room
		if e.has(what):
			var ends := Vector2(level.rooms[one[0]].out(float(e[what][0]), 0.0).x, level.rooms[one[0]].out(float(e[what][1]), 0.0).x)
			m.stands_guard(ends) if what == "guards" else m.keeps_to(ends)


func make(kind: String, at: Vector2) -> Mob:
	var m: Mob = null
	if kind in Art.WHO + Art.FOES and kind != "hero":
		Art.call_for([] if Art.here(kind) else [kind], true)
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
		m.place(1.0)                                         # it sleeps until she is near, and nobody places a sleeper: it would hang in the first corner of the level
	return m


# ------------------------------------------------------------------ time
func freeze(n: int) -> void:
	frozen = maxi(frozen, n)
	if n > 1:
		var k := clampf(n / 9.0, 0.0, 1.0)
		rumble(0.55 * k, 0.9 * k, 0.05 + n * 0.012)


## The gamepad shakes: how much on the light side, on the heavy side, and for how many seconds.
func rumble(light: float, hard: float, long: float) -> void:
	if bot:
		return
	for j in Input.get_connected_joypads():
		Input.start_joy_vibration(j, light, hard, long)


func slow(n: int, rate: float) -> void:
	slow_left = n
	slow_rate = rate


func kick(v: Vector2) -> void:
	kick_v += v * (0.35 if steady else 1.0)


## The picture goes on shaking after a big shot, less with every tick. n: for how many.
func rattle(amount: float, n: int) -> void:
	rattle_left = maxi(rattle_left, n)
	rattle_from = rattle_left
	rattle_k = maxf(rattle_k if rattle_left > n else 0.0, amount)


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
	elif is_instance_valid(striker) and striker in mobs and awake(striker):
		goal = striker.quiets()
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
		elif key >= KEY_1 and key <= KEY_9:
			choose(key - KEY_1)
	elif e is InputEventScreenTouch and e.pressed:                      # a tap on one of the two cards: the next weapon of that kind
		var at := (e as InputEventScreenTouch).position
		if hud.card(0).merge(hud.card(1)).grow(40.0).has_point(at) and not (road and road.ports.choosing) and not bar.open:
			next_arm(Arm.SWORDS if at.x < hud.card(1).position.x - 6.0 else Arm.GUNS)
		elif not bar.tapped(at) and cases:
			cases.tapped(at)
	elif e is InputEventMouseButton and bar.open:
		if e.pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
			bar.tapped((e as InputEventMouse).position, false)
	elif e is InputEventMouseButton and road and road.forge.open:
		if e.pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
			road.forge.tapped((e as InputEventMouse).position, false)
	elif e is InputEventMouseButton and road and (road.boiler.open or road.pegs.open):
		if e.pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
			road.tapped((e as InputEventMouse).position, false)
	elif e is InputEventMouse and road and road.ports.choosing:          # on the open map a mouse points at where to go
		var at := (e as InputEventMouse).position
		if e is InputEventMouseButton and e.pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
			road.tapped(at, false)
		else:
			road.ports.pointed(at)
	elif e is InputEventJoypadButton and e.pressed and (e as InputEventJoypadButton).button_index == JOY_BUTTON_RIGHT_STICK:
		next_arm(Arm.GUNS)
	elif e is InputEventJoypadMotion and (e as InputEventJoypadMotion).axis == JOY_AXIS_TRIGGER_LEFT:
		var down := (e as InputEventJoypadMotion).axis_value > 0.6
		if down and not trigger:
			next_arm(Arm.SWORDS)
		trigger = down


## While there is nothing to find yet, every weapon can be had with a key: 1 to 6 the swords, 7 to 9 the guns.
func choose(i: int) -> void:
	if road:                                                        # there it has to be found
		return
	var n: String = (Arm.SWORDS + Arm.GUNS)[i]
	if ResourceLoader.exists("res://src/arms/%s.gd" % n) or n == "katana":
		if cases:
			cases.instead(n)
		hero.take_up(n)
		hud.tell(Arm.known(n))


func next_arm(which: Array) -> void:
	var now := hero.sword if which == Arm.SWORDS else hero.gun
	if hero.coming[int(which == Arm.GUNS)]:
		now = hero.coming[int(which == Arm.GUNS)]
	var i := which.find(now.name) if now else -1
	for k in which.size():
		i = (i + 1) % which.size()
		if which[i] == "katana" or ResourceLoader.exists("res://src/arms/%s.gd" % which[i]):
			choose((Arm.SWORDS + Arm.GUNS).find(which[i]))
			return


func _physics_process(_d: float) -> void:
	_ticks()
	kept.tick()


## The game is shut, or on a phone somebody turns to something else.
func _notification(what: int) -> void:
	if what in [NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_PAUSED]:
		kept.now()


func _ticks() -> void:
	ticks += 1
	if bot:
		bot.fill(pad)
	else:
		pad.read()
		if Input.is_action_just_pressed("restart"):
			kept.ends()
			if road or run.riding:                             # another district: it is opened in the dark, and what she had is gone
				ending = mini(ending, SHUT) if ending > 0 else SHUT
				if goes_on:                                    # what is being opened in the dark is for the next district: it asks once more
					looked = false
				goes_on = false
				slow_left = 0                                  # or the picture would be shut before the number is down
				frozen = 0
				if road:
					road.gold.spill(hero.pos + Gold.HEART)
					road.sols.spill(hero.pos + Gold.HEART)
				if road and road.ports.choosing:
					road.ports.stays()
			else:
				restart()
	if cases:
		cases.hands(pad)
	bar.hands(pad)
	people.hands(pad)
	if trace and ticks % 300 == 0:
		note("is at %.2f, %.2f in room %d" % [hero.pos.x - level.rooms[here].at.x, hero.pos.y - level.rooms[here].at.y, here])
		for m in mobs:
			note("%s waits at %.1f, %.1f, %s, threat %.1f" % [m.kind, m.pos.x, m.pos.y, m.state, m.threat])
	if rattle_left > 0:
		rattle_left -= 1
		kick(Vector2(randf_range(-0.6, 0.6), 1.0 if rattle_left % 4 < 2 else -1.0) * rattle_k * float(rattle_left) / rattle_from)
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
		if ending > 1 or _opens_next():
			ending -= 1
		if ending == SHUT - 1:
			hud.close_iris()
		if ending == 0 and goes_on:
			var aboard := _boards()
			run.legs += int(road != null and not aboard)
			start(true, aboard)
		elif ending == 0:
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
	beat += 1
	marks.wipe()
	cam_last = cam
	hero.last = hero.pos
	for m in mobs:
		m.last = m.pos
	_things()
	train.tick(level.rooms[here])
	if run.riding:
		ride.tick()
	if cases:
		cases.tick()
	if train.gone == Train.DARK:
		_go_on()
	var rides := train.rides()
	if rides:
		train.carry(level.rooms[here])
	elif ride.leaves():
		ride.carry()
	elif road and road.ports.busy():
		road.ports.carry()
	else:
		hero.tick()
	if not calm:
		hours.tick()
	if calm and (pad.attack or absf(hero.pos.x - began) > 1.5):
		calm = false
	if not rides and level.room_at(hero.pos) != here:
		_enter(level.room_at(hero.pos))
	Art.more()
	if not due.is_empty() and ticks % 4 == 0:
		_next_due()
	for m in mobs:
		if not m.dead and awake(m):
			m.tick()
	_shafts()
	for w in walls:
		w.tick()
	walls = walls.filter(func(w: Barrier) -> bool: return not w.over)
	_turns()
	pictures.tick()
	for s in shots_in_air.duplicate():
		s.tick()
	shots_in_air = shots_in_air.filter(func(s: Shot) -> bool: return not s.is_queued_for_deletion())
	if trace and not rides:
		for b: Body in [hero] + mobs:
			if b == hero and (hero.pos.y - cam.y < 2.5 or hero.pos.y - cam.y > view.y - 0.6):
				note("OUT OF THE PICTURE: hero at %.1f of %.0f, in room %d" % [hero.pos.y - cam.y, view.y, here])
			if (hers if b == hero else level).solid(int(floorf(b.pos.x)), int(floorf(b.pos.y - 0.5))) or level.meets(b.pos, b.pos + Vector2(0, -0.06)) < INF:
				note("INSIDE THE GROUND: %s at %.2f, %.2f in room %d" % ["hero" if b == hero else (b as Mob).kind, b.pos.x - level.rooms[here].at.x, b.pos.y - level.rooms[here].at.y, here])
	fx.body_tick()
	gore.body_tick()
	birds.tick(hero, Rect2(cam, view))
	leaves.tick(hero)
	people.tick()
	bar.tick()
	for q in secrets:
		q.tick()
	for q in dens:
		q.tick()
	lesson.tick()
	_open_cuts()
	drinks.world()
	if road:
		road.gold.tick()                                       # when she has taken her step, and everybody has fallen who falls in this tick
		road.sols.tick()
	_spread()
	for m in mobs:
		if m.dead:
			m.queue_free()
	mobs = mobs.filter(func(m: Mob) -> bool: return not m.dead)
	var goal := cam if rides else _cam_goal()
	for q in secrets:
		goal.x = q.keeps(goal.x)
	for q in dens:
		goal.x = q.keeps(goal.x)
	goal = lesson.leans(goal)
	cam.x += (goal.x - cam.x) * 0.085 * (1.0 - eases / EASES)
	eases = maxf(eases - 1.0, 0.0)
	climb += (goal.y - cam.y) * 0.022 - climb * 0.297          # like a spring that never swings past: it starts and stops softly
	cam.y += climb
	_keep_her()
	if left_in(here) == 0:
		clear_time += 1
	var roof := 0.4 if level.folds(hero.pos.x) and level.sheltered(hero.pos + Vector2(0, -1)) else (Ride.INSIDE if run.riding else 1.0)
	outside = lerpf(outside, Den.WET if dens.any(func(q: Den) -> bool: return q.inside) else roof, 0.035)
	Sfx.rain(hours.rain * outside)
	Sfx.plays(not run.riding)
	gore.stains.storeys = level.folds(hero.pos.x)
	gore.stains.rinse(hours.rain / 45.0)                       # in the rain a pool is washed away within two minutes
	if hero.grounded:
		ground_y = hero.pos.y


## Whatever moves by itself, before anybody takes a step.
func _things() -> void:
	for l in lifts:
		l.tick(hero)
		if l.vel != 0.0 and absf(hero.pos.x - l.x0) < 16.0 and absf(hero.pos.y - l.y) < 12.0:
			Sfx.hold("rumble", -21.0 if l.on else -27.0, 1.0 + absf(l.vel) * 1.6)


## The hero comes into another room. Two more are always ready ahead.
func _enter(i: int) -> void:
	if road:
		road.gold.comes_along(here)
	kept.enters(i)
	here = i
	clear_time = 0
	fought = left_in(i) > 0
	note("enters room %d, %s" % [i, level.rooms[i].name])
	drinks.enters(i)
	if cases:
		cases.enters(level.rooms[i])
	if road:
		return
	while level.rooms.size() < i + 3 and _add_room():
		pass
	if run.stops and i >= run.stops[run.stop].size():
		_go_on()
	if i > farthest:
		farthest = i
		best = maxi(best, i)
		if i % Run.PART == 0:
			_rest()
	for m in mobs:                                        # nobody comes back from that far behind
		if m.room < i - 2:
			m.queue_free()
	mobs = mobs.filter(func(m: Mob) -> bool: return m.room >= i - 2)
	for q: Secret in secrets.filter(func(o: Secret) -> bool: return o.room.index < i - 2):
		q.leave()
	secrets = secrets.filter(func(o: Secret) -> bool: return o.room.index >= i - 2)
	for q: Den in dens.filter(func(o: Den) -> bool: return o.room.index < i - 2):
		q.leave()
	dens = dens.filter(func(o: Den) -> bool: return o.room.index >= i - 2)
	lesson.forget(i - 2)
	if cases:
		cases.forget(i - 2)
	birds.forget(level.rooms[maxi(i - 2, 0)].at.x)
	leaves.forget(level.rooms[maxi(i - 2, 0)].at.x)
	gore.forget(level.rooms[maxi(i - 2, 0)].at.x)


## She leaves this district, on foot or by train, or she leaves the train: the picture closes, and then the next one opens. Where there is none, a new run begins.
func _go_on() -> void:
	if ending == 0:                                            # unless somebody wants to begin again
		goes_on = road != null or not run.stops.is_empty()
		ending = SHUT


## A train has left with her, and there is a way through it before the next district comes.
func _boards() -> bool:
	return train.rides() and run.with_ride


## The picture is dark: what comes next is opened, one thing in every tick. Each of them takes a moment, and while she still ran about the picture would stand
## still for it. Returns whether all of it is there.
func _opens_next() -> bool:
	if not looked and _awaits():
		return false
	if not looked:
		looked = true
		to_open = _what_next()
	elif not to_open.is_empty():
		var q: Array = to_open.pop_front()
		scenery.prepare(q[0], q[1])
	return to_open.is_empty()


## On the web page the area she is on her way to may not have arrived yet: then the picture stays dark, and a line says how far it is. If it cannot be had, another district of the
## city comes in its place.
func _awaits() -> bool:
	var next := run.legs + 1
	var where := run.area_after(next) if run.route and goes_on and not _boards() else "station"
	if where == "station" or Later.here(where):
		return false
	var part := Later.part(where)
	if part >= 0:
		hud.waits("%s is on its way: %d %%" % [Run.CALLED[where], part])
		return true
	note("%s has not come: the city goes on" % where)
	run.instead[next] = true
	return false


## What that is, [name, what the game calls it]: the train, the next district, or the first one of a new run.
func _what_next() -> Array:
	if goes_on and _boards():
		return run.in_train()
	if road:
		var trains := run.legs + 1 if goes_on else run.ahead    # a new run begins without any train behind her
		var needs := run.needs(next_dice(goes_on), trains)
		if run.route:
			if run.area_after(trains) != Place.area:
				_comes_to(run.area_after(trains))
			needs.append_array(scenery.common_places())        # what is open already stays as it is
		return needs
	if not goes_on and not run.riding:                         # and all of it is still there, unless the train has taken its place
		return []
	if goes_on:
		run.visit(run.stop + 1)
		_comes_to(run.area())
	return Array(run.places()).map(func(n: String) -> Array: return [n, n]) + run.pieces() + scenery.common_places()


## Another area: its light, its sky, and nothing left of the one before.
func _comes_to(area: String) -> void:
	Place.area = area
	hours.open(area)
	scenery.leave()


## At every fourth gate she gets her strength back.
func _rest() -> void:
	hero.hp = hero.hp_max
	hero.rally = hero.hp
	hero.flasks = Shop.flasks()
	fx.ring(hero.pos + Vector2(0, -1.0), 1.7, Fx.FOAM, 0.9, 18)
	Sfx.play("drink", -4.0, 0.8)
	hud.show_rest()


func awake(m: Mob) -> bool:
	if level.folds(hero.pos.x):
		return absf(m.pos.x - hero.pos.x) < AWAKE and absf(m.pos.y - hero.pos.y) < NEAR_ROWS
	return m.room == here or absf(m.pos.x - hero.pos.x) < AWAKE


## How many of the enemies of a room are still alive.
func left_in(i: int) -> int:
	var n := 0
	for m in mobs:
		n += 1 if m.room == i and not m.dead else 0
	return n


## The lifts are hers alone. An enemy stops at the edge of a shaft as at a wall (Mob.step_x). Whoever gets into it all the same, by a leap or through the
## air, dies at the bottom as from her blow, and whoever falls out of sight in there does so too: nobody waits down there for ever.
func _shafts() -> void:
	for m in mobs:
		if m.dead or m.flies or m.pos.y < m.stood_on + DEEP:
			continue
		for l in lifts:
			if l.in_shaft(m.pos.x, level) and m.pos.y > l.top and m.pos.y < l.foot + 0.6 and ((m.grounded and m.pos.y > l.foot - 0.6) or not awake(m)):
				var side := 1.0 if m.pos.x >= hero.pos.x else -1.0
				m.die(side, m.middle(), Vector2(side * 0.4, -1.0).angle())
				break


## Two enemies keep so much distance from each other that one can read both: who stands where, and whose blow is coming.
func apart(a: Mob, b: Mob) -> float:
	return a.half + b.half + AIR


## Whoever stands in somebody else makes room, a small step in every tick, and only on his own feet: nobody is moved out of a blow, a run, a leap or off his knees,
## over an edge or off the piece of floor that is his. Two who walk up to her stop behind each other already (Walker.crowded): this is for what is left. Only those who
## are awake: nobody sees a sleeper.
func _spread() -> void:
	var up := mobs.filter(func(m: Mob) -> bool: return not m.dead and awake(m) and not m.carries())
	for i in up.size():
		for k in range(i + 1, up.size()):
			_makes_room(up[i], up[k])
	# The hero and a walker lean off each other too, so a fight stays two silhouettes. Dodging still passes through.
	if hero.state in [Hero.S.DODGE, Hero.S.MANTLE, Hero.S.SLAM, Hero.S.DEAD] or hero.passing() or (road and road.ports.busy()):
		return
	for m in mobs:
		if m.dead or not m.grounded or absf(m.pos.y - hero.pos.y) > 1.6:
			continue
		var d := hero.pos.x - m.pos.x
		var room_left := absf(d) - (0.62 + m.half)
		if room_left < 0.0:
			var s := (1.0 if d >= 0.0 else -1.0) * minf(-room_left * 0.10, 0.05)
			hero.step_x(s)
			if not (m.armoured() or m.carries()) and m.may_go(-signf(s)):
				m.step_x(-s * 0.8 / m.heavy)


func _makes_room(a: Mob, b: Mob) -> void:
	var far := apart(a, b)
	var off := b.pos.x - a.pos.x
	var short := far - absf(off)
	if a.flies != b.flies or a.held > 0 or b.held > 0 or short < 0.05 or absf(a.pos.y - b.pos.y) > 1.2 or not (a.flies or ((a.grounded or a.driven()) and (b.grounded or b.driven()))):
		return
	var one := a.makes_room()
	var other := b.makes_room()
	var way := 1.0 if off >= 0.0 else -1.0                     # to b
	var first := _comes_first(a, b, one, other)
	if first:                                                  # the other one goes behind him, or nobody sees the blow. They pass each other on their own feet
		one = one and first == b
		other = other and first == a
		var to_her := hero.pos.x - first.pos.x
		var before := ((b if first == a else a).pos.x - first.pos.x) * signf(to_her)
		if before >= 0.0 and before < absf(to_her):
			if before > far * INSIDE:
				return
			way = -signf(to_her) if first == a else signf(to_her)
	one = one and a.may_go(-way) and not _wrong_way(a, -way)
	other = other and b.may_go(way) and not _wrong_way(b, way)
	var s := minf(short * 0.10, 0.05 if absf(off) > DEEPLY else 0.09)
	if a.flies or a.driven() or b.driven():                     # those who fly are always on their way somewhere, and stronger
		s *= 4.0 if a.flies else 2.0
	var all := a.heavy + b.heavy
	if one:
		a.shoved_by(-way * s * (b.heavy / all if other else 1.0))
	if other:
		b.shoved_by(way * s * (a.heavy / all if one else 1.0))


## Would a step that way bring him so near to her that the two lean off each other? And whoever is just thrown through the air only goes the way he is thrown.
func _wrong_way(m: Mob, way: float) -> bool:
	if m.flies:
		return false
	if not m.grounded and m.bump.x * way <= 0.0:
		return true
	var d := hero.pos.x - m.pos.x
	return d * way > 0.0 and absf(d) < 0.72 + m.half and (not m.grounded or absf(m.pos.y - hero.pos.y) < 1.6)


## Which of the two strikes, or is on his way to do so? null: neither, or it does not matter.
func _comes_first(a: Mob, b: Mob, one: bool, other: bool) -> Mob:
	if a.flies or (not one and not other):
		return null
	if one and other:
		if not a.aware() or not b.aware():
			return null
		var up := steps_up(a)
		return null if up == steps_up(b) else (a if up else b)
	var busy := b if one else a
	return busy if busy.strikes() else null


func _fit() -> void:
	var win := get_window()
	var shape := clampf(float(win.size.x) / maxf(win.size.y, 1.0), 16.0 / 9.0, WIDEST)
	win.content_scale_size = Vector2i(roundi(1080.0 * shape), 1080)
	view = Vector2(HIGH * win.content_scale_size.x / 1080.0, HIGH) / near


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
	var up := false
	for l in lifts:                                           # going up on one, the picture may not run away from her
		if l.on and l.vel < 0.0:
			var v := hero.pos.y - hero.last.y
			slope = (lerpf(slope, v * 17.0, 0.05) - 0.05 * v * 31.0) / 0.95
			up = true
	if up:
		lifted = true
	elif lifted:                                              # off it, or at the top: the picture comes back to her, also while she is in the air
		slope *= 0.90
		lifted = absf(slope) > 0.1
	var far := 1.7                                              # how much further it looks ahead the faster she is
	if hero.state == Hero.S.SLIDE:                             # at first she runs away from the picture. Down a slope it catches up, and shows what is coming
		far = 1.35 if hero.st < 14 else 1.7 + 1.3 * smoothstep(0.20, 0.25, hero.slide)
	lead = lerpf(lead, hero.dir * 1.9 + clampf((hero.pos.x - hero.last.x) * (9.0 if far < 2.0 else 12.0), -far, far), 0.045)
	var foot := Vector2(hero.pos.x, maxf(hero.pos.y, ground_y))      # a jump is not another floor
	var ends := level.limits(foot)
	var y := ground_y
	var peeks := false
	falling = lerpf(falling, maxf(hero.vel.y, 0.0) if hero.pos.y > ground_y + 0.2 and not hero.grounded else 0.0, 0.20)
	gaze = gaze + 1 if pad.y > 0.5 and hero.grounded and absf(hero.pos.x - hero.last.x) < 0.01 else 0
	if hero.pos.y > ground_y:
		y = hero.pos.y
	elif hero.pos.y < ground_y - 4.2:
		y = hero.pos.y + 4.2
	y += falling * 19.0
	if hero.state == Hero.S.SLAM:                              # straight down, and too fast to follow: the picture goes to where she will land
		y = maxf(ground_y, minf(_landing(4), hero.pos.y + 7.0))
	# on stairs the picture goes ahead: what comes next is up there, or down there
	slope = lerpf(slope, (hero.pos.y - hero.last.y) * 31.0 if hero.grounded else slope, 0.25 if hero.state == Hero.S.CUT else 0.05)
	y += slope
	if gaze > 16:
		y += 4.5
	if hero.grounded or hero.pos.y < ground_y + 0.2:           # at the edge of a deep hole the picture shows more of what lies below. A jump there does not lift it
		var on := hero.pos.y if hero.grounded else ground_y
		var r := level.rooms[here]
		for q: Array in r.data.get("peek", []):                # [from column, to column, row, so many rows]. With a 1 behind them only in the room as it is drawn, not turned round
			if hero.pos.x > r.at.x + q[0] and hero.pos.x < r.at.x + q[1] and absf(on - r.at.y - q[2]) < 0.3:
				y += q[3]
				peeks = true
	if level.folds(hero.pos.x) and hero.pos.y > ground_y + 0.2 and hero.vel.y > 0.0 and not hero.grounded:      # a long way down: the picture is at the landing before she is
		y = minf(maxf(_landing(6), hero.pos.y), hero.pos.y + (14.0 if hero.state == Hero.S.SLAM else falling * 31.0))
	if peeks:
		held = y
	elif hero.grounded or held <= y:
		held = -INF
	if held > y or peeks:                                      # she fell, or leapt off: until she has passed what it showed, it stays there. Nor does a jump take her out at the top
		y = minf(held, maxf(hero.pos.y + FEET * view.y - 2.5, ground_y))
	if hero.vel.y > 0.1 and not hero.grounded:                 # on a long way down the door at the landing counts, not the height she is passing
		foot.y = maxf(foot.y, _landing(6))
	var over := 4.5 if run.riding and Pad.holding == "touch" and hero.pos.x > 45.0 else 0.0      # past the end of the train, or on a phone its way out lies under the buttons
	var on := lerpf(lead, maxf(lead, 1.9), smoothstep(66.0, 74.0, hero.pos.x)) if over > 0.0 else lead      # nor does the picture go back there when she looks back
	var x := clampf(level.kept_in(hero.pos.x + on - view.x * 0.5 - over, view.x, foot) + over, 0.0, level.w - view.x + over)
	return Vector2(road.clears(x, view.x) if road else x, clampf(y - FEET * view.y, ends.x, ends.y - view.y))


## The floor she falls to. With the blow straight down she breaks through boards, up to so many of them.
## A lift only counts while it stands still: on its way it would drag the picture along.
func _landing(boards: int) -> float:
	var land := level.floor_below(hero.pos.x, hero.pos.y)
	if hero.state != Hero.S.SLAM or hero.slam_full:
		for l in lifts:
			if l.y == l.goal and l.over(hero.pos.x) and l.y > maxf(hero.pos.y - 0.02, hero.drop_y):
				land = minf(land, l.y)
	for i in boards if hero.state == Hero.S.SLAM else 0:
		if level.one_way(floori(hero.pos.x), roundi(land)):
			land = level.floor_below(hero.pos.x, land + 1.0)
	return land


## The picture runs ahead of her on the way down. Whatever stops her there, and however fast she is: from head to foot she stays in it.
func _keep_her() -> void:
	var was := hero.last.y - cam_last.y
	var least := lerpf(was, 2.9, 0.22)                        # how far under the top of the picture her feet have to be now
	var most := lerpf(was, view.y - 0.35, 0.22)
	var now := hero.pos.y - cam.y
	if level.folds(hero.pos.x) and hero.pos.y > level.limits(hero.pos).x + 3.0 and (now < least or now > most) and hero.pos.distance_squared_to(hero.last) < 1.0:
		cam.y = hero.pos.y - clampf(now, least, most)
		climb = cam.y - cam_last.y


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
	var n := ticks
	RenderingServer.render_loop_enabled = film_step == 1 or posmod(n - film.x, film_step) in [0, film_step - 1]
	if n < film.x or (n - film.x) % film_step != 0:
		if n >= film.y:
			get_tree().quit()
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
	if wide_at != Vector2.INF:
		at = wide_at - seen * 0.5
	world.scale = Vector2.ONE * k
	world.position = -at * C * k
	pictures.show_at(alpha)
	for l in lifts:
		l.shown = lerpf(l.last, l.y, alpha)
	if run.riding:
		ride.show_at(alpha, at + seen * 0.5)
	if to_open.is_empty():                             # else it is dark, and the next district is only half there
		Place.her = Vector2(hero.pos.x, Scenery.ZERO - hero.pos.y)
		scenery.look(at, seen, delta * (0.0 if frozen > 0 else rate))
	gore.stains.lake = scenery.water_row
	scenery.stark(0 if stark <= 0 else (2 if stark > stark_dark else 1))
	scenery.hush(hush)
	var tint: Color = hours.tint
	if run.riding:
		tint = Color(1.0, 0.975, 0.935)                # inside the train the lamps are always on
	actors.modulate = tint
	people.modulate = tint
	bar.modulate = tint
	bar.show_at(alpha)
	get_tree().set_group("shines", "self_modulate", Color(1.0 / tint.r, 1.0 / tint.g, 1.0 / tint.b))    # what is light itself is not darkened by the night
	birds.modulate = actors.modulate
	birds.show_at(alpha, Rect2(at, seen))
	leaves.modulate = actors.modulate
	leaves.show_at(alpha, Rect2(at, seen))
	for q in secrets:
		q.show_at(alpha, Rect2(at, seen), tint)
	lesson.show_at(alpha)
	if cases:
		cases.show_at(alpha, tint, Rect2(at, seen))
	gore.show_at(alpha, part if frozen > 0 else alpha, at + seen * 0.5, actors.modulate, stage, world)
	for m in mobs:                                    # those on the floors overhead
		if awake(m) and level.folds(m.pos.x):
			m.position.y = level.drawn_at(m.pos.x, m.position.y / C, gore.eye.y) * C
	for m in mobs:
		for s in m.cloth:
			s.show_in(Rect2(at, seen), m.position / C)
	shade.queue_redraw()
	fx.queue_redraw()
	fx.trail.queue_redraw()


## Where a point of the level is on the screen, in the pixels the HUD is drawn in.
func on_screen(p: Vector2) -> Vector2:
	return (p * C * world.scale + world.position) * (1080.0 / (view.y * C))


func _draw_shadows() -> void:
	gore.shadows(shade)
	var rides := 0.0
	for l in lifts:                                   # it goes with the lift under her
		if l.over(hero.pos.x) and l.y > hero.pos.y - 0.05:
			rides = l.shown - l.y
	if hero.deep > 0.0:                               # and with her into the picture
		rides = hero.position.y / C - hero.pos.y
	if hero.visible:
		_shadow(hero.position, hero.pos, clampf(ride.room_for(hero.position.x / C), 0.0, 0.60 * hero.scale.x), hers, rides)
	for m in mobs:
		if awake(m):
			_shadow(m.position, m.pos, m.shadow, level)
	for q: Array in people.them:
		_shadow(q[1] * C, q[1], People.WIDE[q[0]], level)


## A flat dark ellipse right under the feet; it shrinks as the body rises.
func _shadow(at: Vector2, p: Vector2, wide: float, on: Level, rides := 0.0) -> void:
	var f := on.floor_below(p.x, p.y - 0.05)
	var k := clampf(1.0 - (f - p.y) / 6.0, 0.0, 1.0)
	if k <= 0.0 or on.drawn_at(p.x, f, gore.eye.y) < f - 0.02:      # nobody sees a floor from below
		return
	shade.draw_set_transform(Vector2(at.x, (f + rides) * C + 1.0), atan(on.steep(Vector2(p.x, f))), Vector2(1.0, 0.13))
	shade.draw_circle(Vector2.ZERO, wide * (0.5 + 0.5 * k) * C, Color(0.055, 0.105, 0.095, 0.62 * k), true, -1.0, true)
	shade.draw_set_transform(Vector2.ZERO)


# ------------------------------------------------------------------ fighting
## Hits every enemy touching the box once. angle: the way the blade travels, in degrees. Returns how many were hit this tick.
func strike(area: Rect2, power: float, dir: float, push: float, done: Dictionary, angle := 0.0, crit := false, big := false, by: Arm = null) -> int:
	pictures.touched(area, dir)
	return _hit(mobs.filter(func(m: Mob) -> bool: return area.intersects(m.box()) and not shut_off(_heart(), m.middle())), area, power, dir, push, done, angle, crit, big, by) \
		+ _at_walls(area, Arm.harder(power, by), dir, done, angle, crit or big)


func _heart() -> Vector2:
	return (drinks.stands if drinks.stands != Vector2.INF else hero.pos) + Vector2(0, -1.0)


## Does a wall of light stand between these two spots? Whatever is behind it nobody can touch, neither she nor they.
func shut_off(a: Vector2, b: Vector2) -> bool:
	return walls.any(func(w: Barrier) -> bool: return w.stands() and _crosses(w.box(), a, b))


## A load of shot from here so far that way: how hard it meets the first wall there depends on how near it is (arms/double.gd).
func blast(from: Vector2, way: Vector2, far: float, power: float, close: float, weak: float, by: Arm) -> int:
	for w in walls:
		if w.stands() and _crosses(w.box().grow(0.05), from, from + way * far):
			var gap := maxf(absf(w.mid() - from.x) - 0.5, 0.0) if way.x != 0.0 else 0.0
			w.struck(Arm.harder(power, by) * lerpf(1.0, weak, clampf((gap - close) / (far - close), 0.0, 1.0)), signf(way.x), from.y, way.angle(), true)
			return 1
	return 0


## A blow meets the walls in this area too. Returns how many.
func _at_walls(area: Rect2, power: float, dir: float, done: Dictionary, angle: float, hard: bool) -> int:
	var n := 0
	for w in walls:
		if w.stands() and not done.has(w) and area.intersects(w.box()):
			done[w] = true
			w.struck(power, dir if dir != 0.0 else signf(w.mid() - hero.pos.x), clampf(hero.pos.y - 1.15, area.position.y, area.end.y), deg_to_rad(angle), hard)
			n += 1
	return n


## The same for everybody on a straight line from a to b. thick: how wide it is.
func pierce(a: Vector2, b: Vector2, thick: float, power: float, push: float, done: Dictionary, crit := false, big := false, by: Arm = null) -> int:
	var d := b - a
	pictures.touched(Rect2(), signf(d.x), a, b)
	var on_it := in_line(a, b, thick)
	for m: Mob in on_it:                                  # each of them is hit where the line crosses him
		m.met_at = a + d * clampf((m.middle() - a).dot(d) / maxf(d.length_squared(), 0.01), 0.0, 1.0)
	var n := _hit(on_it, Rect2(a, Vector2.ZERO).expand(b).grow(thick * 0.5), power, signf(d.x), push, done, rad_to_deg(atan2(d.y, absf(d.x))), crit, big, by)
	for m: Mob in on_it:
		m.met_at = Vector2.INF
	for w in walls:
		if w.stands() and not done.has(w) and _crosses(w.box().grow(0.15), a, b):
			done[w] = true
			w.struck(Arm.harder(power, by), signf(d.x), b.y, d.angle(), true)
	return n


## A single small shot on its way from a to b: it ends in the first one it meets. Returns how far it came, or INF if nobody was there.
func shot(a: Vector2, b: Vector2, power: float, push: float, crit: bool, by: Arm) -> float:
	var d := b - a
	pictures.touched(Rect2(), signf(d.x), a, b)
	for m: Mob in in_line(a, b, 0.14):
		var at := a + d * clampf((m.middle() - a).dot(d) / maxf(d.length_squared(), 0.01), 0.0, 1.0)
		at -= d.normalized() * m.half * 0.4
		var force := power * rng.randf_range(0.92, 1.08) * (2.0 if crit else 1.0)
		var had := m.hp
		if m.pricked(Arm.harder(force, by), signf(d.x) if d.x != 0.0 else hero.dir, at, d.angle(), push, crit):
			hero.won(false, force, m.took(had))
			by.struck(m, force)
			drinks.hit(m, force, by)
		else:
			by.stopped(m)
		birds.scare(at, 5.5)
		return maxf((at - a).dot(d.normalized()), 0.0)
	for w in walls:
		if w.stands() and _crosses(w.box().grow(0.08), a, b):
			w.struck(Arm.harder(power, by), signf(d.x), b.y, d.angle(), false)
			return d.length()
	return INF


## A shot of hers goes into the hole before a hidden room, and one sees no more of it: how far it comes until then. INF: there is none on its way.
func swallowed(from: Vector2, way: Vector2, far: float) -> float:
	var out := INF
	for q in secrets:
		if q.open == 0 and not q.box.has_point(from) and _crosses(q.box, from, from + way * far):
			out = minf(out, maxf(((q.mouth.x if (from.x - q.mouth.x) * q.way < 0.0 else q.box.get_center().x) - from.x) / way.x, 0.0) + 0.5 if absf(way.x) > 0.01 else 0.0)
	return out


## Who stands on this line, the nearest first.
func in_line(a: Vector2, b: Vector2, thick: float) -> Array[Mob]:
	var out: Array[Mob] = []
	for m in mobs:
		if not m.dead and _crosses(m.box().grow(thick * 0.5), a, b):
			out.append(m)
	out.sort_custom(func(p: Mob, q: Mob) -> bool: return p.middle().distance_squared_to(a) < q.middle().distance_squared_to(a))
	return out


static func _crosses(r: Rect2, a: Vector2, b: Vector2) -> bool:
	var d := b - a
	var from := 0.0
	var to := 1.0
	for k in 2:
		if absf(d[k]) < 0.0001:
			if a[k] < r.position[k] or a[k] > r.end[k]:
				return false
			continue
		var u := (r.position[k] - a[k]) / d[k]
		var v := (r.end[k] - a[k]) / d[k]
		from = maxf(from, minf(u, v))
		to = minf(to, maxf(u, v))
	return from <= to


func _hit(them: Array[Mob], area: Rect2, power: float, dir: float, push: float, done: Dictionary, angle: float, crit: bool, big: bool, by: Arm) -> int:
	var n := 0
	gore.stir(area, dir)
	for m in them:
		if m.dead or done.has(m):
			continue
		done[m] = true
		m.past = by != null and by.sure
		var force := drinks.weighs(power, m) * rng.randf_range(0.92, 1.08)
		var had := m.hp
		if m.take(Arm.harder(force, by), dir, push, deg_to_rad(angle), crit, big):
			n += 1
			hero.won(false, force, m.took(had), done)
			if hero.lifts and not drinks.own:
				m.lifted()
			if by:
				by.struck(m, power)
			drinks.hit(m, power, by)
		m.past = false
	if n > 0:
		birds.scare(area.get_center(), 5.5)
		kick(Vector2.from_angle(deg_to_rad(angle)) * Vector2(dir if dir != 0.0 else 1.0, 1.0) * (0.11 if big else 0.05))
	return n


## A saw goes through everybody in this area: no blow, only one more small bite. mess: how much of them flies.
func saw(area: Rect2, power: float, dir: float, mess: float, by: Arm) -> int:
	var n := 0
	var bite := {}
	gore.stir(area, dir)
	pictures.touched(area, dir)
	for w in walls:
		if w.stands() and area.intersects(w.box()):
			w.struck(Arm.harder(power, by), dir, hero.pos.y - 1.1, 0.0, false)
			n += 1
	for m in mobs:
		if m.dead or not area.intersects(m.box()) or shut_off(_heart(), m.middle()):
			continue
		var force := power * rng.randf_range(0.92, 1.08)
		var had := m.hp
		if m.sawn(Arm.harder(force, by), dir, by.where(m), mess):
			n += 1
			hero.won(false, force, m.took(had), bite)
			if hero.lifts and not drinks.own:
				m.lifted()
			by.struck(m, power)
			drinks.hit(m, power, by)
		else:
			by.stopped(m)
	if n > 0:
		birds.scare(area.get_center(), 5.5)
		freeze(1)
	return n


## Somebody has been cut through, but the cut only opens in a moment. blow: the same one for all whom one cut goes through (Hero.won).
func cut_later(m: Mob, wait: int, power: float, way: float, by: Arm, blow := {}) -> void:
	m.held = wait + 2
	cuts.append([m, wait, power, way, by, blow])


func _open_cuts() -> void:
	for c: Array in cuts:
		c[1] -= 1
		if c[1] > 0 or not is_instance_valid(c[0]) or not (c[0] as Mob).alive():
			continue
		var m: Mob = c[0]
		var at := m.middle() + Vector2(0, -0.12)
		var had := m.hp
		m.held = 0
		m.sure = true
		note("%s is cut through" % m.kind)
		m.take(Arm.harder(c[2], c[4]), c[3], 0.12, deg_to_rad(-9.0), true, true)
		m.sure = false
		m.spent = true
		hero.won(false, c[2], m.took(had), c[5])
		drinks.opened(m, c[2], c[4])
		fx.open_cut(at, Vector2(c[3], -0.16).angle())
		freeze(11)
		impact(4, true, 2)
		punch(0.11, at)
		kick(Vector2(c[3] * 0.13, 0.03))
		Sfx.play("sever", -1.0)
	cuts = cuts.filter(func(c: Array) -> bool: return c[1] > 0)


func raining() -> bool:
	return hours.rain > 0.3


## Is there anybody near who means trouble?
func close_by(at: Vector2, far: float) -> bool:
	for m in mobs:
		if m.alive() and m.aware() and m.pos.distance_to(at) < far:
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


## Steps on another floor are not heard as if they were next to her. In decibels.
func muffled(at: Vector2) -> float:
	return clampf((absf(at.y - hero.pos.y) - 4.0) * 4.0, 0.0, 40.0) if level.folds(hero.pos.x) else 0.0


func gap_ahead(from: Vector2, dir: float) -> float:
	var best := 99.0
	for m in mobs:
		var d := (m.pos.x - from.x) * dir - m.half
		if d > -0.4 and d < best and absf(m.pos.y - from.y) < 2.2:
			best = d
	return best


func inside_mob(b: Rect2) -> bool:
	for m in mobs:
		if m.box().grow(-0.1).intersects(b):
			return true
	return false


# ------------------------------------------------------------------ one at a time
## Only one enemy strikes at a time. It has the turn from its warning to its last blow. The next one may begin when its blow falls so late that
## she can roll again (APART). Flying ones, shots in the air and marks on the floor count like everybody else (Mob.strikes, book).
## Whoever has waited much longer goes first, if he is near enough and does not take too long.
func may_strike(m: Mob) -> bool:
	if (striker != m and _striking()) or (lands_by != m and beat + m.quick < lands + APART):
		return false
	return beat > lands + APART + 40 or not mobs.any(func(q: Mob) -> bool: return q.since > m.since + 90 and _waits(q))


## It begins. Nobody who has begun is ever cut off.
func takes_turn(m: Mob) -> void:
	striker = m
	if m is Walker and m.get_index() < hero.get_index() - 1:      # in front of the others, or nobody sees who it is that will come
		actors.move_child(m, hero.get_index() - 1)


## Something falls in so many ticks, whatever the one it belongs to does meanwhile: an arrow, a wave, a mark on the floor.
func book(by: Mob, wait: int) -> void:
	if beat + wait >= lands:
		lands = beat + wait
		lands_by = by


func _striking() -> bool:
	return is_instance_valid(striker) and striker in mobs and awake(striker) and striker.strikes()


func _turns() -> void:
	if _striking():
		book(striker, 0)
		if mobs[-1] != striker:                               # whoever has struck is the last to be asked again
			mobs.erase(striker)
			mobs.append(striker)
	for s: Shot in shots_in_air:
		if s.lands_in() < 999:
			book(s.by if is_instance_valid(s.by) else null, s.lands_in())


## Is anybody else fighting her here?
func company(m: Mob) -> bool:
	return mobs.any(func(q: Mob) -> bool: return q != m and _fights(q))


func _fights(m: Mob) -> bool:
	return m.alive() and not m.meek and m.aware() and m.pos.distance_to(hero.pos) < 14.0


## How many of those who wait on the same side of her stand nearer to her than this one: then nobody hides behind anybody.
func ahead_of(m: Mob) -> int:
	var n := 0
	var d := m.pos.x - hero.pos.x
	for q in mobs:
		var e := q.pos.x - hero.pos.x
		if q != m and q is Walker and e * d > 0.0 and (absf(e) < absf(d) or (e == d and q.get_index() < m.get_index())) and absf(q.pos.y - m.pos.y) < 1.6 and _fights(q):
			n += 1
	return n


## Of all who could strike soon, is it this one who steps up to her? Whoever is near, and whoever has waited long.
func steps_up(m: Mob) -> bool:
	if (striker != m and _striking() and striker.danger()[0] > 16) or not m.nearly_ready():
		return false
	var best := _eager(m)
	return not mobs.any(func(q: Mob) -> bool: return q != m and q is Walker and _waits(q) and _eager(q) < best)


## She is just meeting somebody else for the first time: whoever is new too, and not close to her, lets the two of them finish.
func meets_another(m: Mob) -> bool:
	return absf(m.pos.x - hero.pos.x) > 6.5 and mobs.any(func(q: Mob) -> bool: return q != m and not q.flies and q.alive() and q.aware() and q.debut() and q.pos.distance_to(hero.pos) < minf(10.0, m.pos.distance_to(hero.pos)))


## Could this one strike her in a moment?
func _waits(m: Mob) -> bool:
	return m.nearly_ready() and _fights(m) and (not m is Walker or (absf(m.pos.x - hero.pos.x) < (m as Walker).keep + 2.0 and (absf(m.pos.y - hero.pos.y) < 1.6 or m is Widow)))


func _eager(m: Mob) -> float:
	return absf(m.pos.x - hero.pos.x) - 0.02 * minf(m.since, 300.0)


func note(what: String) -> void:
	if trace:
		print("%5d  %5.1fs  %05.2f  life %3d  x %4.1f  left %d  %s" % [ticks, ticks / 60.0, hours.time, int(hero.hp), hero.pos.x, left_in(here), what])


func mob_died(m: Mob) -> void:
	note("%s dies" % m.kind)
	if m.no >= 0:
		fallen.append(m.no)
	hero.won(true, 0.0)
	drinks.killed(m)
	var last := m.room == here and left_in(here) == 0
	freeze(13 if last else 7)
	kick(Vector2(0, 0.10))
	punch(0.10 if last else 0.045, m.middle())
	if last:
		impact(4)
		slow(40, 0.22)
		if not cleared.has(here):                         # whoever fights gets a drink back
			cleared[here] = hero.flasks < Shop.flasks()
			hero.flasks = mini(hero.flasks + 1, Shop.flasks())
	lesson.fell(m)
	if road:
		road.gold.burst(m.middle(), m.gold, m.pos.y)
		road.sols.rise(m)


func hero_died() -> void:
	note("hero dies")
	kept.ends()
	drinks.dropped()
	bar.leaves()
	if road:
		road.gold.spill(hero.pos + Gold.HEART)
		road.sols.spill(hero.pos + Gold.HEART)
		road.at_hand = null                                # her hands take nothing any more, also while the picture stands still
		road.forge.leaves()
		road.boiler.leaves()
	slow(60, 0.30)
	impact(4)
	punch(0.12, hero.pos + Vector2(0, -1.0))
	if ending <= 0:                                        # else the picture is closing already
		ending = 170
	Sfx.play("die", -2.0, 0.7)


## The day goes on where it was.
func restart() -> void:
	Place.run += 1
	start()


# ------------------------------------------------------------------ what is kept of it (Keep)
func keeps() -> Dictionary:
	return {"fallen": fallen.duplicate(), "cleared": cleared.keys().map(func(k: int) -> Array: return [k, cleared[k]]), "met": met.keys(),
		"secrets": secrets.map(func(q: Secret) -> Array: return [q.been and q.filled < 0, q.given])}      # she has just come in: she comes in once more, and her flask is filled then


## Whoever has fallen does not come again. All others stand at their places again. Those round her come first.
func takes(d: Dictionary) -> void:
	for k: float in d.fallen:
		fallen.append(int(k))
	due = due.filter(func(q: Array) -> bool: return not q[1].no in fallen)
	for q: Array in d.cleared:
		cleared[int(q[0])] = q[1]
	for k: String in d.met:
		met[k] = true
	for i in mini(d.secrets.size(), secrets.size()):
		secrets[i].been = d.secrets[i][0]
		secrets[i].given = d.secrets[i][1]
	due = due.filter(func(q: Array) -> bool: return kept.near(q[0])) + due.filter(func(q: Array) -> bool: return not kept.near(q[0]))
