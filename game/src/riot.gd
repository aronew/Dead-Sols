class_name Riot
extends Walker
## Riot Shell: nothing gets through the shield from the front. Roll behind him, strike while his arm is up, or hit hard enough to tear it aside:
## the last blow of the chain does that, and so does any blow after a perfect dodge.

const WIND := 31
const LEAD := 4
const BLOW := Rect2(-0.5, -2.9, 3.3, 3.0)
const PUSH := Rect2(-0.1, -2.3, 3.0, 2.3)
const PUSH_AT := 20

var guard := 100.0
var calm_for := 0


func _init() -> void:
	kind = "riot"
	machine = false
	half = 0.44
	tall = 2.2
	hp = 140.0
	hp_max = 140.0
	heavy = 1.5
	walk = 0.028
	chase = 0.050
	turn_time = 27
	stride = 0.0262
	quick = PUSH_AT


func guards(from: float, _big: bool) -> bool:
	return signf(from) == -dir and (state in ["patrol", "notice", "chase", "rest", "block"] or (state == "bash" and st < PUSH_AT + 8))


func winding_up() -> bool:
	return state == "windup" or (state == "bash" and st < PUSH_AT)


func armoured() -> bool:
	return (state == "windup" and st > 6) or state in ["strike", "bash"]


func danger() -> Array:
	if state == "windup":
		return [WIND - st, strike_at]
	if state == "strike" and st <= LEAD:
		return [LEAD - st, strike_at]
	if state == "bash" and st <= PUSH_AT:
		return [PUSH_AT - st, strike_at]
	return super()


func think() -> void:
	calm_for += 1
	if calm_for > 70:
		guard = minf(guard + 0.6, 100.0)
	super()


func begin() -> bool:
	var close := absf(hero.pos.x - pos.x) < 1.9
	if reaches(PUSH) and game.rng.randf() < (0.6 if close else 0.25):
		wind("bash", "bash", PUSH)
		return true
	if reaches(BLOW):
		wind("windup", "windup", BLOW)
		return true
	return false


func act() -> void:
	match state:
		"windup":
			if st == WIND - warn:
				signal_blow()
			if st == WIND - LEAD:
				go("strike", "strike")
				game.fx.sweep(self, sprite, dir, -3.0, 6.0, 1.14, 0.60, 6.0, true)
				Sfx.play("axe", -5.0, 1.12)
		"strike":
			if st == LEAD:
				hit(16.0)
				game.fx.kick_up(pos + Vector2(dir * 2.3, 0), dir, 0.7)
				game.shudder(pos, 0.06)
			if sprite.finished():
				rest(70)
		"bash":
			if st == PUSH_AT - warn:
				signal_blow("hips", 0.9)
			if st == PUSH_AT - 2:
				vel.x += dir * (0.0 if edge_ahead() else 0.26)
			if st == PUSH_AT:
				sprite.squash = Vector2(1.06, 0.95)
				game.fx.wind(pos, dir, 6, 2.0, 1.9)
				game.fx.kick_up(pos, -dir, 0.8)
				Sfx.play("stomp", -5.0, 1.3)
				if hit(10.0):
					hero.bump.x = dir * 0.36              # sends you flying
			if sprite.finished():
				rest(54)
		"block":
			if st >= 15:
				if ready_to_strike() and reaches(PUSH) and game.rng.randf() < 0.5:
					wind("bash", "bash", PUSH)
				else:
					go("chase", "walk")


## A blow rings off the shield. Every one of them loosens his grip.
func blocked(force: float, side: float, at: Vector2) -> void:
	calm_for = 0
	guard -= force
	hero.bump.x = -side * 0.11
	game.freeze(3)
	bump.x += side * 0.05
	if guard <= 0.0:
		_torn(at, side)
		return
	super(force, side, at)
	if state != "bash":
		go("block", "block")


## A saw does not stop at it: it grinds on, and the grip loosens all the while.
func gnawed(force: float, side: float, at: Vector2) -> void:
	calm_for = 0
	guard -= force * 1.25
	if guard <= 0.0:
		_torn(at, side)
		return
	super(force, side, at)
	if state != "bash" and (state != "block" or st > 8):
		go("block", "block")


## Small shots ring off it, but they loosen his grip too: about a whole magazine, and the shield is gone.
func dinged(force: float, side: float, at: Vector2) -> void:
	calm_for = 0
	guard -= force * 0.55
	bump.x += side * 0.006
	if guard <= 0.0:
		_torn(at, side)
		return
	super(force, side, at)
	if state != "bash" and (state != "block" or st > 8):
		go("block", "block")


func _torn(at: Vector2, side: float) -> void:
	guard = 100.0
	breach = 0.0
	bump.x += side * 0.16
	game.fx.star(at, 1.3, true)
	game.fx.shards(at, side, 6, chips, 0.13)
	game.freeze(9)
	Sfx.play("deflect", -3.0, 0.8)
	broken()


## Heavy and critical blows go straight through the guard.
func take(force: float, from: float, kick: float, angle: float, crit: bool, big: bool) -> bool:
	if (big or crit) and not sure and alive() and guards(from, big):
		var through := force if past else force * 0.4            # nothing slows a giant sword down
		if past and hp <= through:
			return super(force, from, kick, angle, crit, big)
		guard = 0.0
		calm_for = 0
		bar = 150
		hp = maxf(hp - through, 1.0)
		threat += force
		flash = 3
		_torn(Vector2(pos.x + dir * (half + 0.35), pos.y - tall * 0.6), from)
		return true
	return super(force, from, kick, angle, crit, big)
