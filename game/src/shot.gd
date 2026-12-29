class_name Shot
extends Node2D
## Something in flight: an arrow, the hook of the Wire Jack, or the wave a press sends along the floor.
## The hero's blade sends an arrow back, and pulls the Wire Jack over by his own hook.

const C := Art.CELL
const RED := Color("d9402f")
const COPPER := Color("b5734a")
const SHAFT := Color("d9b98c")

var game: Node
var by: Mob
var kind := ""
var pos := Vector2.ZERO
var last := Vector2.ZERO
var from := Vector2.ZERO
var vel := Vector2.ZERO
var damage := 10.0
var foe := true                 ## still a danger to the hero
var t := 0
var stuck := 0                  ## ticks it still stays in a wall
var back := false               ## the hook is on its way home
var holds := false              ## the hook has the hero
var near := false               ## its dodge has been counted
var struck := {}
var tone := Fx.HOT              ## the light behind an arrow that flies for her. In another one a drink has sent it on, and it is no golden hit


func fire(where: Node, who: Mob, what: String, at: Vector2, way: Vector2, force: float) -> void:
	game = where
	by = who
	material = Pen.FLAT
	kind = what
	pos = at
	last = at
	from = at
	vel = way
	damage = force
	game.shots_in_air.append(self)
	game.actors.add_child(self)
	place(1.0)


func box() -> Rect2:
	if kind == "wave":
		return Rect2(pos.x - 0.42, pos.y - 0.62, 0.84, 0.62)
	return Rect2(pos, Vector2.ZERO).expand(pos - vel).grow(0.16 if kind == "arrow" else 0.22)


## Where it is about to be, for a player who watches.
func danger() -> Rect2:
	if not foe or back or holds or stuck > 0:
		return Rect2(-1e6, 0, 0, 0)
	return box().expand(pos + vel * 8.0)


## So many ticks until it reaches her, as far as one can tell from how it flies; 999: it will not.
func lands_in() -> int:
	var gap: float = game.hero.pos.x - pos.x
	if not foe or back or holds or stuck > 0 or gap * vel.x <= 0.0:
		return 999
	return ceili(gap / vel.x) if absf(gap / vel.x) < 60.0 else 999


func tick() -> void:
	t += 1
	last = pos
	queue_redraw()
	if stuck > 0:
		stuck -= 1
		if stuck == 0:
			queue_free()
		return
	match kind:
		"arrow": _arrow()
		"hook": _hook()
		"wave": _wave()


func _arrow() -> void:
	pos += vel
	vel.y += 0.0004
	if game.level.inside(pos):
		pos -= vel * 0.35
		stuck = 80
		game.fx.sparks(pos, -signf(vel.x), 4, 0.2)
		Sfx.play("block", -16.0, 1.5)
		return
	if t > 90 or pos.x < -2.0 or pos.x > game.level.w + 2.0:
		queue_free()
		return
	if foe:
		_try_hero()
	else:
		for m: Mob in game.mobs:
			if m.alive() and not struck.has(m) and m.box().grow(0.15).intersects(box()):
				struck[m] = true
				game.freeze(6)
				game.punch(0.04, m.middle())
				m.take(damage, signf(vel.x), 0.22, atan2(vel.y, absf(vel.x)), tone == Fx.HOT, false)
				queue_free()
				return


func _hook() -> void:
	if not is_instance_valid(by) or not by.alive():
		queue_free()
		return
	var hand := by.pos + by.sprite.anchor("hand", Vector2(0, -1.3))
	if holds:
		pos = game.hero.pos + Vector2(0, -1.05)
		if by.state != "reel":
			queue_free()
		return
	if back:
		var d := hand - pos
		if d.length() < 0.55:
			queue_free()
			return
		pos += d.normalized() * 0.50 + Vector2(0, sin(t * 0.7) * 0.03)
		return
	pos += vel
	if game.level.inside(pos) or pos.distance_to(from) > WireJack.FAR:
		if pos.distance_to(from) <= WireJack.FAR:
			game.fx.sparks(pos, -signf(vel.x), 4, 0.2)
			Sfx.play("block", -14.0, 1.3)
		back = true
		return
	if _try_hero():
		holds = true
		(by as WireJack).got_him()


func _wave() -> void:
	var level: Level = game.level
	var y := level.path(pos, pos.x + vel.x, absf(vel.x) + 0.06)         # it runs along the floor, up stairs and down
	pos = Vector2(pos.x + vel.x, y if y < INF else pos.y)
	if absf(pos.x - from.x) > 6.4 or y == INF or level.blocks(int(floorf(pos.x)), int(floorf(pos.y - 0.4)), int(signf(vel.x))):
		game.fx.kick_up(pos, signf(vel.x), 0.9)
		queue_free()
		return
	if t % 4 == 1:
		game.fx.kick_up(pos - Vector2(signf(vel.x) * 0.4, 0), -signf(vel.x), 0.5)
	if t % 5 == 2:
		game.fx.shards(pos + Vector2(0, -0.2), signf(vel.x), 1, Color("c9c4b4"), 0.09)
	_try_hero()


