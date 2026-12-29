extends "res://tests/forge.gd"
## Which light a weapon has that has been worked on: that goes by the weapon (Edge.WEARS), wherever it is seen, and whatever she has carried before it.
##   godot --headless --path game --fixed-fps 60 res://tests/looks.tscn -- --map=30 --seed=32
##   ... --look=1                         the same with one look for all of them

const AGREED := {"katana": 0, "long": 0, "laser": 0, "giant": 1, "motor": 1, "double": 1, "twin": 2, "whip": 2, "smg": 2}      ## what was agreed, and the colours. Not read from the game
const COLOURS := ["violet", "blue", "lime"]
const VIVID := ["8b3dff", "3f7dff", "b4f51c"]
const AIR := [["c3a2ff", "8b3dff"], ["9dbdf5", "3f7dff"], ["d3ee86", "b4f51c"]]      ## the inner half of what a swing leaves in the air, for + and for ++
const THREAD := 2                                                 ## the one that draws a thread behind it

var wrong: Array[String] = []


func _ready() -> void:
	Engine.max_fps = 0
	game = (load("res://main.tscn") as PackedScene).instantiate()
	add_child(game)
	game.set_physics_process(false)
	hands = both
	hands.game = game
	game.bot = hands
	hero = game.hero
	forge = game.road.forge
	purse = game.road.gold.purse
	var asked := Array(OS.get_cmdline_user_args()).filter(func(a: String) -> bool: return a.begins_with("--look="))
	truth("every weapon has its look: %s" % str(Edge.WEARS), Edge.WEARS == AGREED and Edge.WEARS.size() == (Arm.SWORDS + Arm.GUNS).size() and (Arm.SWORDS + Arm.GUNS).all(func(n: String) -> bool: return AGREED.has(n)))
	truth("all have the one that was asked for, %s" % COLOURS[Edge.look] if asked else "nobody has asked for one look on all of them", Edge.look == (int(asked[0]) if asked else -1))
	Edge.read()
	var named: Array = Edge.spec.maps.keys().filter(func(n: String) -> bool: return Edge.kind(n) != of(n.get_slice("_", 0)))
	truth("so has every picture of them: %d" % Edge.spec.maps.size(), named.is_empty())
	await _carries()
	_puts_away()
	_swings()
	_shoots()
	_threads()
	await _shop()
	await _smith()
	await _falls()
	await _rides()
	print("\n%s" % ("all good" if fails == 0 else "%d FAILED" % fails))
	get_tree().quit(1 if fails > 0 else 0)


## The look this weapon has to have.
func of(n: String) -> int:
	return Edge.look if Edge.look >= 0 else AGREED[n]


func says(what: String) -> void:
	truth(what + ("" if wrong.is_empty() else ": %d WRONG, %s" % [wrong.size(), ", ".join(wrong.slice(0, 5))]), wrong.is_empty())
	wrong.clear()


## This material shows this weapon as it is. plus: 0 has no light at all.
func light(where: String, m: ShaderMaterial, n: String, plus: int) -> void:
	var on := m.shader in [Edge.SHADER, Edge.SHINE] and int(m.get_shader_parameter("plus")) > 0
	if on != (plus > 0):
		wrong.append("%s: %s with %d is %s" % [where, n, plus, "lit" if on else "dark"])
	elif on and not (int(m.get_shader_parameter("look")) == of(n) and int(m.get_shader_parameter("plus")) == plus and _is(m.get_shader_parameter("e_vivid"), VIVID[of(n)])):
		wrong.append("%s: %s with %d looks like %s with %s" % [where, n, plus, COLOURS[m.get_shader_parameter("look")], m.get_shader_parameter("plus")])


static func _is(c: Color, hex: String) -> bool:
	return c.is_equal_approx(Color(hex))


