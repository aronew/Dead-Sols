class_name Train
extends RefCounted
## The train at the end of a district. Whoever stands in it long enough has boarded: its doors shut, it pulls away with her, and the picture
## closes after it. Then she is in it (Ride), and what comes after the ride is for Main to say (_what_next). A room has one when its file says from
## which column to which it is: "train".

const BOARD := 40                     ## so long she has to be in it before its doors shut
const ROLLS := 20                     ## ticks from the doors to the first jerk,
const PULL := 0.0017                  ## and how hard it pulls away
const DARK := 78                      ## and when the picture closes after it

var game: Node
var stands := 0                       ## ticks she has been in it
var gone := -1                        ## ticks since its doors have shut


func begin() -> void:
	stands = 0
	gone = -1


## It has left, and she is in it.
func rides() -> bool:
	return gone >= 0


## r: the room she is in.
func tick(r: Room) -> void:
	var hero: Hero = game.hero
	if r.data.has("train"):
		game.ride.comes()
	if gone < 0:
		var x := hero.pos.x - r.at.x
		stands = stands + 1 if r.data.has("train") and hero.grounded and x > float(r.data.train[0]) and x < float(r.data.train[1]) and hero.state != Hero.S.DEAD else 0
		if stands > BOARD:
			gone = 0
			game.drinks.dropped()
			game.note("the doors shut behind her")
			Sfx.play("shut", -3.0, 0.8)
		return
	gone += 1
	if gone == ROLLS:
		game.kick(Vector2(0.10, 0.02))
		Sfx.play("clank", -8.0, 0.7)
	if gone > ROLLS:
		Sfx.hold("rumble", -15.0, 0.8 + minf((gone - ROLLS) * 0.012, 0.9))


## It pulls away with her: she stands in it.
func carry(r: Room) -> void:
	var t := maxi(gone - ROLLS, 0)
	var to := PULL * t * t
	game.hero.carried_by(to - r.shift)
	r.shift = to
