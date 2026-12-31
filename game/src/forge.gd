class_name Forge
extends Node2D
## What Kuri does for her on the train (People, docs/gold.md): he works on her sword or on her gun, once for + and once more for ++. She stands at his anvil and
## uses the key, and two cards open over it (Choice): on the left her sword, on the right her gun, each as it would be afterwards. The marked one she has given him to look at,
## it really lies in his hands. The key once more, and he has the gold and she the promise: two blows, a hard light runs along it and leaves the new edge behind (Edge),
## and it flies back into her hand, wherever she is by then. She never has to wait: she may walk on in the tick in which she has paid, she holds the other one meanwhile,
## and if she reaches for this one it is hers at once (Hero.lent). How far a weapon has been worked on belongs to that very thing (Arm.plus, and Find.plus as long as it
## lies in a case); how much harder it hits then stands in Arm.HARDER.
##
## Only the key that uses things ever pays. Strike, jump, shoot and dodge do nothing here but let her go on. And it only asks him when she has come to a stand and holds no
## direction: whoever runs past and presses it is asked nothing, loses nothing and is not held up.

const PRICE := [300, 600]             ## for + and for ++. Nothing else in the game knows a price of his
const STANDS := 2.0                   ## so far in front of the middle of the anvil she stands when she gives him something,
const REACH := Vector2(2.4, 5.7)      ## and so far before and behind that spot she can be when she asks him, also when she has just gone past him: then she takes the last steps by herself
const STOOD := 9                      ## once she has stood there for so many ticks the words come: whoever runs past is not asked anything
const NAMED := 48                     ## the first time in a run his name stands there for so long before them
const SOON := 14                      ## the key pressed so many ticks too early still counts, if she has let go of every direction
const EARLY := 22                     ## so soon after the cards have opened neither the key nor a finger counts: they have only just come to rest, and pressed twice by mistake it buys nothing.
                                      ## Whoever presses it again and again has to wait for that once, and not anew after every press
const LEANS := 20                     ## so many ticks she has to push towards where nothing is left to choose, and she goes on that way. The cards lean with her meanwhile
const WALKS := 45                     ## and so many if that push has just marked the other card
const TAPS := 9                       ## A shorter push only chooses. If it is longer and points away from him, she stops on her way to the anvil: nothing takes her where she does not want to go

const HANDS := 16                     ## ticks until what she gives him is in his hands (his move "take"),
const PAID := 6                       ## paid for already it need not come all the way: after so many it goes straight on to the anvil. Or
const SOONER := 8                     ## so many less if his hands are out already, because he has just given her the other one:
const OUT := 7                        ## he holds them out like that, and does not go on to his hammer ("give")
const TOSS := 11                      ## and until it is back with her
const HIT := 14                       ## when his hammer comes down the first time, after she has paid,
const AGAIN := 30                     ## and the second time, not as hard ("strike")
const WHITE := 3                      ## For so many ticks after the first blow the weapon is nothing but light,
const SHINE := 13                     ## and so long a hard light runs over it, from the hilt to the tip. What it leaves behind lies there to be looked at
const OFF := 45                       ## until here. Then it sets off ("give"),
const HERS := 56                      ## and here she has it,
const OVER := 72                      ## and so long after she has paid he can be asked again
const TOP := 0.80                     ## how high the anvil is, in cells
const BURST := 0.62                   ## how large the star is under his hammer,
const RAYS := [0.36, 0.34, 0.34, 0.60, 1.00, 0.86, 0.62, 0.44, 0.34, 0.30]      ## and how far it reaches all round, from his side on over the anvil, away from him and up
const GOLD := Vector2(-0.95, -0.42)   ## where her gold goes: in front of his knees

const BARE := {"katana": "katana_bare", "long": "long_bare", "whip": "whip_shut"}      ## out of its sheath, or no light could run over it: such a picture of it

enum {COMES, THERE, GOES}

