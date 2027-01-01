class_name Hero
extends Body
## The player. Speeds and timings come from the roguevania kit, converted from 30 Hz steps to 60 Hz ticks.
## Rule for everything here: the player's last press always wins as early as it can without breaking the drawing.

enum S { MOVE, ATTACK, DODGE, SLAM, SLAM_LAND, MANTLE, HURT, HEAL, DEAD, CUT, SLIDE }

const RUN := 0.0743             # per tick; with friction this settles at 9.86 cells per second
const RAMP := 0.078
const RAMP_START := 0.35        # first step already moves you
const JUMP := 0.274             # held: 2.33 cells. tapped: 1.4
const JUMP_HOLD := 0.018
const HOLD_TICKS := 6
const AIR_JUMP := 0.34          # 4.4 cells in total
const COYOTE := 8               # a jump still works for 7 ticks after the ground is gone
const JUMP_BUFFER := 9          # a jump pressed up to 7 ticks before landing still counts
const ATTACK_BUFFER := 13
const SHOOT_BUFFER := 12
const DODGE_BUFFER := 18
const HEAL_BUFFER := 30
const DODGE_TICKS := 24
const DODGE_WAIT := 22
const DODGE_PUSH := 0.1066
const PERFECT := 15             # a hit dodged in the first quarter second counts as perfect
const HEAL_TICKS := 40
const DRUNK := 26              ## and so many until it helps
const LOWERED := "heal"          # her drawing with a weapon hanging down in her hand is the last one of this,
const CALM := ["katana", "twin", "long", "motor"]     ## and these swords hang down in it as well. The giant one lies on her shoulder anyhow, and the whip on the floor
const CALMS := 10                ## so many ticks after a blow she is calm again
const POINTS := ["smg", "laser", "motor"]            ## the weapons she holds out ahead of her while she runs
const RALLY := 0.8              # this much of a wound can be won back
const RALLY_HIT := 0.12         # by every blow that lands, as a share of its strength, or of the life it really took if that was less,
const RALLY_MOST := 15.0        # and no more than this by one blow, however many it goes through
const RALLY_FADE := 0.133       # life per tick that is lost for good, after RALLY_WAIT ticks
const RALLY_WAIT := 24
const LEAP := 0.46              # a jump out of a roll keeps the speed of the roll: 8 cells instead of 5.7
const FLOW_KILL := 0.45         # a kill makes you faster. Two in a row and you fly
const FLOW_SPEED := 0.30
const FLOW_FADE := 0.0026

const CHASE := 1.9              # a swing steps after somebody who is up to this much out of reach,
const CHASE_STEP := 0.30        # so fast at most, in cells per tick
const CUT_REACH := 5.0          ## the cut straight through: how far away its target may stand,
const CUT_POWER := 95.0
const CUT_OPENS := 13           ## how long after he has passed the cut opens,
const CUT_NEXT := 22            ## and when he can strike or walk again. He can roll or jump out of it sooner
const LONG_FALL := 4.9          # from this high the landing is a moment of its own

const RUNS := 0.1643            ## the run itself: cells per tick
const SLIDE_BUFFER := 9         ## down just before she lands, or just before a swing lets her go, still counts
const SLIDE_LONGER := 18        ## in a swing it counts for so long if it stays down
const SLIDE_FROM := 0.10        ## as fast as this she has to be. Down alone does nothing
const SLIDE_PUSH := 0.22        ## the knee slide begins a third faster than the run,
const SLIDE_HOLD := 8           ## holds that for so many ticks before it fades. So it does with what it has won on a slope, on the flat below
const SLIDE_FADE := 0.13        ## fast at first, and slowly after
const SLIDE_MOST := 0.26        ## It gets no faster than this on the way down a slope,
const SLIDE_ROLLS := 0.185      ## where she soon goes at least so fast, however slowly she came to its edge,
const SLIDE_GAIN := 0.010       ## and wins so much with every tick, times how steep it is
const SLIDE_OVER := 0.135       ## and is over when it is a little slower than the run: 5.5 cells and half a second on the flat
const SLIDE_WAIT := 45          ## so soon after the last one there is no new push, only what speed she has
const SLIDE_RISE := 7           ## the last ticks of it: she comes up
const SLIDE_LOW := 0.78         ## so high she is on her knees. What flies higher passes over her
const SLIDE_FULL := 10          ## A jump out of it carries her as far as one out of a roll once she has slid so long. Before that less: or down and jump at
                                ## every landing would be the fastest way to get about
const SLIDE_LEAP := 0.2357      ## a jump out of it goes as fast as one out of a roll, never faster: the levels rely on it
const HOLE_NEAR := 2.0          ## a low hole: so near its edge one press of down is enough, from standing too,
const HOLE_HELPS := 3.0         ## and a slide that would end nearer to it than this does not.
const HOLE_PACE := 0.18         ## She goes through no slower than this,
const HOLE_GATHERS := 0.045     ## and wins so much with every tick until she is that fast.
const HOLE_SINKS := 2           ## So many ticks she needs to get down: before that she does not go under the edge
const HOLE_BUFFER := 20         ## down that is pressed in a roll or a swing beside one counts for so long
const HOLE_LOWERS := 1.5        ## so near the edge she begins to lie lower than on her knees: by then the point of her blade is there,
const HOLE_HEAD := 0.72         ## and so far behind her feet her hair ends: until that is out too she stays that low
const KNEELS_OFF := {"hero": 1.0, "hero_twin": 0.84, "hero_giant": 0.96, "hero_long": 0.98, "hero_whip": 1.02, "hero_motor": 0.95, "hero_smg": 0.92, "hero_laser": 0.88, "hero_double": 0.94}      ## she looks under it from so far away, or its edge would cut across her face: with every weapon her head is in another place
const STEPS_BACK := 8           ## and takes so long to step back there before she kneels down
const HOLE_MERCY := 6           ## nothing hits her in there, nor for so many ticks after it
const DOWN := 0.6               ## the stick is down so far,
const LEVEL := 0.2              ## and here it is not down at all.
const FLICK := 8                ## From the one to the other in so many ticks, or it is no press but a thumb that slants while she runs
const SHY := 10                 ## a stick that is thrown over to the other side comes past the bottom: so soon after it she turns, and slides no further
const LETS_GO := 4              ## so many ticks after a swing she need not run yet to go down,
const RECALLS := 8              ## and so many ticks after it a press still counts although she stands
const TALL := 1.85
const DROPS := 6                ## down and jump go through boards if they come so close together. Later the jump leads out of the slide

var game: Node
var pad: Pad
var sword := Arm.make("katana")
var gun: Arm = null
var arm: Arm = sword            ## the one of the two that is in her hands
var coming: Array[Arm] = [null, null]      ## another sword and another gun that are being fetched
var lent: Arm = null            ## the one of the two that the smith has (Forge): neither in her hands nor on her back
var slung := false              ## she runs with empty hands, and what she had in them is on her back (_slings)
var sprite := InkSprite.new()
var sash := Sash.new()
var behind := Node2D.new()      ## for what the game draws of a weapon itself: behind her,
var before := Node2D.new()      ## and before her
var worn := Worn.new(self)      ## the weapon on her back,
var worn_too := Worn.new(self, true)     ## and next to it the one she had in her hands (_slings)

var state := S.MOVE
var st := 0                     ## ticks in this state
var dir := 1.0
var ramp := 0.0
var leap := 0.0                 ## speed carried out of a roll, on top of the run
var coyote := 0
var jump_buf := 0
var attack_buf := 0
var shoot_buf := 0
var dodge_buf := 0
var heal_buf := 0
var dodge_wait := 0
var air_jumps := 1
var aloft := Vector2.ZERO       ## so far from where she is she is drawn, in cells: with both feet against a wall (drinks/rebound.gd),
var aloft_last := Vector2.ZERO  ## and in the tick before
var air_swings := 0
var hold := 0
var swing := ""
var swing_hits: Array[Dictionary] = []      ## for every blow of the swing: who has had it
var combo := 0
var combo_left := 0
var edge := 0                   ## ticks left of the perfect-dodge bonus
var safe := 0                   ## ticks of mercy after being hurt
var hp := 100.0
var hp_max := 100.0
var hp_shown := 100.0
var rally := 0.0                ## life up to here can still be won back by striking
var rally_wait := 0
var flow := 0.0                 ## 0 to 1: how fast the last kills have made you
var flasks := 2
var mantle_from := Vector2.ZERO
var mantle_to := Vector2.ZERO
var slam_from := 0.0
var slam_full := false          ## it comes out of a leap: always with all the weight
var air_time := 0
var step_index := -1
var tumble := 0                 ## ticks left of the roll out of a long fall
var rival: Mob = null           ## whose blow was just rolled through
var cut_from := 0.0
var cut_to := 0.0
var cut_down := 0.0             ## how much lower the floor is there
var cut_high := 0.0             ## and where her feet were when it began.
var cut_dives := 0.0            ## Out of the air down to somebody: so far down for every cell. 0: along the floor, or straight on
var cut_whom := 0                ## the one the ring was on: from high above she goes over a low one's back, and it is cut all the same
var target: Mob = null          ## who a strike would cut straight through right now
var cuts_done := 0              ## how often that has been done: the first few times the key is shown
var wet_blade := false          ## something was cut down: once it is quiet, the blade is flicked clean
var speed_last := 0.0
var slide := 0.0                ## how fast she slides
var slide_buf := 0
var slid := 99                  ## ticks since she last slid
var rising := 0                 ## ticks into the end of a slide; 0: she is still down
var among := 0                  ## ticks it goes on only because somebody lies on top of her
var tripped := {}               ## whose feet this slide has had
var lifts := false              ## this swing came out of a slide: it takes the light ones off the floor
var stood := true               ## she had a floor under her in the last tick
var ran := 99                   ## ticks since she last really ran, or flew that fast
var went := 0.0                 ## how far the last tick took her
var pressed := 99               ## ticks since down was pressed afresh,
var straight := 99              ## since the stick was not down at all,
var steers := 99                ## and since it went over to the other side
var side := 0.0
var was_down := false
var left := 99                  ## ticks since she did something else than run and slide
var fresh := 0                  ## ticks the slide still holds its speed
var spurred := 0                ## ticks it goes on fast because she has just taken somebody's feet away
var stopper: Mob = null         ## who does not let her through
var recoil := 0                 ## ticks she is still thrown back by him
var poses: Array = []           ## how she comes off her knees in the air: one drawing a tick (RISES, SPRINGS),
var poses_to := ""              ## and what comes after them. "": she does nothing of the kind
var hole := {}                  ## the low hole this slide goes to, or through, or has come out of
var through := false            ## this slide has been under its edge
var out := 99                   ## ticks since she was under one
var ducks := 0                  ## how low she is for it: 0 on her knees, LOWEST under the edge
var look := 0                   ## ticks she has knelt before one and looked in. 0: she does not
var look_x := 0.0               ## what the stick did when she began,
var back := 0.0                 ## how far she steps back for it,
var peers := 0.0                ## and how far she leans in right now, 0 to 1
var looks_at := {}              ## which ones she has seen before: x of their left edge -> true
var asks := 0                   ## ticks a roll at it, or down at it, still counts as a wish to look in
var lets := {}                  ## those who stood right behind it: they do not stop her
var wake := Wake.new()          ## the water or the dust behind her
var deep := 0.0                 ## how far into the picture she has gone, in cells: only through the door of the train (Ride),
var deep_last := 0.0            ## and a tick before
var tails: Array[Lightline] = [Lightline.new(), Lightline.new()]          ## the thread of light at the end of what is in her hand (two blades: two)


