class_name Hero
extends Body
## The player. Speeds and timings come from the roguevania kit, converted from 30 Hz steps to 60 Hz ticks.
## Rule for everything here: the player's last press always wins as early as it can without breaking the drawing.

enum S { MOVE, ATTACK, DODGE, SLAM, SLAM_LAND, MANTLE, HURT, HEAL, DEAD, CUT }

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
const RALLY := 0.8              # this much of a wound can be won back
const RALLY_HIT := 0.12         # by every blow that lands, as a share of its damage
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

var game: Node
var pad: Pad
var sword := Arm.make("katana")
var gun: Arm = null
var arm: Arm = sword            ## the one of the two that is in her hands
var coming: Array[Arm] = [null, null]      ## another sword and another gun that are being fetched
var sprite := InkSprite.new()
var sash := Sash.new()
var behind := Node2D.new()      ## for what the game draws of a weapon itself: behind her,
var before := Node2D.new()      ## and before her
var worn := Worn.new(self)      ## the weapon on her back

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
var target: Mob = null          ## who a strike would cut straight through right now
var cuts_done := 0              ## how often that has been done: the first few times the key is shown
var wet_blade := false          ## something was cut down: once it is quiet, the blade is flicked clean
var speed_last := 0.0


func _init() -> void:
	half = 0.34
	tall = 1.85


func _ready() -> void:
	add_child(worn)
	add_child(behind)
	add_child(sash)
	add_child(sprite)
	add_child(before)
	sprite.setup("hero")
	sword.given_to(self)


func spawn(at: Vector2) -> void:
	hp = hp_max
	hp_shown = hp
	rally = hp
	rally_wait = 0
	flow = 0.0
	flasks = 2
	safe = 0
	edge = 0
	dir = 1.0
	wet_blade = false
	for a: Arm in [sword, gun]:
		if a:
			a.rested()
	stand_at(at)


## She stands there all of a sudden, and nothing of what she was doing goes on.
func stand_at(at: Vector2) -> void:
	pos = at
	last = at
	vel = Vector2.ZERO
	bump = Vector2.ZERO
	grounded = true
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
	_go(S.MOVE)
	sprite.play("idle", true)
	sash.reset(pos + Vector2(-0.2, -1.05))


## Nothing that was pressed before counts any more.
func forget_keys() -> void:
	jump_buf = 0
	attack_buf = 0
	shoot_buf = 0
	dodge_buf = 0
	heal_buf = 0


func _go(s: S) -> void:
	state = s
	st = 0


func floor_gap() -> float:
	return level.floor_below(pos.x, pos.y) - pos.y


func invulnerable() -> bool:
	return state == S.DODGE or state == S.DEAD or state == S.CUT or safe > 0 or game.train.rides() or (game.road != null and (game.road.ports.busy() or game.road.ports.mercy > 0))      # nobody hurts her in a train that has left, or in a teleporter


# ------------------------------------------------------------------ what she carries
## A sword takes the place of the sword, a gun the place of the gun. Its drawings are read bit by bit while she goes on.
## at_once: she has it now. in_hand: she shows it; otherwise it goes on her back.
func take_up(n: String, at_once := false, in_hand := true) -> void:
	var k := int(Arm.known(n).is_gun)
	var now := gun if k == 1 else sword
	if coming[k] and coming[k].name == n and not at_once:
		return
	if coming[k]:
		Art.leave(coming[k].art)
		coming[k].let_go()
	coming[k] = null if now and now.name == n else Arm.make(n)
	if at_once and coming[k]:
		while not Art.fetch(coming[k].art):
			pass
		_take(k, in_hand)


func _take(k: int, in_hand := true) -> void:
	var a := coming[k]
	var old := gun if a.is_gun else sword
	coming[k] = null
	a.given_to(self)
	if a.is_gun:
		gun = a
	else:
		sword = a
	if in_hand or old == arm:
		draw_arm(a)
	if old:
		old.let_go()
		if old.art != "hero" and not (game.road and game.road.holds(old.name)):
			Art.drop(old.art)
	game.hud.show_arms(a.is_gun)


## A train takes her along: she only stands in it.
func carried_by(d: float) -> void:
	pad.clear()
	if state != S.MOVE:
		_go(S.MOVE)
	vel = Vector2.ZERO
	_animate()
	sprite.tick()
	pos.x += d
	_lean()
	sash.tick(pos, pos + _knot(), dir, Vector2(d, 0))
	arm.carried()
	if arm.on_her_back():
		arm.on_her_back().stowed()
	worn.tick()


## Is she done with what she had in her hands?
func _hands_free() -> bool:
	return state == S.MOVE or state == S.ATTACK and st >= int(arm.swings[swing].free)