var game: Node
var foot := Vector2.INF               ## where he kneels, and
var anvil := Vector2.INF              ## where his anvil stands, on the floor. INF: he is not here
var at_hand := false                  ## she stands at him, and there is something he can do
var stood := 0                        ## and for how long. Running does not count
var asked := 0                        ## for so many ticks more the key still counts that she pressed a little too early
var done := false                     ## he has just worked for her: what the key is for she knows, until she goes away and comes back
var shown := 0.0                      ## how far the words over his anvil are there
var words := Rect2()                  ## and where they stand on the screen
var open := false                     ## the cards are open
var open_t := 0                       ## for so many ticks
var choice: Choice
var gun := false                      ## which one is marked
var agreed := false                   ## the key was pressed, and what is marked is not with him yet. Nothing else can be marked any more
var before := false                   ## a direction has been held since before the cards opened: as long as it is, the key does not pay
var stick := 0.0                      ## which way the stick was a moment ago: one push is one step
var push := 0                         ## and for how many ticks it has been held since,
var steps := true                     ## and whether that push has marked something
var no := 0.0                         ## the price shakes its head: she has too little

var held: Arm = null                  ## what he has of hers. Hero.lent is the same one, until she reaches for it
var how := THERE                      ## is it on its way to him, with him, or on its way to her
var since := 0                        ## ticks since that began
var long := HANDS                     ## and how many of them it takes
var paid := false                     ## and she has paid for it
var work := -1                        ## ticks since then. -1: there is nothing to be done
var air := Node2D.new()               ## the pictures of it
var pics: Array[Sprite2D] = []
var from: Array = []                  ## where they were when they set off: for each of them [its middle, how it is turned, how large, which way round]
var lay: Array = []                   ## and where they are when they lie with him, now
var was: Array = []                   ## and a tick ago
var star: Fx.Bit                      ## the glint on its point when she has it


func _init() -> void:
	add_child(air)


func open_for(game_: Node) -> void:
	game = game_
	choice = Choice.new(self)


## Another district, another ride, or a new run. What he still had is hers.
func begin() -> void:
	leaves()
	foot = Vector2.INF
	at_hand = false
	stood = 0
	asked = 0
	done = false
	shown = 0.0
	work = -1
	no = 0.0


## She is gone: what he still has is with her, as it is.
func leaves() -> void:
	open = false
	agreed = false
	if held and game.hero.lent == held:
		game.hero.has_back()
	_let_go()


# ------------------------------------------------------------------ what there is to do
func arm(of_gun: bool) -> Arm:
	return game.hero.carries(of_gun)


## What the next step costs. 0: there is none, it is as strong as it gets.
func price(of_gun: bool) -> int:
	var a := arm(of_gun)
	return PRICE[a.plus] if a and a.plus < PRICE.size() else 0


## So much of what stands in Arm.plus nobody has seen yet: it has been paid for, and still lies there as it was.
func owes(a: Arm) -> int:
	return 1 if paid and a != null and a == held and game.hero.lent == a else 0


## Is he there, and can he be asked? Not while she is still being handed another weapon.
func _can() -> bool:
	var hero: Hero = game.hero
	return hero.state == Hero.S.MOVE and hero.grounded and game.ending == 0 and hero.coming[0] == null and hero.coming[1] == null and not game.ride.leaves()


## Can he do something for her now?
func _free() -> bool:
	return foot != Vector2.INF and beside(game.hero.pos) and _can() and not open and work < 0 and held == null and (price(false) > 0 or price(true) > 0)


## Does the key ask him? Only when she has come to a stand. Pressed a little before that it is not forgotten, but whoever holds a direction only runs past.
func hears(pad: Pad) -> bool:
	asked = 0 if pad.x != 0.0 else (SOON if pad.take and _free() else maxi(asked - 1, 0))
	return asked > 0 and at_hand and _free()


## Does the key ask him for something where she stands, or is he at it already? Else it is only a greeting (People.hands).
func minds() -> bool:
	return open or work >= 0 or held != null or beside(game.hero.pos) and (price(false) > 0 or price(true) > 0)


## Is she so close to him that the key which uses things does not shoot?
func beside(at: Vector2) -> bool:
	return foot != Vector2.INF and absf(at.y - foot.y) < 1.6 and at.x > anvil.x - STANDS - REACH.x and at.x < anvil.x - STANDS + REACH.y


## Do the cards show a price, or the words ask for one? Then her purse is seen, also with nothing in it.
func asks_for_gold() -> bool:
	return at_hand or open