func _init() -> void:
	half = 0.34
	tall = TALL


func _ready() -> void:
	add_child(wake)
	add_child(worn_too)
	add_child(worn)
	for t in tails:
		add_child(t)
		t.add_to_group("shines")
	add_child(behind)
	add_child(sash)
	add_child(sprite)
	add_child(before)
	sprite.setup("hero")
	sword.given_to(self)
	wake.hero = self


func spawn(at: Vector2) -> void:
	hp = hp_max
	hp_shown = hp
	rally = hp
	rally_wait = 0
	flow = 0.0
	flasks = Shop.flasks()
	safe = 0
	edge = 0
	dir = 1.0
	wet_blade = false
	for a: Arm in [sword, gun]:
		if a:
			a.rested()
	looks_at.clear()
	stand_at(at)


## She stands there all of a sudden, and nothing of what she was doing goes on.
func stand_at(at: Vector2) -> void:
	pos = at
	last = at
	deep = 0.0
	deep_last = 0.0
	scale = Vector2.ONE
	vel = Vector2.ZERO
	bump = Vector2.ZERO
	grounded = true
	stood = true
	drop_y = NOWHERE             # in the middle of a blow straight down she was breaking through boards
	fall_from = at.y
	forget_keys()
	dodge_wait = 0
	coyote = 0
	hold = 0
	combo = 0
	combo_left = 0
	ramp = 0.0
	leap = 0.0
	tumble = 0
	speed_last = 0.0
	rival = null
	sprite.lean = 0.0
	sprite.tilt = 0.0
	_go(S.MOVE)
	slid = 99
	ran = 99
	went = 0.0
	left = 99
	fresh = 0
	poses_to = ""
	hole = {}
	through = false
	out = 99
	ducks = 0
	asks = 0
	tall = TALL
	wake.gone()
	for t in tails:
		t.clear()
	sprite.bent = Vector3.ZERO
	sprite.play("idle", true)
	sash.reset(pos + Vector2(-0.2, -1.05))
	game.drinks.dropped()


## Nothing that was pressed before counts any more.
func forget_keys() -> void:
	jump_buf = 0
	attack_buf = 0
	shoot_buf = 0
	dodge_buf = 0
	heal_buf = 0
	slide_buf = 0
	straight = 99


func _go(s: S) -> void:
	if state == S.SLIDE and s != S.SLIDE:
		slid = 0
		rising = 0
		wake.ends()
	if state == S.DODGE and s != S.DODGE:
		game.drinks.roll_over()
	if s == S.MOVE and state not in [S.MOVE, S.SLIDE]:
		left = 0
	lifts = false
	recoil = 0
	look = 0                     # whatever else she does now, also by a blow: she does not kneel there any more
	state = s
	st = 0


func floor_gap() -> float:
	return level.floor_below(pos.x, pos.y) - pos.y


func invulnerable() -> bool:
	return slips() >= 0 or state == S.DEAD or state == S.CUT or safe > 0 or game.drinks.guard > 0 or out < HOLE_MERCY or game.train.rides() or (game.road != null and (game.road.ports.busy() or game.road.ports.mercy > 0))      # nobody hurts her in a train that has left, or in a teleporter


## For so many ticks every blow has been passing through her, because of a move of her own: that is the roll, if no drink says otherwise. -1: none does.
func slips() -> int:
	return game.drinks.slips(st if state == S.DODGE else -1)


# ------------------------------------------------------------------ what she carries
## A sword takes the place of the sword, a gun the place of the gun. Its drawings are read bit by bit while she goes on.
## at_once: she has it now. in_hand: she shows it; otherwise it goes on her back. plus: how far this one has been worked on.
func take_up(n: String, at_once := false, in_hand := true, plus := 0) -> void:
	var k := int(Arm.known(n).is_gun)
	var now := gun if k == 1 else sword
	if coming[k] and coming[k].name == n and coming[k].plus == plus and not at_once:
		return
	if coming[k]:
		Art.leave(coming[k].art)
		coming[k].let_go()
	coming[k] = null if now and now.name == n and now.plus == plus else Arm.make(n)
	if coming[k]:
		coming[k].plus = plus
	if at_once and coming[k]:
		while not Art.fetch(coming[k].art):
			pass
		_take(k, in_hand)


func _take(k: int, in_hand := true) -> void:
	var a := coming[k]
	var old := gun if a.is_gun else sword
	coming[k] = null
	if old == lent:
		lent = null
	a.given_to(self)
	if a.is_gun:
		gun = a
	else:
		sword = a
	if in_hand or old == arm:
		draw_arm(a)
	if old:
		old.let_go()
		if old.art not in ["hero", a.art] and not (game.cases and game.cases.holds(old.name)):
			Art.drop(old.art)
	game.hud.show_arms(a.is_gun)


## The sword or the gun she has, or the one she is just taking up.
func carries(is_gun: bool) -> Arm:
	return coming[int(is_gun)] if coming[int(is_gun)] else (gun if is_gun else sword)


## The smith has one of the two for a moment. She holds the other one meanwhile, as soon as her hands are free.
func lends(a: Arm) -> void:
	lent = a


## Here it is again: in her hands, if they have nothing else to do, or on her back. One whose drawings are still being read comes into them as soon as it can (_take).
func has_back() -> void:
	var a := lent
	if a and a in [sword, gun] and _hands_free() and (a.is_gun or not (pad.shoot_held or shoot_buf > 0)):
		if state == S.ATTACK:
			_go(S.MOVE)
		draw_arm(a)
	lent = null


## A train takes her along: she only stands in it.
func carried_by(d: float) -> void:
	pad.clear()
	if state != S.MOVE:
		if state == S.SLIDE:                                    # the doors have shut while she was on her knees
			sprite.play("idle", true)
		_go(S.MOVE)
	poses_to = ""
	wake.gone()
	sash.lies = 0.0
	vel = Vector2.ZERO
	_animate()
	_lights()
	sprite.tick()
	pos.x += d
	_lean()
	sash.tick(pos, pos + _knot(), dir, Vector2(d, 0))
	_carries()
	if arm.on_her_back():
		arm.on_her_back().stowed()
	worn.tick()
	worn_too.tick()
	for t in tails:
		t.goes_along(Vector2(d, 0))
	_threads()


## Is she done with what she had in her hands?
func _hands_free() -> bool:
	return state in [S.MOVE, S.SLIDE] or state == S.ATTACK and st >= int(arm.swings[swing].free)


## Changes hands: the drawings change with the weapon, the movement goes on.
func draw_arm(a: Arm) -> void:
	if a == lent:                                               # she reaches for it while he still has it, or it flies to her: it is hers at once
		lent = null
	if arm == a and sprite.who == a.art:
		return
	var n := _doing()
	arm = a
	combo = 0
	sprite.swap(a.art, n, Edge.of(a), _looks())
	for t in tails:                                             # what the old one has left in the air is not tied to the new one
		t.lets_go()
	game.fx.lit = Edge.trail(a)                                 # or the first swing after a shot would leave the light of the gun in the air


func place(alpha: float) -> void:
	super(alpha)
	position += aloft_last.lerp(aloft, alpha) * Art.CELL


## On the way through somebody: bodies do not push each other apart.
func passing() -> bool:
	return game.drinks.passes(tumble > 0 or state in [S.CUT, S.SLIDE] or _within("through"))


## Is it that part of a swing right now?
func _within(what: String) -> bool:
	if state != S.ATTACK:
		return false
	var t: Array = arm.swings[swing].get(what, [0, 0])
	return st >= t[0] and st < t[1]


func box() -> Rect2:
	var high: float = arm.swings[swing].low[2] if _within("low") else (SLIDE_LOW if state == S.SLIDE and rising < 4 else tall)
	return Rect2(pos.x - half, pos.y - high, half * 2.0, high)


## Where a blow of theirs meets her. That is she herself, if no drink says otherwise.
func hit_box() -> Rect2:
	return game.drinks.hit_box(box())


# ------------------------------------------------------------------ one tick
func tick() -> void:
	game.fx.lit = Edge.trail(arm)
	_remember()
	game.drinks.before()
	var k := 0 if coming[0] else 1
	if coming[k] and Art.fetch(coming[k].art) and _hands_free():
		if state == S.ATTACK:
			_go(S.MOVE)
		_take(k)
	if lent and lent == arm and _hands_free():
		if state == S.ATTACK:
			_go(S.MOVE)
		draw_arm(gun if lent == sword else sword)
	downward = pad.y > 0.5 and level.folds(pos.x)        # down is held: she takes the stairs that lead down, and goes past those that lead up
	st += 1
	match state:
		S.MOVE: _move()
		S.ATTACK: _attack()
		S.DODGE: _dodge()
		S.SLAM: _slam()
		S.SLAM_LAND: _slam_land()
		S.MANTLE: _mantle()
		S.HURT: _hurt()
		S.HEAL: _heal()
		S.CUT: _cut()
		S.SLIDE: _slide()
		S.DEAD: physics()
	target = prey() if state != S.CUT else null
	game.fx.mark(target.cut_here() if target else Vector2.INF, edge / 75.0 if edge > 0 else 1.0, target.cut_size if target else 1.0)
	air_time = 0 if grounded else air_time + 1
	if grounded:
		coyote = COYOTE
		air_jumps = 1
		air_swings = 0
		if not stood:
			game.drinks.lands()
	stood = grounded
	went = pos.x - last.x
	ran = 0 if absf(went) >= SLIDE_FROM and pad.x == signf(went) else ran + 1
	slid = 0 if state == S.SLIDE else slid + 1
	out += 1
	asks = maxi(asks - 1, 0)
	if not looks_at.is_empty() and not Moves.has("slide"):      # the next time she comes there she looks once more
		for x: float in looks_at.keys():
			if absf(x - pos.x) > FORGETS:
				looks_at.erase(x)
	left += 1
	recoil = maxi(recoil - 1, 0)
	_animate()
	_lights()
	sprite.flip = dir < 0.0
	sprite.tick()
	_lean()
	_tilt()
	sash.tick(pos, pos + _knot(), dir, pos - last)
	wake.tick()
	rally_wait = maxi(rally_wait - 1, 0)
	if rally_wait == 0:
		rally = maxf(rally - RALLY_FADE, hp)
	hp_shown = maxf(lerpf(hp_shown, hp, 0.06), rally)
	_flow()
	_carries()
	var other := gun if arm == sword else sword
	if other:
		other.stowed()
	worn.tick()
	worn_too.tick()
	_threads()
	game.drinks.tick()
	game.fx.lit = {}


## Her weapon does what it does all the time. The double-barrel can go behind her then, and the sword is in her hand in the same tick.
func _carries() -> void:
	var was := arm
	arm.carried()
	if arm != was:
		arm.carried()


## The light of what she has in her hands. While she puts the double-barrel away her sword is in the same drawing.
func _lights() -> void:
	if slung:
		sprite.lit(0, Vector2i.ZERO, -1, true)
		return
	sprite.lit(Edge.of(arm), _looks(), Edge.of(sword) if _has_both() else -1)


func _looks() -> Vector2i:
	return Vector2i(Edge.kind(arm.name), Edge.kind(sword.name))


func _has_both() -> bool:
	return sprite.clip.name.begins_with("on_")


