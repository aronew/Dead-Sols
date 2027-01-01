class_name Progress
extends RefCounted
## What stays. A run ends with her death, but what she has earned and paid for does not: her moves, the sols that lie with Momo, the plans she has brought her, and how far
## she ever got. And one run that was left in the middle, so that she can go on with it. Going on is no way back: as soon as she falls it is gone.
##
## Whoever changes something in here says so with changed(). It is written down at the end of that tick, all of it as one text (Keep). On the web page the page keeps it
## (web/index.html), everywhere else it is a file. Only the run as it is meant keeps anything: with rooms, maps or areas asked for by hand, in tests and for
## pictures nothing is read and nothing is written, unless a file of its own is named (--keep=FILE). docs/saving.md has the rules.

const FORM := 1                       ## how the text is laid out. One that is newer than this is left alone
const MOST := 40                      ## so many of the runs that have ended are remembered

static var file := ""                 ## where it is written. "": nowhere
static var moves: Array = []          ## the moves she has earned (Moves)
static var paid := {}                 ## what Momo builds for her -> the sols that have been paid for it so far (Shop)
static var plans: Array = []          ## the plans she has brought to Momo
static var next := {}                 ## what the run after this one begins with (Shop): "sword" and "gun", if she has chosen them, "gold", if some has outlived her, and "at", when that was
static var best := {}                 ## how far she ever got: "places" she has seen in one run, "trains" she has taken in one, "runs" she has begun
static var run := {}                  ## the run that was left. Empty: there is none
static var ended := {}                ## the names of the last runs that are over -> when that was: an older copy of one of them, on another device, does not come back to life
static var newer := false             ## what was read comes from a later game than this one: nothing may be written over it
static var stale := false             ## something in here has not been written down yet


static func changed() -> void:
	stale = true


## The run with this name is over.
static func ends(which: String) -> void:
	run = {}
	if which:
		ended[which] = int(Time.get_unix_time_from_system())
	while ended.size() > MOST:
		ended.erase(ended.keys().reduce(func(a: String, b: String) -> String: return b if ended[b] < ended[a] else a))
	changed()


## All of it, as it is written down. The run stands last: a text that breaks off in the middle of it still has all that stays for good.
static func text() -> String:
	return JSON.stringify({"form": FORM, "moves": moves, "paid": paid, "plans": plans, "next": next, "best": best, "ended": ended, "run": run})


## And back from there. What cannot be read of it is left out, and the rest stays. If nothing can, everything is as if she had never been here.
static func read(what: String) -> void:
	var all := _parsed(what)
	newer = _count(all.get("form")) > FORM
	moves = _names(all.get("moves"))
	paid = _counts(all.get("paid"))
	plans = _names(all.get("plans"))
	next = {}
	var then: Variant = all.get("next")
	for k: String in ["sword", "gun", "gold", "at"] if then is Dictionary else []:
		if k in ["sword", "gun"] and then.get(k) is String:
			next[k] = then[k]
		elif not k in ["sword", "gun"] and (then.get(k) is float or then.get(k) is int):
			next[k] = maxf(float(then[k]), 0.0) if k == "at" else float(_count(then[k]))
	best = _counts(all.get("best"))
	ended = _counts(all.get("ended"))
	run = all.run if all.get("run") is Dictionary and not newer else {}
	if run and (not run.get("id") is String or run.id == "" or ended.has(run.id)):
		run = {}
	stale = false


## Is that a whole text, of this game or of a later one?
static func whole(what: String) -> bool:
	var j := JSON.new()
	return j.parse(what) == OK and j.data is Dictionary and _count(j.data.get("form")) >= FORM


static func _parsed(what: String) -> Dictionary:
	var j := JSON.new()
	if j.parse(what) != OK:
		var cut := what.find(",\"run\":")                      # it breaks off, and most likely in there
		if cut < 0 or j.parse(what.left(cut) + "}") != OK:
			return {}
	return j.data if j.data is Dictionary else {}


static func _count(q: Variant) -> int:
	return clampi(int(q), 0, 1 << 40) if q is float or q is int else 0


static func _counts(all: Variant) -> Dictionary:
	var out := {}
	for k: String in all if all is Dictionary else {}:
		if all[k] is float or all[k] is int:
			out[k] = _count(all[k])
	return out


static func _names(all: Variant) -> Array:
	var out := []
	for q: Variant in all if all is Array else []:
		if q is String and not q in out:
			out.append(q)
	return out