# ------------------------------------------------------------------ every tick, before she takes hers
func tick() -> void:
	var people: People = game.people
	if not people.drawn.has("kuri"):
		return
	if foot == Vector2.INF:
		_finds_him(people)
	var hero: Hero = game.hero
	no = maxf(no - 0.034, 0.0)
	var here := beside(hero.pos) and _can()
	stood = stood + int(absf(hero.vel.x) < 0.09) if here else 0
	at_hand = stood >= STOOD and _free()
	done = done and beside(hero.pos)
	var named: int = people.told.get("kuri", People.TOLD)       # who he is comes first, and what he does after it: never both together. The key counts all the while
	if at_hand and named >= NAMED:
		_name_goes(24)
	shown = move_toward(shown, 1.0 if at_hand and not done and named >= People.TOLD - 8 else 0.0, 0.12)
	if open and not here:
		goes_on()
	if held and hero.lent != held:                              # she has reached for it: it is hers at once
		_hers_again()
	_hands_over()
	_works()
	choice.tick()


func _finds_him(people: People) -> void:
	for q: Array in people.them:
		if q[0] == "kuri":
			foot = q[1]
	anvil = Vector2(people.lies("strike").origin.x, foot.y)


# ------------------------------------------------------------------ the two cards
## The key, or a finger, where the words stand.
func asks() -> void:
	open = true
	open_t = 0
	agreed = false
	asked = 0
	stick = signf(game.pad.x)                                   # what is held down already does not count
	before = stick != 0.0
	push = 0
	steps = true
	gun = _first()
	game.hero.forget_keys()
	game.people.calls.erase("kuri")
	_name_goes(12)
	Sfx.play("lamp", -13.0, 1.0)


## His name makes room, in so many ticks, and does not come back.
func _name_goes(ticks: int) -> void:
	if game.people.told.has("kuri"):
		game.people.told["kuri"] = maxi(game.people.told["kuri"], People.TOLD - ticks)


## Her sword, unless it is as strong as it gets, or only the gun is within her means.
func _first() -> bool:
	var has: int = game.road.gold.purse.has
	return price(true) > 0 and (price(false) == 0 or (price(false) > has and price(true) <= has))


func marks(which: bool) -> void:
	if which == gun or price(which) == 0 or agreed:
		return
	gun = which
	no = 0.0
	choice.jump = 1.0
	Sfx.play("tick", -13.0, 1.5)


## She walks on. If she has pressed the key already, and it is only on its way to him, she has bought it.
func goes_on() -> void:
	if agreed and held == arm(gun) and how != GOES:
		_settles(held, price(gun))
	else:
		shuts()


func shuts() -> void:
	open = false
	agreed = false
	Sfx.play("lamp", -16.0, 0.75)


## While the cards are open her keys choose, and the rest of the world goes on. Returns which way she walks meanwhile: to the spot where she can reach him.
func reads(pad: Pad) -> float:
	open_t += 1
	var way := signf(pad.x)
	if way == 0.0 and Input.get_axis("left", "right") * stick > 0.05:      # it has not been let go yet: one push is one step, also for a hand that trembles
		way = stick
	if way != stick:
		push = 0
		steps = false
		before = false
		if way != 0.0 and (way > 0.0) != gun and price(way > 0.0) > 0 and not agreed:
			marks(way > 0.0)
			steps = true
	elif way != 0.0:
		push += 1
	stick = way
	if pad.take:
		if open_t > EARLY and not before:
			pays()
		else:
			choice.nod = 1.0                                    # it is the right one, only too soon
	elif pad.dodge or pad.heal:
		shuts()
		return 0.0
	elif push > (WALKS if steps else LEANS):
		goes_on()
		return 0.0
	elif pad.attack or pad.jump or pad.shoot:
		choice.nod = 1.0                                        # that is not the key
	return _steps_up() if open else 0.0


## How far the cards lean towards where she pushes, -1 to 1: at the end of it she goes on that way.
func leaning() -> float:
	return stick * clampf((push - (WALKS - LEANS if steps else 0)) / float(LEANS), 0.0, 1.0) if open else 0.0


## To the spot in front of the anvil, and there she turns to him.
func _steps_up() -> float:
	var hero: Hero = game.hero
	var d := anvil.x - STANDS - hero.pos.x
	if absf(d) > (0.45 if absf(hero.vel.x) > 0.05 else 0.6):
		return 0.0 if stick == -signf(d) and push >= TAPS else signf(d)
	return 1.0 if hero.dir < 0.0 else 0.0