func string_of(t: Lightline, where: String, n: String, plus: int) -> void:
	var on := plus > 0 and of(n) == THREAD
	if (t.long > 0) != on:
		wrong.append("%s: %s with %d has %s thread" % [where, n, plus, "a" if t.long else "no"])
	elif on and not _is(t.tone, VIVID[THREAD]):
		wrong.append("%s: the thread of %s is %s" % [where, n, t.tone.to_html(false)])


## Everything there is to be seen of her two weapons right now. She stands, or runs.
func looks(when: String) -> void:
	var a := hero.arm
	var b := a.on_her_back() if a.on_her_back() != hero.lent else null      # the smith has it
	var m := hero.sprite.material as ShaderMaterial
	var both := hero.sprite.clip.name.begins_with("on_")
	if a.plus > 0 or not both or hero.sword.plus == 0:
		light(when + ", in her hand", m, a.name, a.plus)
	if both and (a.plus > 0 or hero.sword.plus > 0):
		var s := hero.sword
		if not (int(m.get_shader_parameter("beside")) == s.plus and int(m.get_shader_parameter("look2")) == of(s.name) and _is(m.get_shader_parameter("e_vivid2"), VIVID[of(s.name)])):
			wrong.append("%s, in her other hand: %s with %d looks like %s with %s" % [when, s.name, s.plus, COLOURS[m.get_shader_parameter("look2")], m.get_shader_parameter("beside")])
	elif a.plus > 0 and int(m.get_shader_parameter("beside")) >= 0:
		wrong.append("%s: there is a second weapon in her drawing" % when)
	if hero.worn.visible != (b != null):
		wrong.append("%s: on her back hangs %s" % [when, hero.worn.what])
	elif b:
		light(when + ", on her back", hero.worn.skin, b.name, b.plus)
	if not both and hero.state == Hero.S.MOVE:
		string_of(hero.tails[0], when + ", in her hand", a.name, a.plus)
		if a.name == "twin":
			string_of(hero.tails[1], when + ", in her other hand", a.name, a.plus)
	elif both and hero.tails.any(func(t: Lightline) -> bool: return t.long > 0):
		wrong.append("%s: a thread, while she puts one away" % when)
	var chain: Chain = hero.sword.get("chain_")
	if chain and hero.arm == hero.sword and not (chain.plus == hero.sword.plus and chain.kind == of("whip")):
		wrong.append("%s: the plates of the whip are %s with %d" % [when, COLOURS[chain.kind], chain.plus])


## The two cards in the corner. They are drawn, so a frame has to go by first.
func cards(when: String) -> void:
	game.hud.queue_redraw()
	await get_tree().process_frame
	await get_tree().process_frame
	for i in 2:
		var a := hero.gun if i else hero.sword
		var s: Edge.Sign = game.hud.signs[i]
		if s.visible != (a.plus > 0):
			wrong.append("%s, its card: %s with %d is %s" % [when, a.name, a.plus, "lit" if s.visible else "dark"])
		elif a.plus > 0:
			light(when + ", its card", s.material, a.name, a.plus)


func give(sword: String, plus: int, gun: String, plus2: int) -> void:
	hero.take_up(gun, true)
	hero.take_up(sword, true)
	hero.sword.plus = plus
	hero.gun.plus = plus2


# ------------------------------------------------------------------ what she carries
func _carries() -> void:
	alone()
	step(60)
	for gun: String in Arm.GUNS:
		for sword: String in Arm.SWORDS:
			for plus: Array in [[1, 2], [2, 1], [2, 0], [0, 2], [0, 0], [2, 2]]:
				give(sword, plus[0], gun, plus[1])
				for a: Arm in [hero.gun, hero.sword]:
					hero.draw_arm(a)
					step(3)
					looks("%s and %s" % [sword, gun])
				if plus[0] + plus[1] == 3:
					await cards("%s and %s" % [sword, gun])
		says("the %s and every sword, plain, with + and with ++, one after the other: in her hand, on her back, on the cards, the thread" % Arm.known(gun).title)


