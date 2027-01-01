class_name Later
extends RefCounted
## On the web page the run begins as soon as the city and the train are there. What only one of the other areas needs, its two places, its sky, its enemies and their sounds, comes
## while she plays. The page puts it down as a pack of its own when all of it has arrived, and says beside it how far it is (web/index.html: bringLater). Here it is looked for,
## and opened when she is about to go there: the picture is dark then. Everywhere else the whole game is there from the start, and nothing of this ever happens.

static var at := "/later/"                      ## where the page puts it: AREA.pck, and in AREA how much of it is there in percent, or "stuck"
static var lacks: PackedStringArray = []        ## for tests: these areas are not there, as on the page. Their packs are only opened then


## Is all of this area there? If it has come meanwhile, it is opened now.
static func here(area: String) -> bool:
	if FileAccess.file_exists("res://art/%s/day.json" % area) and not area in lacks:
		return true
	if not FileAccess.file_exists(at + area + ".pck") or not ProjectSettings.load_resource_pack(at + area + ".pck"):
		return false
	Sfx.fills()
	if area in lacks:
		lacks.remove_at(lacks.find(area))
	return true


## How much of it has arrived, in percent. -1: it cannot be had just now, and waiting for it is no use.
static func part(area: String) -> int:
	if FileAccess.file_exists(at + area + ".pck"):             # all of it is there, and here could not open it: it would be dark for ever
		return -1
	var says := FileAccess.get_file_as_string(at + area) if FileAccess.file_exists(at + area) else ""
	return says.to_int() if says.is_valid_int() else -1