func _ready_for_him() -> bool:
	var hero: Hero = game.hero
	return absf(anvil.x - STANDS - hero.pos.x) < 1.0 and hero.dir > 0.0 and absf(hero.vel.x) < 0.12


## The key once more. It is heard at once, and what is marked stays marked: paid is as soon as he has it, or as it is on its way to him. Without enough gold nothing
## happens at all, and he is sorry for it.
func pays() -> void:
	if agreed:
		return
	var a := arm(gun)
	var sum := price(gun)
	var gold: Gold = game.road.gold
	var people: People = game.people
	if gold.purse.has < sum:
		if no > 0.5:                                            # it is still shaking its head
			return
		gold.purse.pays(sum)
		gold.too_little()
		no = 1.0
		if held == a and how == THERE and people.does("kuri") in ["take", "holds"] and people.may("kuri"):
			people.play("kuri", ["sorry", "take", "holds"])
		return
	agreed = true
	if held == a and how == THERE:
		_settles(a, sum)
	else:                                                       # it is still on its way, or he has the other one
		Sfx.play("clamp", -15.0, 1.6)


func _settles(a: Arm, sum: int) -> void:
	var gold: Gold = game.road.gold
	agreed = false
	open = false
	gold.purse.pays(sum)
	gold.pay_out(foot + GOLD, sum, 0.5)
	a.plus += 1                                                 # paid is paid, whatever she does now
	paid = true
	done = true
	work = 0
	if how != THERE:
		lay = _poses(1.0)                                       # from where it is just now it goes on to the anvil
		was = lay
		how = THERE
	game.people.play("kuri", ["strike", "give", "greet"])
	game.note("pays %d for the %s and has %d left" % [sum, Arm.named(a, a.plus), gold.purse.has])


## A touch or a click while the cards are open. On the other card it marks that one, on the marked one a finger does what the key does. A click never pays:
## the same button strikes. Beside them she leaves it.
func tapped(at: Vector2, finger := true) -> void:
	var i := choice.card_at(at)
	if i >= 0 and (i == 1) != gun:
		marks(i == 1)
	elif i >= 0 and finger:
		if open_t > EARLY:
			pays()
		else:
			choice.nod = 1.0
	elif finger and open_t > EARLY:
		shuts()


# ------------------------------------------------------------------ from her to him, and back
func _hands_over() -> void:
	var people: People = game.people
	var wanted: Arm = arm(gun) if open else null
	var out: bool = wanted != null and wanted != held and people.does("kuri") == "give" and people.since("kuri") <= OUT + 1
	if out and people.since("kuri") > OUT:
		(people.drawn.kuri as InkSprite).seek(OUT)
	if held == null:
		if wanted and _ready_for_him() and (out or people.may("kuri")):
			_takes(wanted, out)
		elif wanted:
			people.hurries("kuri")
		return
	since += 1
	match how:
		COMES:
			if since >= long:
				how = THERE
				lay = _lain()
				was = lay
				Sfx.play("clamp", -19.0, 1.25)
			elif work < 0 and wanted != held:                   # she has thought better of it
				_gives(maxi(since * TOSS / long, 4))
		THERE:
			was = lay
			var to := _lain()
			for i in lay.size():
				var q: Array = lay[i]
				lay[i] = [(q[0] as Vector2) + (((to[i][0] as Vector2) - q[0]) * 0.42).limit_length(0.6), lerp_angle(q[1], to[i][1], 0.42), lerpf(q[2], to[i][2], 0.42), lerpf(q[3], to[i][3], 0.42)]
			if work < 0 and wanted != held and people.may("kuri"):
				_gives(TOSS)
		GOES:
			if since >= long:
				if not paid:
					game.hero.has_back()
					_let_go()
	if agreed and held == arm(gun) and (how == THERE or how == COMES and since >= PAID):
		_settles(held, price(gun))


## She gives him this one. out: he holds his hands out already.
func _takes(a: Arm, out: bool) -> void:
	var people: People = game.people
	held = a
	paid = false
	how = COMES
	since = 0
	long = HANDS - SOONER if out else HANDS
	_dress(a.plus)
	from = _on_her()
	people.play("kuri", ["take", "holds"])
	if out:
		(people.drawn.kuri as InkSprite).seek(SOONER)
	game.hero.lends(a)
	Sfx.play("swing1", -24.0, 1.5)