## The double-barrel goes behind her, and the sword comes over her shoulder: one drawing shows both.
func _puts_away() -> void:
	for sword: String in Arm.SWORDS:
		for plus: Array in [[1, 2], [2, 1], [2, 0], [0, 2]]:
			give(sword, plus[0], "double", plus[1])
			hero.draw_arm(hero.gun)
			step(8)
			hero.gun.set("handing", 0)
			if not until(func() -> bool: return hero.sprite.clip.name == "on_" + sword, 60):
				wrong.append("she does not put it away for %s" % sword)
			step(2)
			looks("it goes behind her, and %s comes" % sword)
			until(func() -> bool: return hero.arm == hero.sword, 90)
			looks("the very tick %s is there" % sword)
			step(3)
			looks("%s is there" % sword)
	says("the double-barrel goes behind her and a sword comes over her shoulder: both are in one drawing, and each has its own")


# ------------------------------------------------------------------ what they leave in the air
func _swings() -> void:
	for sword: String in Arm.SWORDS:
		for plus: int in [1, 2]:
			give(sword, plus, ["smg", "laser"][int(of(sword) == THREAD)], 2)      # the light of the gun is another one
			hero.draw_arm(hero.sword)
			step(5)
			game.fx.clear()
			var seen_ := 0
			for t in 90:
				hands.attack = t % 9 == 0
				step()
				for s: Fx.Sweep in game.fx.sweeps:
					seen_ += 1
					_airs(sword, plus, s.tone)
				for b: Fx.Bit in game.fx.bits.filter(func(q: Fx.Bit) -> bool: return q.kind == "slash"):
					seen_ += 1
					_airs(sword, plus, b.tone)
				var chain: Chain = hero.sword.get("chain_")
				if chain and chain.path.size() > 5:
					seen_ += 1
					_airs(sword, plus, Edge.air(chain.plus, chain.kind).tone)
			if seen_ == 0:
				wrong.append("%s leaves nothing" % sword)
			step(60)
	says("what a swing leaves in the air, every sword with + and with ++")


func _airs(n: String, plus: int, tone: Color) -> void:
	if not _is(tone, AIR[of(n)][plus - 1]) and wrong.size() < 9:
		wrong.append("%s with %d: %s" % [n, plus, tone.to_html(false)])


func _shoots() -> void:
	for gun: String in Arm.GUNS:
		var k := of(gun)
		for plus: int in 3:
			give(["katana", "giant", "twin"][(k + 1) % 3], 2, gun, plus)
			var g := hero.gun
			var all: Color = Edge.flash(g, Fx.HOT)
			var half: Color = Edge.inside(g)
			if not _is(all, VIVID[k] if plus > 1 else Fx.HOT.to_html(false)) or (half.a > 0.0) != (plus == 1) or (plus == 1 and not _is(half, VIVID[k])):
				wrong.append("the flash of %s with %d: %s, inside %s" % [gun, plus, all.to_html(false), half.to_html()])
			if gun != "laser":
				continue
			hero.draw_arm(g)
			step(5)
			(hands as Both).shoot = true
			var beam: Beam = g.get("beam")
			if not until(func() -> bool: return beam.on(), 90):
				wrong.append("the laser does not go off")
			var rim: String = Fx.PALE.to_html(false) if plus == 0 else AIR[k][plus - 1]
			if not _is(beam.rim, rim):
				wrong.append("the beam with %d: %s" % [plus, beam.rim.to_html(false)])
			step(90)
	says("the light of a shot, every gun, plain, with + and with ++")