## Changes hands: the drawings change with the weapon, the movement goes on.
func draw_arm(a: Arm) -> void:
	if arm == a and sprite.who == a.art:
		return
	var n := _doing()
	arm = a
	combo = 0
	sprite.swap(a.art, n)


## On the way through somebody: bodies do not push each other apart.
func passing() -> bool:
	return tumble > 0 or state == S.CUT or _within("through")


## Is it that part of a swing right now?
func _within(what: String) -> bool:
	if state != S.ATTACK:
		return false
	var t: Array = arm.swings[swing].get(what, [0, 0])
	return st >= t[0] and st < t[1]


func box() -> Rect2:
	var high: float = arm.swings[swing].low[2] if _within("low") else tall
	return Rect2(pos.x - half, pos.y - high, half * 2.0, high)


# ------------------------------------------------------------------ one tick
func tick() -> void:
	_remember()
	var k := 0 if coming[0] else 1
	if coming[k] and Art.fetch(coming[k].art) and _hands_free():
		if state == S.ATTACK:
			_go(S.MOVE)
		_take(k)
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
		S.DEAD: physics()
	target = prey() if state != S.CUT else null
	game.fx.mark(target.cut_here() if target else Vector2.INF, edge / 75.0 if edge > 0 else 1.0, target.cut_size if target else 1.0)
	air_time = 0 if grounded else air_time + 1
	if grounded:
		coyote = COYOTE
		air_jumps = 1
		air_swings = 0
	_animate()
	sprite.flip = dir < 0.0
	sprite.tick()
	_lean()
	sash.tick(pos, pos + _knot(), dir, pos - last)
	rally_wait = maxi(rally_wait - 1, 0)
	if rally_wait == 0:
		rally = maxf(rally - RALLY_FADE, hp)
	hp_shown = maxf(lerpf(hp_shown, hp, 0.06), rally)
	_flow()
	arm.carried()
	var other := gun if arm == sword else sword
	if other:
		other.stowed()
	worn.tick()


## After a kill the ground flies by: faster legs, a pale echo behind them, air that tears.
func _flow() -> void:
	flow = maxf(flow - FLOW_FADE, 0.0)
	var speed := absf(pos.x - last.x)
	if flow < 0.12 or speed < 0.12 or state not in [S.MOVE, S.ATTACK]:
		return
	if game.ticks % 6 == 0:
		game.fx.ghost(sprite, last, Color(Fx.PALE, 0.8 * minf(flow * 2.0, 1.0)), 9)
	if game.ticks % 5 == 0:
		game.fx.wind(pos + Vector2(-dir * 0.3, 0), dir, 1, 1.9, 1.7)


func won(kill: bool, force: float) -> void:
	if hp < rally:
		hp = minf(hp + force * RALLY_HIT, rally)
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
	sprite.lean = lerpf(sprite.lean, push, 0.30)


func _remember() -> void:
	jump_buf = JUMP_BUFFER if pad.jump else maxi(jump_buf - 1, 0)
	attack_buf = ATTACK_BUFFER if pad.attack else maxi(attack_buf - 1, 0)
	shoot_buf = SHOOT_BUFFER if pad.shoot else maxi(shoot_buf - 1, 0)
	dodge_buf = DODGE_BUFFER if pad.dodge else maxi(dodge_buf - 1, 0)
	heal_buf = HEAL_BUFFER if pad.heal and hp < hp_max else maxi(heal_buf - 1, 0)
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
			dir = signf(pad.x)
			if grounded and state == S.MOVE and absf(pos.x - last.x) > 0.07:      # a skid, while the legs already push the other way
				sprite.play("turn", true)
				game.fx.kick_up(pos + Vector2(-dir * 0.45, 0), -dir, 0.55)
				Sfx.play("step", -11.0, 0.8)
		ramp = maxf(ramp, RAMP_START)
		ramp += (1.0 - ramp) * RAMP
		vel.x += RUN * arm.run * ramp * pad.x * control * (1.0 + leap + FLOW_SPEED * minf(flow * 1.6, 1.0))
	else:
		ramp = 0.0
	if leap > 0.0:                                          # the air hardly takes it, the ground and a turn do
		leap = maxf(leap * 0.996 - (0.028 if grounded else 0.0) - (0.06 if pad.x * dir <= 0.0 or ramp < 0.5 or wall != 0 else 0.0), 0.0)
		if not grounded and leap > 0.2 and game.ticks % 6 == 0:
			game.fx.ghost(sprite, pos, Color("4f8f8a"), 9)


func _move() -> void:
	if _try_dodge() or _try_heal() or _try_attack() or _try_shoot():
		return
	_try_jump()
	if hold > 0:
		if pad.jump_held:
			vel.y -= JUMP_HOLD
			hold -= 1
		else:
			hold = 0
	physics()
	_landing()
	_run()
	if wall != 0 and _try_mantle():
		return