## None in a swing, which leaves a light of its own, and none while she puts one weapon away and takes the other.
func _threads() -> void:
	var at := sprite.frame().at
	var none := state in [S.ATTACK, S.SLAM, S.CUT] or _has_both() or slung
	var plus := 0 if none else Edge.of(arm)
	var spins := state == S.DODGE or sprite.clip.name == "flip"           # it goes round and round her then
	for l: Lift in game.lifts:
		if l.on:
			for t in tails:
				t.goes_along(Vector2(0, l.y - l.last))
	for i in 2:
		var n: String = ["light", "light2"][i]
		var ends := pos + sprite.anchor(n, Vector2.ZERO)
		var there := at.has(n)
		if i == 0 and arm.get("chain_"):
			ends = (arm.get("chain_") as Chain).tip()
			there = true
		Edge.thread(tails[i], plus if there else 0, arm)
		tails[i].tick(ends, pos, dir, spins)


## After a kill the ground flies by: faster legs, a pale echo behind them, air that tears.
func _flow() -> void:
	flow = maxf(flow - FLOW_FADE, 0.0)
	var much := maxf(flow, game.drinks.pace(0.0))
	var speed := absf(pos.x - last.x)
	if much < 0.12 or speed < 0.12 or state not in [S.MOVE, S.ATTACK]:
		return
	if game.ticks % 6 == 0 and game.drinks.pace(0.0) == 0.0:              # Hot Sake has an echo of its own
		game.fx.ghost(sprite, last, Color(Fx.PALE, 0.8 * minf(much * 2.0, 1.0)), 9)
	if game.ticks % 5 == 0:
		game.fx.wind(pos + Vector2(-dir * 0.3, 0), dir, 1, 1.9, 1.7)


## force: how strong the blow was, without what the smith has done to the weapon. lost: the life it really took. blow: everything that belongs to this one blow has
## the same Dictionary, and it keeps in there what the blow has given back so far.
func won(kill: bool, force: float, lost := INF, blow := {}) -> void:
	if force > 0.0 and game.drinks.gives:
		var given: float = blow.get("won", 0.0)
		var back := minf(minf(force, lost) * RALLY_HIT, RALLY_MOST - given)
		blow.won = given + back
		if hp < rally:
			hp = minf(hp + back, rally)
	if kill:
		flow = minf(flow + FLOW_KILL, 1.0)
		wet_blade = wet_blade or not arm.is_gun


## Where the sash is tied: the back of the waist, whichever way the body is bent.
func _knot() -> Vector2:
	var hips := sprite.anchor("hips", Vector2(0, -1.02))
	var spine := sprite.anchor("neck", hips + Vector2(0, -0.70)) - hips
	var back := Vector2(spine.y, -spine.x).normalized() * dir
	return hips + spine * 0.34 + back * 0.15


## The whole drawing leans into every change of speed, by a few degrees, and swings back.
func _lean() -> void:
	var speed := pos.x - last.x
	var push := clampf((speed - speed_last) * 2.6, -0.11, 0.11)
	speed_last = lerpf(speed_last, speed, 0.55)
	if state != S.MOVE:
		push *= 0.3
	if look > 0:
		push = dir * PEERS * peers
	sprite.lean = lerpf(sprite.lean, push, 0.30)


## On her knees she lies along the slope. On her feet she stands up straight, whatever is under them.
func _tilt() -> void:
	var to := atan(level.steep(pos)) if state == S.SLIDE and rising < 4 else 0.0
	sprite.tilt = lerpf(sprite.tilt, to, 0.38) if absf(sprite.tilt - to) > 0.004 else to
	sash.lies = lerpf(sash.lies, 1.0 if state == S.SLIDE and rising == 0 else 0.0, 0.25)
	sash.kneels = look > 0
	sash.slope = steep_behind(1.0) if grounded else INF


## How steep the floor is on the way to a place so far behind her. At the foot of a slope that is not what is under her feet.
func steep_behind(far: float) -> float:
	var x := pos.x - dir * far
	var y := level.floor_below(x, pos.y - 1.2)
	return (pos.y - y) / (pos.x - x) if absf(pos.y - y) < far and level.steep(Vector2(x, y)) != 0.0 else level.steep(pos)


## Down counts when it is pressed, not while it is held: a stick has to come down all at once. Called once for every tick, also while
## time stands still.
func _feel_down() -> void:
	var deep := 0.0 if pad.slant else maxf(pad.y, pad.deep)
	straight = 0 if deep < LEVEL else straight + 1
	steers = steers + 1 if pad.x == side else 0
	side = pad.x
	pressed += 1
	var is_down := deep > DOWN
	if is_down and not was_down and straight <= FLICK and (deep > 0.98 or steers > FLICK or side == 0.0):      # a stick that is thrown over to the other side often lands on a slant
		pressed = 0
		if state != S.MOVE or not grounded or absf(went) > 0.05 or (left <= RECALLS and pad.x != 0.0):      # not from standing, however soon she runs after it. But a swing that has just let her go is not standing
			slide_buf = SLIDE_BUFFER
		if not _hole_near(HOLE_HELPS if pad.x != 0.0 else HOLE_NEAR).is_empty():      # before a low hole it does, and on the way there as soon as she is near enough
			slide_buf = SLIDE_BUFFER if state == S.MOVE and pad.x == 0.0 else HOLE_BUFFER
	if is_down and wall != 0 and pad.x == wall and grounded and not _hole_near().is_empty():      # she pushes against its edge with down held
		slide_buf = maxi(slide_buf, 2)
	was_down = is_down


func _remember() -> void:
	_feel_down()
	if pressed > 0:
		slide_buf = maxi(slide_buf - 1, 1 if state == S.ATTACK and was_down and pressed < SLIDE_LONGER else 0)
	var lost := 1
	if under():                                             # what is pressed in there waits until she is out. The last press wins
		lost = 0
		if pad.jump or pad.attack or pad.shoot or pad.dodge:
			jump_buf = 0
			attack_buf = 0
			shoot_buf = 0
			dodge_buf = 0
	jump_buf = JUMP_BUFFER if pad.jump else maxi(jump_buf - lost, 0)
	attack_buf = ATTACK_BUFFER if pad.attack else maxi(attack_buf - lost, 0)
	shoot_buf = SHOOT_BUFFER if pad.shoot else maxi(shoot_buf - lost, 0)
	dodge_buf = DODGE_BUFFER if pad.dodge else maxi(dodge_buf - lost, 0)
	heal_buf = HEAL_BUFFER if pad.heal and hp < hp_max else maxi(heal_buf - lost, 0)
	dodge_wait = maxi(dodge_wait - 1, 0)
	coyote = maxi(coyote - 1, 0)
	safe = maxi(safe - 1, 0)
	edge = maxi(edge - 1, 0)
	if combo_left > 0:
		combo_left -= 1
		if combo_left == 0:
			combo = 0


## While time is stopped the buttons still count, so nothing pressed during a hit is lost.
func remember_only() -> void:
	_feel_down()
	if pad.jump:
		jump_buf = JUMP_BUFFER
	if pad.attack:
		attack_buf = ATTACK_BUFFER
	if pad.shoot:
		shoot_buf = SHOOT_BUFFER
	if pad.dodge:
		dodge_buf = DODGE_BUFFER
	if pad.heal and hp < hp_max:
		heal_buf = HEAL_BUFFER


func _run(control := 1.0) -> void:
	if pad.x != 0.0:
		if signf(pad.x) != dir:
			ramp = 0.0
			ran = 99
			dir = signf(pad.x)
			if grounded and state == S.MOVE and absf(pos.x - last.x) > 0.07:      # a skid, while the legs already push the other way
				sprite.play("turn", true)
				game.fx.kick_up(pos + Vector2(-dir * 0.45, 0), -dir, 0.55)
				Sfx.play("step", -11.0, 0.8)
		ramp = maxf(ramp, RAMP_START)
		ramp += (1.0 - ramp) * RAMP
		vel.x += RUN * arm.run * ramp * pad.x * control * (1.0 + leap + FLOW_SPEED * game.drinks.pace(minf(flow * 1.6, 1.0)))
	else:
		ramp = 0.0
	if leap > 0.0:                                          # the air hardly takes it, the ground and a turn do
		leap = maxf(leap * 0.996 - (0.028 if grounded else 0.0) - (0.06 if pad.x * dir <= 0.0 or ramp < 0.5 or wall != 0 else 0.0), 0.0)
		if not grounded and leap > 0.2 and game.ticks % 6 == 0:
			game.fx.ghost(sprite, last, Color("4f8f8a"), 9)


func _move() -> void:
	if look > 0:
		_looks_on()
	if _try_dodge() or _try_heal() or _try_attack() or _try_shoot():
		return
	_try_jump()
	if _try_slide(left <= LETS_GO and pad.x != 0.0 and steers > 2):
		_slide()
		return
	if hold > 0:
		if pad.jump_held:
			vel.y -= JUMP_HOLD
			hold -= 1
		else:
			hold = 0
	physics()
	if landed > 0.0 and _try_slide():                       # out of the landing: no roll and no crouch in between
		_touches(minf(landed, 9.0))
		return
	_landing()
	if look > 0:
		return
	_run(0.0 if recoil > 0 and pad.x == dir else 1.0)
	if wall != 0 and _try_mantle():
		return
	if (wall != 0 and pad.x == wall) or asks > 0:
		_looks_in()


func _landing() -> void:
	if landed <= 0.0:
		return
	hold = 0
	if landed <= 0.4:
		return
	var f := clampf(landed, 0.0, 9.0)
	_touches(f)
	if state != S.MOVE:
		return
	if f > LONG_FALL and pad.x != 0.0:              # momentum is never lost: it goes into a roll
		tumble = 18
		_show("roll", true)
		sprite.seek(5)
		sprite.squash = Vector2.ONE
		ramp = 1.0
		Sfx.play("dodge", -11.0, 0.9)
	elif f > LONG_FALL:
		sprite.play("land_hard", true)
	else:
		sprite.play("land", true)


## What a landing does to the floor, and to the ear. f: from how high.
func _touches(f: float) -> void:
	game.fx.land(pos, f * 0.8)
	sprite.squash = Vector2(1.10 + f * 0.012, 0.90 - f * 0.012)
	Sfx.play("land", -9.0 + f * 0.9)
	if level.wet(pos):
		Sfx.play("splash", -15.0 + f, randf_range(0.9, 1.1))
	if f > LONG_FALL:
		game.kick(Vector2(0, 0.06 + 0.012 * f))


## Down and jump: through the boards she stands on. Returns whether they are any.
func _try_drop() -> bool:
	var cy := int(roundf(pos.y))
	var stair := level.on_boards(pos)
	var on_wood := stair
	for cx in range(int(floorf(pos.x - half + 0.01)), int(floorf(pos.x + half - 0.01)) + 1):
		if level.solid(cx, cy):
			on_wood = false
			break
		on_wood = on_wood or level.one_way(cx, cy)
	if not on_wood:
		return false
	jump_buf = 0
	drop_y = pos.y + 1.0 if stair else float(cy)
	grounded = false
	coyote = 0
	vel.y = 0.06
	poses_to = ""
	sprite.play("fall", true)
	return true