## And here he gives it back, as it is.
func _gives(ticks: int) -> void:
	from = _poses(1.0)
	how = GOES
	since = 0
	long = ticks
	game.people.play("kuri", ["give"])
	Sfx.play("swing1", -24.0, 1.7)


func _let_go() -> void:
	held = null
	paid = false
	for p in pics:
		p.queue_free()
	pics.clear()


## It is in her hand, or on her back.
func _hers_again() -> void:
	var a := held
	var had := paid
	_let_go()
	if not had or a not in [game.hero.sword, game.hero.gun]:      # or she has given it away for another one meanwhile
		return
	game.hud.arms_shown[int(a.is_gun)] = 1.0
	Sfx.play("ting", -5.0, 1.0)
	star = game.fx._bit("glint", game.hero.pos + Gold.HEART, 11, 0.36, Fx.FOAM)


# ------------------------------------------------------------------ the work
## One tick of it. If she has it already he finishes what he has begun: two blows, an open hand, and he laughs.
func _works() -> void:
	if work < 0:
		return
	work += 1
	if work == HIT:
		_strikes(1.0)
	elif work == HIT + WHITE and held:
		_dress(held.plus)
		_light(0.0, 0.001)
		for p in pics:
			(p.material as ShaderMaterial).set_shader_parameter("before", held.plus - 1)
	elif work == AGAIN:
		_strikes(0.55)
	elif work == OFF and held:
		from = _poses(1.0)
		how = GOES
		since = 0
		long = HERS - OFF
		Sfx.play("swing1", -15.0, 1.5)
	elif work == HERS and held:
		game.hero.has_back()
		_hers_again()
	elif work >= OVER:
		work = -1
		return
	if held and work >= HIT and work < OFF:
		_light(1.0 if work < HIT + WHITE else 0.0, clampf(float(work - HIT - WHITE) / SHINE, 0.002, 1.0) if work >= HIT + WHITE else 0.0)


## hard: 1 the first blow, less the second one.
func _strikes(hard: float) -> void:
	var first := hard == 1.0
	var on: Vector2 = game.people.point("kuri", "face", "strike", HIT if first else AGAIN)      # of the drawing that is seen in this tick: he takes his own step only after this one
	game.kick(Vector2(0, 0.055 * hard))
	game.rumble(0.25 * hard, 0.35 * hard, 0.10)
	_star(on, BURST if first else BURST * 0.8)
	var had: int = game.fx.bits.size()
	game.fx.sparks(on, -1.0, 7 if first else 4, 0.30 if first else 0.22)
	for b: Fx.Bit in game.fx.bits.slice(had):
		b.pos += b.vel * 2.9                                    # what is drawn behind them begins at the star, or it would lie over his face in the first moment
	Sfx.play("anvil", -4.0 if hard == 1.0 else -9.5, (0.92 if held and held.is_gun else 1.0) * (1.0 if hard == 1.0 else 1.12))


## Iron on iron: a flat star under the hammer. It opens along the anvil and away from him, his cheek is close behind it.
func _star(at: Vector2, size: float) -> void:
	var b: Fx.Bit = game.fx._bit("star", at, 7, size, Fx.FOAM)
	var rng: RandomNumberGenerator = game.fx.rng
	for i in RAYS.size():
		var a := TAU * i / RAYS.size()
		b.pts.append(Vector2.from_angle(a + rng.randf_range(-0.07, 0.07)) * RAYS[i] * rng.randf_range(0.9, 1.1))
		b.pts.append(Vector2.from_angle(a + PI / RAYS.size()) * 0.20)


func _light(white: float, band: float) -> void:
	for p in pics:
		var m := p.material as ShaderMaterial
		m.set_shader_parameter("white", white)
		m.set_shader_parameter("band", band)
		m.set_shader_parameter("shade", 0.7)


# ------------------------------------------------------------------ what it looks like, and where
## Its pictures, with a light on the edge as strong as this.
func _dress(plus: int) -> void:
	for p in pics:
		p.queue_free()
	pics.clear()
	var n: String = BARE.get(held.name, held.name)
	for i in 2 if held.name == "twin" else 1:
		var p := Sprite2D.new()
		p.texture = Art.picture("res://art/arms/%s.png" % n)
		p.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		p.material = Edge.lit(n, plus, held.is_gun, false)
		p.visible = false
		p.set_meta("grip", Edge.grip(n))
		air.add_child(p)
		pics.append(p)