func _landing() -> void:
	if landed <= 0.0:
		return
	hold = 0
	if landed <= 0.4:
		return
	var f := clampf(landed, 0.0, 9.0)
	game.fx.land(pos, f * 0.8)
	sprite.squash = Vector2(1.10 + f * 0.012, 0.90 - f * 0.012)
	Sfx.play("land", -9.0 + f * 0.9)
	if level.wet(pos):
		Sfx.play("splash", -15.0 + f, randf_range(0.9, 1.1))
	if f > LONG_FALL:
		game.kick(Vector2(0, 0.06 + 0.012 * f))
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


func _try_jump() -> bool:
	if jump_buf <= 0:
		return false
	if grounded and pad.y > 0.5:
		var cy := int(roundf(pos.y))
		var stair := level.on_boards(pos)
		var on_wood := stair
		for cx in range(int(floorf(pos.x - half + 0.01)), int(floorf(pos.x + half - 0.01)) + 1):
			if level.solid(cx, cy):
				on_wood = false
				break
			on_wood = on_wood or level.one_way(cx, cy)
		if on_wood:
			jump_buf = 0
			drop_y = pos.y + 1.0 if stair else float(cy)
			grounded = false
			coyote = 0
			vel.y = 0.06
			sprite.play("fall", true)
			return true
	tumble = 0
	if grounded or coyote > 0:
		vel.y = -JUMP
		hold = HOLD_TICKS
		game.fx.kick_up(pos, -pad.x, 0.75)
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
func _try_attack(out_of_dodge := false) -> bool:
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
	if pad.x != 0.0:
		dir = signf(pad.x)
	var running := grounded and _doing() == "run"
	_swing(arm.choose(out_of_dodge))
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


func _attack() -> void:
	var a: Dictionary = arm.swings[swing]
	if _try_dodge():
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
	if st >= a.next and _try_heal():
		combo = 0
		return
	if (attack_buf > 0 or (pad.attack_held and arm.goes_on())) and st >= a.next:       # holding the button keeps the combo going
		attack_buf = ATTACK_BUFFER
		_advance()
		_try_attack()
		return
	if st >= a.free and (pad.x != 0.0 or not grounded):
		_advance()
		_go(S.MOVE)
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
	if gun == null or (shoot_buf <= 0 and not (gun.on_the_move and arm != gun and pad.shoot_held and state == S.MOVE)):
		return false
	shoot_buf = 0
	draw_arm(gun)
	if gun.shoot():
		tumble = 0
		return true
	if state == S.MOVE or state == S.DODGE:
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
		if (signf(d) != way and absf(d) > 0.4 and not theirs) or absf(m.middle().y - (along(m.pos.x) - 1.0)) > 1.35:
			continue
		var gap := absf(d) - (2.0 if theirs else 0.0)
		if gap < near and level.sees(pos + Vector2(0, -1.0), m.middle()):
			near = gap
			best = m
	return best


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
	cut_to = _far_side(m.pos.x + dir * (m.half + half + 1.5))
	game.slow_left = 0
	_go(S.CUT)
	sprite.play("iai", true)
	sprite.squash = Vector2(1.06, 0.94)
	Sfx.play("sheath", -5.0)
	game.punch(0.05, Vector2(m.pos.x, pos.y - 1.0))


## As far as the floor goes on and no wall is in the way.
func _far_side(goal: float) -> float:
	var at := pos
	while (goal - at.x) * dir > 0.0:
		var next := Vector2(at.x + dir * 0.2, at.y)
		if grounded:
			next.y = minf(level.path(at, next.x, 0.26, downward), 1e9)
			if next.y >= 1e9 or not level.goes_on(next, next.x + dir * half):
				return at.x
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
		cut_down = along(cut_to) - pos.y
		var way := Rect2(minf(cut_from, cut_to), pos.y - 1.9 + minf(cut_down, 0.0), absf(cut_to - cut_from), 1.9 + absf(cut_down)).grow_side(SIDE_RIGHT if dir > 0.0 else SIDE_LEFT, 0.3)
		var n := 0
		for m: Mob in game.mobs:
			if m.alive() and way.intersects(m.box()):
				game.cut_later(m, CUT_OPENS + 3 + n * 4, CUT_POWER, dir)
				n += 1
		game.fx.flash_step(Vector2(cut_from - dir * 0.6, pos.y - 1.02), Vector2(cut_to + dir * 1.9, pos.y - 1.02 + cut_down))
		game.fx.kick_up(pos, -dir, 1.0)
		Sfx.play("iai", -2.0)
		Sfx.hush(CUT_OPENS + 3)
		wet_blade = true
	if st in [6, 7, 8]:
		game.fx.ghost(sprite, pos, Color("4f8f8a"), 8 + st)
		var to := lerpf(cut_from, cut_to, [0.42, 0.86, 1.0][st - 6])
		pos = Vector2(to, along(to))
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
	dodge_buf = 0
	if pad.x != 0.0:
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
	return true