func _try_jump() -> bool:
	if jump_buf <= 0:
		return false
	if grounded and pad.y > 0.5 and state != S.SLIDE and not (slid < 12 and pressed > slid + DROPS) and _try_drop():      # a jump that comes a moment after the end of a slide is still the jump out of it
		return true
	tumble = 0
	var kneels := state == S.SLIDE or poses_to != ""
	poses_to = ""
	var second := not grounded and coyote <= 0
	if not second:
		vel.y = -JUMP
		hold = HOLD_TICKS
		game.fx.kick_up(pos, -pad.x, 0.75)
		if kneels and sprite.clip.name in ["slide", "low"]:              # she pushes herself off: the jump is already on its way while her knees leave the floor
			poses = SPRINGS.slice(0 if sprite.clip.name == "low" or sprite.index in [2, 3, 4] else 1)
			poses_to = "jump"
		else:
			sprite.play("jump", true)
		Sfx.play("jump", -10.0)
	elif air_jumps > 0:
		air_jumps -= 1
		vel.y = -AIR_JUMP
		bump.y = 0.0
		hold = 0
		game.fx.ring(pos + Vector2(0, -0.1), 0.95, Fx.FOAM, 0.22, 13)
		game.fx.fall_lines(pos + Vector2(0, 0.9), 3)
		_show("flip", true)
		Sfx.play("jump2", -8.0)
	else:
		return false
	jump_buf = 0
	coyote = 0
	grounded = false
	drop_y = NOWHERE
	sprite.squash = Vector2(0.88, 1.14)
	if state != S.MOVE:
		_go(S.MOVE)
	game.drinks.jumped(second)
	return true


# ------------------------------------------------------------------ mantle: ledges pull you up on their own
func _try_mantle() -> bool:
	if pad.x == 0.0 or signf(pad.x) != float(wall) or vel.y < -0.16:
		return false
	var cx := int(floorf(pos.x + (half + 0.1) * wall))
	var top := 0
	var found := false
	for cy in range(int(floorf(pos.y - 0.02)), int(floorf(pos.y - 1.75)) - 1, -1):
		if level.solid(cx, cy):
			top = cy
			found = true
	if not found:
		return false
	var to_x := float(cx) + (half + 0.06 if wall > 0 else 1.0 - half - 0.06)
	var foot := float(top)
	if level.folds(cx):                             # where a slope begins right at the edge, its floor is higher than the last whole cell
		for s: Array in level.slants.get(cx, []):
			var y := Level._high(s, to_x)
			if not s[4] and y < foot and y > float(top) - 1.0:
				foot = y
	var rise := pos.y - foot
	var limit := 1.05 if grounded else 1.75
	if rise > limit or rise < 0.02:
		return false
	for k in range(1, 3):
		if level.solid(cx, top - k) or level.solid(int(floorf(pos.x)), top - k):
			return false
	mantle_from = pos
	mantle_to = Vector2(to_x, foot)
	vel = Vector2.ZERO
	bump = Vector2.ZERO
	_go(S.MANTLE)
	sprite.play("mantle", true)
	Sfx.play("step", -8.0)
	return true


func _mantle() -> void:
	var n := 7 if mantle_from.y - mantle_to.y < 1.1 else 10
	var u := clampf(float(st) / n, 0.0, 1.0)
	pos.y = lerpf(mantle_from.y, mantle_to.y, ease(minf(u * 1.5, 1.0), 0.45))
	pos.x = lerpf(mantle_from.x, mantle_to.x, clampf(u * 1.9 - 0.9, 0.0, 1.0))
	if st >= n:
		pos = mantle_to
		grounded = true
		drop_y = NOWHERE                               # let go of boards and caught the edge beside them: they carry her again
		fall_from = pos.y
		game.fx.kick_up(pos, -dir, 0.35)
		ramp = 0.6
		vel.x = dir * 0.05
		_go(S.MOVE)


# ------------------------------------------------------------------ sword
func _try_attack(out_of_dodge := false, way := 0.0) -> bool:
	if attack_buf <= 0:
		return false
	tumble = 0
	draw_arm(sword)
	if not grounded and pad.y > 0.5 and level.floor_below(pos.x, pos.y) - pos.y > 1.2:
		attack_buf = 0
		vel.y = -0.10
		vel.x *= 0.3
		_begin_slam(false)
		return true
	attack_buf = 0
	var open := prey()
	if open:
		_cut_through(open)
		return true
	if way != 0.0 or pad.x != 0.0:
		dir = way if way != 0.0 else signf(pad.x)
	var running := grounded and _doing() == "run"
	_swing(game.drinks.opens(arm.choose(out_of_dodge), out_of_dodge))
	if running and arm.swings[swing].has("from_run"):          # the run itself was the wind-up
		st = arm.swings[swing].from_run
		sprite.seek(st)
	if not grounded:
		if air_swings < 3:
			vel.y *= 0.25
		air_swings += 1
	return true


## Starts a swing of the weapon in her hands.
func _swing(n: String) -> void:
	swing = n
	swing_hits.clear()
	for b in arm.blows(arm.swings[n]):
		swing_hits.append({})
	hold = 0
	_go(S.ATTACK)
	sprite.play(n, true)
	sprite.flip = dir < 0.0
	var a: Dictionary = arm.swings[n]
	for arc: Array in a.get("arcs", [a.arc] if a.has("arc") else []):
		game.fx.sweep(self, sprite, dir, arc[0], arc[1], arc[2], arc[3], arc[4], false, edge > 0, a.get("flat", false), arc[5] if arc.size() > 5 else "tip", a.get("teeth", 0.0))
	if not arm.is_gun:
		game.drinks.swings(n)


func _attack() -> void:
	var a: Dictionary = arm.swings[swing]
	if _breaks_off():
		return
	if st >= a.get("jump", a.hit + 3) and jump_buf > 0 and (grounded or air_jumps > 0) and _try_jump():
		return
	if st >= a.get("shoot", a.get("jump", a.hit + 3)) and _try_shoot():
		return
	_chase(a)
	if st == a.hit - 2 and grounded:
		_lunge(a.lunge)
	if a.has("glide") and st >= a.glide[0] and st < a.glide[1] and grounded:             # her own way: a long step straight through
		vel.x = dir * lerpf(a.glide[2], a.glide[3], (st - a.glide[0]) / float(a.glide[1] - a.glide[0]))
		if not level.goes_on(pos, pos.x + dir * (half + 0.4)) and swing != "rush":            # the rush out of a dodge may go over an edge
			vel.x = 0.0
	arm.swinging(a)
	if state != S.ATTACK:
		return
	a = arm.swings[swing]                                      # it may have gone over into another one
	var i := 0
	for b: Dictionary in arm.blows(a):
		_blow(a, b, swing_hits[i])
		i += 1
	var float_: float = a.get("weight", 1.0)
	if not grounded and air_swings <= 3 and st < 14 and not a.has("weight"):
		float_ = 0.35
	physics(float_)
	if not grounded:
		_run(0.85)
	if landed > 0.0 and swing in arm.air:
		_landing()
		if st > a.hit:
			_go(S.MOVE)
			return
	var next: int = game.drinks.waits(a.next, a)
	if st >= next and _try_heal():
		combo = 0
		return
	if (attack_buf > 0 or (pad.attack_held and arm.goes_on())) and st >= next:       # holding the button keeps the combo going
		attack_buf = ATTACK_BUFFER
		_advance()
		_try_attack()
		return
	if st >= game.drinks.waits(a.free, a) and (pad.x != 0.0 or not grounded or (slide_buf > 0 and not _hole_near().is_empty())):
		_advance()
		_go(S.MOVE)
		if slide_buf > 0 and grounded:
			_try_slide(true)
		return
	if sprite.finished():
		_advance()
		_go(S.MOVE)


## One blow of a swing: whatever it does not say itself is as the swing says.
func _blow(a: Dictionary, b: Dictionary, done: Dictionary) -> void:
	if st < b.hit - 5 or st >= b.hit + 6:
		return
	var r: Rect2 = b.get("reach", a.reach)
	if dir < 0.0:
		r.position.x = -r.position.x - r.size.x
	r.position += pos
	if st >= 2:
		game.swat(r, dir)
	if st < b.hit or st >= b.hit + 3:
		return
	var power: float = b.get("power", a.power)
	var stop: int = b.get("stop", a.stop)
	var crit := edge > 0
	if crit:
		power *= 2.0
	var big: bool = a.get("big", false)
	var n: int = game.strike(r, power, dir, a.kick, done, b.get("cut", a.cut), crit, big, arm)
	if st == b.hit:
		game.drinks.blow(r, power, b.get("cut", a.cut), big, crit, n)
	if n > 0:
		game.freeze(stop + (4 if crit else 0))
		if big or crit:
			game.punch(0.055 if big and crit else 0.035, pos + Vector2(dir * 1.4, -1.0))
		if big and crit:
			game.impact(3)
		edge = 0
		if not grounded and swing in arm.air:
			vel.y = minf(vel.y, -0.05)


func _advance() -> void:
	var i := arm.chain.find(swing)
	if swing == "rush":
		i = 0                                                      # the rush counts as the first blow of the chain
	combo = (i + 1) % arm.chain.size() if i >= 0 else 0
	combo_left = 26 if combo > 0 else 0


## A roll breaks off whatever she is doing. Mostly nothing else does: a jump only with a drink that says so.
func _breaks_off() -> bool:
	return _try_dodge() or (jump_buf > 0 and (grounded or air_jumps > 0 or coyote > 0) and game.drinks.breaks_off(false) and _try_jump())


## The step that belongs to a swing. Somebody who has just slipped out of reach is followed, so a chain never ends in thin air.
## It stays off when the player pulls the other way, and it never leads over an edge.
func _chase(a: Dictionary) -> void:
	if st >= a.hit or st < a.hit - 8 or pad.x * dir < 0.0:
		return
	var front: float = a.reach.position.x + a.reach.size.x
	var past: float = game.gap_ahead(pos, dir) - front              # how much too far away, below zero within reach
	if past > (CHASE if pad.x != 0.0 or combo > 0 else CHASE * 0.5) or past < -0.9:
		return
	var by := minf((past + 0.9) / (a.hit - st), CHASE_STEP if grounded else CHASE_STEP * 0.6)
	if grounded and not level.goes_on(pos, pos.x + dir * (half + 0.25 + by)):
		return
	step_x(by * dir)


func _lunge(power: float) -> void:
	var ahead: float = game.gap_ahead(pos, dir)
	if ahead < 1.5:
		power *= clampf((ahead - 0.55), 0.0, 1.0)
	elif pad.x == dir:
		power *= 1.5
	if not level.goes_on(pos, pos.x + dir * (half + 0.4)):
		power = 0.0
	vel.x += power * dir


# ------------------------------------------------------------------ gun
## The trigger. The gun comes into her hands by itself, and the next strike brings the sword back. Returns whether the shot is a move of
## its own: some guns fire while she goes on with whatever she does.
func _try_shoot() -> bool:
	if gun == null or (shoot_buf <= 0 and not (gun.on_the_move and arm != gun and pad.shoot_held and state in [S.MOVE, S.SLIDE])):
		return false
	shoot_buf = 0
	draw_arm(gun)
	if gun.shoot():
		tumble = 0
		return true
	if state in [S.MOVE, S.DODGE, S.SLIDE]:
		return false
	_go(S.MOVE)                                                # but not with a swing: that belongs to the sword
	return true