# ------------------------------------------------------------------ the thread
## It never lies across her, never stays where she no longer is, and never ties one weapon to the next.
func _threads() -> void:
	if of("twin") != THREAD:
		return
	alone()
	for n: String in ["twin", "whip", "smg"]:
		var gun: bool = n in Arm.GUNS
		var other := "katana" if gun else "laser"
		give(other if gun else n, 0 if gun else 2, n if gun else other, 2 if gun else 0)
		var a: Arm = hero.gun if gun else hero.sword
		var flat: Room = game.level.rooms.filter(func(q: Room) -> bool: return q.role == "train")[0]
		put(flat, 5.0, flat.left)
		hero.draw_arm(a)
		var had := 0
		for i in 240:
			hands.x = 1.0 if i % 120 < 70 else (-1.0 if i % 120 < 110 else 0.0)
			hands.y = 1.0 if i % 120 in range(30, 40) else 0.0       # on her knees
			step()
			for t in hero.tails:
				had = maxi(had, t.pts.size())
				if t.pts.is_empty() or hero.state == Hero.S.DODGE or hero.sprite.clip.name == "flip":
					continue
				var far := t.pts[t.pts.size() - 1].x - hero.pos.x
				if absf(far) >= Lightline.CLEAR and t.pts.any(func(p: Vector2) -> bool: return (p.x - hero.pos.x) * signf(far) < Lightline.CLEAR - 0.001):
					wrong.append("%s on tick %d, in %s: it runs through her" % [n, i, hero.sprite.clip.name])
		hands.y = 0.0
		step(30)
		if had < 12:
			wrong.append("%s has none" % n)
		var from := hero.tails[0].pts[0] - hero.pos
		var tip := hero.tails[0].pts[-1] - hero.pos
		for i in 80:
			hero.carried_by(0.08)
		if absf(hero.tails[0].pts[0].x - hero.pos.x - tip.x) > absf(from.x - tip.x) + 0.6:
			wrong.append("%s: the train leaves it behind" % n)
		for t in hero.tails:
			t.lets_go()
		step(Lightline.FADES + 1)
		if hero.tails.any(func(t: Lightline) -> bool: return not t.gone.is_empty()):
			wrong.append("%s: what she lets go of stays" % n)
		hero.draw_arm(hero.sword if gun else hero.gun)
		if hero.tails.any(func(t: Lightline) -> bool: return not t.pts.is_empty()):
			wrong.append("%s: it is tied to the next weapon" % n)
		hero.draw_arm(a)
		step(30)
		hero.stand_at(hero.pos + Vector2(4.0, 0))
		if hero.tails.any(func(t: Lightline) -> bool: return not (t.pts.is_empty() and t.gone.is_empty())):
			wrong.append("%s: it stays where she was" % n)
		step(3)
	says("the thread of light: before her or behind her, never through her; a train takes it along, and it is gone when she is somewhere else")


# ------------------------------------------------------------------ a case
func _shop() -> void:
	game.start()
	alone()
	var open: Array = game.road.finds.filter(func(q: Road.Find) -> bool: return q.price > 0 and q.other == null)
	for f: Road.Find in open:
		var k := int(f.what.is_gun)
		var what := f.what.name
		give("twin", 2, "smg", 1)
		var was := (hero.gun if k else hero.sword).name
		var mark: int = [2, 1][k]
		purse.has = 200
		put(f.room, f.at.x - f.room.at.x, f.at.y - f.room.at.y)
		until(func() -> bool: return game.road.at_hand == f, 200)
		press(2)
		if not await holds(k, what) or purse.has != 0:
			wrong.append("she does not get %s" % what)
		step(90)
		looks("she has bought %s" % what)
		_lies(f, was, mark)
		await cards("she has bought %s" % what)
		(hero.gun if k else hero.sword).plus = 2                   # as if the smith had been there
		step(3)
		looks("and it is worked on")
		await cards("and it is worked on")
		press(2)
		await holds(k, was)
		step(90)
		looks("she takes %s back" % was)
		_lies(f, what, 2)
		await cards("she takes %s back" % was)
		says("she buys %s and leaves %s there: what lies in the case has its own light, and so has what she takes back" % [Arm.known(what).title, Arm.named(Arm.known(was), mark)])


