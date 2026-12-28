class_name Moves
extends RefCounted
## Which of the moves that open closed ways are hers. What she has learned stays hers after a death and a new run, until the page is loaded again.
## She has everything unless the game begins with --earn=slide: then that one has to be earned first.

static var hers := {"slide": true}


static func has(move: String) -> bool:
	return hers.get(move, false)


static func learn(move: String) -> void:
	hers[move] = true


## She begins without it.
static func earn(move: String) -> void:
	hers[move] = false