# ------------------------------------------------------------------ the cut straight through
## Who can be cut through right now: the one whose blow was just rolled through, wherever it stands, or anybody ahead who is off balance.
func prey() -> Mob:
	var best: Mob = null
	var near := CUT_REACH
	var way := signf(pad.x) if pad.x != 0.0 else dir
	for m: Mob in game.mobs:
		var d := m.pos.x - pos.x
		if not m.alive() or m.held > 0 or absf(d) >= CUT_REACH or not (edge > 0 or m.open()):      # whoever is further away does not count: the way to them along the ground would cost too much
			continue
		var theirs := edge > 0 and is_instance_valid(rival) and m == rival
		var down := m.middle().y - (along(m.pos.x) - 1.0)
		if (signf(d) != way and absf(d) > 0.4 and not theirs) or (absf(down) > 1.35 and not (theirs and _dives(down))):
			continue
		var gap := absf(d) - (2.0 if theirs else 0.0)
		if gap < near and level.sees(pos + Vector2(0, -1.0), m.middle()):
			near = gap
			best = m
	return best


## In the air, and he stands so far below her: may she cut her way down to him?
func _dives(down: float) -> bool:
	return down > 1.35 and down < CUT_REACH and not grounded and game.drinks.dives(false)


## He sinks, and then he stands behind them. The blow itself lands later: nothing stops the player from going on in the meantime.
func _cut_through(m: Mob) -> void:
	if absf(m.pos.x - pos.x) > 0.05:
		dir = signf(m.pos.x - pos.x)
	edge = 0
	rival = null
	hold = 0
	combo = 0
	tumble = 0
	vel = Vector2.ZERO
	bump = Vector2.ZERO
	cuts_done += 1
	cut_from = pos.x
	cut_high = pos.y
	cut_dives = 0.0
	cut_whom = m.get_instance_id()
	var goal := m.pos.x + dir * (m.half + half + 1.5)
	if _dives(m.middle().y - (along(m.pos.x) - 1.0)):
		cut_dives = (minf(m.middle().y + 1.0, level.floor_below(m.pos.x, m.middle().y)) - pos.y) / absf(goal - pos.x)
	cut_to = _far_side(goal)
	game.slow_left = 0
	_go(S.CUT)
	game.drinks.swings("cut")
	sprite.play("iai", true)
	sprite.squash = Vector2(1.06, 0.94)
	Sfx.play("sheath", -5.0)
	game.punch(0.05, Vector2(m.pos.x, pos.y - 1.0))


## Where her feet are at x, on the way of a cut.
func _cut_at(x: float) -> float:
	return cut_high + absf(x - cut_from) * cut_dives if cut_dives > 0.0 else along(x)


## As far as the floor goes on and no wall is in the way.
func _far_side(goal: float) -> float:
	var at := pos
	while (goal - at.x) * dir > 0.0:
		var next := Vector2(at.x + dir * 0.2, at.y)
		if grounded:
			next.y = minf(level.path(at, next.x, 0.26, downward), 1e9)
			if next.y >= 1e9 or not level.goes_on(next, next.x + dir * half):
				return at.x
		elif cut_dives > 0.0:
			next.y = _cut_at(next.x)
		else:
			next.y = minf(next.y, _lifted(next))
		var cx := int(floorf(next.x + dir * half))
		for cy in range(int(floorf(next.y - tall + 0.02)), int(floorf(next.y - 0.02)) + 1):       # in the air the feet can be anywhere between two rows
			if level.blocks(cx, cy, int(dir), next, drop_y):
				return at.x
		at = next
	return goal


func _cut() -> void:
	if st == 5:                                             # everybody on the way stands still from now on
		cut_down = _cut_at(cut_to) - pos.y
		var way := Rect2(minf(cut_from, cut_to), pos.y - 1.9 + minf(cut_down, 0.0), absf(cut_to - cut_from), 1.9 + absf(cut_down)).grow_side(SIDE_RIGHT if dir > 0.0 else SIDE_LEFT, 0.3)
		var n := 0
		var blow := {}                                      # all of them open by one and the same cut
		var row: Array[Mob] = game.mobs.duplicate()
		row.sort_custom(func(a: Mob, b: Mob) -> bool: return (b.pos.x - a.pos.x) * dir > 0.0)      # they open one after the other, as the blade went
		for m: Mob in row:
			if m.alive() and way.intersects(m.box()) and (cut_dives == 0.0 or m.get_instance_id() == cut_whom or game._crosses(m.box().grow(0.7), pos + Vector2(0, -1.0), Vector2(cut_to, pos.y + cut_down - 1.0))):
				game.cut_later(m, CUT_OPENS + 3 + n * 4, CUT_POWER, dir, arm, blow)
				n += 1
		game.fx.flash_step(Vector2(cut_from - dir * 0.6, pos.y - 1.02), Vector2(cut_to + dir * 1.9, pos.y - 1.02 + cut_down))
		game.fx.kick_up(pos, -dir, 1.0)
		Sfx.play("iai", -2.0)
		Sfx.hush(CUT_OPENS + 3)
		wet_blade = true
	if st in [6, 7, 8]:
		game.fx.ghost(sprite, pos, Color("4f8f8a"), 8 + st)
		var to := lerpf(cut_from, cut_to, [0.42, 0.86, 1.0][st - 6])
		pos = Vector2(to, _cut_at(to))
		fall_from = pos.y if cut_dives > 0.0 else fall_from
	if st > 8:
		physics()
		if st == 9:
			game.fx.wind(pos + Vector2(dir * 0.6, 0), dir, 6, 1.6, 3.2)
			game.fx.kick_up(pos + Vector2(dir * 0.8, 0), dir, 0.7)
	if st > 8 and st < CUT_NEXT:                            # nothing moves but the camera, which creeps closer
		game.punch(0.050 + 0.0022 * (st - 8), pos + Vector2(-dir * 1.6, -1.1))
	if st < 14:
		return
	combo = 1
	combo_left = 30
	if _try_dodge() or (jump_buf > 0 and _try_jump()):
		return
	if st < CUT_NEXT:                                       # the beat belongs to the cut; a strike pressed in it comes right after
		if attack_buf > 0:
			attack_buf = ATTACK_BUFFER
	elif attack_buf > 0 or pad.attack_held:
		attack_buf = ATTACK_BUFFER
		_go(S.MOVE)
		_try_attack()
	elif pad.x != 0.0 or not grounded:
		_go(S.MOVE)
	elif sprite.finished():
		_go(S.MOVE)
		if arm.rise >= 0:
			sprite.play("rush", true)                       # comes up out of the lunge
			sprite.seek(arm.rise)


# ------------------------------------------------------------------ dodge: always available, always safe
func _try_dodge() -> bool:
	if dodge_buf <= 0 or dodge_wait > 0 or state == S.DODGE:
		return false
	game.drinks.will_roll()
	dodge_buf = 0
	if pad.x != 0.0 and out > 1:                            # out of a low hole she rolls on, not back against its edge
		dir = signf(pad.x)
	_go(S.DODGE)
	vel.x = dir * 0.20
	vel.y *= 0.2
	bump = Vector2.ZERO
	hold = 0
	combo = 0
	tumble = 0
	_show("roll", true)
	Sfx.play("dodge", -7.0)
	game.fx.wind(pos, dir, 5, 1.5, 2.4)
	if grounded:
		game.fx.kick_up(pos, -dir, 0.9)
	game.drinks.rolled()
	return true


func _dodge() -> void:
	if wall == int(dir) and _edge_off(level.hole_ahead(pos + Vector2(dir * half, 0), dir, 0.05)) < 0.05:
		asks = LOOK_ASKS                                    # rolled against its edge: when she is up again she looks what that is
	if st > 3 and _try_slide():                             # beside a low hole down leads out of it
		dodge_wait = DODGE_WAIT
		_slide()
		return
	if shoot_buf > 0 and gun and gun.on_the_move and (arm == gun or st < 12):
		_try_shoot()
	if st in [2, 7, 13] and slips() >= 0:               # far enough apart that they never pile up
		game.fx.ghost(sprite, pos, Fx.HOT if edge > 0 else Color("4f8f8a"), 11)
	if st > 9 and jump_buf > 0 and (grounded or coyote > 0 or air_jumps > 0):
		dodge_wait = DODGE_WAIT
		var keep := vel.x
		if _try_jump():
			vel.x = keep
			ramp = 1.0
			leap = LEAP
			game.fx.wind(pos + Vector2(0, -0.2), dir, 6, 1.7, 3.0)
			Sfx.play("dodge", -13.0, 1.35)
			return
	physics(0.55)
	vel.x += DODGE_PUSH * dir * (1.0 if grounded else 0.8)
	if wall != 0 and _try_mantle():
		dodge_wait = DODGE_WAIT
		return
	if wall != 0 and game.drinks.meets_wall():
		return
	if game.drinks.rolling():
		return
	var crowded: bool = game.inside_mob(box()) and st < DODGE_TICKS + 8
	if st >= DODGE_TICKS and not crowded:
		vel.x *= 0.75
		ramp = 0.8
		dodge_wait = DODGE_WAIT
		_go(S.MOVE)
	elif st >= 15 and attack_buf > 0:
		dodge_wait = DODGE_WAIT
		_go(S.MOVE)
		_try_attack(true)
	elif st >= 15 and shoot_buf > 0 and gun:
		dodge_wait = DODGE_WAIT
		_go(S.MOVE)
		_try_shoot()


## Called when an enemy's hit passes through a dodge. area: where that blow lands, if it lands anywhere. what: the arrow, the hook or the wave, if it was one.
func slipped(by: Mob = null, area := Rect2(), what: Shot = null) -> void:
	var t := slips()
	if t > PERFECT:
		game.drinks.spared()
	if t < 0 or t > PERFECT:
		return
	var first := edge < 60
	if first:
		edge = 75
		rival = by
		game.note("perfect dodge")
		game.slow(18, 0.26)
		game.impact(2)
		game.punch(0.04, pos + Vector2(0, -1.0))
		game.fx.rays(pos + Vector2(0, -1.0), 1.5, Fx.HOT)
		Sfx.play("perfect", -5.0)
	game.drinks.slipped(by, area, what, first)


# ------------------------------------------------------------------ the knee slide: down while she runs
## The seven drawings of it: down with 0 and 1, held with 2 to 4, up with 5 and 6. Between two of them lies up to half a cell, so for a tick
## or two her upper body is turned and moved on its way (InkSprite.bent): [drawing, degrees to the front, how far to the front, how far down].
const SINKS := [[0, 0.0, 0.0, 0.0], [0, -14.0, -0.04, 0.09], [1, 9.0, 0.02, -0.05], [1, 3.0, 0.0, -0.01], [1, 0.0, 0.0, 0.0]]
const RISES := [[4, 12.0, 0.02, -0.04], [4, 27.0, 0.05, -0.10], [5, -8.0, -0.02, 0.04], [5, 5.0, 0.01, -0.05], [6, -9.0, -0.01, 0.08], [6, -3.0, 0.0, 0.02], [6, 0.0, 0.0, -0.05]]
const SPRINGS := [[4, 17.0, 0.03, -0.07], [5, -4.0, -0.01, 0.0], [6, -6.0, 0.0, -0.09]]      ## the way into a jump is shorter


