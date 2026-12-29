class_name Drink
extends RefCounted
## One of Nagi's drinks while she has it in her. Every drink that does something of its own is a file next to this one, called by its id, and overrides what it
## needs of what stands here. The game calls all of it through Drinks, and only for what she has drunk. Nothing here does anything.
##
## In every tick of the world the order is: before, her own step (and in the middle of it whatever happens then: jumped, rolled, blow, hit ...), tick, then
## the enemies and what flies (slipped, hurt, killed), and last of all world.
##
## When it has really done something it says so: game.drinks.did(id). What it draws has colour as its second tone, behind the light of a blade (Fx.FOAM).

var id := ""
var game: Node
var hero: Hero
var colour := Color.WHITE        ## of its mood


## She has just drunk it. In a run that begins with it: before she stands anywhere.
func drunk() -> void:
	pass


## The run is over: whatever it has put into the picture goes with it. dropped has been called just before.
func over() -> void:
	pass


## Whatever is not finished is forgotten: blows that wait, marks on somebody, ticks that run. She dies, comes out of a teleporter, takes a train or leaves it, or is
## put somewhere else. Places and people of before do not count any more. She keeps the drink.
func dropped() -> void:
	pass


# ------------------------------------------------------------------ every tick
## Before her step. The keys of this tick are known (hero.pad, hero.attack_buf ...), and nothing has moved yet. Not while time stands still, nor when she is dead or
## carried by a train or a teleporter.
func before() -> void:
	pass


## After her step: she stands where she will be drawn, in the drawing that will be shown. What is set in hero.vel counts from the next step on. As often as before.
func tick() -> void:
	pass


## At the end of the tick, when everybody has moved, also while she is carried or dead: here falls what waits for its time. Somebody it waits for may be gone by
## now (is_instance_valid, alive).
func world() -> void:
	pass


# ------------------------------------------------------------------ her feet
## She has jumped, from wherever: also out of a roll, a slide or a blow. second: in the air. Speed and state are those of the jump already, but what a jump out of a
## roll or a slide takes along (hero.leap, hero.vel.x) comes right after this. Not when she drops through boards.
func jumped(_second: bool) -> void:
	pass


## She has a floor under her again, and her second jump is back (hero.air_jumps). Once for each time in the air, also when a ledge has pulled her up.
func lands() -> void:
	pass


## She goes into another room on her own feet. Nothing is dropped: the place goes on, only enemies far behind her are gone.
func enters(_room: int) -> void:
	pass


# ------------------------------------------------------------------ the roll
## She is about to roll, and everything is still as it was: hero.state, st, dir, swing, swing_hits, combo.
func will_roll() -> void:
	pass


## The roll has begun: hero.dir and hero.vel are those of the roll, hero.st is 0.
func rolled() -> void:
	pass


## Every tick of the roll (hero.st), when she has moved and before anybody asks whether it is over, or whether a blow or a shot comes out of it. true: this drink has
## ended the roll itself, and it has set everything a roll leaves behind (hero.dodge_wait, hero._go or hero._swing).
func rolling() -> bool:
	return false


## In a roll she has come up against a wall (hero.wall says on which side), and there is no ledge to pull her up. In every tick she is against it. true: as with rolling.
func meets_wall() -> bool:
	return false


## The roll is over, by itself or because something else begins (a jump, a slide, a ledge, a blow). hero.st still says how long it was.
func roll_over() -> void:
	pass


# ------------------------------------------------------------------ her blows
## A blow of her sword begins: a swing (n, as the weapon calls it), "slam" when she comes down with it, "cut" when she cuts straight through somebody.
func swings(_n: String) -> void:
	pass


## The tick a blow of a swing lands, once for each blow, also when nobody was there. area: where, in the level. power: how strong it was, with crit twice as much, without +.
## angle: the way the blade went, in degrees. met: how many it has gone through in this tick; the two ticks after it can still bring somebody (hit).
func blow(_area: Rect2, _power: float, _angle: float, _big: bool, _crit: bool, _met: int) -> void:
	pass


## One bite of the motor sword, also when it bites into nothing. It has blows as well.
func bites(_area: Rect2, _power: float, _met: int) -> void:
	pass


## She has come down with it, or the leap of the giant sword has: this is where it hits. met: whom it has gone through.
func slammed(_area: Rect2, _power: float, _crit: bool, _met: int) -> void:
	pass


## A shot leaves the gun. Whoever it hits comes after this (hit): at once with the double-barrel, in the same tick or some ticks later with the others.
func shoots(_gun: Arm) -> void:
	pass