func _dodge() -> void:
	if shoot_buf > 0 and gun and gun.on_the_move and (arm == gun or st < 12):
		_try_shoot()
	if st in [2, 7, 13]:                                # far enough apart that they never pile up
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


## Called when an enemy's hit passes through a dodge.
func slipped(by: Mob = null) -> void:
	if state == S.DODGE and st <= PERFECT and edge < 60:
		edge = 75
		rival = by
		game.note("perfect dodge")
		game.slow(18, 0.26)
		game.impact(2)
		game.punch(0.04, pos + Vector2(0, -1.0))
		game.fx.rays(pos + Vector2(0, -1.0), 1.5, Fx.HOT)
		Sfx.play("perfect", -5.0)


# ------------------------------------------------------------------ slam: down + strike in the air
## full: it comes out of a leap, with all the weight, from however low.
func _begin_slam(full: bool) -> void:
	_go(S.SLAM)
	slam_from = pos.y
	slam_full = full
	hold = 0
	sprite.play("slam_fall", true)
	Sfx.play("swing3", -7.0, 0.8)


## The leap of a heavy sword goes straight over into the blow from above.
func fall_with_it() -> void:
	combo = 0
	vel.y *= 0.4
	vel.x *= 0.6
	_begin_slam(true)


func _slam() -> void:
	if _try_dodge():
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
	var n: int = game.strike(Rect2(pos.x + dir * s.ahead - r, pos.y - 1.8 - tilt, r * 2.0, 2.2 + tilt * 2.0), s.power[k], 0.0, 0.22, swing_hits[0], 86.0, edge > 0, true, arm)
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
	if _try_dodge():
		return
	if st > arm.slam.jump and ((jump_buf > 0 and _try_jump()) or _try_shoot()):
		return
	if st > arm.slam.next and (attack_buf > 0 or (slam_full and pad.attack_held)):
		attack_buf = ATTACK_BUFFER
		_try_attack()
		return
	if (st > arm.slam.free and pad.x != 0.0) or sprite.finished():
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
	if arm.firm and hp > 0.0 and state in [S.ATTACK, S.SLAM, S.SLAM_LAND]:        # she takes it, and swings on
		game.fx.star(at, 0.8)
		game.fx.sparks(pos + Vector2(0, -1.1), from, 7, 0.34, Fx.RED)
		game.freeze(6)
		game.kick(Vector2(from * 0.10, 0.03))
		game.hurt_flash = 0.8
		Sfx.play("hurt", -5.0)
		return true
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
	if st >= 8 and _try_dodge():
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
	if _try_dodge():
		return
	if st == 26:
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
	sprite.breathing = state == S.MOVE and grounded and sprite.clip.name == "idle"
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
	if state == S.MOVE and tumble <= 0:
		_moves()
	if state == S.MOVE or state == S.DODGE:                    # over to other drawings of the same move, at the same point of it
		var n := _doing()
		var own := arm.clip(n, false)
		if own != sprite.clip.name:
			var t := arm.goes_on_from(own, sprite.time % sprite.clip.total if sprite.clip.loop else sprite.time)
			sprite.play(own, true)
			sprite.seek(t)


## Which of the moves that everybody has she is in: a weapon can show it with drawings of its own.
func _doing() -> String:
	return arm.stands_for.get(sprite.clip.name, sprite.clip.name)


func _show(n: String, restart := false) -> void:
	sprite.play(arm.clip(n, true), restart)


func _moves() -> void:
	var n := _doing()
	if grounded:
		var speed := absf(pos.x - last.x) * 60.0 / 9.86
		if pad.x != 0.0 and wall == 0:
			if n == "roll" or n == "mantle":
				_run_from(2)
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
						game.fx.kick_up(pos + Vector2(dir * 0.32, 0), -dir * 0.4, 0.22)
		else:
			if n == "run" or n == "turn":
				sprite.play("run_stop")
				game.fx.kick_up(pos + Vector2(dir * 0.5, 0), dir, 0.45)
			elif n in ["run_stop", "land", "land_hard", "mantle", "rush", "flick"]:
				if n == "flick" and sprite.time == 9:
					_flick()
				if sprite.finished():
					_show("flick" if n == "rush" and wet_blade and arm.flick and not game.close_by(pos, 7.0) else "idle")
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
		elif vel.y < 0.08:
			sprite.play("apex")
		else:
			sprite.play("fall")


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