## Every room is better with it. It costs nothing and it is worth nothing, but the ground flies by. let_go: a swing has just let her go, so
## she need not run yet.
func _try_slide(let_go := false) -> bool:
	if slide_buf <= 0 or not grounded:
		return false
	var to := _hole_near()
	if to.is_empty() and (state == S.DODGE or not (let_go or (ran <= 4 and pad.x * dir >= 0.0))):
		return false
	slide_buf = 0
	if not Moves.has("slide"):
		if not to.is_empty():
			asks = LOOK_ASKS
		return false
	if to.is_empty():
		if let_go and pad.x != 0.0:
			dir = signf(pad.x)
	elif pad.x != 0.0:
		dir = signf(pad.x)
	hole = to
	through = false
	if _stopped_in() < 0.4 or (wall == int(dir) and to.is_empty()):            # right in front of somebody she cannot get past
		return false
	var now := absf(went)
	var k := _pace()
	slide = clampf(now, 0.93 * RUNS * k, SLIDE_MOST)
	fresh = 0
	if not to.is_empty() and now < 0.7 * RUNS:              # from standing: she gathers speed while she sinks
		slide = maxf(now, HOLE_GATHERS)
		fresh = SLIDE_HOLD
	elif slid > SLIDE_WAIT:
		slide = maxf(slide, minf(SLIDE_PUSH * k, SLIDE_MOST))
		fresh = SLIDE_HOLD
	hold = 0
	tumble = 0
	leap = 0.0
	bump.x = 0.0
	among = 0
	spurred = 0
	tripped.clear()
	_go(S.SLIDE)
	rising = 0
	sprite.squash = Vector2(1.10, 0.92)
	wake.begins(slide > now + 0.01)
	return true


## Her own speed on foot: what she carries and how much she has just won.
func _pace() -> float:
	return arm.run * (1.0 + FLOW_SPEED * game.drinks.pace(minf(flow * 1.6, 1.0)))


func _slide() -> void:
	if under():
		_goes_under()
		return
	if _try_dodge():
		return
	if st < SHY and pad.x == -dir:                          # no slide was meant, only a turn
		vel.x = dir * minf(slide, RUNS) * FRICTION
		_go(S.MOVE)
		slid = 99
		_run()
		return
	if jump_buf > 0:
		var share := clampf(float(st) / SLIDE_FULL, 0.0, 1.0)
		vel.x = dir * minf(slide, SLIDE_LEAP)
		if pressed <= DROPS and pad.y > 0.5 and _try_drop():
			_go(S.MOVE)
			_move()
			return
		if _try_jump():
			ramp = 1.0
			leap = LEAP * share
			if pad.x == 0.0:                                # the stick points straight down: some of it carries her all the same
				bump.x = dir * 0.5 * slide
			game.fx.wind(pos + Vector2(0, -0.2), dir, 6, 1.7, 3.0)
			Sfx.play("dodge", -13.0, 1.35)
			_move()
			return
	if attack_buf > 0 and st >= 3:
		vel.x = dir * slide
		var way := -dir if _behind_her() else 0.0
		_go(S.MOVE)
		_try_attack(true, way)
		lifts = state == S.ATTACK
		return
	vel.x = dir * slide
	if _try_shoot():
		return
	if heal_buf > 0:                                        # she drinks when she is up again
		heal_buf = HEAL_BUFFER
	if not through:
		hole = level.hole_ahead(pos + Vector2(dir * half, 0), dir, HOLE_HELPS)
	_speed()
	var gap := _stopped_in()
	vel.x = dir * minf(slide, maxf(gap, 0.0))
	vel.y = 0.0
	if _goes_in():
		return
	physics()
	_trip()
	if wall != 0 and _try_mantle():
		return
	if not grounded:
		_flies_on()
		return
	if wall == int(dir) and not hole.is_empty():            # at its edge, and she did not mean to go in; or she is out, and there the room ends
		_go(S.MOVE)
		return
	if (wall == int(dir) or gap < slide) and slide > 0.0:
		_clangs(stopper if gap < slide else null)
		return
	if rising >= SLIDE_RISE or (rising >= 3 and pad.x == -dir) or (slide < SLIDE_OVER * _pace() and pad.x == dir and rising > 0 and among == 0 and slide > 0.0):
		vel.x = dir * slide * FRICTION
		ramp = clampf(slide / (RUNS * _pace()) - 0.07, 0.0, 0.9) if pad.x == dir else 0.0      # what she has won she pays back here: running stays the way to get on
		_go(S.MOVE)
		_run()


## On the flat it holds its speed for a moment and then fades, less with every tick. Downhill she wins speed for as long as it goes down,
## uphill it is soon gone.
func _speed() -> void:
	if st == 0:                                             # the first step is the push itself
		return
	var k := _pace()
	var down := level.steep(pos) * dir
	var ends := SLIDE_OVER * k
	if rising > 0:
		rising += 1
	if down > 0.05 and rising == 0:
		fresh = SLIDE_HOLD
		if slide < SLIDE_ROLLS:
			slide = minf(slide + 0.008, SLIDE_ROLLS)
		slide = maxf(slide, minf(slide + SLIDE_GAIN * down, SLIDE_MOST))
		if pad.x == -dir:
			slide -= 0.020
	elif rising > 0 and pad.x != dir:                       # nobody pushes: she comes to rest on the spot
		slide *= 0.80
	elif fresh > 0 and down > -0.05 and pad.x != -dir:
		fresh -= 1
	else:
		var fade := 0.0004 + SLIDE_FADE * (1.0 if down > -0.05 else 0.4) * maxf(slide / k - SLIDE_OVER, 0.0) + 0.006 * maxf(-down, 0.0)
		slide = maxf(slide - fade * k - (0.012 if pad.x == -dir else 0.0), 0.0)
	if spurred > 0:
		spurred -= 1
		slide = maxf(slide, 0.19 * k)
	if not hole.is_empty() and rising == 0:
		if through:
			if _wall_within(SLIDE_RISE * ends + 0.35):       # the room behind it is small: she is up again before its wall
				rising = 1
				wake.ends()
				return
		elif pad.x != -dir and slide < HOLE_PACE:
			slide = minf(slide + (HOLE_GATHERS if fresh > 0 else 0.006), HOLE_PACE)
			return
	var over := slide <= (ends + (0.007 if pad.x == dir else 0.004) * k)
	if not over or rising > 0:
		return
	var room := Rect2(pos.x - half, pos.y - tall, half * 2.0, tall).grow_side(SIDE_RIGHT if dir > 0.0 else SIDE_LEFT, ends * SLIDE_RISE)
	if among < 24 and game.inside_mob(room):                # she never gets up inside of somebody, and she does not creep out from under him
		among += 1
		slide = maxf(slide, 0.17 * k)
		return
	among = 0
	rising = 1
	wake.ends()


## The floor is gone from under her knees: on through the air, as fast as she was, and on the way she comes up.
func _flies_on() -> void:
	var fast := slide
	var up := mini(rising, RISES.size() - 1)
	_go(S.MOVE)
	if sprite.clip.name in ["slide", "low"]:
		poses = RISES.slice(up)
		poses_to = "apex"
	if pad.x == dir:
		ramp = 1.0
		leap = clampf(fast / (RUNS * _pace()) - 1.0, 0.0, LEAP)
		_run()
	else:
		vel.x = 0.0
		bump.x = dir * fast * 0.9
	game.fx.wind(pos + Vector2(0, -0.1), dir, 3, 0.9, 2.2)


# ------------------------------------------------------------------ a low hole: one cell high, and only there she is no higher than on her knees
## Is she under its edge right now?
func under() -> bool:
	return tall < TALL


## The one she could go into from here: ahead of her, or where the stick points, on the same floor. {}: none.
func _hole_near(far := HOLE_NEAR) -> Dictionary:
	if level.holes.is_empty():
		return {}
	var way := signf(pad.x) if pad.x != 0.0 else dir
	return level.hole_ahead(Vector2(pos.x + way * half, pos.y if grounded else level.floor_below(pos.x, pos.y)), way, far)      # in the air: from where she will land


## How far she is from its edge, the one she faces. INF: from none.
func _edge_off(to: Dictionary) -> float:
	return INF if to.is_empty() else (to.x0 - pos.x if dir > 0.0 else pos.x - to.x1) - half


## The step that takes her under the edge. Returns whether she has taken it. She is down before that: until then she comes no nearer than the edge.
func _goes_in() -> bool:
	if hole.is_empty() or through or rising > 0:
		return false
	var gap := _edge_off(hole)
	if gap > slide:
		return false
	if st < HOLE_SINKS:
		vel.x = dir * maxf(gap - 0.001, 0.0)
		return false
	_goes_under(gap + 0.01)
	return true


## Nothing stops her in there, nothing turns her, and she does not get up. least: the first step has to take her past the edge.
func _goes_under(least := 0.0) -> void:
	through = true
	out = 0
	tall = SLIDE_LOW
	if slide < HOLE_PACE:
		slide = minf(slide + HOLE_GATHERS, HOLE_PACE)
	else:
		slide = maxf(slide - 0.0004 - SLIDE_FADE * maxf(slide / _pace() - SLIDE_OVER, 0.0) * _pace(), HOLE_PACE)
	slide = maxf(slide, least)
	fresh = 0
	spurred = 0
	among = 0
	rising = 0
	bump = Vector2.ZERO
	vel = Vector2(dir * slide, 0.0)
	for w: Barrier in game.walls:                           # a wall of light at the other end does not hold her in there: it breaks
		if w.stands() and w.box().grow(0.05).intersects(box().merge(Rect2(box().position + vel, box().size))):
			w.struck(Barrier.LIFE * 2.0, dir, pos.y - 0.4, dir, true)
	physics()
	_trip()
	if not level.hole_at(pos, half).is_empty():
		return
	tall = TALL
	looks_at[hole.x0] = true                                # she knows this one now
	lets.clear()
	for m: Mob in game.mobs:                                # whoever stands right behind it cannot keep her in there: she goes past him
		var d := (m.pos.x - pos.x) * dir
		if m.alive() and d > -m.half and d < m.half + 1.6 and absf(m.pos.y - pos.y) < 1.2:
			lets[m] = true


## She goes down on one knee before it, looks in and gets up again: the drawings of a hard landing, the lowest of them held. [drawing, ticks]
const LOOKS := [[4, STEPS_BACK], [3, 4], [2, 4], [1, 5], [0, 36], [1, 6], [2, 5], [3, 5], [4, 4]]
const LOOK_ASKS := 40
const FORGETS := 12.0           ## so far away from it, as long as she lacks the move, she has not seen it any more
const PEERS := 0.055            ## and down there she leans in: so far to the front for every cell of her height. Bent, her blade would not stay straight


## At the edge of a low hole, and she does not go in: because she lacks the move, or nobody has told her yet that down is the key. Then she looks what
## is in there. Once for every time she comes here, and with the move only the first time. Never while somebody is near.
func _looks_in() -> void:
	if not grounded or state != S.MOVE:
		return
	var to := level.hole_ahead(pos + Vector2(dir * half, 0), dir, HOLE_NEAR)
	if to.is_empty() or (_edge_off(to) > 0.05 and absf(went) > 0.02) or (_edge_off(to) > 0.05 and asks == 0):
		return
	var bars := not Moves.has("slide")
	var asked := bars and asks > 0
	asks = 0
	var looks: bool = not game.close_by(pos, 9.0) and (asked or not looks_at.has(to.x0))
	if asked or (bars and (looks or ran < 2)):              # she runs up against it, or wants to get in: it answers, also when it is no time to look
		game.lesson.rattles(to)
	if not looks:
		return
	looks_at[to.x0] = true
	look = 1
	look_x = pad.x
	ramp = 0.0
	vel.x = 0.0
	back = maxf(KNEELS_OFF.get(sprite.who, KNEELS_OFF.hero) - half - _edge_off(to), 0.0)


