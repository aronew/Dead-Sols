class_name Folk
extends Level
## The ground for everybody but her: the lifts are not theirs, and nobody else gets into the train that takes her on.

var gate := Rect2i()                  ## its door


func blocks(cx: int, cy: int, way: int, p := Vector2(0, -INF), drop := -INF, low := 0.3) -> bool:
	return (way > 0 and gate.has_point(Vector2i(cx, cy))) or super(cx, cy, way, p, drop, low)


## Whoever is wide looks over the end of a flight of stairs while his feet are still half a row away from the floor there: it counts too.
func goes_on(p: Vector2, x: float) -> bool:
	if super(p, x):
		return true
	var cx := floori(x)
	for cy: int in [floori(p.y), ceili(p.y)]:
		if absf(cy - p.y) <= absf(x - p.x) + 0.02 and (solid(cx, cy) or one_way(cx, cy)) and not solid(cx, cy - 1):
			return true
	return false