func _try_hero() -> bool:
	var h: Hero = game.hero
	if h.state == Hero.S.DEAD or not box().intersects(h.hit_box()):
		return false
	if h.invulnerable():
		if not near:
			near = true
			h.slipped(by if is_instance_valid(by) else null, Rect2(), self)
		return false
	h.hurt(damage, signf(vel.x), pos if kind != "wave" else h.pos + Vector2(0, -0.6))
	if kind != "hook":
		foe = false
		if kind == "arrow":
			queue_free()
	return true


## The hero's blade meets it. Returns whether that did anything.
func parry(way: float) -> bool:
	if not foe or back or holds or stuck > 0 or kind == "wave":
		return false
	foe = false
	game.fx.star(pos, 1.0, true)
	game.fx.sparks(pos, way, 10, 0.44, Fx.HOT)
	game.freeze(6)
	game.punch(0.03, pos)
	Sfx.play("deflect", -3.0)
	if kind == "arrow":
		t = 0
		damage *= 4.0
		var to := Vector2(way, -0.04)
		if is_instance_valid(by) and by.alive() and signf(by.pos.x - pos.x) == way:
			to = (by.middle() - pos).normalized()
		vel = to * 0.74
	else:
		back = true
		(by as WireJack).yanked()
	return true


func place(alpha: float) -> void:
	position = last.lerp(pos, alpha) * C


# ------------------------------------------------------------------ how it looks
static func draw_arrow(on: CanvasItem, nock: Vector2, way: Vector2) -> void:
	var tip := nock + way * 1.02 * C
	var n := way.orthogonal()
	on.draw_line(nock, tip, Fx.INK, 5.0, true)
	on.draw_line(nock, tip, SHAFT, 1.9, true)
	on.draw_colored_polygon(PackedVector2Array([tip + way * 11.0, tip - way * 4.0 + n * 5.5, tip - way * 1.0, tip - way * 4.0 - n * 5.5]), Fx.INK)
	for s: float in [-1.0, 1.0]:
		var f := PackedVector2Array([nock + way * 2.0, nock + way * 14.0, nock + way * 9.0 + n * s * 5.0, nock - way * 3.0 + n * s * 5.0])
		on.draw_colored_polygon(f, RED)
		f.append(f[0])
		on.draw_polyline(f, Fx.INK, 1.4, true)


static func draw_hook(on: CanvasItem, at: Vector2, angle: float) -> void:
	var line := PackedVector2Array()
	for q: Vector2 in [Vector2(-9, 0), Vector2(5, 0), Vector2(12, -2), Vector2(15, -8), Vector2(11, -14), Vector2(5, -14)]:
		line.append(at + q.rotated(angle))
	on.draw_polyline(line, Fx.INK, 7.4, true)
	on.draw_polyline(line, COPPER, 3.6, true)


func _draw() -> void:
	match kind:
		"arrow":
			draw_arrow(self, -vel.normalized() * 1.02 * C, vel.normalized())
			if not foe and stuck == 0:                    # on its way back it leaves a streak
				Pen.stroke(self, PackedVector2Array([-vel.normalized() * 3.4 * C, -vel.normalized() * 1.4 * C, Vector2.ZERO]), 7.0, tone, 0.8)
				if tone != Fx.HOT:
					Pen.stroke(self, PackedVector2Array([-vel.normalized() * 3.0 * C, -vel.normalized() * 1.4 * C, Vector2.ZERO]), 3.6, Fx.FOAM, 0.8)
		"hook":
			if is_instance_valid(by):
				var hand := (by.position + by.sprite.anchor("hand", Vector2(0, -1.3)) * C) - position
				var line := PackedVector2Array()
				var sag := (0.32 if back else 0.02) * C * minf(hand.length() / (4.0 * C), 1.0)
				for i in 15:
					var u := i / 14.0
					line.append((hand * u) + Vector2(0, sin(PI * u) * sag + sin(u * 26.0 - t * 1.3) * (4.0 if back else 1.2) * sin(PI * u)))
				draw_polyline(line, Fx.INK, 2.4, true)
				draw_hook(self, Vector2.ZERO, (-hand).angle())
		"wave":
			var way := signf(vel.x)
			var k := minf(t / 3.0, 1.0) * clampf((6.6 - absf(pos.x - from.x)) / 1.6, 0.25, 1.0)
			var wob := sin(t * 1.7) * 0.05
			var pts := PackedVector2Array()
			for q: Vector2 in [Vector2(-0.95, 0), Vector2(-0.45, -0.20), Vector2(-0.20, -0.46 + wob), Vector2(0.02, -0.86 - wob), Vector2(0.30, -0.98), Vector2(0.20, -0.62), Vector2(0.44, -0.66 + wob), Vector2(0.36, -0.30), Vector2(0.56, 0)]:
				pts.append(Vector2(q.x * way, q.y * k) * C)
			game.fx.crest(self, pts)