## It is over as soon as she is asked for anything else. She may go on pushing against the edge all the while.
func _looks_on() -> void:
	if look <= STEPS_BACK:
		bump.x = -dir * back * (smoothstep(0.0, 1.0, float(look) / STEPS_BACK) - smoothstep(0.0, 1.0, float(look - 1) / STEPS_BACK))
	elif look == STEPS_BACK + 1:
		bump.x = 0.0
	look += 1
	var last_ := 0
	for q: Array in LOOKS:
		last_ += q[1]
	if pad.x == 0.0:
		look_x = 0.0
	var other := (pad.x != 0.0 and pad.x != look_x) or pad.shoot_held or maxi(maxi(jump_buf, attack_buf), maxi(maxi(shoot_buf, dodge_buf), heal_buf)) > 0
	if look > last_ or not grounded or other or (slide_buf > 0 and Moves.has("slide")):
		look = 0


## Which drawing of it that is. While she is down there she leans a little further in, and back (_lean).
func _peers() -> void:
	var t := look - 1
	for q: Array in LOOKS:
		if t < q[1]:
			var u: float = float(t) / q[1]
			peers = smoothstep(0.0, 0.3, u) * (1.0 - smoothstep(0.62, 1.0, u)) if q[0] == 0 else 0.0
			_pose([q[0], 0.0, 0.0, 0.0], "land_hard")
			return
		t -= q[1]


## Is there a wall ahead of her, no further away than that?
func _wall_within(far: float) -> bool:
	for k in range(1, ceili(far) + 1):
		var cx := floori(pos.x + dir * (half + minf(k, far)))
		if level.solid(cx, floori(pos.y) - 1) or level.solid(cx, floori(pos.y) - 2):
			return true
	return false


## How far she can go before she meets somebody who does not let her through (stopper).
func _stopped_in() -> float:
	var best := INF
	var behind_it := INF                                    # who stands on the other side of a low hole is none of her concern yet
	if not hole.is_empty() and not through:
		behind_it = _edge_off(hole) + half
	for m: Mob in game.mobs:
		var d := (m.pos.x - pos.x) * dir
		if d > behind_it or (through and lets.has(m)):
			continue
		if d > 0.0 and d < 4.0 and m.alive() and absf(m.pos.y - pos.y) < 1.2 and m.stops_her(dir) and d - m.half - 0.62 < best:
			best = d - m.half - 0.62
			stopper = m
	return best


## There the slide ends with a clang: she is thrown back onto her feet, half a cell. She can do everything at once but push on. m: who it is,
## null: a wall.
func _clangs(m: Mob) -> void:
	var k := clampf(slide / SLIDE_PUSH, 0.4, 1.0)
	var at := Vector2(pos.x + dir * (half + 0.1), pos.y - 0.70)
	if m:
		at = Vector2(m.pos.x - dir * (m.half + 0.10), pos.y - 0.95)
		game.freeze(3)
		game.fx.star(at, 0.62 * k)
		game.fx.ring(at, 0.85 * k, Fx.FOAM, 0.85, 9)
		game.fx.sparks(at, -dir, 11, 0.40, Fx.HOT)
		m.sway_v += dir * 0.05 / maxf(m.heavy, 0.8)
		m.shake = 1.0
		Sfx.play("block", -4.0, randf_range(0.86, 0.94))
	else:
		game.fx.sparks(at, -dir, 4, 0.30)
	wake.hits(wall != 0)
	slide = 0.0
	_go(S.MOVE)
	vel = Vector2.ZERO
	ramp = 0.0
	recoil = 10 if m else 6
	bump.x = -dir * (0.066 if m else 0.030) * k
	sprite.play("run_stop", true)
	sprite.squash = Vector2(0.90, 1.08)


## Somebody whose feet she has just had, and she is already past him: a strike goes that way, not into thin air.
func _behind_her() -> bool:
	var near := false
	for m: Mob in game.mobs:
		var d := (m.pos.x - pos.x) * dir
		if not m.alive() or absf(m.pos.y - pos.y) > 2.0:
			continue
		if tripped.has(m) and d < 0.5:                          # that near the cut would begin beyond him
			near = near or d > -1.6
		elif d > 0.0 and d < 3.2:                               # somebody is ahead of her
			return false
	return near


## Whoever is light goes over her, once. She only gets faster by it.
func _trip() -> void:
	if rising > 3:
		return
	var way := box().merge(Rect2(last.x - half, last.y - SLIDE_LOW, half * 2.0, SLIDE_LOW)).grow_side(SIDE_RIGHT if dir > 0.0 else SIDE_LEFT, 0.2)
	for m: Mob in game.mobs:
		if m.alive() and not tripped.has(m) and m.grounded and not m.flies and m.held == 0 and way.intersects(m.box()) and not m.stops_her(dir):
			if tripped.is_empty():
				game.freeze(3)
			tripped[m] = true
			spurred = 6
			m.trip(dir)


## Shows one drawing of the slide, or of another clip, bent.
func _pose(p: Array, of := "slide") -> void:
	if sprite.clip.name != of:
		sprite.play(of, true)
	var t := 0
	for k in int(p[0]):
		t += sprite.clip.frames[k].ticks
	sprite.rate = 0.0
	sprite.seek(t)
	sprite.bent = Vector3(deg_to_rad(p[1]), p[2], p[3])


const LOWEST := 3               ## two ticks of the first drawing of "low" lie between the slide and the others of it


## Is she so near the edge, or so little out of there, that she has to lie lower?
func _keeps_low() -> bool:
	if hole.is_empty() or rising > 0:
		return false
	if through:
		return under() or (pos.x - hole.x1 if dir > 0.0 else hole.x0 - pos.x) < HOLE_HEAD
	return st >= HOLE_SINKS and _edge_off(hole) < HOLE_LOWERS


## Down, held for as long as it lasts, and up again. Which drawing it is follows from where she is in it.
func _kneel() -> void:
	var to := LOWEST if _keeps_low() else 0
	ducks += signi(to - ducks)
	if ducks > 0 and sprite.clip.name in ["slide", "low"] and sprite.clips.has("low"):
		var u := st - SINKS.size()
		_pose([0, 0.0, 0.0, 0.0] if ducks < LOWEST else [1 + maxi(u, 0) / 4 % 3, sin(u * 0.17) * 1.6, 0.0, 0.004 * sin(u * 2.1)], "low")
		return
	if not sprite.clip.name in ["slide", "low"]:
		var tip := sprite.anchor("tip", Vector2.ZERO)
		sprite.bent = Vector3.ZERO
		sprite.play("slide", true)
		if arm.sweeps_by:
			swings_by(tip, sprite.anchor("tip", Vector2.ZERO))
	if rising > 0:
		_pose(RISES[mini(rising, SLIDE_RISE) - 1])
	elif st < SINKS.size():
		_pose(SINKS[st])
	else:                                                   # the ground shakes her: she leans back into it, the faster the further, and rides it
		var t := st - SINKS.size()
		var much := minf(t / 10.0, 1.0)
		var wild := inverse_lerp(SLIDE_OVER, SLIDE_MOST, slide)
		var rides := sin(t * 0.17) * 3.4 + sin(t * 0.41 + 1.0) * 1.5
		var jolts := sin(t * 2.1) * sin(t * 0.77 + 0.6)
		_pose([2 + t / 4 % 3, much * (rides - 5.0 * wild + jolts * 1.3), 0.0, much * jolts * (0.016 + 0.014 * wild)])


## Some blades are behind her when she runs and ahead of her on her knees, with no drawing in between: for a moment a thin light shows the
## way the point took, low past her side. a, b: from her feet.
func swings_by(a: Vector2, b: Vector2) -> void:
	var wide := absf(b.x - a.x)
	if a.x * b.x > 0.0 or wide < 1.0:
		return
	var deep := clampf((-0.12 - (a.y + b.y) * 0.5) / wide, 0.0, 0.17)      # not through the floor
	var down := b.x * dir > 0.0
	game.fx.slash(pos + a, pos + b, deep * signf(b.x - a.x), 0.070 if down else 0.050, 8 if down else 6)


# ------------------------------------------------------------------ slam: down + strike in the air
## full: it comes out of a leap, with all the weight, from however low.
func _begin_slam(full: bool) -> void:
	_go(S.SLAM)
	slam_from = pos.y
	slam_full = full
	hold = 0
	slide_buf = 0                                           # down belongs to the blow
	sprite.play("slam_fall", true)
	Sfx.play("swing3", -7.0, 0.8)
	game.drinks.swings("slam")


## The leap of a heavy sword goes straight over into the blow from above.
func fall_with_it() -> void:
	combo = 0
	vel.y *= 0.4
	vel.x *= 0.6
	_begin_slam(true)


func _slam() -> void:
	if _breaks_off():
		return
	drop_y = NOWHERE if slam_full else pos.y + 3.0           # she breaks through boards, but out of a leap she lands where she stood
	if st > 5:
		vel.y += 0.012
	physics(1.6 if st > 5 else 0.1)
	if st > 5:
		game.fx.fall_lines(pos, 2)
		if st % 4 == 0:
			game.fx.ghost(sprite, pos, Color("4f8f8a"), 9)
	if grounded:
		drop_y = NOWHERE
		_go(S.SLAM_LAND)
		sprite.play("slam_land", true)
		if arm.slam.has("arc"):
			var a: Array = arm.slam.arc
			game.fx.sweep(self, sprite, dir, a[0], a[1], a[2], a[3], a[4], false, edge > 0)
		if arm.slam.get("hit", 0) == 0:
			_crash()


## Everything it does to the floor and to whoever stands on it.
func _crash() -> void:
	var s := arm.slam
	var far := pos.y - slam_from >= 6.0
	var k := 1 if far or slam_full else 0
	var r: float = s.wide[k]
	swing_hits = [{}]
	var tilt := absf(level.steep(pos)) * r                   # on stairs it reaches as far up and down as the steps do
	var area := Rect2(pos.x + dir * s.ahead - r, pos.y - 1.8 - tilt, r * 2.0, 2.2 + tilt * 2.0)
	var n: int = game.strike(area, s.power[k], 0.0, 0.22, swing_hits[0], 86.0, edge > 0, true, arm)
	if s.has("over"):                                        # whoever is in the way of the blade over all that
		var o: Rect2 = s.over
		if dir < 0.0:
			o.position.x = -o.position.x - o.size.x
		o.position += pos
		n += game.strike(o, s.power[k], 0.0, 0.22, swing_hits[0], 86.0, edge > 0, true, arm)
	game.drinks.slammed(area, s.power[k], edge > 0, n)
	edge = 0
	game.fx.quake(pos + Vector2(dir * s.crack, 0), r)
	game.kick(Vector2(0, s.shake[k]))
	game.birds.scare(pos, 9.0 if k == 1 else 7.0)
	game.punch(0.05 if k == 1 else 0.025, pos + Vector2(0, -0.5))
	if k == 1 and n > 0:
		game.impact(3)
	game.freeze(s.stop[1] if n > 0 else s.stop[0])
	Sfx.play("slam", -1.0 if k == 1 else -4.0)