## How large it is drawn while he has it: the small ones a little larger than they are, or one would not see what he does to them.
static func _big(p: Sprite2D) -> float:
	var own := p.texture.get_width() / Edge.PX
	return clampf(own * 0.9 + 0.42, 1.1, 2.6) / own


static func _tall(p: Sprite2D) -> float:
	return p.texture.get_height() / Edge.PX * _big(p)


## On his anvil, or in his hands as they are drawn just now.
func _lain() -> Array:
	var people: People = game.people
	return _laid(people.lies(), people.on_anvil())


func _laid(q: Transform2D, on_it: bool) -> Array:
	var out := []
	for i in pics.size():
		var side := 0.0 if pics.size() == 1 else (-1.0 if i == 0 else 1.0)
		var at := q.origin
		if on_it:                                               # a sword lies on its edge, and a gun on its side
			at.y = foot.y - TOP - (0.10 if held.is_gun else maxf(_tall(pics[i]) * 0.42, 0.06))
		out.append([at + Vector2(side * 0.10, side * 0.055), wrapf(q.get_rotation() - PI, -PI, PI), _big(pics[i]), 1.0])
	return out


## In her hand, or on her back, as she is drawn just now.
func _on_her() -> Array:
	var hero: Hero = game.hero
	var out := []
	for i in pics.size():
		out.append(_as(pics[i], hero.worn.lies(i) if hero.arm != held and hero.worn.what == held.name else _in_hand(held, i, hero.pos)))
	return out


## q: from cells of the weapon (0 its grip, x on to its tip, y up) to cells of the world.
func _as(p: Sprite2D, q: Transform2D) -> Array:
	var mid: Vector2 = (p.texture.get_size() * 0.5 - (p.get_meta("grip") as Vector2)) / Edge.PX
	return [q * Vector2(mid.x, -mid.y), q.x.angle(), q.x.length(), signf(q.x.cross(-q.y))]


## How it will lie in her hand in what she is doing right now. k: the first or the second one of two. feet: where she is.
func _in_hand(a: Arm, k: int, feet: Vector2) -> Transform2D:
	var hero: Hero = game.hero
	var q := Transform2D(Vector2(0.5, 0.0), Vector2(0.0, -0.5), Vector2(0, -1.05))
	var clips: Dictionary = Art.sets.get(a.art, {})
	var n := hero._doing()
	if n == Hero.LOWERED and hero.state == Hero.S.MOVE or not clips.has(n):
		n = "idle"
	var hangs := n == "idle" and hero.lowers(a)
	if hangs:
		n = Hero.LOWERED
	var rows: Array = Edge.spec.sets.get(a.art, {}).get(n, [])
	if clips.has(n):
		var clip: Art.Clip = clips[n]
		var at := hero.sprite.time % maxi(clip.total, 1) if clip.loop else (clip.total - 1 if hangs else mini(hero.sprite.time, clip.total - 1))
		var i := 0
		while i < clip.frames.size() - 1 and at >= clip.frames[i].ticks:
			at -= clip.frames[i].ticks
			i += 1
		if i < rows.size() and rows[i].size() > 1:
			var r: Array = rows[i][mini(1 + k, rows[i].size() - 1)]
			q = Transform2D(Vector2(r[1], r[4]), Vector2(r[2], r[5]), Vector2(r[3], r[6]))
	for j in 3:
		q[j].x *= hero.dir
	q.origin += feet
	return q


