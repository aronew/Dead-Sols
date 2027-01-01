class_name Shop
extends RefCounted
## What Momo builds for sols (docs/sols.md): every thing there is, what it costs, what it does, and which five of them stand before her as jars. How she takes the sols and
## what one sees of it stands in boiler.gd and jars.gd; what is told about the sols themselves in sols.gd.
##
## A thing can be paid in parts, and what was paid stays paid, also when she falls (Progress.paid). Once a jar is full its thing is hers for good. Whoever has to know whether it is asks
## here: how many flasks she has (flasks), what lies in the cases (weapons), what Nagi pours (pours), how much gold outlives her (saves), and whether she may choose what she begins
## with (picks).
##
## All of this only counts in the run as it is meant (Main._read_args). Everywhere else, in tests and with rooms or maps asked for by hand, she owns what there is, as if there were no shop, and has two
## flasks. With --shop= it is as if nothing had been paid, and nothing of it is kept.

enum {SMALL, MIDDLE, LARGE}           ## how large a thing is: that says which place its jar can have

## The prices, and nothing else in the game knows them. name: two or three words. rule: what it does, in a line. gives: what is said when it is hers. after: only when she has that one.
## plan: only when she has brought its plan, and whoever has it is told in who. shows: what is drawn, pictures of weapons (game/art/arms), of glasses (game/art/drinks) or of its own (game/art/sols).
const LIST := {
	"flask_3": {cost = 30, size = SMALL, name = "THIRD FLASK", rule = "You carry three healing drinks, in every run.", gives = "one more on your belt, for good", shows = ["flask"]},
	"gold_200": {cost = 50, size = SMALL, name = "KEEP 200 GOLD", rule = "When you fall, up to 200 gold stays with you.", gives = "that much gold outlives you now", shows = ["gold_200"]},
	"long": {cost = 50, size = MIDDLE, name = "LONG KATANA", rule = "From now on it can lie in the cases.", gives = "it can lie in the cases now", plan = true,
		who = "Its plan lies on the road of the first district.", shows = ["long"]},
	"drinks_1": {cost = 100, size = MIDDLE, name = "THREE NEW DRINKS", rule = "Nagi pours three more kinds.", gives = "Nagi has them behind her bar now", shows = ["nospill", "hang", "swap"]},
	"laser": {cost = 100, size = MIDDLE, name = "LASER CANNON", rule = "From now on it can lie in the cases.", gives = "it can lie in the cases now", plan = true,
		who = "The Signal Marshal in the Harbour of Light has its plan.", shows = ["laser"]},
	"flask_4": {cost = 120, size = MIDDLE, name = "FOURTH FLASK", rule = "You carry four healing drinks, in every run.", gives = "one more on your belt, for good", after = "flask_3", shows = ["flask"]},
	"whip": {cost = 120, size = MIDDLE, name = "WHIP SWORD", rule = "From now on it can lie in the cases.", gives = "it can lie in the cases now", plan = true,
		who = "The Rackmother in the Old Town has its plan.", shows = ["whip"]},
	"first_sword": {cost = 150, size = MIDDLE, name = "FIRST SWORD", rule = "At the station you choose the sword you begin with.", gives = "a rack stands at the station now", shows = ["katana", "giant"]},
	"gold_500": {cost = 200, size = LARGE, name = "KEEP 500 GOLD", rule = "When you fall, up to 500 gold stays with you.", gives = "that much gold outlives you now", after = "gold_200", shows = ["gold_500"]},
	"motor": {cost = 200, size = LARGE, name = "MOTOR SWORD", rule = "From now on it can lie in the cases.", gives = "it can lie in the cases now", plan = true,
		who = "The Continuity Clerk in the White Towers has its plan.", shows = ["motor"]},
	"first_gun": {cost = 200, size = LARGE, name = "FIRST GUN", rule = "At the station you choose your first gun too.", gives = "your guns hang on the rack now", after = "first_sword", shows = ["smg", "double"]},
	"drinks_2": {cost = 250, size = LARGE, name = "LAST THREE DRINKS", rule = "Nagi pours every kind there is.", gives = "Nagi has them behind her bar now", after = "drinks_1", shows = ["onme", "corkscrew", "upside"]},
}
const PLACES := [SMALL, MIDDLE, MIDDLE, LARGE]      ## the jars from the left to the right. Behind them stands one more, the dark one
const PLANS := ["long", "whip", "laser", "motor"]   ## in the order in which she can find them,
const BEARERS := {"rack": "whip", "marshal": "laser", "clerk": "motor"}      ## and who carries which. The first one lies on the road of the first district
const FLASKS := 2                     ## so many she has from the beginning

static var on := false                ## there is a shop in this run
static var tries := false             ## and nothing that is paid in it is kept (--shop=)
static var tried := {}                ## what is paid for then,
static var tried_plans: Array = []    ## and the plans she has brought
static var tried_next := {}           ## and what the next run would begin with


## --shop=: from now on nothing is bought but these, and nothing is written down.
static func opens(with: String) -> void:
	on = true
	tries = true
	tried = {}
	tried_plans = []
	tried_next = {}
	for part in with.split(",", false):
		var id := "flask_3" if part == "flask" else part
		if id.begins_with("plan:") and id.trim_prefix("plan:") in PLANS:      # --shop=plan:long   she has brought only its plan
			tried_plans.append(id.trim_prefix("plan:"))
		elif LIST.has(id.get_slice(":", 0)):                                  # --shop=long:20     so much of it is paid
			var what := id.get_slice(":", 0)
			tried[what] = clampi(int(id.get_slice(":", 1)), 0, price(what)) if ":" in id else price(what)
			if LIST[what].has("plan"):
				tried_plans.append(what)
		else:
			push_error("Momo has nothing called %s" % id)