func _slam_land() -> void:
	physics()
	if st == arm.slam.get("hit", 0):
		_crash()
	if _breaks_off():
		return
	if (st > arm.slam.jump and jump_buf > 0 and _try_jump()) or (st > arm.slam.get("shoot", arm.slam.jump) and _try_shoot()):
		return
	if st > game.drinks.waits(arm.slam.next, arm.slam) and (attack_buf > 0 or (slam_full and pad.attack_held)):
		attack_buf = ATTACK_BUFFER
		_try_attack()
		return
	if (st > game.drinks.waits(arm.slam.free, arm.slam) and pad.x != 0.0) or sprite.finished():
		_go(S.MOVE)


# ------------------------------------------------------------------ being hit, drinking, dying
func hurt(power: float, from: float, at: Vector2) -> bool:
	if invulnerable():
		return false
	rally = maxf(rally, hp) - power * (1.0 - RALLY)      # what an older wound still held stays open too
	rally_wait = RALLY_WAIT
	hp -= power
	rally = maxf(rally, hp)
	game.note("hero hit for %d" % int(power))
	safe = 42
	game.drinks.hurt(power, from)
	if arm.firm and hp > 0.0 and state in [S.ATTACK, S.SLAM, S.SLAM_LAND]:        # she takes it, and swings on
		game.fx.star(at, 0.8)
		game.fx.sparks(pos + Vector2(0, -1.1), from, 7, 0.34, Fx.RED)
		game.freeze(6)
		game.kick(Vector2(from * 0.10, 0.03))
		game.hurt_flash = 0.8
		Sfx.play("hurt", -5.0)
		return true
	if arm.plus:                                                # a swing that is cut short leaves no piece of its light behind
		game.fx.breaks_off(self)
	arm.goes_out()
	dir = -from if from != 0.0 else dir
	bump = Vector2(from * 0.20, -0.10)
	vel = Vector2.ZERO
	hold = 0
	combo = 0
	grounded = false
	tumble = 0
	game.fx.star(at, 0.8)
	game.fx.sparks(pos + Vector2(0, -1.1), from, 7, 0.34, Fx.RED)
	game.fx.wind(pos, from, 4, 1.8, 1.8)
	game.freeze(8)
	game.kick(Vector2(from * 0.16, 0.05))
	game.hurt_flash = 1.0
	Sfx.play("hurt", -3.0)
	if hp <= 0.0:
		hp = 0.0
		_go(S.DEAD)
		sprite.play("death", true)
		game.hero_died()
	else:
		_go(S.HURT)
		sprite.play("hurt", true)
	return true


func _hurt() -> void:
	physics()
	if st >= 8 and _breaks_off():
		return
	if st >= 15:
		_go(S.MOVE)


func _try_heal() -> bool:
	if heal_buf <= 0 or flasks <= 0 or not grounded or hp >= hp_max:
		return false
	heal_buf = 0
	flasks -= 1
	game.note("drinks")
	_go(S.HEAL)
	vel.x = 0.0
	sprite.play("heal", true)
	Sfx.play("drink", -6.0)
	return true


func _heal() -> void:
	physics()
	if _breaks_off():
		return
	if st == DRUNK:
		hp = minf(hp + hp_max * 0.6, hp_max)
		rally = maxf(rally, hp)
		game.fx.rays(pos + Vector2(0, -1.1), 1.2)
		game.fx.ring(pos, 1.6, Fx.PALE, 0.16, 18)
		Sfx.play("perfect", -12.0, 0.75)
	if st >= HEAL_TICKS:
		_go(S.MOVE)


# ------------------------------------------------------------------ which drawing to show
func _animate() -> void:
	sprite.rate = 1.0
	sprite.breathing = state == S.MOVE and grounded and sprite.clip.name in ["idle", LOWERED]
	tumble = maxi(tumble - 1, 0) if grounded else 0
	var blink := safe > 0 and state != S.DEAD and state != S.HURT and safe % 10 < 4
	var flat := Color(Art.CREAM, 0.0)
	if blink:                                   # still safe from the last blow: a pale flicker, never see-through
		flat = Color(Art.CREAM, 0.55)
	elif state == S.HEAL:
		flat = Color(Fx.PALE, 0.55 * maxf(sin(PI * clampf((st - 18.0) / 20.0, 0.0, 1.0)), 0.0))
	elif edge > 0:
		flat = Color(Fx.HOT, 0.16 + 0.12 * sin(edge * 0.6))
	sprite.set_flash(flat, flat.a)
	sash.flat = flat
	if state != S.SLIDE:
		sprite.bent = Vector3.ZERO
	if state != S.MOVE or grounded:
		poses_to = ""
	if state == S.SLIDE:
		_kneel()
	elif poses_to != "" and not poses.is_empty():
		_pose(poses.pop_front())
	elif poses_to != "":
		var tip := sprite.anchor("tip", Vector2.ZERO)
		_show(poses_to, true)
		poses_to = ""
		if arm.sweeps_by:
			swings_by(tip, sprite.anchor("tip", Vector2.ZERO))
	elif state == S.MOVE and look > 0:
		_peers()
	elif state == S.MOVE and recoil > 0:                        # thrown back onto her feet
		sprite.bent = Vector3(-0.030 * recoil, -0.010 * recoil, 0.0)
	elif state == S.MOVE and tumble <= 0:
		_moves()
	if (state == S.MOVE and poses_to == "") or state == S.DODGE:                    # over to other drawings of the same move, at the same point of it
		var n := _doing()
		var own := arm.clip(n, false)
		if own != sprite.clip.name:
			var t := arm.goes_on_from(own, sprite.time % sprite.clip.total if sprite.clip.loop else sprite.time)
			sprite.play(own, true)
			sprite.seek(t)
	_slings()


## Which of the moves that everybody has she is in: a weapon can show it with drawings of its own.
func _doing() -> String:
	if state == S.SLIDE:                                       # whatever drawings that is
		return "slide"
	return arm.stands_for.get(sprite.clip.name, sprite.clip.name)


func _show(n: String, restart := false) -> void:
	sprite.play(arm.clip(n, true), restart)


func _moves() -> void:
	var n := _doing()
	if grounded:
		var speed := Vector2(pos.x - last.x, deep - deep_last).length() * 60.0 / 9.86
		if pad.x != 0.0 and wall == 0:
			if n == "roll" or n == "mantle" or (slid <= 1 and n == "slide"):
				var tip := sprite.anchor("tip", Vector2.ZERO)
				_run_from(2)
				if n == "slide" and arm.sweeps_by:
					swings_by(tip, sprite.anchor("tip", Vector2.ZERO))
			elif n == "land":                         # one held drawing, then straight into the stride
				if sprite.time >= 3:
					_run_from(1)
			elif n == "run_start" or n == "turn":
				if sprite.finished():
					_run_from(0)
			elif n != "run":
				sprite.play("run_start")
			if _doing() == "run":
				sprite.rate = clampf(speed * 1.32, 0.7, 1.75)
				if sprite.index != step_index:
					step_index = sprite.index
					if step_index == 1 or step_index == 9:
						Sfx.play("wet" if level.wet(pos) else "step", -17.0, randf_range(0.92, 1.1))
						if deep == 0.0:
							game.fx.kick_up(pos + Vector2(dir * 0.32, 0), -dir * 0.4, 0.22)
		else:
			if n == "run" or n == "turn":
				sprite.play("run_stop")
				game.fx.kick_up(pos + Vector2(dir * 0.5, 0), dir, 0.45)
			elif n in ["run_stop", "land", "land_hard", "slide", "mantle", "rush", "flick"]:
				if n == "flick" and sprite.time == 9:
					_flick()
				if sprite.finished():
					if lowers(arm):
						_lowers()
					else:
						_show("flick" if n == "rush" and wet_blade and arm.flick and not game.close_by(pos, 7.0) else "idle")
			elif lowers(arm):
				if n != LOWERED and (arm.is_gun or n != "idle" or sprite.time >= CALMS):
					_lowers()
			elif n != "idle":
				_show("idle")
			elif arm.flick and sprite.time > (16 if wet_blade else 460) and (wet_blade or (level.wet(pos) and game.raining())) and not game.close_by(pos, 9.0):
				sprite.play("flick")                        # and now and then when he just stands in the rain
	else:
		if n == "flip" and (sprite.time < 24 or vel.y < 0.10):
			return
		if vel.y < -0.10:
			if n not in ["jump", "flip"]:
				sprite.play("jump")
		elif vel.y < 0.08 or (n == "apex" and sprite.time < 6):
			sprite.play("apex")
		else:
			sprite.play("fall")


## Among the people on the train she points nothing at anybody: as long as she stands there and does nothing with it, it hangs down in her hand.
func lowers(a: Arm) -> bool:
	return (a.is_gun or a.name in CALM) and game.run.riding and a.clip("idle", true) == "idle"


## And she does not run about in there with one held out ahead of her. The gun goes onto her back, and her sword is in her hand. If the smith has that just now, or if
## it would point ahead as well, her hands are empty and everything she has is on her back. These are the drawings with the katana, and the blade is taken out of them.
## In the first drawings of a start, a turn and a stop it lies over her leg. They are left out.
func _slings() -> void:
	var n := sprite.clip.name
	var on: bool = arm.name in POINTS and game.run.riding and state == S.MOVE and grounded and n in ["run_start", "run", "turn", "run_stop"] \
		and shoot_buf <= 0 and not pad.shoot and not pad.shoot_held and not arm.get("firing") and not arm.get("pull")
	if on and lent != sword and not sword.name in POINTS:
		draw_arm(sword)
		on = false
	if on:
		if not slung:
			sprite.swap("hero", n, 0, Vector2i.ZERO, true)
		var first: int = {"run": 0, "run_stop": 1}.get(n, 2)
		while sprite.index < first:
			sprite.seek(sprite.time + 1)
	elif slung and sprite.who != arm.art:
		sprite.swap(arm.art, n, Edge.of(arm), _looks())
	slung = on


func _lowers() -> void:
	sprite.play(LOWERED, true)
	sprite.seek(sprite.clip.total - 1)


## The rain comes off the blade in one arc.
func _flick() -> void:
	wet_blade = false
	Sfx.play("swing1", -15.0, 1.55)
	game.fx.sweep(self, sprite, dir, 5.0, 12.0, 1.0, 0.16, 4.0)
	game.fx.spray(pos + sprite.anchor("tip", Vector2(dir * 1.6, -0.7)), dir)


func _run_from(i: int) -> void:
	_show("run", true)
	sprite.seek(i * 2)
	step_index = i


# ------------------------------------------------------------------ what is kept of it (Keep)
## Her life and what she carries. What she could still win back by striking is not: the fight is over. A flask she has only just put to her lips is still full.
func keeps() -> Dictionary:
	var blade := carries(false)
	var other := carries(true)
	return {"life": hp, "flasks": flasks + int(state == S.HEAL and st < DRUNK), "sword": [blade.name, blade.plus], "gun": [other.name if other else "", other.plus if other else 0], "shoots": arm.is_gun, "cuts": cuts_done}


func takes(d: Dictionary) -> void:
	for q: Array in [d.gun, d.sword] if not d.shoots else [d.sword, d.gun]:      # the one that was in her hands comes into them again
		take_up(q[0], true, true, clampi(int(q[1]), 0, 2))
	draw_arm(gun if d.shoots else sword)                        # she may have had it from the start
	hp = clampf(d.life, 1.0, hp_max)
	hp_shown = hp
	rally = hp
	rally_wait = 0
	flow = 0.0
	flasks = clampi(int(d.flasks), 0, Shop.flasks())
	cuts_done = int(d.cuts)