## Where its pictures are at this part of the way from one tick to the next.
func _poses(part: float) -> Array:
	if how == THERE:
		var out := []
		for i in lay.size():
			var a: Array = was[i]
			var b: Array = lay[i]
			out.append([(a[0] as Vector2).lerp(b[0], part), lerp_angle(a[1], b[1], part), lerpf(a[2], b[2], part), lerpf(a[3], b[3], part)])
		return out
	var hero: Hero = game.hero
	var u := clampf((since + part - 1.0) / long, 0.0, 1.0)
	var goal: Array = _laid((game.people as People).lies("take", HANDS), false) if how == COMES else []
	var out := []
	for i in pics.size():
		var a: Array = from[i]
		var b: Array = goal[i] if how == COMES else _as(pics[i], _in_hand(held, i, hero.last.lerp(hero.pos, part)))
		var e := u * u * (1.6 - 0.6 * u) if paid else smoothstep(0.0, 1.0, u)
		var turn := lerp_angle(a[1], b[1], e)
		var over := lerpf(a[3], b[3], e)
		var up := 0.42 * sin(e * PI)
		if paid:                                                # finished: it comes up off the iron as it lies, turns once round itself, and in the middle of that it comes to lie the other way
			var round_ := smoothstep(0.25, 1.0, u)
			turn = lerp_angle(a[1], b[1], round_) + TAU * round_ * (1.0 if (b[0] as Vector2).x >= (a[0] as Vector2).x else -1.0)
			over = b[3] if round_ > 0.5 else a[3]
			up = 0.90 * sin(PI * pow(u, 0.8))
		out.append([(a[0] as Vector2).lerp(b[0], e) + Vector2(0, -up), turn, lerpf(a[2], b[2], e), over])
	return out


# ------------------------------------------------------------------ drawn on the sheet of the characters: over him and behind her
func show_at(part: float) -> void:
	var hero: Hero = game.hero
	if star:                                                    # it goes with the point of the blade, or with the muzzle
		var chain: Variant = hero.arm.get("chain_")
		if (chain or hero.sprite.frame().at.has("light")) and star.t < star.life:
			star.pos = (chain as Chain).tip() if chain else hero.last.lerp(hero.pos, part) + hero.sprite.anchor("light")
		else:
			game.fx.bits.erase(star)
			star = null
	if held == null or pics.is_empty() or (how != THERE and from.is_empty()):
		return
	air.visible = hero.lent == held                             # she has just reached for it: it is in her hand already
	air.z_index = -1 if how == THERE and _behind() else 0
	var now := _poses(part)
	for i in pics.size():
		var p := pics[i]
		var q: Array = now[i]
		p.visible = absf((q[0] as Vector2).x - foot.x) < 40.0
		p.position = q[0] * Art.CELL
		p.rotation = q[1]
		var k: float = q[2] * Art.CELL / Edge.PX
		p.scale = Vector2(k, k * (q[3] if absf(q[3]) > 0.15 else 0.15 * (1.0 if q[3] >= 0.0 else -1.0)))


## On the anvil it lies behind him: his cheek is on it when he listens, and his hammer comes down before it.
func _behind() -> bool:
	return game.people.on_anvil() and game.people.does("kuri") not in ["take", "holds"] and (lay[0][0] as Vector2).distance_to(_lain()[0][0]) < 0.12


# ------------------------------------------------------------------ and what is written there
func tells(on: Hud) -> void:
	if foot == Vector2.INF:
		return
	if shown > 0.0:
		_says(on, shown * (1.0 - choice.shown))
	choice.draw(on)


## The key, and what it is for. Nothing else. As long as she can pay for nothing he does: what the cheaper one of the two costs.
func _says(on: Hud, e: float) -> void:
	var costs := [price(false), price(true)].filter(func(p: int) -> bool: return p > 0)
	if game.road.gold.purse.has < (costs.min() if costs else 0):
		var over: Vector2 = game.on_screen(anvil + Vector2(0.1, -3.3))
		words = Rect2(over - Vector2(80, 40), Vector2(160, 80))
		on.tag(over, costs.min(), e)
		return
	var line := [["key", "make a weapon stronger"]]
	var k := 40.0 / 29.0 if Pad.holding == "touch" else 1.0           # on a phone as large as the same words over Nagi
	var box := Vector2(on._line_wide(line) + 44.0, 60.0)
	var wide := box.x * k
	var at: Vector2 = game.on_screen(anvil + Vector2(0.1, -3.3))      # over his name, which stands there the first time
	words = Rect2(clampf(at.x, wide * 0.5 + 16.0, on.size.x - wide * 0.5 - 16.0) - wide * 0.5, at.y + 30.0 - box.y * k, wide, box.y * k)
	on.draw_set_transform(words.position, 0.0, Vector2(k, k))
	on.plate(Rect2(Vector2.ZERO, box), 0.82 * e)
	on._line(Vector2(box.x * 0.5, 40.0), line, e)
	on.draw_set_transform(Vector2.ZERO)


## How much harder it hits.
static func hits(to: int) -> String:
	return "hits %d %% harder" % roundi((Arm.HARDER[to] - 1.0) * 100.0)
