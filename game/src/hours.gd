class_name Hours
extends RefCounted
## The time of day and the weather. Both go on by themselves, so slowly that nobody sees them move: a whole day takes about ten
## minutes. The colours of all hours are one picture (art/hours.py) with a column for every stop of the day. The shaders read it
## between two columns, so every colour of the city glides. Nothing in the game depends on it: it is only there to be looked at.
## Every area has a day of its own (art/area.py). One may also stay at a certain time: then the light glides from one hour to another while
## she is there, and rests.

const DAWN := Vector2(6.5, 1.5)     ## the middle and how far it reaches, in hours
const DUSK := Vector2(18.3, 1.7)

var time := 13.0                    ## 0 to 24
var falling := true                 ## whether it is raining, or about to
var left := 170.0                   ## seconds until that changes
var clouds := 1.0                   ## how grey the sky is
var rain := 1.0
var wet := 1.0                      ## the floors. They dry slowly and never quite
var still := false                  ## for pictures: the time stands
var rides := false                  ## She is in the train. The roofs that fly past close by would hide the sun and the moon and bare them again, several times a second, and
                                    ## a light that comes and goes is a sign of something here. So neither of them stands in its windows
var rng := RandomNumberGenerator.new()
var lines := {}
var skies: Array = []               ## of every column: four colours from the top of the picture to its foot
var tints: Array[Color] = []
var starks: Array = []
var at := Vector3.ZERO              ## the column under a clear sky, the one under clouds, and how much of that one there is
var tint := Color.WHITE             ## the light the characters stand in
var stark: Array[Color] = []        ## the four colours of a flash frame
var stay := {}                      ## of an area that keeps its time: "from" one hour "to" another in so many "minutes", its "weather", and how bright its "sun" is
var mine: Array = []                ## the time and the weather of an area whose day goes by, from when she left it: there it goes on when she comes back
var told := Vector2(-1, -1)         ## for pictures and test pages: the hour it begins at, and the weather that stays. They win over those of the area


## The day of an area. Whoever makes one opens it before anything else.
func open(area: String) -> void:
	if lines and (lines.get("stay", {}) as Dictionary).is_empty():      # not stay: an hour that is told has emptied that
		mine = [time, falling, left, clouds, rain, wet]
	lines = Art.read_json("res://art/%s/day.json" % area)
	stay = lines.get("stay", {})
	if stay.is_empty() and mine:
		time = mine[0]
		falling = mine[1]
		left = mine[2]
		clouds = mine[3]
		rain = mine[4]
		wet = mine[5]
	skies.clear()
	starks.clear()
	tints.clear()
	for c: Dictionary in lines.columns:
		skies.append((c.sky as Array).map(func(s: String) -> Color: return Color(s)))
		starks.append((c.stark as Array).map(func(s: String) -> Color: return Color(s)))
		tints.append(Color(c.tint as String))
	if not stay.is_empty():
		time = float(stay.from)
		set_weather(float(stay.weather))
	if told.x >= 0.0:
		time = told.x
		stay = {}
	if told.y >= 0.0:
		set_weather(told.y)
	settle()


## A fixed weather, for pictures. how: 0 a clear sky, 1 rain, anything between is a few clouds and wet floors.
func set_weather(how: float) -> void:
	falling = how > 0.5
	clouds = how
	rain = clampf(how * 2.0 - 1.0, 0.0, 1.0)
	wet = maxf(how, 0.62)
	left = 1e6


func tick() -> void:
	var dt := 1.0 / 60.0
	if not still and stay.is_empty():
		time = fposmod(time + dt * lerpf(1.0 / 20.0, 1.0 / 36.0, maxf(near(DAWN), near(DUSK))), 24.0)
	elif not still:
		var whole := fposmod(float(stay.to) - float(stay.from), 24.0)
		var gone := fposmod(time - float(stay.from), 24.0)
		time = fposmod(float(stay.from) + minf(gone + dt * whole / (60.0 * float(stay.minutes)), whole), 24.0)
	left -= dt
	if left <= 0.0:
		falling = not falling
		left = rng.randf_range(130.0, 210.0) if falling else rng.randf_range(40.0, 70.0)
	# clouds draw together before the first drops, and break up after the last
	clouds = move_toward(clouds, 1.0 if falling or left < 20.0 else 0.0, dt / 26.0)
	rain = move_toward(rain, 1.0 if falling and clouds > 0.7 else 0.0, dt / 9.0)
	wet = move_toward(wet, 1.0 if rain > 0.25 else 0.62, dt * (0.05 if rain > 0.25 else 0.004))
	settle()


