class_name MarketBot
extends Bot
## Finds its way through a district: it knows from every place the next step towards the train (tools/district/prove.js writes them down,
## one file for a plan). It waits for lifts and lets shutters open.

var way := {}                             ## of the plan that is played: "x,y" -> the next step
var way_of := -1
var folder := ""                          ## where the files lie: --ways=folder
var after := 0                            ## whom it is after, how long already, and how much life they had
var after_t := 0
var after_hp := 0.0
var left_alone := {}                      ## whoever it could not get at: it goes on
var off_at := 0.0                         ## the row in which it steps off the lift in mid-ride
var off_to := 0.0                         ## and on which side. 0: it stays on until the lift stops
var turned_at := 0.0                      ## where it last turned round, and how often there
var turns := 0
var on_t := 0                             ## ticks for which it just goes on


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ways="):
			folder = a.get_slice("=", 1)


## Nobody is worth more than five seconds without a hit, and nobody a dive through the boards: that ends far below.
func _nearest(h: Hero) -> Mob:
	var foe := super(h)
	if foe == null or left_alone.has(foe.get_instance_id()) or foe.pos.y > h.pos.y + 3.0:
		return null
	if foe.get_instance_id() != after or foe.hp < after_hp:
		after = foe.get_instance_id()
		after_t = 0
		after_hp = foe.hp
	after_t += 1
	if after_t > 300:
		left_alone[after] = true
		return null
	return foe


func _travel(pad: Pad, h: Hero) -> void:
	if game.frozen > 0 or game.goes:
		return
	if way_of != game.market.number:
		way_of = game.market.number
		way = {}
		var file := "%s/%d.json" % [folder, way_of]
		if FileAccess.file_exists(file):
			way = JSON.parse_string(FileAccess.get_file_as_string(file))
		else:
			push_warning("the test player does not know the way: %s is missing" % file)
	if not leap.is_empty():
		leap_t += 1
		if (h.state == Hero.S.MOVE and not (leap_t > 2 and h.grounded)) or h.state == Hero.S.MANTLE:
			_leaping(pad)
			return
		leap = []
	if h.state != Hero.S.MOVE:
		return
	if not h.grounded:
		pad.x = going
		return
	var lift: Lift = null
	for l: Lift in game.tall.lifts:
		if l.on:
			lift = l
	if lift and lift.vel != 0.0:                       # it is being carried
		if off_to != 0.0:
			var rim := lift.x1 + 0.5 if off_to > 0.0 else lift.x0 + 0.5
			if lift.y < off_at + 0.6 if lift.vel < 0.0 else lift.y > off_at - 1.0:
				pad.x = off_to
				going = off_to
			elif absf(h.pos.x - rim) > 0.15:
				pad.x = signf(rim - h.pos.x) * (1.0 if absf(h.pos.x - rim) > 0.8 else 0.35)
		return
	var x := floori(h.pos.x)
	var there: float = game.level.path(h.pos, floorf(h.pos.x) + 0.5, 0.8)
	var y := roundi(there if there < INF else h.pos.y)
	var how: Array = way.get("%d,%d" % [x, y], [])
	if lift and how.size() > 0 and str(how[0]) != "lift":        # where it stands is a way of its own: out of it, or up with it
		var side: Array = way.get("%d,%d" % [lift.x0 - 1, y], [])
		if side.size() > 0 and str(side[0]) == "lift":
			how = side
	if how.is_empty():                                 # on a lift that stood in the way of a fall: down with it
		pad.x = going if lift == null or lift.been else 0.0
		return
	if str(how[0]) == "lift":                          # ["lift", x0, x1, to, side]
		var mid := (float(how[1]) + float(how[2]) + 1.0) * 0.5
		var standing: Lift = null
		for l: Lift in game.tall.lifts:
			if l.x0 == int(how[1]) and l.x1 == int(how[2]):
				standing = l
		if lift == null and standing and absf(standing.y - y) > 0.05:        # it is still on its way: wait beside it
			return
		if lift and lift.been:                         # it has just brought her: off it, and on again
			pad.x = 1.0 if h.pos.x > mid else -1.0
			going = pad.x
			return
		off_at = float(how[3])
		off_to = float(how[4]) if how.size() > 4 and standing and off_at != standing.top and off_at != standing.foot else 0.0
		if absf(h.pos.x - mid) > 0.4:
			pad.x = signf(mid - h.pos.x)
			going = pad.x
		return
	if str(how[0]) == "shutter":
		pad.x = 1.0 if h.pos.x < float(how[1]) else -1.0
		going = pad.x
		return
	var off := h.pos.x - floorf(h.pos.x) - 0.5
	if how.size() == 1:
		pad.x = how[0]
		if on_t > 0:
			on_t -= 1
			pad.x = going
		elif pad.x != going:                           # where two flights of stairs meet, up one and up the other is the same place
			turns = turns + 1 if absf(h.pos.x - turned_at) < 1.0 else 0
			turned_at = h.pos.x
			if turns > 5:                              # so it takes the last step to the landing first
				turns = 2
				on_t = 18
		going = pad.x
	elif absf(off) > 0.07:
		pad.x = -signf(off) * 0.35
	elif absf(h.pos.x - h.last.x) < 0.004:
		leap = how
		leap_t = 0
		game.note("leaps from %d, %d: %s" % [x, y, how])
		_leaping(pad)
