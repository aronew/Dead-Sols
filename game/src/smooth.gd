class_name Smooth
extends RefCounted
## Moving smoothly matters more than the last bit of finish. If a machine cannot keep up, this gives up edge smoothing and then
## some resolution, one step at a time. Lines keep their width, so the picture stays clean.
## If all of that does not help, it takes everything back: then something else sets the pace, such as a slow screen.

const STEPS := [[Viewport.MSAA_4X, 1.0], [Viewport.MSAA_2X, 1.0], [Viewport.MSAA_2X, 0.8], [Viewport.MSAA_DISABLED, 0.66]]
const FRAMES := 110
const SLOW := 1.0 / 48.0
const QUIET := 2.5                  ## seconds that do not count: loading, or coming back to the window

var view: Viewport
var deep: Viewport                  ## what open water sees (scenery.gd). It keeps step
var step := 0
var fresh := STEPS.size()           ## pictures left at the very start: they go through every step once, so nothing has to be built for one later
var beats := PackedFloat32Array()
var wait := QUIET
var first := 0.0                    ## the pace that started it
var done := false
var last := 0


func _init(on: Viewport) -> void:
	view = on
	settle(0)


## Once per picture. It reads the real clock, because the engine never reports more than a few ticks at once.
func frame() -> void:
	var now := Time.get_ticks_usec()
	var delta := (now - last) / 1e6
	last = now
	if done:
		return
	if fresh > 0:
		fresh -= 1
		settle(fresh)
		wait = QUIET
		return
	if delta > 0.25:
		wait = QUIET
		beats.clear()
		return
	wait -= delta
	if wait > 0.0:
		return
	beats.append(delta)
	if beats.size() < FRAMES:
		return
	beats.sort()
	var pace := 0.0
	var cut := FRAMES / 10
	for i in range(cut, FRAMES - cut):
		pace += beats[i] / (FRAMES - 2 * cut)
	beats.clear()
	if pace <= SLOW:
		return
	if step == 0:
		first = pace
	if step < STEPS.size() - 1:
		settle(step + 1)
		wait = 0.5
		return
	done = true
	if pace > first * 0.9:
		settle(0)


## How much finish is given up: 0 nothing, 3 the most.
func settle(to: int) -> void:
	step = to
	view.msaa_3d = STEPS[to][0]
	view.scaling_3d_scale = STEPS[to][1]
	if deep:
		deep.msaa_3d = mini(STEPS[to][0], Viewport.MSAA_2X) as Viewport.MSAA
		deep.scaling_3d_scale = STEPS[to][1]