func _lies(f: Road.Find, n: String, plus: int) -> void:
	if f.what.name != n or f.plus != plus or f.pics.is_empty():
		wrong.append("in the case lies %s" % f.what.name)
	for p in f.pics:
		light("in the case", p.material, n, plus)


# ------------------------------------------------------------------ at the smith's
func _smith() -> void:
	game.start(true, true)
	both.walks_on = false
	step(2)
	for n: String in Arm.SWORDS + Arm.GUNS:
		var gun: bool = n in Arm.GUNS
		var other: String = (["katana", "giant", "twin"] if gun else ["laser", "double", "smg"])[(AGREED[n] + 1) % 3]
		give(other if gun else n, 0, n if gun else other, 0)
		await fresh(900, [2, 0] if gun else [0, 2])
		var a := arm(gun)
		for plus: int in [1, 2]:
			until(func() -> bool: return forge.at_hand, 200)
			opens(gun)
			looks("the smith looks at %s" % n)
			for p in forge.pics:
				light("in his hands", p.material, n, plus - 1)
			press(2)
			if a.plus != plus or hero.lent != a:
				wrong.append("she does not pay for %s" % n)
			looks("the smith has %s" % n)
			until(func() -> bool: return forge.work >= Forge.HIT + Forge.WHITE, 90)
			for p in forge.pics:
				light("on the anvil", p.material, n, plus)
			until(func() -> bool: return hero.lent == null, 90)
			step(3)
			looks("%s comes from the smith" % n)
	says("in his hands, on the anvil and out of it, all nine")
	game.start(true)
	alone()


# ------------------------------------------------------------------ all of it is gone
func _falls() -> void:
	give("whip", 2, "smg", 2)
	hero.draw_arm(hero.gun)
	step(30)
	if hero.tails[0].pts.is_empty() and of("smg") == THREAD:
		wrong.append("there was no thread")
	hero.hurt(9999.0, 1.0, hero.pos)
	for i in 900:
		seen()
		if hero.state != Hero.S.DEAD and game.ending == 0:
			break
	step(3)
	truth("she falls, and begins again with %s and %s" % [Arm.named(hero.sword, hero.sword.plus), Arm.named(hero.gun, hero.gun.plus)], hero.sword.name == "katana" and hero.gun.name == "smg" and hero.sword.plus + hero.gun.plus == 0)
	looks("in the new run")
	await cards("in the new run")
	step(60)
	if hero.tails.any(func(t: Lightline) -> bool: return t.long > 0 or t.pts.size() > 0 or t.gone.size() > 0):
		wrong.append("a thread is still there")
	says("  there is no light on anything, and no thread is left in the air")
	for plus: Array in [[1, 0], [2, 1]]:
		hero.sword.plus = plus[0]
		hero.gun.plus = plus[1]
		for a: Arm in [hero.gun, hero.sword]:
			hero.draw_arm(a)
			step(3)
			looks("worked on again")
		await cards("worked on again")
	says("  and once they are worked on again, each has its own")


func _rides() -> void:
	give("katana", 0, "double", 2)
	hero.draw_arm(hero.gun)
	step(8)
	hero.gun.set("handing", 0)
	var both := false
	for i in 90:                                                   # the train takes her along while she puts it away: nothing else happens to her then
		hero.carried_by(0.02)
		both = both or hero.sprite.clip.name.begins_with("on_")
		if hero.sprite.clip.name.begins_with("on_") or hero.arm == hero.sword:
			looks("carried along")
	if not both or hero.arm != hero.sword:
		wrong.append("she did not put it away on the way")
	says("she puts the double-barrel away while a train takes her along, and the sword has nothing of its light")
	give("giant", 2, "laser", 1)
	game.start(true)
	alone()
	for a: Arm in [hero.gun, hero.sword]:
		hero.draw_arm(a)
		step(3)
		looks("in the next district")
	await cards("in the next district")
	says("the train takes her on with %s and %s, and they look the same there" % [Arm.named(hero.sword, 2), Arm.named(hero.gun, 1)])