## 1 in the middle of a time of day, 0 away from it.
func near(what: Vector2) -> float:
	return smoothstep(what.y, what.y * 0.35, absf(time - what.x))


## Works out the colours of this moment.
func settle() -> void:
	# at dawn and at dusk the clouds always break, even while it rains: nobody should miss the sun
	at = Vector3(_along(lines.clear), _along(lines.cloudy), smoothstep(0.0, 1.0, clouds) * (1.0 - 0.95 * maxf(near(DAWN), near(DUSK))))
	tint = tints[floori(at.x)].lerp(tints[ceili(at.x)], fposmod(at.x, 1.0)).lerp(tints[floori(at.y)].lerp(tints[ceili(at.y)], fposmod(at.y, 1.0)), at.z)
	stark = _colours(starks)


func _along(line: Array) -> float:
	var i := 1
	while i < line.size() - 1 and time >= line[i][0]:
		i += 1
	return lerpf(line[i - 1][1], line[i][1], clampf((time - line[i - 1][0]) / (line[i][0] - line[i - 1][0]), 0.0, 1.0))


func _colours(of: Array) -> Array[Color]:
	var out: Array[Color] = []
	for i in 4:
		var a: Color = (of[floori(at.x)][i] as Color).lerp(of[ceili(at.x)][i], fposmod(at.x, 1.0))
		var b: Color = (of[floori(at.y)][i] as Color).lerp(of[ceili(at.y)][i], fposmod(at.y, 1.0))
		out.append(a.lerp(b, at.z))
	return out


## How dark it is: 0 to 1.
func night() -> float:
	return smoothstep(17.5, 20.2, time) if time > 12.0 else 1.0 - smoothstep(5.0, 7.3, time)


## Which part of the windows is lit. Some go out again in the small hours.
func lamps() -> float:
	var small := smoothstep(2.6, 0.8, absf(fposmod(time + 12.0, 24.0) - 14.4))
	return maxf(night() * (1.0 - 0.45 * small), 0.16 * clouds)


## Tells the shaders.
func show() -> void:
	var wide := float((lines.columns as Array).size())
	_tell("day", Vector4((at.x + 0.5) / wide, (at.y + 0.5) / wide, at.z, lamps()))
	# The sun comes up behind the city on the left and goes down on the right. It lingers where open sky is seen most: some four
	# cells above the middle of the picture. The moon crosses in between
	var s := clampf(time - 6.9 if time < 12.0 else 17.7 - time, -2.0, 2.0)
	var sun := Vector2((-3.0 + 1.6 * s) * (1.0 if time < 12.0 else -1.0), 4.5 + 1.5 * s + 1.1 * s * s * s)
	var dark := night()
	var late := fposmod(time - 19.0, 24.0)
	var moon := Vector2(-7.0 + 1.2 * late, -2.5 + 7.1 * sin(PI * clampf(late / 10.6, 0.0, 1.0)))
	if rides:                                                  # no disc and no rings of the sun, only its glow, and no moon
		moon.y = -99.0
	_tell("day_sun", Vector4(sun.x, sun.y, -5.0 if rides else lerpf(2.3, 1.5, smoothstep(0.0, 7.0, sun.y)), (1.0 - at.z) * float(lines.get("sun", 1.0)) * (1.0 if dark < 0.97 else -smoothstep(0.97, 1.0, dark))))
	_tell("day_air", Vector4(rain, wet, moon.x, moon.y))
	var sky := _colours(skies)
	for i in 4:
		_tell("day_sky_%d" % i, _light(sky[i]))
	_tell("day_tint", _light(tint))


func _light(c: Color) -> Vector3:
	return Vector3(c.r, c.g, c.b)


func _tell(what: String, how: Variant) -> void:
	RenderingServer.global_shader_parameter_set(what, how)


# ------------------------------------------------------------------ what is kept of it (Keep)
func keeps() -> Dictionary:
	return {"time": _short(time), "falling": falling, "left": _short(left), "clouds": _short(clouds), "rain": _short(rain), "wet": _short(wet), "mine": [mine.map(_short)] if mine else []}


func takes(d: Dictionary) -> void:
	if told.x < 0.0:
		time = d.time
	if told.y < 0.0:
		falling = d.falling
		left = d.left
		clouds = d.clouds
		rain = d.rain
		wet = d.wet
	mine = d.mine[0] if d.mine else []
	settle()


static func _short(q: Variant) -> Variant:
	return snappedf(q, 0.001) if q is float else q