## A blow, a bite or a shot of hers has gone through somebody: once for each of them, when it has done its work and has given her life back. He may be dead by it.
## by.is_gun: it was a shot. hero.grounded: is she in the air? power: as in blow. Not what a guard has stopped, and never the blow of a drink (Drinks.strike).
func hit(_m: Mob, _power: float, _by: Arm) -> void:
	pass


## A blow or a shot of hers has met somebody's guard, and nothing has gone through. With the SMG that is every single shot.
func stopped(_m: Mob) -> void:
	pass


## A cut that has waited opens: when she has cut straight through him, or at the click of the long katana.
func opened(_m: Mob, _power: float, _by: Arm) -> void:
	pass


## Somebody has died, by whatever it was.
func killed(_m: Mob) -> void:
	pass


# ------------------------------------------------------------------ their blows
## She has been hit. Her life is less already, and hero.state is still what it was when it came: some weapons let her go on (hero.arm.firm).
## from: which way it pushes her.
func hurt(_power: float, _from: float) -> void:
	pass


## A blow has gone through her in the first ticks of her roll (Hero.PERFECT). by: whose, or null. area: where it lands, and without a size if it is one that travels:
## a dash, a wave, a hook, a beam. what: the arrow, the hook or the wave itself. first: it was the one that slows time. Those after it in the same roll come too, and one
## that lasts can come in several ticks. It is called in the middle of his own step: strike back in world, not here.
func slipped(_by: Mob, _area: Rect2, _what: Shot, _first: bool) -> void:
	pass


## The same, but later than that in her roll: it does her nothing, and it wins her nothing.
func spared() -> void:
	pass


# ------------------------------------------------------------------ the questions: each gets what it would be without this drink, and gives back what it is
## For so many ticks blows have been passing through her because of a move of her own: the ticks of her roll, or -1. Up to Hero.PERFECT it was the last moment.
## For a drink that lets another move protect her. One that only adds a few safe ticks says game.drinks.guards(ticks).
func slips(t: int) -> int:
	return t


## Where a blow of theirs meets her now. r: where she is. It has to hold all of r, and what is not she herself may only be in it while nothing can hurt her.
func hit_box(r: Rect2) -> Rect2:
	return r


## She is in the air, and he whose blow she has just slipped stands more than a step below: does the cut straight through go down to him?
func dives(yes: bool) -> bool:
	return yes


## Does she pass through people now, and they through her?
func passes(yes: bool) -> bool:
	return yes


## Does the swing her roll has broken off go on after it? Then the long katana stays bare meanwhile, or what it has cut would open in the roll.
func keeps(yes: bool) -> bool:
	return yes


## May a jump break off whatever she is doing, as a roll does?
func breaks_off(yes: bool) -> bool:
	return yes


## How much faster than usual she runs, from 0 to 1 for Hero.FLOW_SPEED. Kills do that too: the bigger one counts, not both.
func pace(much: float) -> float:
	return much


## From which tick on the next blow may come after this one, or she may walk away. s: the swing, or the
## slam. s.get("hit", 0) is the tick it strikes in, for most slams have none, and s.get("also", []) are the blows that follow the first one, each with its own hit.
func waits(t: int, _s: Dictionary) -> int:
	return t


## The ticks from one shot of the SMG to the next, and from one bite of the motor sword to the next.
func every(n: int) -> int:
	return n


## With which swing of the sword a blow begins. out_of_dodge: it comes out of a roll or a slide.
func opens(n: String, _out_of_dodge: bool) -> String:
	return n


## How many ticks the laser cannon holds her in the air while it fills up,
func floats(n: int) -> int:
	return n


## and how fast the second shot straight down sends her up, once the first of the double-barrel has lifted her.
func lifts(much: float) -> float:
	return much


## How hard a blow of hers hits this one, if it does not hit all of them alike.
func weighs(power: float, _m: Mob) -> float:
	return power


# ------------------------------------------------------------------ what a drink can do itself
## Whatever her blade leaves in the air for the rest of this tick has the colour of this drink as its second tone. For before(), so that it is there in time.
func lights() -> void:
	var l: Dictionary = game.fx.lit.duplicate() if game.fx.lit else {fill = Fx.FOAM, rim = Color.TRANSPARENT, wave = 0.0, stays = 1.0}
	l.tone = colour
	game.fx.lit = l


## The way of a shot that does not go straight, from here, in this direction, so far at most. null: straight. The laser cannon asks in every tick its beam is on.
func bends(_by: Arm, _from: Vector2, _way: Vector2, _far: float) -> Bend:
	return null