# ------------------------------------------------------------------ what is paid
static func _paid() -> Dictionary:
	return tried if tries else Progress.paid


static func plans() -> Array:
	return tried_plans if tries else Progress.plans


static func price(id: String) -> int:
	return LIST[id].cost


static func paid(id: String) -> int:
	return clampi(int(_paid().get(id, 0)), 0, price(id))


## What its jar still needs.
static func needs(id: String) -> int:
	return price(id) - paid(id)


## So many sols more are in its jar, for good.
static func pays(id: String, n: int) -> void:
	_paid()[id] = paid(id) + clampi(n, 0, needs(id))
	if not tries:
		Progress.changed()


## She has brought this plan to Momo.
static func brings(what: String) -> void:
	if not plans().has(what):
		plans().append(what)
		if not tries:
			Progress.changed()


static func bought(id: String) -> bool:
	return paid(id) >= price(id)


## Is it hers? Where there is no shop, everything is.
static func has(id: String) -> bool:
	return not on or bought(id)


# ------------------------------------------------------------------ what stands before her
## Can sols go into its jar?
static func open(id: String) -> bool:
	return not bought(id) and (not LIST[id].has("plan") or plans().has(id)) and (not LIST[id].has("after") or bought(LIST[id].after))


## The plan that is missing first.
static func dark() -> String:
	for id: String in PLANS:
		if not plans().has(id) and not bought(id):
			return id
	return ""


## Everything a jar could stand for, what is wanted first standing first: what she has begun to pay for, then what she has brought the plan of, then the cheaper one.
static func _all() -> Array:
	var out := LIST.keys().filter(open)
	var rank := func(id: String) -> float: return LIST[id].cost - (10000.0 if paid(id) > 0 else 0.0) - (1000.0 if LIST[id].has("plan") else 0.0)
	out.sort_custom(func(a: String, b: String) -> bool: return rank.call(a) < rank.call(b))
	return out


## The jars from the left to the right, never more than five. old: those that stand there already. What still belongs there stays where it is, and what has been bought makes room.
static func row(old := []) -> Array[String]:
	var all := _all()
	var out: Array[String] = []
	for i in PLACES.size():
		out.append(old[i] if i < old.size() and old[i] in all else "")
	for id in out:
		all.erase(id)
	for id: String in all.duplicate():                         # what is half paid is never out of sight
		if paid(id) > 0 and "" in out:
			var at := range(PLACES.size()).filter(func(i: int) -> bool: return out[i] == "")
			var fits := at.filter(func(i: int) -> bool: return PLACES[i] == LIST[id].size)
			out[fits[0] if fits else at[0]] = id
			all.erase(id)
	for i in PLACES.size():                                    # one of its own size in every place,
		for id: String in all:
			if out[i] == "" and LIST[id].size == PLACES[i]:
				out[i] = id
				all.erase(id)
				break
	for i in PLACES.size():                                    # and where there is none, whatever is next
		if out[i] == "" and all:
			out[i] = all.pop_front()
	out.assign(out.filter(func(id: String) -> bool: return id != ""))
	if dark():
		out.append(dark())
	return out


## Is this one only a dark shape so far?
static func is_dark(id: String) -> bool:
	return LIST[id].has("plan") and not bought(id) and not plans().has(id)


# ------------------------------------------------------------------ what it does
## So many flasks she has.
static func flasks() -> int:
	return FLASKS + (int(bought("flask_3")) + int(bought("flask_4")) if on else 0)


## So much gold stays with her when she falls.
static func saves() -> int:
	return (500 if bought("gold_500") else (200 if bought("gold_200") else 0)) if on else 0


## Which of these weapons can lie in a case.
static func weapons(all: Array) -> Array:
	return all.filter(func(n: String) -> bool: return not LIST.has(n) or has(n))


## Does Nagi pour this one, which only comes later?
static func pours(id: String) -> bool:
	return on and (bought("drinks_1") and id in LIST["drinks_1"].shows or bought("drinks_2") and id in LIST["drinks_2"].shows)


## The weapon a run begins with.
static func begins(gun: bool) -> String:
	var n: String = _next().get("gun" if gun else "sword", "")
	return n if picks(gun) and n in weapons(Arm.GUNS if gun else Arm.SWORDS) else ["katana", "smg"][int(gun)]


## She has chosen this one at the rack in the station (Pegs).
static func chooses(gun: bool, n: String) -> void:
	_goes_with("gun" if gun else "sword", n)


## She has fallen with so much gold, or the run is over in another way. Returns how much of it is in her hand when the next one begins.
static func rests(gold: int) -> int:
	var n := clampi(gold, 0, saves())
	if n != left():
		_goes_with("gold", n)
	return n


## What the last run has left her.
static func left() -> int:
	return mini(int(_next().get("gold", 0)), saves())


static func _next() -> Dictionary:
	return tried_next if tries else Progress.next


## at: of two copies of it, on two devices, the later one counts.
static func _goes_with(what: String, much: Variant) -> void:
	_next()[what] = much
	_next().at = maxf(snappedf(Time.get_unix_time_from_system(), 0.001), float(_next().get("at", 0.0)) + 0.001)
	if not tries:
		Progress.changed()


## May she choose her first sword, or her first gun?
static func picks(gun: bool) -> bool:
	return on and bought("first_gun" if gun else "first_sword")
