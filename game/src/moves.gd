class_name Moves
extends RefCounted
## Which of the moves that open closed ways are hers. What she has learned stays hers for good: after a death, in every new run, and when the game is opened again (Progress).
## She has everything unless the game begins with --earn=slide, or as it is meant: then that one has to be earned first, once.

static var hers := {"slide": true}


static func has(move: String) -> bool:
	return hers.get(move, false)


static func learn(move: String) -> void:
	hers[move] = true
	if not move in Progress.moves:
		Progress.moves.append(move)
		Progress.changed()


## She begins without it.
static func earn(move: String) -> void:
	hers[move] = false
